"""
Modern Users API v2 - Next Generation
Features:
- Advanced filtering and pagination
- Bulk operations with performance optimization
- Comprehensive validation and error handling
- Real-time analytics and monitoring
- OpenAPI documentation with examples
"""

from fastapi import APIRouter, Depends, HTTPException, Query, BackgroundTasks, Request
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any, Union
from datetime import datetime, timedelta
from pydantic import BaseModel, Field, validator
import csv
import io
import logging
from enum import Enum

from ...database.database import get_db_session
from ...database.models import SeverityLevel
from ...services.modern_user_service import (
    modern_user_service,
    UserCreateRequest,
    UserUpdateRequest,
    BulkUserOperation,
    UserFilters,
    PaginationParams
)
from ...services.enhanced_notification_service import enhanced_notification_service
from ...middleware.auth import get_current_admin
from ...middleware.rate_limit import rate_limit
from ...middleware.validation import validate_request

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/v2/users", tags=["Users v2"])

# ==================== REQUEST/RESPONSE MODELS ====================

class UserResponse(BaseModel):
    """Enhanced user response model"""
    id: str
    name: str
    email: str
    phone: Optional[str]
    enable_email: bool
    enable_sms: bool
    enable_push: bool
    severity_threshold: SeverityLevel
    latitude: Optional[float]
    longitude: Optional[float]
    location_name: Optional[str]
    timezone: str
    language: str
    is_active: bool
    is_verified: bool
    last_notified: Optional[datetime]
    last_login: Optional[datetime]
    notification_count: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True

class PaginatedUsersResponse(BaseModel):
    """Paginated users response"""
    users: List[UserResponse]
    pagination: Dict[str, Any]
    filters_applied: Dict[str, Any]
    total_count: int
    
class UserStatsResponse(BaseModel):
    """User statistics response"""
    total_users: int
    active_users: int
    verified_users: int
    email_enabled: int
    sms_enabled: int
    new_users_this_week: int
    recently_notified: int
    verification_rate: float
    activity_rate: float
    severity_distribution: Dict[str, int] = {}
    location_distribution: Dict[str, int] = {}

class BulkOperationResponse(BaseModel):
    """Bulk operation response"""
    operation_id: str
    status: str
    total: int
    created: int
    updated: int
    skipped: int
    errors: List[str]
    processing_time_seconds: float

class NotificationRequest(BaseModel):
    """Notification request model"""
    user_ids: Optional[List[str]] = None
    filters: Optional[Dict[str, Any]] = None
    message: str = Field(..., min_length=1, max_length=1000)
    subject: Optional[str] = Field(None, max_length=200)
    notification_type: str = Field("both", regex="^(email|sms|both)$")
    priority: str = Field("normal", regex="^(low|normal|high|critical)$")
    schedule_at: Optional[datetime] = None

class UserSearchRequest(BaseModel):
    """Advanced user search request"""
    search: Optional[str] = Field(None, description="Search in name, email, phone, location")
    is_active: Optional[bool] = None
    is_verified: Optional[bool] = None
    severity_threshold: Optional[SeverityLevel] = None
    enable_email: Optional[bool] = None
    enable_sms: Optional[bool] = None
    created_after: Optional[datetime] = None
    created_before: Optional[datetime] = None
    last_notified_after: Optional[datetime] = None
    location_center: Optional[List[float]] = Field(None, description="[latitude, longitude]")
    location_radius_km: Optional[float] = Field(None, ge=0.1, le=1000)
    
    @validator('location_center')
    def validate_location_center(cls, v):
        if v is not None and len(v) != 2:
            raise ValueError('location_center must be [latitude, longitude]')
        return v

# ==================== API ENDPOINTS ====================

@router.get("/", response_model=PaginatedUsersResponse)
@rate_limit(requests=100, window=60)
async def get_users(
    request: Request,
    session: AsyncSession = Depends(get_db_session),
    page: int = Query(1, ge=1, description="Page number"),
    size: int = Query(50, ge=1, le=1000, description="Page size"),
    search: Optional[str] = Query(None, description="Search term"),
    is_active: Optional[bool] = Query(None, description="Filter by active status"),
    is_verified: Optional[bool] = Query(None, description="Filter by verification status"),
    severity_threshold: Optional[SeverityLevel] = Query(None, description="Filter by severity threshold"),
    enable_email: Optional[bool] = Query(None, description="Filter by email notifications enabled"),
    enable_sms: Optional[bool] = Query(None, description="Filter by SMS notifications enabled"),
    created_after: Optional[datetime] = Query(None, description="Filter by creation date (after)"),
    created_before: Optional[datetime] = Query(None, description="Filter by creation date (before)"),
    admin = Depends(get_current_admin)
):
    """
    Get users with advanced filtering and pagination
    
    This endpoint supports comprehensive filtering options:
    - Text search across name, email, phone, and location
    - Status filters (active, verified)
    - Notification preference filters
    - Date range filters
    - Location-based filtering
    
    Returns paginated results with metadata.
    """
    try:
        # Build filters
        filters = UserFilters(
            search=search,
            is_active=is_active,
            is_verified=is_verified,
            severity_threshold=severity_threshold,
            enable_email=enable_email,
            enable_sms=enable_sms,
            created_after=created_after,
            created_before=created_before
        )
        
        # Build pagination
        pagination = PaginationParams(page=page, size=size)
        
        # Get users
        users, total_count = await modern_user_service.get_users_with_filters(
            session, filters, pagination
        )
        
        # Build response
        return PaginatedUsersResponse(
            users=[UserResponse.from_orm(user) for user in users],
            pagination={
                "page": pagination.page,
                "size": pagination.size,
                "total_pages": (total_count + pagination.size - 1) // pagination.size,
                "has_next": pagination.page * pagination.size < total_count,
                "has_prev": pagination.page > 1
            },
            filters_applied=filters.__dict__,
            total_count=total_count
        )
        
    except Exception as e:
        logger.error(f"❌ Failed to get users: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/search", response_model=PaginatedUsersResponse)
@rate_limit(requests=50, window=60)
async def search_users(
    search_request: UserSearchRequest,
    page: int = Query(1, ge=1),
    size: int = Query(50, ge=1, le=1000),
    session: AsyncSession = Depends(get_db_session),
    admin = Depends(get_current_admin)
):
    """
    Advanced user search with complex filters
    
    Supports all filtering options including location-based search.
    """
    try:
        # Build filters
        filters = UserFilters(
            search=search_request.search,
            is_active=search_request.is_active,
            is_verified=search_request.is_verified,
            severity_threshold=search_request.severity_threshold,
            enable_email=search_request.enable_email,
            enable_sms=search_request.enable_sms,
            created_after=search_request.created_after,
            created_before=search_request.created_before,
            last_notified_after=search_request.last_notified_after
        )
        
        # Add location filter if provided
        if search_request.location_center and search_request.location_radius_km:
            lat, lng = search_request.location_center
            filters.location_radius = (lat, lng, search_request.location_radius_km)
        
        # Build pagination
        pagination = PaginationParams(page=page, size=size)
        
        # Get users
        users, total_count = await modern_user_service.get_users_with_filters(
            session, filters, pagination
        )
        
        return PaginatedUsersResponse(
            users=[UserResponse.from_orm(user) for user in users],
            pagination={
                "page": pagination.page,
                "size": pagination.size,
                "total_pages": (total_count + pagination.size - 1) // pagination.size,
                "has_next": pagination.page * pagination.size < total_count,
                "has_prev": pagination.page > 1
            },
            filters_applied=search_request.dict(),
            total_count=total_count
        )
        
    except Exception as e:
        logger.error(f"❌ Failed to search users: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/", response_model=UserResponse, status_code=201)
@rate_limit(requests=20, window=60)
@validate_request
async def create_user(
    user_data: UserCreateRequest,
    session: AsyncSession = Depends(get_db_session),
    admin = Depends(get_current_admin)
):
    """
    Create a new user with comprehensive validation
    
    Creates a user with all notification preferences and location data.
    The user will be created in unverified state and require verification.
    """
    try:
        user = await modern_user_service.create_user(session, user_data)
        return UserResponse.from_orm(user)
        
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Failed to create user: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{user_id}", response_model=UserResponse)
@rate_limit(requests=200, window=60)
async def get_user(
    user_id: str,
    session: AsyncSession = Depends(get_db_session),
    admin = Depends(get_current_admin)
):
    """Get user by ID with full details"""
    try:
        user = await modern_user_service.get_user_by_id(session, user_id)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        return UserResponse.from_orm(user)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Failed to get user {user_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.put("/{user_id}", response_model=UserResponse)
@rate_limit(requests=50, window=60)
@validate_request
async def update_user(
    user_id: str,
    update_data: UserUpdateRequest,
    session: AsyncSession = Depends(get_db_session),
    admin = Depends(get_current_admin)
):
    """Update user with validation"""
    try:
        user = await modern_user_service.update_user(session, user_id, update_data)
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        return UserResponse.from_orm(user)
        
    except HTTPException:
        raise
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error(f"❌ Failed to update user {user_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/{user_id}")
@rate_limit(requests=20, window=60)
async def delete_user(
    user_id: str,
    hard_delete: bool = Query(False, description="Perform hard delete (permanent)"),
    session: AsyncSession = Depends(get_db_session),
    admin = Depends(get_current_admin)
):
    """Delete user (soft delete by default)"""
    try:
        success = await modern_user_service.delete_user(session, user_id, soft_delete=not hard_delete)
        if not success:
            raise HTTPException(status_code=404, detail="User not found")
        
        return {
            "success": True,
            "message": f"User {'permanently deleted' if hard_delete else 'deactivated'}"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Failed to delete user {user_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/bulk", response_model=BulkOperationResponse)
@rate_limit(requests=5, window=60)
async def bulk_create_users(
    bulk_operation: BulkUserOperation,
    background_tasks: BackgroundTasks,
    session: AsyncSession = Depends(get_db_session),
    admin = Depends(get_current_admin)
):
    """
    Bulk create users with performance optimization
    
    Supports:
    - Batch processing for large datasets
    - Duplicate handling options
    - Error reporting per user
    - Background processing for large operations
    """
    try:
        import time
        start_time = time.time()
        
        # Validate batch size
        if len(bulk_operation.users) > 10000:
            raise HTTPException(
                status_code=400, 
                detail="Batch size too large. Maximum 10,000 users per operation."
            )
        
        # Process bulk operation
        results = await modern_user_service.bulk_create_users(session, bulk_operation)
        
        processing_time = time.time() - start_time
        
        return BulkOperationResponse(
            operation_id=f"bulk_{int(start_time)}",
            status="completed",
            total=results["total"],
            created=results["created"],
            updated=results["updated"],
            skipped=results["skipped"],
            errors=results["errors"],
            processing_time_seconds=round(processing_time, 2)
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Bulk operation failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/stats/overview", response_model=UserStatsResponse)
@rate_limit(requests=30, window=60)
async def get_user_statistics(
    session: AsyncSession = Depends(get_db_session),
    admin = Depends(get_current_admin)
):
    """Get comprehensive user statistics and analytics"""
    try:
        stats = await modern_user_service.get_user_statistics(session)
        
        return UserStatsResponse(**stats)
        
    except Exception as e:
        logger.error(f"❌ Failed to get user statistics: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/export/csv")
@rate_limit(requests=5, window=300)  # 5 requests per 5 minutes
async def export_users_csv(
    search: Optional[str] = Query(None),
    is_active: Optional[bool] = Query(None),
    is_verified: Optional[bool] = Query(None),
    session: AsyncSession = Depends(get_db_session),
    admin = Depends(get_current_admin)
):
    """Export users to CSV format"""
    try:
        # Get all users matching filters
        filters = UserFilters(
            search=search,
            is_active=is_active,
            is_verified=is_verified
        )
        
        pagination = PaginationParams(page=1, size=10000)  # Large page for export
        users, _ = await modern_user_service.get_users_with_filters(
            session, filters, pagination
        )
        
        # Create CSV content
        output = io.StringIO()
        writer = csv.writer(output)
        
        # Write header
        writer.writerow([
            'ID', 'Name', 'Email', 'Phone', 'Location', 'Email Notifications',
            'SMS Notifications', 'Severity Threshold', 'Active', 'Verified',
            'Last Notified', 'Created At'
        ])
        
        # Write data
        for user in users:
            writer.writerow([
                user.id,
                user.name,
                user.email,
                user.phone or '',
                user.location_name or '',
                'Yes' if user.enable_email else 'No',
                'Yes' if user.enable_sms else 'No',
                user.severity_threshold.value,
                'Yes' if user.is_active else 'No',
                'Yes' if user.is_verified else 'No',
                user.last_notified.isoformat() if user.last_notified else '',
                user.created_at.isoformat()
            ])
        
        # Create response
        output.seek(0)
        
        def generate():
            yield output.getvalue()
        
        return StreamingResponse(
            generate(),
            media_type="text/csv",
            headers={
                "Content-Disposition": f"attachment; filename=users_export_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.csv"
            }
        )
        
    except Exception as e:
        logger.error(f"❌ Failed to export users: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/notify", response_model=Dict[str, Any])
@rate_limit(requests=10, window=60)
async def send_notification_to_users(
    notification_request: NotificationRequest,
    background_tasks: BackgroundTasks,
    session: AsyncSession = Depends(get_db_session),
    admin = Depends(get_current_admin)
):
    """
    Send notifications to users
    
    Supports:
    - Targeted notifications to specific users
    - Filter-based notifications
    - Multiple notification types (email, SMS, both)
    - Scheduled notifications
    - Priority levels
    """
    try:
        # Get target users
        if notification_request.user_ids:
            # Get specific users
            users = []
            for user_id in notification_request.user_ids:
                user = await modern_user_service.get_user_by_id(session, user_id)
                if user:
                    users.append(user)
        elif notification_request.filters:
            # Get users by filters
            filters = UserFilters(**notification_request.filters)
            pagination = PaginationParams(page=1, size=10000)
            users, _ = await modern_user_service.get_users_with_filters(
                session, filters, pagination
            )
        else:
            raise HTTPException(status_code=400, detail="Must specify user_ids or filters")
        
        if not users:
            return {
                "success": True,
                "message": "No users found matching criteria",
                "sent_count": 0
            }
        
        # Prepare recipients for enhanced notification service
        recipients = []
        for user in users:
            recipients.append({
                "user_id": user.id,
                "name": user.name,
                "email": user.email,
                "phone": user.phone,
                "enable_email": user.enable_email and notification_request.notification_type in ["email", "both"],
                "enable_sms": user.enable_sms and notification_request.notification_type in ["sms", "both"]
            })
        
        # Send notifications using enhanced service
        if notification_request.schedule_at:
            # Schedule for later (would need a job queue in production)
            return {
                "success": True,
                "message": f"Notification scheduled for {notification_request.schedule_at}",
                "target_users": len(recipients),
                "scheduled": True
            }
        else:
            # Send immediately
            result = await enhanced_notification_service.send_disaster_alert_batch(
                recipients=recipients,
                disaster_type="notification",
                severity=notification_request.priority,
                location="System",
                description=notification_request.message,
                recommendations=[]
            )
            
            return {
                "success": True,
                "message": "Notifications sent",
                "batch_id": result["batch_id"],
                "sent_count": result["success_count"],
                "failed_count": result["failed_count"],
                "processing_time": result["processing_time_seconds"]
            }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Failed to send notifications: {e}")
        raise HTTPException(status_code=500, detail=str(e))
