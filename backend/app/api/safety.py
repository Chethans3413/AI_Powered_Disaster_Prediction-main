"""
Safety Protocols and Road Incident Management API
Provides safety guidance, incident protocols, and real-time assistance
"""

from fastapi import APIRouter, HTTPException, Query, Body
from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional
from datetime import datetime
from enum import Enum
import logging

router = APIRouter()
logger = logging.getLogger(__name__)


class IncidentType(str, Enum):
    """Types of road incidents"""
    TRAFFIC_JAM = "traffic_jam"
    ACCIDENT = "accident"
    BREAKDOWN = "breakdown"
    SEVERE_WEATHER = "severe_weather"
    ROAD_HAZARD = "road_hazard"
    MEDICAL_EMERGENCY = "medical_emergency"
    NATURAL_DISASTER = "natural_disaster"


class SafetyProtocol(BaseModel):
    """Safety protocol response"""
    incident_type: str
    priority: str  # critical, high, medium, low
    immediate_actions: List[str]
    detailed_steps: List[Dict[str, str]]
    warnings: List[str]
    emergency_numbers: List[str]
    estimated_response_time: Optional[str]
    additional_resources: List[str]


class LocationBasedContact(BaseModel):
    """Location-based emergency contact"""
    service_type: str
    name: str
    phone: str
    address: Optional[str]
    distance_km: float
    available: bool
    response_time_minutes: Optional[int]
    coordinates: Dict[str, float]


class SafetyStatus(BaseModel):
    """User safety status update"""
    user_id: Optional[str]
    location: Dict[str, float]
    incident_type: str
    severity: str
    description: Optional[str]
    requires_assistance: bool
    timestamp: datetime


@router.get("/safety/protocol")
async def get_safety_protocol(
    incident_type: IncidentType = Query(..., description="Type of incident"),
    latitude: float = Query(..., ge=-90, le=90, description="Current latitude"),
    longitude: float = Query(..., ge=-180, le=180, description="Current longitude")
):
    """
    Get safety protocols for specific incident types
    Returns step-by-step safety instructions based on incident type
    """
    try:
        protocols = {
            IncidentType.TRAFFIC_JAM: SafetyProtocol(
                incident_type="traffic_jam",
                priority="medium",
                immediate_actions=[
                    "Stay calm and remain in your vehicle",
                    "Turn on hazard lights if stopping",
                    "Keep doors locked",
                    "Monitor emergency radio frequencies"
                ],
                detailed_steps=[
                    {
                        "step": "1",
                        "action": "Assess the Situation",
                        "description": "Determine if this is a normal traffic jam or emergency-related congestion"
                    },
                    {
                        "step": "2",
                        "action": "Stay Informed",
                        "description": "Listen to local traffic reports and emergency broadcasts"
                    },
                    {
                        "step": "3",
                        "action": "Conserve Resources",
                        "description": "Turn off engine if stopped for extended period to save fuel"
                    },
                    {
                        "step": "4",
                        "action": "Communicate",
                        "description": "Inform family/friends of your location and situation"
                    },
                    {
                        "step": "5",
                        "action": "Be Patient",
                        "description": "Wait for traffic to clear or follow evacuation guidance"
                    }
                ],
                warnings=[
                    "Do not exit vehicle in high-speed traffic areas",
                    "Avoid aggressive driving or unsafe maneuvers",
                    "Be aware of your fuel level"
                ],
                emergency_numbers=["911", "511 (Traffic Info)"],
                estimated_response_time="Variable",
                additional_resources=[
                    "Local traffic apps",
                    "Emergency radio stations",
                    "GPS navigation with traffic updates"
                ]
            ),
            IncidentType.ACCIDENT: SafetyProtocol(
                incident_type="accident",
                priority="critical",
                immediate_actions=[
                    "🚨 CALL 911 IMMEDIATELY if there are injuries",
                    "Move to safety if vehicle is drivable",
                    "Turn on hazard lights",
                    "Set up warning triangles if safe to do so",
                    "Check for injuries - yourself and others"
                ],
                detailed_steps=[
                    {
                        "step": "1",
                        "action": "Ensure Safety",
                        "description": "Check for immediate dangers (fire, leaking fluids, oncoming traffic)"
                    },
                    {
                        "step": "2",
                        "action": "Call Emergency Services",
                        "description": "Dial 911 and provide exact location, number of vehicles, injuries"
                    },
                    {
                        "step": "3",
                        "action": "Provide First Aid",
                        "description": "If trained, provide first aid. DO NOT move injured persons unless immediate danger"
                    },
                    {
                        "step": "4",
                        "action": "Document the Scene",
                        "description": "Take photos, exchange information with other drivers, get witness contacts"
                    },
                    {
                        "step": "5",
                        "action": "Wait for Authorities",
                        "description": "Stay at scene until police arrive. Provide statement to officers"
                    },
                    {
                        "step": "6",
                        "action": "Notify Insurance",
                        "description": "Contact your insurance company as soon as possible"
                    }
                ],
                warnings=[
                    "⚠️ NEVER admit fault at the scene",
                    "⚠️ DO NOT move seriously injured persons",
                    "⚠️ Watch for secondary accidents",
                    "⚠️ Be aware of fire hazards"
                ],
                emergency_numbers=["911", "Non-emergency: 311"],
                estimated_response_time="5-15 minutes",
                additional_resources=[
                    "First aid kit",
                    "Emergency contact cards",
                    "Accident report forms"
                ]
            ),
            IncidentType.BREAKDOWN: SafetyProtocol(
                incident_type="breakdown",
                priority="medium",
                immediate_actions=[
                    "Move vehicle to shoulder if possible",
                    "Turn on hazard lights",
                    "Stay inside vehicle with seatbelt on",
                    "Call roadside assistance",
                    "Place warning triangles behind vehicle"
                ],
                detailed_steps=[
                    {
                        "step": "1",
                        "action": "Get to Safety",
                        "description": "Pull over to the right shoulder, away from traffic"
                    },
                    {
                        "step": "2",
                        "action": "Make Vehicle Visible",
                        "description": "Turn on hazard lights, raise hood, use flares or triangles"
                    },
                    {
                        "step": "3",
                        "action": "Stay Inside",
                        "description": "Remain in vehicle with doors locked and seatbelt fastened"
                    },
                    {
                        "step": "4",
                        "action": "Call for Help",
                        "description": "Contact roadside assistance, family, or towing service"
                    },
                    {
                        "step": "5",
                        "action": "Be Cautious of Strangers",
                        "description": "If someone offers help, talk through a slightly open window"
                    },
                    {
                        "step": "6",
                        "action": "Exit Carefully",
                        "description": "If you must exit, use passenger side away from traffic"
                    }
                ],
                warnings=[
                    "Never stand behind or in front of your vehicle",
                    "Don't accept rides from strangers",
                    "Be especially careful at night"
                ],
                emergency_numbers=["911 (if unsafe)", "AAA: 1-800-AAA-HELP"],
                estimated_response_time="30-60 minutes",
                additional_resources=[
                    "Roadside assistance membership",
                    "Jumper cables",
                    "Basic tools",
                    "Spare tire kit"
                ]
            ),
            IncidentType.SEVERE_WEATHER: SafetyProtocol(
                incident_type="severe_weather",
                priority="high",
                immediate_actions=[
                    "Find immediate shelter",
                    "Avoid driving if possible",
                    "Monitor weather alerts",
                    "Prepare emergency supplies",
                    "Follow evacuation orders"
                ],
                detailed_steps=[
                    {
                        "step": "1",
                        "action": "Assess Conditions",
                        "description": "Determine severity: heavy rain, snow, wind, tornado, etc."
                    },
                    {
                        "step": "2",
                        "action": "Find Safe Location",
                        "description": "Pull over if visibility is poor or conditions dangerous"
                    },
                    {
                        "step": "3",
                        "action": "Avoid Flood Waters",
                        "description": "NEVER drive through standing water - 'Turn Around, Don't Drown'"
                    },
                    {
                        "step": "4",
                        "action": "Tornado Protocol",
                        "description": "If tornado: park, keep seatbelt on, cover head, below window level"
                    },
                    {
                        "step": "5",
                        "action": "Stay Informed",
                        "description": "Monitor NOAA Weather Radio and emergency alerts"
                    },
                    {
                        "step": "6",
                        "action": "Wait It Out",
                        "description": "Do not resume travel until conditions improve significantly"
                    }
                ],
                warnings=[
                    "⚠️ Just 6 inches of water can sweep away a vehicle",
                    "⚠️ Do not take shelter under overpasses during tornado",
                    "⚠️ Avoid downed power lines",
                    "⚠️ Be aware of flash flooding"
                ],
                emergency_numbers=["911", "NOAA Weather Radio"],
                estimated_response_time="Variable",
                additional_resources=[
                    "Weather radio",
                    "Emergency supplies in vehicle",
                    "Flashlight and batteries"
                ]
            ),
            IncidentType.MEDICAL_EMERGENCY: SafetyProtocol(
                incident_type="medical_emergency",
                priority="critical",
                immediate_actions=[
                    "🚨 CALL 911 IMMEDIATELY",
                    "Pull over safely if you're the driver",
                    "Begin CPR if trained and necessary",
                    "Use AED if available",
                    "Stay calm and follow dispatcher instructions"
                ],
                detailed_steps=[
                    {
                        "step": "1",
                        "action": "Call 911",
                        "description": "Provide exact location, nature of emergency, patient condition"
                    },
                    {
                        "step": "2",
                        "action": "Check Responsiveness",
                        "description": "Gently shake and shout. Check for breathing and pulse"
                    },
                    {
                        "step": "3",
                        "action": "Begin Life-Saving Measures",
                        "description": "If trained: CPR, control bleeding, treat shock"
                    },
                    {
                        "step": "4",
                        "action": "Keep Patient Comfortable",
                        "description": "Keep warm, reassure, do not give food or drink"
                    },
                    {
                        "step": "5",
                        "action": "Gather Information",
                        "description": "Medical history, medications, allergies for first responders"
                    },
                    {
                        "step": "6",
                        "action": "Guide Emergency Services",
                        "description": "Have someone flag down ambulance, provide clear directions"
                    }
                ],
                warnings=[
                    "⚠️ Do not move patient unless immediate danger",
                    "⚠️ Do not give anything by mouth to unconscious person",
                    "⚠️ Time is critical - every second counts"
                ],
                emergency_numbers=["911", "Poison Control: 1-800-222-1222"],
                estimated_response_time="5-10 minutes",
                additional_resources=[
                    "First aid certification",
                    "Vehicle first aid kit",
                    "Medical information cards"
                ]
            )
        }
        
        protocol = protocols.get(incident_type)
        if not protocol:
            raise HTTPException(status_code=404, detail="Protocol not found for incident type")
        
        return {
            "protocol": protocol,
            "location": {
                "latitude": latitude,
                "longitude": longitude
            },
            "timestamp": datetime.utcnow(),
            "additional_help": {
                "message": "Help is on the way. Stay safe!",
                "nearest_services": await get_nearest_emergency_services(latitude, longitude)
            }
        }
        
    except Exception as e:
        logger.error(f"Failed to get safety protocol: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get safety protocol: {str(e)}")


async def get_nearest_emergency_services(latitude: float, longitude: float) -> List[Dict]:
    """Get nearest emergency services based on location"""
    # This would integrate with real emergency services databases
    # For now, returning mock data
    return [
        {
            "type": "Hospital",
            "name": "Emergency Medical Center",
            "distance_km": 3.2,
            "phone": "(555) 123-HOSP"
        },
        {
            "type": "Police Station",
            "name": "Central Police Department",
            "distance_km": 2.5,
            "phone": "911"
        },
        {
            "type": "Fire Station",
            "name": "Fire Station 51",
            "distance_km": 1.8,
            "phone": "911"
        }
    ]


@router.post("/safety/status")
async def update_safety_status(
    status: SafetyStatus = Body(..., description="User safety status update")
):
    """
    Update user safety status
    Allows users to report their current situation and request assistance
    """
    try:
        # In production, this would store status in database and trigger alerts
        response = {
            "status": "received",
            "timestamp": datetime.utcnow(),
            "status_id": f"status_{int(datetime.utcnow().timestamp())}",
            "message": "Your status has been recorded"
        }
        
        if status.requires_assistance:
            response["alert"] = {
                "message": "Emergency services have been notified",
                "estimated_response": "5-15 minutes",
                "tracking": "Active"
            }
            
        return response
        
    except Exception as e:
        logger.error(f"Failed to update safety status: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to update safety status: {str(e)}")


@router.get("/safety/tips")
async def get_safety_tips(
    category: str = Query("general", description="Category: driving, weather, emergency, disaster")
):
    """
    Get general safety tips and best practices
    """
    try:
        tips = {
            "driving": [
                "Always wear your seatbelt",
                "Keep a safe following distance (3-second rule)",
                "Avoid distracted driving - no phone use",
                "Check mirrors every 5-8 seconds",
                "Adjust speed for weather conditions",
                "Keep emergency supplies in vehicle",
                "Regular vehicle maintenance is critical"
            ],
            "weather": [
                "Monitor weather forecasts before travel",
                "Avoid travel during severe weather warnings",
                "Never drive through flooded roads",
                "Keep full tank of gas in winter",
                "Clear all windows and mirrors of ice/snow",
                "Use headlights in rain and fog",
                "Pull off road if visibility becomes too poor"
            ],
            "emergency": [
                "Keep phone charged at all times",
                "Know your location - note mile markers",
                "Share travel plans with someone",
                "Keep emergency contact list accessible",
                "Learn basic first aid and CPR",
                "Keep flashlight and batteries in car",
                "Have physical map as backup to GPS"
            ],
            "disaster": [
                "Have evacuation plan and routes prepared",
                "Keep go-bag ready with essentials",
                "Sign up for emergency alerts",
                "Know locations of emergency shelters",
                "Keep important documents in waterproof container",
                "Maintain emergency supplies for 72 hours",
                "Establish family communication plan"
            ],
            "general": [
                "Always be aware of your surroundings",
                "Trust your instincts about safety",
                "Keep vehicle doors locked while driving",
                "Park in well-lit areas",
                "Have emergency fund for unexpected situations",
                "Keep medical information accessible",
                "Regular check of vehicle safety equipment"
            ]
        }
        
        return {
            "category": category,
            "tips": tips.get(category, tips["general"]),
            "timestamp": datetime.utcnow()
        }
        
    except Exception as e:
        logger.error(f"Failed to get safety tips: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get safety tips: {str(e)}")


@router.get("/safety/checklist")
async def get_safety_checklist():
    """
    Get vehicle safety checklist
    """
    try:
        checklist = {
            "vehicle_maintenance": [
                {"item": "Tire pressure and tread depth", "frequency": "Monthly"},
                {"item": "Oil and fluid levels", "frequency": "Monthly"},
                {"item": "Brakes inspection", "frequency": "Every 6 months"},
                {"item": "Battery condition", "frequency": "Every 6 months"},
                {"item": "Lights and signals", "frequency": "Monthly"},
                {"item": "Windshield wipers", "frequency": "Every 6 months"},
                {"item": "Spare tire condition", "frequency": "Monthly"}
            ],
            "emergency_supplies": [
                {"item": "First aid kit", "essential": True},
                {"item": "Flashlight with extra batteries", "essential": True},
                {"item": "Jumper cables", "essential": True},
                {"item": "Basic tool kit", "essential": True},
                {"item": "Water bottles", "essential": True},
                {"item": "Non-perishable snacks", "essential": True},
                {"item": "Blanket", "essential": True},
                {"item": "Phone charger (car adapter)", "essential": True},
                {"item": "Warning triangles/flares", "essential": False},
                {"item": "Fire extinguisher", "essential": False},
                {"item": "Duct tape", "essential": False},
                {"item": "Multi-tool", "essential": False}
            ],
            "documents": [
                {"item": "Driver's license", "location": "On person"},
                {"item": "Vehicle registration", "location": "Glove box"},
                {"item": "Insurance card", "location": "Glove box"},
                {"item": "Emergency contact list", "location": "Glove box"},
                {"item": "Medical information card", "location": "Wallet"}
            ]
        }
        
        return {
            "checklist": checklist,
            "last_updated": datetime.utcnow(),
            "recommendation": "Review and update your emergency supplies every 6 months"
        }
        
    except Exception as e:
        logger.error(f"Failed to get safety checklist: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to get safety checklist: {str(e)}")
