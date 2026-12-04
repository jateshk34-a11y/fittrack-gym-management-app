import os
import sys
import uuid
import secrets
from pathlib import Path
from datetime import date, datetime, timedelta
from typing import List, Optional

# Ensure backend directory is in sys.path for direct execution (`uvicorn main:app --app-dir backend`)
_current_file = Path(__file__).resolve()
_backend_dir = _current_file.parent
if str(_backend_dir) not in sys.path:
    sys.path.insert(0, str(_backend_dir))

from fastapi import FastAPI, HTTPException, status, Query, Header, Depends, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware

if __package__:
    from .database import get_supabase_client, SUPABASE_URL
    from .extensions_db import get_db, init_extensions_db
    from .models import (
        PlanCreate, PlanUpdate, PlanResponse,
        TrainerCreate, TrainerUpdate, TrainerResponse, TrainerWithCredentialsResponse,
        MemberCreate, MemberUpdate, MemberResponse, MemberProfileUpdate,
        PaymentCreate, PaymentResponse,
        TrainingSessionCreate, TrainingSessionUpdate, TrainingSessionResponse,
        AttendanceCheckInRequest, AttendanceResponse, CheckInResult,
        DashboardStats, LoginRequest, LoginResponse,
        ChartData, AnalyticsChartsResponse, SessionBookRequest, SessionStatusUpdate,
        WorkoutPlanCreate, WorkoutLogCreate, AvailabilityUpdateRequest,
        FitnessGoalCreate, SupportTicketCreate, SupportTicketReply,
        AnnouncementCreate, RenewalRequestCreate
    )
    from .auth_utils import (
        hash_password, verify_password, generate_token, store_token, verify_token,
        invalidate_token, generate_unique_member_login_id, generate_unique_trainer_login_id, generate_secure_password
    )
else:
    from database import get_supabase_client, SUPABASE_URL
    from extensions_db import get_db, init_extensions_db
    from models import (
        PlanCreate, PlanUpdate, PlanResponse,
        TrainerCreate, TrainerUpdate, TrainerResponse, TrainerWithCredentialsResponse,
        MemberCreate, MemberUpdate, MemberResponse, MemberProfileUpdate,
        PaymentCreate, PaymentResponse,
        TrainingSessionCreate, TrainingSessionUpdate, TrainingSessionResponse,
        AttendanceCheckInRequest, AttendanceResponse, CheckInResult,
        DashboardStats, LoginRequest, LoginResponse,
        ChartData, AnalyticsChartsResponse, SessionBookRequest, SessionStatusUpdate,
        WorkoutPlanCreate, WorkoutLogCreate, AvailabilityUpdateRequest,
        FitnessGoalCreate, SupportTicketCreate, SupportTicketReply,
        AnnouncementCreate, RenewalRequestCreate
    )
    from auth_utils import (
        hash_password, verify_password, generate_token, store_token, verify_token,
        invalidate_token, generate_unique_member_login_id, generate_unique_trainer_login_id, generate_secure_password
    )

app = FastAPI(
    title="FitTrack — FitZone Gym Management System API",
    description="Backend REST API supporting Member Enrollment, Fee Collection, Plan Expiry Tracking, Trainer Anti-Collision Scheduling, Attendance, and Role-Based Authentication.",
    version="3.1.0"
)

# Open CORS policy allowing all origins & headers for the frontend UI
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.exception_handler(HTTPException)
async def custom_http_exception_handler(request: Request, exc: HTTPException):
    response = JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "*"
    return response

@app.exception_handler(Exception)
async def custom_general_exception_handler(request: Request, exc: Exception):
    response = JSONResponse(
        status_code=500,
        content={"detail": f"Server error: {str(exc)}"}
    )
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "*"
    return response

# Helper: Update member status based on current date
def compute_member_status(expiry_date_val: Optional[date]) -> str:
    if not expiry_date_val:
        return "PENDING"
    today = date.today()
    if expiry_date_val < today:
        return "EXPIRED"
    elif (expiry_date_val - today).days <= 7:
        return "EXPIRING_SOON"
    return "ACTIVE"

# Auth dependencies
def get_current_user(authorization: Optional[str] = Header(None)) -> Optional[dict]:
    if not authorization or not authorization.startswith("Bearer "):
        return None
    token = authorization[7:].strip()
    return verify_token(token)

def require_auth(user: Optional[dict] = Depends(get_current_user)):
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. Please sign in to access this resource."
        )
    return user

def require_admin(user: Optional[dict] = Depends(get_current_user)):
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required. Please sign in as Administrator."
        )
    if user.get("role") != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator access required for this action."
        )
    return user

# ==================== Auth Endpoints ====================
@app.post("/api/auth/login", response_model=LoginResponse, tags=["Authentication"])
def login(req: LoginRequest):
    """
    Authenticate a user against their specific portal (admin, member, trainer)
    verifying password hash via bcrypt (with legacy SHA-256 fallback).
    """
    supabase = get_supabase_client()
    clean_login_id = req.login_id.strip()
    clean_role = req.role.strip().lower()

    res = supabase.table("gym_users").select("*") \
        .eq("login_id", clean_login_id) \
        .eq("role", clean_role) \
        .eq("is_active", True) \
        .execute()

    if not res.data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Login ID '{clean_login_id}' not found for the {req.role.capitalize()} Portal. Please verify your ID or choose the correct portal."
        )

    user = res.data[0]
    stored_hash = user.get("password_hash", "")

    if not verify_password(req.password, stored_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect password. Please verify your credentials and try again."
        )

    token = generate_token()
    payload = {
        "login_id": user["login_id"],
        "role": user["role"],
        "display_name": user["display_name"],
        "linked_member_id": user.get("linked_member_id"),
        "linked_trainer_id": user.get("linked_trainer_id"),
    }
    store_token(token, payload)

    return LoginResponse(
        token=token,
        role=user["role"],
        login_id=user["login_id"],
        display_name=user["display_name"],
        linked_id=user.get("linked_member_id") or user.get("linked_trainer_id")
    )

@app.post("/api/auth/logout", tags=["Authentication"])
def logout(authorization: Optional[str] = Header(None)):
    """Invalidate the current session token."""
    if authorization and authorization.startswith("Bearer "):
        invalidate_token(authorization[7:].strip())
    return {"message": "Logged out successfully"}

@app.get("/api/auth/me", tags=["Authentication"])
def get_me(user: dict = Depends(require_auth)):
    """Return current authenticated user profile."""
    return {k: v for k, v in user.items() if k != "expires_at"}

# ==================== Dashboard & Manager Analytics ====================
@app.get("/api/dashboard/stats", response_model=DashboardStats, tags=["Dashboard & Analytics"])
def get_dashboard_stats():
    """Retrieve operational metrics: revenue, member status breakdowns, and daily check-ins."""
    supabase = get_supabase_client()
    try:
        members_res = supabase.table("members").select("*, membership_plans(*), trainers(*)").execute()
        members = members_res.data or []

        active_count = 0
        expiring_count = 0
        expired_count = 0
        expiring_list = []

        today = date.today()
        for m in members:
            exp = datetime.strptime(m["expiry_date"], "%Y-%m-%d").date() if m.get("expiry_date") else None
            computed = compute_member_status(exp)
            m["status"] = computed
            if computed == "ACTIVE":
                active_count += 1
            elif computed == "EXPIRING_SOON":
                expiring_count += 1
                expiring_list.append(m)
            elif computed == "EXPIRED":
                expired_count += 1
                expiring_list.append(m)

        payments_res = supabase.table("payments").select("*, members(full_name, email), membership_plans(name)").order("payment_date", desc=True).execute()
        payments = payments_res.data or []
        total_rev = sum(float(p.get("amount", 0)) for p in payments)

        today_iso = today.isoformat()
        att_res = supabase.table("attendance").select("id", count="exact").gte("check_in_time", f"{today_iso}T00:00:00").execute()
        today_checkins = att_res.count if att_res.count is not None else len(att_res.data)

        sessions_res = supabase.table("training_sessions").select("*, members(full_name), trainers(full_name, specialization)").gte("session_date", today_iso).order("session_date").order("start_time").limit(5).execute()
        upcoming_sessions = sessions_res.data or []

        return DashboardStats(
            total_members=len(members),
            active_members=active_count,
            expiring_soon_members=expiring_count,
            expired_members=expired_count,
            today_checkins=today_checkins,
            total_revenue=total_rev,
            recent_payments=payments[:5],
            upcoming_sessions=upcoming_sessions,
            expiring_members=expiring_list
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Dashboard error: {str(e)}")

# ==================== Analytics Charts ====================
@app.get("/api/analytics/charts", response_model=AnalyticsChartsResponse, tags=["Dashboard & Analytics"])
def get_analytics_charts():
    """Return live Chart.js datasets for revenue, status breakdown, 7-day attendance, plans, trainer loads."""
    supabase = get_supabase_client()
    try:
        from collections import defaultdict

        # 1. Revenue by Month (sorted chronologically)
        payments_res = supabase.table("payments").select("payment_date, amount").order("payment_date").execute()
        payments = payments_res.data or []

        monthly_rev: dict = defaultdict(float)
        for p in payments:
            raw_dt = str(p.get("payment_date") or "")[:10]
            try:
                dt = datetime.strptime(raw_dt, "%Y-%m-%d")
                month_key = dt.strftime("%Y-%m")
                monthly_rev[month_key] += float(p.get("amount", 0))
            except Exception:
                pass

        sorted_months = sorted(monthly_rev.keys())[-6:]
        if sorted_months:
            rev_labels = [datetime.strptime(k, "%Y-%m").strftime("%b %Y") for k in sorted_months]
            rev_data = [round(monthly_rev[k], 2) for k in sorted_months]
        else:
            rev_labels = ["No Revenue Data"]
            rev_data = [0.0]

        # 2. Member Status Distribution
        members_res = supabase.table("members").select("expiry_date").execute()
        members = members_res.data or []
        status_counts = {"ACTIVE": 0, "EXPIRING_SOON": 0, "EXPIRED": 0, "PENDING": 0}
        for m in members:
            exp = datetime.strptime(str(m["expiry_date"])[:10], "%Y-%m-%d").date() if m.get("expiry_date") else None
            status_counts[compute_member_status(exp)] += 1

        # 3. Daily Attendance (Last 7 Days)
        today = date.today()
        att_labels = []
        att_data = []
        for i in range(6, -1, -1):
            day = today - timedelta(days=i)
            day_str = day.isoformat()
            next_day_str = (day + timedelta(days=1)).isoformat()
            att_labels.append(day.strftime("%a %d"))
            count_res = supabase.table("attendance").select("id", count="exact") \
                .gte("check_in_time", f"{day_str}T00:00:00") \
                .lt("check_in_time", f"{next_day_str}T00:00:00").execute()
            att_data.append(count_res.count if count_res.count is not None else len(count_res.data or []))

        # 4. Plan Popularity
        plans_res = supabase.table("membership_plans").select("id, name").execute()
        plans_map = {p["id"]: p["name"] for p in (plans_res.data or [])}
        plan_counts: dict = defaultdict(int)
        members_full_res = supabase.table("members").select("current_plan_id").execute()
        for m in (members_full_res.data or []):
            pid = m.get("current_plan_id")
            if pid:
                plan_counts[plans_map.get(pid, "Unknown")] += 1

        plan_labels = list(plan_counts.keys()) if plan_counts else ["No Active Plans"]
        plan_data = [plan_counts[k] for k in plan_labels] if plan_counts else [0]

        # 5. Trainer Session Load
        trainers_res = supabase.table("trainers").select("id, full_name").execute()
        trainers_map = {t["id"]: t["full_name"] for t in (trainers_res.data or [])}
        sessions_res = supabase.table("training_sessions").select("trainer_id").neq("status", "Cancelled").execute()
        trainer_session_counts: dict = defaultdict(int)
        for s in (sessions_res.data or []):
            tid = s.get("trainer_id")
            if tid:
                trainer_session_counts[trainers_map.get(tid, "Unknown")] += 1

        trainer_labels = list(trainer_session_counts.keys()) if trainer_session_counts else ["No Sessions"]
        trainer_data = [trainer_session_counts[k] for k in trainer_labels] if trainer_session_counts else [0]

        # Distinct color schemes per chart
        REVENUE_PALETTE = ["#38bdf8", "#0ea5e9", "#06b6d4", "#22d3ee", "#0284c7", "#67e8f9"]
        STATUS_PALETTE = ["#22c55e", "#f59e0b", "#ef4444", "#94a3b8"]
        PLANS_PALETTE = ["#0284c7", "#0ea5e9", "#06b6d4", "#38bdf8", "#22d3ee", "#67e8f9"]
        TRAINER_PALETTE = ["#0369a1", "#0284c7", "#0ea5e9", "#06b6d4", "#0891b2", "#38bdf8"]

        return AnalyticsChartsResponse(
            revenue_by_month=ChartData(
                labels=rev_labels,
                datasets=[{
                    "label": "Revenue ($)",
                    "data": rev_data,
                    "backgroundColor": [REVENUE_PALETTE[i % len(REVENUE_PALETTE)] for i in range(len(rev_labels))],
                    "borderColor": "#38bdf8",
                    "borderWidth": 2,
                    "borderRadius": 6,
                }]
            ),
            member_status_distribution=ChartData(
                labels=["Active", "Expiring Soon", "Expired", "Pending"],
                datasets=[{
                    "label": "Members",
                    "data": [
                        status_counts["ACTIVE"],
                        status_counts["EXPIRING_SOON"],
                        status_counts["EXPIRED"],
                        status_counts["PENDING"]
                    ],
                    "backgroundColor": STATUS_PALETTE,
                    "borderColor": "#101e32",
                    "borderWidth": 2,
                }]
            ),
            daily_attendance_7d=ChartData(
                labels=att_labels,
                datasets=[{
                    "label": "Check-Ins",
                    "data": att_data,
                    "borderColor": "#38bdf8",
                    "backgroundColor": "rgba(56, 189, 248, 0.22)",
                    "borderWidth": 3,
                    "fill": True,
                    "tension": 0.35,
                    "pointBackgroundColor": "#7dd3fc",
                    "pointBorderColor": "#0284c7",
                    "pointRadius": 4,
                }]
            ),
            plan_popularity=ChartData(
                labels=plan_labels,
                datasets=[{
                    "label": "Members",
                    "data": plan_data,
                    "backgroundColor": [PLANS_PALETTE[i % len(PLANS_PALETTE)] for i in range(len(plan_labels))],
                    "borderColor": "#101e32",
                    "borderWidth": 2,
                }]
            ),
            trainer_session_load=ChartData(
                labels=trainer_labels,
                datasets=[{
                    "label": "Sessions",
                    "data": trainer_data,
                    "backgroundColor": [TRAINER_PALETTE[i % len(TRAINER_PALETTE)] for i in range(len(trainer_labels))],
                    "borderColor": "#38bdf8",
                    "borderWidth": 1,
                    "borderRadius": 6,
                }]
            )
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Analytics error: {str(e)}")

# ==================== Membership Plans CRUD ====================
@app.get("/api/plans", response_model=List[PlanResponse], tags=["Membership Plans"])
def list_plans():
    supabase = get_supabase_client()
    res = supabase.table("membership_plans").select("*").order("price").execute()
    return res.data or []

@app.post("/api/plans", response_model=PlanResponse, status_code=status.HTTP_201_CREATED, tags=["Membership Plans"])
def create_plan(plan: PlanCreate):
    supabase = get_supabase_client()
    res = supabase.table("membership_plans").insert(plan.model_dump()).execute()
    if not res.data:
        raise HTTPException(status_code=400, detail="Failed to create membership plan")
    return res.data[0]

@app.put("/api/plans/{plan_id}", response_model=PlanResponse, tags=["Membership Plans"])
def update_plan(plan_id: str, plan: PlanUpdate):
    supabase = get_supabase_client()
    data = {k: v for k, v in plan.model_dump().items() if v is not None}
    res = supabase.table("membership_plans").update(data).eq("id", plan_id).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail="Plan not found")
    return res.data[0]

@app.delete("/api/plans/{plan_id}", status_code=status.HTTP_200_OK, tags=["Membership Plans"])
def delete_plan(plan_id: str):
    supabase = get_supabase_client()
    # Check if any member currently has this plan
    mem_check = supabase.table("members").select("id").eq("current_plan_id", plan_id).limit(1).execute()
    if mem_check.data:
        supabase.table("membership_plans").update({"is_active": False}).eq("id", plan_id).execute()
        return {"message": "Plan is in use by members; deactivated instead of deleted.", "is_active": False}
    res = supabase.table("membership_plans").delete().eq("id", plan_id).execute()
    return {"message": "Plan deleted successfully."}

# ==================== Trainers CRUD ====================
@app.get("/api/trainers", response_model=List[TrainerResponse], tags=["Trainers"])
def list_trainers():
    supabase = get_supabase_client()
    res = supabase.table("trainers").select("*").order("full_name").execute()
    return res.data or []

@app.post("/api/trainers", status_code=status.HTTP_201_CREATED, tags=["Trainers"])
def create_trainer(trainer: TrainerCreate):
    supabase = get_supabase_client()
    
    # 1. Generate unique Trainer Login ID and random password
    login_id = generate_unique_trainer_login_id(supabase)
    temp_password = generate_secure_password(12)
    pwd_hash = hash_password(temp_password)

    # 2. Insert trainer record into trainers table
    res_trainer = supabase.table("trainers").insert(trainer.model_dump()).execute()
    if not res_trainer.data:
        raise HTTPException(status_code=400, detail="Failed to register trainer.")
    new_trainer = res_trainer.data[0]
    trainer_id = new_trainer["id"]

    # 3. Create trainer account in gym_users table
    try:
        user_record = {
            "login_id": login_id,
            "password_hash": pwd_hash,
            "role": "trainer",
            "linked_member_id": None,
            "linked_trainer_id": trainer_id,
            "display_name": new_trainer.get("full_name"),
            "is_active": True,
        }
        res_user = supabase.table("gym_users").insert(user_record).execute()
        if not res_user.data:
            raise HTTPException(status_code=500, detail="Failed to create trainer login account in gym_users.")

        return {
            **new_trainer,
            "_credentials": {
                "login_id": login_id,
                "temp_password": temp_password,
                "full_name": new_trainer["full_name"],
                "email": new_trainer["email"],
                "role": "trainer",
                "message": "Trainer registered successfully. Use these credentials to log in to the Trainer Portal."
            }
        }
    except Exception as e:
        supabase.table("trainers").delete().eq("id", trainer_id).execute()
        raise HTTPException(status_code=500, detail=f"Trainer creation failed: {str(e)}")

@app.put("/api/trainers/{trainer_id}", response_model=TrainerResponse, tags=["Trainers"])
def update_trainer(trainer_id: str, trainer: TrainerUpdate):
    supabase = get_supabase_client()
    data = {k: v for k, v in trainer.model_dump().items() if v is not None}
    res = supabase.table("trainers").update(data).eq("id", trainer_id).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail="Trainer not found")
    if "full_name" in data:
        supabase.table("gym_users").update({"display_name": data["full_name"]}).eq("linked_trainer_id", trainer_id).execute()
    return res.data[0]

@app.delete("/api/trainers/{trainer_id}", status_code=status.HTTP_200_OK, tags=["Trainers"])
def delete_trainer(trainer_id: str):
    supabase = get_supabase_client()
    trainer = supabase.table("trainers").select("id").eq("id", trainer_id).limit(1).execute()
    if not trainer.data:
        raise HTTPException(status_code=404, detail="Trainer not found.")

    assigned_members = supabase.table("members").select("id").eq("assigned_trainer_id", trainer_id).execute()
    if assigned_members.data:
        supabase.table("members").update({"assigned_trainer_id": None}).eq("assigned_trainer_id", trainer_id).execute()

    sessions = supabase.table("training_sessions").select("id").eq("trainer_id", trainer_id).execute()

    supabase.table("gym_users").delete().eq("linked_trainer_id", trainer_id).execute()
    supabase.table("trainers").delete().eq("id", trainer_id).execute()

    conn = get_db()
    try:
        cur = conn.cursor()
        cur.execute("DELETE FROM trainer_availability WHERE trainer_id = ?", (trainer_id,))
        cur.execute("UPDATE workout_plans SET trainer_id = NULL WHERE trainer_id = ?", (trainer_id,))
        cur.execute("UPDATE exercise_library SET trainer_id = NULL WHERE trainer_id = ?", (trainer_id,))
        cur.execute("UPDATE announcements SET trainer_id = NULL WHERE trainer_id = ?", (trainer_id,))
        cur.execute(
            "DELETE FROM notifications WHERE recipient_role = 'trainer' AND recipient_id = ?",
            (trainer_id,)
        )
        conn.commit()
    finally:
        conn.close()

    return {
        "message": "Trainer deleted successfully. Assigned members were unassigned and related training sessions were removed.",
        "unassigned_members": len(assigned_members.data or []),
        "deleted_sessions": len(sessions.data or [])
    }

# ==================== Members CRUD & Enrollment ====================
@app.get("/api/members", response_model=List[MemberResponse], tags=["Members"])
def list_members(status_filter: Optional[str] = Query(None, description="Filter by status (ACTIVE, EXPIRING_SOON, EXPIRED)")):
    supabase = get_supabase_client()
    res = supabase.table("members").select("*, membership_plans(*), trainers(*)").order("full_name").execute()
    members = res.data or []

    today = date.today()
    for m in members:
        exp = datetime.strptime(m["expiry_date"], "%Y-%m-%d").date() if m.get("expiry_date") else None
        m["status"] = compute_member_status(exp)

    if status_filter:
        members = [m for m in members if m["status"] == status_filter]
    return members

@app.get("/api/members/{member_id}", response_model=MemberResponse, tags=["Members"])
def get_member(member_id: str):
    supabase = get_supabase_client()
    res = supabase.table("members").select("*, membership_plans(*), trainers(*)").eq("id", member_id).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail="Member not found")
    m = res.data[0]
    exp = datetime.strptime(m["expiry_date"], "%Y-%m-%d").date() if m.get("expiry_date") else None
    m["status"] = compute_member_status(exp)
    return m

@app.get("/api/members/{member_id}/my-dashboard", tags=["Members"])
def member_self_dashboard(member_id: str, user: dict = Depends(require_auth)):
    """Member's personal dashboard — their own sessions, attendance, payment history, and live chart datasets."""
    from collections import defaultdict
    supabase = get_supabase_client()
    # Enforce role-based access: members can only see their own dashboard; admins can see any
    if user["role"] == "member" and str(user.get("linked_member_id")) != str(member_id):
        raise HTTPException(status_code=403, detail="Access denied: you can only view your own dashboard")

    mem_res = supabase.table("members").select("*, membership_plans(*), trainers(*)").eq("id", member_id).execute()
    if not mem_res.data:
        raise HTTPException(status_code=404, detail="Member record not found")
    m = mem_res.data[0]
    exp = datetime.strptime(str(m["expiry_date"])[:10], "%Y-%m-%d").date() if m.get("expiry_date") else None
    m["status"] = compute_member_status(exp)

    sessions_res = supabase.table("training_sessions").select("*, trainers(full_name, specialization)").eq("member_id", member_id).order("session_date", desc=True).execute()
    att_res = supabase.table("attendance").select("check_in_time, membership_status_at_checkin").eq("member_id", member_id).order("check_in_time", desc=True).execute()
    pay_res = supabase.table("payments").select("*, membership_plans(name)").eq("member_id", member_id).order("payment_date", desc=True).execute()

    all_sessions = sessions_res.data or []
    all_att = att_res.data or []
    all_pays = pay_res.data or []

    # 1. Real Attendance Check-ins by Month / Date
    att_by_date: dict = defaultdict(int)
    for a in all_att:
        d_str = str(a.get("check_in_time") or "")[:10]
        if d_str:
            att_by_date[d_str] += 1
    sorted_att_dates = sorted(att_by_date.keys())[-10:]
    att_labels = [datetime.strptime(d, "%Y-%m-%d").strftime("%b %d") for d in sorted_att_dates] if sorted_att_dates else ["No Check-Ins"]
    att_values = [att_by_date[d] for d in sorted_att_dates] if sorted_att_dates else [0]

    # 2. Real Session Status Breakdown
    ses_counts = {"Scheduled": 0, "Completed": 0, "Cancelled": 0, "No-Show": 0}
    for s in all_sessions:
        st = s.get("status")
        if st in ses_counts:
            ses_counts[st] += 1

    # 3. Real Payments by Date
    pay_sorted = sorted(all_pays, key=lambda p: str(p.get("payment_date") or ""))[-8:]
    pay_labels = [str(p.get("payment_date") or "")[:10] for p in pay_sorted] if pay_sorted else ["No Payments"]
    pay_values = [float(p.get("amount", 0)) for p in pay_sorted] if pay_sorted else [0.0]

    return {
        "member": m,
        "recent_sessions": all_sessions[:10],
        "recent_attendance": all_att[:15],
        "payment_history": all_pays,
        "charts": {
            "attendance_trend": {
                "labels": att_labels,
                "datasets": [{
                    "label": "Gym Check-Ins",
                    "data": att_values,
                    "backgroundColor": "#a78bfa",
                    "borderColor": "#c4b5fd",
                    "borderWidth": 2,
                    "borderRadius": 6
                }]
            },
            "session_breakdown": {
                "labels": ["Scheduled", "Completed", "Cancelled", "No-Show"],
                "datasets": [{
                    "label": "Sessions",
                    "data": [ses_counts["Scheduled"], ses_counts["Completed"], ses_counts["Cancelled"], ses_counts["No-Show"]],
                    "backgroundColor": ["#7c3aed", "#22c55e", "#ef4444", "#f59e0b"],
                    "borderColor": "#201832",
                    "borderWidth": 2
                }]
            },
            "payment_history_chart": {
                "labels": pay_labels,
                "datasets": [{
                    "label": "Amount Paid ($)",
                    "data": pay_values,
                    "borderColor": "#a78bfa",
                    "backgroundColor": "rgba(167, 139, 250, 0.22)",
                    "borderWidth": 3,
                    "fill": True,
                    "tension": 0.35,
                    "pointBackgroundColor": "#ddd6fe",
                    "pointRadius": 4
                }]
            }
        }
    }

@app.post("/api/members", status_code=status.HTTP_201_CREATED, tags=["Members"])
def enroll_member(member: MemberCreate):
    """
    Enroll a new member:
    1. Validates & normalizes inputs (checks duplicate email).
    2. Calculates plan expiry and records enrollment payment.
    3. Auto-generates unique Member ID (FZ-MEM-XXX) and secure password.
    4. Hashes password using bcrypt and creates gym_users authentication row.
    5. Returns generated credentials for one-time display on success screen.
    """
    supabase = get_supabase_client()
    payload = member.model_dump()
    init_amt = payload.pop("initial_payment_amount", None)
    init_method = payload.pop("initial_payment_method", None)

    # Normalize fields
    email = (payload.get("email") or "").strip().lower()
    full_name = (payload.get("full_name") or "").strip()
    phone = (payload.get("phone") or "").strip()
    payload["email"] = email
    payload["full_name"] = full_name
    payload["phone"] = phone

    if not email:
        raise HTTPException(status_code=400, detail="Email address is required.")
    if not full_name:
        raise HTTPException(status_code=400, detail="Member full name is required.")
    if not phone:
        raise HTTPException(status_code=400, detail="Phone number is required.")

    # Clean UUID fields: prevent empty string from violating UUID format
    if not payload.get("current_plan_id") or payload.get("current_plan_id") == "":
        payload["current_plan_id"] = None
    if not payload.get("assigned_trainer_id") or payload.get("assigned_trainer_id") == "":
        payload["assigned_trainer_id"] = None

    # Pre-check for duplicate email in Supabase
    try:
        check_email = supabase.table("members").select("id, full_name").eq("email", email).execute()
        if check_email.data:
            existing_mem = check_email.data[0]
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Email '{email}' is already registered to '{existing_mem['full_name']}'. Please use a different email address."
            )
    except HTTPException:
        raise
    except Exception as e:
        print(f"Email pre-check notice: {e}")

    today = date.today()
    payload["join_date"] = today.isoformat()

    if payload.get("current_plan_id"):
        try:
            plan_res = supabase.table("membership_plans").select("duration_days, price").eq("id", payload["current_plan_id"]).execute()
            if plan_res.data:
                dur = plan_res.data[0]["duration_days"]
                payload["expiry_date"] = (today + timedelta(days=dur)).isoformat()
                payload["status"] = "ACTIVE"
                if init_amt is None:
                    init_amt = plan_res.data[0]["price"]
            else:
                payload["current_plan_id"] = None
                payload["status"] = "PENDING"
        except Exception:
            payload["current_plan_id"] = None
            payload["status"] = "PENDING"
    else:
        payload["status"] = "ACTIVE"

    for k in ["join_date", "expiry_date"]:
        if isinstance(payload.get(k), (date, datetime)):
            payload[k] = payload[k].isoformat()

    # Step 1: Insert member into Supabase
    try:
        member_res = supabase.table("members").insert(payload).execute()
        if not member_res.data:
            raise HTTPException(status_code=400, detail="Failed to create member record in Supabase.")
        new_member = member_res.data[0]
        member_id = new_member["id"]
    except HTTPException:
        raise
    except Exception as e:
        err_str = str(e)
        if "duplicate key" in err_str or "23505" in err_str:
            if "members_email_key" in err_str:
                detail = f"Email '{email}' is already registered in the gym system. Please use another email."
            elif "members_phone_key" in err_str:
                detail = f"Phone '{phone}' is already registered in the gym system."
            else:
                detail = "A member record with these details already exists."
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=detail)
        raise HTTPException(status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"Database error during member registration: {err_str}")

    try:
        # Step 2: Record initial payment if collected
        if init_amt and float(init_amt) > 0:
            rec_num = f"FZ-REC-{datetime.now().strftime('%Y%m%d%H%M%S')}-{secrets.randbelow(900)+100}"
            pay_payload = {
                "member_id": member_id,
                "plan_id": new_member.get("current_plan_id"),
                "amount": float(init_amt),
                "payment_date": today.isoformat(),
                "payment_method": init_method or "Card",
                "payment_type": "Enrollment",
                "receipt_number": rec_num,
                "notes": "Initial enrollment fee collected at registration."
            }
            try:
                supabase.table("payments").insert(pay_payload).execute()
            except Exception as pay_err:
                print(f"Notice: Payment record warning: {pay_err}")

        # Step 3: Auto-generate unique login ID & bcrypt hashed password
        login_id = generate_unique_member_login_id(supabase)
        temp_password = generate_secure_password(12)
        pw_hash = hash_password(temp_password)

        inserted_user = None
        for attempt in range(5):
            try:
                u_res = supabase.table("gym_users").insert({
                    "login_id": login_id,
                    "password_hash": pw_hash,
                    "role": "member",
                    "linked_member_id": member_id,
                    "display_name": new_member["full_name"],
                    "is_active": True
                }).execute()
                if u_res.data:
                    inserted_user = u_res.data[0]
                    break
            except Exception:
                login_id = generate_unique_member_login_id(supabase)

        if not inserted_user:
            raise HTTPException(status_code=500, detail="Failed to create member authentication account in gym_users.")

        # Step 4: Re-fetch full member with relations
        try:
            full_res = supabase.table("members").select("*, membership_plans(*), trainers(*)").eq("id", member_id).execute()
            member_data = full_res.data[0] if full_res.data else new_member
        except Exception:
            member_data = new_member

        return {
            **member_data,
            "_credentials": {
                "login_id": login_id,
                "temp_password": temp_password,
                "full_name": new_member["full_name"],
                "email": new_member["email"],
                "role": "member",
                "message": "Account created successfully. Use these credentials to log in to the Member Portal."
            }
        }
    except Exception as e:
        # Rollback orphaned member record if authentication account creation fails
        try:
            supabase.table("members").delete().eq("id", member_id).execute()
        except Exception:
            pass
        if isinstance(e, HTTPException):
            raise e
        raise HTTPException(status_code=500, detail=f"Member enrollment failed: {str(e)}")

@app.put("/api/members/{member_id}", response_model=MemberResponse, tags=["Members"])
def update_member(member_id: str, member: MemberUpdate):
    supabase = get_supabase_client()
    update_data = {k: v for k, v in member.model_dump().items() if v is not None}
    for k in ["expiry_date"]:
        if isinstance(update_data.get(k), (date, datetime)):
            update_data[k] = update_data[k].isoformat()
    res = supabase.table("members").update(update_data).eq("id", member_id).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail="Member not found or update failed")
    full_res = supabase.table("members").select("*, membership_plans(*), trainers(*)").eq("id", member_id).execute()
    return full_res.data[0]

@app.delete("/api/members/{member_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Members"])
def delete_member(member_id: str):
    supabase = get_supabase_client()
    try:
        supabase.table("gym_users").delete().eq("linked_member_id", member_id).execute()
    except Exception:
        pass
    supabase.table("members").delete().eq("id", member_id).execute()
    return None

# ==================== Payments & Fee Collection ====================
@app.get("/api/payments", response_model=List[PaymentResponse], tags=["Payments & Fee Collection"])
def list_payments(member_id: Optional[str] = Query(None)):
    supabase = get_supabase_client()
    query = supabase.table("payments").select("*, members(full_name, email), membership_plans(name)")
    if member_id:
        query = query.eq("member_id", member_id)
    res = query.order("payment_date", desc=True).execute()
    return res.data or []

@app.post("/api/payments", response_model=PaymentResponse, status_code=status.HTTP_201_CREATED, tags=["Payments & Fee Collection"])
def record_payment(payment: PaymentCreate):
    """Record fee payment and optionally extend/renew membership expiry automatically."""
    supabase = get_supabase_client()
    payload = payment.model_dump()
    renew = payload.pop("renew_membership", True)

    if not payload.get("receipt_number"):
        payload["receipt_number"] = f"FZ-REC-{datetime.now().strftime('%Y%m%d%H%M%S')}"

    if isinstance(payload.get("payment_date"), (date, datetime)):
        payload["payment_date"] = payload["payment_date"].isoformat()

    res = supabase.table("payments").insert(payload).execute()
    if not res.data:
        raise HTTPException(status_code=400, detail="Failed to record payment")
    saved_payment = res.data[0]

    if renew and payload.get("plan_id"):
        plan_res = supabase.table("membership_plans").select("duration_days").eq("id", payload["plan_id"]).execute()
        if plan_res.data:
            dur = plan_res.data[0]["duration_days"]
            mem_res = supabase.table("members").select("expiry_date").eq("id", payload["member_id"]).execute()
            today = date.today()
            current_exp = None
            if mem_res.data and mem_res.data[0].get("expiry_date"):
                try:
                    current_exp = datetime.strptime(mem_res.data[0]["expiry_date"], "%Y-%m-%d").date()
                except Exception:
                    current_exp = None
            base_date = current_exp if (current_exp and current_exp > today) else today
            new_expiry = base_date + timedelta(days=dur)
            supabase.table("members").update({
                "expiry_date": new_expiry.isoformat(),
                "current_plan_id": payload["plan_id"],
                "status": "ACTIVE"
            }).eq("id", payload["member_id"]).execute()

    full_pay = supabase.table("payments").select("*, members(full_name, email), membership_plans(name)").eq("id", saved_payment["id"]).execute()
    return full_pay.data[0]

# ==================== Training Sessions with Anti-Collision ====================
@app.get("/api/training-sessions", response_model=List[TrainingSessionResponse], tags=["Training Sessions"])
def list_sessions(trainer_id: Optional[str] = None, member_id: Optional[str] = None, session_date: Optional[date] = None):
    supabase = get_supabase_client()
    query = supabase.table("training_sessions").select("*, members(full_name, phone), trainers(full_name, specialization)")
    if trainer_id:
        query = query.eq("trainer_id", trainer_id)
    if member_id:
        query = query.eq("member_id", member_id)
    if session_date:
        query = query.eq("session_date", session_date.isoformat())
    res = query.order("session_date", desc=True).order("start_time").execute()
    return res.data or []

@app.get("/api/trainers/{trainer_id}/my-dashboard", tags=["Trainers"])
def trainer_self_dashboard(trainer_id: str, user: dict = Depends(require_auth)):
    """Trainer's personal dashboard — their own sessions, assigned members, and live chart datasets."""
    from collections import defaultdict
    supabase = get_supabase_client()
    if user["role"] == "trainer" and str(user.get("linked_trainer_id")) != str(trainer_id):
        raise HTTPException(status_code=403, detail="Access denied: you can only view your own dashboard")

    trainer_res = supabase.table("trainers").select("*").eq("id", trainer_id).execute()
    if not trainer_res.data:
        raise HTTPException(status_code=404, detail="Trainer not found")

    today = date.today()
    today_iso = today.isoformat()
    all_sessions_res = supabase.table("training_sessions").select("*, members(full_name, phone, expiry_date)") \
        .eq("trainer_id", trainer_id).order("session_date").order("start_time").execute()

    assigned_members_res = supabase.table("members").select("id, full_name, email, phone, expiry_date, status") \
        .eq("assigned_trainer_id", trainer_id).execute()

    all_sessions = all_sessions_res.data or []
    assigned_members = assigned_members_res.data or []

    upcoming_sessions = [
        s for s in all_sessions
        if str(s.get("session_date") or "")[:10] >= today_iso and s.get("status") == "Scheduled"
    ]
    past_sessions = sorted(
        [
            s for s in all_sessions
            if str(s.get("session_date") or "")[:10] < today_iso or s.get("status") != "Scheduled"
        ],
        key=lambda s: (str(s.get("session_date") or ""), str(s.get("start_time") or "")),
        reverse=True,
    )[:20]

    # 1. Real Session Outcomes Breakdown
    ses_counts = {"Scheduled": 0, "Completed": 0, "Cancelled": 0, "No-Show": 0}
    trainee_counts: dict = defaultdict(int)
    for m in assigned_members:
        trainee_counts[m.get("full_name") or "Trainee"] = 0

    for s in all_sessions:
        st = s.get("status")
        if st in ses_counts:
            ses_counts[st] += 1
        m_name = (s.get("members") or {}).get("full_name")
        if m_name:
            trainee_counts[m_name] += 1

    trainee_labels = list(trainee_counts.keys()) if trainee_counts else ["No Trainees"]
    trainee_data = [trainee_counts[k] for k in trainee_labels] if trainee_counts else [0]

    # 2. Sessions by Date Timeline
    ses_by_date: dict = defaultdict(int)
    for s in all_sessions:
        d_str = str(s.get("session_date") or "")[:10]
        if d_str:
            ses_by_date[d_str] += 1
    sorted_dates = sorted(ses_by_date.keys())[-8:]
    timeline_labels = [d for d in sorted_dates] if sorted_dates else ["No Sessions"]
    timeline_data = [ses_by_date[d] for d in sorted_dates] if sorted_dates else [0]

    TRAINEE_PALETTE = ["#059669", "#0d9488", "#10b981", "#14b8a6", "#34d399", "#6ee7b7"]

    return {
        "trainer": trainer_res.data[0],
        "upcoming_sessions": upcoming_sessions,
        "past_sessions": past_sessions,
        "assigned_members": assigned_members,
        "charts": {
            "session_status_breakdown": {
                "labels": ["Scheduled", "Completed", "Cancelled", "No-Show"],
                "datasets": [{
                    "label": "Sessions",
                    "data": [ses_counts["Scheduled"], ses_counts["Completed"], ses_counts["Cancelled"], ses_counts["No-Show"]],
                    "backgroundColor": ["#10b981", "#34d399", "#ef4444", "#f59e0b"],
                    "borderColor": "#102b24",
                    "borderWidth": 2
                }]
            },
            "trainee_session_load": {
                "labels": trainee_labels,
                "datasets": [{
                    "label": "Total Sessions",
                    "data": trainee_data,
                    "backgroundColor": [TRAINEE_PALETTE[i % len(TRAINEE_PALETTE)] for i in range(len(trainee_labels))],
                    "borderColor": "#34d399",
                    "borderWidth": 1,
                    "borderRadius": 6
                }]
            },
            "session_timeline": {
                "labels": timeline_labels,
                "datasets": [{
                    "label": "Sessions Scheduled",
                    "data": timeline_data,
                    "borderColor": "#14b8a6",
                    "backgroundColor": "rgba(20, 184, 166, 0.22)",
                    "borderWidth": 3,
                    "fill": True,
                    "tension": 0.35,
                    "pointBackgroundColor": "#2dd4bf",
                    "pointRadius": 4
                }]
            }
        }
    }

@app.post("/api/training-sessions", response_model=TrainingSessionResponse, status_code=status.HTTP_201_CREATED, tags=["Training Sessions"])
def schedule_session(session: TrainingSessionCreate):
    """Schedules a trainer session with Double-Booking Collision Prevention."""
    supabase = get_supabase_client()
    payload = session.model_dump()
    s_date = payload["session_date"].isoformat() if isinstance(payload["session_date"], (date, datetime)) else payload["session_date"]
    t_id = payload["trainer_id"]
    new_start = payload["start_time"]
    new_end = payload["end_time"]

    existing_res = supabase.table("training_sessions") \
        .select("id, start_time, end_time, status, members(full_name)") \
        .eq("trainer_id", t_id).eq("session_date", s_date).neq("status", "Cancelled").execute()

    for s in (existing_res.data or []):
        if (new_start < s["end_time"]) and (new_end > s["start_time"]):
            member_name = (s.get("members") or {}).get("full_name", "Another member")
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Double-Booking Conflict: Trainer is already booked from {s['start_time']} to {s['end_time']} with {member_name}."
            )

    payload["session_date"] = s_date
    res = supabase.table("training_sessions").insert(payload).execute()
    if not res.data:
        raise HTTPException(status_code=400, detail="Failed to schedule training session")

    full_res = supabase.table("training_sessions").select("*, members(full_name, phone), trainers(full_name, specialization)").eq("id", res.data[0]["id"]).execute()
    return full_res.data[0]

# ==================== Upgraded Member & Trainer Endpoints ====================

@app.put("/api/members/{member_id}/profile", tags=["Members"])
def update_member_profile(member_id: str, profile: MemberProfileUpdate):
    supabase = get_supabase_client()
    data = {k: v for k, v in profile.model_dump().items() if v is not None}
    res = supabase.table("members").update(data).eq("id", member_id).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail="Member not found")
    return res.data[0]

@app.get("/api/members/{member_id}/renewal-info", tags=["Members"])
def get_member_renewal_info(member_id: str):
    supabase = get_supabase_client()
    mem_res = supabase.table("members").select("*, membership_plans(*)").eq("id", member_id).execute()
    if not mem_res.data:
        raise HTTPException(status_code=404, detail="Member not found")
    member = mem_res.data[0]
    plans_res = supabase.table("membership_plans").select("*").eq("is_active", True).execute()
    
    expiry = datetime.strptime(member["expiry_date"], "%Y-%m-%d").date() if member.get("expiry_date") else None
    days_left = (expiry - date.today()).days if expiry else 0
    
    return {
        "member": member,
        "days_left": days_left,
        "is_expired": days_left < 0 if expiry else True,
        "available_plans": plans_res.data or []
    }

@app.post("/api/members/{member_id}/renewal-request", tags=["Members"])
def request_membership_renewal(member_id: str, req: RenewalRequestCreate):
    supabase = get_supabase_client()
    mem_res = supabase.table("members").select("full_name").eq("id", member_id).execute()
    mem_name = mem_res.data[0]["full_name"] if mem_res.data else "Member"
    
    plan_res = supabase.table("membership_plans").select("name").eq("id", req.plan_id).execute()
    plan_name = plan_res.data[0]["name"] if plan_res.data else req.plan_id
    
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO notifications (id, recipient_role, recipient_id, title, message, type, is_read, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (str(uuid.uuid4()), "admin", None, "Membership Renewal Request", f"{mem_name} requested renewal for '{plan_name}'. Notes: {req.notes or 'None'}", "renewal", 0, datetime.now().isoformat())
    )
    conn.commit()
    conn.close()
    return {"message": "Renewal request submitted to the gym administration. Front desk will contact you!"}

@app.post("/api/training-sessions/book", tags=["Training Sessions"])
def book_training_session(req: SessionBookRequest):
    supabase = get_supabase_client()
    
    # Anti-collision check: verify trainer doesn't already have an active session at that date & overlapping time
    conflict_res = supabase.table("training_sessions").select("*") \
        .eq("trainer_id", req.trainer_id) \
        .eq("session_date", str(req.session_date)) \
        .neq("status", "Cancelled") \
        .execute()
    
    new_start = req.start_time
    new_end = req.end_time
    for s in (conflict_res.data or []):
        s_start = s["start_time"]
        s_end = s["end_time"]
        if max(s_start, new_start) < min(s_end, new_end):
            raise HTTPException(
                status_code=409,
                detail=f"Trainer collision: Trainer is already scheduled from {s_start} to {s_end} on {req.session_date}."
            )
            
    payload = {
        "member_id": req.member_id,
        "trainer_id": req.trainer_id,
        "session_date": str(req.session_date),
        "start_time": req.start_time,
        "end_time": req.end_time,
        "status": "Scheduled",
        "topic": req.topic or "Personal Training Session"
    }
    res = supabase.table("training_sessions").insert(payload).execute()
    if not res.data:
        raise HTTPException(status_code=400, detail="Failed to book session")
    
    created_session = res.data[0]
    
    # Notify trainer
    try:
        mem_res = supabase.table("members").select("full_name").eq("id", req.member_id).execute()
        mem_name = mem_res.data[0]["full_name"] if mem_res.data else "A member"
        conn = get_db()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO notifications (id, recipient_role, recipient_id, title, message, type, is_read, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (str(uuid.uuid4()), "trainer", req.trainer_id, "New Session Booking", f"{mem_name} booked a session on {req.session_date} at {req.start_time}.", "session", 0, datetime.now().isoformat())
        )
        conn.commit()
        conn.close()
    except Exception:
        pass
        
    return created_session

@app.put("/api/training-sessions/{session_id}/status", tags=["Training Sessions"])
def update_session_status(session_id: str, req: SessionStatusUpdate):
    supabase = get_supabase_client()
    update_data = {"status": req.status}
    if req.notes:
        update_data["topic"] = req.notes
    res = supabase.table("training_sessions").update(update_data).eq("id", session_id).execute()
    if not res.data:
        raise HTTPException(status_code=404, detail="Session not found")
    return res.data[0]

@app.post("/api/trainers/{trainer_id}/verify-attendance", tags=["Trainers"])
def verify_session_attendance(trainer_id: str, session_id: str = Query(...)):
    supabase = get_supabase_client()
    ses_res = supabase.table("training_sessions").select("*").eq("id", session_id).execute()
    if not ses_res.data:
        raise HTTPException(status_code=404, detail="Session not found")
    ses = ses_res.data[0]
    mem_res = supabase.table("members").select("expiry_date").eq("id", ses["member_id"]).execute()
    exp = None
    if mem_res.data and mem_res.data[0].get("expiry_date"):
        exp = datetime.strptime(str(mem_res.data[0]["expiry_date"])[:10], "%Y-%m-%d").date()
    att_status = compute_member_status(exp)
    supabase.table("training_sessions").update({"status": "Completed"}).eq("id", session_id).execute()
    att_payload = {
        "member_id": ses["member_id"],
        "check_in_time": datetime.now().isoformat(),
        "membership_status_at_checkin": att_status
    }
    supabase.table("attendance").insert(att_payload).execute()
    return {"message": "Session marked Completed and member attendance recorded successfully!", "session": ses}

@app.get("/api/trainers/{trainer_id}/members", tags=["Trainers"])
def get_trainer_members(trainer_id: str):
    supabase = get_supabase_client()
    mems_res = supabase.table("members").select("*, membership_plans(*)").eq("assigned_trainer_id", trainer_id).execute()
    members = mems_res.data or []
    
    conn = get_db()
    cur = conn.cursor()
    for m in members:
        cur.execute("SELECT COUNT(*) FROM workout_plans WHERE member_id = ?", (m["id"],))
        m["has_workout_plan"] = cur.fetchone()[0] > 0
        
        cur.execute("SELECT goal_text, progress_pct FROM fitness_goals WHERE member_id = ? ORDER BY created_at DESC LIMIT 1", (m["id"],))
        latest_goal = cur.fetchone()
        m["current_goal"] = dict(latest_goal) if latest_goal else None
        
        att = supabase.table("attendance").select("id", count="exact").eq("member_id", m["id"]).execute()
        m["attendance_count"] = att.count or 0
    conn.close()
    return members

@app.post("/api/workout-plans", tags=["Workout Plans"])
def create_workout_plan(plan: WorkoutPlanCreate):
    conn = get_db()
    cur = conn.cursor()
    plan_id = str(uuid.uuid4())
    now_str = datetime.now().isoformat()
    cur.execute(
        "INSERT INTO workout_plans (id, trainer_id, member_id, title, goal, notes, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (plan_id, plan.trainer_id, plan.member_id, plan.title, plan.goal, plan.notes, now_str)
    )
    for ex in plan.exercises:
        ex_id = str(uuid.uuid4())
        cur.execute(
            "INSERT INTO workout_exercises (id, workout_plan_id, day_of_week, exercise_name, category, sets, reps, rest_seconds, order_idx) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (ex_id, plan_id, ex.day_of_week, ex.exercise_name, ex.category or "General", ex.sets, ex.reps, ex.rest_seconds, ex.order_idx)
        )
    conn.commit()
    conn.close()
    
    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO notifications (id, recipient_role, recipient_id, title, message, type, is_read, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (str(uuid.uuid4()), "member", plan.member_id, "New Workout Plan Assigned", f"Your trainer assigned: '{plan.title}'. Check it out in My Workout Plan!", "workout", 0, now_str)
        )
        conn.commit()
        conn.close()
    except Exception:
        pass
        
    return {"id": plan_id, "message": "Workout plan created and assigned successfully!"}

@app.get("/api/members/{member_id}/workout-plans", tags=["Workout Plans"])
def get_member_workout_plans(member_id: str):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM workout_plans WHERE member_id = ? ORDER BY created_at DESC", (member_id,))
    plans = [dict(row) for row in cur.fetchall()]
    for p in plans:
        cur.execute("SELECT * FROM workout_exercises WHERE workout_plan_id = ? ORDER BY order_idx, day_of_week", (p["id"],))
        p["exercises"] = [dict(row) for row in cur.fetchall()]
    conn.close()
    return plans

@app.get("/api/trainers/{trainer_id}/workout-plans", tags=["Workout Plans"])
def get_trainer_workout_plans(trainer_id: str):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM workout_plans WHERE trainer_id = ? ORDER BY created_at DESC", (trainer_id,))
    plans = [dict(row) for row in cur.fetchall()]
    for p in plans:
        cur.execute("SELECT * FROM workout_exercises WHERE workout_plan_id = ? ORDER BY order_idx", (p["id"],))
        p["exercises"] = [dict(row) for row in cur.fetchall()]
    conn.close()
    return plans

@app.post("/api/members/{member_id}/workout-logs", tags=["Workout Plans"])
def log_member_workout(member_id: str, log: WorkoutLogCreate):
    conn = get_db()
    cur = conn.cursor()
    log_id = str(uuid.uuid4())
    comp_date = log.completed_date or date.today().isoformat()
    now_str = datetime.now().isoformat()
    cur.execute(
        "INSERT INTO member_workout_logs (id, member_id, exercise_id, exercise_name, completed_date, sets_done, reps_done, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (log_id, member_id, log.exercise_id, log.exercise_name, comp_date, log.sets_done, log.reps_done, now_str)
    )
    conn.commit()
    conn.close()
    return {"id": log_id, "message": "Exercise completion logged successfully!"}

@app.get("/api/members/{member_id}/workout-logs", tags=["Workout Plans"])
def get_member_workout_logs(member_id: str):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM member_workout_logs WHERE member_id = ? ORDER BY completed_date DESC, created_at DESC", (member_id,))
    logs = [dict(row) for row in cur.fetchall()]
    conn.close()
    return logs

@app.get("/api/members/{member_id}/progress", tags=["Members"])
def get_member_progress(member_id: str):
    supabase = get_supabase_client()
    att_res = supabase.table("attendance").select("*").eq("member_id", member_id).order("check_in_time").execute()
    sessions_res = supabase.table("training_sessions").select("*").eq("member_id", member_id).execute()
    
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM member_workout_logs WHERE member_id = ?", (member_id,))
    completed_workouts_count = cur.fetchone()[0]
    
    cur.execute("SELECT * FROM fitness_goals WHERE member_id = ?", (member_id,))
    goals = [dict(row) for row in cur.fetchall()]
    conn.close()
    
    att_data = att_res.data or []
    sessions_data = sessions_res.data or []
    completed_sessions = [s for s in sessions_data if s["status"] == "Completed"]
    
    return {
        "total_checkins": len(att_data),
        "total_sessions": len(sessions_data),
        "completed_sessions": len(completed_sessions),
        "completed_exercises": completed_workouts_count,
        "goals": goals,
        "attendance_history": att_data[-14:]
    }

@app.get("/api/members/{member_id}/fitness-goals", tags=["Members"])
def get_member_goals(member_id: str):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM fitness_goals WHERE member_id = ? ORDER BY created_at DESC", (member_id,))
    goals = [dict(row) for row in cur.fetchall()]
    conn.close()
    return goals

@app.post("/api/members/{member_id}/fitness-goals", tags=["Members"])
def add_member_goal(member_id: str, goal: FitnessGoalCreate):
    conn = get_db()
    cur = conn.cursor()
    goal_id = str(uuid.uuid4())
    cur.execute(
        "INSERT INTO fitness_goals (id, member_id, goal_text, target_date, status, progress_pct, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (goal_id, member_id, goal.goal_text, goal.target_date, "IN_PROGRESS", goal.progress_pct or 0, datetime.now().isoformat())
    )
    conn.commit()
    conn.close()
    return {"id": goal_id, "message": "Fitness goal created!"}

@app.get("/api/trainers/{trainer_id}/availability", tags=["Trainers"])
def get_trainer_availability(trainer_id: str):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM trainer_availability WHERE trainer_id = ? ORDER BY day_of_week", (trainer_id,))
    slots = [dict(row) for row in cur.fetchall()]
    conn.close()
    if not slots:
        days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"]
        slots = [{"day_of_week": d, "start_time": "08:00", "end_time": "18:00", "is_active": 1} for d in days]
    return slots

@app.post("/api/trainers/{trainer_id}/availability", tags=["Trainers"])
def update_trainer_availability(trainer_id: str, req: AvailabilityUpdateRequest):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("DELETE FROM trainer_availability WHERE trainer_id = ?", (trainer_id,))
    for s in req.slots:
        cur.execute(
            "INSERT INTO trainer_availability (id, trainer_id, day_of_week, start_time, end_time, is_active) VALUES (?, ?, ?, ?, ?, ?)",
            (str(uuid.uuid4()), trainer_id, s.day_of_week, s.start_time, s.end_time, 1 if s.is_active else 0)
        )
    conn.commit()
    conn.close()
    return {"message": "Availability updated successfully!"}

@app.get("/api/trainers/{trainer_id}/library", tags=["Trainers"])
def get_exercise_library(trainer_id: str):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM exercise_library WHERE trainer_id IS NULL OR trainer_id = ? ORDER BY category, name", (trainer_id,))
    exercises = [dict(row) for row in cur.fetchall()]
    conn.close()
    return exercises

@app.post("/api/trainers/{trainer_id}/library", tags=["Trainers"])
def add_exercise_to_library(trainer_id: str, name: str = Query(...), category: str = Query(...), default_sets: int = 3, default_reps: int = 10, instructions: Optional[str] = None):
    conn = get_db()
    cur = conn.cursor()
    ex_id = str(uuid.uuid4())
    cur.execute(
        "INSERT INTO exercise_library (id, trainer_id, name, category, default_sets, default_reps, instructions) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (ex_id, trainer_id, name, category, default_sets, default_reps, instructions)
    )
    conn.commit()
    conn.close()
    return {"id": ex_id, "message": "Exercise added to library!"}

@app.post("/api/trainers/{trainer_id}/announcements", tags=["Trainers"])
def post_announcement(trainer_id: str, req: AnnouncementCreate):
    supabase = get_supabase_client()
    trn_res = supabase.table("trainers").select("full_name").eq("id", trainer_id).execute()
    t_name = trn_res.data[0]["full_name"] if trn_res.data else "Trainer"
    
    conn = get_db()
    cur = conn.cursor()
    ann_id = str(uuid.uuid4())
    now_str = datetime.now().isoformat()
    cur.execute(
        "INSERT INTO announcements (id, trainer_id, trainer_name, title, message, target_type, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (ann_id, trainer_id, t_name, req.title, req.message, req.target_type or 'ALL', now_str)
    )
    mems = supabase.table("members").select("id").eq("assigned_trainer_id", trainer_id).execute()
    for m in (mems.data or []):
        cur.execute(
            "INSERT INTO notifications (id, recipient_role, recipient_id, title, message, type, is_read, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (str(uuid.uuid4()), "member", m["id"], f"Announcement from {t_name}: {req.title}", req.message, "announcement", 0, now_str)
        )
    conn.commit()
    conn.close()
    return {"id": ann_id, "message": "Announcement broadcast successfully!"}

@app.get("/api/announcements", tags=["Announcements"])
def list_announcements():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM announcements ORDER BY created_at DESC LIMIT 20")
    anns = [dict(row) for row in cur.fetchall()]
    conn.close()
    return anns

@app.get("/api/notifications", tags=["Notifications"])
def get_notifications(role: str = Query(...), recipient_id: Optional[str] = Query(None)):
    conn = get_db()
    cur = conn.cursor()
    if role == "admin":
        cur.execute("SELECT * FROM notifications WHERE recipient_role = 'admin' ORDER BY created_at DESC LIMIT 30")
    else:
        cur.execute("SELECT * FROM notifications WHERE (recipient_role = ? AND (recipient_id = ? OR recipient_id IS NULL)) ORDER BY created_at DESC LIMIT 30", (role, recipient_id))
    notifications = [dict(row) for row in cur.fetchall()]
    conn.close()
    return notifications

@app.put("/api/notifications/{notification_id}/read", tags=["Notifications"])
def mark_notification_read(notification_id: str):
    conn = get_db()
    cur = conn.cursor()
    cur.execute("UPDATE notifications SET is_read = 1 WHERE id = ?", (notification_id,))
    conn.commit()
    conn.close()
    return {"message": "Notification marked as read"}

@app.post("/api/support-tickets", tags=["Support"])
def submit_support_ticket(req: SupportTicketCreate):
    supabase = get_supabase_client()
    mem_res = supabase.table("members").select("full_name").eq("id", req.member_id).execute()
    mem_name = mem_res.data[0]["full_name"] if mem_res.data else "Member"
    
    conn = get_db()
    cur = conn.cursor()
    ticket_id = str(uuid.uuid4())
    now_str = datetime.now().isoformat()
    cur.execute(
        "INSERT INTO support_tickets (id, member_id, member_name, subject, category, message, status, created_at) VALUES (?, ?, ?, ?, ?, ?, 'OPEN', ?)",
        (ticket_id, req.member_id, mem_name, req.subject, req.category, req.message, now_str)
    )
    cur.execute(
        "INSERT INTO notifications (id, recipient_role, recipient_id, title, message, type, is_read, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (str(uuid.uuid4()), "admin", None, f"New Support Ticket from {mem_name}", f"[{req.category}] {req.subject}", "support", 0, now_str)
    )
    conn.commit()
    conn.close()
    return {"id": ticket_id, "message": "Support ticket submitted successfully. Our team will review it!"}

@app.get("/api/support-tickets", tags=["Support"])
def list_support_tickets(member_id: Optional[str] = Query(None)):
    conn = get_db()
    cur = conn.cursor()
    if member_id:
        cur.execute("SELECT * FROM support_tickets WHERE member_id = ? ORDER BY created_at DESC", (member_id,))
    else:
        cur.execute("SELECT * FROM support_tickets ORDER BY created_at DESC")
    tickets = [dict(row) for row in cur.fetchall()]
    conn.close()
    return tickets

@app.put("/api/support-tickets/{ticket_id}/reply", tags=["Support"])
def reply_support_ticket(ticket_id: str, req: SupportTicketReply):
    conn = get_db()
    cur = conn.cursor()
    now_str = datetime.now().isoformat()
    cur.execute(
        "UPDATE support_tickets SET admin_reply = ?, status = ?, updated_at = ? WHERE id = ?",
        (req.admin_reply, req.status, now_str, ticket_id)
    )
    cur.execute("SELECT member_id, subject FROM support_tickets WHERE id = ?", (ticket_id,))
    row = cur.fetchone()
    if row:
        m_id, subj = row["member_id"], row["subject"]
        cur.execute(
            "INSERT INTO notifications (id, recipient_role, recipient_id, title, message, type, is_read, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (str(uuid.uuid4()), "member", m_id, f"Support Ticket Updated: {subj}", f"Admin reply: {req.admin_reply}", "support", 0, now_str)
        )
    conn.commit()
    conn.close()
    return {"message": "Support ticket replied successfully"}

# ==================== Attendance & Cross-Referenced Check-in ====================
@app.get("/api/attendance", response_model=List[AttendanceResponse], tags=["Attendance"])
def list_attendance(today_only: bool = False):
    supabase = get_supabase_client()
    query = supabase.table("attendance").select("*, members(full_name, email, phone, status, expiry_date)")
    if today_only:
        today_iso = date.today().isoformat()
        query = query.gte("check_in_time", f"{today_iso}T00:00:00")
    res = query.order("check_in_time", desc=True).limit(50).execute()
    return res.data or []

@app.post("/api/attendance/check-in", response_model=CheckInResult, tags=["Attendance"])
def member_check_in(req: AttendanceCheckInRequest):
    """Real-time member check-in cross-referencing membership status."""
    supabase = get_supabase_client()
    mem_res = supabase.table("members").select("id, full_name, expiry_date, status").eq("id", req.member_id).execute()
    if not mem_res.data:
        raise HTTPException(status_code=404, detail="Member ID not recognized")

    member = mem_res.data[0]
    exp = datetime.strptime(member["expiry_date"], "%Y-%m-%d").date() if member.get("expiry_date") else None
    current_status = compute_member_status(exp)

    att_payload = {
        "member_id": member["id"],
        "check_in_time": datetime.now().isoformat(),
        "membership_status_at_checkin": current_status
    }
    att_res = supabase.table("attendance").insert(att_payload).execute()
    att_id = att_res.data[0]["id"] if att_res.data else ""

    if current_status == "EXPIRED":
        return CheckInResult(access_granted=False, status="EXPIRED",
            message=f"MEMBERSHIP EXPIRED on {member['expiry_date']}. Collect renewal fee before granting entry.",
            member_name=member["full_name"], expiry_date=exp, attendance_id=att_id)
    elif current_status == "EXPIRING_SOON":
        days_left = (exp - date.today()).days if exp else 0
        return CheckInResult(access_granted=True, status="EXPIRING_SOON",
            message=f"Access Granted. NOTE: Membership expires in {days_left} day(s) on {member['expiry_date']}.",
            member_name=member["full_name"], expiry_date=exp, attendance_id=att_id)
    else:
        return CheckInResult(access_granted=True, status="ACTIVE",
            message="Access Granted. Welcome to FitZone Gym!",
            member_name=member["full_name"], expiry_date=exp, attendance_id=att_id)

# ==================== System Health ====================
@app.get("/api/health", tags=["System"])
def health_check():
    supabase = get_supabase_client()
    m_count = supabase.table("members").select("id", count="exact").execute().count
    p_count = supabase.table("payments").select("id", count="exact").execute().count
    return {
        "status": "healthy",
        "system": "FitZone Gym Management System v3.1",
        "supabase_connected": True,
        "project_url": SUPABASE_URL,
        "total_members": m_count or 0,
        "total_payments": p_count or 0
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
