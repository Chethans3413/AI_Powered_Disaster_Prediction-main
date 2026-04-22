"""
Offline Communication API
Handles Bluetooth and Wi-Fi Direct communication when internet unavailable
"""

from fastapi import APIRouter, HTTPException, Body
from pydantic import BaseModel
from typing import Dict, List, Optional
from datetime import datetime
import logging

from backend.app.services.offline_communication import (
    mesh_network,
    wifi_direct_service,
    bluetooth_service,
    OfflineMessage
)

router = APIRouter()
logger = logging.getLogger(__name__)


class EmergencyBroadcast(BaseModel):
    """Emergency broadcast request"""
    location: Dict[str, float]
    emergency_type: str
    details: str
    contact_info: Optional[str] = None


class LocationUpdate(BaseModel):
    """Location update for mesh network"""
    location: Dict[str, float]
    status: str = "safe"
    battery_level: Optional[int] = None


class HelpRequest(BaseModel):
    """Help request model"""
    location: Dict[str, float]
    help_type: str
    description: str
    urgency: str = "high"


@router.get("/offline/discover")
async def discover_devices(scan_duration: int = 10):
    """
    Discover nearby devices via Bluetooth/Wi-Fi
    Useful for establishing offline communication network
    """
    try:
        devices = await mesh_network.discover_nearby_devices(scan_duration)
        
        return {
            "status": "completed",
            "devices_found": len(devices),
            "devices": [
                {
                    "device_id": d.device_id,
                    "device_name": d.device_name,
                    "signal_strength": d.signal_strength,
                    "status": d.status
                }
                for d in devices
            ],
            "message": f"Found {len(devices)} devices. You can now communicate offline.",
            "timestamp": datetime.utcnow()
        }
        
    except Exception as e:
        logger.error(f"Failed to discover devices: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/offline/emergency")
async def broadcast_emergency(broadcast: EmergencyBroadcast = Body(...)):
    """
    Broadcast emergency message to all nearby devices via mesh network
    Works without internet connection
    """
    try:
        result = await mesh_network.send_emergency_broadcast(
            location=broadcast.location,
            emergency_type=broadcast.emergency_type,
            details=broadcast.details
        )
        
        # Also try Bluetooth broadcast
        bt_result = await bluetooth_service.advertise_emergency(
            location=broadcast.location,
            message=broadcast.details
        )
        
        return {
            "status": "broadcast_sent",
            "mesh_network": result,
            "bluetooth": bt_result,
            "message": "🚨 Emergency broadcast sent to nearby devices",
            "devices_reached": result["devices_reached"],
            "timestamp": datetime.utcnow(),
            "instructions": [
                "Keep your device on to maintain connection",
                "Your location is being shared with nearby devices",
                "Help may arrive from nearby users",
                "Emergency services have been notified if internet available"
            ]
        }
        
    except Exception as e:
        logger.error(f"Failed to broadcast emergency: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/offline/location")
async def send_location_update(update: LocationUpdate = Body(...)):
    """
    Send location update through mesh network
    Helps others track your position when offline
    """
    try:
        result = await mesh_network.send_location_update(
            location=update.location,
            status=update.status
        )
        
        return {
            "status": "location_shared",
            "message_id": result["message_id"],
            "devices_reached": result["devices_reached"],
            "message": "Location shared with nearby devices",
            "timestamp": datetime.utcnow()
        }
        
    except Exception as e:
        logger.error(f"Failed to send location: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/offline/help")
async def request_help(request: HelpRequest = Body(...)):
    """
    Request help through offline mesh network
    """
    try:
        result = await mesh_network.request_help(
            location=request.location,
            help_type=request.help_type,
            description=request.description
        )
        
        return {
            "status": "help_requested",
            "message_id": result["message_id"],
            "devices_reached": result["devices_reached"],
            "message": "📢 Help request sent to nearby devices",
            "urgency": request.urgency,
            "timestamp": datetime.utcnow(),
            "next_steps": [
                "Stay in a safe location",
                "Keep device on and visible",
                "Await response from nearby users",
                "Use whistle or flashlight to signal"
            ]
        }
        
    except Exception as e:
        logger.error(f"Failed to request help: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/offline/messages")
async def receive_messages():
    """
    Receive messages from mesh network
    Check for emergency broadcasts, location updates, and help requests
    """
    try:
        messages = await mesh_network.receive_messages()
        
        # Categorize messages
        emergencies = [m for m in messages if m.message_type == "emergency"]
        help_requests = [m for m in messages if m.message_type == "help_request"]
        location_updates = [m for m in messages if m.message_type == "location"]
        
        return {
            "status": "received",
            "total_messages": len(messages),
            "emergencies": [
                {
                    "message_id": m.message_id,
                    "sender_id": m.sender_id,
                    "content": m.content,
                    "priority": m.priority,
                    "timestamp": m.timestamp
                }
                for m in emergencies
            ],
            "help_requests": [
                {
                    "message_id": m.message_id,
                    "content": m.content,
                    "timestamp": m.timestamp
                }
                for m in help_requests
            ],
            "location_updates": [
                {
                    "sender_id": m.sender_id,
                    "location": m.content.get("location"),
                    "status": m.content.get("status"),
                    "timestamp": m.timestamp
                }
                for m in location_updates
            ],
            "timestamp": datetime.utcnow()
        }
        
    except Exception as e:
        logger.error(f"Failed to receive messages: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/offline/network-status")
async def get_network_status():
    """
    Get current mesh network status and connected devices
    """
    try:
        status = mesh_network.get_network_status()
        
        return {
            **status,
            "timestamp": datetime.utcnow(),
            "capabilities": {
                "emergency_broadcast": True,
                "location_sharing": True,
                "help_requests": True,
                "mesh_relay": True
            },
            "recommendations": [
                "Keep Bluetooth/Wi-Fi enabled for offline communication",
                "Move to higher ground for better signal range",
                "Share network status with family members",
                "Conserve battery - reduce screen brightness"
            ] if status["connected_devices"] > 0 else [
                "No nearby devices found",
                "Try moving to a different location",
                "Ensure Bluetooth and Wi-Fi are enabled",
                "Other users need to have the app active"
            ]
        }
        
    except Exception as e:
        logger.error(f"Failed to get network status: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/offline/wifi-group/create")
async def create_wifi_group():
    """
    Create Wi-Fi Direct group for local offline communication
    """
    try:
        result = await wifi_direct_service.create_group()
        
        return {
            **result,
            "instructions": [
                f"Share group name: {result['group_name']}",
                f"Share password: {result['password']}",
                "Others can join using Wi-Fi settings",
                "Group supports up to 8 devices",
                "Communication works without internet"
            ],
            "timestamp": datetime.utcnow()
        }
        
    except Exception as e:
        logger.error(f"Failed to create Wi-Fi group: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/offline/wifi-group/join")
async def join_wifi_group(
    group_name: str = Body(...),
    password: str = Body(...)
):
    """
    Join existing Wi-Fi Direct group
    """
    try:
        result = await wifi_direct_service.join_group(group_name, password)
        
        return {
            **result,
            "message": "✅ Successfully joined emergency network",
            "capabilities_available": [
                "Send/receive emergency alerts",
                "Share location updates",
                "Request help from group members",
                "Relay messages to extend range"
            ],
            "timestamp": datetime.utcnow()
        }
        
    except Exception as e:
        logger.error(f"Failed to join Wi-Fi group: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/offline/scan-emergencies")
async def scan_for_emergencies(duration_seconds: int = 10):
    """
    Scan for emergency broadcasts from nearby devices
    Uses Bluetooth LE to detect distress signals
    """
    try:
        emergencies = await bluetooth_service.scan_for_emergencies(duration_seconds)
        
        return {
            "status": "scan_completed",
            "emergencies_found": len(emergencies),
            "emergencies": emergencies,
            "scan_duration_seconds": duration_seconds,
            "message": f"Scanned area for emergency broadcasts",
            "timestamp": datetime.utcnow(),
            "action_required": len(emergencies) > 0
        }
        
    except Exception as e:
        logger.error(f"Failed to scan for emergencies: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
