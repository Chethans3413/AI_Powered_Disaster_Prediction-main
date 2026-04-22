"""
Emergency Mesh Network Package
--------------------------------
Provides offline communication via BLE mesh simulation and Wi-Fi Direct.

Since true BLE/Wi-Fi Direct hardware APIs require platform-native code
(BlueZ on Linux, WinRT on Windows, CoreBluetooth on macOS), this package
implements a robust SERVER-SIDE mesh simulation backed by an in-memory
state store. The frontend JavaScript layer handles the actual Web Bluetooth
API calls and reports peer state back to this service.

Modules:
  mesh_protocol   -- core message types, routing, TTL hop logic
  ble_mesh        -- BLE scanner/advertiser simulation
  wifi_direct     -- Wi-Fi Direct group management simulation
  offline_sync    -- offline message queue with retry and persistence
"""

from .mesh_protocol import (
    MeshProtocol,
    MeshMessage,
    MessageType,
    MessagePriority,
)
from .ble_mesh import BLEMeshNetwork, BLEDevice
from .wifi_direct import WiFiDirectManager, WiFiDirectRole
from .offline_sync import OfflineSyncManager

__all__ = [
    "MeshProtocol", "MeshMessage", "MessageType", "MessagePriority",
    "BLEMeshNetwork", "BLEDevice",
    "WiFiDirectManager", "WiFiDirectRole",
    "OfflineSyncManager",
]
