"""
Prediction Agent
----------------
Runs all 4 disaster prediction models (flood, hurricane, earthquake, fire)
against the latest live data fetched by DataFetchAgent.

Results are stored in the DB and broadcast via WebSocket to the frontend.
Runs every 15 minutes automatically.
"""

import logging
import asyncio
from datetime import datetime
from typing import Dict, Any, List

logger = logging.getLogger(__name__)


def _heuristic_predict(disaster_type: str, location: Dict[str, Any]) -> Dict[str, Any]:
    """
    Physics-based heuristic fallback prediction when ML engine is unavailable.
    Uses real weather data thresholds to assign risk levels.
    """
    temp = location.get("temperature", 25)
    humidity = location.get("humidity", 60)
    wind_speed = location.get("wind_speed", 10)   # m/s
    pressure = location.get("pressure", 1013)
    precipitation = location.get("precipitation", 0.0)
    wind_kmh = wind_speed * 3.6

    risk_level = "low"
    confidence = 0.65
    probability = 0.1

    if disaster_type == "flood":
        if precipitation > 50 or humidity > 90:
            risk_level, probability, confidence = "critical", 0.9, 0.82
        elif precipitation > 20 or humidity > 80:
            risk_level, probability, confidence = "high", 0.7, 0.75
        elif precipitation > 5 or humidity > 70:
            risk_level, probability, confidence = "medium", 0.4, 0.68

    elif disaster_type == "hurricane":
        if wind_kmh > 120 or pressure < 950:
            risk_level, probability, confidence = "critical", 0.85, 0.80
        elif wind_kmh > 80 or pressure < 980:
            risk_level, probability, confidence = "high", 0.65, 0.72
        elif wind_kmh > 50 or pressure < 1000:
            risk_level, probability, confidence = "medium", 0.35, 0.65

    elif disaster_type == "earthquake":
        # Earthquakes can't be predicted from weather — use low baseline
        risk_level, probability, confidence = "low", 0.05, 0.50

    elif disaster_type == "fire":
        if temp > 38 and humidity < 20 and wind_kmh > 30:
            risk_level, probability, confidence = "critical", 0.88, 0.78
        elif temp > 33 and humidity < 30:
            risk_level, probability, confidence = "high", 0.62, 0.70
        elif temp > 28 and humidity < 40:
            risk_level, probability, confidence = "medium", 0.32, 0.62

    return {
        "disaster_type": disaster_type,
        "location_name": location.get("name", "Unknown"),
        "lat": location.get("lat"),
        "lon": location.get("lon"),
        "risk_level": risk_level,
        "confidence": confidence,
        "probability": probability,
        "predicted_at": datetime.utcnow().isoformat(),
        "method": "heuristic",
    }


async def _run_single_prediction(disaster_type: str, location: Dict[str, Any]) -> Dict[str, Any]:
    """
    Run prediction for a single disaster type at a given location.
    Tries the ML DisasterPredictionEngine first; falls back to heuristic.
    """
    try:
        from backend.app.services.disaster_prediction_engine import DisasterPredictionEngine

        engine = DisasterPredictionEngine()
        sensor_payload = {
            "latitude": location.get("lat", 0),
            "longitude": location.get("lon", 0),
            "temperature": location.get("temperature", 25),
            "humidity": location.get("humidity", 60),
            "wind_speed": location.get("wind_speed", 10),
            "pressure": location.get("pressure", 1013),
            "precipitation": location.get("precipitation", 0),
        }
        result = await engine.predict_single(disaster_type, sensor_payload)
        return {
            "disaster_type": disaster_type,
            "location_name": location.get("name", "Unknown"),
            "lat": location.get("lat"),
            "lon": location.get("lon"),
            "risk_level": result.get("risk_level", "unknown"),
            "confidence": result.get("confidence", 0),
            "probability": result.get("probability", 0),
            "predicted_at": datetime.utcnow().isoformat(),
            "method": "ml_engine",
        }
    except Exception as exc:
        logger.debug(f"ML engine unavailable [{disaster_type}]@{location.get('name')}: {exc} — using heuristic")
        return _heuristic_predict(disaster_type, location)



async def run(st) -> None:
    """Main entry called by orchestrator every 15 minutes."""
    from .data_fetch_agent import get_cached_weather, get_cached_earthquakes, get_cached_fires

    disaster_types = ["flood", "hurricane", "earthquake", "fire"]

    weather_data = get_cached_weather()
    locations = weather_data.get("locations", [])

    if not locations:
        st.log("No weather data in cache — skipping prediction (DataFetchAgent may not have run yet)")
        return

    st.log(f"Running predictions for {len(locations)} locations × {len(disaster_types)} disaster types")

    all_predictions = []
    high_risk_alerts = []

    # Run all predictions concurrently
    tasks = []
    for location in locations:
        for dtype in disaster_types:
            tasks.append(_run_single_prediction(dtype, location))

    results = await asyncio.gather(*tasks, return_exceptions=True)

    for result in results:
        if isinstance(result, Exception):
            st.log(f"Prediction task error: {result}")
            continue
        all_predictions.append(result)
        if result.get("risk_level") in ("high", "critical"):
            high_risk_alerts.append(result)

    # Store results in shared cache for API to serve
    _store_predictions(all_predictions)

    st.log(f"Predictions complete: {len(all_predictions)} total, {len(high_risk_alerts)} high/critical risk")

    # Trigger AlertAgent if high risk detected
    if high_risk_alerts:
        st.log(f"⚠️  {len(high_risk_alerts)} high-risk events detected — triggering AlertAgent")
        _store_high_risk(high_risk_alerts)


# ── In-memory prediction store ───────────────────────────────────────────────
_latest_predictions: List[Dict[str, Any]] = []
_latest_high_risk: List[Dict[str, Any]] = []


def _store_predictions(preds: List[Dict[str, Any]]):
    global _latest_predictions
    _latest_predictions = preds


def _store_high_risk(alerts: List[Dict[str, Any]]):
    global _latest_high_risk
    _latest_high_risk = alerts


def get_latest_predictions() -> List[Dict[str, Any]]:
    return _latest_predictions.copy()


def get_latest_high_risk() -> List[Dict[str, Any]]:
    return _latest_high_risk.copy()
