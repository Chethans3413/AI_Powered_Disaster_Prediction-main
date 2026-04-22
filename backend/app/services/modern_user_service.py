"""
Modern User Service with Advanced Database Operations
Features:
- Async database operations with proper error handling
- Advanced querying with filters and pagination
- Bulk operations for performance
- Comprehensive validation and security
- Real-time analytics and caching
"""

import asyncio
from typing import List, Optional, Dict, Any, Tuple
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete, func, and_, or_
from sqlalchemy.orm import selectinload
import logging
from dataclasses import dataclass
from enum import Enum

from ..database.models import User, NotificationLog, PredictionLog, SeverityLevel
from ..database.database import get_db_session
from pydantic import BaseModel, EmailStr, validator
import bcrypt
import re

logger = logging.getLogger(__name__)

class UserStatus(Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"
    PENDING_VERIFICATION = "pending_verification"

@dataclass
class UserFilters:
    """User filtering options"""
    search: Optional[str] = None
    is_active: Optional[bool] = None
    is_verified: Optional[bool] = None
    severity_threshold: Optional[SeverityLevel] = None
    enable_email: Optional[bool] = None
    enable_sms: Optional[bool] = None
    created_after: Optional[datetime] = None
    created_before: Optional[datetime] = None
    last_notified_after: Optional[datetime] = None
    location_radius: Optional[Tuple[float, float, float]] = None  # lat, lng, radius_km

@dataclass
class PaginationParams:
    """Pagination parameters"""
    page: int = 1
    size: int = 50
    max_size: int = 1000
    
    def __post_init__(self):
        self.page = max(1, self.page)
        self.size = min(max(1, self.size), self.max_size)
    
    @property
    def offset(self) -> int:
        return (self.page - 1) * self.size

class UserCreateRequest(BaseModel):
    """User creation request"""
    name: str
    email: EmailStr
    phone: Optional[str] = None
    enable_email: bool = True
    enable_sms: bool = True
    severity_threshold: SeverityLevel = SeverityLevel.MODERATE
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    location_name: Optional[str] = None
    timezone: str = "UTC"
    language: str = "en"
    preferences: Dict[str, Any] = {}
    
    @validator('phone')
    def validate_phone(cls, v):
        if v and not re.match(r'^\+?[1-9]\d{1,14}$', v):
            raise ValueError('Invalid phone number format')
        return v
    
    @validator('name')
    def validate_name(cls, v):
        if len(v.strip()) < 2:
            raise ValueError('Name must be at least 2 characters')
        return v.strip()

class UserUpdateRequest(BaseModel):
    """User update request"""
    name: Optional[str] = None
    phone: Optional[str] = None
    enable_email: Optional[bool] = None
    enable_sms: Optional[bool] = None
    enable_push: Optional[bool] = None
    severity_threshold: Optional[SeverityLevel] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    location_name: Optional[str] = None
    timezone: Optional[str] = None
    language: Optional[str] = None
    is_active: Optional[bool] = None
    preferences: Optional[Dict[str, Any]] = None
    
    @validator('phone')
    def validate_phone(cls, v):
        if v and not re.match(r'^\+?[1-9]\d{1,14}$', v):
            raise ValueError('Invalid phone number format')
        return v
    
    @validator('name')
    def validate_name(cls, v):
        if v and len(v.strip()) < 2:
            raise ValueError('Name must be at least 2 characters')
        return v.strip() if v else None

class BulkUserOperation(BaseModel):
    """Bulk user operation request"""
    users: List[UserCreateRequest]
    batch_size: int = 100
    skip_duplicates: bool = True
    update_existing: bool = False

class ModernUserService:
    """Advanced user service with modern database operations"""
    
    def __init__(self):
        self.cache = {}  # Simple in-memory cache (replace with Redis in production)
        self.cache_ttl = 300  # 5 minutes
    
    async def create_user(self, session: AsyncSession, user_data: UserCreateRequest) -> User:
        """Create a new user with comprehensive validation"""
        try:
            # Check for existing user
            existing = await self.get_user_by_email(session, user_data.email)
            if existing and not existing.is_deleted:
                raise ValueError(f"User with email {user_data.email} already exists")
            
            # Create user instance
            user = User(
                name=user_data.name,
                email=user_data.email.lower(),
                phone=user_data.phone,
                enable_email=user_data.enable_email,
                enable_sms=user_data.enable_sms,
                severity_threshold=user_data.severity_threshold,
                latitude=user_data.latitude,
                longitude=user_data.longitude,
                location_name=user_data.location_name,
                timezone=user_data.timezone,
                language=user_data.language,
                preferences=user_data.preferences,
                is_verified=False,  # Require verification
                metadata={
                    "created_via": "api",
                    "ip_address": None,  # Would be set by API layer
                    "user_agent": None   # Would be set by API layer
                }
            )
            
            session.add(user)
            await session.commit()
            await session.refresh(user)
            
            logger.info(f"✅ User created: {user.email} ({user.id})")
            
            # Clear cache
            self._clear_user_cache(user.email)
            
            return user
            
        except Exception as e:
            await session.rollback()
            logger.error(f"❌ Failed to create user {user_data.email}: {e}")
            raise
    
    async def get_user_by_id(self, session: AsyncSession, user_id: str) -> Optional[User]:
        """Get user by ID with caching"""
        cache_key = f"user_id:{user_id}"
        
        # Check cache
        if cached := self._get_from_cache(cache_key):
            return cached
        
        try:
            stmt = select(User).where(
                and_(User.id == user_id, User.is_deleted == False)
            )
            result = await session.execute(stmt)
            user = result.scalar_one_or_none()
            
            # Cache result
            if user:
                self._set_cache(cache_key, user)
            
            return user
            
        except Exception as e:
            logger.error(f"❌ Failed to get user by ID {user_id}: {e}")
            return None
    
    async def get_user_by_email(self, session: AsyncSession, email: str) -> Optional[User]:
        """Get user by email with caching"""
        email = email.lower()
        cache_key = f"user_email:{email}"
        
        # Check cache
        if cached := self._get_from_cache(cache_key):
            return cached
        
        try:
            stmt = select(User).where(
                and_(User.email == email, User.is_deleted == False)
            )
            result = await session.execute(stmt)
            user = result.scalar_one_or_none()
            
            # Cache result
            if user:
                self._set_cache(cache_key, user)
            
            return user
            
        except Exception as e:
            logger.error(f"❌ Failed to get user by email {email}: {e}")
            return None
    
    async def update_user(
        self, 
        session: AsyncSession, 
        user_id: str, 
        update_data: UserUpdateRequest
    ) -> Optional[User]:
        """Update user with validation"""
        try:
            user = await self.get_user_by_id(session, user_id)
            if not user:
                return None
            
            # Update fields
            update_dict = update_data.dict(exclude_unset=True)
            for field, value in update_dict.items():
                if hasattr(user, field):
                    setattr(user, field, value)
            
            user.updated_at = datetime.utcnow()
            
            await session.commit()
            await session.refresh(user)
            
            logger.info(f"✅ User updated: {user.email} ({user.id})")
            
            # Clear cache
            self._clear_user_cache(user.email, user.id)
            
            return user
            
        except Exception as e:
            await session.rollback()
            logger.error(f"❌ Failed to update user {user_id}: {e}")
            raise
    
    async def delete_user(self, session: AsyncSession, user_id: str, soft_delete: bool = True) -> bool:
        """Delete user (soft or hard delete)"""
        try:
            user = await self.get_user_by_id(session, user_id)
            if not user:
                return False
            
            if soft_delete:
                # Soft delete
                user.is_deleted = True
                user.is_active = False
                user.updated_at = datetime.utcnow()
                await session.commit()
                logger.info(f"🗑️ User soft deleted: {user.email} ({user.id})")
            else:
                # Hard delete
                await session.delete(user)
                await session.commit()
                logger.info(f"💥 User hard deleted: {user.email} ({user.id})")
            
            # Clear cache
            self._clear_user_cache(user.email, user.id)
            
            return True
            
        except Exception as e:
            await session.rollback()
            logger.error(f"❌ Failed to delete user {user_id}: {e}")
            return False
    
    async def get_users_with_filters(
        self,
        session: AsyncSession,
        filters: UserFilters,
        pagination: PaginationParams
    ) -> Tuple[List[User], int]:
        """Get users with advanced filtering and pagination"""
        try:
            # Build base query
            stmt = select(User).where(User.is_deleted == False)
            count_stmt = select(func.count(User.id)).where(User.is_deleted == False)
            
            # Apply filters
            conditions = []
            
            if filters.search:
                search_term = f"%{filters.search}%"
                conditions.append(
                    or_(
                        User.name.ilike(search_term),
                        User.email.ilike(search_term),
                        User.phone.ilike(search_term),
                        User.location_name.ilike(search_term)
                    )
                )
            
            if filters.is_active is not None:
                conditions.append(User.is_active == filters.is_active)
            
            if filters.is_verified is not None:
                conditions.append(User.is_verified == filters.is_verified)
            
            if filters.severity_threshold:
                conditions.append(User.severity_threshold == filters.severity_threshold)
            
            if filters.enable_email is not None:
                conditions.append(User.enable_email == filters.enable_email)
            
            if filters.enable_sms is not None:
                conditions.append(User.enable_sms == filters.enable_sms)
            
            if filters.created_after:
                conditions.append(User.created_at >= filters.created_after)
            
            if filters.created_before:
                conditions.append(User.created_at <= filters.created_before)
            
            if filters.last_notified_after:
                conditions.append(User.last_notified >= filters.last_notified_after)
            
            if filters.location_radius:
                lat, lng, radius_km = filters.location_radius
                # Simplified distance calculation (for exact distance, use PostGIS)
                lat_range = radius_km / 111.0  # Approximate km per degree
                lng_range = radius_km / (111.0 * abs(lat))
                
                conditions.extend([
                    User.latitude.between(lat - lat_range, lat + lat_range),
                    User.longitude.between(lng - lng_range, lng + lng_range)
                ])
            
            # Apply conditions
            if conditions:
                stmt = stmt.where(and_(*conditions))
                count_stmt = count_stmt.where(and_(*conditions))
            
            # Get total count
            count_result = await session.execute(count_stmt)
            total_count = count_result.scalar()
            
            # Apply pagination and ordering
            stmt = stmt.order_by(User.created_at.desc())
            stmt = stmt.offset(pagination.offset).limit(pagination.size)
            
            # Execute query
            result = await session.execute(stmt)
            users = result.scalars().all()
            
            return list(users), total_count
            
        except Exception as e:
            logger.error(f"❌ Failed to get users with filters: {e}")
            return [], 0
    
    async def bulk_create_users(
        self,
        session: AsyncSession,
        bulk_operation: BulkUserOperation
    ) -> Dict[str, Any]:
        """Bulk create users with performance optimization"""
        results = {
            "created": 0,
            "updated": 0,
            "skipped": 0,
            "errors": [],
            "total": len(bulk_operation.users)
        }
        
        try:
            # Process in batches
            for i in range(0, len(bulk_operation.users), bulk_operation.batch_size):
                batch = bulk_operation.users[i:i + bulk_operation.batch_size]
                
                for user_data in batch:
                    try:
                        existing = await self.get_user_by_email(session, user_data.email)
                        
                        if existing and not existing.is_deleted:
                            if bulk_operation.update_existing:
                                # Update existing user
                                update_data = UserUpdateRequest(**user_data.dict(exclude={'email'}))
                                await self.update_user(session, existing.id, update_data)
                                results["updated"] += 1
                            elif bulk_operation.skip_duplicates:
                                results["skipped"] += 1
                            else:
                                results["errors"].append(f"User {user_data.email} already exists")
                        else:
                            # Create new user
                            await self.create_user(session, user_data)
                            results["created"] += 1
                            
                    except Exception as e:
                        results["errors"].append(f"Error processing {user_data.email}: {str(e)}")
                
                # Commit batch
                await session.commit()
                
                # Brief pause between batches to avoid overwhelming the system
                if i + bulk_operation.batch_size < len(bulk_operation.users):
                    await asyncio.sleep(0.01)  # 10ms pause - faster batch processing
            
            logger.info(f"✅ Bulk operation completed: {results}")
            return results
            
        except Exception as e:
            await session.rollback()
            logger.error(f"❌ Bulk operation failed: {e}")
            results["errors"].append(f"Bulk operation failed: {str(e)}")
            return results
    
    async def get_users_for_notification(
        self,
        session: AsyncSession,
        severity: SeverityLevel,
        location: Optional[Tuple[float, float, float]] = None
    ) -> List[User]:
        """Get users eligible for disaster notifications"""
        try:
            # Build query for active users with appropriate severity threshold
            severity_levels = {
                SeverityLevel.LOW: 1,
                SeverityLevel.MODERATE: 2,
                SeverityLevel.HIGH: 3,
                SeverityLevel.CRITICAL: 4
            }
            
            severity_value = severity_levels[severity]
            
            conditions = [
                User.is_deleted == False,
                User.is_active == True,
                User.is_verified == True,
                or_(
                    User.enable_email == True,
                    User.enable_sms == True
                )
            ]
            
            # Filter by severity threshold
            threshold_conditions = []
            for level, value in severity_levels.items():
                if value <= severity_value:
                    threshold_conditions.append(User.severity_threshold == level)
            
            if threshold_conditions:
                conditions.append(or_(*threshold_conditions))
            
            # Add location filter if provided
            if location:
                lat, lng, radius_km = location
                lat_range = radius_km / 111.0
                lng_range = radius_km / (111.0 * abs(lat))
                
                conditions.extend([
                    User.latitude.between(lat - lat_range, lat + lat_range),
                    User.longitude.between(lng - lng_range, lng + lng_range)
                ])
            
            stmt = select(User).where(and_(*conditions))
            result = await session.execute(stmt)
            users = result.scalars().all()
            
            logger.info(f"📋 Found {len(users)} users for {severity.value} notification")
            return list(users)
            
        except Exception as e:
            logger.error(f"❌ Failed to get users for notification: {e}")
            return []
    
    async def update_last_notified(self, session: AsyncSession, user_id: str) -> bool:
        """Update user's last notified timestamp"""
        try:
            stmt = (
                update(User)
                .where(User.id == user_id)
                .values(
                    last_notified=datetime.utcnow(),
                    notification_count=User.notification_count + 1,
                    updated_at=datetime.utcnow()
                )
            )
            
            result = await session.execute(stmt)
            await session.commit()
            
            # Clear cache
            self._clear_user_cache_by_id(user_id)
            
            return result.rowcount > 0
            
        except Exception as e:
            await session.rollback()
            logger.error(f"❌ Failed to update last notified for user {user_id}: {e}")
            return False
    
    async def get_user_statistics(self, session: AsyncSession) -> Dict[str, Any]:
        """Get comprehensive user statistics"""
        try:
            # Basic counts
            total_users = await session.scalar(
                select(func.count(User.id)).where(User.is_deleted == False)
            )
            
            active_users = await session.scalar(
                select(func.count(User.id)).where(
                    and_(User.is_deleted == False, User.is_active == True)
                )
            )
            
            verified_users = await session.scalar(
                select(func.count(User.id)).where(
                    and_(User.is_deleted == False, User.is_verified == True)
                )
            )
            
            # Notification preferences
            email_enabled = await session.scalar(
                select(func.count(User.id)).where(
                    and_(User.is_deleted == False, User.enable_email == True)
                )
            )
            
            sms_enabled = await session.scalar(
                select(func.count(User.id)).where(
                    and_(User.is_deleted == False, User.enable_sms == True)
                )
            )
            
            # Recent activity
            week_ago = datetime.utcnow() - timedelta(days=7)
            new_users_week = await session.scalar(
                select(func.count(User.id)).where(
                    and_(User.is_deleted == False, User.created_at >= week_ago)
                )
            )
            
            recently_notified = await session.scalar(
                select(func.count(User.id)).where(
                    and_(User.is_deleted == False, User.last_notified >= week_ago)
                )
            )
            
            return {
                "total_users": total_users,
                "active_users": active_users,
                "verified_users": verified_users,
                "email_enabled": email_enabled,
                "sms_enabled": sms_enabled,
                "new_users_this_week": new_users_week,
                "recently_notified": recently_notified,
                "verification_rate": round((verified_users / total_users * 100) if total_users > 0 else 0, 2),
                "activity_rate": round((active_users / total_users * 100) if total_users > 0 else 0, 2)
            }
            
        except Exception as e:
            logger.error(f"❌ Failed to get user statistics: {e}")
            return {}
    
    # Cache management methods
    def _get_from_cache(self, key: str) -> Optional[Any]:
        """Get item from cache"""
        if key in self.cache:
            item, timestamp = self.cache[key]
            if datetime.utcnow().timestamp() - timestamp < self.cache_ttl:
                return item
            else:
                del self.cache[key]
        return None
    
    def _set_cache(self, key: str, value: Any):
        """Set item in cache"""
        self.cache[key] = (value, datetime.utcnow().timestamp())
    
    def _clear_user_cache(self, email: str, user_id: str = None):
        """Clear user cache entries"""
        keys_to_remove = []
        for key in self.cache:
            if f"user_email:{email}" in key or (user_id and f"user_id:{user_id}" in key):
                keys_to_remove.append(key)
        
        for key in keys_to_remove:
            del self.cache[key]
    
    def _clear_user_cache_by_id(self, user_id: str):
        """Clear user cache by ID"""
        keys_to_remove = []
        for key in self.cache:
            if f"user_id:{user_id}" in key:
                keys_to_remove.append(key)
        
        for key in keys_to_remove:
            del self.cache[key]

# Global service instance
modern_user_service = ModernUserService()
