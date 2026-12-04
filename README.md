# ⚡ FitTrack — Gym Membership and Fee Management System
**Operational Context:** FitZone Gym  
**Database Systems Project — Phase 1 & Implementation**  
**Tech Stack:** Python FastAPI + Uvicorn + Supabase PostgreSQL (Postgres 17) + Vanilla JS / HTML5 / CSS3  

---

## 1. Project Overview & Operational Context

**FitZone Gym** is a mid-sized local fitness facility offering flexible membership plans (Monthly Standard, Quarterly Saver, Annual Elite) alongside optional 1-on-1 personal training sessions. 

Key stakeholders:
* **Front-Desk Receptionists:** Enroll new members, collect fees, issue payment receipts, and verify daily check-ins.
* **Gym Managers / Administrators:** Monitor total revenue, audit membership expiration dates, and oversee gym utilization.
* **Trainers:** Manage personal training schedules and member workout appointments.
* **Gym Members:** Enrolled athletes with active or expiring memberships.

---

## 2. Core Problems Solved

1. **Separation of Member Records and Payment Receipts:**
   * *Previous Method:* Member registration was handwritten in a notebook, while payments were kept on a disconnected spreadsheet.
   * *FitTrack Solution:* A single relational PostgreSQL database ties each member directly to their plan, payment history, and auto-computed expiry dates.
2. **Delayed Expiry Detection & Unchecked Access:**
   * *Previous Method:* Expired members were inadvertently allowed to check in because attendance was tracked on a paper sign-in sheet with no link to payment status.
   * *FitTrack Solution:* The **Real-Time Attendance Check-In** cross-references the member's live expiry date. If expired, access is blocked and reception is alerted immediately to collect renewal fees.
3. **Trainer Double-Booking & Scheduling Conflicts:**
   * *Previous Method:* Trainer appointments were verbally coordinated or texted in a WhatsApp chat, leading to overlapping session conflicts.
   * *FitTrack Solution:* The booking engine automatically checks existing bookings for that trainer and blocks any overlapping time slot with an `HTTP 409 Conflict`.
4. **Manual Revenue Reporting:**
   * *Previous Method:* Managers took hours to tally monthly fee collections from paper books.
   * *FitTrack Solution:* Automated operational dashboard with live total revenue, active vs. expired member counts, and daily attendance logs.

---

## 3. Relational Database Schema (Supabase PostgreSQL)

The database schema is deployed on **Supabase PostgreSQL** in the `public` schema with Row Level Security (RLS) enabled on all tables:

```text
membership_plans (1) ────< (N) members (1) ────< (N) payments
                                  │   │
                                  │   └──< (N) attendance
                                  │
trainers (1) ─────────────< (N) training_sessions (N) >──── members (1)
```

### Table Definitions & Constraints

1. **`membership_plans`**
   * `id` (`uuid`, PK, `default gen_random_uuid()`)
   * `name` (`text`, UNIQUE, e.g. "Monthly Standard", "Quarterly Saver", "Annual Elite")
   * `duration_days` (`integer`, check > 0)
   * `price` (`numeric(10, 2)`, check >= 0)
   * `description` (`text`)
   * `is_active` (`boolean`, default true)

2. **`trainers`**
   * `id` (`uuid`, PK, `default gen_random_uuid()`)
   * `full_name` (`text`, NOT NULL)
   * `email` (`text`, UNIQUE, NOT NULL)
   * `phone` (`text`, NOT NULL)
   * `specialization` (`text`, NOT NULL)
   * `is_available` (`boolean`, default true)

3. **`members`**
   * `id` (`uuid`, PK, `default gen_random_uuid()`)
   * `full_name` (`text`, NOT NULL)
   * `email` (`text`, UNIQUE, NOT NULL)
   * `phone` (`text`, NOT NULL)
   * `address` (`text`)
   * `emergency_contact` (`text`)
   * `join_date` (`date`, default CURRENT_DATE)
   * `current_plan_id` (`uuid`, FK $\to$ `membership_plans.id`)
   * `expiry_date` (`date`)
   * `assigned_trainer_id` (`uuid`, FK $\to$ `trainers.id`)
   * `status` (`text`, check in `ACTIVE`, `EXPIRING_SOON`, `EXPIRED`, `PENDING`)

4. **`payments`**
   * `id` (`uuid`, PK, `default gen_random_uuid()`)
   * `member_id` (`uuid`, FK $\to$ `members.id` ON DELETE CASCADE)
   * `plan_id` (`uuid`, FK $\to$ `membership_plans.id`)
   * `amount` (`numeric(10, 2)`, check >= 0)
   * `payment_date` (`date`, default CURRENT_DATE)
   * `payment_method` (`text`, check in `Cash`, `Card`, `UPI`, `Bank Transfer`)
   * `payment_type` (`text`, check in `Enrollment`, `Renewal`, `Personal Training`, `Other`)
   * `receipt_number` (`text`, UNIQUE)

5. **`training_sessions`**
   * `id` (`uuid`, PK, `default gen_random_uuid()`)
   * `member_id` (`uuid`, FK $\to$ `members.id` ON DELETE CASCADE)
   * `trainer_id` (`uuid`, FK $\to$ `trainers.id` ON DELETE CASCADE)
   * `session_date` (`date`, default CURRENT_DATE)
   * `start_time` (`time`, NOT NULL)
   * `end_time` (`time`, NOT NULL, check `end_time > start_time`)
   * `status` (`text`, check in `Scheduled`, `Completed`, `Cancelled`, `No-Show`)
   * `topic` (`text`)

6. **`attendance`**
   * `id` (`uuid`, PK, `default gen_random_uuid()`)
   * `member_id` (`uuid`, FK $\to$ `members.id` ON DELETE CASCADE)
   * `check_in_time` (`timestamptz`, default now())
   * `check_out_time` (`timestamptz`)
   * `membership_status_at_checkin` (`text`, NOT NULL)

---

## 4. Running the Application Locally

### Prerequisites
* Python 3.10+
* Installed dependencies: `pip install -r backend/requirements.txt`

### Start Backend (FastAPI on Port 8000)
```bash
python -m uvicorn main:app --app-dir backend --host 0.0.0.0 --port 8000 --reload
```
* Interactive API Documentation: **[http://localhost:8000/docs](http://localhost:8000/docs)**
* System Health Endpoint: **[http://localhost:8000/api/health](http://localhost:8000/api/health)**

### Start Frontend (Port 3000)
```bash
python -m http.server 3000 --directory frontend
```
* Web Dashboard: **[http://localhost:3000](http://localhost:3000)**

---

## 5. REST API Endpoints Overview

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/dashboard/stats` | KPI metrics: revenue, member counts, recent payments, expiring members |
| `GET` | `/api/members` | Filter members by status (`ACTIVE`, `EXPIRING_SOON`, `EXPIRED`) |
| `POST` | `/api/members` | Enroll new member, auto-compute expiry date, and log initial payment |
| `PUT` | `/api/members/{id}` | Update member details or contact info |
| `DELETE`| `/api/members/{id}` | Delete member record (cascading deletes child payments/attendance) |
| `GET` | `/api/payments` | List payment ledger and invoices |
| `POST` | `/api/payments` | Record fee collection and automatically extend membership expiry |
| `GET` | `/api/training-sessions`| List personal training bookings |
| `POST` | `/api/training-sessions`| Book trainer session with double-booking collision prevention |
| `POST` | `/api/attendance/check-in`| Instant check-in cross-referencing membership status |
| `GET` | `/api/plans` | List active membership plans and pricing |
| `GET` | `/api/trainers` | List certified trainers and specializations |
