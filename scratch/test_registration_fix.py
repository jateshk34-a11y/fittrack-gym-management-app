import requests
import uuid

BASE_URL = "http://localhost:8000/api"

def test_registration():
    print("==================================================")
    print("TESTING MEMBER REGISTRATION & ERROR HANDLING")
    print("==================================================")

    # 1. Health check
    r = requests.get(f"{BASE_URL}/health")
    assert r.status_code == 200, f"Health check failed: {r.text}"
    print("✓ 1. Backend health check: OK")

    # 2. Get existing plans and trainers
    r_plans = requests.get(f"{BASE_URL}/plans")
    plans = r_plans.json()
    plan_id = plans[0]["id"] if plans else None
    print(f"✓ 2. Found {len(plans)} membership plan(s)")

    # 3. Test successful member registration
    unique_id = uuid.uuid4().hex[:6]
    test_email = f"test.member.{unique_id}@example.com"
    payload = {
        "full_name": f"Alex Mercer {unique_id}",
        "email": test_email,
        "phone": "+1-555-4433",
        "emergency_contact": "Emergency Contact (+1-555-9988)",
        "address": "452 Pine Valley Way",
        "current_plan_id": plan_id,
        "assigned_trainer_id": None,
        "initial_payment_amount": 50.0,
        "initial_payment_method": "Card",
        "notes": "Testing registration fix"
    }

    r_reg = requests.post(f"{BASE_URL}/members", json=payload)
    print(f"Status Code: {r_reg.status_code}")
    print(f"CORS Header present: {'Access-Control-Allow-Origin' in r_reg.headers}")
    assert r_reg.status_code == 201, f"Registration failed: {r_reg.text}"
    data = r_reg.json()
    assert "_credentials" in data, "No _credentials returned"
    creds = data["_credentials"]
    login_id = creds["login_id"]
    password = creds["temp_password"]
    assert login_id.startswith("FZ-MEM-"), f"Unexpected Login ID: {login_id}"
    print(f"✓ 3. Registration Successful! Generated ID: {login_id}, Password: {password}")

    # 4. Test login with newly generated credentials
    login_payload = {
        "login_id": login_id,
        "password": password,
        "role": "member"
    }
    r_login = requests.post(f"{BASE_URL}/auth/login", json=login_payload)
    assert r_login.status_code == 200, f"Member login failed with generated credentials: {r_login.text}"
    login_data = r_login.json()
    token = login_data["token"]
    print(f"✓ 4. Member Login Successful! Token received, linked_id: {login_data.get('linked_id')}")

    # 5. Access member dashboard with token
    r_dash = requests.get(
        f"{BASE_URL}/members/{login_data['linked_id']}/my-dashboard",
        headers={"Authorization": f"Bearer {token}"}
    )
    assert r_dash.status_code == 200, f"Dashboard access failed: {r_dash.text}"
    print("✓ 5. Member Dashboard access verified!")

    # 6. Test duplicate email registration (MUST return clean 400 with CORS headers, NOT 500 or CORS error)
    r_dup = requests.post(f"{BASE_URL}/members", json=payload)
    print(f"Duplicate email response status: {r_dup.status_code}")
    print(f"Duplicate email CORS header: {r_dup.headers.get('Access-Control-Allow-Origin')}")
    assert r_dup.status_code == 400, f"Expected 400 Bad Request, got {r_dup.status_code}: {r_dup.text}"
    dup_err = r_dup.json()
    print(f"✓ 6. Duplicate email properly rejected with clean error: '{dup_err.get('detail')}'")

    # 7. Test registration with empty string UUIDs (simulating empty select dropdowns)
    empty_uuid_email = f"empty.uuid.{unique_id}@example.com"
    payload_empty_uuid = {
        "full_name": f"Empty UUID Member {unique_id}",
        "email": empty_uuid_email,
        "phone": "+1-555-1122",
        "current_plan_id": "",
        "assigned_trainer_id": ""
    }
    r_empty = requests.post(f"{BASE_URL}/members", json=payload_empty_uuid)
    assert r_empty.status_code == 201, f"Registration with empty strings for UUID failed: {r_empty.text}"
    print(f"✓ 7. Empty string UUID handling verified! Generated ID: {r_empty.json()['_credentials']['login_id']}")

    print("\n==================================================")
    print("ALL 7 REGISTRATION TESTS PASSED WITH 100% SUCCESS!")
    print("==================================================")

if __name__ == "__main__":
    test_registration()
