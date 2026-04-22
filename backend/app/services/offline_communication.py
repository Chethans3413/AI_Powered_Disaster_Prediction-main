"""
Offline Communication Service
Handles Bluetooth and Wi-Fi Direct communication when internet is unavailable
"""

import asyncio
import json
import uuid
from typing import Dict, List, Optional, Set
from datetime import datetime, timedelta
from pydantic import BaseModel
import logging

logger = logging.getLogger(__name__)


class OfflineMessage(BaseModel):
    """Offline message structure"""
    message_id: str
    sender_id: str
    message_type: str  # location, emergency, status, help_request
    content: Dict
    timestamp: datetime
    priority: str  # critical, high, medium, low
    ttl_hops: int  # Time to live in hops for mesh network
    recipients: Optional[List[str]] = None


class DeviceInfo(BaseModel):
    """Information about nearby devices"""
    device_id: str
    device_name: str
    signal_strength: int  # RSSI value
    last_seen: datetime
    location: Optional[Dict[str, float]]
    status: str  # online, offline, emergency


class MeshNetwork:
    """Mesh network manager for offline communication"""
    
    def __init__(self):
        self.device_id = str(uuid.uuid4())
        self.nearby_devices: Dict[str, DeviceInfo] = {}
        self.message_cache: Dict[str, OfflineMessage] = {}
        self.sent_messages: Set[str] = set()
        self.received_messages: Set[str] = set()
        
    async def discover_nearby_devices(self, scan_duration_seconds: int = 0.5) -> List[DeviceInfo]:
        """
        Discover nearby devices via Bluetooth/Wi-Fi Direct
        In production, this would use actual BLE or Wi-Fi Direct APIs
        """
        logger.info(f"Scanning for nearby devices (fast mode: {scan_duration_seconds}s)...")
        
        # Simulate device discovery with minimal delay
        # In production: Use platform-specific BLE/Wi-Fi Direct APIs in background
        await asyncio.sleep(scan_duration_seconds)
        
        # Mock discovered devices
        discovered = []
        for i in range(3):  # Simulate finding 3 devices
            device = DeviceInfo(
                device_id=str(uuid.uuid4()),
                device_name=f"Device_{i+1}",
                signal_strength=-60 + (i * 10),  # RSSI in dBm
                last_seen=datetime.utcnow(),
                location=None,
                status="online"
            )
            discovered.append(device)
            self.nearby_devices[device.device_id] = device
        
        return discovered
    
    async def send_emergency_broadcast(
        self,
        location: Dict[str, float],
        emergency_type: str,
        details: str
    ) -> Dict:
        """
        Broadcast emergency message to all nearby devices
        """
        message = OfflineMessage(
            message_id=str(uuid.uuid4()),
            sender_id=self.device_id,
            message_type="emergency",
            content={
                "location": location,
                "emergency_type": emergency_type,
                "details": details,
                "requires_immediate_help": True
            },
            timestamp=datetime.utcnow(),
            priority="critical",
            ttl_hops=10,  # Can be relayed up to 10 times
            recipients=None  # Broadcast to all
        )
        
        # Store in cache
        self.message_cache[message.message_id] = message
        self.sent_messages.add(message.message_id)
        
        # Simulate sending to nearby devices
        delivered_count = await self._relay_message(message)
        
        return {
            "message_id": message.message_id,
            "status": "broadcast",
            "devices_reached": delivered_count,
            "timestamp": message.timestamp
        }
    
    async def send_location_update(
        self,
        location: Dict[str, float],
        status: str = "safe"
    ) -> Dict:
        """Send location update to mesh network"""
        
        message = OfflineMessage(
            message_id=str(uuid.uuid4()),
            sender_id=self.device_id,
            message_type="location",
            content={
                "location": location,
                "status": status,
                "battery_level": 75,  # Would get from device
                "signal_available": False
            },
            timestamp=datetime.utcnow(),
            priority="medium",
            ttl_hops=5,
            recipients=None
        )
        
        self.message_cache[message.message_id] = message
        self.sent_messages.add(message.message_id)
        
        delivered_count = await self._relay_message(message)
        
        return {
            "message_id": message.message_id,
            "status": "sent",
            "devices_reached": delivered_count
        }
    
    async def _relay_message(self, message: OfflineMessage) -> int:
        """
        Relay message through mesh network
        """
        if message.ttl_hops <= 0:
            return 0
        
        delivered = 0
        for device_id, device in self.nearby_devices.items():
            # Simulate message delivery based on signal strength
            if device.signal_strength > -80:  # Good signal
                delivered += 1
                logger.info(f"Message relayed to {device.device_name}")
        
        return delivered
    
    async def receive_messages(self) -> List[OfflineMessage]:
        """
        Receive messages from mesh network
        """
        # Simulate receiving messages
        received = []
        
        # Check for new messages (in production, listen to BLE/Wi-Fi)
        for message_id, message in self.message_cache.items():
            if (message_id not in self.received_messages and 
                message.sender_id != self.device_id):
                received.append(message)
                self.received_messages.add(message_id)
        
        return received
    
    async def request_help(
        self,
        location: Dict[str, float],
        help_type: str,
        description: str
    ) -> Dict:
        """Send help request through mesh network"""
        
        message = OfflineMessage(
            message_id=str(uuid.uuid4()),
            sender_id=self.device_id,
            message_type="help_request",
            content={
                "location": location,
                "help_type": help_type,
                "description": description,
                "urgency": "high",
                "timestamp": datetime.utcnow().isoformat()
            },
            timestamp=datetime.utcnow(),
            priority="high",
            ttl_hops=10,
            recipients=None
        )
        
        self.message_cache[message.message_id] = message
        self.sent_messages.add(message.message_id)
        
        delivered_count = await self._relay_message(message)
        
        return {
            "message_id": message.message_id,
            "status": "help_requested",
            "devices_reached": delivered_count,
            "message": "Help request sent through mesh network"
        }
    
    def get_network_status(self) -> Dict:
        """Get current mesh network status"""
        
        active_devices = [
            device for device in self.nearby_devices.values()
            if (datetime.utcnow() - device.last_seen).seconds < 60
        ]
        
        return {
            "device_id": self.device_id,
            "connected_devices": len(active_devices),
            "total_devices_seen": len(self.nearby_devices),
            "messages_sent": len(self.sent_messages),
            "messages_received": len(self.received_messages),
            "network_health": "good" if len(active_devices) > 0 else "isolated",
            "active_devices": [
                {
                    "name": d.device_name,
                    "signal_strength": d.signal_strength,
                    "status": d.status
                }
                for d in active_devices
            ]
        }


class WiFiDirectService:
    """Wi-Fi Direct communication service"""
    
    def __init__(self):
        self.group_name = "EmergencyNetwork"
        self.connected_peers: Dict[str, Dict] = {}
        
    async def create_group(self) -> Dict:
        """Create Wi-Fi Direct group for local communication"""
        
        logger.info("Creating Wi-Fi Direct group...")
        
        # In production: Use platform APIs to create Wi-Fi Direct group
        return {
            "status": "created",
            "group_name": self.group_name,
            "password": "emergency123",  # Would generate secure password
            "max_clients": 8,
            "message": "Wi-Fi Direct group created. Others can join to communicate offline."
        }
    
    async def join_group(self, group_name: str, password: str) -> Dict:
        """Join existing Wi-Fi Direct group"""
        
        logger.info(f"Joining Wi-Fi Direct group: {group_name}")
        
        # Simulate joining
        return {
            "status": "joined",
            "group_name": group_name,
            "connected_peers": len(self.connected_peers),
            "message": "Connected to emergency network"
        }
    
    async def broadcast_message(self, message: str, data: Dict) -> Dict:
        """Broadcast message to all connected peers"""
        
        for peer_id, peer in self.connected_peers.items():
            logger.info(f"Sending to peer: {peer['name']}")
        
        return {
            "status": "broadcast",
            "peers_reached": len(self.connected_peers),
            "message": "Message broadcast to all connected devices"
        }


class BluetoothService:
    """Bluetooth LE service for short-range communication"""
    
    def __init__(self):
        self.service_uuid = "emergency-alert-service"
        self.characteristics = {}
        
    async def advertise_emergency(self, location: Dict, message: str) -> Dict:
        """Advertise emergency through Bluetooth beacon"""
        
        logger.info("Broadcasting emergency via Bluetooth...")
        
        # In production: Use BLE advertising APIs
        advertisement_data = {
            "type": "emergency",
            "location": location,
            "message": message,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        return {
            "status": "advertising",
            "message": "Emergency broadcast active",
            "range_meters": 100,
            "data": advertisement_data
        }
    
    async def scan_for_emergencies(self, duration_seconds: int = 10) -> List[Dict]:
        """Scan for emergency broadcasts from other devices"""
        
        logger.info(f"Scanning for emergency broadcasts...")
        await asyncio.sleep(duration_seconds)
        
        # Simulate finding emergency broadcasts
        found_emergencies = []
        
        # Would actually scan BLE advertisements in production
        return found_emergencies


# Global instances
mesh_network = MeshNetwork()
wifi_direct_service = WiFiDirectService()
bluetooth_service = BluetoothService()
