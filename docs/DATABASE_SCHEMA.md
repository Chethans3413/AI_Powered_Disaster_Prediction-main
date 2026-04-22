# Database Schema - Admin Safety Center Management

**Version**: 1.0  
**Date**: 2025  
**Purpose**: Define SQLAlchemy models for admin safety center features

---

## 📋 Table of Contents

1. [Overview](#overview)
2. [Table Definitions](#table-definitions)
   - [safety_contents](#1-safety_contents)
   - [safety_camps](#2-safety_camps)
   - [emergency_contacts](#3-emergency_contacts)
   - [admin_settings](#4-admin_settings)
   - [audit_logs](#5-audit_logs)
3. [Relationships](#relationships)
4. [Indexes](#indexes)
5. [Constraints & Validation](#constraints--validation)
6. [Migration Strategy](#migration-strategy)

---

## Overview

This schema supports the Admin Safety Center Management system with 5 new tables:

- **safety_contents**: CMS for safety tips (draft/publish workflow)
- **safety_camps**: Relief camp locations and metadata
- **emergency_contacts**: Emergency phone numbers (draggable priority)
- **admin_settings**: Key-value config store (feature toggles, map bounds)
- **audit_logs**: Activity tracking for all admin actions

**Key Features**:
- Draft/Publish workflow with sanitized HTML
- Soft deletes where appropriate
- Audit trail for compliance
- JSON fields for flexible metadata
- Timezone-aware timestamps (UTC)

---

## Table Definitions

### 1. `safety_contents`

**Purpose**: Store safety tips/guidelines with draft/publish workflow and HTML sanitization.

```python
# SQLAlchemy Model Definition

from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, Index
from sqlalchemy.sql import func
from app.database.base import Base

class SafetyContent(Base):
    __tablename__ = "safety_contents"
    
    # Primary Key
    id = Column(Integer, primary_key=True, index=True)
    
    # Unique Identifier for Content
    key = Column(String(100), unique=True, nullable=False, index=True)
    # Examples: "before_earthquake", "during_flood", "after_fire"
    
    # Content Metadata
    title = Column(String(255), nullable=False)
    # Example: "What to Do Before an Earthquake"
    
    # Raw & Sanitized HTML
    content_html = Column(Text, nullable=False)
    # Raw HTML from WYSIWYG editor (react-quill)
    
    sanitized_html = Column(Text, nullable=False)
    # Bleach-sanitized version for rendering (XSS protection)
    
    # Workflow State
    is_published = Column(Boolean, default=False, nullable=False, index=True)
    # False = Draft, True = Published (visible to users)
    
    # Audit Trail
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    
    # Optional: Soft Delete
    deleted_at = Column(DateTime(timezone=True), nullable=True)
```

**Field Specifications**:

| Field | Type | Length | Nullable | Default | Constraints |
|-------|------|--------|----------|---------|-------------|
| `id` | INTEGER | - | NO | AUTO_INCREMENT | PRIMARY KEY |
| `key` | VARCHAR | 100 | NO | - | UNIQUE, INDEX |
| `title` | VARCHAR | 255 | NO | - | - |
| `content_html` | TEXT | 65535 | NO | - | - |
| `sanitized_html` | TEXT | 65535 | NO | - | - |
| `is_published` | BOOLEAN | - | NO | FALSE | INDEX |
| `created_at` | TIMESTAMP | - | NO | NOW() | - |
| `updated_at` | TIMESTAMP | - | NO | NOW() | ON UPDATE NOW() |
| `deleted_at` | TIMESTAMP | - | YES | NULL | - |

**Indexes**:
- PRIMARY: `id`
- UNIQUE: `key`
- INDEX: `is_published` (filter published content)
- INDEX: `key` (fast lookup by semantic key)

**Validation Rules**:
- `key`: Must match `^[a-z0-9_]+$` (lowercase, numbers, underscores only)
- `title`: Length 5-255 characters
- `content_html`: Length 10-50000 characters
- `sanitized_html`: Generated server-side (not user input)

---

### 2. `safety_camps`

**Purpose**: Store relief camp locations with contact info and capacity tracking.

```python
from sqlalchemy import Column, Integer, String, Float, DateTime, Enum
from sqlalchemy.sql import func
from app.database.base import Base
import enum

class CampStatus(str, enum.Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    FULL = "full"
    CLOSED = "closed"

class SafetyCamp(Base):
    __tablename__ = "safety_camps"
    
    # Primary Key
    id = Column(Integer, primary_key=True, index=True)
    
    # Camp Metadata
    name = Column(String(255), nullable=False)
    # Example: "Central Relief Camp - Downtown"
    
    # Location (for map display)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    # Precision: 6 decimal places (~0.1m accuracy)
    
    # Contact & Capacity
    contact_phone = Column(String(20), nullable=True)
    # Format: "+1234567890" or "123-456-7890"
    
    capacity = Column(Integer, nullable=False, default=100)
    # Maximum people the camp can accommodate
    
    current_occupancy = Column(Integer, nullable=False, default=0)
    # Current number of people (for availability tracking)
    
    # Status
    status = Column(Enum(CampStatus), default=CampStatus.ACTIVE, nullable=False, index=True)
    
    # Additional Info
    address = Column(String(500), nullable=True)
    facilities = Column(Text, nullable=True)
    # JSON string: ["medical", "food", "shelter", "water"]
    
    # Audit Trail
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    deleted_at = Column(DateTime(timezone=True), nullable=True)
```

**Field Specifications**:

| Field | Type | Length | Nullable | Default | Constraints |
|-------|------|--------|----------|---------|-------------|
| `id` | INTEGER | - | NO | AUTO_INCREMENT | PRIMARY KEY |
| `name` | VARCHAR | 255 | NO | - | - |
| `latitude` | FLOAT | - | NO | - | RANGE: -90 to 90 |
| `longitude` | FLOAT | - | NO | - | RANGE: -180 to 180 |
| `contact_phone` | VARCHAR | 20 | YES | NULL | - |
| `capacity` | INTEGER | - | NO | 100 | MIN: 1 |
| `current_occupancy` | INTEGER | - | NO | 0 | MIN: 0 |
| `status` | ENUM | - | NO | 'active' | ['active', 'inactive', 'full', 'closed'] |
| `address` | VARCHAR | 500 | YES | NULL | - |
| `facilities` | TEXT | 65535 | YES | NULL | JSON array |
| `created_at` | TIMESTAMP | - | NO | NOW() | - |
| `updated_at` | TIMESTAMP | - | NO | NOW() | ON UPDATE NOW() |
| `deleted_at` | TIMESTAMP | - | YES | NULL | - |

**Indexes**:
- PRIMARY: `id`
- INDEX: `status` (filter by camp status)
- SPATIAL: `(latitude, longitude)` (geo queries - optional)

**Validation Rules**:
- `latitude`: -90.0 to 90.0
- `longitude`: -180.0 to 180.0
- `contact_phone`: Regex `^\+?[0-9\s\-\(\)]+$`
- `capacity`: Minimum 1, maximum 100,000
- `current_occupancy`: Must be <= capacity
- `facilities`: Valid JSON array if provided

---

### 3. `emergency_contacts`

**Purpose**: Store emergency phone numbers with draggable priority ordering.

```python
from sqlalchemy import Column, Integer, String, DateTime, Enum
from sqlalchemy.sql import func
from app.database.base import Base
import enum

class ContactType(str, enum.Enum):
    AMBULANCE = "ambulance"
    FIRE = "fire"
    POLICE = "police"
    DISASTER = "disaster"
    HOSPITAL = "hospital"
    OTHER = "other"

class EmergencyContact(Base):
    __tablename__ = "emergency_contacts"
    
    # Primary Key
    id = Column(Integer, primary_key=True, index=True)
    
    # Contact Info
    name = Column(String(255), nullable=False)
    # Example: "National Emergency Hotline"
    
    phone = Column(String(20), nullable=False)
    # Format: "+1234567890" or "123-456-7890"
    
    # Classification
    type = Column(Enum(ContactType), nullable=False, index=True)
    
    # Display Priority (for drag & drop)
    priority = Column(Integer, nullable=False, default=999)
    # Lower number = higher priority (displayed first)
    # Example: 1, 2, 3, ... (user can reorder)
    
    # Additional Info
    description = Column(String(500), nullable=True)
    # Example: "24/7 emergency response for natural disasters"
    
    is_active = Column(Boolean, default=True, nullable=False, index=True)
    # Show/hide contact without deleting
    
    # Audit Trail
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
```

**Field Specifications**:

| Field | Type | Length | Nullable | Default | Constraints |
|-------|------|--------|----------|---------|-------------|
| `id` | INTEGER | - | NO | AUTO_INCREMENT | PRIMARY KEY |
| `name` | VARCHAR | 255 | NO | - | - |
| `phone` | VARCHAR | 20 | NO | - | - |
| `type` | ENUM | - | NO | - | ['ambulance', 'fire', 'police', 'disaster', 'hospital', 'other'] |
| `priority` | INTEGER | - | NO | 999 | MIN: 1 |
| `description` | VARCHAR | 500 | YES | NULL | - |
| `is_active` | BOOLEAN | - | NO | TRUE | - |
| `created_at` | TIMESTAMP | - | NO | NOW() | - |
| `updated_at` | TIMESTAMP | - | NO | NOW() | ON UPDATE NOW() |

**Indexes**:
- PRIMARY: `id`
- INDEX: `type` (filter by contact type)
- INDEX: `priority` (sort for display)
- INDEX: `is_active` (filter active contacts)
- UNIQUE: `(phone, type)` (prevent duplicate contacts)

**Validation Rules**:
- `name`: Length 3-255 characters
- `phone`: Regex `^\+?[0-9\s\-\(\)]+$`
- `priority`: Minimum 1, maximum 9999
- `description`: Max 500 characters

---

### 4. `admin_settings`

**Purpose**: Key-value store for admin configuration (feature toggles, map bounds, etc.).

```python
from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.sql import func
from app.database.base import Base

class AdminSetting(Base):
    __tablename__ = "admin_settings"
    
    # Primary Key
    id = Column(Integer, primary_key=True, index=True)
    
    # Setting Key (semantic identifier)
    key = Column(String(100), unique=True, nullable=False, index=True)
    # Examples: "feature_ai_training", "map_default_lat", "map_default_lng"
    
    # Setting Value (JSON-encoded)
    value = Column(Text, nullable=False)
    # Store as JSON string for flexibility
    # Examples: "true", "12.34", '{"min": 10, "max": 100}'
    
    # Description (for admin UI)
    description = Column(String(500), nullable=True)
    # Example: "Enable AI training feature in admin dashboard"
    
    # Audit Trail
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
```

**Field Specifications**:

| Field | Type | Length | Nullable | Default | Constraints |
|-------|------|--------|----------|---------|-------------|
| `id` | INTEGER | - | NO | AUTO_INCREMENT | PRIMARY KEY |
| `key` | VARCHAR | 100 | NO | - | UNIQUE, INDEX |
| `value` | TEXT | 65535 | NO | - | JSON string |
| `description` | VARCHAR | 500 | YES | NULL | - |
| `updated_at` | TIMESTAMP | - | NO | NOW() | ON UPDATE NOW() |

**Indexes**:
- PRIMARY: `id`
- UNIQUE: `key`

**Validation Rules**:
- `key`: Must match `^[a-z0-9_\.]+$` (lowercase, numbers, underscores, dots)
- `value`: Must be valid JSON (validated server-side)
- `description`: Max 500 characters

**Predefined Settings** (seed data):

```json
{
  "feature_ai_training": "true",
  "feature_safety_center": "true",
  "map_default_lat": "28.6139",
  "map_default_lng": "77.2090",
  "map_default_zoom": "10",
  "map_bounds_ne_lat": "30.0",
  "map_bounds_ne_lng": "80.0",
  "map_bounds_sw_lat": "25.0",
  "map_bounds_sw_lng": "75.0",
  "contact_reorder_enabled": "true",
  "max_camps_per_district": "50"
}
```

---

### 5. `audit_logs`

**Purpose**: Track all admin actions for compliance and debugging.

```python
from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.sql import func
from app.database.base import Base

class AuditLog(Base):
    __tablename__ = "audit_logs"
    
    # Primary Key
    id = Column(Integer, primary_key=True, index=True)
    
    # Who (admin identifier)
    admin_username = Column(String(100), nullable=False, index=True)
    # Store username from admin token (e.g., "admin", "superuser")
    
    # What (action performed)
    action = Column(String(100), nullable=False, index=True)
    # Examples: "CREATE", "UPDATE", "DELETE", "PUBLISH", "UNPUBLISH"
    
    # Where (entity type)
    entity_type = Column(String(50), nullable=False, index=True)
    # Examples: "safety_content", "safety_camp", "emergency_contact", "admin_setting"
    
    # Which (entity ID)
    entity_id = Column(Integer, nullable=True)
    # Reference to the affected record (nullable for bulk actions)
    
    # Before/After (change details)
    diff_json = Column(Text, nullable=True)
    # JSON string showing old vs new values
    # Example: '{"title": {"old": "Old Title", "new": "New Title"}}'
    
    # When (timestamp)
    timestamp = Column(DateTime(timezone=True), server_default=func.now(), nullable=False, index=True)
    
    # Additional Context
    ip_address = Column(String(45), nullable=True)
    # IPv4 (15 chars) or IPv6 (45 chars)
    
    user_agent = Column(String(500), nullable=True)
    # Browser/client info for forensics
```

**Field Specifications**:

| Field | Type | Length | Nullable | Default | Constraints |
|-------|------|--------|----------|---------|-------------|
| `id` | INTEGER | - | NO | AUTO_INCREMENT | PRIMARY KEY |
| `admin_username` | VARCHAR | 100 | NO | - | INDEX |
| `action` | VARCHAR | 100 | NO | - | INDEX |
| `entity_type` | VARCHAR | 50 | NO | - | INDEX |
| `entity_id` | INTEGER | - | YES | NULL | - |
| `diff_json` | TEXT | 65535 | YES | NULL | JSON object |
| `timestamp` | TIMESTAMP | - | NO | NOW() | INDEX |
| `ip_address` | VARCHAR | 45 | YES | NULL | IPv4/IPv6 |
| `user_agent` | VARCHAR | 500 | YES | NULL | - |

**Indexes**:
- PRIMARY: `id`
- INDEX: `admin_username` (filter by user)
- INDEX: `action` (filter by action type)
- INDEX: `entity_type` (filter by entity)
- INDEX: `timestamp` (chronological queries)
- COMPOSITE: `(entity_type, entity_id)` (entity history)

**Validation Rules**:
- `admin_username`: Length 3-100 characters
- `action`: Uppercase, matches `^[A-Z_]+$`
- `entity_type`: Lowercase, matches `^[a-z_]+$`
- `diff_json`: Valid JSON if provided
- `ip_address`: Valid IPv4 or IPv6 format

**Example Audit Log Entry**:

```json
{
  "id": 1,
  "admin_username": "admin",
  "action": "UPDATE",
  "entity_type": "safety_content",
  "entity_id": 5,
  "diff_json": "{\"title\": {\"old\": \"Earthquake Tips\", \"new\": \"Earthquake Safety Guide\"}, \"is_published\": {\"old\": false, \"new\": true}}",
  "timestamp": "2025-01-15T10:30:45Z",
  "ip_address": "192.168.1.100",
  "user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
}
```

---

## Relationships

**Current Schema**: No foreign key relationships (denormalized for simplicity)

**Future Enhancements** (optional):
1. **audit_logs → admins**: FK to `admins.username` (if admin table exists)
2. **safety_contents → admin_users**: Created by / Updated by tracking
3. **safety_camps → districts**: FK to district table (geographic hierarchy)

**Rationale**: Keeping schema flat for Phase 1 to minimize complexity. Can add relationships in Phase 8 (future enhancements).

---

## Indexes

**Summary of All Indexes**:

### `safety_contents`
- PRIMARY KEY: `id`
- UNIQUE: `key`
- INDEX: `is_published`

### `safety_camps`
- PRIMARY KEY: `id`
- INDEX: `status`
- SPATIAL (optional): `(latitude, longitude)`

### `emergency_contacts`
- PRIMARY KEY: `id`
- INDEX: `type`
- INDEX: `priority`
- INDEX: `is_active`
- UNIQUE: `(phone, type)`

### `admin_settings`
- PRIMARY KEY: `id`
- UNIQUE: `key`

### `audit_logs`
- PRIMARY KEY: `id`
- INDEX: `admin_username`
- INDEX: `action`
- INDEX: `entity_type`
- INDEX: `timestamp`
- COMPOSITE: `(entity_type, entity_id)`

**Index Strategy**:
- Add indexes on columns used in WHERE/ORDER BY clauses
- Use UNIQUE constraints to prevent duplicates
- Composite indexes for multi-column queries (audit logs)
- Spatial indexes for geo queries (camps) - optional, can add later

---

## Constraints & Validation

### Database-Level Constraints

1. **NOT NULL**: All critical fields (id, key, title, etc.)
2. **UNIQUE**: Semantic keys, phone+type combinations
3. **CHECK** (via SQLAlchemy):
   - `safety_camps.latitude BETWEEN -90 AND 90`
   - `safety_camps.longitude BETWEEN -180 AND 180`
   - `safety_camps.current_occupancy <= capacity`
   - `emergency_contacts.priority >= 1`

### Application-Level Validation

**Pydantic Schemas** (in `app/models/schemas.py`):

```python
from pydantic import BaseModel, Field, validator
import re

class SafetyContentCreate(BaseModel):
    key: str = Field(..., min_length=3, max_length=100, regex="^[a-z0-9_]+$")
    title: str = Field(..., min_length=5, max_length=255)
    content_html: str = Field(..., min_length=10, max_length=50000)
    
    @validator('key')
    def validate_key(cls, v):
        if not re.match(r'^[a-z0-9_]+$', v):
            raise ValueError('Key must contain only lowercase letters, numbers, and underscores')
        return v

class SafetyCampCreate(BaseModel):
    name: str = Field(..., min_length=3, max_length=255)
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    contact_phone: str | None = Field(None, max_length=20)
    capacity: int = Field(..., ge=1, le=100000)
    
    @validator('contact_phone')
    def validate_phone(cls, v):
        if v and not re.match(r'^\+?[0-9\s\-\(\)]+$', v):
            raise ValueError('Invalid phone format')
        return v

class EmergencyContactCreate(BaseModel):
    name: str = Field(..., min_length=3, max_length=255)
    phone: str = Field(..., min_length=5, max_length=20)
    type: ContactType
    priority: int = Field(999, ge=1, le=9999)
    
    @validator('phone')
    def validate_phone(cls, v):
        if not re.match(r'^\+?[0-9\s\-\(\)]+$', v):
            raise ValueError('Invalid phone format')
        return v
```

---

## Migration Strategy

### Phase 1: Create Tables (Alembic Migration)

**File**: `backend/app/database/migrations/versions/xxxx_add_admin_safety_tables.py`

```python
"""Add admin safety center tables

Revision ID: xxxx
Create Date: 2025-01-15 10:00:00

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql, mysql

# revision identifiers
revision = 'xxxx'
down_revision = 'yyyy'  # Previous migration
branch_labels = None
depends_on = None

def upgrade():
    # 1. safety_contents
    op.create_table(
        'safety_contents',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('key', sa.String(100), nullable=False),
        sa.Column('title', sa.String(255), nullable=False),
        sa.Column('content_html', sa.Text(), nullable=False),
        sa.Column('sanitized_html', sa.Text(), nullable=False),
        sa.Column('is_published', sa.Boolean(), nullable=False, server_default='0'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now(), nullable=False),
        sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('key')
    )
    op.create_index('ix_safety_contents_key', 'safety_contents', ['key'])
    op.create_index('ix_safety_contents_is_published', 'safety_contents', ['is_published'])
    
    # 2. safety_camps
    op.create_table(
        'safety_camps',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('latitude', sa.Float(), nullable=False),
        sa.Column('longitude', sa.Float(), nullable=False),
        sa.Column('contact_phone', sa.String(20), nullable=True),
        sa.Column('capacity', sa.Integer(), nullable=False, server_default='100'),
        sa.Column('current_occupancy', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('status', sa.Enum('active', 'inactive', 'full', 'closed', name='campstatus'), nullable=False, server_default='active'),
        sa.Column('address', sa.String(500), nullable=True),
        sa.Column('facilities', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now(), nullable=False),
        sa.Column('deleted_at', sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.CheckConstraint('latitude >= -90 AND latitude <= 90'),
        sa.CheckConstraint('longitude >= -180 AND longitude <= 180'),
        sa.CheckConstraint('current_occupancy <= capacity')
    )
    op.create_index('ix_safety_camps_status', 'safety_camps', ['status'])
    
    # 3. emergency_contacts
    op.create_table(
        'emergency_contacts',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(255), nullable=False),
        sa.Column('phone', sa.String(20), nullable=False),
        sa.Column('type', sa.Enum('ambulance', 'fire', 'police', 'disaster', 'hospital', 'other', name='contacttype'), nullable=False),
        sa.Column('priority', sa.Integer(), nullable=False, server_default='999'),
        sa.Column('description', sa.String(500), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='1'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('phone', 'type', name='uq_phone_type')
    )
    op.create_index('ix_emergency_contacts_type', 'emergency_contacts', ['type'])
    op.create_index('ix_emergency_contacts_priority', 'emergency_contacts', ['priority'])
    op.create_index('ix_emergency_contacts_is_active', 'emergency_contacts', ['is_active'])
    
    # 4. admin_settings
    op.create_table(
        'admin_settings',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('key', sa.String(100), nullable=False),
        sa.Column('value', sa.Text(), nullable=False),
        sa.Column('description', sa.String(500), nullable=True),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now(), nullable=False),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('key')
    )
    op.create_index('ix_admin_settings_key', 'admin_settings', ['key'])
    
    # 5. audit_logs
    op.create_table(
        'audit_logs',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('admin_username', sa.String(100), nullable=False),
        sa.Column('action', sa.String(100), nullable=False),
        sa.Column('entity_type', sa.String(50), nullable=False),
        sa.Column('entity_id', sa.Integer(), nullable=True),
        sa.Column('diff_json', sa.Text(), nullable=True),
        sa.Column('timestamp', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('ip_address', sa.String(45), nullable=True),
        sa.Column('user_agent', sa.String(500), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_audit_logs_admin_username', 'audit_logs', ['admin_username'])
    op.create_index('ix_audit_logs_action', 'audit_logs', ['action'])
    op.create_index('ix_audit_logs_entity_type', 'audit_logs', ['entity_type'])
    op.create_index('ix_audit_logs_timestamp', 'audit_logs', ['timestamp'])
    op.create_index('ix_audit_logs_entity', 'audit_logs', ['entity_type', 'entity_id'])

def downgrade():
    op.drop_table('audit_logs')
    op.drop_table('admin_settings')
    op.drop_table('emergency_contacts')
    op.drop_table('safety_camps')
    op.drop_table('safety_contents')
```

### Phase 2: Seed Initial Data

**File**: `backend/app/database/migrations/versions/xxxx_seed_admin_settings.py`

```python
"""Seed initial admin settings

Revision ID: xxxx
Create Date: 2025-01-15 11:00:00

"""
from alembic import op
import sqlalchemy as sa

revision = 'xxxx'
down_revision = 'yyyy'  # Previous migration (create tables)

def upgrade():
    # Insert default admin settings
    op.execute("""
        INSERT INTO admin_settings (key, value, description) VALUES
        ('feature_ai_training', 'true', 'Enable AI training feature in admin dashboard'),
        ('feature_safety_center', 'true', 'Enable safety center management'),
        ('map_default_lat', '28.6139', 'Default map latitude (Delhi)'),
        ('map_default_lng', '77.2090', 'Default map longitude (Delhi)'),
        ('map_default_zoom', '10', 'Default map zoom level'),
        ('map_bounds_ne_lat', '30.0', 'Northeast boundary latitude'),
        ('map_bounds_ne_lng', '80.0', 'Northeast boundary longitude'),
        ('map_bounds_sw_lat', '25.0', 'Southwest boundary latitude'),
        ('map_bounds_sw_lng', '75.0', 'Southwest boundary longitude'),
        ('contact_reorder_enabled', 'true', 'Allow drag-and-drop reordering of contacts'),
        ('max_camps_per_district', '50', 'Maximum number of camps per district');
    """)

def downgrade():
    op.execute("DELETE FROM admin_settings WHERE key IN ('feature_ai_training', 'feature_safety_center', 'map_default_lat', 'map_default_lng', 'map_default_zoom', 'map_bounds_ne_lat', 'map_bounds_ne_lng', 'map_bounds_sw_lat', 'map_bounds_sw_lng', 'contact_reorder_enabled', 'max_camps_per_district')")
```

### Phase 3: Migration Commands

```bash
# Generate migration (after creating models)
cd backend
alembic revision --autogenerate -m "Add admin safety center tables"

# Apply migration
alembic upgrade head

# Rollback if needed
alembic downgrade -1

# Check current version
alembic current

# View migration history
alembic history
```

---

## Summary Checklist

**Database Design Completed** ✅:
- [x] 5 table schemas defined with field specifications
- [x] Indexes planned for query optimization
- [x] Validation rules documented (DB + app level)
- [x] Alembic migration scripts drafted
- [x] Seed data prepared for admin_settings
- [x] Relationships documented (future enhancements)
- [x] Audit trail strategy defined

**Next Steps (Phase 1)**:
1. Create SQLAlchemy model files in `backend/app/models/`
2. Create Pydantic schemas in `backend/app/models/schemas.py`
3. Generate and run alembic migration
4. Verify tables in database
5. Write pytest fixtures for test data
6. Implement utility functions (sanitize_html, write_audit_log)

**Files to Create (Phase 1)**:
- `backend/app/models/safety_content.py`
- `backend/app/models/safety_camp.py`
- `backend/app/models/emergency_contact.py`
- `backend/app/models/admin_setting.py`
- `backend/app/models/audit_log.py`
- `backend/app/database/migrations/versions/xxxx_add_admin_safety_tables.py`
- `backend/app/database/migrations/versions/xxxx_seed_admin_settings.py`

---

**Document Version**: 1.0  
**Last Updated**: 2025-01-15  
**Status**: ✅ **READY FOR IMPLEMENTATION**
