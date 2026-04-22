"""
Notification API endpoints
"""

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, EmailStr
from typing import Optional, List
import logging

from backend.app.services.notification_service import notification_service, NotificationPreferences

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/notifications", tags=["notifications"])


# ==================== REQUEST/RESPONSE MODELS ====================

class SendEmailRequest(BaseModel):
    to_email: EmailStr
    subject: str
    body: str
    html: Optional[str] = None


class SendSMSRequest(BaseModel):
    to_phone: str
    message: str
    provider: str = "auto"  # twilio, fast2sms, textlocal, auto


class DisasterAlertRequest(BaseModel):
    disaster_type: str
    severity: str  # low, moderate, high, critical
    location: str
    description: str
    recommendations: List[str]
    
    # User notification preferences
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    enable_email: bool = True
    enable_sms: bool = True
    severity_threshold: str = "moderate"


class TestNotificationRequest(BaseModel):
    email: Optional[EmailStr] = None
    phone: Optional[str] = None


# ==================== API ENDPOINTS ====================

@router.post("/send-email")
async def send_email(request: SendEmailRequest):
    """
    Send a single email notification
    
    Example:
    ```json
    {
        "to_email": "user@example.com",
        "subject": "Test Email",
        "body": "This is a test email from the disaster alert system.",
        "html": "<h1>Test Email</h1><p>This is a test email.</p>"
    }
    ```
    """
    try:
        result = await notification_service.send_email(
            to_email=request.to_email,
            subject=request.subject,
            body=request.body,
            html=request.html
        )
        
        if not result["success"]:
            raise HTTPException(status_code=500, detail=result.get("error", "Failed to send email"))
        
        return result
        
    except Exception as e:
        logger.error(f"Error sending email: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/send-sms")
async def send_sms(request: SendSMSRequest):
    """
    Send a single SMS notification
    
    Example:
    ```json
    {
        "to_phone": "+919876543210",
        "message": "Test SMS from disaster alert system",
        "provider": "auto"
    }
    ```
    
    Providers:
    - "twilio" - Twilio (Global)
    - "fast2sms" - Fast2SMS (India)
    - "textlocal" - Textlocal (India)
    - "auto" - Try available providers
    """
    try:
        result = await notification_service.send_sms(
            to_phone=request.to_phone,
            message=request.message,
            provider=request.provider
        )
        
        if not result["success"]:
            raise HTTPException(status_code=500, detail=result.get("error", "Failed to send SMS"))
        
        return result
        
    except Exception as e:
        logger.error(f"Error sending SMS: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/disaster-alert")
async def send_disaster_alert(request: DisasterAlertRequest):
    """
    Send disaster alert via email and/or SMS
    
    This endpoint sends a formatted disaster alert to users based on their preferences.
    Both email and SMS will be sent if configured and enabled.
    
    Example:
    ```json
    {
        "disaster_type": "earthquake",
        "severity": "high",
        "location": "San Francisco, CA",
        "description": "A magnitude 6.5 earthquake has been detected...",
        "recommendations": [
            "Drop, Cover, and Hold On",
            "Stay away from windows",
            "Check for injuries"
        ],
        "email": "user@example.com",
        "phone": "+1234567890",
        "enable_email": true,
        "enable_sms": true,
        "severity_threshold": "moderate"
    }
    ```
    """
    try:
        preferences = NotificationPreferences(
            email=request.email,
            phone=request.phone,
            enable_email=request.enable_email,
            enable_sms=request.enable_sms,
            severity_threshold=request.severity_threshold
        )
        
        result = await notification_service.send_disaster_alert(
            preferences=preferences,
            disaster_type=request.disaster_type,
            severity=request.severity,
            location=request.location,
            description=request.description,
            recommendations=request.recommendations
        )
        
        return result
        
    except Exception as e:
        logger.error(f"Error sending disaster alert: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/test")
async def test_notifications(request: TestNotificationRequest):
    """
    Test notification system
    
    Sends test email and/or SMS to verify configuration.
    
    Example:
    ```json
    {
        "email": "test@example.com",
        "phone": "+919876543210"
    }
    ```
    """
    try:
        results = {
            "email": None,
            "sms": None,
            "timestamp": None
        }
        
        # Test email
        if request.email:
            email_result = await notification_service.send_email(
                to_email=request.email,
                subject="🧪 Test Email - AI Disaster Alert System",
                body="This is a test email to verify your notification settings.\n\nIf you received this, your email notifications are working correctly!",
                html="""
                <div style="font-family: Arial, sans-serif; padding: 20px; max-width: 600px; margin: 0 auto;">
                    <h2 style="color: #667eea;">🧪 Test Email</h2>
                    <p>This is a test email to verify your notification settings.</p>
                    <p style="color: #4caf50; font-weight: bold;">✓ If you received this, your email notifications are working correctly!</p>
                    <hr style="border: none; border-top: 1px solid #e0e0e0; margin: 20px 0;">
                    <p style="color: #777; font-size: 12px;">AI Disaster Prediction System v1.0</p>
                </div>
                """
            )
            results["email"] = email_result
        
        # Test SMS
        if request.phone:
            sms_result = await notification_service.send_sms(
                to_phone=request.phone,
                message="Test SMS from AI Disaster Alert System. Your SMS notifications are working!"
            )
            results["sms"] = sms_result
        
        return results
        
    except Exception as e:
        logger.error(f"Error testing notifications: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/status")
async def get_notification_status():
    """
    Get notification service status and configuration
    """
    return {
        "email": {
            "configured": bool(notification_service.email_config.SMTP_USER),
            "smtp_host": notification_service.email_config.SMTP_HOST,
            "from_email": notification_service.email_config.FROM_EMAIL or "Not configured"
        },
        "sms": {
            "twilio": bool(notification_service.sms_config.TWILIO_ACCOUNT_SID),
            "fast2sms": bool(notification_service.sms_config.FAST2SMS_API_KEY),
            "textlocal": bool(notification_service.sms_config.TEXTLOCAL_API_KEY)
        }
    }
