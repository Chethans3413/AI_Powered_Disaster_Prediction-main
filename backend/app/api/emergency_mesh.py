"""
Emergency Mesh Network API
Provides endpoints for offline communication via BLE mesh and WiFi Direct
"""

from fastapi import APIRouter, HTTPException, BackgroundTasks
from pydantic import BaseModel
from typing import Optional, List, Dict
import logging
from datetime import datetime

# Import mesh networking modules
from backend.emergency_mesh.mesh_protocol import MeshProtocol, MeshMessage, MessageType, MessagePriority
from backend.emergency_mesh.ble_mesh import BLEMeshNetwork
from backend.emergency_mesh.wifi_direct import WiFiDirectManager
from backend.emergency_mesh.offline_sync import OfflineSyncManager

logger = logging.getLogger(__name__)
router = APIRouter()

# Global instances (initialized on startup)
mesh_protocol: Optional[MeshProtocol] = None
ble_mesh: Optional[BLEMeshNetwork] = None
wifi_direct: Optional[WiFiDirectManager] = None
offline_sync: Optional[OfflineSyncManager] = None


# Request/Response Models
class EmergencyBroadcastRequest(BaseModel):
    message: str
    latitude: float
    longitude: float
    priority: str = "critical"  # low, medium, high, critical


class LocationShareRequest(BaseModel):
    latitude: float
    longitude: float
    status: str = "ok"


class HelpRequestModel(BaseModel):
    message: str
    latitude: float
    longitude: float


class NetworkStatusResponse(BaseModel):
    is_online: bool
    ble_status: str
    wifi_direct_status: str
    mesh_protocol_active: bool
    connected_devices: int
    queued_messages: int


class MeshStatistics(BaseModel):
    protocol_stats: Dict
    ble_stats: Dict
    wifi_direct_stats: Dict
    offline_sync_stats: Dict


# Initialize mesh networking
async def initialize_mesh_network():
    """Initialize all mesh networking components"""
    global mesh_protocol, ble_mesh, wifi_direct, offline_sync
    
    try:
        logger.info("Initializing emergency mesh network...")
        
        # Initialize protocol
        mesh_protocol = MeshProtocol()
        
        # Initialize BLE mesh
        ble_mesh = BLEMeshNetwork(device_name="DisasterMesh")
        
        # Initialize WiFi Direct
        wifi_direct = WiFiDirectManager(device_name="DisasterMesh")
        
        # Initialize offline sync
        offline_sync = OfflineSyncManager()
        
        logger.info("Emergency mesh network initialized successfully")
        
    except Exception as e:
        logger.error(f"Failed to initialize mesh network: {e}")


@router.post("/mesh/emergency-broadcast", tags=["Emergency Mesh"])
async def broadcast_emergency(request: EmergencyBroadcastRequest):
    """
    Broadcast emergency message through mesh network
    Works offline via BLE mesh and WiFi Direct
    """
    try:
        if not mesh_protocol:
            await initialize_mesh_network()
        
        # Map priority string to enum
        priority_map = {
            'low': MessagePriority.LOW,
            'medium': MessagePriority.MEDIUM,
            'high': MessagePriority.HIGH,
            'critical': MessagePriority.CRITICAL
        }
        priority = priority_map.get(request.priority.lower(), MessagePriority.CRITICAL)
        
        # Create mesh message
        message = mesh_protocol.create_message(
            message_type=MessageType.EMERGENCY,
            priority=priority,
            payload={'message': request.message, 'type': 'emergency'},
            latitude=request.latitude,
            longitude=request.longitude
        )
        
        # Queue for offline delivery
        if offline_sync:
            offline_sync.queue_message(message)
        
        # Try to broadcast via BLE if available
        if ble_mesh:
            try:
                await ble_mesh.broadcast_message(message)
                logger.info(f"Emergency broadcast via BLE: {request.message}")
            except Exception as e:
                logger.warning(f"BLE broadcast failed: {e}")
        
        # Try WiFi Direct if available
        if wifi_direct:
            try:
                data = {
                    'type': 'emergency',
                    'message': request.message,
                    'latitude': request.latitude,
                    'longitude': request.longitude,
                    'timestamp': datetime.now().isoformat()
                }
                await wifi_direct.send_data(data)
                logger.info(f"Emergency broadcast via WiFi Direct: {request.message}")
            except Exception as e:
                logger.warning(f"WiFi Direct broadcast failed: {e}")
        
        return {
            'success': True,
            'message': 'Emergency broadcast sent',
            'message_id': message.message_id,
            'channels': ['ble_mesh', 'wifi_direct', 'queued']
        }
    
    except Exception as e:
        logger.error(f"Emergency broadcast error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/mesh/share-location", tags=["Emergency Mesh"])
async def share_location(request: LocationShareRequest):
    """Share location through mesh network"""
    try:
        if not mesh_protocol:
            await initialize_mesh_network()
        
        message = mesh_protocol.create_message(
            message_type=MessageType.LOCATION,
            priority=MessagePriority.LOW,
            payload={'status': request.status},
            latitude=request.latitude,
            longitude=request.longitude
        )
        
        # Queue for offline delivery
        if offline_sync:
            offline_sync.queue_message(message)
        
        # Broadcast via BLE
        if ble_mesh:
            await ble_mesh.broadcast_message(message)
        
        return {
            'success': True,
            'message': 'Location shared',
            'message_id': message.message_id
        }
    
    except Exception as e:
        logger.error(f"Location share error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/mesh/help-request", tags=["Emergency Mesh"])
async def request_help(request: HelpRequestModel):
    """Request help from nearby devices via mesh network"""
    try:
        if not mesh_protocol:
            await initialize_mesh_network()
        
        message = mesh_protocol.create_message(
            message_type=MessageType.HELP_REQUEST,
            priority=MessagePriority.HIGH,
            payload={'message': request.message, 'urgent': True},
            latitude=request.latitude,
            longitude=request.longitude
        )
        
        # Queue for offline delivery
        if offline_sync:
            offline_sync.queue_message(message)
        
        # Broadcast via BLE
        if ble_mesh:
            await ble_mesh.broadcast_message(message)
        
        # Send via WiFi Direct
        if wifi_direct:
            data = {
                'type': 'help_request',
                'message': request.message,
                'latitude': request.latitude,
                'longitude': request.longitude
            }
            await wifi_direct.send_data(data)
        
        return {
            'success': True,
            'message': 'Help request sent',
            'message_id': message.message_id
        }
    
    except Exception as e:
        logger.error(f"Help request error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/mesh/network-status", response_model=NetworkStatusResponse, tags=["Emergency Mesh"])
async def get_network_status():
    """Get current mesh network status"""
    try:
        if not mesh_protocol:
            await initialize_mesh_network()
        
        # Check online status
        is_online = offline_sync.is_online if offline_sync else True
        
        # Get BLE status
        ble_status = "inactive"
        if ble_mesh:
            if ble_mesh.is_scanning:
                ble_status = "scanning"
            elif len(ble_mesh.connected_devices) > 0:
                ble_status = "connected"
            else:
                ble_status = "ready"
        
        # Get WiFi Direct status
        wifi_status = "inactive"
        if wifi_direct:
            wifi_status = wifi_direct.role.value
        
        # Get connected device count
        connected_devices = 0
        if ble_mesh:
            connected_devices += len(ble_mesh.connected_devices)
        if wifi_direct:
            connected_devices += len(wifi_direct.connected_peers)
        
        # Get queued message count
        queued_messages = len(offline_sync.message_queue) if offline_sync else 0
        
        return NetworkStatusResponse(
            is_online=is_online,
            ble_status=ble_status,
            wifi_direct_status=wifi_status,
            mesh_protocol_active=mesh_protocol is not None,
            connected_devices=connected_devices,
            queued_messages=queued_messages
        )
    
    except Exception as e:
        logger.error(f"Network status error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/mesh/statistics", response_model=MeshStatistics, tags=["Emergency Mesh"])
async def get_mesh_statistics():
    """Get detailed mesh network statistics"""
    try:
        if not mesh_protocol:
            await initialize_mesh_network()
        
        return MeshStatistics(
            protocol_stats=mesh_protocol.get_statistics() if mesh_protocol else {},
            ble_stats=ble_mesh.get_statistics() if ble_mesh else {},
            wifi_direct_stats=wifi_direct.get_statistics() if wifi_direct else {},
            offline_sync_stats=offline_sync.get_statistics() if offline_sync else {}
        )
    
    except Exception as e:
        logger.error(f"Statistics error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/mesh/start-ble-scan", tags=["Emergency Mesh"])
async def start_ble_scan(background_tasks: BackgroundTasks, duration: Optional[int] = None):
    """Start BLE scanning to discover nearby mesh devices"""
    try:
        if not ble_mesh:
            await initialize_mesh_network()
        
        if ble_mesh.is_scanning:
            return {'success': False, 'message': 'Already scanning'}
        
        # Start scanning in background
        background_tasks.add_task(ble_mesh.start_scanning, duration)
        
        return {
            'success': True,
            'message': 'BLE scanning started',
            'duration': duration or 'continuous'
        }
    
    except Exception as e:
        logger.error(f"BLE scan start error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/mesh/stop-ble-scan", tags=["Emergency Mesh"])
async def stop_ble_scan():
    """Stop BLE scanning"""
    try:
        if not ble_mesh:
            return {'success': False, 'message': 'Mesh network not initialized'}
        
        ble_mesh.stop_scanning()
        
        return {
            'success': True,
            'message': 'BLE scanning stopped'
        }
    
    except Exception as e:
        logger.error(f"BLE scan stop error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/mesh/nearby-devices", tags=["Emergency Mesh"])
async def get_nearby_devices():
    """Get list of nearby mesh devices discovered via BLE"""
    try:
        if not ble_mesh:
            await initialize_mesh_network()
        
        nearby = ble_mesh.get_nearby_devices()
        
        devices = [
            {
                'address': device.address,
                'name': device.name,
                'rssi': device.rssi,
                'last_seen': device.last_seen,
                'hop_count': device.hop_count
            }
            for device in nearby
        ]
        
        return {
            'success': True,
            'count': len(devices),
            'devices': devices
        }
    
    except Exception as e:
        logger.error(f"Nearby devices error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/mesh/sync-offline-queue", tags=["Emergency Mesh"])
async def sync_offline_queue():
    """Manually trigger offline message queue synchronization"""
    try:
        if not offline_sync:
            await initialize_mesh_network()
        
        # Define send callback (mock for now, would use actual API calls)
        async def send_callback(message: MeshMessage):
            # In production, would send via online API
            logger.info(f"Sending queued message: {message.message_id}")
            return True
        
        result = await offline_sync.sync_queue(send_callback)
        
        return {
            'success': True,
            'message': 'Queue sync completed',
            'result': result
        }
    
    except Exception as e:
        logger.error(f"Queue sync error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/mesh/queue-summary", tags=["Emergency Mesh"])
async def get_queue_summary():
    """Get summary of offline message queue"""
    try:
        if not offline_sync:
            await initialize_mesh_network()
        
        summary = offline_sync.get_queue_summary()
        
        return {
            'success': True,
            'summary': summary
        }
    
    except Exception as e:
        logger.error(f"Queue summary error: {e}")
        raise HTTPException(status_code=500, detail=str(e))
