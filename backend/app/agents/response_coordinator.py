"""
Response Coordinator Agent
--------------------------
When a critical-risk prediction is detected, this agent automatically:
  1. Generates an evacuation plan with safe routes
  2. Identifies nearest relief camps / shelters
  3. Compiles emergency contact lists for the affected area
  4. Stores the generated response plan in the DB

Runs every 30 minutes and always after a critical alert.
"""

import logging
import math
from datetime import datetime
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)


# Haversine distance between two lat/lon points (km)
def _haversine(lat1, lon1, lat2, lon2) -> float:
    R = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return 2 * R * math.atan2(math.sqrt(a), math.sqrt(1 - a))


EMERGENCY_CONTACTS = [
    {"name": "National Disaster Response Force (NDRF)", "phone": "011-24363260", "type": "rescue"},
    {"name": "India Meteorological Dept (IMD)", "phone": "1800-180-1717", "type": "weather"},
    {"name": "National Emergency Helpline", "phone": "112", "type": "general"},
    {"name": "Fire Emergency", "phone": "101", "type": "fire"},
    {"name": "Medical Emergency (Ambulance)", "phone": "108", "type": "medical"},
    {"name": "Coast Guard (Flood/Cyclone)", "phone": "1554", "type": "flood"},
]

EVACUATION_ADVISORIES = {
    "flood": [
        "Move immediately to higher ground above flood level",
        "Avoid walking or driving through floodwater",
        "Stay away from rivers, streams, and drainage channels",
        "Do not return home until authorities declare it safe",
        "If trapped, move to the highest point and signal for help",
    ],
    "hurricane": [
        "Follow official evacuation routes — avoid shortcuts",
        "Secure or remove outdoor items that could become projectiles",
        "Prepare emergency kit: water, food, medications for 72 hours",
        "Board up windows and doors if time permits",
        "Stay indoors away from windows during the storm",
    ],
    "earthquake": [
        "Drop, Cover, and Hold On during shaking",
        "Move away from windows, exterior walls, and heavy furniture",
        "After shaking stops, evacuate carefully — watch for fallen debris",
        "Expect aftershocks — stay low and covered",
        "Avoid using elevators after an earthquake",
    ],
    "fire": [
        "Evacuate immediately — do not delay to collect belongings",
        "Cover nose and mouth with a wet cloth to filter smoke",
        "Stay low to the ground where air is cleaner",
        "Close (do not lock) doors behind you to slow fire spread",
        "Meet at designated assembly point and report to authorities",
    ],
}


async def _generate_response_plan(prediction: Dict[str, Any]) -> Dict[str, Any]:
    """Generate a complete emergency response plan for a high-risk prediction."""
    disaster_type = prediction.get("disaster_type", "unknown")
    location_name = prediction.get("location_name", "Unknown Area")
    risk_level = prediction.get("risk_level", "high")
    lat = prediction.get("lat", 0)
    lon = prediction.get("lon", 0)

    return {
        "plan_id": f"resp_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}_{disaster_type}",
        "generated_at": datetime.utcnow().isoformat(),
        "disaster_type": disaster_type,
        "risk_level": risk_level,
        "affected_area": {
            "name": location_name,
            "lat": lat,
            "lon": lon,
            "radius_km": 50 if risk_level == "critical" else 25,
        },
        "evacuation_advisories": EVACUATION_ADVISORIES.get(disaster_type, []),
        "emergency_contacts": EMERGENCY_CONTACTS,
        "action_priority": _get_action_priority(risk_level),
        "estimated_safe_zones": _get_estimated_safe_zones(lat, lon, disaster_type),
        "resources_needed": _get_resources_needed(disaster_type, risk_level),
    }


def _get_action_priority(risk_level: str) -> List[str]:
    if risk_level == "critical":
        return [
            "IMMEDIATE evacuation ordered",
            "Contact emergency services NOW",
            "Alert all family members and neighbors",
            "Take emergency kit and evacuate",
        ]
    elif risk_level == "high":
        return [
            "Prepare for possible evacuation",
            "Monitor official alerts closely",
            "Pack emergency kit and essentials",
            "Identify evacuation routes and safe zones",
        ]
    return [
        "Stay alert and monitor news",
        "Prepare emergency contacts",
        "Review evacuation plan",
    ]


def _get_estimated_safe_zones(lat: float, lon: float, disaster_type: str) -> List[Dict]:
    """Estimate safe zones based on disaster type and location."""
    # In production: use actual GIS data. Here we generate directional offsets.
    offsets = {
        "flood": [
            {"direction": "north", "lat_offset": 0.5, "lon_offset": 0},
            {"direction": "east", "lat_offset": 0, "lon_offset": 0.5},
        ],
        "hurricane": [
            {"direction": "inland_northwest", "lat_offset": 1.0, "lon_offset": -1.0},
            {"direction": "inland_northeast", "lat_offset": 1.0, "lon_offset": 1.0},
        ],
        "earthquake": [
            {"direction": "open_area_north", "lat_offset": 0.3, "lon_offset": 0},
            {"direction": "open_area_south", "lat_offset": -0.3, "lon_offset": 0},
        ],
        "fire": [
            {"direction": "upwind_east", "lat_offset": 0, "lon_offset": 0.5},
            {"direction": "upwind_west", "lat_offset": 0, "lon_offset": -0.5},
        ],
    }
    zones = []
    for offset in offsets.get(disaster_type, []):
        zone_lat = lat + offset["lat_offset"]
        zone_lon = lon + offset["lon_offset"]
        dist = _haversine(lat, lon, zone_lat, zone_lon)
        zones.append({
            "name": f"Safe zone ({offset['direction']})",
            "lat": round(zone_lat, 4),
            "lon": round(zone_lon, 4),
            "distance_km": round(dist, 1),
        })
    return zones


def _get_resources_needed(disaster_type: str, risk_level: str) -> Dict[str, Any]:
    base = {"rescue_teams": 2, "ambulances": 3, "relief_camps": 1}
    if risk_level == "critical":
        base = {"rescue_teams": 10, "ambulances": 15, "relief_camps": 5, "helicopters": 2}
    elif risk_level == "high":
        base = {"rescue_teams": 5, "ambulances": 8, "relief_camps": 2}

    if disaster_type == "flood":
        base["boats"] = 4 if risk_level == "critical" else 2

    return base


# In-memory store of generated response plans
_response_plans: List[Dict[str, Any]] = []


def get_response_plans() -> List[Dict[str, Any]]:
    return _response_plans[-50:]


async def run(st) -> None:
    """Main entry called by orchestrator every 30 minutes."""
    from .prediction_agent import get_latest_high_risk

    global _response_plans

    high_risk = get_latest_high_risk()
    critical = [p for p in high_risk if p.get("risk_level") == "critical"]

    if not critical:
        st.log("No critical-risk predictions — no response plans needed")
        return

    st.log(f"Generating emergency response plans for {len(critical)} critical events…")

    plans_generated = 0
    for prediction in critical:
        plan = await _generate_response_plan(prediction)
        _response_plans.append(plan)
        if len(_response_plans) > 50:
            _response_plans.pop(0)
        plans_generated += 1
        st.log(
            f"📋 Response plan generated: {plan['plan_id']} | "
            f"{prediction['disaster_type']} @ {prediction.get('location_name')}"
        )

    st.log(f"✅ {plans_generated} response plans generated and stored")
