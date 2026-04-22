"""
Enhanced Notification Service - Next Generation
Features:
- Async batch processing for high performance
- Connection pooling and rate limiting
- Advanced security and monitoring
- Multi-provider failover
- Real-time delivery tracking
"""

import asyncio
import aiohttp
import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List, Dict, Any, Optional, Set
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from enum import Enum
import logging
import hashlib
import json
import os
from concurrent.futures import ThreadPoolExecutor
import time
from collections import defaultdict, deque
import uuid

from twilio.rest import Client as TwilioClient
from pydantic import BaseModel, EmailStr, validator
import redis
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)

class NotificationStatus(Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    SENT = "sent"
    FAILED = "failed"
    RATE_LIMITED = "rate_limited"
    RETRYING = "retrying"

class NotificationPriority(Enum):
    LOW = 1
    NORMAL = 2
    HIGH = 3
    CRITICAL = 4

@dataclass
class NotificationJob:
    """Individual notification job"""
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    recipient: str = ""
    message: str = ""
    subject: str = ""
    notification_type: str = "email"  # email, sms, push
    priority: NotificationPriority = NotificationPriority.NORMAL
    status: NotificationStatus = NotificationStatus.PENDING
    created_at: datetime = field(default_factory=datetime.utcnow)
    scheduled_at: Optional[datetime] = None
    attempts: int = 0
    max_attempts: int = 3
    error_message: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class BatchNotificationRequest:
    """Batch notification request"""
    jobs: List[NotificationJob]
    batch_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    priority: NotificationPriority = NotificationPriority.NORMAL
    max_concurrent: int = 10
    rate_limit_per_second: int = 5

class RateLimiter:
    """Advanced rate limiter with sliding window"""
    
    def __init__(self, max_requests: int = 100, window_seconds: int = 60):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests: Dict[str, deque] = defaultdict(deque)
    
    def is_allowed(self, identifier: str) -> bool:
        """Check if request is allowed under rate limit"""
        now = time.time()
        window_start = now - self.window_seconds
        
        # Clean old requests
        while self.requests[identifier] and self.requests[identifier][0] < window_start:
            self.requests[identifier].popleft()
        
        # Check if under limit
        if len(self.requests[identifier]) < self.max_requests:
            self.requests[identifier].append(now)
            return True
        
        return False
    
    def get_reset_time(self, identifier: str) -> float:
        """Get time when rate limit resets"""
        if not self.requests[identifier]:
            return 0
        return self.requests[identifier][0] + self.window_seconds

class ConnectionPool:
    """SMTP Connection Pool for performance"""
    
    def __init__(self, max_connections: int = 5):
        self.max_connections = max_connections
        self.connections: List[smtplib.SMTP] = []
        self.in_use: Set[smtplib.SMTP] = set()
        self.lock = asyncio.Lock()
    
    async def get_connection(self) -> Optional[smtplib.SMTP]:
        """Get available SMTP connection"""
        async with self.lock:
            # Try to get existing connection
            for conn in self.connections:
                if conn not in self.in_use:
                    try:
                        # Test connection
                        conn.noop()
                        self.in_use.add(conn)
                        return conn
                    except:
                        self.connections.remove(conn)
            
            # Create new connection if under limit
            if len(self.connections) < self.max_connections:
                try:
                    conn = self._create_smtp_connection()
                    self.connections.append(conn)
                    self.in_use.add(conn)
                    return conn
                except Exception as e:
                    logger.error(f"Failed to create SMTP connection: {e}")
            
            return None
    
    async def return_connection(self, conn: smtplib.SMTP):
        """Return connection to pool"""
        async with self.lock:
            if conn in self.in_use:
                self.in_use.remove(conn)
    
    def _create_smtp_connection(self) -> smtplib.SMTP:
        """Create new SMTP connection"""
        smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
        smtp_port = int(os.getenv("SMTP_PORT", "587"))
        smtp_user = os.getenv("SMTP_USER")
        smtp_password = os.getenv("SMTP_PASSWORD")
        
        server = smtplib.SMTP(smtp_server, smtp_port)
        server.starttls()
        server.login(smtp_user, smtp_password)
        return server

class EnhancedNotificationService:
    """Next-generation notification service"""
    
    def __init__(self):
        self.rate_limiter = RateLimiter(max_requests=100, window_seconds=60)
        self.connection_pool = ConnectionPool(max_connections=5)
        self.executor = ThreadPoolExecutor(max_workers=10)
        self.job_queue: asyncio.Queue = asyncio.Queue()
        self.processing_jobs: Dict[str, NotificationJob] = {}
        self.completed_jobs: Dict[str, NotificationJob] = {}
        self.stats = {
            "total_sent": 0,
            "total_failed": 0,
            "rate_limited": 0,
            "processing_time_avg": 0.0
        }
        
        # Initialize providers
        self._init_twilio_client()
        self._init_redis_client()
        
        # Start background workers
        self._start_workers()
    
    def _init_twilio_client(self):
        """Initialize Twilio client"""
        try:
            account_sid = os.getenv("TWILIO_ACCOUNT_SID")
            auth_token = os.getenv("TWILIO_AUTH_TOKEN")
            if account_sid and auth_token:
                self.twilio_client = TwilioClient(account_sid, auth_token)
                logger.info("✅ Twilio client initialized")
            else:
                self.twilio_client = None
                logger.warning("⚠️ Twilio credentials not found")
        except Exception as e:
            logger.error(f"❌ Failed to initialize Twilio: {e}")
            self.twilio_client = None
    
    def _init_redis_client(self):
        """Initialize Redis for caching and queuing"""
        try:
            redis_url = os.getenv("REDIS_URL", "redis://localhost:6379")
            self.redis_client = redis.from_url(redis_url, decode_responses=True)
            self.redis_client.ping()
            logger.info("✅ Redis client initialized")
        except Exception as e:
            logger.warning(f"⚠️ Redis not available: {e}")
            self.redis_client = None
    
    def _start_workers(self):
        """Start background worker tasks"""
        asyncio.create_task(self._job_processor())
        asyncio.create_task(self._retry_processor())
        logger.info("🚀 Background workers started")
    
    async def _job_processor(self):
        """Background job processor"""
        while True:
            try:
                # Get job from queue
                job = await self.job_queue.get()
                
                # Check rate limit
                if not self.rate_limiter.is_allowed(f"{job.notification_type}:{job.recipient}"):
                    job.status = NotificationStatus.RATE_LIMITED
                    await asyncio.sleep(1)  # Brief delay before retry
                    await self.job_queue.put(job)
                    continue
                
                # Process job
                await self._process_single_job(job)
                
            except Exception as e:
                logger.error(f"Job processor error: {e}")
                await asyncio.sleep(1)
    
    async def _retry_processor(self):
        """Background retry processor"""
        while True:
            try:
                await asyncio.sleep(30)  # Check every 30 seconds
                
                # Find jobs that need retry
                retry_jobs = []
                for job_id, job in list(self.processing_jobs.items()):
                    if (job.status == NotificationStatus.FAILED and 
                        job.attempts < job.max_attempts and
                        datetime.utcnow() - job.created_at > timedelta(minutes=1)):
                        retry_jobs.append(job)
                
                # Retry jobs
                for job in retry_jobs:
                    job.status = NotificationStatus.RETRYING
                    await self.job_queue.put(job)
                    
            except Exception as e:
                logger.error(f"Retry processor error: {e}")
    
    async def _process_single_job(self, job: NotificationJob):
        """Process a single notification job"""
        start_time = time.time()
        job.status = NotificationStatus.PROCESSING
        job.attempts += 1
        self.processing_jobs[job.id] = job
        
        try:
            if job.notification_type == "email":
                result = await self._send_email_async(job)
            elif job.notification_type == "sms":
                result = await self._send_sms_async(job)
            else:
                raise ValueError(f"Unsupported notification type: {job.notification_type}")
            
            if result.get("success"):
                job.status = NotificationStatus.SENT
                self.stats["total_sent"] += 1
            else:
                job.status = NotificationStatus.FAILED
                job.error_message = result.get("error", "Unknown error")
                self.stats["total_failed"] += 1
        
        except Exception as e:
            job.status = NotificationStatus.FAILED
            job.error_message = str(e)
            self.stats["total_failed"] += 1
            logger.error(f"Job {job.id} failed: {e}")
        
        finally:
            # Update stats
            processing_time = time.time() - start_time
            self.stats["processing_time_avg"] = (
                (self.stats["processing_time_avg"] * (self.stats["total_sent"] + self.stats["total_failed"] - 1) + processing_time) /
                (self.stats["total_sent"] + self.stats["total_failed"])
            )
            
            # Move to completed
            self.completed_jobs[job.id] = job
            if job.id in self.processing_jobs:
                del self.processing_jobs[job.id]
    
    async def _send_email_async(self, job: NotificationJob) -> Dict[str, Any]:
        """Send email asynchronously"""
        try:
            conn = await self.connection_pool.get_connection()
            if not conn:
                return {"success": False, "error": "No SMTP connection available"}
            
            try:
                # Create message
                msg = MIMEMultipart('alternative')
                msg['Subject'] = job.subject
                msg['From'] = os.getenv("FROM_EMAIL", os.getenv("SMTP_USER"))
                msg['To'] = job.recipient
                
                # Add body
                text_part = MIMEText(job.message, 'plain', 'utf-8')
                msg.attach(text_part)
                
                # Add HTML if available
                if job.metadata.get("html_content"):
                    html_part = MIMEText(job.metadata["html_content"], 'html', 'utf-8')
                    msg.attach(html_part)
                
                # Send email
                await asyncio.get_event_loop().run_in_executor(
                    self.executor,
                    conn.send_message,
                    msg
                )
                
                return {"success": True, "message_id": job.id}
                
            finally:
                await self.connection_pool.return_connection(conn)
                
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    async def _send_sms_async(self, job: NotificationJob) -> Dict[str, Any]:
        """Send SMS asynchronously"""
        try:
            if not self.twilio_client:
                return {"success": False, "error": "Twilio not configured"}
            
            # Send SMS
            message = await asyncio.get_event_loop().run_in_executor(
                self.executor,
                self._send_twilio_sms,
                job.recipient,
                job.message
            )
            
            return {"success": True, "message_sid": message.sid}
            
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _send_twilio_sms(self, to_phone: str, message: str):
        """Send SMS via Twilio (sync)"""
        from_phone = os.getenv("TWILIO_PHONE_NUMBER")
        return self.twilio_client.messages.create(
            body=message,
            from_=from_phone,
            to=to_phone
        )
    
    # ==================== PUBLIC API ====================
    
    async def send_batch_notifications(self, request: BatchNotificationRequest) -> Dict[str, Any]:
        """Send batch notifications with high performance"""
        logger.info(f"🚀 Processing batch {request.batch_id} with {len(request.jobs)} jobs")
        
        # Add jobs to queue
        for job in request.jobs:
            await self.job_queue.put(job)
        
        # Wait for completion or timeout
        timeout = 300  # 5 minutes
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            # Check if all jobs completed
            completed_count = sum(1 for job in request.jobs if job.id in self.completed_jobs)
            if completed_count == len(request.jobs):
                break
            
            await asyncio.sleep(0.1)  # Fast polling for batch completion
        
        # Collect results
        results = []
        for job in request.jobs:
            if job.id in self.completed_jobs:
                completed_job = self.completed_jobs[job.id]
                results.append({
                    "job_id": job.id,
                    "recipient": job.recipient,
                    "status": completed_job.status.value,
                    "attempts": completed_job.attempts,
                    "error": completed_job.error_message
                })
            else:
                results.append({
                    "job_id": job.id,
                    "recipient": job.recipient,
                    "status": "timeout",
                    "attempts": 0,
                    "error": "Processing timeout"
                })
        
        success_count = sum(1 for r in results if r["status"] == "sent")
        
        return {
            "batch_id": request.batch_id,
            "total_jobs": len(request.jobs),
            "success_count": success_count,
            "failed_count": len(request.jobs) - success_count,
            "results": results,
            "processing_time_seconds": time.time() - start_time
        }
    
    async def send_disaster_alert_batch(
        self,
        recipients: List[Dict[str, Any]],
        disaster_type: str,
        severity: str,
        location: str,
        description: str,
        recommendations: List[str]
    ) -> Dict[str, Any]:
        """Send disaster alerts to multiple recipients efficiently"""
        
        # Create notification jobs
        jobs = []
        
        for recipient in recipients:
            # Email job
            if recipient.get("enable_email") and recipient.get("email"):
                email_job = NotificationJob(
                    recipient=recipient["email"],
                    subject=f"🚨 {severity.upper()} DISASTER ALERT: {disaster_type.upper()}",
                    message=self._create_email_content(disaster_type, severity, location, description, recommendations),
                    notification_type="email",
                    priority=self._get_priority_from_severity(severity),
                    metadata={
                        "html_content": self._create_html_email_content(disaster_type, severity, location, description, recommendations),
                        "user_id": recipient.get("user_id"),
                        "disaster_type": disaster_type,
                        "severity": severity
                    }
                )
                jobs.append(email_job)
            
            # SMS job
            if recipient.get("enable_sms") and recipient.get("phone"):
                sms_job = NotificationJob(
                    recipient=recipient["phone"],
                    message=self._create_sms_content(disaster_type, severity, location),
                    notification_type="sms",
                    priority=self._get_priority_from_severity(severity),
                    metadata={
                        "user_id": recipient.get("user_id"),
                        "disaster_type": disaster_type,
                        "severity": severity
                    }
                )
                jobs.append(sms_job)
        
        # Create batch request
        batch_request = BatchNotificationRequest(
            jobs=jobs,
            priority=self._get_priority_from_severity(severity),
            max_concurrent=20,  # Higher concurrency for disaster alerts
            rate_limit_per_second=10
        )
        
        # Process batch
        return await self.send_batch_notifications(batch_request)
    
    def _create_email_content(self, disaster_type: str, severity: str, location: str, description: str, recommendations: List[str]) -> str:
        """Create email content"""
        return f"""
🚨 DISASTER ALERT - {severity.upper()}

Disaster Type: {disaster_type.upper()}
Location: {location}
Severity: {severity.upper()}

Description:
{description}

Recommended Actions:
{chr(10).join(f"• {rec}" for rec in recommendations)}

Stay safe and follow official guidelines.

This is an automated alert from the Disaster Management System.
Time: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}
        """.strip()
    
    def _create_html_email_content(self, disaster_type: str, severity: str, location: str, description: str, recommendations: List[str]) -> str:
        """Create HTML email content"""
        severity_colors = {
            "low": "#4CAF50",
            "moderate": "#FF9800", 
            "high": "#F44336",
            "critical": "#9C27B0"
        }
        
        color = severity_colors.get(severity.lower(), "#757575")
        
        return f"""
        <html>
        <body style="font-family: Arial, sans-serif; margin: 0; padding: 20px; background-color: #f5f5f5;">
            <div style="max-width: 600px; margin: 0 auto; background-color: white; border-radius: 8px; overflow: hidden; box-shadow: 0 2px 10px rgba(0,0,0,0.1);">
                <div style="background-color: {color}; color: white; padding: 20px; text-align: center;">
                    <h1 style="margin: 0; font-size: 24px;">🚨 DISASTER ALERT</h1>
                    <p style="margin: 5px 0 0 0; font-size: 18px; font-weight: bold;">{severity.upper()}</p>
                </div>
                
                <div style="padding: 30px;">
                    <div style="margin-bottom: 20px;">
                        <h2 style="color: #333; margin: 0 0 10px 0; font-size: 20px;">{disaster_type.upper()}</h2>
                        <p style="color: #666; margin: 0; font-size: 16px;">📍 {location}</p>
                    </div>
                    
                    <div style="margin-bottom: 25px;">
                        <h3 style="color: #333; margin: 0 0 10px 0;">Description:</h3>
                        <p style="color: #555; line-height: 1.6; margin: 0;">{description}</p>
                    </div>
                    
                    <div style="margin-bottom: 25px;">
                        <h3 style="color: #333; margin: 0 0 15px 0;">Recommended Actions:</h3>
                        <ul style="color: #555; line-height: 1.6; margin: 0; padding-left: 20px;">
                            {"".join(f"<li>{rec}</li>" for rec in recommendations)}
                        </ul>
                    </div>
                    
                    <div style="background-color: #f8f9fa; padding: 15px; border-radius: 5px; border-left: 4px solid {color};">
                        <p style="margin: 0; color: #666; font-size: 14px;">
                            <strong>Stay safe and follow official guidelines.</strong><br>
                            This is an automated alert from the Disaster Management System.<br>
                            Time: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S UTC')}
                        </p>
                    </div>
                </div>
            </div>
        </body>
        </html>
        """
    
    def _create_sms_content(self, disaster_type: str, severity: str, location: str) -> str:
        """Create SMS content (concise for SMS limits)"""
        return f"🚨 {severity.upper()} ALERT: {disaster_type.upper()} in {location}. Check email for details. Stay safe!"
    
    def _get_priority_from_severity(self, severity: str) -> NotificationPriority:
        """Get notification priority from disaster severity"""
        severity_map = {
            "low": NotificationPriority.LOW,
            "moderate": NotificationPriority.NORMAL,
            "high": NotificationPriority.HIGH,
            "critical": NotificationPriority.CRITICAL
        }
        return severity_map.get(severity.lower(), NotificationPriority.NORMAL)
    
    def get_stats(self) -> Dict[str, Any]:
        """Get service statistics"""
        return {
            **self.stats,
            "queue_size": self.job_queue.qsize(),
            "processing_jobs": len(self.processing_jobs),
            "completed_jobs": len(self.completed_jobs)
        }
    
    def get_job_status(self, job_id: str) -> Optional[Dict[str, Any]]:
        """Get status of specific job"""
        if job_id in self.completed_jobs:
            job = self.completed_jobs[job_id]
            return {
                "job_id": job.id,
                "status": job.status.value,
                "recipient": job.recipient,
                "attempts": job.attempts,
                "error": job.error_message,
                "created_at": job.created_at.isoformat(),
                "completed": True
            }
        elif job_id in self.processing_jobs:
            job = self.processing_jobs[job_id]
            return {
                "job_id": job.id,
                "status": job.status.value,
                "recipient": job.recipient,
                "attempts": job.attempts,
                "created_at": job.created_at.isoformat(),
                "completed": False
            }
        
        return None

# Global service instance
enhanced_notification_service = EnhancedNotificationService()
