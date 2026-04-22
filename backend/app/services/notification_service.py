"""
Notification Service for Email and SMS
Supports multiple providers for reliability
"""

import os
import logging
from typing import List, Optional, Dict, Any
from datetime import datetime
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import aiohttp
import asyncio
from twilio.rest import Client as TwilioClient
from pydantic import BaseModel, EmailStr
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)


class NotificationPreferences(BaseModel):
    """User notification preferences"""
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    enable_email: bool = True
    enable_sms: bool = True
    severity_threshold: str = "moderate"  # low, moderate, high, critical


class EmailConfig:
    """Email configuration from environment variables"""
    SMTP_HOST = os.getenv("SMTP_HOST", "smtp.gmail.com")
    SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USER = os.getenv("SMTP_USER", "")
    SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
    FROM_EMAIL = os.getenv("FROM_EMAIL", "")
    FROM_NAME = os.getenv("FROM_NAME", "AI Disaster Alert System")


class SMSConfig:
    """SMS configuration - Twilio"""
    TWILIO_ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID", "")
    TWILIO_AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN", "")
    TWILIO_PHONE_NUMBER = os.getenv("TWILIO_PHONE_NUMBER", "")
    
    # Alternative: Fast2SMS (India)
    FAST2SMS_API_KEY = os.getenv("FAST2SMS_API_KEY", "")
    
    # Alternative: Textlocal (India)
    TEXTLOCAL_API_KEY = os.getenv("TEXTLOCAL_API_KEY", "")
    TEXTLOCAL_SENDER = os.getenv("TEXTLOCAL_SENDER", "DISALERT")

    def __init__(self):
        # Debug logging
        logger.info(f"SMS Config - Twilio SID loaded: {'***' + self.TWILIO_ACCOUNT_SID[-4:] if self.TWILIO_ACCOUNT_SID else 'NOT FOUND'}")
        logger.info(f"SMS Config - Twilio Token loaded: {'***' + self.TWILIO_AUTH_TOKEN[-4:] if self.TWILIO_AUTH_TOKEN else 'NOT FOUND'}")
        logger.info(f"SMS Config - Twilio Phone: {self.TWILIO_PHONE_NUMBER if self.TWILIO_PHONE_NUMBER else 'NOT FOUND'}")


class NotificationService:
    """
    Unified notification service for email and SMS
    """
    
    def __init__(self):
        self.email_config = EmailConfig()
        self.sms_config = SMSConfig()
        self._twilio_client = None
    
    @property
    def twilio_client(self):
        """Lazy load Twilio client"""
        if self._twilio_client is None and self.sms_config.TWILIO_ACCOUNT_SID:
            try:
                self._twilio_client = TwilioClient(
                    self.sms_config.TWILIO_ACCOUNT_SID,
                    self.sms_config.TWILIO_AUTH_TOKEN
                )
            except Exception as e:
                logger.error(f"Failed to initialize Twilio client: {e}")
        return self._twilio_client
    
    # ==================== EMAIL NOTIFICATIONS ====================
    
    async def send_email(
        self,
        to_email: str,
        subject: str,
        body: str,
        html: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Send email notification
        
        Args:
            to_email: Recipient email address
            subject: Email subject
            body: Plain text body
            html: Optional HTML body
            
        Returns:
            dict: Status of email sending
        """
        try:
            msg = MIMEMultipart('alternative')
            msg['From'] = f"{self.email_config.FROM_NAME} <{self.email_config.FROM_EMAIL}>"
            msg['To'] = to_email
            msg['Subject'] = subject
            msg['Date'] = datetime.utcnow().strftime("%a, %d %b %Y %H:%M:%S +0000")
            
            # Attach plain text
            msg.attach(MIMEText(body, 'plain'))
            
            # Attach HTML if provided
            if html:
                msg.attach(MIMEText(html, 'html'))
            
            # Send email
            with smtplib.SMTP(self.email_config.SMTP_HOST, self.email_config.SMTP_PORT) as server:
                server.starttls()
                server.login(self.email_config.SMTP_USER, self.email_config.SMTP_PASSWORD)
                server.send_message(msg)
            
            logger.info(f"Email sent successfully to {to_email}")
            return {
                "success": True,
                "message": "Email sent successfully",
                "to": to_email,
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Failed to send email to {to_email}: {e}")
            return {
                "success": False,
                "error": str(e),
                "to": to_email,
                "timestamp": datetime.utcnow().isoformat()
            }
    
    async def send_disaster_alert_email(
        self,
        to_email: str,
        disaster_type: str,
        severity: str,
        location: str,
        description: str,
        recommendations: List[str]
    ) -> Dict[str, Any]:
        """
        Send formatted disaster alert email
        """
        subject = f"🚨 {severity.upper()} Disaster Alert: {disaster_type.title()}"
        
        # Plain text version
        body = f"""
DISASTER ALERT - {severity.upper()}

Disaster Type: {disaster_type.title()}
Location: {location}
Severity: {severity.upper()}
Time: {datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")}

Description:
{description}

RECOMMENDED ACTIONS:
"""
        for i, rec in enumerate(recommendations, 1):
            body += f"{i}. {rec}\n"
        
        body += """

This is an automated alert from AI Disaster Prediction System.
Stay safe and follow official emergency guidelines.

---
AI Disaster Prediction System
"""
        
        # HTML version
        severity_colors = {
            "low": "#4caf50",
            "moderate": "#ff9800",
            "high": "#ff5722",
            "critical": "#d32f2f"
        }
        color = severity_colors.get(severity.lower(), "#ff9800")
        
        html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
</head>
<body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333; max-width: 600px; margin: 0 auto; padding: 20px;">
    <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 30px; border-radius: 10px 10px 0 0; text-align: center;">
        <h1 style="color: white; margin: 0; font-size: 28px;">🚨 Disaster Alert</h1>
    </div>
    
    <div style="background: white; padding: 30px; border: 1px solid #e0e0e0; border-top: none; border-radius: 0 0 10px 10px;">
        <div style="background: {color}; color: white; padding: 15px; border-radius: 5px; margin-bottom: 20px;">
            <h2 style="margin: 0; font-size: 24px;">{disaster_type.title()}</h2>
            <p style="margin: 5px 0 0 0; font-size: 18px; font-weight: bold;">Severity: {severity.upper()}</p>
        </div>
        
        <div style="margin-bottom: 20px;">
            <p style="margin: 5px 0;"><strong>📍 Location:</strong> {location}</p>
            <p style="margin: 5px 0;"><strong>🕐 Time:</strong> {datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")}</p>
        </div>
        
        <div style="background: #f5f5f5; padding: 15px; border-radius: 5px; margin-bottom: 20px;">
            <h3 style="margin-top: 0; color: #333;">Description:</h3>
            <p style="margin: 0;">{description}</p>
        </div>
        
        <div style="background: #fff3cd; border-left: 4px solid #ffc107; padding: 15px; margin-bottom: 20px;">
            <h3 style="margin-top: 0; color: #856404;">⚠️ Recommended Actions:</h3>
            <ol style="margin: 0; padding-left: 20px;">
                {"".join([f"<li style='margin: 8px 0;'>{rec}</li>" for rec in recommendations])}
            </ol>
        </div>
        
        <div style="background: #e3f2fd; padding: 15px; border-radius: 5px; margin-top: 20px;">
            <p style="margin: 0; font-size: 14px; color: #1976d2;">
                <strong>ℹ️ This is an automated alert from AI Disaster Prediction System.</strong><br>
                Stay safe and follow official emergency guidelines.
            </p>
        </div>
    </div>
    
    <div style="text-align: center; margin-top: 20px; color: #777; font-size: 12px;">
        <p>AI Disaster Prediction System v1.0</p>
        <p>Powered by AI • Real-time Monitoring • Emergency Response</p>
    </div>
</body>
</html>
"""
        
        return await self.send_email(to_email, subject, body, html)
    
    # ==================== SMS NOTIFICATIONS ====================
    
    async def send_sms_twilio(self, to_phone: str, message: str) -> Dict[str, Any]:
        """Send SMS using Twilio"""
        try:
            if not self.twilio_client:
                raise ValueError("Twilio client not configured")
            
            message_obj = self.twilio_client.messages.create(
                body=message,
                from_=self.sms_config.TWILIO_PHONE_NUMBER,
                to=to_phone
            )
            
            logger.info(f"SMS sent via Twilio to {to_phone}, SID: {message_obj.sid}")
            return {
                "success": True,
                "message": "SMS sent successfully",
                "to": to_phone,
                "provider": "twilio",
                "sid": message_obj.sid,
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Failed to send SMS via Twilio to {to_phone}: {e}")
            return {
                "success": False,
                "error": str(e),
                "to": to_phone,
                "provider": "twilio",
                "timestamp": datetime.utcnow().isoformat()
            }
    
    async def send_sms_fast2sms(self, to_phone: str, message: str) -> Dict[str, Any]:
        """Send SMS using Fast2SMS (India)"""
        try:
            url = "https://www.fast2sms.com/dev/bulkV2"
            
            payload = {
                "sender_id": "DISALRT",
                "message": message,
                "route": "v3",
                "numbers": to_phone.replace("+91", "")  # Remove country code
            }
            
            headers = {
                "authorization": self.sms_config.FAST2SMS_API_KEY,
                "Content-Type": "application/json"
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(url, json=payload, headers=headers) as response:
                    result = await response.json()
                    
                    if result.get("return"):
                        logger.info(f"SMS sent via Fast2SMS to {to_phone}")
                        return {
                            "success": True,
                            "message": "SMS sent successfully",
                            "to": to_phone,
                            "provider": "fast2sms",
                            "timestamp": datetime.utcnow().isoformat()
                        }
                    else:
                        raise ValueError(result.get("message", "Unknown error"))
                        
        except Exception as e:
            logger.error(f"Failed to send SMS via Fast2SMS to {to_phone}: {e}")
            return {
                "success": False,
                "error": str(e),
                "to": to_phone,
                "provider": "fast2sms",
                "timestamp": datetime.utcnow().isoformat()
            }
    
    async def send_sms_textlocal(self, to_phone: str, message: str) -> Dict[str, Any]:
        """Send SMS using Textlocal (India)"""
        try:
            url = "https://api.textlocal.in/send/"
            
            payload = {
                "apikey": self.sms_config.TEXTLOCAL_API_KEY,
                "sender": self.sms_config.TEXTLOCAL_SENDER,
                "numbers": to_phone.replace("+91", ""),
                "message": message
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(url, data=payload) as response:
                    result = await response.json()
                    
                    if result.get("status") == "success":
                        logger.info(f"SMS sent via Textlocal to {to_phone}")
                        return {
                            "success": True,
                            "message": "SMS sent successfully",
                            "to": to_phone,
                            "provider": "textlocal",
                            "timestamp": datetime.utcnow().isoformat()
                        }
                    else:
                        raise ValueError(result.get("errors", [{}])[0].get("message", "Unknown error"))
                        
        except Exception as e:
            logger.error(f"Failed to send SMS via Textlocal to {to_phone}: {e}")
            return {
                "success": False,
                "error": str(e),
                "to": to_phone,
                "provider": "textlocal",
                "timestamp": datetime.utcnow().isoformat()
            }
    
    async def send_sms(self, to_phone: str, message: str, provider: str = "auto") -> Dict[str, Any]:
        """
        Send SMS using available provider
        
        Args:
            to_phone: Phone number (with country code, e.g., +919876543210)
            message: SMS message (max 160 chars for single SMS)
            provider: "twilio", "fast2sms", "textlocal", or "auto" (tries all)
            
        Returns:
            dict: Status of SMS sending
        """
        # Truncate message if too long
        if len(message) > 160:
            message = message[:157] + "..."
        
        if provider == "twilio" and self.sms_config.TWILIO_ACCOUNT_SID:
            return await self.send_sms_twilio(to_phone, message)
        
        elif provider == "fast2sms" and self.sms_config.FAST2SMS_API_KEY:
            return await self.send_sms_fast2sms(to_phone, message)
        
        elif provider == "textlocal" and self.sms_config.TEXTLOCAL_API_KEY:
            return await self.send_sms_textlocal(to_phone, message)
        
        elif provider == "auto":
            # Try providers in order
            if self.sms_config.TWILIO_ACCOUNT_SID:
                result = await self.send_sms_twilio(to_phone, message)
                if result["success"]:
                    return result
            
            if self.sms_config.FAST2SMS_API_KEY:
                result = await self.send_sms_fast2sms(to_phone, message)
                if result["success"]:
                    return result
            
            if self.sms_config.TEXTLOCAL_API_KEY:
                return await self.send_sms_textlocal(to_phone, message)
            
            return {
                "success": False,
                "error": "No SMS provider configured",
                "to": to_phone,
                "timestamp": datetime.utcnow().isoformat()
            }
        
        else:
            return {
                "success": False,
                "error": f"Invalid or unconfigured provider: {provider}",
                "to": to_phone,
                "timestamp": datetime.utcnow().isoformat()
            }
    
    async def send_disaster_alert_sms(
        self,
        to_phone: str,
        disaster_type: str,
        severity: str,
        location: str
    ) -> Dict[str, Any]:
        """
        Send formatted disaster alert SMS (concise for SMS limits)
        """
        message = (
            f"🚨 {severity.upper()} ALERT: {disaster_type.upper()} "
            f"in {location}. Check email for details. Stay safe!"
        )
        
        return await self.send_sms(to_phone, message)
    
    # ==================== COMBINED NOTIFICATIONS ====================
    
    async def send_disaster_alert(
        self,
        preferences: NotificationPreferences,
        disaster_type: str,
        severity: str,
        location: str,
        description: str,
        recommendations: List[str]
    ) -> Dict[str, Any]:
        """
        Send disaster alert via both email and SMS based on user preferences
        """
        results = {
            "email": None,
            "sms": None,
            "timestamp": datetime.utcnow().isoformat()
        }
        
        # Check severity threshold
        severity_levels = {"low": 1, "moderate": 2, "high": 3, "critical": 4}
        if severity_levels.get(severity.lower(), 0) < severity_levels.get(preferences.severity_threshold.lower(), 2):
            return {
                **results,
                "skipped": True,
                "reason": f"Severity {severity} below threshold {preferences.severity_threshold}"
            }
        
        # Send email
        if preferences.enable_email and preferences.email:
            results["email"] = await self.send_disaster_alert_email(
                preferences.email,
                disaster_type,
                severity,
                location,
                description,
                recommendations
            )
        
        # Send SMS
        if preferences.enable_sms and preferences.phone:
            results["sms"] = await self.send_disaster_alert_sms(
                preferences.phone,
                disaster_type,
                severity,
                location
            )
        
        return results


# Singleton instance
notification_service = NotificationService()
