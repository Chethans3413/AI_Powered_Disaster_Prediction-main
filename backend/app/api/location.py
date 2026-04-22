"""
Location Services API
Location prediction, tracking, and emergency service location
"""

from fastapi import APIRouter, HTTPException, Query, Body
from pydantic import BaseModel
from typing import Dict, List, Optional, Any
from datetime import datetime
import logging

from backend.app.services.location_services import (
    location_service,
    LocationData,
    EmergencyService
)

router = APIRouter()
logger = logging.getLogger(__name__)


class LocationHistory(BaseModel):
    """Location history for predictions"""
    locations: List[Dict[str, Any]]


@router.get("/location/emergency-contacts")
async def get_emergency_contacts(
    latitude: float = Query(..., ge=-90, le=90, description="Current latitude"),
    longitude: float = Query(..., ge=-180, le=180, description="Current longitude"),
    radius_km: float = Query(10, ge=1, le=50, description="Search radius")
):
    """
    Get location-based emergency contacts and services
    Returns emergency numbers specific to user's country and nearby services
    """
    try:
        contacts_data = await location_service.get_location_based_emergency_contacts(
            latitude, longitude, radius_km
        )
        
        return {
            **contacts_data,
            "instructions": {
                "critical_emergency": f"🚨 Call {contacts_data['emergency_numbers'].get('emergency', '911')} for immediate life-threatening emergencies",
                "medical": "For medical emergencies, call ambulance service",
                "police": "For security concerns, contact police",
                "fire": "For fire emergencies, call fire department"
            },
            "safety_tips": [
                "Save emergency numbers in your phone",
                "Know your exact location before calling",
                "Stay on the line with emergency services",
                "Follow dispatcher instructions carefully"
            ]
        }
        
    except Exception as e:
        logger.error(f"Failed to get emergency contacts: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/location/predict")
async def predict_location(
    current_latitude: float = Body(...),
    current_longitude: float = Body(...),
    current_speed: Optional[float] = Body(None),
    current_heading: Optional[float] = Body(None),
    location_history: Optional[List[Dict]] = Body(None),
    time_horizon_minutes: int = Body(30, ge=5, le=120)
):
    """
    Predict future location based on current trajectory and history
    Useful for pre-emptive route planning and safety alerts
    """
    try:
        # Create current location data
        current_loc = LocationData(
            latitude=current_latitude,
            longitude=current_longitude,
            timestamp=datetime.utcnow(),
            speed=current_speed,
            heading=current_heading
        )
        
        # Convert history to LocationData objects
        history = []
        if location_history:
            for loc in location_history[-10:]:  # Last 10 points
                history.append(LocationData(
                    latitude=loc.get("latitude"),
                    longitude=loc.get("longitude"),
                    timestamp=datetime.fromisoformat(loc.get("timestamp", datetime.utcnow().isoformat())),
                    speed=loc.get("speed"),
                    heading=loc.get("heading")
                ))
        
        # Get prediction
        prediction = await location_service.predict_location(
            current_loc,
            history,
            time_horizon_minutes
        )
        
        # Find potential destinations along predicted path
        destinations = []
        if prediction.predicted_locations:
            last_predicted = prediction.predicted_locations[-1]
            destinations = await location_service.find_safe_destination(
                last_predicted["latitude"],
                last_predicted["longitude"],
                "shelter",
                25
            )
        
        return {
            "prediction": prediction.dict(),
            "nearby_destinations": destinations[:5],
            "recommendations": [
                "Based on your current trajectory, you're heading in a safe direction",
                "Consider these nearby safe locations if needed",
                "Keep monitoring weather and traffic conditions"
            ] if prediction.confidence > 0.7 else [
                "Not enough data for accurate prediction",
                "Continue providing location updates",
                "Stay on well-traveled routes"
            ],
            "timestamp": datetime.utcnow()
        }
        
    except Exception as e:
        logger.error(f"Failed to predict location: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/location/track")
async def add_location_tracking(
    latitude: float = Body(...),
    longitude: float = Body(...),
    altitude: Optional[float] = Body(None),
    accuracy: Optional[float] = Body(None),
    speed: Optional[float] = Body(None),
    heading: Optional[float] = Body(None)
):
    """
    Add location to tracking history
    Helps build trajectory for predictions and emergency response
    """
    try:
        location = LocationData(
            latitude=latitude,
            longitude=longitude,
            altitude=altitude,
            accuracy=accuracy,
            timestamp=datetime.utcnow(),
            speed=speed,
            heading=heading
        )
        
        location_service.add_location_to_history(location)
        
        return {
            "status": "tracked",
            "location": {
                "latitude": latitude,
                "longitude": longitude
            },
            "timestamp": datetime.utcnow(),
            "history_size": len(location_service.location_history),
            "message": "Location added to tracking history"
        }
        
    except Exception as e:
        logger.error(f"Failed to track location: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/location/nearest-hospital")
async def get_nearest_hospital(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    max_distance_km: float = Query(25, ge=1, le=100)
):
    """Get nearest hospital with emergency services"""
    try:
        services = location_service._generate_nearby_services(
            latitude, longitude, max_distance_km
        )
        
        hospitals = [s for s in services if s.type == "Hospital"]
        
        if not hospitals:
            return {
                "found": False,
                "message": "No hospitals found within range",
                "recommendation": "Expand search radius or call emergency services"
            }
        
        nearest = hospitals[0]
        
        return {
            "found": True,
            "hospital": {
                "name": nearest.name,
                "address": nearest.address,
                "phone": nearest.phone,
                "distance_km": nearest.distance_km,
                "estimated_arrival_minutes": int(nearest.distance_km * 2),
                "location": {
                    "latitude": nearest.latitude,
                    "longitude": nearest.longitude
                },
                "specialties": nearest.specialties,
                "available_24_7": nearest.available_24_7
            },
            "all_hospitals": [
                {
                    "name": h.name,
                    "distance_km": h.distance_km,
                    "phone": h.phone
                }
                for h in hospitals[:5]
            ],
            "emergency_instructions": [
                f"🚨 Call {nearest.phone} before arriving",
                "Bring ID and insurance information",
                "Note any allergies or medications",
                "If critical, call ambulance instead of driving"
            ],
            "timestamp": datetime.utcnow()
        }
        
    except Exception as e:
        logger.error(f"Failed to find nearest hospital: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/location/safe-zones")
async def get_safe_zones(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180),
    radius_km: float = Query(10, ge=1, le=50)
):
    """
    Get designated safe zones in the area
    Includes shelters, high ground, and community centers
    """
    try:
        safe_zones = await location_service.find_safe_destination(
            latitude, longitude, "shelter", radius_km
        )
        
        return {
            "safe_zones": safe_zones,
            "count": len(safe_zones),
            "area": {
                "center": {"latitude": latitude, "longitude": longitude},
                "radius_km": radius_km
            },
            "recommendations": [
                "Choose the nearest safe zone with available capacity",
                "Bring emergency supplies and identification",
                "Follow official evacuation orders",
                "Check zone status before traveling"
            ],
            "timestamp": datetime.utcnow()
        }
        
    except Exception as e:
        logger.error(f"Failed to get safe zones: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/location/reverse-geocode")
async def reverse_geocode(
    latitude: float = Query(..., ge=-90, le=90),
    longitude: float = Query(..., ge=-180, le=180)
):
    """
    Get address and location details from coordinates using optimized geocoding
    Fast response with fallbacks
    """
    try:
        import httpx
        import asyncio
        
        # Create basic response immediately
        basic_response = {
            "latitude": latitude,
            "longitude": longitude,
            "address": f"{latitude:.4f}, {longitude:.4f}",
            "city": "Loading...",
            "country": "Loading...",
            "timestamp": datetime.utcnow().isoformat()
        }
        
        # Try multiple geocoding services in parallel with short timeouts
        async def try_nominatim():
            """Try OpenStreetMap Nominatim"""
            try:
                nominatim_url = f"https://nominatim.openstreetmap.org/reverse?format=json&lat={latitude}&lon={longitude}&zoom=18&addressdetails=1"
                headers = {'User-Agent': 'DisasterPredictionApp/1.0'}
                
                async with httpx.AsyncClient() as client:
                    response = await client.get(nominatim_url, headers=headers, timeout=3.0)
                    
                    if response.status_code == 200:
                        data = response.json()
                        address_data = data.get('address', {})
                        
                        # Extract detailed address
                        city = (address_data.get('city') or 
                               address_data.get('town') or 
                               address_data.get('village') or 
                               address_data.get('county') or 
                               'Unknown City')
                        
                        country = address_data.get('country', 'Unknown Country')
                        
                        # Build full address
                        address_parts = []
                        if address_data.get('house_number') and address_data.get('road'):
                            address_parts.append(f"{address_data['house_number']} {address_data['road']}")
                        elif address_data.get('road'):
                            address_parts.append(address_data['road'])
                        
                        if city != 'Unknown City':
                            address_parts.append(city)
                        if address_data.get('state'):
                            address_parts.append(address_data['state'])
                        if country != 'Unknown Country':
                            address_parts.append(country)
                        
                        full_address = ', '.join(address_parts) if address_parts else data.get('display_name', f"{latitude:.4f}, {longitude:.4f}")
                        
                        return {
                            "service": "nominatim",
                            "address": full_address,
                            "city": city,
                            "country": country,
                            "details": address_data
                        }
            except Exception as e:
                logger.warning(f"Nominatim geocoding failed: {e}")
                return None
        
        async def try_bigdatacloud():
            """Try BigDataCloud (backup service)"""
            try:
                bdc_url = f"https://api.bigdatacloud.net/data/reverse-geocode-client?latitude={latitude}&longitude={longitude}&localityLanguage=en"
                
                async with httpx.AsyncClient() as client:
                    response = await client.get(bdc_url, timeout=2.0)
                    
                    if response.status_code == 200:
                        data = response.json()
                        
                        city = (data.get('city') or 
                               data.get('locality') or 
                               data.get('principalSubdivision') or 
                               'Unknown City')
                        
                        country = data.get('countryName', 'Unknown Country')
                        address = data.get('display_name', f"{latitude:.4f}, {longitude:.4f}")
                        
                        return {
                            "service": "bigdatacloud",
                            "address": address,
                            "city": city,
                            "country": country,
                            "details": data
                        }
            except Exception as e:
                logger.warning(f"BigDataCloud geocoding failed: {e}")
                return None
        
        # Run geocoding services in parallel with timeout
        try:
            results = await asyncio.wait_for(
                asyncio.gather(
                    try_nominatim(),
                    try_bigdatacloud(),
                    return_exceptions=True
                ),
                timeout=4.0  # Overall timeout
            )
            
            # Use first successful result
            for result in results:
                if result and isinstance(result, dict) and result.get('address'):
                    return {
                        "latitude": latitude,
                        "longitude": longitude,
                        "address": result['address'],
                        "city": result['city'],
                        "country": result['country'],
                        "source": result['service'],
                        "timestamp": datetime.utcnow().isoformat()
                    }
        
        except asyncio.TimeoutError:
            logger.warning("Geocoding timeout, returning coordinates only")
        
        # If all geocoding fails, return coordinates with basic country detection
        from app.services.location_services import LocationService
        location_service = LocationService()
        country_code = location_service.get_country_from_coordinates(latitude, longitude)
        
        country_names = {
            'US': 'United States',
            'CA': 'Canada', 
            'UK': 'United Kingdom',
            'IN': 'India',
            'AU': 'Australia'
        }
        
        return {
            "latitude": latitude,
            "longitude": longitude,
            "address": f"{latitude:.4f}, {longitude:.4f}",
            "city": "Unknown City",
            "country": country_names.get(country_code, country_code),
            "country_code": country_code,
            "source": "coordinates",
            "timestamp": datetime.utcnow().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Reverse geocoding error: {e}")
        return {
            "latitude": latitude,
            "longitude": longitude,
            "address": f"{latitude:.4f}, {longitude:.4f}",
            "city": "Error",
            "country": "Error",
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat()
        }
        raise HTTPException(status_code=500, detail=str(e))
