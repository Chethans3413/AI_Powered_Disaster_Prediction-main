"""
Admin Resources API - CRUD operations for emergency resources
All data created here will be available on the user page
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
from pydantic import BaseModel, ConfigDict
from datetime import datetime

from backend.app.database.database import get_db
from backend.app.database.models import Location, Camp, Contact, SafetyContent, UserInfo, AppSettings

router = APIRouter(prefix="/api/v1/admin", tags=["Admin Resources"])

# ==================== PYDANTIC SCHEMAS ====================

class LocationCreate(BaseModel):
    id: str
    name: str
    district: str
    state: str
    latitude: float
    longitude: float

class LocationResponse(LocationCreate):
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)

class CampCreate(BaseModel):
    id: str
    location_id: str
    name: str
    address: str
    capacity: int
    current_occupancy: int
    contact_phone: str
    facilities: List[str]
    status: str

class CampResponse(CampCreate):
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)

class ContactCreate(BaseModel):
    id: str
    location_id: str
    name: str
    phone: str
    type: str
    description: str
    priority: int
    is_active: bool

class ContactResponse(ContactCreate):
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)

class SafetyContentCreate(BaseModel):
    id: str
    location_id: str
    disaster_type: str
    title: str
    content: str
    is_published: bool
    publish_at: datetime | None = None
    expires_at: datetime | None = None
    regions: List[str] = []

class SafetyContentResponse(SafetyContentCreate):
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)

class UserInfoCreate(BaseModel):
    id: str
    name: str
    email: str | None
    phone: str | None
    location: str
    latitude: float
    longitude: float
    receive_alerts: bool
    alert_types: List[str]
    is_registered: bool

class UserInfoResponse(UserInfoCreate):
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)

# ==================== SETTINGS SCHEMAS ====================

class AppSettingsPayload(BaseModel):
    settings: dict

class AppSettingsResponse(AppSettingsPayload):
    scope: str
    created_at: datetime
    updated_at: datetime
    model_config = ConfigDict(from_attributes=True)

# ==================== LOCATION ENDPOINTS ====================

@router.post("/locations", response_model=LocationResponse, status_code=status.HTTP_201_CREATED)
async def create_location(location: LocationCreate, db: AsyncSession = Depends(get_db)):
    """Create a new location"""
    db_location = Location(**location.model_dump())
    db.add(db_location)
    await db.commit()
    await db.refresh(db_location)
    return db_location

@router.get("/locations", response_model=List[LocationResponse])
async def get_locations(db: AsyncSession = Depends(get_db)):
    """Get all locations"""
    result = await db.execute(select(Location))
    return result.scalars().all()

@router.get("/locations/{location_id}", response_model=LocationResponse)
async def get_location(location_id: str, db: AsyncSession = Depends(get_db)):
    """Get specific location"""
    result = await db.execute(select(Location).where(Location.id == location_id))
    location = result.scalars().first()
    if not location:
        raise HTTPException(status_code=404, detail="Location not found")
    return location

@router.put("/locations/{location_id}", response_model=LocationResponse)
async def update_location(location_id: str, location: LocationCreate, db: AsyncSession = Depends(get_db)):
    """Update location"""
    result = await db.execute(select(Location).where(Location.id == location_id))
    db_location = result.scalars().first()
    if not db_location:
        raise HTTPException(status_code=404, detail="Location not found")
    
    for key, value in location.model_dump().items():
        setattr(db_location, key, value)
    
    db_location.updated_at = datetime.utcnow()
    await db.commit()
    await db.refresh(db_location)
    return db_location

@router.delete("/locations/{location_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_location(location_id: str, db: AsyncSession = Depends(get_db)):
    """Delete location (cascades to camps, contacts, safety content)"""
    result = await db.execute(select(Location).where(Location.id == location_id))
    db_location = result.scalars().first()
    if not db_location:
        raise HTTPException(status_code=404, detail="Location not found")
    
    db.delete(db_location)
    await db.commit()
    return None

# ==================== CAMP ENDPOINTS ====================

@router.post("/camps", response_model=CampResponse, status_code=status.HTTP_201_CREATED)
async def create_camp(camp: CampCreate, db: AsyncSession = Depends(get_db)):
    """Create a new relief camp"""
    db_camp = Camp(**camp.model_dump())
    db.add(db_camp)
    await db.commit()
    await db.refresh(db_camp)
    return db_camp

@router.get("/camps", response_model=List[CampResponse])
async def get_camps(location_id: str = None, db: AsyncSession = Depends(get_db)):
    """Get all camps, optionally filtered by location"""
    stmt = select(Camp)
    if location_id:
        stmt = stmt.where(Camp.location_id == location_id)
    result = await db.execute(stmt)
    return result.scalars().all()

@router.put("/camps/{camp_id}", response_model=CampResponse)
async def update_camp(camp_id: str, camp: CampCreate, db: AsyncSession = Depends(get_db)):
    """Update camp"""
    result = await db.execute(select(Camp).where(Camp.id == camp_id))
    db_camp = result.scalars().first()
    if not db_camp:
        raise HTTPException(status_code=404, detail="Camp not found")
    
    for key, value in camp.model_dump().items():
        setattr(db_camp, key, value)
    
    db_camp.updated_at = datetime.utcnow()
    await db.commit()
    await db.refresh(db_camp)
    return db_camp

@router.delete("/camps/{camp_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_camp(camp_id: str, db: AsyncSession = Depends(get_db)):
    """Delete camp"""
    result = await db.execute(select(Camp).where(Camp.id == camp_id))
    db_camp = result.scalars().first()
    if not db_camp:
        raise HTTPException(status_code=404, detail="Camp not found")
    
    db.delete(db_camp)
    await db.commit()
    return None

# ==================== CONTACT ENDPOINTS ====================

@router.post("/contacts", response_model=ContactResponse, status_code=status.HTTP_201_CREATED)
async def create_contact(contact: ContactCreate, db: AsyncSession = Depends(get_db)):
    """Create a new emergency contact"""
    db_contact = Contact(**contact.model_dump())
    db.add(db_contact)
    await db.commit()
    await db.refresh(db_contact)
    return db_contact

@router.get("/contacts", response_model=List[ContactResponse])
async def get_contacts(location_id: str = None, db: AsyncSession = Depends(get_db)):
    """Get all contacts, optionally filtered by location"""
    stmt = select(Contact)
    if location_id:
        stmt = stmt.where(Contact.location_id == location_id)
    result = await db.execute(stmt)
    return result.scalars().all()

@router.put("/contacts/{contact_id}", response_model=ContactResponse)
async def update_contact(contact_id: str, contact: ContactCreate, db: AsyncSession = Depends(get_db)):
    """Update contact"""
    result = await db.execute(select(Contact).where(Contact.id == contact_id))
    db_contact = result.scalars().first()
    if not db_contact:
        raise HTTPException(status_code=404, detail="Contact not found")
    
    for key, value in contact.model_dump().items():
        setattr(db_contact, key, value)
    
    db_contact.updated_at = datetime.utcnow()
    await db.commit()
    await db.refresh(db_contact)
    return db_contact

@router.delete("/contacts/{contact_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_contact(contact_id: str, db: AsyncSession = Depends(get_db)):
    """Delete contact"""
    result = await db.execute(select(Contact).where(Contact.id == contact_id))
    db_contact = result.scalars().first()
    if not db_contact:
        raise HTTPException(status_code=404, detail="Contact not found")
    
    db.delete(db_contact)
    await db.commit()
    return None

# ==================== SAFETY CONTENT ENDPOINTS ====================

@router.post("/safety-content", response_model=SafetyContentResponse, status_code=status.HTTP_201_CREATED)
async def create_safety_content(content: SafetyContentCreate, db: AsyncSession = Depends(get_db)):
    """Create new safety content"""
    db_content = SafetyContent(**content.model_dump())
    db.add(db_content)
    await db.commit()
    await db.refresh(db_content)
    return db_content

@router.get("/safety-content", response_model=List[SafetyContentResponse])
async def get_safety_content(location_id: str = None, db: AsyncSession = Depends(get_db)):
    """Get all safety content, optionally filtered by location"""
    stmt = select(SafetyContent)
    if location_id:
        stmt = stmt.where(SafetyContent.location_id == location_id)
    result = await db.execute(stmt)
    return result.scalars().all()

@router.put("/safety-content/{content_id}", response_model=SafetyContentResponse)
async def update_safety_content(content_id: str, content: SafetyContentCreate, db: AsyncSession = Depends(get_db)):
    """Update safety content"""
    result = await db.execute(select(SafetyContent).where(SafetyContent.id == content_id))
    db_content = result.scalars().first()
    if not db_content:
        raise HTTPException(status_code=404, detail="Safety content not found")
    
    for key, value in content.model_dump().items():
        setattr(db_content, key, value)
    
    db_content.updated_at = datetime.utcnow()
    await db.commit()
    await db.refresh(db_content)
    return db_content

@router.delete("/safety-content/{content_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_safety_content(content_id: str, db: AsyncSession = Depends(get_db)):
    """Delete safety content"""
    result = await db.execute(select(SafetyContent).where(SafetyContent.id == content_id))
    db_content = result.scalars().first()
    if not db_content:
        raise HTTPException(status_code=404, detail="Safety content not found")
    
    db.delete(db_content)
    await db.commit()
    return None

# ==================== APPLICATION SETTINGS ENDPOINTS ====================

@router.get("/settings/{scope}", response_model=AppSettingsResponse)
async def get_app_settings(scope: str, db: AsyncSession = Depends(get_db)):
    """Get application settings by scope (e.g., 'user_page')"""
    result = await db.execute(select(AppSettings).where(AppSettings.scope == scope))
    record = result.scalars().first()
    if not record:
        return {"scope": scope, "settings": {}, "created_at": datetime.utcnow(), "updated_at": datetime.utcnow()}
    return record

@router.put("/settings/{scope}", response_model=AppSettingsResponse)
async def upsert_app_settings(scope: str, payload: AppSettingsPayload, db: AsyncSession = Depends(get_db)):
    """Create or update application settings for a scope"""
    result = await db.execute(select(AppSettings).where(AppSettings.scope == scope))
    record = result.scalars().first()
    if not record:
        record = AppSettings(scope=scope, settings=payload.settings)
        db.add(record)
    else:
        record.settings = payload.settings
        record.updated_at = datetime.utcnow()
    await db.commit()
    await db.refresh(record)
    return record

# ==================== USER INFO ENDPOINTS ====================

@router.post("/user-info", response_model=UserInfoResponse, status_code=status.HTTP_201_CREATED)
async def create_user_info(user: UserInfoCreate, db: AsyncSession = Depends(get_db)):
    """Create new user info for alerts"""
    db_user = UserInfo(**user.model_dump())
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    return db_user

@router.get("/user-info", response_model=List[UserInfoResponse])
async def get_user_info(location: str = None, db: AsyncSession = Depends(get_db)):
    """Get all user info, optionally filtered by location"""
    stmt = select(UserInfo)
    if location:
        stmt = stmt.where(UserInfo.location == location)
    result = await db.execute(stmt)
    return result.scalars().all()

@router.put("/user-info/{user_id}", response_model=UserInfoResponse)
async def update_user_info(user_id: str, user: UserInfoCreate, db: AsyncSession = Depends(get_db)):
    """Update user info"""
    result = await db.execute(select(UserInfo).where(UserInfo.id == user_id))
    db_user = result.scalars().first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    for key, value in user.model_dump().items():
        setattr(db_user, key, value)
    
    db_user.updated_at = datetime.utcnow()
    await db.commit()
    await db.refresh(db_user)
    return db_user

@router.delete("/user-info/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user_info(user_id: str, db: AsyncSession = Depends(get_db)):
    """Delete user info"""
    result = await db.execute(select(UserInfo).where(UserInfo.id == user_id))
    db_user = result.scalars().first()
    if not db_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    db.delete(db_user)
    await db.commit()
    return None


@router.get("/system-stats")
async def get_system_stats():
    """Get system statistics for admin dashboard"""
    import psutil
    import time
    from datetime import datetime, timedelta
    
    # Get system metrics
    cpu_percent = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    
    # Calculate uptime (approximate)
    boot_time = psutil.boot_time()
    uptime_seconds = time.time() - boot_time
    uptime_hours = uptime_seconds / 3600
    
    # Mock some prediction stats (replace with real data from your prediction logs)
    total_predictions = 15234  # Could be from a predictions table
    active_alerts = 7  # Could be from an alerts table
    models_deployed = 4  # Number of trained models
    training_jobs = 3  # Active training jobs
    
    return {
        "total_predictions": total_predictions,
        "active_alerts": active_alerts,
        "models_deployed": models_deployed,
        "training_jobs": training_jobs,
        "data_quality": 87.5,
        "system_uptime": 99.8,
        "system_health": "healthy" if cpu_percent < 80 else "warning",
        "cpu_percent": cpu_percent,
        "memory_percent": memory.percent,
        "disk_percent": disk.percent,
        "uptime_hours": uptime_hours,
        "response_time_ms": 75.2,
        "timestamp": datetime.now().isoformat()
    }
