"""
Simple data seeding script for initial admin data
Run this to populate the system with basic locations, contacts, and safety content
"""

import requests
import json
from datetime import datetime, timedelta

API_BASE_URL = "http://localhost:8000/api/v1"

def seed_locations():
    """Seed emergency locations"""
    locations = [
        {
            "name": "Emergency Response Center - Downtown",
            "address": "123 Main Street, Downtown",
            "latitude": 40.7128,
            "longitude": -74.0060,
            "type": "Emergency Center",
            "capacity": 500,
            "contact": "(555) 123-4567"
        },
        {
            "name": "Community Shelter - North District",
            "address": "456 Oak Avenue, North District",
            "latitude": 40.7589,
            "longitude": -73.9851,
            "type": "Shelter",
            "capacity": 300,
            "contact": "(555) 234-5678"
        },
        {
            "name": "Medical Emergency Hub",
            "address": "789 Hospital Drive",
            "latitude": 40.7489,
            "longitude": -73.9680,
            "type": "Medical Center",
            "capacity": 200,
            "contact": "(555) 345-6789"
        }
    ]
    
    print("\n📍 Seeding Locations...")
    for loc in locations:
        try:
            response = requests.post(f"{API_BASE_URL}/admin/locations", json=loc)
            if response.status_code in [200, 201]:
                print(f"   ✅ Created: {loc['name']}")
            else:
                print(f"   ⚠️  Failed: {loc['name']} - {response.text}")
        except Exception as e:
            print(f"   ❌ Error: {loc['name']} - {str(e)}")

def seed_contacts():
    """Seed emergency contacts"""
    contacts = [
        {
            "name": "Emergency Services",
            "phone": "911",
            "email": "emergency@local.gov",
            "type": "Emergency",
            "available_24_7": True,
            "description": "Life-threatening emergencies"
        },
        {
            "name": "Disaster Coordination Center",
            "phone": "(555) 123-HELP",
            "email": "disaster@local.gov",
            "type": "Coordination",
            "available_24_7": True,
            "description": "Disaster coordination and evacuation information"
        },
        {
            "name": "Red Cross Emergency",
            "phone": "1-800-RED-CROSS",
            "email": "support@redcross.org",
            "type": "Relief",
            "available_24_7": True,
            "description": "Shelter, food, and emergency aid"
        }
    ]
    
    print("\n📞 Seeding Contacts...")
    for contact in contacts:
        try:
            response = requests.post(f"{API_BASE_URL}/admin/contacts", json=contact)
            if response.status_code in [200, 201]:
                print(f"   ✅ Created: {contact['name']}")
            else:
                print(f"   ⚠️  Failed: {contact['name']} - {response.text}")
        except Exception as e:
            print(f"   ❌ Error: {contact['name']} - {str(e)}")

def seed_safety_content():
    """Seed safety content"""
    now = datetime.now()
    safety_items = [
        {
            "title": "Flood Safety Guidelines",
            "content": "## What to Do During a Flood\n\n1. Move to higher ground immediately\n2. Avoid walking or driving through flood waters\n3. Stay away from downed power lines\n4. Listen to emergency broadcasts\n5. Have emergency supplies ready",
            "category": "safety",
            "priority": "high",
            "publish_at": now.isoformat(),
            "expires_at": (now + timedelta(days=365)).isoformat(),
            "regions": ["all"],
            "disaster_type": "flood"
        },
        {
            "title": "Hurricane Preparation Checklist",
            "content": "## Hurricane Readiness\n\n- Secure outdoor objects\n- Stock emergency supplies (water, food, batteries)\n- Know your evacuation route\n- Charge all devices\n- Fill vehicles with fuel\n- Have cash on hand",
            "category": "preparedness",
            "priority": "high",
            "publish_at": now.isoformat(),
            "expires_at": (now + timedelta(days=365)).isoformat(),
            "regions": ["all"],
            "disaster_type": "hurricane"
        },
        {
            "title": "Earthquake Safety Tips",
            "content": "## During an Earthquake\n\n**Drop, Cover, and Hold On**\n\n1. Drop to your hands and knees\n2. Cover your head and neck under sturdy furniture\n3. Hold on until shaking stops\n4. Stay away from windows\n5. If outside, move away from buildings",
            "category": "safety",
            "priority": "critical",
            "publish_at": now.isoformat(),
            "expires_at": (now + timedelta(days=365)).isoformat(),
            "regions": ["all"],
            "disaster_type": "earthquake"
        }
    ]
    
    print("\n📋 Seeding Safety Content...")
    for item in safety_items:
        try:
            response = requests.post(f"{API_BASE_URL}/admin/safety-content", json=item)
            if response.status_code in [200, 201]:
                print(f"   ✅ Created: {item['title']}")
            else:
                print(f"   ⚠️  Failed: {item['title']} - {response.text}")
        except Exception as e:
            print(f"   ❌ Error: {item['title']} - {str(e)}")

def main():
    print("🌍 Starting Data Seeding...")
    print("=" * 60)
    
    # Check if backend is running
    try:
        response = requests.get("http://localhost:8000/health")
        if response.status_code != 200:
            print("❌ Backend is not responding. Please start the backend first.")
            return
        print("✅ Backend is running")
    except Exception as e:
        print(f"❌ Cannot connect to backend: {str(e)}")
        print("   Please ensure backend is running on port 8000")
        return
    
    # Seed data
    seed_locations()
    seed_contacts()
    seed_safety_content()
    
    print("\n" + "=" * 60)
    print("✅ Data seeding completed!")
    print("\n📊 Summary:")
    print("   - Locations: 3 emergency locations")
    print("   - Contacts: 3 emergency contacts")
    print("   - Safety Content: 3 safety guidelines")
    print("\n🌐 You can now access the application at http://localhost:3002")

if __name__ == "__main__":
    main()
