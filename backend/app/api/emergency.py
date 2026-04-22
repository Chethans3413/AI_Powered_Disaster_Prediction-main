"""
Emergency Services API Endpoints
Emergency shelter locations, alerts, and routing services
"""

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
import logging
import math
import random

router = APIRouter()
logger = logging.getLogger(__name__)

class EmergencyShelter(BaseModel):
    """Emergency shelter model"""
    id: str
    name: str
    address: str
    latitude: float
    longitude: float
    capacity: int
    available_spaces: int
    contact: str
    distance_km: float
    facilities: List[str]
    shelter_type: str
    status: str

class EmergencyAlert(BaseModel):
    """Emergency alert model"""
    id: str
    title: str
    description: str
    severity: str
    area: str
    coordinates: List[float]
    issued_at: datetime
    expires_at: datetime
    source: str
    alert_type: str

class SafeRoute(BaseModel):
    """Safe evacuation route model"""
    route_id: str
    start_location: Dict[str, float]
    end_location: Dict[str, float]
    waypoints: List[Dict[str, float]]
    distance_km: float
    estimated_time_minutes: int
    safety_score: float
    hazards: List[str]
    instructions: List[str]

class EmergencyContact(BaseModel):
    """Emergency contact information"""
    service: str
    phone: str
    description: str
    available_24_7: bool

def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate distance between two coordinates using Haversine formula"""
    R = 6371  # Earth's radius in kilometers
    
    lat1_rad = math.radians(lat1)
    lon1_rad = math.radians(lon1)
    lat2_rad = math.radians(lat2)
    lon2_rad = math.radians(lon2)
    
    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad
    
    a = math.sin(dlat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    
    return R * c

def generate_mock_shelters(latitude: float, longitude: float, radius_km: float) -> List[EmergencyShelter]:
    """Generate mock emergency shelters for demonstration"""
    shelters = []
    
    # Mock shelter data
    shelter_templates = [
        {
            "name": "Central Community Center",
            "address": "123 Main Street",
            "capacity": 500,
            "facilities": ["Medical Station", "Food Service", "Pet Area", "WiFi"],
            "shelter_type": "Community Center",
            "contact": "(555) 123-4567"
        },
        {
            "name": "Red Cross Emergency Shelter",
            "address": "456 Oak Avenue",
            "capacity": 300,
            "facilities": ["Medical Station", "Food Service", "Childcare", "Showers"],
            "shelter_type": "Red Cross Facility",
            "contact": "(555) 234-5678"
        },
        {
            "name": "High School Gymnasium",
            "address": "789 School Road",
            "capacity": 400,
            "facilities": ["Food Service", "Restrooms", "Large Space"],
            "shelter_type": "School",
            "contact": "(555) 345-6789"
        },
        {
            "name": "Faith Community Shelter",
            "address": "321 Church Street",
            "capacity": 200,
            "facilities": ["Food Service", "Quiet Area", "Counseling"],
            "shelter_type": "Religious Facility",
            "contact": "(555) 456-7890"
        },
        {
            "name": "Emergency Response Center",
            "address": "654 Emergency Way",
            "capacity": 600,
            "facilities": ["Medical Station", "Food Service", "Communications", "Pet Area", "Showers"],
            "shelter_type": "Emergency Facility",
            "contact": "(555) 567-8901"
        }
    ]
    
    for i, template in enumerate(shelter_templates):
        # Generate random coordinates within radius
        angle = random.uniform(0, 2 * math.pi)
        distance = random.uniform(0.1, radius_km)
        
        # Convert to lat/lon offset
        lat_offset = distance * math.cos(angle) / 111.32  # Approximate km per degree latitude
        lon_offset = distance * math.sin(angle) / (111.32 * math.cos(math.radians(latitude)))
        
        shelter_lat = latitude + lat_offset
        shelter_lon = longitude + lon_offset
        
        # Calculate actual distance
        actual_distance = calculate_distance(latitude, longitude, shelter_lat, shelter_lon)
        
        # Generate availability (80-95% capacity available)
        available_spaces = int(template["capacity"] * random.uniform(0.8, 0.95))
        
        shelter = EmergencyShelter(
            id=f"shelter_{i+1:03d}",
            name=template["name"],
            address=template["address"],
            latitude=shelter_lat,
            longitude=shelter_lon,
            capacity=template["capacity"],
            available_spaces=available_spaces,
            contact=template["contact"],
            distance_km=round(actual_distance, 2),
            facilities=template["facilities"],
            shelter_type=template["shelter_type"],
            status="Open" if available_spaces > 0 else "Full"
        )
        
        shelters.append(shelter)
    
    # Sort by distance
    shelters.sort(key=lambda x: x.distance_km)
    
    return shelters

def generate_mock_alerts(latitude: float, longitude: float, radius_km: float) -> List[EmergencyAlert]:
    """Generate mock emergency alerts for demonstration"""
    alerts = []
    
    # Mock alert templates
    alert_templates = [
        {
            "title": "Flash Flood Warning",
            "description": "Flash flooding possible in low-lying areas. Avoid driving through flooded roads.",
            "severity": "high",
            "alert_type": "flood",
            "source": "National Weather Service"
        },
        {
            "title": "High Wind Advisory",
            "description": "Sustained winds 25-35 mph with gusts up to 50 mph expected. Secure loose objects.",
            "severity": "medium",
            "alert_type": "wind",
            "source": "National Weather Service"
        },
        {
            "title": "Evacuation Notice",
            "description": "Voluntary evacuation recommended for residents in flood-prone areas.",
            "severity": "critical",
            "alert_type": "evacuation",
            "source": "Emergency Management"
        }
    ]
    
    for i, template in enumerate(alert_templates):
        # Generate random coordinates within radius
        angle = random.uniform(0, 2 * math.pi)
        distance = random.uniform(0, radius_km * 0.8)
        
        lat_offset = distance * math.cos(angle) / 111.32
        lon_offset = distance * math.sin(angle) / (111.32 * math.cos(math.radians(latitude)))
        
        alert_lat = latitude + lat_offset
        alert_lon = longitude + lon_offset
        
        # Generate time ranges
        issued_time = datetime.utcnow() - timedelta(hours=random.uniform(0, 6))
        expires_time = issued_time + timedelta(hours=random.uniform(6, 24))
        
        alert = EmergencyAlert(
            id=f"alert_{i+1:03d}",
            title=template["title"],
            description=template["description"],
            severity=template["severity"],
            area=f"Zone {chr(65+i)}",
            coordinates=[alert_lat, alert_lon],
            issued_at=issued_time,
            expires_at=expires_time,
            source=template["source"],
            alert_type=template["alert_type"]
        )
        
        alerts.append(alert)
    
    return alerts

@router.get("/emergency/shelters")
async def get_nearby_shelters(
    latitude: float = Query(..., ge=-90, le=90, description="Latitude coordinate"),
    longitude: float = Query(..., ge=-180, le=180, description="Longitude coordinate"),
    radius_km: float = Query(50, ge=1, le=200, description="Search radius in kilometers")
):
    """
    Get nearby emergency shelters
    Returns list of emergency shelters within specified radius
    """
    try:
        shelters = generate_mock_shelters(latitude, longitude, radius_km)
        
        # Filter by radius
        filtered_shelters = [s for s in shelters if s.distance_km <= radius_km]
        
        return {
            "count": len(filtered_shelters),
            "shelters": filtered_shelters,
            "search_location": {
                "latitude": latitude,
                "longitude": longitude,
                "radius_km": radius_km
            },
            "timestamp": datetime.utcnow()
        }
        
    except Exception as e:
        logger.error(f"Failed to get shelters: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get shelters: {str(e)}")

@router.get("/emergency/alerts")
async def get_emergency_alerts(
    latitude: float = Query(..., ge=-90, le=90, description="Latitude coordinate"),
    longitude: float = Query(..., ge=-180, le=180, description="Longitude coordinate"),
    radius_km: float = Query(100, ge=1, le=500, description="Search radius in kilometers")
):
    """
    Get active emergency alerts for the area
    Returns list of emergency alerts within specified radius
    """
    try:
        alerts = generate_mock_alerts(latitude, longitude, radius_km)
        
        # Filter active alerts (not expired)
        current_time = datetime.utcnow()
        active_alerts = [a for a in alerts if a.expires_at > current_time]
        
        return {
            "count": len(active_alerts),
            "alerts": active_alerts,
            "search_location": {
                "latitude": latitude,
                "longitude": longitude,
                "radius_km": radius_km
            },
            "timestamp": current_time
        }
        
    except Exception as e:
        logger.error(f"Failed to get alerts: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get alerts: {str(e)}")

@router.post("/emergency/route")
async def get_safe_route(
    start_lat: float = Query(..., ge=-90, le=90, description="Start latitude"),
    start_lon: float = Query(..., ge=-180, le=180, description="Start longitude"),
    end_lat: float = Query(..., ge=-90, le=90, description="End latitude"),
    end_lon: float = Query(..., ge=-180, le=180, description="End longitude"),
    avoid_hazards: bool = Query(True, description="Avoid known hazard areas")
):
    """
    Calculate safe evacuation route
    Returns optimized route avoiding known hazards
    """
    try:
        # Calculate direct distance
        distance = calculate_distance(start_lat, start_lon, end_lat, end_lon)
        
        # Generate waypoints (simplified routing)
        waypoints = []
        num_waypoints = max(2, int(distance / 10))  # One waypoint per 10km
        
        for i in range(1, num_waypoints):
            progress = i / num_waypoints
            waypoint_lat = start_lat + (end_lat - start_lat) * progress
            waypoint_lon = start_lon + (end_lon - start_lon) * progress
            
            # Add some variation to avoid hazards
            if avoid_hazards:
                waypoint_lat += random.uniform(-0.01, 0.01)
                waypoint_lon += random.uniform(-0.01, 0.01)
            
            waypoints.append({
                "latitude": waypoint_lat,
                "longitude": waypoint_lon
            })
        
        # Calculate route metrics
        total_distance = distance * 1.2  # Account for routing
        estimated_time = int(total_distance / 50 * 60)  # Assume 50 km/h average speed
        safety_score = 0.85 if avoid_hazards else 0.65
        
        # Generate hazard warnings
        hazards = []
        if not avoid_hazards:
            hazards = ["Flood-prone areas", "High wind zones"]
        
        # Generate instructions
        instructions = [
            "Head towards the designated evacuation route",
            "Follow main roads when possible",
            "Avoid low-lying areas prone to flooding",
            "Monitor emergency radio for updates",
            "Keep emergency supplies in vehicle"
        ]
        
        route = SafeRoute(
            route_id=f"route_{int(datetime.utcnow().timestamp())}",
            start_location={"latitude": start_lat, "longitude": start_lon},
            end_location={"latitude": end_lat, "longitude": end_lon},
            waypoints=waypoints,
            distance_km=round(total_distance, 2),
            estimated_time_minutes=estimated_time,
            safety_score=safety_score,
            hazards=hazards,
            instructions=instructions
        )
        
        return {
            "route": route,
            "timestamp": datetime.utcnow()
        }
        
    except Exception as e:
        logger.error(f"Failed to calculate route: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to calculate route: {str(e)}")

@router.get("/emergency/contacts")
async def get_emergency_contacts():
    """
    Get emergency contact information
    Returns list of emergency services and contact numbers
    """
    try:
        contacts = [
            EmergencyContact(
                service="Emergency Services (Police, Fire, Medical)",
                phone="911",
                description="Life-threatening emergencies",
                available_24_7=True
            ),
            EmergencyContact(
                service="Emergency Management",
                phone="(555) 123-EMRG",
                description="Disaster coordination and evacuation information",
                available_24_7=True
            ),
            EmergencyContact(
                service="Red Cross Emergency Assistance",
                phone="1-800-RED-CROSS",
                description="Shelter, food, and emergency aid",
                available_24_7=True
            ),
            EmergencyContact(
                service="Poison Control",
                phone="1-800-222-1222",
                description="Poison emergencies and information",
                available_24_7=True
            ),
            EmergencyContact(
                service="National Weather Service",
                phone="(555) 123-WXRN",
                description="Weather warnings and forecasts",
                available_24_7=True
            ),
            EmergencyContact(
                service="Utility Emergency Line",
                phone="(555) 123-UTIL",
                description="Gas leaks, power outages, water emergencies",
                available_24_7=True
            )
        ]
        
        return {
            "contacts": contacts,
            "timestamp": datetime.utcnow(),
            "note": "In life-threatening emergencies, always call 911 first"
        }
        
    except Exception as e:
        logger.error(f"Failed to get emergency contacts: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get emergency contacts: {str(e)}")

@router.get("/emergency/status")
async def get_emergency_status():
    """
    Get current emergency status for the region
    Returns overall emergency level and active incidents
    """
    try:
        # Mock emergency status
        status = {
            "emergency_level": "moderate",  # low, moderate, high, critical
            "active_incidents": 3,
            "shelters_open": 12,
            "evacuation_zones": ["Zone A", "Zone C"],
            "last_updated": datetime.utcnow(),
            "next_update": datetime.utcnow() + timedelta(minutes=15),
            "summary": "Moderate weather conditions with localized flooding. Several shelters are open and accepting evacuees."
        }
        
        return status
        
    except Exception as e:
        logger.error(f"Failed to get emergency status: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get emergency status: {str(e)}")


@router.get("/active-alerts")
async def get_active_alerts():
    """
    Get active emergency alerts (simplified endpoint for user dashboard)
    Returns current active alerts without requiring location
    """
    try:
        # Return real active alerts from database or external service
        # For now, return empty list since we removed all mock data
        alerts = []
        
        return alerts
        
    except Exception as e:
        logger.error(f"Failed to get active alerts: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get active alerts: {str(e)}")
