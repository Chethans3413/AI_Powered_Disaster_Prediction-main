"""
Mesh Protocol
--------------
Core message types, routing logic, hop-count TTL, and message ID deduplication
for the emergency mesh network.
"""

import uuid
import json
import hashlib
from datetime import datetime
from enum import Enum
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Optional, Any


class MessageType(str, Enum):
    EMERGENCY    = "emergency"
    LOCATION     = "location"
    HELP_REQUEST = "help_request"
    STATUS       = "status"
    ACK          = "ack"
    HEARTBEAT    = "heartbeat"


class MessagePriority(str, Enum):
    LOW      = "low"
    MEDIUM   = "medium"
    HIGH     = "high"
    CRITICAL = "critical"

    @property
    def ttl(self) -> int:
        """Default hop count for this priority level."""
        return {"low": 3, "medium": 5, "high": 8, "critical": 12}[self.value]


@dataclass
class MeshMessage:
    """A single message routed through the mesh network."""
    message_id: str
    sender_id: str
    message_type: MessageType
    priority: MessagePriority
    payload: Dict[str, Any]
    latitude: float
    longitude: float
    timestamp: str            # ISO format
    ttl_hops: int             # decremented by each relay node
    hop_path: List[str]       # device IDs that have forwarded this message
    checksum: str             # SHA-256 of core fields for dedup

    def to_dict(self) -> Dict:
        return asdict(self)

    def is_expired(self) -> bool:
        return self.ttl_hops <= 0

    def relay(self, relay_device_id: str) -> "MeshMessage":
        """Return a new message with decremented TTL and updated hop_path."""
        return MeshMessage(
            message_id=self.message_id,
            sender_id=self.sender_id,
            message_type=self.message_type,
            priority=self.priority,
            payload=self.payload,
            latitude=self.latitude,
            longitude=self.longitude,
            timestamp=self.timestamp,
            ttl_hops=self.ttl_hops - 1,
            hop_path=self.hop_path + [relay_device_id],
            checksum=self.checksum,
        )


class MeshProtocol:
    """
    Core protocol handler: creates messages, deduplicates, and tracks stats.
    """

    def __init__(self, device_id: Optional[str] = None):
        self.device_id = device_id or str(uuid.uuid4())
        self._seen_ids: Dict[str, datetime] = {}   # message_id -> first_seen
        self._sent: List[MeshMessage] = []
        self._received: List[MeshMessage] = []
        self._stats = {
            "messages_created": 0,
            "messages_relayed": 0,
            "duplicates_dropped": 0,
            "expired_dropped": 0,
        }

    def create_message(
        self,
        message_type: MessageType,
        priority: MessagePriority,
        payload: Dict[str, Any],
        latitude: float = 0.0,
        longitude: float = 0.0,
        ttl_hops: Optional[int] = None,
    ) -> MeshMessage:
        message_id = str(uuid.uuid4())
        timestamp = datetime.utcnow().isoformat()
        hops = ttl_hops if ttl_hops is not None else priority.ttl

        # Checksum for deduplication
        raw = f"{message_id}{self.device_id}{message_type}{timestamp}"
        checksum = hashlib.sha256(raw.encode()).hexdigest()[:16]

        msg = MeshMessage(
            message_id=message_id,
            sender_id=self.device_id,
            message_type=message_type,
            priority=priority,
            payload=payload,
            latitude=latitude,
            longitude=longitude,
            timestamp=timestamp,
            ttl_hops=hops,
            hop_path=[self.device_id],
            checksum=checksum,
        )
        self._seen_ids[message_id] = datetime.utcnow()
        self._sent.append(msg)
        self._stats["messages_created"] += 1
        return msg

    def should_relay(self, message: MeshMessage) -> bool:
        """Return True if this message should be relayed (not seen + not expired)."""
        if message.is_expired():
            self._stats["expired_dropped"] += 1
            return False
        if message.message_id in self._seen_ids:
            self._stats["duplicates_dropped"] += 1
            return False
        self._seen_ids[message.message_id] = datetime.utcnow()
        self._stats["messages_relayed"] += 1
        return True

    def accept_message(self, message: MeshMessage):
        """Record an incoming message (marks it seen)."""
        self._seen_ids[message.message_id] = datetime.utcnow()
        self._received.append(message)

    def get_statistics(self) -> Dict:
        return {
            **self._stats,
            "device_id": self.device_id,
            "total_sent": len(self._sent),
            "total_received": len(self._received),
        }

    def get_recent_messages(self, limit: int = 20) -> List[Dict]:
        all_msgs = sorted(
            self._sent + self._received,
            key=lambda m: m.timestamp,
            reverse=True,
        )
        return [m.to_dict() for m in all_msgs[:limit]]
