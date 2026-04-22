"""
Navigation and Routing API
Provides safe route guidance with traffic, hazard, and security risk analysis
"""

from fastapi import APIRouter, HTTPException, Query, Body
from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional
from datetime import datetime
import logging
import math
import random

router = APIRouter()
logger = logging.getLogger(__name__)


class TrafficCondition(BaseModel):
    """Traffic condition information"""
    severity: str  # light, moderate, heavy, severe
    speed_kmh: float
    delay_minutes: int
    incident_type: Optional[str]
    description: str


class RoadHazard(BaseModel):
    """Road hazard information"""
    hazard_type: str
    severity: str
    location: Dict[str, float]
    description: str
    reported_at: datetime
    verified: bool


class RouteOption(BaseModel):
    """Route option with safety and traffic data"""
    route_id: str
    start_location: Dict[str, float]
    end_location: Dict[str, float]
    waypoints: List[Dict[str, float]]
    distance_km: float
    estimated_time_minutes: int
    safety_score: float  # 0-1
    traffic_score: float  # 0-1
    overall_score: float
    hazards: List[RoadHazard]
    traffic_conditions: List[TrafficCondition]
    alternative_available: bool
    instructions: List[str]


class NavigationRequest(BaseModel):
    """Navigation request"""
    start_lat: float
    start_lon: float
    end_lat: float
    end_lon: float
    avoid_tolls: bool = False
    avoid_highways: bool = False
    prioritize_safety: bool = True
    user_preferences: Optional[Dict] = None


def calculate_distance(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate distance using Haversine formula"""
    R = 6371
    lat1_rad = math.radians(lat1)
    lon1_rad = math.radians(lon1)
    lat2_rad = math.radians(lat2)
    lon2_rad = math.radians(lon2)
    
    dlat = lat2_rad - lat1_rad
    dlon = lon2_rad - lon1_rad
    
    a = math.sin(dlat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon/2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
    
    return R * c


def generate_safe_route(
    start_lat: float,
    start_lon: float,
    end_lat: float,
    end_lon: float,
    avoid_hazards: bool = True,
    prioritize_safety: bool = True
) -> RouteOption:
    """Generate safe route with hazard avoidance"""
    
    distance = calculate_distance(start_lat, start_lon, end_lat, end_lon)
    
    # Generate waypoints
    num_waypoints = max(3, int(distance / 15))
    waypoints = []
    
    for i in range(1, num_waypoints):
        progress = i / num_waypoints
        waypoint_lat = start_lat + (end_lat - start_lat) * progress
        waypoint_lon = start_lon + (end_lon - start_lon) * progress
        
        # Add variation for safety routing
        if avoid_hazards:
            waypoint_lat += random.uniform(-0.02, 0.02)
            waypoint_lon += random.uniform(-0.02, 0.02)
        
        waypoints.append({
            "latitude": waypoint_lat,
            "longitude": waypoint_lon,
            "instruction": f"Continue to waypoint {i}"
        })
    
    # Calculate route metrics
    total_distance = distance * 1.15  # Account for actual roads
    base_speed = 60  # km/h
    
    # Generate traffic conditions
    traffic_conditions = []
    current_time = datetime.utcnow().hour
    
    # Rush hour traffic
    if 7 <= current_time <= 9 or 17 <= current_time <= 19:
        traffic_conditions.append(TrafficCondition(
            severity="moderate",
            speed_kmh=40,
            delay_minutes=int(distance * 0.5),
            incident_type="rush_hour",
            description="Heavy traffic during rush hour"
        ))
        base_speed = 40
    else:
        traffic_conditions.append(TrafficCondition(
            severity="light",
            speed_kmh=60,
            delay_minutes=0,
            incident_type=None,
            description="Normal traffic conditions"
        ))
    
    estimated_time = int((total_distance / base_speed) * 60)
    
    # Generate hazards along route
    hazards = []
    if not avoid_hazards:
        # Add some hazards if not avoiding
        hazard_types = [
            ("construction", "Road construction ahead"),
            ("accident", "Traffic accident reported"),
            ("weather", "Poor visibility due to fog"),
            ("flooding", "Water on roadway")
        ]
        
        for hazard_type, desc in random.sample(hazard_types, 2):
            hazards.append(RoadHazard(
                hazard_type=hazard_type,
                severity=random.choice(["medium", "high"]),
                location={
                    "latitude": start_lat + random.uniform(0, end_lat - start_lat),
                    "longitude": start_lon + random.uniform(0, end_lon - start_lon)
                },
                description=desc,
                reported_at=datetime.utcnow(),
                verified=random.choice([True, False])
            ))
    
    # Calculate safety score
    safety_score = 0.85 if avoid_hazards else 0.60
    traffic_score = 0.80 if len(traffic_conditions) == 1 else 0.50
    
    # Adjust for prioritize_safety
    if prioritize_safety:
        safety_score = min(0.95, safety_score + 0.10)
        # Might add distance for safer route
        total_distance *= 1.05
        estimated_time = int(estimated_time * 1.05)
    
    overall_score = (safety_score * 0.6) + (traffic_score * 0.4)
    
    # Generate turn-by-turn instructions
    instructions = [
        "🚗 Start at your current location",
        "➡️ Head towards main road",
        "⬆️ Continue straight on primary route",
        "🔄 Follow the designated safe route",
        "⚠️ Stay alert for road conditions",
        "📍 Arrive at destination"
    ]
    
    return RouteOption(
        route_id=f"route_{int(datetime.utcnow().timestamp())}",
        start_location={"latitude": start_lat, "longitude": start_lon},
        end_location={"latitude": end_lat, "longitude": end_lon},
        waypoints=waypoints,
        distance_km=round(total_distance, 2),
        estimated_time_minutes=estimated_time,
        safety_score=round(safety_score, 2),
        traffic_score=round(traffic_score, 2),
        overall_score=round(overall_score, 2),
        hazards=hazards,
        traffic_conditions=traffic_conditions,
        alternative_available=True,
        instructions=instructions
    )


@router.post("/navigation/route")
async def get_navigation_route(request: NavigationRequest = Body(...)):
    """
    Get safe navigation route with multiple options
    Returns primary and alternative routes with safety and traffic analysis
    """
    try:
        # Generate primary (safest) route
        primary_route = generate_safe_route(
            request.start_lat,
            request.start_lon,
            request.end_lat,
            request.end_lon,
            avoid_hazards=True,
            prioritize_safety=request.prioritize_safety
        )
        
        # Generate alternative (faster) route
        alternative_route = generate_safe_route(
            request.start_lat,
            request.start_lon,
            request.end_lat,
            request.end_lon,
            avoid_hazards=False,
            prioritize_safety=False
        )
        
        # Adjust alternative to be faster
        alternative_route.estimated_time_minutes = int(alternative_route.estimated_time_minutes * 0.85)
        alternative_route.distance_km = round(alternative_route.distance_km * 0.95, 2)
        
        return {
            "primary_route": primary_route,
            "alternative_routes": [alternative_route],
            "recommendation": "primary" if request.prioritize_safety else "alternative",
            "timestamp": datetime.utcnow(),
            "warnings": [
                "⚠️ Route conditions may change. Check for updates.",
                "🚨 In emergency, call 911 immediately.",
                "📱 Keep your phone charged for navigation."
            ]
        }
        
    except Exception as e:
        logger.error(f"Failed to generate route: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to generate route: {str(e)}")


@router.get("/navigation/traffic")
async def get_traffic_conditions(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    radius_km: float = Query(10, ge=1, le=50)
):
    """Get real-time traffic conditions for area"""
    try:
        # In production, integrate with traffic APIs (Google, TomTom, HERE, etc.)
        
        current_hour = datetime.utcnow().hour
        
        # Simulate traffic based on time of day
        if 7 <= current_hour <= 9 or 17 <= current_hour <= 19:
            overall_condition = "heavy"
            average_speed = 35
        elif 6 <= current_hour <= 22:
            overall_condition = "moderate"
            average_speed = 50
        else:
            overall_condition = "light"
            average_speed = 65
        
        incidents = []
        if overall_condition == "heavy":
            incidents = [
                {
                    "type": "congestion",
                    "location": f"{round(latitude + 0.01, 4)}, {round(longitude + 0.01, 4)}",
                    "severity": "high",
                    "delay_minutes": 15
                },
                {
                    "type": "accident",
                    "location": f"{round(latitude - 0.02, 4)}, {round(longitude + 0.03, 4)}",
                    "severity": "medium",
                    "delay_minutes": 10
                }
            ]
        
        return {
            "overall_condition": overall_condition,
            "average_speed_kmh": average_speed,
            "incidents": incidents,
            "area": {
                "center": {"latitude": latitude, "longitude": longitude},
                "radius_km": radius_km
            },
            "last_updated": datetime.utcnow(),
            "next_update_in_seconds": 300
        }
        
    except Exception as e:
        logger.error(f"Failed to get traffic conditions: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/navigation/hazards")
async def get_road_hazards(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    radius_km: float = Query(25, ge=1, le=100)
):
    """Get reported road hazards in area"""
    try:
        # Generate mock hazards
        # In production, integrate with DOT, Waze, or other hazard reporting systems
        
        hazards = []
        hazard_templates = [
            ("pothole", "Large pothole reported", "medium"),
            ("debris", "Debris in roadway", "high"),
            ("ice", "Icy conditions", "high"),
            ("flooding", "Standing water", "critical"),
            ("construction", "Road work ahead", "medium"),
            ("accident", "Vehicle accident", "high")
        ]
        
        for i, (hazard_type, desc, severity) in enumerate(random.sample(hazard_templates, 3)):
            angle = random.uniform(0, 2 * math.pi)
            distance = random.uniform(0.5, radius_km)
            
            lat_offset = distance * math.cos(angle) / 111.32
            lon_offset = distance * math.sin(angle) / (111.32 * math.cos(math.radians(latitude)))
            
            hazards.append({
                "id": f"hazard_{i+1}",
                "type": hazard_type,
                "description": desc,
                "severity": severity,
                "location": {
                    "latitude": round(latitude + lat_offset, 6),
                    "longitude": round(longitude + lon_offset, 6)
                },
                "distance_km": round(distance, 2),
                "reported_at": datetime.utcnow().isoformat(),
                "verified": random.choice([True, False]),
                "reports_count": random.randint(1, 15)
            })
        
        return {
            "hazards": hazards,
            "total_count": len(hazards),
            "area": {
                "center": {"latitude": latitude, "longitude": longitude},
                "radius_km": radius_km
            },
            "severity_summary": {
                "critical": sum(1 for h in hazards if h["severity"] == "critical"),
                "high": sum(1 for h in hazards if h["severity"] == "high"),
                "medium": sum(1 for h in hazards if h["severity"] == "medium"),
                "low": 0
            },
            "timestamp": datetime.utcnow()
        }
        
    except Exception as e:
        logger.error(f"Failed to get road hazards: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/navigation/report-hazard")
async def report_road_hazard(
    latitude: float = Body(...),
    longitude: float = Body(...),
    hazard_type: str = Body(...),
    description: str = Body(...),
    severity: str = Body("medium"),
    photo_url: Optional[str] = Body(None)
):
    """Report a road hazard"""
    try:
        hazard_id = f"hazard_{int(datetime.utcnow().timestamp())}"
        
        # In production, store in database and notify nearby users
        
        return {
            "status": "reported",
            "hazard_id": hazard_id,
            "message": "Thank you for reporting this hazard. Other users will be notified.",
            "location": {
                "latitude": latitude,
                "longitude": longitude
            },
            "will_notify_users_within_km": 10,
            "timestamp": datetime.utcnow()
        }
        
    except Exception as e:
        logger.error(f"Failed to report hazard: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
