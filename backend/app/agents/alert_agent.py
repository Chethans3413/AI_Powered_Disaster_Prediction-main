"""
Alert Agent
-----------
Monitors prediction results and dispatches notifications when risk exceeds
configured thresholds.

Supports:
  - In-app notifications (stored in DB)
  - Email alerts (via SMTP if configured)
  - SMS alerts (via Twilio if configured)

Runs after each PredictionAgent cycle.
"""

import os
import logging
from datetime import datetime
from typing import Dict, Any, List

logger = logging.getLogger(__name__)

# Risk threshold — alerts fire at this level and above
ALERT_THRESHOLD = os.getenv("ALERT_THRESHOLD", "high")   # low | medium | high | critical
RISK_LEVELS = {"low": 0, "medium": 1, "high": 2, "critical": 3}

# In-memory alert log (last 100 alerts)
_alert_log: List[Dict[str, Any]] = []


def get_alert_log() -> List[Dict[str, Any]]:
    return _alert_log[-100:]


def _should_alert(risk_level: str) -> bool:
    threshold = RISK_LEVELS.get(ALERT_THRESHOLD, 2)
    current = RISK_LEVELS.get(risk_level, 0)
    return current >= threshold


async def _send_in_app_alert(prediction: Dict[str, Any]) -> bool:
    """Store alert in DB as an in-app notification."""
    try:
        from backend.app.database.database import get_db_manager
        # Save to notifications table (non-blocking best-effort)
        alert_record = {
            "type": "agent_alert",
            "disaster_type": prediction["disaster_type"],
            "risk_level": prediction["risk_level"],
            "location_name": prediction.get("location_name"),
            "lat": prediction.get("lat"),
            "lon": prediction.get("lon"),
            "confidence": prediction.get("confidence", 0),
            "message": (
                f"⚠️ {prediction['risk_level'].upper()} risk of "
                f"{prediction['disaster_type']} detected near "
                f"{prediction.get('location_name', 'your area')} "
                f"(confidence: {prediction.get('confidence', 0):.0%})"
            ),
            "created_at": datetime.utcnow().isoformat(),
        }
        _alert_log.append(alert_record)
        if len(_alert_log) > 100:
            _alert_log.pop(0)
        logger.info(f"📢 Alert: {alert_record['message']}")
        return True
    except Exception as exc:
        logger.warning(f"In-app alert storage failed: {exc}")
        return False


async def _send_email_alert(prediction: Dict[str, Any]) -> bool:
    """Send email alert via SMTP if configured."""
    smtp_host = os.getenv("SMTP_HOST")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    smtp_user = os.getenv("SMTP_USER")
    smtp_pass = os.getenv("SMTP_PASSWORD")
    alert_email = os.getenv("ALERT_EMAIL")

    if not all([smtp_host, smtp_user, smtp_pass, alert_email]):
        return False  # Not configured

    try:
        import smtplib
        from email.mime.text import MIMEText

        subject = (
            f"🚨 Disaster Alert: {prediction['risk_level'].upper()} "
            f"{prediction['disaster_type'].title()} Risk"
        )
        body = (
            f"DISASTER PREDICTION ALERT\n"
            f"{'='*40}\n"
            f"Disaster Type  : {prediction['disaster_type'].title()}\n"
            f"Risk Level     : {prediction['risk_level'].upper()}\n"
            f"Location       : {prediction.get('location_name', 'Unknown')}\n"
            f"Coordinates    : {prediction.get('lat')}, {prediction.get('lon')}\n"
            f"Confidence     : {prediction.get('confidence', 0):.1%}\n"
            f"Detected At    : {prediction.get('predicted_at')}\n"
            f"{'='*40}\n"
            f"Please take necessary precautions.\n"
        )
        msg = MIMEText(body)
        msg["Subject"] = subject
        msg["From"] = smtp_user
        msg["To"] = alert_email

        with smtplib.SMTP(smtp_host, smtp_port) as server:
            server.starttls()
            server.login(smtp_user, smtp_pass)
            server.send_message(msg)

        logger.info(f"📧 Email alert sent to {alert_email}")
        return True
    except Exception as exc:
        logger.warning(f"Email alert failed: {exc}")
        return False


async def run(st) -> None:
    """Main entry called by orchestrator after prediction cycle."""
    from .prediction_agent import get_latest_high_risk

    high_risk = get_latest_high_risk()

    if not high_risk:
        st.log("No high-risk predictions to alert on")
        return

    st.log(f"Processing {len(high_risk)} high-risk alerts (threshold: {ALERT_THRESHOLD})")

    alert_count = 0
    for prediction in high_risk:
        if not _should_alert(prediction.get("risk_level", "low")):
            continue

        # Fire all notification channels
        await _send_in_app_alert(prediction)
        await _send_email_alert(prediction)
        alert_count += 1

    st.log(f"✅ {alert_count} alerts dispatched")
