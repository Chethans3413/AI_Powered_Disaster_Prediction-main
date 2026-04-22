"""
Real-time Data Ingestion Pipeline
Connects to weather APIs, seismic data, and satellite feeds
"""

import asyncio
import aiohttp
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
import json
import os
from dataclasses import dataclass, asdict
from dotenv import load_dotenv

load_dotenv()

@dataclass
class WeatherData:
    """Weather data from various APIs"""
    latitude: float
    longitude: float
    temperature: float
    humidity: float
    pressure: float
    wind_speed: float
    wind_direction: float
    precipitation: float
    visibility: float
    cloud_cover: float
    timestamp: datetime
    source: str

@dataclass  
class SeismicData:
    """Seismic data from USGS and other sources"""
    latitude: float
    longitude: float
    magnitude: float
    depth: float
    event_time: datetime
    location_name: str
    event_type: str
    significance: int
    tsunami: bool
    timestamp: datetime

class WeatherAPIConnector:
    """Connector for weather data APIs"""
    
    def __init__(self):
        self.openweather_api_key = os.getenv("OPENWEATHERMAP_API_KEY")
        self.noaa_api_key = os.getenv("NOAA_API_KEY")
        self.base_urls = {
            "openweather": "https://api.openweathermap.org/data/2.5",
            "noaa": "https://api.weather.gov"
        }
        self.logger = logging.getLogger(__name__)
    
    async def get_current_weather(self, lat: float, lon: float) -> Optional[WeatherData]:
        """Get current weather data from OpenWeatherMap"""
        if not self.openweather_api_key or self.openweather_api_key == "your_openweathermap_api_key_here":
            self.logger.warning("OpenWeatherMap API key not configured")
            return None
        
        url = f"{self.base_urls['openweather']}/weather"
        params = {
            "lat": lat,
            "lon": lon,
            "appid": self.openweather_api_key,
            "units": "metric"
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        return WeatherData(
                            latitude=lat,
                            longitude=lon,
                            temperature=data["main"]["temp"],
                            humidity=data["main"]["humidity"],
                            pressure=data["main"]["pressure"],
                            wind_speed=data.get("wind", {}).get("speed", 0),
                            wind_direction=data.get("wind", {}).get("deg", 0),
                            precipitation=data.get("rain", {}).get("1h", 0),
                            visibility=data.get("visibility", 10000),
                            cloud_cover=data["clouds"]["all"],
                            timestamp=datetime.utcnow(),
                            source="openweathermap"
                        )
                    else:
                        self.logger.error(f"Weather API error: {response.status}")
                        return None
        except Exception as e:
            self.logger.error(f"Weather API request failed: {str(e)}")
            return None
    
    async def get_forecast(self, lat: float, lon: float, hours: int = 48) -> List[WeatherData]:
        """Get weather forecast data"""
        if not self.openweather_api_key or self.openweather_api_key == "your_openweathermap_api_key_here":
            return []
        
        url = f"{self.base_urls['openweather']}/forecast"
        params = {
            "lat": lat,
            "lon": lon,
            "appid": self.openweather_api_key,
            "units": "metric",
            "cnt": min(hours // 3, 40)  # API returns 3-hour intervals
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        forecast_data = []
                        
                        for item in data["list"]:
                            forecast_data.append(WeatherData(
                                latitude=lat,
                                longitude=lon,
                                temperature=item["main"]["temp"],
                                humidity=item["main"]["humidity"],
                                pressure=item["main"]["pressure"],
                                wind_speed=item.get("wind", {}).get("speed", 0),
                                wind_direction=item.get("wind", {}).get("deg", 0),
                                precipitation=item.get("rain", {}).get("3h", 0),
                                visibility=item.get("visibility", 10000),
                                cloud_cover=item["clouds"]["all"],
                                timestamp=datetime.utcfromtimestamp(item["dt"]),
                                source="openweathermap_forecast"
                            ))
                        
                        return forecast_data
                    else:
                        self.logger.error(f"Forecast API error: {response.status}")
                        return []
        except Exception as e:
            self.logger.error(f"Forecast API request failed: {str(e)}")
            return []

class SeismicAPIConnector:
    """Connector for seismic data from USGS"""
    
    def __init__(self):
        self.base_url = "https://earthquake.usgs.gov/fdsnws/event/1"
        self.logger = logging.getLogger(__name__)
    
    async def get_recent_earthquakes(self, min_magnitude: float = 2.0, 
                                   hours_back: int = 24) -> List[SeismicData]:
        """Get recent earthquake data from USGS"""
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(hours=hours_back)
        
        url = f"{self.base_url}/query"
        params = {
            "format": "geojson",
            "starttime": start_time.isoformat(),
            "endtime": end_time.isoformat(),
            "minmagnitude": min_magnitude,
            "orderby": "time"
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        seismic_data = []
                        
                        for feature in data["features"]:
                            props = feature["properties"]
                            coords = feature["geometry"]["coordinates"]
                            
                            seismic_data.append(SeismicData(
                                latitude=coords[1],
                                longitude=coords[0],
                                magnitude=props["mag"],
                                depth=coords[2],
                                event_time=datetime.utcfromtimestamp(props["time"] / 1000),
                                location_name=props.get("place", "Unknown"),
                                event_type=props.get("type", "earthquake"),
                                significance=props.get("sig", 0),
                                tsunami=props.get("tsunami", 0) == 1,
                                timestamp=datetime.utcnow()
                            ))
                        
                        self.logger.info(f"Retrieved {len(seismic_data)} seismic events")
                        return seismic_data
                    else:
                        self.logger.error(f"USGS API error: {response.status}")
                        return []
        except Exception as e:
            self.logger.error(f"USGS API request failed: {str(e)}")
            return []
    
    async def get_earthquakes_near_location(self, lat: float, lon: float, 
                                          radius_km: float = 100,
                                          min_magnitude: float = 2.0) -> List[SeismicData]:
        """Get earthquakes near a specific location"""
        url = f"{self.base_url}/query"
        params = {
            "format": "geojson",
            "latitude": lat,
            "longitude": lon,
            "maxradiuskm": radius_km,
            "minmagnitude": min_magnitude,
            "starttime": (datetime.utcnow() - timedelta(days=30)).isoformat(),
            "orderby": "time-asc"
        }
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params) as response:
                    if response.status == 200:
                        data = await response.json()
                        seismic_data = []
                        
                        for feature in data["features"]:
                            props = feature["properties"]
                            coords = feature["geometry"]["coordinates"]
                            
                            seismic_data.append(SeismicData(
                                latitude=coords[1],
                                longitude=coords[0],
                                magnitude=props["mag"],
                                depth=coords[2],
                                event_time=datetime.utcfromtimestamp(props["time"] / 1000),
                                location_name=props.get("place", "Unknown"),
                                event_type=props.get("type", "earthquake"),
                                significance=props.get("sig", 0),
                                tsunami=props.get("tsunami", 0) == 1,
                                timestamp=datetime.utcnow()
                            ))
                        
                        return seismic_data
                    else:
                        return []
        except Exception as e:
            self.logger.error(f"Location-based seismic query failed: {str(e)}")
            return []

class DataStreamProcessor:
    """
    Main data stream processor that coordinates all data sources
    Simulates Apache Kafka for real-time processing
    """
    
    def __init__(self):
        self.weather_connector = WeatherAPIConnector()
        self.seismic_connector = SeismicAPIConnector()
        self.logger = logging.getLogger(__name__)
        self.is_running = False
        self.data_cache = {
            "weather": {},
            "seismic": [],
            "last_update": {}
        }
    
    async def start_streaming(self, locations: List[Dict[str, float]], 
                            update_interval: int = 300):
        """
        Start real-time data streaming for specified locations
        update_interval: seconds between updates
        """
        self.is_running = True
        self.logger.info(f"🌊 Starting data stream for {len(locations)} locations")
        
        while self.is_running:
            try:
                # Process weather data for each location
                weather_tasks = []
                for location in locations:
                    lat, lon = location["lat"], location["lon"]
                    weather_tasks.append(
                        self.weather_connector.get_current_weather(lat, lon)
                    )
                
                # Process seismic data globally
                seismic_task = self.seismic_connector.get_recent_earthquakes()
                
                # Execute all API calls in parallel
                weather_results = await asyncio.gather(*weather_tasks, return_exceptions=True)
                seismic_results = await seismic_task
                
                # Update cache
                self.update_cache(weather_results, seismic_results, locations)
                
                # Log status
                valid_weather = sum(1 for r in weather_results if isinstance(r, WeatherData))
                self.logger.info(
                    f"📊 Data update: {valid_weather}/{len(locations)} weather, "
                    f"{len(seismic_results)} seismic events"
                )
                
                # Wait for next update
                await asyncio.sleep(update_interval)
                
            except Exception as e:
                self.logger.error(f"❌ Streaming error: {str(e)}")
                await asyncio.sleep(60)  # Wait before retry
    
    def update_cache(self, weather_results: List, seismic_results: List[SeismicData], 
                    locations: List[Dict[str, float]]):
        """Update internal data cache"""
        # Update weather cache
        for i, weather_data in enumerate(weather_results):
            if isinstance(weather_data, WeatherData):
                location_key = f"{locations[i]['lat']:.2f},{locations[i]['lon']:.2f}"
                self.data_cache["weather"][location_key] = asdict(weather_data)
        
        # Update seismic cache (keep last 1000 events)
        self.data_cache["seismic"] = [asdict(event) for event in seismic_results[-1000:]]
        self.data_cache["last_update"]["timestamp"] = datetime.utcnow().isoformat()
    
    def get_latest_data(self, lat: float, lon: float) -> Dict[str, Any]:
        """Get latest cached data for a location"""
        location_key = f"{lat:.2f},{lon:.2f}"
        
        return {
            "weather": self.data_cache["weather"].get(location_key),
            "seismic": self.data_cache["seismic"],
            "last_update": self.data_cache["last_update"]
        }
    
    def stop_streaming(self):
        """Stop the data streaming process"""
        self.is_running = False
        self.logger.info("🛑 Data streaming stopped")

# Global stream processor instance
stream_processor = DataStreamProcessor()

async def initialize_data_streams():
    """Initialize data streams for major US cities"""
    major_locations = [
        {"lat": 40.7128, "lon": -74.0060, "name": "New York"},
        {"lat": 34.0522, "lon": -118.2437, "name": "Los Angeles"},
        {"lat": 41.8781, "lon": -87.6298, "name": "Chicago"},
        {"lat": 29.7604, "lon": -95.3698, "name": "Houston"},
        {"lat": 33.4484, "lon": -112.0740, "name": "Phoenix"},
        {"lat": 39.9526, "lon": -75.1652, "name": "Philadelphia"},
        {"lat": 29.4241, "lon": -98.4936, "name": "San Antonio"},
        {"lat": 32.7767, "lon": -96.7970, "name": "Dallas"},
        {"lat": 37.7749, "lon": -122.4194, "name": "San Francisco"},
        {"lat": 25.7617, "lon": -80.1918, "name": "Miami"}
    ]
    
    # Start streaming in background
    asyncio.create_task(stream_processor.start_streaming(major_locations))

if __name__ == "__main__":
    # Test the data connectors
    async def test_connectors():
        weather = WeatherAPIConnector()
        seismic = SeismicAPIConnector()
        
        # Test weather data
        print("Testing weather connector...")
        weather_data = await weather.get_current_weather(40.7128, -74.0060)  # NYC
        print(f"Weather data: {weather_data}")
        
        # Test seismic data  
        print("Testing seismic connector...")
        seismic_data = await seismic.get_recent_earthquakes()
        print(f"Found {len(seismic_data)} recent earthquakes")
        
        if seismic_data:
            print(f"Latest earthquake: {seismic_data[0]}")
    
    asyncio.run(test_connectors())