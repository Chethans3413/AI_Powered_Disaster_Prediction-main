"""
Offline Synchronization Manager
Handles message queuing and sync when network is restored
"""

import asyncio
import logging
import time
import json
from pathlib import Path
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict
from datetime import datetime

from .mesh_protocol import MeshMessage, MessageType, MessagePriority

logger = logging.getLogger(__name__)


@dataclass
class QueuedMessage:
    """Message waiting for network sync"""
    message: MeshMessage
    retry_count: int = 0
    queued_at: float = None
    last_retry: float = None
    
    def __post_init__(self):
        if self.queued_at is None:
            self.queued_at = time.time()
        if self.last_retry is None:
            self.last_retry = time.time()


class OfflineSyncManager:
    """
    Manages offline message queue and synchronization
    Handles store-and-forward for guaranteed delivery
    """
    
    def __init__(self, storage_path: str = "./offline_queue"):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        
        # Message queue (priority-based)
        self.message_queue: List[QueuedMessage] = []
        
        # Network state
        self.is_online = True
        self.last_online_check = time.time()
        
        # Configuration
        self.max_retry_count = 10
        self.retry_delays = [60, 120, 240, 480, 960, 1920, 3600]  # Exponential backoff
        self.max_queue_size = 1000
        self.queue_file = self.storage_path / "message_queue.json"
        
        # Statistics
        self.stats = {
            'messages_queued': 0,
            'messages_sent': 0,
            'messages_failed': 0,
            'queue_full_events': 0,
            'sync_operations': 0
        }
        
        # Load persisted queue
        self._load_queue()
        
        logger.info(f"OfflineSyncManager initialized (queue size: {len(self.message_queue)})")
    
    def queue_message(self, message: MeshMessage) -> bool:
        """
        Add message to queue for later delivery
        
        Args:
            message: MeshMessage to queue
        
        Returns:
            True if queued successfully
        """
        # Check queue size limit
        if len(self.message_queue) >= self.max_queue_size:
            # Remove oldest LOW priority message
            removed = self._remove_lowest_priority()
            if not removed:
                logger.warning("Queue full, cannot add message")
                self.stats['queue_full_events'] += 1
                return False
        
        # Create queued message
        queued = QueuedMessage(message=message)
        
        # Add to queue
        self.message_queue.append(queued)
        
        # Sort by priority (CRITICAL first)
        self.message_queue.sort(
            key=lambda q: (q.message.priority.value, -q.queued_at),
            reverse=True
        )
        
        self.stats['messages_queued'] += 1
        
        # Persist queue
        self._save_queue()
        
        logger.info(f"Message queued: {message.message_id} (Priority: {message.priority.name})")
        return True
    
    def _remove_lowest_priority(self) -> bool:
        """Remove lowest priority message from queue"""
        # Find lowest priority message
        for i, queued in enumerate(self.message_queue):
            if queued.message.priority == MessagePriority.LOW:
                removed = self.message_queue.pop(i)
                logger.warning(f"Removed LOW priority message due to queue full: {removed.message.message_id}")
                return True
        return False
    
    async def sync_queue(self, send_callback) -> Dict:
        """
        Synchronize queued messages
        
        Args:
            send_callback: Async function to send message (returns True on success)
        
        Returns:
            Dictionary with sync results
        """
        if not self.is_online:
            logger.debug("Offline, skipping sync")
            return {'status': 'offline', 'sent': 0, 'failed': 0}
        
        logger.info(f"Starting queue sync ({len(self.message_queue)} messages)...")
        
        sent_count = 0
        failed_count = 0
        
        # Process messages in priority order
        to_remove = []
        
        for queued in self.message_queue:
            # Check retry timing
            if not self._should_retry(queued):
                continue
            
            try:
                # Attempt to send
                success = await send_callback(queued.message)
                
                if success:
                    # Mark for removal
                    to_remove.append(queued)
                    sent_count += 1
                    self.stats['messages_sent'] += 1
                    logger.info(f"Sent queued message: {queued.message.message_id}")
                else:
                    # Increment retry count
                    queued.retry_count += 1
                    queued.last_retry = time.time()
                    
                    # Check max retries
                    if queued.retry_count >= self.max_retry_count:
                        logger.warning(f"Message failed after {self.max_retry_count} retries: {queued.message.message_id}")
                        to_remove.append(queued)
                        failed_count += 1
                        self.stats['messages_failed'] += 1
            
            except Exception as e:
                logger.error(f"Error sending queued message: {e}")
                queued.retry_count += 1
                queued.last_retry = time.time()
        
        # Remove sent/failed messages
        for queued in to_remove:
            self.message_queue.remove(queued)
        
        # Persist queue
        self._save_queue()
        
        self.stats['sync_operations'] += 1
        
        logger.info(f"Sync complete: {sent_count} sent, {failed_count} failed, {len(self.message_queue)} remaining")
        
        return {
            'status': 'complete',
            'sent': sent_count,
            'failed': failed_count,
            'remaining': len(self.message_queue)
        }
    
    def _should_retry(self, queued: QueuedMessage) -> bool:
        """Determine if message should be retried now"""
        if queued.retry_count >= self.max_retry_count:
            return False
        
        # Get delay for current retry count
        delay_index = min(queued.retry_count, len(self.retry_delays) - 1)
        delay = self.retry_delays[delay_index]
        
        # Check if enough time has passed
        time_since_retry = time.time() - queued.last_retry
        return time_since_retry >= delay
    
    def _save_queue(self):
        """Persist message queue to disk"""
        try:
            queue_data = [
                {
                    'message': asdict(queued.message),
                    'retry_count': queued.retry_count,
                    'queued_at': queued.queued_at,
                    'last_retry': queued.last_retry
                }
                for queued in self.message_queue
            ]
            
            with open(self.queue_file, 'w') as f:
                json.dump(queue_data, f, indent=2)
            
            logger.debug(f"Queue saved ({len(queue_data)} messages)")
        
        except Exception as e:
            logger.error(f"Failed to save queue: {e}")
    
    def _load_queue(self):
        """Load persisted message queue from disk"""
        try:
            if not self.queue_file.exists():
                return
            
            with open(self.queue_file, 'r') as f:
                queue_data = json.load(f)
            
            # Reconstruct queue
            for item in queue_data:
                msg_data = item['message']
                message = MeshMessage(
                    message_id=msg_data['message_id'],
                    message_type=MessageType(msg_data['message_type']),
                    priority=MessagePriority(msg_data['priority']),
                    sender_id=msg_data['sender_id'],
                    payload=msg_data['payload'],
                    latitude=msg_data.get('latitude'),
                    longitude=msg_data.get('longitude'),
                    timestamp=msg_data['timestamp'],
                    ttl=msg_data['ttl'],
                    hop_count=msg_data['hop_count'],
                    signature=msg_data.get('signature'),
                    encrypted=msg_data.get('encrypted', False)
                )
                
                queued = QueuedMessage(
                    message=message,
                    retry_count=item['retry_count'],
                    queued_at=item['queued_at'],
                    last_retry=item['last_retry']
                )
                
                self.message_queue.append(queued)
            
            logger.info(f"Loaded {len(self.message_queue)} messages from persistent queue")
        
        except Exception as e:
            logger.error(f"Failed to load queue: {e}")
    
    async def check_network_status(self) -> bool:
        """
        Check if network is available
        
        Returns:
            True if online
        """
        try:
            # Try to connect to reliable endpoints
            import aiohttp
            
            endpoints = [
                'https://www.google.com',
                'https://www.cloudflare.com',
                'https://1.1.1.1'
            ]
            
            timeout = aiohttp.ClientTimeout(total=5)
            
            async with aiohttp.ClientSession(timeout=timeout) as session:
                for endpoint in endpoints:
                    try:
                        async with session.get(endpoint) as response:
                            if response.status == 200:
                                self.is_online = True
                                self.last_online_check = time.time()
                                return True
                    except:
                        continue
            
            self.is_online = False
            return False
        
        except Exception as e:
            logger.error(f"Error checking network status: {e}")
            self.is_online = False
            return False
    
    def set_online_status(self, is_online: bool):
        """Manually set online status"""
        if is_online != self.is_online:
            logger.info(f"Network status changed: {'ONLINE' if is_online else 'OFFLINE'}")
        self.is_online = is_online
        self.last_online_check = time.time()
    
    def get_queue_summary(self) -> Dict:
        """Get summary of message queue"""
        priority_counts = {
            'CRITICAL': 0,
            'HIGH': 0,
            'MEDIUM': 0,
            'LOW': 0
        }
        
        for queued in self.message_queue:
            priority_counts[queued.message.priority.name] += 1
        
        return {
            'total': len(self.message_queue),
            'by_priority': priority_counts,
            'oldest_message_age': time.time() - min([q.queued_at for q in self.message_queue], default=time.time()),
            'is_online': self.is_online,
            'last_online_check': self.last_online_check
        }
    
    def get_statistics(self) -> Dict:
        """Get sync statistics"""
        return {
            **self.stats,
            'queue_size': len(self.message_queue),
            'is_online': self.is_online,
            'queue_summary': self.get_queue_summary()
        }
    
    def clear_queue(self):
        """Clear all queued messages"""
        count = len(self.message_queue)
        self.message_queue.clear()
        self._save_queue()
        logger.info(f"Cleared {count} messages from queue")
    
    async def auto_sync_loop(self, send_callback, interval: int = 60):
        """
        Automatic sync loop
        
        Args:
            send_callback: Async function to send messages
            interval: Sync interval in seconds
        """
        logger.info(f"Starting auto-sync loop (interval: {interval}s)")
        
        while True:
            try:
                # Check network status
                await self.check_network_status()
                
                # Sync if online and queue not empty
                if self.is_online and self.message_queue:
                    await self.sync_queue(send_callback)
                
                # Wait for next interval
                await asyncio.sleep(interval)
            
            except asyncio.CancelledError:
                logger.info("Auto-sync loop cancelled")
                break
            except Exception as e:
                logger.error(f"Error in auto-sync loop: {e}")
                await asyncio.sleep(interval)
