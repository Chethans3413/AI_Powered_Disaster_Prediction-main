"""
Offline Sync Manager
---------------------
Persists outbound MeshMessages to disk when the internet/backend is
unavailable and retries delivery when connectivity is restored.

Queue is stored as a JSON file (backend/offline_queue.json) so it
survives server restarts during disaster scenarios.
"""

import json
import asyncio
import logging
from datetime import datetime
from pathlib import Path
from typing import Callable, Dict, List, Optional, Any
from dataclasses import asdict

from .mesh_protocol import MeshMessage, MessageType, MessagePriority

logger = logging.getLogger(__name__)

QUEUE_FILE = Path("backend/offline_queue.json")


class OfflineSyncManager:
    """
    Manages the offline message queue:
      - queue_message()  — persist a message for later delivery
      - sync_queue()     — flush queue when connectivity returns
      - get_queue_summary() — stats for the admin dashboard
    """

    def __init__(self, queue_path: Optional[Path] = None):
        self.queue_path = queue_path or QUEUE_FILE
        self.is_online: bool = True
        self.message_queue: List[Dict] = []
        self._stats = {
            "queued": 0,
            "synced": 0,
            "failed_sync": 0,
            "dropped_expired": 0,
        }
        self._load_queue()

    # ── Persistence ───────────────────────────────────────────────────────────

    def _load_queue(self):
        """Load persisted queue from disk on startup."""
        try:
            if self.queue_path.exists():
                with open(self.queue_path, "r") as f:
                    data = json.load(f)
                    self.message_queue = data.get("queue", [])
                    logger.info(
                        f"[OfflineSync] Loaded {len(self.message_queue)} queued messages from disk"
                    )
        except Exception as exc:
            logger.warning(f"[OfflineSync] Could not load queue: {exc}")
            self.message_queue = []

    def _save_queue(self):
        """Persist current queue to disk."""
        try:
            self.queue_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.queue_path, "w") as f:
                json.dump(
                    {
                        "saved_at": datetime.utcnow().isoformat(),
                        "count": len(self.message_queue),
                        "queue": self.message_queue,
                    },
                    f,
                    indent=2,
                )
        except Exception as exc:
            logger.error(f"[OfflineSync] Failed to save queue: {exc}")

    # ── Queue Operations ──────────────────────────────────────────────────────

    def queue_message(self, message: MeshMessage) -> str:
        """
        Add a message to the offline queue.
        Automatically evicts expired messages before adding.
        """
        self._evict_expired()
        entry = {
            **asdict(message),
            "queued_at": datetime.utcnow().isoformat(),
            "retry_count": 0,
            "last_retry": None,
        }
        self.message_queue.append(entry)
        self._stats["queued"] += 1
        self._save_queue()

        logger.info(
            f"[OfflineSync] Queued {message.message_type} msg "
            f"(id={message.message_id[:8]}, priority={message.priority}, "
            f"queue_len={len(self.message_queue)})"
        )
        return message.message_id

    def _evict_expired(self):
        """Remove messages whose TTL hops have hit zero."""
        before = len(self.message_queue)
        self.message_queue = [
            m for m in self.message_queue if m.get("ttl_hops", 1) > 0
        ]
        dropped = before - len(self.message_queue)
        if dropped:
            self._stats["dropped_expired"] += dropped
            logger.debug(f"[OfflineSync] Evicted {dropped} expired messages")

    async def sync_queue(
        self,
        send_callback: Callable[[MeshMessage], Any],
        max_retries: int = 3,
    ) -> Dict:
        """
        Flush the queue by calling send_callback for each message.
        Messages that succeed are removed; failures are retried up to max_retries.
        """
        if not self.message_queue:
            return {"synced": 0, "remaining": 0, "failed": 0}

        synced = 0
        failed = 0
        remaining = []

        for entry in self.message_queue:
            if entry.get("retry_count", 0) >= max_retries:
                logger.warning(
                    f"[OfflineSync] Dropping msg {entry['message_id'][:8]} "
                    f"after {max_retries} retries"
                )
                self._stats["failed_sync"] += 1
                failed += 1
                continue

            try:
                msg = MeshMessage(
                    message_id=entry["message_id"],
                    sender_id=entry["sender_id"],
                    message_type=MessageType(entry["message_type"]),
                    priority=MessagePriority(entry["priority"]),
                    payload=entry["payload"],
                    latitude=entry["latitude"],
                    longitude=entry["longitude"],
                    timestamp=entry["timestamp"],
                    ttl_hops=entry["ttl_hops"],
                    hop_path=entry["hop_path"],
                    checksum=entry["checksum"],
                )
                result = await send_callback(msg)
                if result:
                    synced += 1
                    self._stats["synced"] += 1
                    logger.info(f"[OfflineSync] Synced msg {msg.message_id[:8]}")
                else:
                    raise ValueError("send_callback returned falsy")
            except Exception as exc:
                entry["retry_count"] = entry.get("retry_count", 0) + 1
                entry["last_retry"] = datetime.utcnow().isoformat()
                entry["last_error"] = str(exc)
                remaining.append(entry)
                logger.warning(
                    f"[OfflineSync] Retry {entry['retry_count']}/{max_retries} "
                    f"for msg {entry['message_id'][:8]}: {exc}"
                )

        self.message_queue = remaining
        self._save_queue()

        return {
            "synced": synced,
            "remaining": len(remaining),
            "failed": failed,
            "timestamp": datetime.utcnow().isoformat(),
        }

    def mark_online(self):
        self.is_online = True
        logger.info("[OfflineSync] Connectivity restored")

    def mark_offline(self):
        self.is_online = False
        logger.warning("[OfflineSync] Connectivity lost — messages will be queued")

    # ── Status ────────────────────────────────────────────────────────────────

    def get_queue_summary(self) -> Dict:
        by_priority: Dict[str, int] = {}
        by_type: Dict[str, int] = {}

        for entry in self.message_queue:
            p = entry.get("priority", "unknown")
            t = entry.get("message_type", "unknown")
            by_priority[p] = by_priority.get(p, 0) + 1
            by_type[t] = by_type.get(t, 0) + 1

        return {
            "total_queued": len(self.message_queue),
            "is_online": self.is_online,
            "by_priority": by_priority,
            "by_type": by_type,
            "oldest_message": (
                self.message_queue[0].get("queued_at") if self.message_queue else None
            ),
        }

    def get_statistics(self) -> Dict:
        return {
            **self._stats,
            **self.get_queue_summary(),
        }

    def clear_queue(self) -> int:
        """Emergency clear — wipes the entire queue. Returns count removed."""
        count = len(self.message_queue)
        self.message_queue.clear()
        self._save_queue()
        logger.warning(f"[OfflineSync] Queue forcibly cleared ({count} messages removed)")
        return count
