"""
Data Fetch Agent
----------------
Fetches live environmental data from external APIs every 10 minutes:
  - OpenWeatherMap (current + forecast)
  - USGS Earthquake Feed (last hour)
  - NASA FIRMS (active fire hotspots)

Stores results in the DB for consumption by PredictionAgent.
"""

import os
import json
import logging
import asyncio
from datetime import datetime
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

# Try httpx (async HTTP client)
try:
    import httpx
    HTTPX_AVAILABLE = True
except ImportError:
    HTTPX_AVAILABLE = False
    logger.warning("httpx not available — DataFetchAgent will use mock data. "
                   "Install: pip install httpx")

OPENWEATHER_KEY = os.getenv("OPENWEATHER_API_KEY", "")
NASA_FIRMS_KEY = os.getenv("NASA_FIRMS_API_KEY", "")

# Default coordinates to monitor (can be overridden via env)
MONITOR_LOCATIONS = [
    {"name": "New Delhi", "lat": 28.6139, "lon": 77.2090},
    {"name": "Mumbai", "lat": 19.0760, "lon": 72.8777},
    {"name": "Chennai", "lat": 13.0827, "lon": 80.2707},
    {"name": "Kolkata", "lat": 22.5726, "lon": 88.3639},
    {"name": "Bangalore", "lat": 12.9716, "lon": 77.5946},
]

# In-memory cache (shared with PredictionAgent)
_weather_cache: Dict[str, Any] = {}
_earthquake_cache: Dict[str, Any] = {}
_fire_cache: Dict[str, Any] = {}


def get_cached_weather() -> Dict[str, Any]:
    return _weather_cache.copy()

def get_cached_earthquakes() -> Dict[str, Any]:
    return _earthquake_cache.copy()

def get_cached_fires() -> Dict[str, Any]:
    return _fire_cache.copy()


async def _fetch_weather(client: "httpx.AsyncClient", location: Dict) -> Optional[Dict]:
    """Fetch current weather for a location."""
    if not OPENWEATHER_KEY:
        # Return synthetic data so the system still works without an API key
        return {
            "name": location["name"],
            "lat": location["lat"],
            "lon": location["lon"],
            "temperature": 28.0,
            "humidity": 65.0,
            "wind_speed": 12.0,
            "wind_direction": 180,
            "pressure": 1013.0,
            "precipitation": 0.0,
            "description": "synthetic (no API key)",
            "fetched_at": datetime.utcnow().isoformat(),
        }
    try:
        url = (
            f"https://api.openweathermap.org/data/2.5/weather"
            f"?lat={location['lat']}&lon={location['lon']}"
            f"&appid={OPENWEATHER_KEY}&units=metric"
        )
        resp = await client.get(url, timeout=10)
        if resp.status_code == 200:
            d = resp.json()
            return {
                "name": location["name"],
                "lat": location["lat"],
                "lon": location["lon"],
                "temperature": d["main"]["temp"],
                "humidity": d["main"]["humidity"],
                "wind_speed": d["wind"]["speed"],
                "wind_direction": d["wind"].get("deg", 0),
                "pressure": d["main"]["pressure"],
                "precipitation": d.get("rain", {}).get("1h", 0.0),
                "description": d["weather"][0]["description"],
                "fetched_at": datetime.utcnow().isoformat(),
            }
    except Exception as exc:
        logger.warning(f"Weather fetch failed for {location['name']}: {exc}")
    return None


async def _fetch_earthquakes(client: "httpx.AsyncClient") -> Dict[str, Any]:
    """Fetch recent earthquakes from USGS."""
    try:
        url = (
            "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/"
            "all_hour.geojson"
        )
        resp = await client.get(url, timeout=15)
        if resp.status_code == 200:
            data = resp.json()
            features = data.get("features", [])
            quakes = []
            for f in features[:50]:  # limit to 50
                props = f["properties"]
                geom = f["geometry"]["coordinates"]
                quakes.append({
                    "magnitude": props.get("mag"),
                    "place": props.get("place"),
                    "lat": geom[1],
                    "lon": geom[0],
                    "depth_km": geom[2],
                    "time": props.get("time"),
                    "significance": props.get("sig", 0),
                })
            return {
                "earthquakes": quakes,
                "count": len(quakes),
                "fetched_at": datetime.utcnow().isoformat(),
            }
    except Exception as exc:
        logger.warning(f"USGS earthquake fetch failed: {exc}")
    return {
        "earthquakes": [],
        "count": 0,
        "fetched_at": datetime.utcnow().isoformat(),
        "note": "fetch failed or no data",
    }


async def _fetch_fire_hotspots(client: "httpx.AsyncClient") -> Dict[str, Any]:
    """Fetch NASA FIRMS active fire hotspots (South Asia bounding box)."""
    try:
        # FIRMS API — World (public endpoint, no key required for basic data)
        url = (
            "https://firms.modaps.eosdis.nasa.gov/api/country/csv/"
            f"{NASA_FIRMS_KEY or 'FIRMS_demo'}/VIIRS_SNPP_NRT/IND/1"
        )
        resp = await client.get(url, timeout=20)
        if resp.status_code == 200:
            lines = resp.text.strip().split("\n")
            hotspots = []
            if len(lines) > 1:
                headers = [h.strip() for h in lines[0].split(",")]
                for line in lines[1:21]:  # limit to 20
                    vals = [v.strip() for v in line.split(",")]
                    if len(vals) == len(headers):
                        row = dict(zip(headers, vals))
                        hotspots.append({
                            "lat": float(row.get("latitude", 0)),
                            "lon": float(row.get("longitude", 0)),
                            "brightness": row.get("bright_ti4"),
                            "confidence": row.get("confidence"),
                            "acq_date": row.get("acq_date"),
                        })
            return {
                "hotspots": hotspots,
                "count": len(hotspots),
                "fetched_at": datetime.utcnow().isoformat(),
            }
    except Exception as exc:
        logger.warning(f"NASA FIRMS fetch failed: {exc}")
    return {
        "hotspots": [],
        "count": 0,
        "fetched_at": datetime.utcnow().isoformat(),
        "note": "fetch failed or unavailable",
    }


async def run(st) -> None:
    """Main entry point called by the orchestrator every 10 minutes."""
    global _weather_cache, _earthquake_cache, _fire_cache

    st.log("Fetching live environmental data from external APIs…")

    if not HTTPX_AVAILABLE:
        st.log("httpx not available — generating synthetic data")
        _weather_cache = {
            "locations": [
                {
                    "name": loc["name"],
                    "lat": loc["lat"],
                    "lon": loc["lon"],
                    "temperature": 28.0,
                    "humidity": 65.0,
                    "wind_speed": 10.0,
                    "wind_direction": 180,
                    "pressure": 1013.0,
                    "precipitation": 0.0,
                    "description": "synthetic",
                    "fetched_at": datetime.utcnow().isoformat(),
                }
                for loc in MONITOR_LOCATIONS
            ],
            "fetched_at": datetime.utcnow().isoformat(),
        }
        _earthquake_cache = {"earthquakes": [], "count": 0, "fetched_at": datetime.utcnow().isoformat()}
        _fire_cache = {"hotspots": [], "count": 0, "fetched_at": datetime.utcnow().isoformat()}
        st.log("Synthetic data generated (install httpx for live data)")
        return

    async with httpx.AsyncClient() as client:
        # Fetch weather for all monitored locations in parallel
        weather_tasks = [_fetch_weather(client, loc) for loc in MONITOR_LOCATIONS]
        weather_results = await asyncio.gather(*weather_tasks, return_exceptions=True)
        locations_data = [r for r in weather_results if isinstance(r, dict)]
        _weather_cache = {
            "locations": locations_data,
            "fetched_at": datetime.utcnow().isoformat(),
        }
        st.log(f"Weather fetched for {len(locations_data)}/{len(MONITOR_LOCATIONS)} locations")

        # Fetch earthquakes
        _earthquake_cache = await _fetch_earthquakes(client)
        st.log(f"Earthquakes fetched: {_earthquake_cache['count']} recent events")

        # Fetch fire hotspots
        _fire_cache = await _fetch_fire_hotspots(client)
        st.log(f"Fire hotspots fetched: {_fire_cache['count']} active hotspots")

    st.log("Data fetch complete")
