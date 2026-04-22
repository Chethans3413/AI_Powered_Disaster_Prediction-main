"""
Bluetooth Low Energy (BLE) Mesh Network Implementation
Handles BLE advertising, scanning, and mesh communication
"""

import asyncio
import logging
import time
from typing import Optional, Dict, List, Callable
from dataclasses import dataclass

try:
    from bleak import BleakScanner, BleakClient, BleakAdvertisementData
    from bleak.backends.device import BLEDevice
    BLEAK_AVAILABLE = True
except ImportError:
    BLEAK_AVAILABLE = False
    logger = logging.getLogger(__name__)
    logger.warning("Bleak library not available. BLE mesh will use simulation mode.")

from .mesh_protocol import MeshProtocol, MeshMessage, MessageType, MessagePriority

logger = logging.getLogger(__name__)


@dataclass
class BLEDeviceInfo:
    """Information about discovered BLE device"""
    address: str
    name: Optional[str]
    rssi: int
    last_seen: float
    hop_count: int = 0


class BLEMeshNetwork:
    """
    Bluetooth LE Mesh Network Manager
    Implements flooding-based mesh protocol over BLE
    """
    
    # BLE Service and Characteristic UUIDs for mesh network
    MESH_SERVICE_UUID = "12345678-1234-5678-1234-56789abcdef0"
    MESH_TX_CHAR_UUID = "12345678-1234-5678-1234-56789abcdef1"
    MESH_RX_CHAR_UUID = "12345678-1234-5678-1234-56789abcdef2"
    
    def __init__(self, device_name: str = "DisasterMesh"):
        self.device_name = device_name
        self.protocol = MeshProtocol()
        
        # BLE State
        self.is_scanning = False
        self.is_advertising = False
        self.is_connected = False
        
        # Discovered devices
        self.discovered_devices: Dict[str, BLEDeviceInfo] = {}
        
        # Connected devices (for GATT communication)
        self.connected_devices: Dict[str, BleakClient] = {}
        
        # Message callbacks
        self.message_callbacks: List[Callable] = []
        
        # Statistics
        self.stats = {
            'scan_count': 0,
            'devices_discovered': 0,
            'connections_made': 0,
            'messages_transmitted': 0,
            'messages_received': 0
        }
        
        # Configuration
        self.scan_interval = 0.1  # 100ms active scanning
        self.scan_duty_cycle = 0.1  # 10% duty cycle for battery saving
        self.max_connections = 5
        self.rssi_threshold = -80  # Minimum RSSI for connection attempt
        
        logger.info(f"BLEMeshNetwork initialized: {device_name} (Bleak: {BLEAK_AVAILABLE})")
    
    def add_message_callback(self, callback: Callable):
        """Register callback for received messages"""
        self.message_callbacks.append(callback)
    
    async def start_scanning(self, duration: Optional[float] = None):
        """
        Start BLE scanning to discover nearby mesh devices
        
        Args:
            duration: Scan duration in seconds (None for continuous)
        """
        if not BLEAK_AVAILABLE:
            logger.warning("BLE scanning not available (bleak not installed)")
            return
        
        self.is_scanning = True
        logger.info("Starting BLE mesh scanning...")
        
        try:
            if duration:
                # Scan for specific duration
                devices = await BleakScanner.discover(timeout=duration)
                for device in devices:
                    self._process_discovered_device(device)
                self.stats['scan_count'] += 1
            else:
                # Continuous scanning with duty cycle
                while self.is_scanning:
                    # Active scan period
                    devices = await BleakScanner.discover(timeout=self.scan_interval)
                    for device in devices:
                        self._process_discovered_device(device)
                    
                    self.stats['scan_count'] += 1
                    
                    # Sleep period (duty cycle)
                    sleep_time = self.scan_interval * (1 / self.scan_duty_cycle - 1)
                    await asyncio.sleep(sleep_time)
        
        except Exception as e:
            logger.error(f"BLE scanning error: {e}")
        finally:
            self.is_scanning = False
            logger.info("BLE scanning stopped")
    
    def _process_discovered_device(self, device: 'BLEDevice'):
        """Process discovered BLE device"""
        address = device.address
        name = device.name or "Unknown"
        rssi = getattr(device, 'rssi', -100)
        
        # Update or add device info
        if address not in self.discovered_devices:
            self.discovered_devices[address] = BLEDeviceInfo(
                address=address,
                name=name,
                rssi=rssi,
                last_seen=time.time()
            )
            self.stats['devices_discovered'] += 1
            logger.info(f"Discovered BLE device: {name} ({address}) RSSI: {rssi}")
        else:
            # Update existing device
            self.discovered_devices[address].rssi = rssi
            self.discovered_devices[address].last_seen = time.time()
    
    async def connect_to_device(self, address: str) -> bool:
        """
        Connect to a specific BLE device for GATT communication
        
        Args:
            address: BLE device address (MAC)
        
        Returns:
            True if connection successful
        """
        if not BLEAK_AVAILABLE:
            logger.warning("BLE connection not available")
            return False
        
        if address in self.connected_devices:
            logger.debug(f"Already connected to {address}")
            return True
        
        if len(self.connected_devices) >= self.max_connections:
            logger.warning("Max connections reached")
            return False
        
        try:
            logger.info(f"Connecting to BLE device: {address}")
            client = BleakClient(address)
            await client.connect(timeout=10.0)
            
            if client.is_connected:
                self.connected_devices[address] = client
                self.stats['connections_made'] += 1
                logger.info(f"Connected to {address}")
                
                # Subscribe to mesh RX characteristic for receiving messages
                await self._subscribe_to_messages(client)
                
                return True
            else:
                logger.warning(f"Failed to connect to {address}")
                return False
        
        except Exception as e:
            logger.error(f"Connection error to {address}: {e}")
            return False
    
    async def _subscribe_to_messages(self, client: BleakClient):
        """Subscribe to mesh network characteristic for receiving messages"""
        try:
            # Enable notifications on RX characteristic
            await client.start_notify(
                self.MESH_RX_CHAR_UUID,
                self._handle_notification
            )
            logger.debug(f"Subscribed to messages from {client.address}")
        except Exception as e:
            logger.error(f"Failed to subscribe to notifications: {e}")
    
    def _handle_notification(self, sender: int, data: bytearray):
        """Handle incoming BLE notification (received mesh message)"""
        try:
            # Parse message
            message = MeshMessage.from_bytes(bytes(data))
            self.stats['messages_received'] += 1
            
            logger.info(f"Received mesh message: {message.message_id} from {message.sender_id}")
            
            # Process message through protocol
            if self.protocol.should_relay_message(message):
                # Relay to other devices
                relay_msg = self.protocol.prepare_relay(message)
                asyncio.create_task(self.broadcast_message(relay_msg))
            
            # Notify callbacks
            for callback in self.message_callbacks:
                try:
                    callback(message)
                except Exception as e:
                    logger.error(f"Error in message callback: {e}")
        
        except Exception as e:
            logger.error(f"Failed to handle notification: {e}")
    
    async def broadcast_message(self, message: MeshMessage):
        """
        Broadcast message to all connected devices
        
        Args:
            message: MeshMessage to broadcast
        """
        message_bytes = message.to_bytes()
        
        # Limit message size (BLE has 512 byte limit for characteristics)
        if len(message_bytes) > 512:
            logger.warning(f"Message too large ({len(message_bytes)} bytes), truncating")
            message_bytes = message_bytes[:512]
        
        # Send to all connected devices
        disconnected = []
        for address, client in self.connected_devices.items():
            try:
                if client.is_connected:
                    await client.write_gatt_char(
                        self.MESH_TX_CHAR_UUID,
                        message_bytes,
                        response=False  # No acknowledgement for broadcast
                    )
                    self.stats['messages_transmitted'] += 1
                    logger.debug(f"Broadcasted message to {address}")
                else:
                    disconnected.append(address)
            except Exception as e:
                logger.error(f"Failed to send message to {address}: {e}")
                disconnected.append(address)
        
        # Clean up disconnected devices
        for address in disconnected:
            await self.disconnect_device(address)
    
    async def send_message_to(self, address: str, message: MeshMessage):
        """Send message to specific device"""
        if address not in self.connected_devices:
            logger.warning(f"Not connected to {address}")
            return False
        
        client = self.connected_devices[address]
        
        try:
            message_bytes = message.to_bytes()
            await client.write_gatt_char(
                self.MESH_TX_CHAR_UUID,
                message_bytes,
                response=True  # Request acknowledgement for unicast
            )
            self.stats['messages_transmitted'] += 1
            logger.info(f"Sent message to {address}")
            return True
        except Exception as e:
            logger.error(f"Failed to send message to {address}: {e}")
            return False
    
    async def disconnect_device(self, address: str):
        """Disconnect from specific device"""
        if address in self.connected_devices:
            try:
                client = self.connected_devices[address]
                await client.disconnect()
                del self.connected_devices[address]
                logger.info(f"Disconnected from {address}")
            except Exception as e:
                logger.error(f"Error disconnecting from {address}: {e}")
    
    async def disconnect_all(self):
        """Disconnect from all devices"""
        addresses = list(self.connected_devices.keys())
        for address in addresses:
            await self.disconnect_device(address)
    
    def stop_scanning(self):
        """Stop BLE scanning"""
        self.is_scanning = False
    
    async def auto_connect_nearby(self):
        """Automatically connect to nearby mesh devices"""
        current_time = time.time()
        
        # Find devices seen recently with good signal
        candidates = [
            device for device in self.discovered_devices.values()
            if (current_time - device.last_seen < 30 and
                device.rssi > self.rssi_threshold and
                device.address not in self.connected_devices)
        ]
        
        # Sort by RSSI (strongest signal first)
        candidates.sort(key=lambda d: d.rssi, reverse=True)
        
        # Connect to best candidates up to max_connections
        for device in candidates[:self.max_connections - len(self.connected_devices)]:
            await self.connect_to_device(device.address)
    
    def cleanup_stale_devices(self, max_age: int = 60):
        """Remove devices not seen recently"""
        current_time = time.time()
        stale = [
            address for address, device in self.discovered_devices.items()
            if current_time - device.last_seen > max_age
        ]
        
        for address in stale:
            del self.discovered_devices[address]
            logger.debug(f"Removed stale device: {address}")
    
    def get_nearby_devices(self, max_age: int = 30) -> List[BLEDeviceInfo]:
        """Get list of nearby devices seen recently"""
        current_time = time.time()
        return [
            device for device in self.discovered_devices.values()
            if current_time - device.last_seen < max_age
        ]
    
    def get_statistics(self) -> Dict:
        """Get network statistics"""
        return {
            **self.stats,
            'is_scanning': self.is_scanning,
            'is_advertising': self.is_advertising,
            'devices_discovered': len(self.discovered_devices),
            'connected_devices': len(self.connected_devices),
            'protocol_stats': self.protocol.get_statistics()
        }
    
    async def send_emergency_broadcast(self, message: str, latitude: float, longitude: float):
        """Send emergency broadcast through mesh network"""
        mesh_msg = self.protocol.create_message(
            message_type=MessageType.EMERGENCY,
            priority=MessagePriority.CRITICAL,
            payload={'message': message, 'type': 'emergency'},
            latitude=latitude,
            longitude=longitude
        )
        
        await self.broadcast_message(mesh_msg)
        logger.warning(f"Emergency broadcast: {message}")
    
    async def run_mesh_node(self):
        """
        Run as mesh node (continuous scanning + auto-connect + message relay)
        Main loop for mesh network operation
        """
        logger.info("Starting mesh node operation...")
        
        # Start scanning task
        scan_task = asyncio.create_task(self.start_scanning())
        
        try:
            while True:
                # Auto-connect to nearby devices
                await self.auto_connect_nearby()
                
                # Process outgoing messages from protocol queue
                while True:
                    msg = self.protocol.get_next_outgoing()
                    if msg is None:
                        break
                    await self.broadcast_message(msg)
                
                # Cleanup stale devices
                self.cleanup_stale_devices()
                
                # Send heartbeat every 30 seconds
                await self.protocol.send_heartbeat()
                
                # Wait before next iteration
                await asyncio.sleep(5)
        
        except asyncio.CancelledError:
            logger.info("Mesh node operation cancelled")
        except Exception as e:
            logger.error(f"Error in mesh node operation: {e}")
        finally:
            # Cleanup
            self.stop_scanning()
            await self.disconnect_all()
            await scan_task
