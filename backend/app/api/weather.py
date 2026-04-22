"""
Weather and Satellite Data API Endpoints
"""

from fastapi import APIRouter, HTTPException, Query
from typing import Optional
import logging

from backend.app.services.weather_service import weather_service

router = APIRouter()
logger = logging.getLogger(__name__)

@router.get("/weather/current")
async def get_current_weather(
    latitude: float = Query(..., description="Latitude coordinate"),
    longitude: float = Query(..., description="Longitude coordinate")
):
    """
    Get current weather data for a specific location
    
    - **latitude**: Location latitude (-90 to 90)
    - **longitude**: Location longitude (-180 to 180)
    
    Returns current weather conditions including temperature, humidity, wind, etc.
    """
    try:
        if not (-90 <= latitude <= 90):
            raise HTTPException(status_code=400, detail="Latitude must be between -90 and 90")
        if not (-180 <= longitude <= 180):
            raise HTTPException(status_code=400, detail="Longitude must be between -180 and 180")
        
        weather_data = await weather_service.get_current_weather(latitude, longitude)
        return {
            "success": True,
            "data": weather_data,
            "message": "Weather data retrieved successfully"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in get_current_weather: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch weather data: {str(e)}")


@router.get("/weather/forecast")
async def get_weather_forecast(
    latitude: float = Query(..., description="Latitude coordinate"),
    longitude: float = Query(..., description="Longitude coordinate"),
    days: int = Query(5, ge=1, le=7, description="Number of days to forecast (1-7)")
):
    """
    Get weather forecast for upcoming days
    
    - **latitude**: Location latitude (-90 to 90)
    - **longitude**: Location longitude (-180 to 180)
    - **days**: Number of forecast days (1-7, default: 5)
    
    Returns detailed weather forecast with 3-hour intervals.
    """
    try:
        if not (-90 <= latitude <= 90):
            raise HTTPException(status_code=400, detail="Latitude must be between -90 and 90")
        if not (-180 <= longitude <= 180):
            raise HTTPException(status_code=400, detail="Longitude must be between -180 and 180")
        
        forecast_data = await weather_service.get_weather_forecast(latitude, longitude, days)
        return {
            "success": True,
            "data": forecast_data,
            "message": f"{days}-day forecast retrieved successfully"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in get_weather_forecast: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch forecast: {str(e)}")


@router.get("/satellite/imagery")
async def get_satellite_imagery(
    latitude: float = Query(..., description="Latitude coordinate"),
    longitude: float = Query(..., description="Longitude coordinate")
):
    """
    Get NASA satellite imagery and data for a location
    
    - **latitude**: Location latitude (-90 to 90)
    - **longitude**: Location longitude (-180 to 180)
    
    Returns satellite imagery URL and environmental data.
    """
    try:
        if not (-90 <= latitude <= 90):
            raise HTTPException(status_code=400, detail="Latitude must be between -90 and 90")
        if not (-180 <= longitude <= 180):
            raise HTTPException(status_code=400, detail="Longitude must be between -180 and 180")
        
        satellite_data = await weather_service.get_satellite_data(latitude, longitude)
        return {
            "success": True,
            "data": satellite_data,
            "message": "Satellite data retrieved successfully"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error in get_satellite_imagery: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch satellite data: {str(e)}")


@router.get("/weather/alerts")
async def get_weather_alerts(
    latitude: float = Query(..., description="Latitude coordinate"),
    longitude: float = Query(..., description="Longitude coordinate")
):
    """
    Get weather alerts and warnings for a location
    
    - **latitude**: Location latitude
    - **longitude**: Location longitude
    
    Returns active weather alerts, warnings, and watches.
    """
    try:
        # This would integrate with weather alert APIs
        # For now, return basic structure
        return {
            "success": True,
            "data": {
                "alerts": [],
                "location": f"({latitude}, {longitude})",
                "message": "No active weather alerts",
                "source": "Weather Alert System"
            },
            "message": "Weather alerts retrieved successfully"
        }
    
    except Exception as e:
        logger.error(f"Error in get_weather_alerts: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch alerts: {str(e)}")


@router.get("/weather/status")
async def get_api_status():
    """
    Check weather API configuration and status
    
    Returns information about which APIs are configured and working.
    """
    import os
    
    return {
        "success": True,
        "data": {
            "openweathermap": {
                "configured": bool(os.getenv('OPENWEATHER_API_KEY')),
                "status": "active" if os.getenv('OPENWEATHER_API_KEY') else "using_mock_data"
            },
            "nasa": {
                "configured": bool(os.getenv('NASA_API_KEY')),
                "status": "active" if os.getenv('NASA_API_KEY') else "using_mock_data"
            },
            "message": "Check .env file to configure API keys"
        },
        "message": "API status retrieved successfully"
    }
