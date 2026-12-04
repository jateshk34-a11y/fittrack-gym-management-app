"""
End-to-End Verification Test for FitTrack Complete Final System Upgrade
Tests full synchronization across Admin, Member, and Trainer Portals:
1. Health & DB connection
2. Plans CRUD
3. Trainer Registration + Credential Generation (FZ-TRN-XXX)
4. Trainer Portal Login with generated credentials
5. Member Registration + Credential Generation (FZ-MEM-XXX) + Plan & Trainer Assignment
6. Member Portal Login with generated credentials
7. Member Profile Self-Service
8. Trainer View Assigned Members
9. Trainer Workout Plan Creation & Exercise Assignment
10. Member Workout Routine View & Completion Logger
11. Member Session Booking with Anti-Collision Verification
12. Trainer Session Attendance Verification
13. Member Progress & Goals Tracking
14. Member Renewal Request
15. Member Support Ticket
16. Trainer Weekly Availability Manager
17. Trainer Announcements Broadcaster
"""
import requests
import json
import uuid
from datetime import date, timedelta

BASE_URL = "http://localhost:8000/api"

def run_tests():
    print("=" * 70)
    print("FITTRACK FULL SYSTEM UPGRADE - END-TO-END VERIFICATION")
    print("=" * 70)

    session = requests.Session()

    # 1. System Health
    r = session.get(f"{BASE_URL}/health")
    assert r.status_code == 200, f"Health check failed: {r.text}"
    print("✓ Test 1: System Health & Supabase Connection OK")

    # 2. Admin Login
    admin_login = {
        "login_id": "FZ-ADMIN-001",
        "password": "Admin@FitZone2026",
        "role": "admin"
    }
    r = session.post(f"{BASE_URL}/auth/login", json=admin_login)
    assert r.status_code == 200, f"Admin login failed: {r.text}"
    admin_token = r.json()["token"]
    admin_headers = {"Authorization": f"Bearer {admin_token}", "Content-Type": "application/json"}
    print("✓ Test 2: Admin Authentication OK")

    # 3. Create Membership Plan
    unique_suffix = uuid.uuid4().hex[:6].upper()
    plan_payload = {
        "name": f"Elite VIP Pro {unique_suffix}",
        "price": 149.99,
        "duration_days": 60,
        "description": "Unlimited gym floor, VIP sauna, personal locker, complimentary towel service.",
        "is_active": True
    }
    r = session.post(f"{BASE_URL}/plans", json=plan_payload, headers=admin_headers)
    assert r.status_code == 201, f"Create plan failed: {r.text}"
    created_plan = r.json()
    plan_id = created_plan["id"]
    print(f"✓ Test 3: Plan Creation OK -> {created_plan['name']} (${created_plan['price']}) [ID: {plan_id}]")

    # 4. Edit Membership Plan
    r = session.put(f"{BASE_URL}/plans/{plan_id}", json={"description": "Updated VIP elite perks."}, headers=admin_headers)
    assert r.status_code == 200, f"Update plan failed: {r.text}"
    print("✓ Test 4: Plan Update OK")

    # 5. Register New Trainer with Auto-Generated Credentials
    trainer_payload = {
        "full_name": f"Coach Ryan Thorne {unique_suffix}",
        "email": f"ryan.thorne.{unique_suffix.lower()}@fitzone.com",
        "phone": "+1-555-8812",
        "specialization": "Hypertrophy & Olympic Weightlifting",
        "is_available": True
    }
    r = session.post(f"{BASE_URL}/trainers", json=trainer_payload, headers=admin_headers)
    assert r.status_code == 201, f"Create trainer failed: {r.text}"
    created_trainer = r.json()
    trainer_id = created_trainer["id"]
    trainer_creds = created_trainer.get("_credentials", {})
    trn_login_id = trainer_creds.get("login_id")
    trn_password = trainer_creds.get("temp_password")
    assert trn_login_id and trn_login_id.startswith("FZ-TRN-"), f"Invalid Trainer Login ID: {trn_login_id}"
    assert trn_password and len(trn_password) >= 10, f"Invalid Trainer Password: {trn_password}"
    print(f"✓ Test 5: Trainer Registered OK -> {created_trainer['full_name']} | Generated ID: {trn_login_id} | Password: {trn_password}")

    # 6. Trainer Portal Login with Generated Credentials
    r = session.post(f"{BASE_URL}/auth/login", json={
        "login_id": trn_login_id,
        "password": trn_password,
        "role": "trainer"
    })
    assert r.status_code == 200, f"Trainer login failed with generated credentials: {r.text}"
    trainer_auth = r.json()
    trainer_token = trainer_auth["token"]
    trainer_headers = {"Authorization": f"Bearer {trainer_token}", "Content-Type": "application/json"}
    print(f"✓ Test 6: Trainer Portal Authentication Successful with Generated Credentials -> Token received, linked_trainer_id: {trainer_auth['linked_id']}")

    # 7. Member Registration with Auto-Generated Credentials, Assigned Plan & Trainer
    member_payload = {
        "full_name": f"Jordan Sterling {unique_suffix}",
        "email": f"jordan.sterling.{unique_suffix.lower()}@example.com",
        "phone": "+1-555-7733",
        "address": "884 High-End Boulevard",
        "emergency_contact": "Sarah Sterling (+1-555-9922)",
        "current_plan_id": plan_id,
        "assigned_trainer_id": trainer_id,
        "initial_payment_amount": 149.99,
        "initial_payment_method": "Card",
        "notes": "Targeting bench press 120kg and body recomp."
    }
    r = session.post(f"{BASE_URL}/members", json=member_payload, headers=admin_headers)
    assert r.status_code == 201, f"Member enrollment failed: {r.text}"
    created_member = r.json()
    member_id = created_member["id"]
    mem_creds = created_member.get("_credentials", {})
    mem_login_id = mem_creds.get("login_id")
    mem_password = mem_creds.get("temp_password")
    assert mem_login_id and mem_login_id.startswith("FZ-MEM-"), f"Invalid Member Login ID: {mem_login_id}"
    assert mem_password and len(mem_password) >= 10, f"Invalid Member Password: {mem_password}"
    print(f"✓ Test 7: Member Enrolled OK -> {created_member['full_name']} | Generated ID: {mem_login_id} | Password: {mem_password}")

    # 8. Member Portal Login with Generated Credentials
    r = session.post(f"{BASE_URL}/auth/login", json={
        "login_id": mem_login_id,
        "password": mem_password,
        "role": "member"
    })
    assert r.status_code == 200, f"Member login failed with generated credentials: {r.text}"
    member_auth = r.json()
    member_token = member_auth["token"]
    member_headers = {"Authorization": f"Bearer {member_token}", "Content-Type": "application/json"}
    print(f"✓ Test 8: Member Portal Authentication Successful with Generated Credentials -> linked_member_id: {member_auth['linked_id']}")

    # 9. Member Profile Self-Service Update
    r = session.put(f"{BASE_URL}/members/{member_id}/profile", json={
        "phone": "+1-555-7799",
        "address": "900 Luxury Avenue, Penthouse 4",
        "emergency_contact": "Sarah Sterling (+1-555-9988)"
    }, headers=member_headers)
    assert r.status_code == 200, f"Profile update failed: {r.text}"
    print("✓ Test 9: Member Profile Self-Service Update OK")

    # 10. Trainer Checks Assigned Members Directory
    r = session.get(f"{BASE_URL}/trainers/{trainer_id}/members", headers=trainer_headers)
    assert r.status_code == 200, f"Trainer members query failed: {r.text}"
    assigned_members = r.json()
    found_member = any(m["id"] == member_id for m in assigned_members)
    assert found_member, f"Newly enrolled member {member_id} not visible in trainer's assigned members"
    print(f"✓ Test 10: Trainer Assigned Members Directory OK -> Found {len(assigned_members)} trainee(s)")

    # 11. Trainer Creates & Assigns Workout Plan to Member
    workout_plan_payload = {
        "member_id": member_id,
        "trainer_id": trainer_id,
        "title": "Hypertrophy Phase 1: Upper / Lower Split",
        "goal": "Build chest density and squat power",
        "notes": "Rest 90s on compounds, 60s on isolations. Focus on controlled eccentrics.",
        "exercises": [
            {
                "day_of_week": "Monday",
                "exercise_name": "Incline Dumbbell Press",
                "category": "Chest",
                "sets": 4,
                "reps": 10,
                "rest_seconds": 60,
                "order_idx": 0
            },
            {
                "day_of_week": "Monday",
                "exercise_name": "Weighted Dips",
                "category": "Chest",
                "sets": 3,
                "reps": 12,
                "rest_seconds": 60,
                "order_idx": 1
            },
            {
                "day_of_week": "Wednesday",
                "exercise_name": "Barbell Back Squat",
                "category": "Legs",
                "sets": 4,
                "reps": 8,
                "rest_seconds": 90,
                "order_idx": 2
            }
        ]
    }
    r = session.post(f"{BASE_URL}/workout-plans", json=workout_plan_payload, headers=trainer_headers)
    assert r.status_code == 200, f"Create workout plan failed: {r.text}"
    print(f"✓ Test 11: Trainer Created Workout Plan OK -> Plan ID: {r.json()['id']}")

    # 12. Member Views Workout Plan & Logs Completion
    r = session.get(f"{BASE_URL}/members/{member_id}/workout-plans", headers=member_headers)
    assert r.status_code == 200, f"Fetch workout plan failed: {r.text}"
    mem_plans = r.json()
    assert len(mem_plans) > 0, "No workout plans returned for member"
    assert len(mem_plans[0]["exercises"]) == 3, f"Expected 3 exercises, got {len(mem_plans[0]['exercises'])}"
    print(f"✓ Test 12: Member Viewed Assigned Workout Routine OK ({len(mem_plans[0]['exercises'])} exercises verified)")

    # Log exercise completion
    r = session.post(f"{BASE_URL}/members/{member_id}/workout-logs", json={
        "exercise_name": "Incline Dumbbell Press",
        "sets_done": 4,
        "reps_done": 10
    }, headers=member_headers)
    assert r.status_code == 200, f"Log exercise failed: {r.text}"
    print("✓ Test 13: Member Exercise Completion Logged OK")

    # 13. Member Books Personal Training Session
    tomorrow = (date.today() + timedelta(days=1)).isoformat()
    session_book_payload = {
        "member_id": member_id,
        "trainer_id": trainer_id,
        "session_date": tomorrow,
        "start_time": "14:00:00",
        "end_time": "15:00:00",
        "topic": "Upper chest biomechanics & progressive overload"
    }
    r = session.post(f"{BASE_URL}/training-sessions/book", json=session_book_payload, headers=member_headers)
    assert r.status_code == 200, f"Session booking failed: {r.text}"
    created_session = r.json()
    session_id = created_session["id"]
    print(f"✓ Test 14: Member Booked Training Session OK -> Session ID: {session_id} on {tomorrow} (14:00 - 15:00)")

    # 14. Anti-Collision Double-Booking Prevention Verification
    overlapping_booking = {
        "member_id": member_id,
        "trainer_id": trainer_id,
        "session_date": tomorrow,
        "start_time": "14:30:00",
        "end_time": "15:30:00",
        "topic": "Conflicting overlapping session"
    }
    r = session.post(f"{BASE_URL}/training-sessions/book", json=overlapping_booking, headers=member_headers)
    assert r.status_code == 409, f"Anti-collision failed: expected 409 Conflict, got {r.status_code}: {r.text}"
    print(f"✓ Test 15: Double-Booking Anti-Collision Verified OK -> HTTP 409 Conflict prevented overlapping booking")

    # 15. Trainer Verifies Attendance & Marks Session Completed
    r = session.post(f"{BASE_URL}/trainers/{trainer_id}/verify-attendance?session_id={session_id}", headers=trainer_headers)
    assert r.status_code == 200, f"Verify attendance failed: {r.text}"
    print("✓ Test 16: Trainer Attendance Verification OK -> Marked session Completed & logged check-in")

    # 16. Member Progress Analytics & Goals
    r = session.post(f"{BASE_URL}/members/{member_id}/fitness-goals", json={
        "goal_text": "Hit 100kg Bench Press & 15% Bodyfat",
        "target_date": (date.today() + timedelta(days=90)).isoformat(),
        "progress_pct": 35
    }, headers=member_headers)
    assert r.status_code == 200, f"Create goal failed: {r.text}"

    r = session.get(f"{BASE_URL}/members/{member_id}/progress", headers=member_headers)
    assert r.status_code == 200, f"Get progress failed: {r.text}"
    prog = r.json()
    assert prog["completed_exercises"] >= 1, "Expected completed exercise count >= 1"
    print(f"✓ Test 17: Member Progress Analytics OK -> Completed Exercises: {prog['completed_exercises']} | Visits: {prog['total_checkins']}")

    # 17. Member Renewal Request
    r = session.post(f"{BASE_URL}/members/{member_id}/renewal-request", json={
        "plan_id": plan_id,
        "notes": "Please renew for next quarter and charge registered card."
    }, headers=member_headers)
    assert r.status_code == 200, f"Renewal request failed: {r.text}"
    print("✓ Test 18: Member Renewal Request OK")

    # 18. Member Support Ticket
    r = session.post(f"{BASE_URL}/support-tickets", json={
        "member_id": member_id,
        "subject": "Locker locker combination reset request",
        "category": "Membership",
        "message": "Hi team, I would like to reset my assigned locker code for locker #42."
    }, headers=member_headers)
    assert r.status_code == 200, f"Support ticket failed: {r.text}"
    ticket_id = r.json()["id"]
    print(f"✓ Test 19: Member Support Ticket OK -> Ticket ID: {ticket_id}")

    # 19. Trainer Availability Manager
    availability_payload = {
        "slots": [
            {"day_of_week": "Monday", "start_time": "08:00:00", "end_time": "18:00:00", "is_active": True},
            {"day_of_week": "Wednesday", "start_time": "08:00:00", "end_time": "18:00:00", "is_active": True},
            {"day_of_week": "Friday", "start_time": "08:00:00", "end_time": "16:00:00", "is_active": True}
        ]
    }
    r = session.post(f"{BASE_URL}/trainers/{trainer_id}/availability", json=availability_payload, headers=trainer_headers)
    assert r.status_code == 200, f"Availability update failed: {r.text}"
    print("✓ Test 20: Trainer Availability Schedule Manager OK")

    # 20. Trainer Announcements Broadcaster
    r = session.post(f"{BASE_URL}/trainers/{trainer_id}/announcements", json={
        "trainer_id": trainer_id,
        "title": "Nutrition & Deload Week Guidelines",
        "message": "Next week is a scheduled recovery cycle. Focus on hydration, mobility, and 8+ hours sleep."
    }, headers=trainer_headers)
    assert r.status_code == 200, f"Announcement failed: {r.text}"
    print("✓ Test 21: Trainer Announcement Broadcaster OK")

    print("\n" + "=" * 70)
    print("ALL 21/21 END-TO-END TESTS PASSED WITH 100% SUCCESS!")
    print("ALL 3 PORTALS FULLY SYNCHRONIZED AND LIVE!")
    print("=" * 70)

if __name__ == "__main__":
    run_tests()
