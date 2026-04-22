"""
Mesh Network Protocol for Offline Emergency Communication
Implements BLE mesh messaging with TTL-based flooding and duplicate detection
"""

import hashlib
import json
import time
import uuid
from dataclasses import dataclass, asdict
from datetime import datetime
from enum import Enum
from typing import Optional, Dict, List, Set
from cryptography.fernet import Fernet
import logging

logger = logging.getLogger(__name__)


class MessageType(Enum):
    """Message types for mesh network communication"""
    EMERGENCY = 0x01
    LOCATION = 0x02
    HELP_REQUEST = 0x03
    STATUS_UPDATE = 0x04
    ALERT_BROADCAST = 0x05
    HEARTBEAT = 0x06
    ACKNOWLEDGEMENT = 0x07


class MessagePriority(Enum):
    """Message priority levels"""
    LOW = 0
    MEDIUM = 1
    HIGH = 2
    CRITICAL = 3


@dataclass
class MeshMessage:
    """
    Mesh network message structure
    Supports encryption, TTL routing, and duplicate detection
    """
    message_id: str
    message_type: MessageType
    priority: MessagePriority
    sender_id: str
    payload: Dict
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    timestamp: float = None
    ttl: int = 10  # Maximum 10 hops
    hop_count: int = 0
    signature: Optional[str] = None
    encrypted: bool = False
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = time.time()
        if self.message_id is None:
            self.message_id = str(uuid.uuid4())
    
    def to_bytes(self) -> bytes:
        """Convert message to binary format for BLE transmission"""
        data = {
            'id': self.message_id,
            'type': self.message_type.value,
            'priority': self.priority.value,
            'sender': self.sender_id,
            'payload': self.payload,
            'lat': self.latitude,
            'lon': self.longitude,
            'ts': self.timestamp,
            'ttl': self.ttl,
            'hops': self.hop_count,
            'sig': self.signature,
            'enc': self.encrypted
        }
        json_str = json.dumps(data)
        return json_str.encode('utf-8')
    
    @classmethod
    def from_bytes(cls, data: bytes) -> 'MeshMessage':
        """Parse binary message back to MeshMessage object"""
        json_data = json.loads(data.decode('utf-8'))
        return cls(
            message_id=json_data['id'],
            message_type=MessageType(json_data['type']),
            priority=MessagePriority(json_data['priority']),
            sender_id=json_data['sender'],
            payload=json_data['payload'],
            latitude=json_data.get('lat'),
            longitude=json_data.get('lon'),
            timestamp=json_data['ts'],
            ttl=json_data['ttl'],
            hop_count=json_data['hops'],
            signature=json_data.get('sig'),
            encrypted=json_data.get('enc', False)
        )
    
    def compute_signature(self, secret_key: str) -> str:
        """Generate cryptographic signature for message authenticity"""
        content = f"{self.message_id}{self.sender_id}{self.timestamp}{json.dumps(self.payload)}"
        signature = hashlib.sha256(f"{content}{secret_key}".encode()).hexdigest()
        self.signature = signature
        return signature
    
    def verify_signature(self, secret_key: str) -> bool:
        """Verify message signature"""
        if not self.signature:
            return False
        content = f"{self.message_id}{self.sender_id}{self.timestamp}{json.dumps(self.payload)}"
        expected_signature = hashlib.sha256(f"{content}{secret_key}".encode()).hexdigest()
        return self.signature == expected_signature
    
    def should_relay(self) -> bool:
        """Determine if message should be relayed based on TTL"""
        return self.ttl > 0
    
    def decrement_ttl(self):
        """Decrease TTL and increment hop count for relay"""
        self.ttl -= 1
        self.hop_count += 1


class MeshProtocol:
    """
    Mesh Network Protocol Manager
    Handles message routing, duplicate detection, and encryption
    """
    
    def __init__(self, device_id: Optional[str] = None, encryption_key: Optional[bytes] = None):
        self.device_id = device_id or str(uuid.uuid4())
        self.encryption_key = encryption_key or Fernet.generate_key()
        self.cipher = Fernet(self.encryption_key)
        
        # Message cache for duplicate detection (message_id -> timestamp)
        self.message_cache: Dict[str, float] = {}
        self.cache_max_age = 3600  # 1 hour
        
        # Message queue (priority-based)
        self.outgoing_queue: List[MeshMessage] = []
        self.incoming_queue: List[MeshMessage] = []
        
        # Routing table (device_id -> (hop_count, last_seen))
        self.routing_table: Dict[str, tuple[int, float]] = {}
        
        # Statistics
        self.stats = {
            'messages_sent': 0,
            'messages_received': 0,
            'messages_relayed': 0,
            'duplicates_filtered': 0
        }
        
        logger.info(f"MeshProtocol initialized for device: {self.device_id}")
    
    def create_message(
        self,
        message_type: MessageType,
        payload: Dict,
        priority: MessagePriority = MessagePriority.MEDIUM,
        latitude: Optional[float] = None,
        longitude: Optional[float] = None
    ) -> MeshMessage:
        """Create a new mesh message"""
        message = MeshMessage(
            message_id=str(uuid.uuid4()),
            message_type=message_type,
            priority=priority,
            sender_id=self.device_id,
            payload=payload,
            latitude=latitude,
            longitude=longitude,
            timestamp=time.time(),
            ttl=10,
            hop_count=0
        )
        
        # Sign the message
        message.compute_signature(self.device_id)
        
        return message
    
    def encrypt_message(self, message: MeshMessage) -> MeshMessage:
        """Encrypt message payload"""
        if not message.encrypted:
            payload_bytes = json.dumps(message.payload).encode()
            encrypted_payload = self.cipher.encrypt(payload_bytes)
            message.payload = {'encrypted': encrypted_payload.decode('utf-8')}
            message.encrypted = True
        return message
    
    def decrypt_message(self, message: MeshMessage) -> MeshMessage:
        """Decrypt message payload"""
        if message.encrypted and 'encrypted' in message.payload:
            encrypted_payload = message.payload['encrypted'].encode()
            decrypted_bytes = self.cipher.decrypt(encrypted_payload)
            message.payload = json.loads(decrypted_bytes.decode())
            message.encrypted = False
        return message
    
    def is_duplicate(self, message: MeshMessage) -> bool:
        """Check if message was already processed (duplicate detection)"""
        current_time = time.time()
        
        # Clean old cache entries
        self.message_cache = {
            msg_id: ts for msg_id, ts in self.message_cache.items()
            if current_time - ts < self.cache_max_age
        }
        
        # Check if message ID exists in cache
        if message.message_id in self.message_cache:
            self.stats['duplicates_filtered'] += 1
            logger.debug(f"Duplicate message filtered: {message.message_id}")
            return True
        
        # Add to cache
        self.message_cache[message.message_id] = current_time
        return False
    
    def should_relay_message(self, message: MeshMessage) -> bool:
        """
        Determine if message should be relayed
        - Check TTL > 0
        - Not a duplicate
        - Not sent by this device
        """
        if message.sender_id == self.device_id:
            return False
        
        if self.is_duplicate(message):
            return False
        
        if not message.should_relay():
            logger.debug(f"Message TTL expired: {message.message_id}")
            return False
        
        return True
    
    def prepare_relay(self, message: MeshMessage) -> MeshMessage:
        """Prepare message for relay by decrementing TTL"""
        message.decrement_ttl()
        self.stats['messages_relayed'] += 1
        logger.info(f"Relaying message {message.message_id} (TTL: {message.ttl}, Hops: {message.hop_count})")
        return message
    
    def enqueue_outgoing(self, message: MeshMessage):
        """Add message to outgoing queue (priority-based)"""
        self.outgoing_queue.append(message)
        # Sort by priority (CRITICAL first)
        self.outgoing_queue.sort(key=lambda m: m.priority.value, reverse=True)
        self.stats['messages_sent'] += 1
        logger.info(f"Message enqueued: {message.message_id} (Priority: {message.priority.name})")
    
    def enqueue_incoming(self, message: MeshMessage):
        """Add received message to incoming queue"""
        if not self.is_duplicate(message):
            self.incoming_queue.append(message)
            self.stats['messages_received'] += 1
            logger.info(f"Message received: {message.message_id} from {message.sender_id}")
    
    def get_next_outgoing(self) -> Optional[MeshMessage]:
        """Get next message from outgoing queue (highest priority first)"""
        if self.outgoing_queue:
            return self.outgoing_queue.pop(0)
        return None
    
    def get_next_incoming(self) -> Optional[MeshMessage]:
        """Get next message from incoming queue"""
        if self.incoming_queue:
            return self.incoming_queue.pop(0)
        return None
    
    def update_routing_table(self, device_id: str, hop_count: int):
        """Update routing table with device info"""
        current_time = time.time()
        
        # Update if new device or better route found
        if device_id not in self.routing_table or self.routing_table[device_id][0] > hop_count:
            self.routing_table[device_id] = (hop_count, current_time)
            logger.debug(f"Routing table updated: {device_id} -> {hop_count} hops")
    
    def get_route_to(self, device_id: str) -> Optional[tuple[int, float]]:
        """Get route information to specific device"""
        return self.routing_table.get(device_id)
    
    def get_statistics(self) -> Dict:
        """Get protocol statistics"""
        return {
            **self.stats,
            'cache_size': len(self.message_cache),
            'outgoing_queue_size': len(self.outgoing_queue),
            'incoming_queue_size': len(self.incoming_queue),
            'known_devices': len(self.routing_table)
        }
    
    def cleanup_routing_table(self, max_age: int = 300):
        """Remove stale entries from routing table"""
        current_time = time.time()
        stale_devices = [
            device_id for device_id, (_, last_seen) in self.routing_table.items()
            if current_time - last_seen > max_age
        ]
        
        for device_id in stale_devices:
            del self.routing_table[device_id]
            logger.debug(f"Removed stale device from routing table: {device_id}")


class MeshNetworkManager:
    """
    High-level manager for mesh network operations
    Combines protocol with network monitoring
    """
    
    def __init__(self):
        self.protocol = MeshProtocol()
        self.is_online = True
        self.listeners: List[callable] = []
        
    def add_listener(self, callback: callable):
        """Add callback for incoming messages"""
        self.listeners.append(callback)
    
    def broadcast_emergency(self, message: str, latitude: float, longitude: float):
        """Broadcast emergency message"""
        msg = self.protocol.create_message(
            message_type=MessageType.EMERGENCY,
            priority=MessagePriority.CRITICAL,
            payload={'message': message, 'type': 'emergency'},
            latitude=latitude,
            longitude=longitude
        )
        self.protocol.enqueue_outgoing(msg)
        logger.warning(f"Emergency broadcast: {message}")
    
    def share_location(self, latitude: float, longitude: float, status: str = "ok"):
        """Share current location with mesh network"""
        msg = self.protocol.create_message(
            message_type=MessageType.LOCATION,
            priority=MessagePriority.LOW,
            payload={'status': status},
            latitude=latitude,
            longitude=longitude
        )
        self.protocol.enqueue_outgoing(msg)
    
    def request_help(self, message: str, latitude: float, longitude: float):
        """Request help from nearby devices"""
        msg = self.protocol.create_message(
            message_type=MessageType.HELP_REQUEST,
            priority=MessagePriority.HIGH,
            payload={'message': message, 'urgent': True},
            latitude=latitude,
            longitude=longitude
        )
        self.protocol.enqueue_outgoing(msg)
        logger.warning(f"Help request: {message}")
    
    def send_heartbeat(self):
        """Send heartbeat to maintain network presence"""
        msg = self.protocol.create_message(
            message_type=MessageType.HEARTBEAT,
            priority=MessagePriority.LOW,
            payload={'online': self.is_online, 'timestamp': time.time()}
        )
        self.protocol.enqueue_outgoing(msg)
    
    def process_incoming_message(self, message: MeshMessage):
        """Process received message and notify listeners"""
        # Decrypt if needed
        if message.encrypted:
            message = self.protocol.decrypt_message(message)
        
        # Add to incoming queue
        self.protocol.enqueue_incoming(message)
        
        # Notify all listeners
        for listener in self.listeners:
            try:
                listener(message)
            except Exception as e:
                logger.error(f"Error in message listener: {e}")
        
        # Relay if appropriate
        if self.protocol.should_relay_message(message):
            relay_msg = self.protocol.prepare_relay(message)
            self.protocol.enqueue_outgoing(relay_msg)
