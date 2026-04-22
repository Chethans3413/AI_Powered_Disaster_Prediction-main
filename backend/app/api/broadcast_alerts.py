"""
Broadcast Alerts API - Send disaster alerts to all registered users
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import logging
import asyncio

from backend.app.services.user_contacts_service import user_contacts_service
from backend.app.services.notification_service import notification_service, NotificationPreferences

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/alerts", tags=["alerts"])


# ==================== REQUEST/RESPONSE MODELS ====================

class BroadcastAlertRequest(BaseModel):
    disaster_type: str
    severity: str  # low, moderate, high, critical
    location: str
    description: str
    recommendations: List[str]
    target_users: str = "matching"  # "all", "matching" (severity threshold), "custom"
    custom_user_ids: Optional[List[str]] = None


class AlertResult(BaseModel):
    user_id: str
    name: str
    email_sent: bool
    sms_sent: bool
    email_error: Optional[str] = None
    sms_error: Optional[str] = None


# ==================== API ENDPOINTS ====================

@router.post("/broadcast")
async def broadcast_disaster_alert(request: BroadcastAlertRequest):
    """
    Broadcast disaster alert to registered users
    
    This endpoint sends a disaster alert to users based on their
    notification preferences and severity threshold.
    
    Example:
    ```json
    {
        "disaster_type": "earthquake",
        "severity": "high",
        "location": "Mumbai, Maharashtra, India",
        "description": "A magnitude 6.5 earthquake has been detected...",
        "recommendations": [
            "Drop, Cover, and Hold On",
            "Stay away from windows"
        ],
        "target_users": "matching"
    }
    ```
    """
    try:
        # Get target users
        if request.target_users == "all":
            users = user_contacts_service.get_all_users(active_only=True)
        elif request.target_users == "matching":
            users = user_contacts_service.get_users_for_alert(request.severity)
        elif request.target_users == "custom" and request.custom_user_ids:
            users = [
                user_contacts_service.get_user(uid)
                for uid in request.custom_user_ids
                if user_contacts_service.get_user(uid)
            ]
        else:
            raise ValueError("Invalid target_users parameter")
        
        if not users:
            return {
                "success": True,
                "message": "No eligible users found for this alert",
                "sent_count": 0,
                "failed_count": 0,
                "results": []
            }
        
        logger.info(f"Broadcasting {request.severity} {request.disaster_type} alert to {len(users)} users")
        
        # Send alerts to all users
        results = []
        sent_count = 0
        failed_count = 0
        
        for user in users:
            try:
                # Create notification preferences from user data
                preferences = NotificationPreferences(
                    email=user.get('email'),
                    phone=user.get('phone'),
                    enable_email=user.get('enable_email', False),
                    enable_sms=user.get('enable_sms', False),
                    severity_threshold=user.get('severity_threshold', 'moderate')
                )
                
                # Send alert
                alert_result = await notification_service.send_disaster_alert(
                    preferences=preferences,
                    disaster_type=request.disaster_type,
                    severity=request.severity,
                    location=request.location,
                    description=request.description,
                    recommendations=request.recommendations
                )
                
                # Parse results
                email_sent = alert_result.get('email', {}).get('success', False) if alert_result.get('email') else False
                sms_sent = alert_result.get('sms', {}).get('success', False) if alert_result.get('sms') else False
                
                email_error = alert_result.get('email', {}).get('error') if alert_result.get('email') and not email_sent else None
                sms_error = alert_result.get('sms', {}).get('error') if alert_result.get('sms') and not sms_sent else None
                
                if email_sent or sms_sent:
                    sent_count += 1
                    # Update last notified timestamp
                    user_contacts_service.update_last_notified(user['user_id'])
                else:
                    failed_count += 1
                
                results.append({
                    "user_id": user['user_id'],
                    "name": user.get('name', 'Unknown'),
                    "email_sent": email_sent,
                    "sms_sent": sms_sent,
                    "email_error": email_error,
                    "sms_error": sms_error
                })
                
            except Exception as e:
                logger.error(f"Error sending alert to user {user.get('user_id')}: {e}")
                failed_count += 1
                results.append({
                    "user_id": user['user_id'],
                    "name": user.get('name', 'Unknown'),
                    "email_sent": False,
                    "sms_sent": False,
                    "email_error": str(e),
                    "sms_error": str(e)
                })
        
        return {
            "success": True,
            "message": f"Alert broadcast complete. Sent to {sent_count}/{len(users)} users.",
            "sent_count": sent_count,
            "failed_count": failed_count,
            "total_users": len(users),
            "disaster_info": {
                "type": request.disaster_type,
                "severity": request.severity,
                "location": request.location
            },
            "results": results
        }
        
    except Exception as e:
        logger.error(f"Error broadcasting alert: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/send-to-user/{user_id}")
async def send_alert_to_user(user_id: str, request: BroadcastAlertRequest):
    """
    Send disaster alert to a specific user
    
    Example:
    ```json
    {
        "disaster_type": "flood",
        "severity": "high",
        "location": "Your Area",
        "description": "Flash flood warning...",
        "recommendations": ["Move to higher ground", "Avoid water"]
    }
    ```
    """
    try:
        user = user_contacts_service.get_user(user_id)
        
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Create notification preferences
        preferences = NotificationPreferences(
            email=user.get('email'),
            phone=user.get('phone'),
            enable_email=user.get('enable_email', False),
            enable_sms=user.get('enable_sms', False),
            severity_threshold=user.get('severity_threshold', 'moderate')
        )
        
        # Send alert
        result = await notification_service.send_disaster_alert(
            preferences=preferences,
            disaster_type=request.disaster_type,
            severity=request.severity,
            location=request.location,
            description=request.description,
            recommendations=request.recommendations
        )
        
        # Update last notified
        user_contacts_service.update_last_notified(user_id)
        
        return {
            "success": True,
            "user_id": user_id,
            "name": user.get('name'),
            "result": result
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error sending alert to user {user_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/history/{user_id}")
async def get_user_alert_history(user_id: str):
    """Get alert history for a user"""
    try:
        user = user_contacts_service.get_user(user_id)
        
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        return {
            "user_id": user_id,
            "name": user.get('name'),
            "last_notified": user.get('last_notified'),
            "notification_preferences": {
                "email_enabled": user.get('enable_email'),
                "sms_enabled": user.get('enable_sms'),
                "severity_threshold": user.get('severity_threshold')
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting alert history: {e}")
        raise HTTPException(status_code=500, detail=str(e))

