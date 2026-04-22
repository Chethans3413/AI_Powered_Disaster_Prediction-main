"""
Weather and Satellite Data Service
Integrates with OpenWeatherMap and NASA APIs using environment variables
"""

import os
import logging
from typing import Dict, Optional, List
import aiohttp
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)

class WeatherService:
    """Service for fetching real weather data from external APIs"""
    
    def __init__(self):
        self.openweather_api_key = os.getenv('OPENWEATHER_API_KEY')
        self.openweather_api_url = os.getenv('OPENWEATHER_API_URL', 'https://api.openweathermap.org/data/2.5')
        self.nasa_api_key = os.getenv('NASA_API_KEY')
        self.nasa_api_url = os.getenv('NASA_EARTHDATA_URL', 'https://api.nasa.gov')
        
        # Check if API keys are configured
        if not self.openweather_api_key:
            logger.warning("OpenWeatherMap API key not configured. Using mock data.")
        if not self.nasa_api_key:
            logger.warning("NASA API key not configured. Using mock data.")
    
    async def get_current_weather(self, latitude: float, longitude: float) -> Dict:
        """
        Get current weather data for a location
        
        Args:
            latitude: Location latitude
            longitude: Location longitude
            
        Returns:
            Dictionary with weather data
        """
        if not self.openweather_api_key:
            logger.info("Using mock weather data (no API key)")
            return self._get_mock_weather(latitude, longitude)
        
        try:
            url = f"{self.openweather_api_url}/weather"
            params = {
                'lat': latitude,
                'lon': longitude,
                'appid': self.openweather_api_key,
                'units': 'metric'  # Use metric units
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params, timeout=10) as response:
                    if response.status == 200:
                        data = await response.json()
                        logger.info(f"✅ Successfully fetched weather data for ({latitude}, {longitude})")
                        return self._format_weather_data(data)
                    else:
                        logger.error(f"OpenWeatherMap API error: {response.status}")
                        return self._get_mock_weather(latitude, longitude)
        
        except Exception as e:
            logger.error(f"Error fetching weather data: {str(e)}")
            return self._get_mock_weather(latitude, longitude)
    
    async def get_weather_forecast(self, latitude: float, longitude: float, days: int = 5) -> Dict:
        """
        Get weather forecast for upcoming days
        
        Args:
            latitude: Location latitude
            longitude: Location longitude
            days: Number of days to forecast (default: 5)
            
        Returns:
            Dictionary with forecast data
        """
        if not self.openweather_api_key:
            logger.info("Using mock forecast data (no API key)")
            return self._get_mock_forecast(latitude, longitude, days)
        
        try:
            url = f"{self.openweather_api_url}/forecast"
            params = {
                'lat': latitude,
                'lon': longitude,
                'appid': self.openweather_api_key,
                'units': 'metric',
                'cnt': days * 8  # 8 readings per day (every 3 hours)
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params, timeout=10) as response:
                    if response.status == 200:
                        data = await response.json()
                        logger.info(f"✅ Successfully fetched forecast for ({latitude}, {longitude})")
                        return self._format_forecast_data(data)
                    else:
                        logger.error(f"OpenWeatherMap API error: {response.status}")
                        return self._get_mock_forecast(latitude, longitude, days)
        
        except Exception as e:
            logger.error(f"Error fetching forecast: {str(e)}")
            return self._get_mock_forecast(latitude, longitude, days)
    
    async def get_satellite_data(self, latitude: float, longitude: float) -> Dict:
        """
        Get NASA satellite data for a location
        
        Args:
            latitude: Location latitude
            longitude: Location longitude
            
        Returns:
            Dictionary with satellite data
        """
        if not self.nasa_api_key:
            logger.info("Using mock satellite data (no API key)")
            return self._get_mock_satellite(latitude, longitude)
        
        try:
            # NASA Earth Imagery API
            url = f"https://api.nasa.gov/planetary/earth/imagery"
            params = {
                'lon': longitude,
                'lat': latitude,
                'api_key': self.nasa_api_key,
                'cloud_score': True
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, params=params, timeout=15) as response:
                    if response.status == 200:
                        data = await response.json()
                        logger.info(f"✅ Successfully fetched satellite data for ({latitude}, {longitude})")
                        return {
                            'source': 'NASA Earth Imagery',
                            'latitude': latitude,
                            'longitude': longitude,
                            'data': data,
                            'image_url': data.get('url') if isinstance(data, dict) else None
                        }
                    else:
                        logger.error(f"NASA API error: {response.status}")
                        return self._get_mock_satellite(latitude, longitude)
        
        except Exception as e:
            logger.error(f"Error fetching satellite data: {str(e)}")
            return self._get_mock_satellite(latitude, longitude)
    
    def _format_weather_data(self, raw_data: Dict) -> Dict:
        """Format OpenWeatherMap data to our standard format"""
        return {
            'temperature': raw_data['main']['temp'],
            'feels_like': raw_data['main']['feels_like'],
            'humidity': raw_data['main']['humidity'],
            'pressure': raw_data['main']['pressure'],
            'wind_speed': raw_data['wind']['speed'],
            'wind_direction': raw_data['wind'].get('deg', 0),
            'clouds': raw_data['clouds']['all'],
            'visibility': raw_data.get('visibility', 10000) / 1000,  # Convert to km
            'weather': raw_data['weather'][0]['main'],
            'description': raw_data['weather'][0]['description'],
            'icon': raw_data['weather'][0]['icon'],
            'location': raw_data['name'],
            'country': raw_data['sys']['country'],
            'timestamp': raw_data['dt'],
            'source': 'OpenWeatherMap'
        }
    
    def _format_forecast_data(self, raw_data: Dict) -> Dict:
        """Format OpenWeatherMap forecast data"""
        forecasts = []
        for item in raw_data['list']:
            forecasts.append({
                'timestamp': item['dt'],
                'temperature': item['main']['temp'],
                'feels_like': item['main']['feels_like'],
                'humidity': item['main']['humidity'],
                'pressure': item['main']['pressure'],
                'wind_speed': item['wind']['speed'],
                'clouds': item['clouds']['all'],
                'weather': item['weather'][0]['main'],
                'description': item['weather'][0]['description'],
                'probability_of_precipitation': item.get('pop', 0) * 100
            })
        
        return {
            'location': raw_data['city']['name'],
            'country': raw_data['city']['country'],
            'forecasts': forecasts,
            'source': 'OpenWeatherMap'
        }
    
    def _get_mock_weather(self, latitude: float, longitude: float) -> Dict:
        """Generate mock weather data when API is unavailable"""
        import random
        return {
            'temperature': round(15 + random.uniform(-10, 15), 1),
            'feels_like': round(15 + random.uniform(-10, 15), 1),
            'humidity': random.randint(40, 90),
            'pressure': random.randint(1000, 1020),
            'wind_speed': round(random.uniform(0, 20), 1),
            'wind_direction': random.randint(0, 360),
            'clouds': random.randint(0, 100),
            'visibility': round(random.uniform(5, 10), 1),
            'weather': random.choice(['Clear', 'Clouds', 'Rain', 'Snow']),
            'description': 'Mock weather data',
            'icon': '01d',
            'location': f'Location ({latitude:.2f}, {longitude:.2f})',
            'country': 'XX',
            'timestamp': int(__import__('time').time()),
            'source': 'Mock Data (Configure OPENWEATHER_API_KEY in .env)'
        }
    
    def _get_mock_forecast(self, latitude: float, longitude: float, days: int) -> Dict:
        """Generate mock forecast data"""
        import random
        import time
        
        forecasts = []
        current_time = int(time.time())
        
        for i in range(days * 8):  # 8 readings per day
            forecasts.append({
                'timestamp': current_time + (i * 3 * 3600),  # Every 3 hours
                'temperature': round(15 + random.uniform(-10, 15), 1),
                'feels_like': round(15 + random.uniform(-10, 15), 1),
                'humidity': random.randint(40, 90),
                'pressure': random.randint(1000, 1020),
                'wind_speed': round(random.uniform(0, 20), 1),
                'clouds': random.randint(0, 100),
                'weather': random.choice(['Clear', 'Clouds', 'Rain']),
                'description': 'Mock forecast',
                'probability_of_precipitation': random.randint(0, 100)
            })
        
        return {
            'location': f'Location ({latitude:.2f}, {longitude:.2f})',
            'country': 'XX',
            'forecasts': forecasts,
            'source': 'Mock Data (Configure OPENWEATHER_API_KEY in .env)'
        }
    
    def _get_mock_satellite(self, latitude: float, longitude: float) -> Dict:
        """Generate mock satellite data"""
        return {
            'source': 'Mock Satellite Data (Configure NASA_API_KEY in .env)',
            'latitude': latitude,
            'longitude': longitude,
            'cloud_cover': __import__('random').randint(0, 100),
            'vegetation_index': round(__import__('random').uniform(0, 1), 2),
            'surface_temperature': round(15 + __import__('random').uniform(-10, 20), 1),
            'image_url': None,
            'timestamp': int(__import__('time').time())
        }


# Global instance
weather_service = WeatherService()
