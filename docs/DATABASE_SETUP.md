# Database Setup and Integration Guide

## ✅ What Has Been Set Up

### 1. **SQLite Database** 
- Local database file: `disaster_management.db`
- Stores all admin-created data on your laptop
- No need for external database server

### 2. **Database Tables Created**
- **locations** - All locations with lat/long
- **camps** - Relief camps with capacity, facilities
- **contacts** - Emergency contacts by location
- **safety_contents** - Safety tips by disaster type
- **user_info** - Users for sending alerts
- **user_page_settings** - Admin configurations for user page

### 3. **Complete API Endpoints**
All CRUD operations (Create, Read, Update, Delete) for:
- `/api/v1/admin/locations`
- `/api/v1/admin/camps`
- `/api/v1/admin/contacts`
- `/api/v1/admin/safety-content`
- `/api/v1/admin/user-info`

## 🚀 How to Start the Backend

```bash
# Navigate to backend directory
cd "c:\Users\thrin\Desktop\Major Project\DISASTER 2.0\backend"

# Install required packages
pip install sqlalchemy

# Start the backend server
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## 📊 Database Will Be Created Automatically

When you start the backend:
1. Database file `disaster_management.db` is created automatically
2. All tables are created automatically
3. Ready to store admin data immediately

## 🔗 How Admin Data Flows to User Page

```
Admin Panel → Database → API → User Page
```

1. **Admin adds data** (via Emergency Resources Manager, User Info Management)
2. **Data saved to database** (SQLite on your laptop)
3. **User page fetches data** (via API calls)
4. **Users see admin data** (automatically updated)

## 📝 Next Steps - Frontend Integration

Update frontend to use real API instead of mock data:

### Example API Integration:

```typescript
// Instead of mock data:
const [locations, setLocations] = useState([...]);

// Use real API:
useEffect(() => {
  fetch('http://localhost:8000/api/v1/admin/locations')
    .then(res => res.json())
    .then(data => setLocations(data));
}, []);
```

## 🗄️ Database Location

```
c:\Users\thrin\Desktop\Major Project\DISASTER 2.0\backend\disaster_management.db
```

All your data is stored locally on your laptop!

## ✨ Benefits

1. ✅ All admin data persists after page refresh
2. ✅ Data automatically appears on user page
3. ✅ CSV import/export works with real database
4. ✅ No data loss
5. ✅ Everything stored locally on your laptop
