"""
WiFi Direct (P2P) Manager for high-bandwidth mesh communication
Implements WiFi Direct group formation and data transfer
"""

import asyncio
import logging
import socket
import json
import time
from typing import Optional, Dict, List, Callable
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)


class P2PRole(Enum):
    """WiFi Direct P2P roles"""
    GROUP_OWNER = "group_owner"
    CLIENT = "client"
    NONE = "none"


@dataclass
class P2PDevice:
    """WiFi Direct peer device info"""
    device_id: str
    device_name: str
    ip_address: Optional[str] = None
    role: P2PRole = P2PRole.NONE
    battery_level: int = 100
    signal_strength: int = 0
    capabilities: Dict = None
    
    def compute_suitability_score(self) -> float:
        """
        Compute suitability score for group owner selection
        Based on: battery (40%), signal (30%), capabilities (30%)
        """
        battery_score = self.battery_level / 100.0 * 0.4
        signal_score = (self.signal_strength + 100) / 100.0 * 0.3  # Normalize RSSI
        capability_score = 0.3  # Simplified
        
        return battery_score + signal_score + capability_score


class WiFiDirectManager:
    """
    WiFi Direct (P2P) Manager
    Handles group formation, data transfer, and peer discovery
    """
    
    def __init__(self, device_name: str = "DisasterMesh"):
        self.device_name = device_name
        self.device_id = f"P2P-{int(time.time())}"
        
        # P2P State
        self.role = P2PRole.NONE
        self.group_owner_ip: Optional[str] = None
        self.group_ssid: Optional[str] = None
        self.group_passphrase: Optional[str] = None
        
        # Discovered peers
        self.discovered_peers: Dict[str, P2PDevice] = {}
        
        # Connected peers
        self.connected_peers: Dict[str, P2PDevice] = {}
        
        # Socket for communication
        self.server_socket: Optional[socket.socket] = None
        self.client_sockets: Dict[str, socket.socket] = {}
        
        # Callbacks
        self.data_callbacks: List[Callable] = []
        
        # Statistics
        self.stats = {
            'groups_formed': 0,
            'connections_made': 0,
            'bytes_sent': 0,
            'bytes_received': 0,
            'messages_transferred': 0
        }
        
        # Configuration
        self.port = 8888
        self.buffer_size = 65536  # 64KB for high-bandwidth transfer
        self.battery_level = 100
        self.signal_strength = -50
        
        logger.info(f"WiFiDirectManager initialized: {device_name}")
    
    def add_data_callback(self, callback: Callable):
        """Register callback for received data"""
        self.data_callbacks.append(callback)
    
    async def discover_peers(self, duration: int = 10) -> List[P2PDevice]:
        """
        Discover WiFi Direct peers
        
        Args:
            duration: Discovery duration in seconds
        
        Returns:
            List of discovered peers
        """
        logger.info(f"Starting WiFi Direct peer discovery ({duration}s)...")
        
        # Platform-specific implementation would go here
        # For now, simulate discovery
        
        # In real implementation, would use:
        # - Android: WifiP2pManager.discoverPeers()
        # - Linux: wpa_cli p2p_find
        # - Windows: Native WiFi API
        
        await asyncio.sleep(duration)
        
        # Return discovered peers
        peers = list(self.discovered_peers.values())
        logger.info(f"Discovered {len(peers)} WiFi Direct peers")
        return peers
    
    async def elect_group_owner(self, peers: List[P2PDevice]) -> P2PDevice:
        """
        Elect group owner based on suitability scores
        
        Args:
            peers: List of available peers including self
        
        Returns:
            Elected group owner
        """
        # Add self to candidates
        self_device = P2PDevice(
            device_id=self.device_id,
            device_name=self.device_name,
            battery_level=self.battery_level,
            signal_strength=self.signal_strength,
            capabilities={'throughput': 'high', 'processing': 'medium'}
        )
        
        candidates = peers + [self_device]
        
        # Compute suitability scores
        scores = {peer.device_id: peer.compute_suitability_score() for peer in candidates}
        
        # Log scores
        for device_id, score in scores.items():
            logger.debug(f"Suitability score for {device_id}: {score:.3f}")
        
        # Select device with highest score
        group_owner_id = max(scores, key=scores.get)
        group_owner = next(p for p in candidates if p.device_id == group_owner_id)
        
        logger.info(f"Group owner elected: {group_owner.device_name} ({group_owner_id})")
        
        return group_owner
    
    async def create_group(self) -> bool:
        """
        Create WiFi Direct group (become group owner)
        
        Returns:
            True if group created successfully
        """
        try:
            logger.info("Creating WiFi Direct group...")
            
            # Set role
            self.role = P2PRole.GROUP_OWNER
            
            # Generate group credentials
            self.group_ssid = f"DIRECT-{self.device_name[:8]}"
            self.group_passphrase = f"mesh{int(time.time())}"
            
            # Get local IP (would be P2P interface IP in real implementation)
            self.group_owner_ip = self._get_local_ip()
            
            # Start TCP server for incoming connections
            await self._start_server()
            
            self.stats['groups_formed'] += 1
            
            logger.info(f"WiFi Direct group created: {self.group_ssid}")
            logger.info(f"Group owner IP: {self.group_owner_ip}")
            
            return True
        
        except Exception as e:
            logger.error(f"Failed to create group: {e}")
            return False
    
    async def join_group(self, group_owner: P2PDevice) -> bool:
        """
        Join WiFi Direct group as client
        
        Args:
            group_owner: Group owner device info
        
        Returns:
            True if joined successfully
        """
        try:
            logger.info(f"Joining WiFi Direct group owned by {group_owner.device_name}...")
            
            # Set role
            self.role = P2PRole.CLIENT
            self.group_owner_ip = group_owner.ip_address
            
            # Connect to group owner
            await self._connect_to_group_owner()
            
            logger.info(f"Joined group, connected to {self.group_owner_ip}")
            
            return True
        
        except Exception as e:
            logger.error(f"Failed to join group: {e}")
            return False
    
    async def _start_server(self):
        """Start TCP server for incoming connections (group owner)"""
        try:
            self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_socket.bind(('0.0.0.0', self.port))
            self.server_socket.listen(5)
            self.server_socket.setblocking(False)
            
            logger.info(f"TCP server started on port {self.port}")
            
            # Start accepting connections
            asyncio.create_task(self._accept_connections())
        
        except Exception as e:
            logger.error(f"Failed to start server: {e}")
    
    async def _accept_connections(self):
        """Accept incoming client connections"""
        loop = asyncio.get_event_loop()
        
        while self.server_socket:
            try:
                # Accept connection (non-blocking)
                client_socket, address = await loop.sock_accept(self.server_socket)
                
                client_ip = address[0]
                logger.info(f"Client connected: {client_ip}")
                
                # Handle client in separate task
                asyncio.create_task(self._handle_client(client_socket, client_ip))
                
                self.stats['connections_made'] += 1
            
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error accepting connection: {e}")
                await asyncio.sleep(1)
    
    async def _handle_client(self, client_socket: socket.socket, client_ip: str):
        """Handle communication with connected client"""
        loop = asyncio.get_event_loop()
        
        try:
            while True:
                # Receive data
                data = await loop.sock_recv(client_socket, self.buffer_size)
                
                if not data:
                    break
                
                self.stats['bytes_received'] += len(data)
                self.stats['messages_transferred'] += 1
                
                # Process received data
                await self._process_received_data(data, client_ip)
        
        except Exception as e:
            logger.error(f"Error handling client {client_ip}: {e}")
        finally:
            client_socket.close()
            logger.info(f"Client disconnected: {client_ip}")
    
    async def _connect_to_group_owner(self):
        """Connect to group owner (as client)"""
        try:
            client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            client_socket.setblocking(False)
            
            loop = asyncio.get_event_loop()
            await loop.sock_connect(client_socket, (self.group_owner_ip, self.port))
            
            self.client_sockets[self.group_owner_ip] = client_socket
            
            logger.info(f"Connected to group owner: {self.group_owner_ip}")
            
            # Start receiving data
            asyncio.create_task(self._receive_from_server(client_socket))
        
        except Exception as e:
            logger.error(f"Failed to connect to group owner: {e}")
    
    async def _receive_from_server(self, client_socket: socket.socket):
        """Receive data from group owner"""
        loop = asyncio.get_event_loop()
        
        try:
            while True:
                data = await loop.sock_recv(client_socket, self.buffer_size)
                
                if not data:
                    break
                
                self.stats['bytes_received'] += len(data)
                self.stats['messages_transferred'] += 1
                
                await self._process_received_data(data, self.group_owner_ip)
        
        except Exception as e:
            logger.error(f"Error receiving from server: {e}")
        finally:
            client_socket.close()
    
    async def _process_received_data(self, data: bytes, sender_ip: str):
        """Process received data and notify callbacks"""
        try:
            # Try to decode as JSON
            json_data = json.loads(data.decode('utf-8'))
            
            logger.debug(f"Received message from {sender_ip}: {json_data.get('type', 'unknown')}")
            
            # Notify callbacks
            for callback in self.data_callbacks:
                try:
                    callback(json_data, sender_ip)
                except Exception as e:
                    logger.error(f"Error in data callback: {e}")
        
        except json.JSONDecodeError:
            logger.warning("Received non-JSON data")
        except Exception as e:
            logger.error(f"Error processing received data: {e}")
    
    async def send_data(self, data: Dict, target_ip: Optional[str] = None):
        """
        Send data through WiFi Direct connection
        
        Args:
            data: Dictionary to send (will be JSON encoded)
            target_ip: Target IP (None to broadcast to all)
        """
        try:
            # Encode data
            json_data = json.dumps(data).encode('utf-8')
            
            loop = asyncio.get_event_loop()
            
            if self.role == P2PRole.GROUP_OWNER:
                # Broadcast to all clients
                for client_socket in self.client_sockets.values():
                    await loop.sock_sendall(client_socket, json_data)
                
                self.stats['bytes_sent'] += len(json_data) * len(self.client_sockets)
            
            elif self.role == P2PRole.CLIENT:
                # Send to group owner
                if self.group_owner_ip in self.client_sockets:
                    client_socket = self.client_sockets[self.group_owner_ip]
                    await loop.sock_sendall(client_socket, json_data)
                    self.stats['bytes_sent'] += len(json_data)
            
            logger.debug(f"Sent {len(json_data)} bytes")
        
        except Exception as e:
            logger.error(f"Failed to send data: {e}")
    
    async def transfer_file(self, file_path: str, target_ip: Optional[str] = None):
        """
        Transfer file through WiFi Direct (high bandwidth)
        
        Args:
            file_path: Path to file to transfer
            target_ip: Target IP (None to broadcast)
        """
        try:
            with open(file_path, 'rb') as f:
                file_data = f.read()
            
            # Send file metadata
            metadata = {
                'type': 'file_transfer',
                'filename': file_path.split('/')[-1],
                'size': len(file_data),
                'timestamp': time.time()
            }
            
            await self.send_data(metadata, target_ip)
            
            # Send file data in chunks
            chunk_size = 32768  # 32KB chunks
            for i in range(0, len(file_data), chunk_size):
                chunk = file_data[i:i + chunk_size]
                await self.send_data({'type': 'file_chunk', 'data': chunk.hex()}, target_ip)
            
            # Send completion message
            await self.send_data({'type': 'file_complete'}, target_ip)
            
            logger.info(f"File transferred: {file_path} ({len(file_data)} bytes)")
        
        except Exception as e:
            logger.error(f"Failed to transfer file: {e}")
    
    async def dissolve_group(self):
        """Dissolve WiFi Direct group"""
        logger.info("Dissolving WiFi Direct group...")
        
        # Close all connections
        for client_socket in self.client_sockets.values():
            client_socket.close()
        self.client_sockets.clear()
        
        # Close server
        if self.server_socket:
            self.server_socket.close()
            self.server_socket = None
        
        # Reset state
        self.role = P2PRole.NONE
        self.group_owner_ip = None
        self.group_ssid = None
        self.group_passphrase = None
        
        logger.info("Group dissolved")
    
    def _get_local_ip(self) -> str:
        """Get local IP address"""
        try:
            # Create socket to determine local IP
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            local_ip = s.getsockname()[0]
            s.close()
            return local_ip
        except Exception:
            return "127.0.0.1"
    
    def get_statistics(self) -> Dict:
        """Get WiFi Direct statistics"""
        return {
            **self.stats,
            'role': self.role.value,
            'connected_peers': len(self.connected_peers),
            'discovered_peers': len(self.discovered_peers),
            'group_owner_ip': self.group_owner_ip
        }
