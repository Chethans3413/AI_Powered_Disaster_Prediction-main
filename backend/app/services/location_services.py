"""
Location-Based Services
Provides real-time location tracking, emergency contact detection, and location predictions
"""

import math
import asyncio
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime, timedelta
from pydantic import BaseModel
import logging
import random

logger = logging.getLogger(__name__)


class LocationData(BaseModel):
    """Location data model"""
    latitude: float
    longitude: float
    altitude: Optional[float] = None
    accuracy: Optional[float] = None
    timestamp: datetime
    speed: Optional[float] = None
    heading: Optional[float] = None


class EmergencyService(BaseModel):
    """Emergency service information"""
    type: str
    name: str
    address: str
    phone: str
    latitude: float
    longitude: float
    distance_km: float
    response_time_minutes: Optional[int]
    available_24_7: bool
    specialties: List[str]


class LocationPrediction(BaseModel):
    """Predicted location and route"""
    current_location: Dict[str, float]
    predicted_locations: List[Dict[str, Any]]
    confidence: float
    time_horizon_minutes: int
    suggested_route: Optional[str]


class LocationService:
    """Service for location-based operations"""
    
    def __init__(self):
        # Emergency service database (in production, this would be from a real database)
        self.emergency_services_db = self._initialize_services_db()
        self.location_history = []
        
    def _initialize_services_db(self) -> Dict[str, List[Dict]]:
        """Initialize emergency services database by country/region"""
        return {
            "US": {
                "emergency": "911",
                "poison_control": "1-800-222-1222",
                "suicide_prevention": "988",
                "services": []
            },
            "UK": {
                "emergency": "999",
                "non_emergency": "111",
                "services": []
            },
            "IN": {
                "police": "100",
                "fire": "101",
                "ambulance": "102",
                "disaster": "108",
                "women_helpline": "1091",
                "child_helpline": "1098",
                "services": []
            },
            "AU": {
                "emergency": "000",
                "services": []
            },
            "CA": {
                "emergency": "911",
                "services": []
            }
        }
    
    def calculate_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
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
    
    def get_country_from_coordinates(self, latitude: float, longitude: float) -> str:
        """
        Determine country from coordinates - optimized for speed
        Uses fast fallback first, then API if needed
        """
        try:
            # Fast fallback detection first (no API call)
            fast_country = self._fallback_country_detection(latitude, longitude)
            
            # For edge cases, verify with API (timeout quickly)
            if self._is_border_area(latitude, longitude):
                import requests
                
                # Use Nominatim to get country (with short timeout)
                nominatim_url = f"https://nominatim.openstreetmap.org/reverse?format=json&lat={latitude}&lon={longitude}&zoom=3"
                headers = {'User-Agent': 'DisasterPredictionApp/1.0'}
                
                try:
                    response = requests.get(nominatim_url, headers=headers, timeout=2.0)  # Shorter timeout
                    if response.status_code == 200:
                        data = response.json()
                        country_name = data.get('address', {}).get('country', '')
                        
                        # Map country names to codes
                        country_map = {
                            'United States': 'US',
                            'United States of America': 'US',
                            'USA': 'US',
                            'Canada': 'CA',
                            'United Kingdom': 'UK',
                            'Great Britain': 'UK',
                            'India': 'IN',
                            'Bharat': 'IN',
                            'Australia': 'AU'
                        }
                        
                        # Return API country code if found, otherwise use fallback
                        api_country = country_map.get(country_name, None)
                        if api_country:
                            logger.info(f"✅ API detected country: {country_name} ({api_country}) at {latitude}, {longitude}")
                            return api_country
                except Exception as api_error:
                    logger.warning(f"API country detection failed: {api_error}")
            
            # Return fast fallback result
            logger.info(f"✅ Fast detected country: {fast_country} at {latitude}, {longitude}")
            return fast_country
            
        except Exception as e:
            logger.warning(f"Error in country detection: {e}, using US default")
            return "US"
    
    def _fallback_country_detection(self, latitude: float, longitude: float) -> str:
        """Fallback country detection using coordinate ranges"""
        if 24 <= latitude <= 50 and -125 <= longitude <= -66:
            return "US"
        elif 49 <= latitude <= 60 and -141 <= longitude <= -52:
            return "CA"
        elif 50 <= latitude <= 60 and -8 <= longitude <= 2:
            return "UK"
        elif 8 <= latitude <= 35 and 68 <= longitude <= 97:
            return "IN"
        elif -44 <= latitude <= -10 and 113 <= longitude <= 154:
            return "AU"
        else:
            return "US"  # Default
    
    def _is_border_area(self, latitude: float, longitude: float) -> bool:
        """Check if coordinates are near country borders (need API verification)"""
        # US-Canada border
        if 47 <= latitude <= 51 and -125 <= longitude <= -66:
            return True
        # US-Mexico border  
        if 24 <= latitude <= 28 and -117 <= longitude <= -93:
            return True
        # UK-Ireland border
        if 53 <= latitude <= 56 and -8 <= longitude <= -5:
            return True
        # Other major border areas can be added here
        return False
    
    async def get_location_based_emergency_contacts(
        self, 
        latitude: float, 
        longitude: float,
        radius_km: float = 10
    ) -> Dict[str, Any]:
        """Get emergency contacts based on user's location"""
        
        country = self.get_country_from_coordinates(latitude, longitude)
        contacts = self.emergency_services_db.get(country, self.emergency_services_db["US"])
        
        # Generate nearby emergency services
        services = self._generate_nearby_services(latitude, longitude, radius_km)
        
        return {
            "country": country,
            "emergency_numbers": {
                key: value for key, value in contacts.items() if key != "services"
            },
            "nearby_services": services,
            "location": {
                "latitude": latitude,
                "longitude": longitude
            },
            "timestamp": datetime.utcnow()
        }
    
    def _generate_nearby_services(
        self, 
        latitude: float, 
        longitude: float, 
        radius_km: float
    ) -> List[EmergencyService]:
        """Generate nearby emergency services"""
        
        services_templates = [
            {
                "type": "Hospital",
                "names": ["City General Hospital", "Emergency Medical Center", "Regional Hospital", 
                         "Memorial Hospital", "Community Medical Center"],
                "specialties": ["Emergency Care", "Trauma Center", "ICU", "Surgery"]
            },
            {
                "type": "Police Station",
                "names": ["Central Police Station", "District Police HQ", "Police Outpost"],
                "specialties": ["Emergency Response", "Criminal Investigation", "Traffic Control"]
            },
            {
                "type": "Fire Station",
                "names": ["Fire Station 51", "Central Fire Department", "Emergency Fire Response"],
                "specialties": ["Fire Response", "Rescue Operations", "Hazmat", "Medical First Response"]
            },
            {
                "type": "Ambulance Service",
                "names": ["Rapid Response EMS", "City Ambulance Service", "Emergency Medical Services"],
                "specialties": ["Medical Transport", "Emergency Care", "Life Support"]
            }
        ]
        
        services = []
        for template in services_templates:
            # Generate 2-3 services of each type
            for i in range(random.randint(2, 3)):
                # Random location within radius
                angle = random.uniform(0, 2 * math.pi)
                distance = random.uniform(0.5, radius_km)
                
                lat_offset = distance * math.cos(angle) / 111.32
                lon_offset = distance * math.sin(angle) / (111.32 * math.cos(math.radians(latitude)))
                
                service_lat = latitude + lat_offset
                service_lon = longitude + lon_offset
                
                actual_distance = self.calculate_distance(latitude, longitude, service_lat, service_lon)
                
                service = EmergencyService(
                    type=template["type"],
                    name=random.choice(template["names"]),
                    address=f"{random.randint(100, 9999)} {random.choice(['Main', 'Oak', 'Pine', 'Elm', 'Maple'])} Street",
                    phone=f"(555) {random.randint(100, 999)}-{random.randint(1000, 9999)}",
                    latitude=service_lat,
                    longitude=service_lon,
                    distance_km=round(actual_distance, 2),
                    response_time_minutes=int(actual_distance * 3 + random.randint(2, 8)),
                    available_24_7=True,
                    specialties=template["specialties"]
                )
                services.append(service)
        
        # Sort by distance
        services.sort(key=lambda x: x.distance_km)
        return services[:10]  # Return top 10 nearest
    
    async def predict_location(
        self,
        current_location: LocationData,
        history: List[LocationData],
        time_horizon_minutes: int = 30
    ) -> LocationPrediction:
        """
        Predict future location based on current trajectory and history
        """
        
        if len(history) < 2:
            # Not enough data for prediction
            return LocationPrediction(
                current_location={
                    "latitude": current_location.latitude,
                    "longitude": current_location.longitude
                },
                predicted_locations=[],
                confidence=0.0,
                time_horizon_minutes=time_horizon_minutes,
                suggested_route=None
            )
        
        # Calculate velocity and direction
        recent_points = history[-5:]  # Last 5 points
        
        # Calculate average speed and direction
        total_distance = 0
        total_time = 0
        avg_heading = 0
        
        for i in range(len(recent_points) - 1):
            p1 = recent_points[i]
            p2 = recent_points[i + 1]
            
            distance = self.calculate_distance(
                p1.latitude, p1.longitude,
                p2.latitude, p2.longitude
            )
            time_diff = (p2.timestamp - p1.timestamp).total_seconds() / 3600  # hours
            
            if time_diff > 0:
                total_distance += distance
                total_time += time_diff
                
                # Calculate heading
                heading = self._calculate_bearing(
                    p1.latitude, p1.longitude,
                    p2.latitude, p2.longitude
                )
                avg_heading += heading
        
        avg_speed = total_distance / total_time if total_time > 0 else 0  # km/h
        avg_heading = avg_heading / (len(recent_points) - 1) if len(recent_points) > 1 else 0
        
        # Generate predicted locations
        predicted_locations = []
        prediction_intervals = [5, 10, 15, 20, 30]  # minutes
        
        for interval in prediction_intervals:
            if interval <= time_horizon_minutes:
                # Calculate predicted position
                distance_km = (avg_speed * interval) / 60  # distance in km
                
                # Convert to lat/lon offset
                lat_offset = distance_km * math.cos(math.radians(avg_heading)) / 111.32
                lon_offset = distance_km * math.sin(math.radians(avg_heading)) / (
                    111.32 * math.cos(math.radians(current_location.latitude))
                )
                
                predicted_lat = current_location.latitude + lat_offset
                predicted_lon = current_location.longitude + lon_offset
                
                predicted_locations.append({
                    "latitude": predicted_lat,
                    "longitude": predicted_lon,
                    "time_from_now_minutes": interval,
                    "confidence": max(0.5, 1.0 - (interval / time_horizon_minutes) * 0.5)
                })
        
        # Calculate overall confidence based on data consistency
        confidence = min(0.95, len(history) / 10 * 0.8 + 0.2)
        
        return LocationPrediction(
            current_location={
                "latitude": current_location.latitude,
                "longitude": current_location.longitude,
                "speed_kmh": avg_speed,
                "heading_degrees": avg_heading
            },
            predicted_locations=predicted_locations,
            confidence=confidence,
            time_horizon_minutes=time_horizon_minutes,
            suggested_route="Continue on current trajectory"
        )
    
    def _calculate_bearing(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """Calculate bearing between two points"""
        lat1_rad = math.radians(lat1)
        lat2_rad = math.radians(lat2)
        dlon_rad = math.radians(lon2 - lon1)
        
        x = math.sin(dlon_rad) * math.cos(lat2_rad)
        y = math.cos(lat1_rad) * math.sin(lat2_rad) - math.sin(lat1_rad) * math.cos(lat2_rad) * math.cos(dlon_rad)
        
        bearing = math.atan2(x, y)
        bearing_degrees = math.degrees(bearing)
        
        # Convert to 0-360 range
        return (bearing_degrees + 360) % 360
    
    def add_location_to_history(self, location: LocationData):
        """Add location to history for prediction"""
        self.location_history.append(location)
        
        # Keep only last 100 points
        if len(self.location_history) > 100:
            self.location_history = self.location_history[-100:]
    
    async def find_safe_destination(
        self,
        current_lat: float,
        current_lon: float,
        destination_type: str = "shelter",
        max_distance_km: float = 50
    ) -> List[Dict]:
        """Find safe destinations (shelters, hospitals, etc.)"""
        
        # In production, query real database
        # For now, generate mock data
        destinations = []
        
        if destination_type == "shelter":
            for i in range(5):
                angle = random.uniform(0, 2 * math.pi)
                distance = random.uniform(1, max_distance_km)
                
                lat_offset = distance * math.cos(angle) / 111.32
                lon_offset = distance * math.sin(angle) / (111.32 * math.cos(math.radians(current_lat)))
                
                dest_lat = current_lat + lat_offset
                dest_lon = current_lon + lon_offset
                
                destinations.append({
                    "name": f"Emergency Shelter {i+1}",
                    "type": "shelter",
                    "latitude": dest_lat,
                    "longitude": dest_lon,
                    "distance_km": distance,
                    "capacity": random.randint(100, 500),
                    "available_spaces": random.randint(50, 400),
                    "safety_score": random.uniform(0.7, 0.95)
                })
        
        # Sort by distance
        destinations.sort(key=lambda x: x["distance_km"])
        return destinations


# Global instance
location_service = LocationService()
