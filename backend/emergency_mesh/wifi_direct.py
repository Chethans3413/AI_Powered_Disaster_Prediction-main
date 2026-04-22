"""
Wi-Fi Direct Manager
---------------------
Server-side simulation of Wi-Fi Direct peer-to-peer groups for
offline emergency communication (up to ~200m range, ~250 Mbps).

Real Wi-Fi Direct control happens via the browser's experimental
Network APIs or a native helper app. This module maintains group
state and peer roster that the frontend syncs with.
"""

import uuid
import random
from datetime import datetime
from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import Dict, List, Optional, Any
import logging

logger = logging.getLogger(__name__)


class WiFiDirectRole(str, Enum):
    NONE   = "none"       # Not participating
    OWNER  = "owner"      # Group Owner (GO) — acts as soft-AP
    CLIENT = "client"     # Connected client


@dataclass
class WiFiDirectPeer:
    """A peer connected via Wi-Fi Direct."""
    peer_id: str
    name: str
    ip_address: str          # Local IP assigned by GO
    mac_address: str
    connected_at: str        # ISO timestamp
    signal_strength: int     # dBm, typically -40 to -80
    bytes_sent: int = 0
    bytes_received: int = 0
    status: str = "connected"  # connected | disconnected

    def to_dict(self) -> Dict:
        return asdict(self)


class WiFiDirectManager:
    """
    Wi-Fi Direct group manager for offline emergency mesh.
    Supports both Group Owner and Client roles.
    Max 8 clients per group (802.11 standard).
    """

    MAX_CLIENTS = 8

    def __init__(self, device_name: str = "DisasterMesh"):
        self.device_name = device_name
        self.device_id = str(uuid.uuid4())
        self.role: WiFiDirectRole = WiFiDirectRole.NONE
        self.group_name: Optional[str] = None
        self.group_password: Optional[str] = None
        self.group_owner_ip: Optional[str] = None
        self.connected_peers: Dict[str, WiFiDirectPeer] = {}
        self._message_log: List[Dict] = []
        self._stats = {
            "groups_created": 0,
            "groups_joined": 0,
            "messages_broadcast": 0,
            "bytes_transferred": 0,
        }
        # Demo: seed 2 Wi-Fi Direct peers
        self._seed_demo_peers()

    def _seed_demo_peers(self):
        peers = [
            ("DIRECT-AA-EmergencyUnit1", "192.168.49.2", "aa:bb:cc:dd:ee:01", -48),
            ("DIRECT-BB-FieldTeam2",     "192.168.49.3", "aa:bb:cc:dd:ee:02", -61),
        ]
        for name, ip, mac, rssi in peers:
            pid = str(uuid.uuid4())
            self.connected_peers[pid] = WiFiDirectPeer(
                peer_id=pid,
                name=name,
                ip_address=ip,
                mac_address=mac,
                connected_at=datetime.utcnow().isoformat(),
                signal_strength=rssi,
            )

    def create_group(self, password: Optional[str] = None) -> Dict:
        """Become the Group Owner and create a Wi-Fi Direct network."""
        self.role = WiFiDirectRole.OWNER
        self.group_name = f"DisasterMesh-{self.device_id[:6].upper()}"
        self.group_password = password or f"DM{random.randint(10000, 99999)}"
        self.group_owner_ip = "192.168.49.1"
        self._stats["groups_created"] += 1

        logger.info(f"[WiFi-Direct] Group created: {self.group_name}")
        return {
            "status": "created",
            "role": self.role.value,
            "group_name": self.group_name,
            "password": self.group_password,
            "owner_ip": self.group_owner_ip,
            "max_clients": self.MAX_CLIENTS,
            "message": (
                "Wi-Fi Direct group created. Share the group name and password "
                "with nearby devices to build a local emergency mesh."
            ),
        }

    def join_group(self, group_name: str, password: str) -> Dict:
        """Join an existing Wi-Fi Direct group as a client."""
        if self.role == WiFiDirectRole.OWNER:
            return {"status": "error", "message": "Already acting as Group Owner. Leave current group first."}

        self.role = WiFiDirectRole.CLIENT
        self.group_name = group_name
        self.group_password = password
        self.group_owner_ip = "192.168.49.1"
        self._stats["groups_joined"] += 1

        logger.info(f"[WiFi-Direct] Joined group: {group_name}")
        return {
            "status": "joined",
            "role": self.role.value,
            "group_name": group_name,
            "assigned_ip": f"192.168.49.{random.randint(2, 254)}",
            "message": f"Connected to emergency network '{group_name}'",
        }

    def leave_group(self) -> Dict:
        """Leave or dissolve the current Wi-Fi Direct group."""
        old_role = self.role.value
        self.role = WiFiDirectRole.NONE
        self.group_name = None
        self.group_password = None
        self.connected_peers.clear()
        logger.info("[WiFi-Direct] Left group")
        return {"status": "left", "previous_role": old_role}

    def register_peer(self, name: str, mac: str, ip: str, rssi: int = -60) -> WiFiDirectPeer:
        """Called when the frontend reports a new peer connecting."""
        if len(self.connected_peers) >= self.MAX_CLIENTS and self.role == WiFiDirectRole.OWNER:
            raise ValueError(f"Group full (max {self.MAX_CLIENTS} clients)")
        peer = WiFiDirectPeer(
            peer_id=str(uuid.uuid4()),
            name=name,
            ip_address=ip,
            mac_address=mac,
            connected_at=datetime.utcnow().isoformat(),
            signal_strength=rssi,
        )
        self.connected_peers[peer.peer_id] = peer
        logger.info(f"[WiFi-Direct] Peer joined: {name} ({ip})")
        return peer

    async def send_data(self, data: Dict[str, Any]) -> Dict:
        """
        Broadcast data to all connected peers.
        In production, frontend opens TCP sockets to each peer IP.
        This records the intent and returns delivery summary.
        """
        if self.role == WiFiDirectRole.NONE:
            return {
                "success": False,
                "message": "Not connected to any Wi-Fi Direct group",
                "peers_reached": 0,
            }

        payload_bytes = len(str(data).encode())
        reached = len(self.connected_peers)

        for peer in self.connected_peers.values():
            peer.bytes_sent += payload_bytes

        self._stats["messages_broadcast"] += 1
        self._stats["bytes_transferred"] += payload_bytes * reached

        entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "data_type": data.get("type", "unknown"),
            "payload_bytes": payload_bytes,
            "peers_reached": reached,
        }
        self._message_log.append(entry)
        if len(self._message_log) > 100:
            self._message_log.pop(0)

        logger.info(f"[WiFi-Direct] Broadcast '{data.get('type')}' to {reached} peers")
        return {
            "success": True,
            "peers_reached": reached,
            "payload_bytes": payload_bytes,
            "timestamp": entry["timestamp"],
        }

    def get_statistics(self) -> Dict:
        return {
            **self._stats,
            "role": self.role.value,
            "group_name": self.group_name,
            "connected_peers": len(self.connected_peers),
            "peer_list": [p.to_dict() for p in self.connected_peers.values()],
        }
