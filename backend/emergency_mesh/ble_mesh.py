"""
BLE Mesh Network
-----------------
Server-side simulation of a Bluetooth Low Energy mesh network.

Real BLE hardware control happens in the browser via Web Bluetooth API.
This module maintains peer state, message queues, and RSSI-based delivery
simulation that the frontend syncs with via REST/WebSocket.
"""

import uuid
import random
from datetime import datetime, timedelta
from dataclasses import dataclass, field, asdict
from typing import Dict, List, Optional
import logging

from .mesh_protocol import MeshMessage, MessagePriority

logger = logging.getLogger(__name__)

# Alias for convenience
MeshPriority = MessagePriority


@dataclass
class BLEDevice:
    """A discovered BLE-capable peer device."""
    address: str               # MAC-like unique address
    name: str
    rssi: int                  # Signal strength dBm (e.g. -60)
    last_seen: str             # ISO timestamp
    hop_count: int = 1         # How many hops away this device is
    is_mesh_node: bool = True  # Supports disaster-mesh protocol
    location: Optional[Dict[str, float]] = None
    status: str = "online"     # online | offline | emergency

    def to_dict(self) -> Dict:
        return asdict(self)

    @property
    def signal_quality(self) -> str:
        if self.rssi >= -60:
            return "excellent"
        elif self.rssi >= -70:
            return "good"
        elif self.rssi >= -80:
            return "fair"
        return "poor"

    def is_reachable(self) -> bool:
        """Whether signal strength is good enough for reliable delivery."""
        return self.rssi > -85

    def is_stale(self, max_age_seconds: int = 120) -> bool:
        try:
            seen = datetime.fromisoformat(self.last_seen)
            return (datetime.utcnow() - seen).total_seconds() > max_age_seconds
        except Exception:
            return True


class BLEMeshNetwork:
    """
    BLE Mesh manager — maintains discovered peer state and simulates
    message broadcast with RSSI-based delivery probability.

    Frontend responsibilities (Web Bluetooth API):
      - Actual BLE scan/advertise
      - POST /mesh/peer-update  when a new peer is seen
      - POST /mesh/message-received  when a peer forwards a message

    This class maintains server state only.
    """

    def __init__(self, device_name: str = "DisasterMesh"):
        self.device_name = device_name
        self.device_address = ":".join(
            [f"{random.randint(0, 255):02X}" for _ in range(6)]
        )
        self.connected_devices: Dict[str, BLEDevice] = {}
        self.is_scanning: bool = False
        self._broadcast_log: List[Dict] = []
        self._stats = {
            "broadcasts": 0,
            "deliveries": 0,
            "failures": 0,
            "peers_seen": 0,
        }
        # Seed 3 simulated peers so the UI shows life immediately
        self._seed_demo_peers()

    def _seed_demo_peers(self):
        """Create 3 simulated nearby devices for demo purposes."""
        demo = [
            ("A1:B2:C3:D4:E5:F6", "Rescue-Team-1", -55),
            ("B2:C3:D4:E5:F6:A1", "Volunteer-Unit-2", -68),
            ("C3:D4:E5:F6:A1:B2", "MedKit-Node-3", -75),
        ]
        for addr, name, rssi in demo:
            self.connected_devices[addr] = BLEDevice(
                address=addr,
                name=name,
                rssi=rssi,
                last_seen=datetime.utcnow().isoformat(),
                status="online",
            )
        self._stats["peers_seen"] = len(demo)

    def register_peer(
        self,
        address: str,
        name: str,
        rssi: int,
        location: Optional[Dict[str, float]] = None,
        status: str = "online",
    ) -> BLEDevice:
        """Register or refresh a peer device (called when frontend reports discovery)."""
        device = BLEDevice(
            address=address,
            name=name,
            rssi=rssi,
            last_seen=datetime.utcnow().isoformat(),
            location=location,
            status=status,
        )
        is_new = address not in self.connected_devices
        self.connected_devices[address] = device
        if is_new:
            self._stats["peers_seen"] += 1
            logger.info(f"[BLE] New peer: {name} ({address}) RSSI={rssi}")
        return device

    def remove_stale_peers(self, max_age_seconds: int = 120):
        """Evict peers not seen within the time window."""
        stale = [
            addr for addr, dev in self.connected_devices.items()
            if dev.is_stale(max_age_seconds)
        ]
        for addr in stale:
            logger.debug(f"[BLE] Evicting stale peer: {addr}")
            del self.connected_devices[addr]

    async def broadcast_message(self, message: MeshMessage) -> Dict:
        """
        Simulate broadcasting a MeshMessage to all connected peers.
        Delivery probability is based on RSSI signal quality.
        """
        self.is_scanning = False
        self.remove_stale_peers()

        delivered_to: List[str] = []
        failed: List[str] = []

        for addr, device in self.connected_devices.items():
            if message.is_expired():
                logger.debug(f"[BLE] Message TTL expired, not relaying to {device.name}")
                failed.append(addr)
                continue

            # RSSI-based delivery probability
            delivery_prob = max(0.0, min(1.0, (device.rssi + 90) / 40))
            import random as _r
            if _r.random() < delivery_prob:
                delivered_to.append(addr)
                logger.info(
                    f"[BLE] Delivered msg={message.message_id[:8]} "
                    f"to {device.name} (RSSI={device.rssi}, p={delivery_prob:.0%})"
                )
            else:
                failed.append(addr)

        self._stats["broadcasts"] += 1
        self._stats["deliveries"] += len(delivered_to)
        self._stats["failures"] += len(failed)

        result = {
            "message_id": message.message_id,
            "broadcast_at": datetime.utcnow().isoformat(),
            "peers_targeted": len(self.connected_devices),
            "delivered": len(delivered_to),
            "failed": len(failed),
            "delivered_to": delivered_to,
        }
        self._broadcast_log.append(result)
        if len(self._broadcast_log) > 100:
            self._broadcast_log.pop(0)
        return result

    def start_scanning(self, duration: Optional[int] = None):
        """Mark BLE as scanning (actual scanning is done by Web Bluetooth in the browser)."""
        self.is_scanning = True
        logger.info(f"[BLE] Scan started (duration={duration or 'continuous'}s)")

    def stop_scanning(self):
        self.is_scanning = False
        logger.info("[BLE] Scan stopped")

    def get_nearby_devices(self) -> List[BLEDevice]:
        """Return all non-stale connected devices."""
        self.remove_stale_peers()
        return list(self.connected_devices.values())

    def get_statistics(self) -> Dict:
        return {
            **self._stats,
            "device_name": self.device_name,
            "device_address": self.device_address,
            "active_peers": len(self.connected_devices),
            "is_scanning": self.is_scanning,
        }
