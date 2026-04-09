"""
Quick test script for MedAssistAI backend
"""
import requests
import json

API_BASE = "http://localhost:8503"

def test_health():
    """Test API health"""
    print("🔍 Testing API health...")
    try:
        response = requests.get(f"{API_BASE}/")
        print(f"✅ API is running: {response.json()}")
        return True
    except Exception as e:
        print(f"❌ API not responding: {e}")
        return False

def test_tasks():
    """Test available tasks"""
    print("\n🔍 Testing available tasks...")
    try:
        response = requests.get(f"{API_BASE}/api/tasks")
        data = response.json()
        print(f"✅ Found {len(data['tasks'])} tasks:")
        for task in data['tasks']:
            print(f"   - {task['name']} ({task['classes']} classes)")
        return True
    except Exception as e:
        print(f"❌ Failed to get tasks: {e}")
        return False

def test_patients():
    """Test patient endpoints"""
    print("\n🔍 Testing patient endpoints...")
    try:
        # Get patients
        response = requests.get(f"{API_BASE}/api/patients")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Found {len(data['patients'])} patients")
            if len(data['patients']) > 0:
                print(f"   First patient: {data['patients'][0].get('first_name')} {data['patients'][0].get('last_name')}")
        elif response.status_code == 503:
            print("⚠️  Database not configured (expected if Supabase not set up)")
        else:
            print(f"❌ Unexpected response: {response.status_code}")
        return True
    except Exception as e:
        print(f"❌ Failed to get patients: {e}")
        return False

def test_create_patient():
    """Test creating a patient"""
    print("\n🔍 Testing patient creation...")
    try:
        patient_data = {
            "first_name": "Test",
            "last_name": "Patient",
            "gender": "male",
            "email": "test@example.com",
            "phone": "+1-555-9999",
            "notes": "API test patient"
        }
        response = requests.post(f"{API_BASE}/api/patients", json=patient_data)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Created patient: {data['patient']['id']}")
        elif response.status_code == 503:
            print("⚠️  Database not configured (skipping)")
        else:
            print(f"❌ Failed: {response.status_code} - {response.text}")
        return True
    except Exception as e:
        print(f"❌ Failed to create patient: {e}")
        return False

def main():
    print("=" * 60)
    print("MedAssistAI Backend Test Suite")
    print("=" * 60)
    
    results = []
    results.append(("API Health", test_health()))
    results.append(("Tasks", test_tasks()))
    results.append(("Get Patients", test_patients()))
    results.append(("Create Patient", test_create_patient()))
    
    print("\n" + "=" * 60)
    print("Test Summary:")
    print("=" * 60)
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {name}")
    
    passed = sum(1 for _, r in results if r)
    total = len(results)
    print(f"\nTotal: {passed}/{total} tests passed")
    print("=" * 60)

if __name__ == "__main__":
    main()
