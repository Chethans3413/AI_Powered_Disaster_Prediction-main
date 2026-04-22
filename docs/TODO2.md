# 🚀 Admin User Page Settings - Implementation Plan

**Project:** Admin Safety Center & User Page Management System  
**Start Date:** November 10, 2025  
**Estimated Duration:** 6-9 days  
**Status:** 🟡 In Progress

---

## Overview

This plan implements comprehensive admin controls for managing safety content, camps, emergency contacts, map configuration, and feature toggles with draft/publish workflow, preview functionality, and demo fallback support.

---

## 📋 Phase 0 — Preparation (0.5–1 day)

**Status:** 🔵 STARTING NOW

### Tasks
- [ ] 1. Create a branch: `feature/admin-userpage-settings`
- [ ] 2. Review existing repo structure and AdminContext to confirm token retrieval and admin auth dependency
- [ ] 3. Add lightweight task list in repo root (TODO.md) mapping features to files
- [ ] 4. Install minimal dependencies:
  - [ ] Backend: `bleach` (SQLAlchemy already present), `alembic` (optional)
  - [ ] Frontend: `react-quill` or `@uiw/react-md-editor`, `react-beautiful-dnd`, `react-leaflet`
- [ ] 5. Define schemas and DB tables on paper:
  - [ ] `safety_contents` table schema
  - [ ] `safety_camps` table schema
  - [ ] `emergency_contacts` table schema
  - [ ] `admin_settings` table schema
  - [ ] `audit_logs` table schema

### Files to Review
- `frontend/src/contexts/AdminContext.tsx` - Admin authentication
- `backend/app/api/admin_routes.py` - Existing admin endpoints
- `backend/app/database/` - Database configuration

### Deliverables
- ✅ Feature branch created
- ✅ Dependencies installed
- ✅ Database schemas defined
- ✅ Task mapping document

---

## 📋 Phase 1 — Backend Core: Models, Migrations, Basic Endpoints (1–2 days)

**Status:** ⏳ Pending  
**Goal:** Create DB models, migration, and CRUD endpoints skeleton with auth protection.

### Tasks
- [ ] 1. Add SQLAlchemy models:
  - [ ] `SafetyContent` model (`backend/app/models/safety_content.py`)
  - [ ] `SafetyCamp` model (`backend/app/models/safety_camp.py`)
  - [ ] `EmergencyContact` model (`backend/app/models/emergency_contact.py`)
  - [ ] `AdminSetting` model (`backend/app/models/admin_setting.py`)
  - [ ] `AuditLog` model (`backend/app/models/audit_log.py`)

- [ ] 2. Add migration SQL or alembic migration script
  - [ ] Create tables and indices
  - [ ] Add foreign key constraints
  - [ ] Add default admin_settings records

- [ ] 3. Implement server-side utilities:
  - [ ] `sanitize_html(content: str)` using bleach with allowlist
  - [ ] `write_audit_log(admin_username, action, entity_type, entity_id, diff)`
  - [ ] Validation helpers:
    - [ ] `validate_coordinates(lat, lon)`
    - [ ] `validate_phone(phone_number)`
    - [ ] `validate_capacity(capacity)`
    - [ ] `validate_refresh_interval(interval)`

- [ ] 4. Create new routes file: `backend/app/api/admin_settings_routes.py`
  - [ ] Safety content endpoints:
    - [ ] `GET /api/v1/admin/safety-content` - List all content
    - [ ] `POST /api/v1/admin/safety-content` - Create content
    - [ ] `PUT /api/v1/admin/safety-content/{id}` - Update content
    - [ ] `DELETE /api/v1/admin/safety-content/{id}` - Delete content
  - [ ] Safety camps endpoints:
    - [ ] `GET /api/v1/admin/safety-camps` - List camps
    - [ ] `POST /api/v1/admin/safety-camps` - Create camp
    - [ ] `PUT /api/v1/admin/safety-camps/{id}` - Update camp
    - [ ] `DELETE /api/v1/admin/safety-camps/{id}` - Delete camp
  - [ ] Emergency contacts endpoints:
    - [ ] `GET /api/v1/admin/emergency-contacts` - List contacts
    - [ ] `POST /api/v1/admin/emergency-contacts` - Create contact
    - [ ] `PUT /api/v1/admin/emergency-contacts/{id}` - Update contact
    - [ ] `DELETE /api/v1/admin/emergency-contacts/{id}` - Delete contact
    - [ ] `POST /api/v1/admin/emergency-contacts/reorder` - Reorder priority
  - [ ] Map config endpoints:
    - [ ] `GET /api/v1/admin/map-config` - Get map settings
    - [ ] `PUT /api/v1/admin/map-config` - Update map settings
  - [ ] Feature toggles endpoints:
    - [ ] `GET /api/v1/admin/feature-toggles` - Get feature flags
    - [ ] `PUT /api/v1/admin/feature-toggles` - Update feature flags
  - [ ] Public endpoint:
    - [ ] `GET /api/v1/safety-content?key=...` - Public content (published only, unless preview token)

- [ ] 5. Integrate admin auth dependency (reuse existing admin auth) on each route

- [ ] 6. Add minimal unit tests (`tests/test_admin_settings.py`):
  - [ ] Auth enforcement (401 when no token)
  - [ ] Create/read safety-content with sanitization and size limit
  - [ ] Create safety-camp with coordinate validation
  - [ ] Emergency contact phone validation
  - [ ] Map config range validation

- [ ] 7. Run migrations locally and verify tables exist

### Files to Create/Modify
```
backend/
├── app/
│   ├── models/
│   │   ├── safety_content.py          # NEW
│   │   ├── safety_camp.py             # NEW
│   │   ├── emergency_contact.py       # NEW
│   │   ├── admin_setting.py           # NEW
│   │   └── audit_log.py               # NEW
│   ├── api/
│   │   └── admin_settings_routes.py   # NEW
│   └── utils/
│       ├── sanitization.py            # NEW
│       ├── audit.py                   # NEW
│       └── validation.py              # NEW
├── alembic/
│   └── versions/
│       └── xxx_add_admin_settings.py  # NEW
└── tests/
    └── test_admin_settings.py         # NEW
```

### Deliverables
- SQLAlchemy model files and migration SQL
- `admin_settings_routes.py` with endpoint stubs passing auth and basic I/O
- Sanitize and audit utilities
- CI test run passes for new tests

---

## 📋 Phase 2 — Backend Behavior Completion and Audit (1 day)

**Status:** ⏳ Pending  
**Goal:** Complete logic: validation, sanitization, audit logging, preview token behavior.

### Tasks
- [ ] 1. Implement full request validation and response payloads:
  - [ ] Size limits (content_html < 1MB, title < 500 chars)
  - [ ] Field constraints (required fields, format validation)
  - [ ] Coordinate bounds checking (-90 to 90, -180 to 180)
  - [ ] Capacity > 0 validation

- [ ] 2. Implement server-side sanitization:
  - [ ] Store sanitized_html after bleach processing
  - [ ] Store raw_hash (optional, for change detection)
  - [ ] Allowlist tags: p, br, strong, em, ul, ol, li, a, h1-h6

- [ ] 3. Implement audit log writing:
  - [ ] Write audit entry for every POST/PUT/DELETE
  - [ ] Include JSON diff of changes
  - [ ] Store admin_username, timestamp, entity info

- [ ] 4. Implement public GET `/api/v1/safety-content?key=...`:
  - [ ] Return only published content by default
  - [ ] Accept `preview_admin_token` query param
  - [ ] Validate preview token server-side
  - [ ] Return draft content if valid preview token

- [ ] 5. Add admin_settings storage:
  - [ ] Map-config CRUD (disaster layers, colorScale, refreshInterval)
  - [ ] Feature-toggles CRUD (predictions, map, safetyCenter, emergency, autoRefresh)

- [ ] 6. Add server-side SSE endpoint or last-updated timestamp:
  - [ ] `GET /api/v1/admin/updates` - SSE stream (optional)
  - [ ] OR: Include `last_updated` timestamp in admin_settings

- [ ] 7. Expand pytest coverage:
  - [ ] Feature toggles and map-config validations
  - [ ] Audit log presence verification
  - [ ] Preview token validation
  - [ ] Draft vs published content filtering

### Files to Modify
```
backend/
├── app/
│   ├── api/
│   │   └── admin_settings_routes.py   # MODIFY
│   ├── utils/
│   │   ├── sanitization.py            # MODIFY
│   │   ├── audit.py                   # MODIFY
│   │   └── validation.py              # MODIFY
│   └── security/
│       └── tokens.py                  # NEW - preview token generation
└── tests/
    └── test_admin_settings.py         # MODIFY
```

### Deliverables
- Complete backend logic and tests
- Migration finalized and verified
- Audit logging functional
- Preview token system working

---

## 📋 Phase 3 — Frontend API Helper + Demo Fallback (0.5–1 day)

**Status:** ⏳ Pending  
**Goal:** Centralize admin API calls and demo fallback behavior for offline/demo-mode saving.

### Tasks
- [ ] 1. Create `frontend/src/api/adminApi.ts`:
  - [ ] `getSafetyContent()` - List all content
  - [ ] `saveSafetyContent(data)` - Create/update content
  - [ ] `deleteSafetyContent(id)` - Delete content
  - [ ] `listCamps()` - List all camps
  - [ ] `upsertCamp(data)` - Create/update camp
  - [ ] `deleteCamp(id)` - Delete camp
  - [ ] `listContacts()` - List all contacts
  - [ ] `upsertContact(data)` - Create/update contact
  - [ ] `deleteContact(id)` - Delete contact
  - [ ] `reorderContacts(order)` - Update priority
  - [ ] `getMapConfig()` - Get map settings
  - [ ] `setMapConfig(config)` - Update map settings
  - [ ] `getFeatureToggles()` - Get feature flags
  - [ ] `setFeatureToggles(toggles)` - Update feature flags
  - [ ] Attach Authorization header using AdminContext token
  - [ ] Implement demo fallback:
    - [ ] On network error or 5xx, return localStorage-backed mock
    - [ ] Persist changes locally
    - [ ] Expose flag in response: `{ demoMode: true }`

- [ ] 2. Create `frontend/src/hooks/useAdminApi.ts`:
  - [ ] Wrap adminApi with AdminContext
  - [ ] Provide toast/alert helpers for demo-mode messages
  - [ ] Handle loading states
  - [ ] Handle error states

- [ ] 3. Add client-side sanitizeHtml utility:
  - [ ] `frontend/src/utils/sanitize.ts`
  - [ ] Safe preview rendering (DOMPurify or similar)

- [ ] 4. Unit tests for adminApi:
  - [ ] Mock fetch failures
  - [ ] Ensure localStorage fallback used
  - [ ] Verify demo mode flag set correctly

### Files to Create
```
frontend/src/
├── api/
│   └── adminApi.ts                    # NEW
├── hooks/
│   └── useAdminApi.ts                 # NEW
├── utils/
│   └── sanitize.ts                    # NEW
└── __tests__/
    └── adminApi.test.ts               # NEW
```

### Deliverables
- `adminApi.ts` with all endpoints
- `useAdminApi.ts` hook
- Unit tests for fallback behavior
- Demo mode fully functional

---

## 📋 Phase 4 — Frontend Components (2–3 days)

**Status:** ⏳ Pending  
**Goal:** Build and integrate the five admin panels into AdminDashboard with UX features.

### Component 1: SafetyContentEditor.tsx (1 day)
- [ ] Rich text editor integration (react-quill or MD editor)
- [ ] Form fields:
  - [ ] Title input
  - [ ] Key input (unique identifier)
  - [ ] Content editor
  - [ ] Published toggle
- [ ] Buttons:
  - [ ] Save Draft
  - [ ] Publish
  - [ ] Preview as User (opens `/safety-dashboard?preview_admin_token=...`)
- [ ] Uses `adminApi.saveSafetyContent()`
- [ ] Handles demo fallback
- [ ] Client-side validation and size check before send
- [ ] Unit tests:
  - [ ] Form validation
  - [ ] Publish/draft calls
  - [ ] Demo fallback behavior
  - [ ] Preview button opens with query param

### Component 2: SafetyCampsManager.tsx (0.5–1 day)
- [ ] Table of camps with columns:
  - [ ] Name, Location (lat/lon), Contact, Capacity, Status
  - [ ] Edit/Delete actions
- [ ] Add/Edit modal:
  - [ ] Map picker (react-leaflet) for coordinates
  - [ ] Form fields (name, coords, contact, capacity, status)
  - [ ] Validation
- [ ] Calls `adminApi` endpoints
- [ ] Demo fallback support
- [ ] Tests:
  - [ ] Create camp
  - [ ] Update camp
  - [ ] Validation (coords, capacity)

### Component 3: EmergencyContactsManager.tsx (0.5–1 day)
- [ ] Draggable list (react-beautiful-dnd) to change priority
- [ ] Contact cards with:
  - [ ] Name, Phone, Type, Priority
  - [ ] Edit/Delete buttons
- [ ] Add/Edit form
- [ ] Calls `reorderContacts` endpoint to persist priority
- [ ] Tests:
  - [ ] Reorder persists
  - [ ] Validation for phone format

### Component 4: MapConfigPanel.tsx (0.5 day)
- [ ] Toggles for disaster layers:
  - [ ] Flood, Earthquake, Fire, Hurricane
- [ ] ColorScale select (dropdown)
- [ ] RefreshInterval slider (30s - 300s)
- [ ] Save button calls `setMapConfig()`
- [ ] Shows "Saved locally (demo mode)" if backend unreachable
- [ ] Tests:
  - [ ] Validation of refreshInterval range

### Component 5: FeatureTogglesPanel.tsx (0.5 day)
- [ ] Switches for:
  - [ ] Predictions Enabled
  - [ ] Map Enabled
  - [ ] Safety Center Enabled
  - [ ] Emergency Enabled
  - [ ] Auto Refresh Enabled
- [ ] Save toggles to backend
- [ ] Tests:
  - [ ] Toggling updates backend or local demo state

### Integration
- [ ] Import and place components in `AdminDashboard.tsx` after `AITrainingPanel`
- [ ] Ensure AdminRoute protection already in place
- [ ] AdminContext used to get token
- [ ] Add visual indicator on AdminDashboard panels when in demo-mode (banner or chip)

### Files to Create
```
frontend/src/
├── components/
│   ├── admin/
│   │   ├── SafetyContentEditor.tsx      # NEW
│   │   ├── SafetyCampsManager.tsx       # NEW
│   │   ├── EmergencyContactsManager.tsx # NEW
│   │   ├── MapConfigPanel.tsx           # NEW
│   │   └── FeatureTogglesPanel.tsx      # NEW
├── pages/
│   └── AdminDashboard.tsx               # MODIFY
└── __tests__/
    └── components/
        └── admin/                       # NEW (test files)
```

### Deliverables
- All five components with tests
- AdminDashboard updated with imports and layout
- Demo mode indicator visible

---

## 📋 Phase 5 — Integration, Preview, and UX Polish (0.5–1 day)

**Status:** ⏳ Pending  
**Goal:** Make preview flow work and polish UX.

### Tasks
- [ ] 1. Implement Preview flow:
  - [ ] SafetyContentEditor preview opens `/safety-dashboard?preview_admin_token=SIGNED_TOKEN`
  - [ ] Backend accepts preview token if it validates admin token (short-lived)
  - [ ] Backend serves draft content only for preview requests
  - [ ] For demo-mode preview:
    - [ ] Open user page with special localStorage flag
    - [ ] Load local draft content

- [ ] 2. Add alerts/notifications:
  - [ ] Backend unreachable notification
  - [ ] Changes saved locally notification
  - [ ] Publish success notification
  - [ ] Error notifications

- [ ] 3. Add confirmation dialogs:
  - [ ] Delete confirmation
  - [ ] Publish confirmation
  - [ ] Discard changes confirmation

- [ ] 4. Accessibility check:
  - [ ] Labels for all form inputs
  - [ ] Keyboard navigation support
  - [ ] ARIA attributes for screen readers

- [ ] 5. Ensure responsive layout:
  - [ ] Mobile-friendly forms
  - [ ] Collapsible sections
  - [ ] Touch-friendly controls

### Files to Modify
```
frontend/src/
├── components/
│   └── admin/
│       └── SafetyContentEditor.tsx      # MODIFY - preview flow
├── pages/
│   └── SafetyDashboard.tsx              # MODIFY - preview token handling
└── utils/
    └── notifications.ts                 # NEW - toast/alert helpers
```

### Deliverables
- Working preview path
- UX alerts and confirmations
- Accessible and responsive UI

---

## 📋 Phase 6 — Testing, E2E, and QA (1 day)

**Status:** ⏳ Pending  
**Goal:** Verify behavior end-to-end and run automated tests.

### Tasks
- [ ] 1. Expand unit tests and run full test suite:
  - [ ] Backend: All endpoints, validation, sanitization, audit
  - [ ] Frontend: All components, API calls, demo fallback

- [ ] 2. Add E2E tests (optional - Playwright/Cypress):
  - [ ] Scenario: Admin login → Create Safety Content draft → Preview → Publish
  - [ ] Verify user Safety Center shows published content
  - [ ] Test demo fallback when backend down

- [ ] 3. Manual test checklist:
  - [ ] CRUD operations for all entities
  - [ ] Demo fallback behavior
  - [ ] Preview functionality
  - [ ] Map config effect on user map
  - [ ] Feature toggle effect on user pages
  - [ ] Audit log generation
  - [ ] Security (auth, validation, sanitization)

- [ ] 4. Update `TESTING.md` with manual checklist

- [ ] 5. Fix issues found in tests

### Files to Create/Modify
```
tests/
├── e2e/
│   └── admin_settings.spec.ts         # NEW (optional)
├── test_admin_settings.py             # MODIFY
└── frontend/
    └── __tests__/                     # MODIFY (all test files)

TESTING.md                              # MODIFY
```

### Deliverables
- Passing CI tests
- E2E test suite (optional)
- `TESTING.md` updated with manual checklist
- All bugs fixed

---

## 📋 Phase 7 — Deployment and Rollout Plan (0.5 day)

**Status:** ⏳ Pending  
**Goal:** Deploy to staging, verify, then release to production.

### Tasks
- [ ] 1. Merge feature branch to staging:
  - [ ] Code review completed
  - [ ] All tests passing
  - [ ] Documentation updated

- [ ] 2. Run DB migrations on staging:
  - [ ] Backup staging database
  - [ ] Run alembic upgrade head
  - [ ] Verify tables created

- [ ] 3. Deploy backend and frontend to staging:
  - [ ] Deploy backend API
  - [ ] Deploy frontend build
  - [ ] Verify deployment health

- [ ] 4. Smoke tests:
  - [ ] Admin login works
  - [ ] Create safety content (draft and publish)
  - [ ] Verify on user Safety Center
  - [ ] Test demo fallback (simulate backend down)
  - [ ] Test all CRUD operations
  - [ ] Verify audit logs written

- [ ] 5. Schedule production deploy:
  - [ ] Create deployment ticket
  - [ ] Notify team of maintenance window
  - [ ] Backup production database

- [ ] 6. Migrate production DB:
  - [ ] Run alembic upgrade head on production
  - [ ] Verify migration success

- [ ] 7. Deploy to production:
  - [ ] Deploy backend
  - [ ] Deploy frontend
  - [ ] Run smoke tests

- [ ] 8. Post-deploy checks:
  - [ ] Monitor audit logs
  - [ ] Monitor server errors
  - [ ] Check admin dashboard loads
  - [ ] Verify user pages work

### Rollback Plan
- [ ] If critical bug found:
  - [ ] Revert frontend deployment
  - [ ] Roll back DB migration (if destructive)
  - [ ] OR: Disable admin routes via feature toggle in admin_settings

### Files to Create/Modify
```
.github/
└── workflows/
    └── deploy-admin-settings.yml      # NEW (CI/CD)

docs/
├── DEPLOYMENT.md                       # NEW
└── ROLLBACK.md                         # NEW
```

### Deliverables
- Successful staging deployment
- Successful production deployment
- Monitoring in place
- Rollback plan documented

---

## 🎯 Prioritization and Timeboxing (Total: 6–9 days)

### Quick Wins (First 2 days)
- ✅ Backend models + migration
- ✅ adminApi.ts
- ✅ AITrainingPanel integration
- ✅ SafetyContentEditor component

### Mid Priority (Next 2–3 days)
- ✅ SafetyCampsManager
- ✅ EmergencyContactsManager
- ✅ MapConfigPanel
- ✅ FeatureTogglesPanel

### Final Polish (Last 1–2 days)
- ✅ Preview functionality
- ✅ Demo fallback polish
- ✅ Tests
- ✅ Deployment

---

## 📊 Progress Tracking

### Overall Progress: 0% Complete

#### Phase Status
- 🔵 Phase 0: Starting Now (0%)
- ⏳ Phase 1: Not Started
- ⏳ Phase 2: Not Started
- ⏳ Phase 3: Not Started
- ⏳ Phase 4: Not Started
- ⏳ Phase 5: Not Started
- ⏳ Phase 6: Not Started
- ⏳ Phase 7: Not Started

#### Legend
- 🔵 In Progress
- ✅ Complete
- ⏳ Not Started
- 🔴 Blocked
- ⚠️ Issues Found

---

## 🚧 Current Work

**Active Phase:** Phase 0 - Preparation  
**Current Task:** Setting up project structure and dependencies  
**Next Steps:**
1. Create feature branch
2. Review AdminContext implementation
3. Install dependencies
4. Define database schemas

---

## 📝 Notes & Decisions

### Architecture Decisions
- **Rich Text Editor:** Using react-quill for WYSIWYG editing
- **Map Picker:** Using react-leaflet for coordinate selection
- **Drag & Drop:** Using react-beautiful-dnd for priority reordering
- **Sanitization:** Using bleach library with HTML allowlist
- **Demo Mode:** localStorage fallback when backend unavailable
- **Audit Logging:** JSON diff stored for all changes

### Dependencies to Install
```json
// Backend (requirements.txt)
bleach==6.1.0
alembic==1.13.0  // optional if not using migrations

// Frontend (package.json)
"react-quill": "^2.0.0",
"react-beautiful-dnd": "^13.1.1",
"react-leaflet": "^4.2.1",
"leaflet": "^1.9.4",
"dompurify": "^3.0.6"
```

---

## 🐛 Known Issues

(To be filled as issues are discovered)

---

## ✅ Completed Tasks

(To be filled as tasks are completed)

---

**Last Updated:** November 10, 2025  
**Updated By:** Development Team
