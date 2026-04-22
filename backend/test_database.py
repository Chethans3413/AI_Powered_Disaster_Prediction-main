"""
Database initialization and testing script
Run this to create the database and test all operations
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.app.database.database import init_db, SessionLocal
from backend.app.database.models import Location, Camp, Contact, SafetyContent, UserInfo

def test_database():
    """Test database operations"""
    print("="*60)
    print("🗄️  Initializing Database...")
    print("="*60)
    
    # Initialize database (create tables)
    init_db()
    
    # Create a test session
    db = SessionLocal()
    
    try:
        # Test 1: Create a location
        print("\n✅ Test 1: Creating a test location...")
        test_location = Location(
            id="test_loc_1",
            name="Test Location",
            district="Test District",
            state="Test State",
            latitude=28.6139,
            longitude=77.2090
        )
        db.add(test_location)
        db.commit()
        print("   ✓ Location created successfully!")
        
        # Test 2: Create a camp
        print("\n✅ Test 2: Creating a test camp...")
        test_camp = Camp(
            id="test_camp_1",
            location_id="test_loc_1",
            name="Test Relief Camp",
            address="123 Test Street",
            capacity=100,
            current_occupancy=50,
            contact_phone="+91-1234567890",
            facilities=["Food", "Water", "Medical"],
            status="active"
        )
        db.add(test_camp)
        db.commit()
        print("   ✓ Camp created successfully!")
        
        # Test 3: Create a contact
        print("\n✅ Test 3: Creating a test contact...")
        test_contact = Contact(
            id="test_contact_1",
            location_id="test_loc_1",
            name="Test Emergency Contact",
            phone="+91-9876543210",
            type="ambulance",
            description="24/7 ambulance service",
            priority=1,
            is_active=True
        )
        db.add(test_contact)
        db.commit()
        print("   ✓ Contact created successfully!")
        
        # Test 4: Create safety content
        print("\n✅ Test 4: Creating test safety content...")
        test_safety = SafetyContent(
            id="test_safety_1",
            location_id="test_loc_1",
            disaster_type="earthquake",
            title="Earthquake Safety Tips",
            content="Drop, Cover, and Hold On!",
            is_published=True
        )
        db.add(test_safety)
        db.commit()
        print("   ✓ Safety content created successfully!")
        
        # Test 5: Create user info
        print("\n✅ Test 5: Creating test user info...")
        test_user = UserInfo(
            id="test_user_1",
            name="Test User",
            email="test@example.com",
            phone="+91-1111111111",
            location="Test Location",
            latitude=28.6139,
            longitude=77.2090,
            receive_alerts=True,
            alert_types=["earthquake", "flood"],
            is_registered=False
        )
        db.add(test_user)
        db.commit()
        print("   ✓ User info created successfully!")
        
        # Test 6: Query data
        print("\n✅ Test 6: Querying database...")
        locations = db.query(Location).all()
        camps = db.query(Camp).all()
        contacts = db.query(Contact).all()
        safety_contents = db.query(SafetyContent).all()
        users = db.query(UserInfo).all()
        
        print(f"   ✓ Found {len(locations)} locations")
        print(f"   ✓ Found {len(camps)} camps")
        print(f"   ✓ Found {len(contacts)} contacts")
        print(f"   ✓ Found {len(safety_contents)} safety contents")
        print(f"   ✓ Found {len(users)} users")
        
        print("\n" + "="*60)
        print("✅ Database test completed successfully!")
        print("="*60)
        print(f"\n📁 Database file location:")
        print(f"   {os.path.abspath('disaster_management.db')}")
        print("\n🚀 You can now start the backend server:")
        print("   python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000")
        print("\n📚 API Documentation will be available at:")
        print("   http://localhost:8000/api/docs")
        print("="*60)
        
    except Exception as e:
        print(f"\n❌ Error during testing: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    test_database()
