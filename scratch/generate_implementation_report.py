from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from pathlib import Path


OUTPUT = Path(__file__).resolve().parent.parent / "FitTrack_Implementation_Report.docx"


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def set_margins(section):
    section.top_margin = Inches(0.75)
    section.bottom_margin = Inches(0.75)
    section.left_margin = Inches(0.85)
    section.right_margin = Inches(0.85)


def add_heading(doc, text, level=1):
    p = doc.add_heading(text, level=level)
    p.paragraph_format.keep_with_next = True
    return p


def add_body(doc, text, bold_prefix=None):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(5)
    if bold_prefix and text.startswith(bold_prefix):
        r = p.add_run(bold_prefix)
        r.bold = True
        p.add_run(text[len(bold_prefix):])
    else:
        p.add_run(text)
    return p


def add_bullets(doc, items):
    for item in items:
        p = doc.add_paragraph(item, style="List Bullet")
        p.paragraph_format.space_after = Pt(3)


def add_numbered(doc, items):
    for item in items:
        p = doc.add_paragraph(item, style="List Number")
        p.paragraph_format.space_after = Pt(3)


def add_code(doc, code):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = table.cell(0, 0)
    set_cell_shading(cell, "F2F4F7")
    p = cell.paragraphs[0]
    p.style = doc.styles["No Spacing"]
    run = p.add_run(code)
    run.font.name = "Courier New"
    run.font.size = Pt(8.5)
    run.font.color.rgb = RGBColor(31, 41, 55)
    return table


def add_table(doc, headers, rows, widths=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, header in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = header
        set_cell_shading(cell, "1F4E78")
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        for run in cell.paragraphs[0].runs:
            run.bold = True
            run.font.color.rgb = RGBColor(255, 255, 255)
    set_repeat_table_header(table.rows[0])
    for row_data in rows:
        row = table.add_row()
        for i, value in enumerate(row_data):
            cell = row.cells[i]
            cell.text = str(value)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
            for p in cell.paragraphs:
                p.paragraph_format.space_after = Pt(2)
                p.paragraph_format.space_before = Pt(2)
    if widths:
        for row in table.rows:
            for i, width in enumerate(widths):
                row.cells[i].width = Inches(width)
    return table


doc = Document()
set_margins(doc.sections[0])

styles = doc.styles
styles["Normal"].font.name = "Arial"
styles["Normal"].font.size = Pt(10.5)
styles["Normal"].paragraph_format.line_spacing = 1.08
for style_name, size, color in [
    ("Title", 26, "1F4E78"),
    ("Heading 1", 18, "1F4E78"),
    ("Heading 2", 14, "2F75B5"),
    ("Heading 3", 11.5, "404040"),
]:
    style = styles[style_name]
    style.font.name = "Arial"
    style.font.size = Pt(size)
    style.font.color.rgb = RGBColor.from_string(color)

# Header/footer
for section in doc.sections:
    set_margins(section)
    header = section.header
    p = header.paragraphs[0]
    p.text = "FITTRACK GYM MANAGEMENT SYSTEM - IMPLEMENTATION REPORT"
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.runs[0].font.size = Pt(8)
    p.runs[0].font.bold = True
    p.runs[0].font.color.rgb = RGBColor(31, 78, 121)
    footer = section.footer
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fp.add_run("University Project Report  |  ")
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    fp._p.append(field)

# Title page
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.add_run("\n\nFITTRACK").bold = True
r = p.add_run("\nGYM MANAGEMENT SYSTEM")
r.bold = True
r.font.size = Pt(22)
r.font.color.rgb = RGBColor(31, 78, 121)
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("\nImplementation-Focused University Project Report")
r.font.size = Pt(15)
r.bold = True

doc.add_paragraph("\n")
add_table(doc,
    ["Project Information", "Details"],
    [
        ["Project Name", "FitTrack Gym Management System"],
        ["Organization Context", "FitZone Gym"],
        ["System Version", "3.1.0"],
        ["University Name", "[FILL IN]"],
        ["Course / Subject", "[FILL IN]"],
        ["Teacher / Supervisor", "[FILL IN]"],
        ["Submission Date", "[FILL IN]"],
        ["Academic Year", "[FILL IN]"],
    ],
    [2.2, 4.8])

doc.add_paragraph("\n")
add_table(doc,
    ["Group Member", "Name", "Responsibility"],
    [
        ["Member 1", "Jatesh Kumar", "Database Development and Integration"],
        ["Member 2", "[Frontend Member Name]", "Frontend Development"],
        ["Member 3", "[Backend Member Name]", "Backend Development"],
    ],
    [1.2, 2.3, 3.5])

doc.add_page_break()

# Document guide
add_heading(doc, "Document Purpose", 1)
add_body(doc, "This report explains how the existing FitTrack system was implemented. It concentrates on technologies, database connectivity, REST API integration, frontend-backend communication, authentication, portal workflows and practical code. It is not primarily a database-theory or ERD report.")

add_heading(doc, "Table of Contents", 1)
for item in [
    "1. Project and Implementation Overview",
    "2. Technologies Used",
    "3. Database Implementation",
    "4. API Integration",
    "5. Frontend and Backend Connection",
    "6. Login and Authentication",
    "7. Three Application Portals",
    "8. Practical Implementation Examples",
    "9. Group Members' Contributions",
    "10. Testing and Verification",
    "11. Viva Preparation: Important Questions",
    "12. Conclusion",
]:
    doc.add_paragraph(item)

doc.add_page_break()

add_heading(doc, "1. Project and Implementation Overview", 1)
add_body(doc, "FitTrack is a role-based gym management application for FitZone Gym. It supports an Administrator Portal, Member Portal and Trainer Portal. The project is implemented as a two-server application:")
add_bullets(doc, [
    "A static frontend server on port 3000 serves HTML, CSS and JavaScript.",
    "A FastAPI backend server on port 8000 exposes REST APIs.",
    "Supabase PostgreSQL stores the main gym data.",
    "A local SQLite database stores workout, goal, notification, support, announcement and exercise-library extensions.",
])
add_body(doc, "The frontend does not connect directly to a SQL database. It sends HTTP requests to FastAPI, and FastAPI then reads or modifies Supabase or SQLite.")

add_heading(doc, "1.1 Verified System Architecture", 2)
add_code(doc, """Browser / Frontend
HTML + CSS + JavaScript + Chart.js
        |
        | HTTP/JSON requests with optional Bearer token
        v
FastAPI Backend, port 8000
        |
        +--> Supabase Python client --> Cloud Supabase PostgreSQL
        |
        +--> sqlite3 module --> backend/fittrack_extensions.db

Static frontend server, port 3000
""")

add_heading(doc, "1.2 Main Project Directories", 2)
add_table(doc, ["Path", "Purpose"], [
    ["frontend/index.html", "Dashboard and portal interface"],
    ["frontend/login.html", "Role selection and login form"],
    ["frontend/styles.css", "Themes, sidebar, responsive layout and visual components"],
    ["frontend/app.js", "API requests, sessions, navigation and Chart.js rendering"],
    ["backend/main.py", "FastAPI application and REST endpoints"],
    ["backend/models.py", "Pydantic validation and response models"],
    ["backend/database.py", "Supabase client initialization"],
    ["backend/auth_utils.py", "Password hashing and in-memory token functions"],
    ["backend/extensions_db.py", "SQLite schema and initialization"],
    ["backend/fittrack_extensions.db", "Local SQLite extension database"],
    ["backend/requirements.txt", "Python dependencies"],
], [2.2, 4.8])

add_heading(doc, "2. Technologies Used", 1)
add_table(doc, ["Technology", "Actual Use in FitTrack"], [
    ["HTML5", "Forms, tables, portals, modals and page structure"],
    ["CSS3", "Dark-theme layouts, vertical sidebar, role themes and responsive design"],
    ["Vanilla JavaScript", "DOM updates, fetch requests, login session state, forms and navigation"],
    ["Chart.js 4.4.0", "Admin, member and trainer dashboards loaded from live API data"],
    ["Python 3", "Backend programming language"],
    ["FastAPI", "REST API framework, routes, request validation and JSON responses"],
    ["Uvicorn", "Runs the FastAPI application on the local HTTP server"],
    ["Pydantic", "Validates request bodies and serializes API responses"],
    ["Supabase", "Cloud-hosted PostgreSQL and Supabase Python client"],
    ["PostgreSQL", "Main relational data storage through Supabase"],
    ["SQLite3", "Local extension database for features not stored in Supabase"],
    ["bcrypt", "Secure password hashing and verification"],
    ["python-dotenv", "Loads Supabase URL/key values from environment files"],
], [1.7, 5.3])

add_heading(doc, "2.1 Technologies Not Used as a Frontend Framework", 2)
add_body(doc, "The frontend is not implemented with React, Angular or Vue. It is a vanilla-JavaScript application. It uses no frontend build tool; the browser loads the static HTML and JavaScript files directly.")

add_heading(doc, "3. Database Implementation", 1)
add_heading(doc, "3.1 Supabase PostgreSQL", 2)
add_body(doc, "FitTrack uses Supabase PostgreSQL for the main system records. The README and backend configuration identify the database as PostgreSQL/Postgres 17 hosted on the Supabase project. Supabase was selected because it provides a managed PostgreSQL database and a Python API client, allowing the backend to read and write records without manual SQL server setup.")
add_body(doc, "Main Supabase tables used by the project include:")
add_bullets(doc, [
    "membership_plans",
    "members",
    "trainers",
    "payments",
    "training_sessions",
    "attendance",
    "gym_users",
])

add_heading(doc, "3.2 Supabase Connection", 2)
add_body(doc, "The backend loads environment variables from backend/.env or the project root .env. It validates that the URL and key exist and creates one shared Supabase client.")
add_code(doc, """# backend/database.py
load_dotenv(dotenv_path=env_path)

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY") or os.getenv("SUPABASE_ANON_KEY")

def get_supabase_client() -> Client:
    global _supabase_client
    if not SUPABASE_URL or not SUPABASE_KEY:
        raise HTTPException(503, "Supabase credentials missing...")
    if _supabase_client is None:
        _supabase_client = create_client(SUPABASE_URL, SUPABASE_KEY)
    return _supabase_client
""")
add_body(doc, "If credentials are missing or the Supabase client cannot be initialized, the backend returns an HTTP 503 or 500 response instead of trying to continue with an invalid database connection.")

add_heading(doc, "3.3 SQLite Extension Database", 2)
add_body(doc, "The project also uses a local SQLite file named backend/fittrack_extensions.db. The backend/ extensions_db.py module creates and initializes this database automatically when imported.")
add_code(doc, """DB_PATH = Path(__file__).resolve().parent / "fittrack_extensions.db"

def get_db():
    conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn
""")
add_body(doc, "SQLite stores workout plans and exercises, workout completion logs, fitness goals, trainer availability, notifications, support tickets, announcements and the exercise library.")

add_heading(doc, "3.4 CRUD Operations", 2)
add_table(doc, ["Operation", "Supabase Example", "Application Use"], [
    ["Create", "table(\"members\").insert(payload).execute()", "Enroll member and generate credentials"],
    ["Retrieve", "table(\"members\").select(\"*\").execute()", "Member list and dashboard data"],
    ["Update", "table(\"members\").update(payload).eq(\"id\", id).execute()", "Edit member or profile"],
    ["Delete", "table(\"members\").delete().eq(\"id\", id).execute()", "Remove or deactivate member records"],
], [1.0, 3.6, 2.4])
add_body(doc, "In SQLite, records are inserted and updated using parameterized SQL cursor operations. Connections are closed after operations. Many SQLite IDs are generated by Python's uuid module.")

add_heading(doc, "3.5 Live Database Information", 2)
add_body(doc, "Live information is retrieved for every dashboard load or refresh. For example, the Admin dashboard calls /api/dashboard/stats and /api/analytics/charts. These endpoints query Supabase and then calculate totals and Chart.js datasets. The frontend refreshes role-specific dashboard APIs every 60 seconds when the page is visible.")

add_heading(doc, "4. API Integration", 1)
add_heading(doc, "4.1 What Is an API?", 2)
add_body(doc, "An API is a defined interface through which software components exchange requests and responses. In this project, the frontend and backend communicate through an HTTP REST API.")

add_heading(doc, "4.2 REST API Approach", 2)
add_body(doc, "FitTrack uses REST-style endpoints. HTTP methods represent operations: GET retrieves data, POST creates or performs an action, PUT updates data, and DELETE removes or deactivates a record. JSON is used for the request and response body.")

add_heading(doc, "4.3 API Structure", 2)
add_code(doc, """BASE URL: http://<page-hostname>:8000/api

Example:
GET  /api/dashboard/stats
GET  /api/members
POST /api/members
PUT  /api/members/{member_id}
DELETE /api/members/{member_id}

POST /api/auth/login
GET  /api/analytics/charts
POST /api/payments
POST /api/training-sessions
POST /api/attendance/check-in
""")

add_heading(doc, "4.4 API Endpoint Examples", 2)
add_table(doc, ["Method", "Endpoint", "Purpose"], [
    ["POST", "/api/auth/login", "Login for Admin, Member or Trainer"],
    ["GET", "/api/dashboard/stats", "Admin dashboard statistics"],
    ["GET", "/api/analytics/charts", "Admin Chart.js datasets"],
    ["GET", "/api/plans", "List membership plans"],
    ["POST", "/api/plans", "Create a membership plan"],
    ["GET", "/api/members", "Retrieve members"],
    ["POST", "/api/members", "Enroll a member"],
    ["PUT", "/api/members/{id}", "Update a member"],
    ["DELETE", "/api/members/{id}", "Delete or deactivate a member"],
    ["GET", "/api/payments", "Retrieve fee payments"],
    ["POST", "/api/payments", "Record a payment"],
    ["GET", "/api/training-sessions", "Retrieve training sessions"],
    ["POST", "/api/training-sessions", "Schedule a session"],
    ["POST", "/api/attendance/check-in", "Check in a member"],
    ["GET", "/api/members/{id}/my-dashboard", "Member personal dashboard"],
    ["GET", "/api/trainers/{id}/my-dashboard", "Trainer personal dashboard"],
], [0.75, 3.3, 3.0])

add_heading(doc, "4.5 How an API Request Is Processed", 2)
add_numbered(doc, [
    "The browser JavaScript executes fetch() or form JavaScript.",
    "A request is sent to FastAPI using an HTTP method and JSON body.",
    "FastAPI matches the URL to a route such as @app.post('/api/members').",
    "Pydantic models validate or describe the submitted fields.",
    "The endpoint retrieves or updates Supabase or SQLite.",
    "The backend converts the result into a JSON response.",
    "The frontend reads response.ok or response.status and updates the UI.",
])

add_heading(doc, "4.6 API Error Handling", 2)
add_body(doc, "FastAPI raises HTTPException objects for validation, authentication, missing records and conflicts. The project includes custom handlers that return JSON with a detail field and CORS headers. Frontend fetch functions check response.ok and display error messages using toast notifications or login error boxes.")

add_heading(doc, "5. Frontend and Backend Connection", 1)
add_heading(doc, "5.1 Complete Communication Process", 2)
add_numbered(doc, [
    "The user performs an action such as submitting a login or member form.",
    "JavaScript prevents normal form submission and collects input values.",
    "fetch() sends an HTTP/JSON request to the hostname on port 8000.",
    "FastAPI receives the request at a matching endpoint.",
    "Pydantic and endpoint logic validate the request.",
    "FastAPI calls Supabase or SQLite.",
    "The database returns the inserted, updated or requested record.",
    "FastAPI sends JSON and an HTTP status code.",
    "JavaScript checks success, updates DOM elements or charts, and shows a toast/error.",
])

add_heading(doc, "5.2 Practical Example: Loading the Admin Dashboard", 2)
add_code(doc, """const res = await fetch(`${API}/dashboard/stats`,
    { headers: authHeaders() });

const data = await res.json();
document.getElementById("kpi-total-revenue").textContent =
    "$" + data.total_revenue.toFixed(2);
""")
add_body(doc, "The API constant is constructed from window.location.hostname and port 8000. This lets the frontend use the same machine host as the browser. The dashboard endpoint queries Supabase for members, payments, attendance and sessions, calculates totals and sends one JSON object.")

add_heading(doc, "6. Login and Authentication", 1)
add_heading(doc, "6.1 Login Process", 2)
add_body(doc, "The login page has separate Admin, Member and Trainer role tiles. The selected role is sent with the login ID and password to POST /api/auth/login.")
add_code(doc, """{
  "login_id": "FZ-ADMIN-001",
  "password": "Admin@FitZone2026",
  "role": "admin"
}
""")
add_body(doc, "The backend searches the Supabase gym_users table for a matching login ID, role and active state. It verifies the bcrypt password hash, or supports SHA-256 for legacy seed records.")

add_heading(doc, "6.2 Session Token", 2)
add_body(doc, "A successful login creates a random 64-character token in auth_utils.py. The token is stored in an in-memory Python dictionary together with login ID, role, display name, linked Member/Trainer ID and an expiration time of 12 hours.")
add_body(doc, "This project uses in-memory application tokens rather than JWT files. The token is sent by the frontend in the Authorization: Bearer <token> header. Backend functions such as require_auth and require_admin verify the token before protected operations.")
add_body(doc, "The frontend stores the returned token and role in browser sessionStorage. Reloading the dashboard retains the session while the browser tab/session remains active. Logout removes the token from the backend token store.")

add_heading(doc, "6.3 Role Enforcement", 2)
add_table(doc, ["Role", "Backend Behavior", "Frontend Behavior"], [
    ["Admin", "require_admin checks role == admin", "Shows administration navigation and action buttons"],
    ["Member", "Token contains linked_member_id", "Loads personal dashboard by linked Member ID"],
    ["Trainer", "Token contains linked_trainer_id", "Loads assigned members and trainer dashboard"],
], [1.0, 3.2, 2.8])

add_heading(doc, "6.4 Unsuccessful Login", 2)
add_body(doc, "Missing credentials or a wrong role/login/password produces HTTP 401. The backend detail explains whether the Login ID was not found or the password was incorrect. If the browser cannot reach port 8000, JavaScript displays a backend-connection message instead of only showing a generic failed network error.")

add_heading(doc, "7. Three Application Portals", 1)
add_heading(doc, "7.1 Admin Portal", 2)
add_body(doc, "The Admin Portal manages the complete gym operation:")
add_bullets(doc, [
    "Dashboard statistics: revenue, active/expired members, today's check-ins and recent payments.",
    "Member registration, viewing, editing and deletion.",
    "Payments and membership renewal.",
    "Training session scheduling.",
    "Attendance records and member check-in.",
    "Membership plan and trainer management.",
    "Database-backed Chart.js graphs.",
])
add_body(doc, "Admin APIs use Supabase tables and protected/admin authentication. The dashboard loads /api/dashboard/stats and /api/analytics/charts.")

add_heading(doc, "7.2 Member Portal", 2)
add_body(doc, "The Member Portal displays only the member linked to the login token:")
add_bullets(doc, [
    "Profile and membership status.",
    "Payment history and receipts.",
    "Attendance records.",
    "Workout plans and workout completion logs.",
    "Training sessions and booking.",
    "Fitness goals, notifications and support tickets.",
])
add_body(doc, "The main personal endpoint is GET /api/members/{member_id}/my-dashboard. Member profile updates use PUT /api/members/{member_id}/profile.")

add_heading(doc, "7.3 Trainer Portal", 2)
add_body(doc, "The Trainer Portal provides the trainer's own profile and operational work area:")
add_bullets(doc, [
    "Assigned member directory.",
    "Training sessions and status updates.",
    "Session attendance verification.",
    "Workout plan creation and exercise assignment.",
    "Trainee progress.",
    "Availability, exercise library, announcements and notifications.",
])
add_body(doc, "The main endpoint is GET /api/trainers/{trainer_id}/my-dashboard. Assigned members use /api/trainers/{trainer_id}/members. Extended features use SQLite endpoints.")

add_heading(doc, "7.4 Portal Visual Identity", 2)
add_table(doc, ["Portal", "Theme", "Implementation"], [
    ["Admin", "Deep navy, sky blue and cyan", "body[data-portal='admin'] CSS variables"],
    ["Member", "Deep purple, violet and lavender", "body[data-portal='member'] CSS variables"],
    ["Trainer", "Deep emerald, teal and mint", "body[data-portal='trainer'] CSS variables"],
], [1.0, 2.4, 3.6])
add_body(doc, "The JavaScript applies the role to the body element and the CSS uses role-specific variables. Navigation is displayed vertically in the left sidebar and adaptively opens as a mobile drawer.")

add_heading(doc, "8. Practical Implementation Examples", 1)
add_heading(doc, "8.1 Database Client Example", 2)
add_code(doc, """from supabase import create_client

supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
members = supabase.table("members").select("*").execute()
""")
add_body(doc, "create_client opens a client to the Supabase project. table() selects a table and execute() sends the operation.")

add_heading(doc, "8.2 Backend GET Endpoint", 2)
add_code(doc, """@app.get("/api/attendance")
def list_attendance(today_only: bool = False):
    supabase = get_supabase_client()
    query = supabase.table("attendance").select(
        "*, members(full_name, email, phone, status, expiry_date)"
    )
    res = query.order("check_in_time", desc=True).limit(50).execute()
    return res.data or []
""")
add_body(doc, "This endpoint receives an optional query parameter. It asks Supabase for attendance rows and returns JSON.")

add_heading(doc, "8.3 Frontend GET API Request", 2)
add_code(doc, """async function loadAttendance() {
    const res = await fetch(`${API}/attendance`, {
        headers: authHeaders()
    });
    if (!res.ok) throw new Error("Could not load attendance");
    const records = await res.json();
    renderAttendance(records);
}
""")
add_body(doc, "The frontend sends the bearer token, waits for the JSON response and updates the attendance table.")

add_heading(doc, "8.4 Login Request", 2)
add_code(doc, """const res = await fetch(`${API}/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
        login_id: loginId,
        password: password,
        role: selectedRole
    })
});
""")

add_heading(doc, "8.5 Saving a New Member", 2)
add_code(doc, """@app.post("/api/members", status_code=201)
def enroll_member(member: MemberCreate):
    payload = member.model_dump()
    member_res = supabase.table("members").insert(payload).execute()
    return member_res.data[0]
""")
add_body(doc, "The actual implementation performs additional duplicate-email checks, expiry calculations, payment creation and gym_users credential creation. The simplified code shows the central insert operation.")

add_heading(doc, "8.6 Recording a Payment", 2)
add_code(doc, """res = supabase.table("payments").insert(payload).execute()
saved_payment = res.data[0]

if renew and payload.get("plan_id"):
    # Read plan duration and update member expiry
    supabase.table("members").update({
        "expiry_date": new_expiry.isoformat(),
        "status": "ACTIVE"
    }).eq("id", payload["member_id"]).execute()
""")
add_body(doc, "The payment is inserted first. If renewal is requested, FastAPI reads the selected plan duration and updates the member's expiry date.")

add_heading(doc, "8.7 Checking an API in a Browser", 2)
add_body(doc, "With the backend running, http://127.0.0.1:8000/docs opens interactive Swagger API documentation. http://127.0.0.1:8000/api/health checks server and Supabase connectivity.")

add_heading(doc, "9. Group Members' Contributions", 1)
add_table(doc, ["Member", "Main Responsibility", "Implemented Work"], [
    ["Jatesh Kumar", "Database Development and Integration",
     "Supabase PostgreSQL setup, main table integration, Supabase Python client, SQLite extension database, CRUD operations, live queries and database connectivity/error handling."],
    ["[Frontend Member Name]", "Frontend Development",
     "HTML/CSS/JavaScript UI, role portals, login form, sidebar/themes, responsive layout, fetch API calls, tables/cards and Chart.js dashboard rendering."],
    ["[Backend Member Name]", "Backend Development",
     "FastAPI server, REST endpoints, Pydantic models, CORS and HTTP error handling, login/authentication, role checks, password hashing and database operations."],
], [1.3, 2.0, 3.7])

add_heading(doc, "10. Testing and Verification", 1)
add_heading(doc, "10.1 Tests Actually Performed", 2)
add_table(doc, ["Test Area", "Verification Performed", "Result"], [
    ["Python syntax", "Backend Python modules compiled/checked.", "Passed"],
    ["JavaScript syntax", "app.js and login inline JavaScript syntax checked.", "Passed"],
    ["Backend health", "/api/health checked and Supabase connectivity reported.", "Passed"],
    ["Admin login", "Browser login with FZ-ADMIN-001 and the configured password.", "Passed"],
    ["Member login", "Temporary generated Member credentials used in browser.", "Passed"],
    ["Trainer login", "Temporary generated Trainer credentials used in browser.", "Passed"],
    ["Admin navigation", "All six Admin tabs opened and navigation was verified.", "Passed"],
    ["Member navigation", "Member role tabs opened and route changes verified.", "Passed"],
    ["Trainer navigation", "Twelve Trainer tabs opened and route changes verified.", "Passed"],
    ["Mobile layout", "390px viewport tested; drawer opened and closed.", "Passed"],
    ["Chart.js", "Admin, Member and Trainer chart canvases initialized and resized.", "Passed"],
    ["60-second refresh", "Dashboard refresh ran and charts remained rendered.", "Passed"],
    ["Browser console", "No application JavaScript errors or failed API requests in final refresh run.", "Passed"],
    ["API/database integration", "54 live checks covered authentication, CRUD and extension workflows.", "Passed"],
    ["Database cleanup", "Temporary browser-test Member and Trainer records were deleted and verified absent.", "Passed"],
], [1.5, 4.2, 1.3])

add_heading(doc, "10.2 Testing Limitations", 2)
add_body(doc, "The report does not claim that every possible button, form and edge case was manually submitted. The verified browser checks covered login, role navigation, themes, mobile layout, representative modals and chart behavior. API/database integration checks covered broader CRUD and business workflows.")

add_heading(doc, "10.3 Demo Credentials", 2)
add_table(doc, ["Role", "Login ID", "Password / Status"], [
    ["Admin", "FZ-ADMIN-001", "Admin@FitZone2026"],
    ["Member", "Generated at registration", "Temporary password shown once and not retrievable as plain text later"],
    ["Trainer", "Generated at registration", "Temporary password shown once and not retrievable as plain text later"],
], [1.2, 2.5, 3.3])

add_heading(doc, "11. Important Questions Teacher Can Ask During Project Demonstration", 1)
viva = [
("Which database does your project use?",
 "Main data uses Supabase PostgreSQL. Local extension features use SQLite."),
("Why did you select Supabase PostgreSQL?",
 "It provides managed cloud PostgreSQL, an API client and a live database suitable for the gym project."),
("Is the database local or cloud?",
 "Supabase is cloud-hosted. The extension SQLite database is a local file."),
("How does backend connect to Supabase?",
 "backend/database.py loads SUPABASE_URL and SUPABASE_KEY and calls create_client()."),
("Where are environment values stored?",
 "In the backend .env or project root .env file. Real keys should not be placed in source-code examples."),
("What is FastAPI?",
 "FastAPI is a Python framework for creating REST APIs with validation and interactive documentation."),
("What does Uvicorn do?",
 "Uvicorn runs the FastAPI application as an ASGI web server."),
("What is Pydantic used for?",
 "Pydantic validates request fields and controls API response models."),
("What is an API?",
 "An API is an interface that lets frontend, backend and database components exchange data."),
("What is REST?",
 "REST is an HTTP-based API style using resources and methods such as GET, POST, PUT and DELETE."),
("What is an endpoint?",
 "An endpoint is a URL plus an HTTP method that maps to a backend function."),
("What is HTTP?",
 "HTTP is the protocol used to exchange browser requests and server responses."),
("What is JSON?",
 "JSON is the text format used to send data objects and arrays in API requests and responses."),
("What is CRUD?",
 "CRUD means Create, Read, Update and Delete."),
("How does the frontend call the backend?",
 "JavaScript uses the fetch() function and sends requests to port 8000."),
("How does frontend receive backend results?",
 "It calls response.json(), checks response.ok/status and updates HTML or Chart.js."),
("What happens when login is clicked?",
 "The form sends login ID, password and role; FastAPI checks gym_users and password, creates a token and returns session data."),
("How are Admin, Member and Trainer separated?",
 "The login role is checked and the token payload contains role and linked Member/Trainer ID."),
("How are passwords stored?",
 "Passwords are hashed with bcrypt before insertion. Legacy SHA-256 hashes are also supported for verification."),
("Where are authentication tokens stored?",
 "The backend has an in-memory token dictionary; browser sessionStorage stores the token for API requests."),
("How long does a token remain valid?",
 "The implemented token store uses a 12-hour expiration."),
("What happens on logout?",
 "The backend removes the token from the in-memory token store."),
("How do protected endpoints check authentication?",
 "The Authorization header is checked for a Bearer token and verify_token() validates it."),
("How is unauthorized access prevented?",
 "require_auth rejects missing or expired tokens; require_admin rejects non-admin users."),
("How does the application save a new member?",
 "POST /api/members validates the MemberCreate body, checks duplicate email, calculates expiry, inserts the member and creates credentials."),
("How does it retrieve a member?",
 "GET /api/members returns all records or GET /api/members/{id} returns one member."),
("How do you update a member?",
 "PUT /api/members/{id} sends an update payload to the backend, which updates the Supabase member row."),
("How do you delete a member?",
 "DELETE /api/members/{id} calls the Supabase delete operation for that ID."),
("How is a payment recorded?",
 "POST /api/payments inserts a payment and, if renewal is requested, updates the member expiry."),
("How is a training session scheduled?",
 "POST /api/training-sessions checks existing trainer bookings for time collisions before inserting."),
("What happens if a trainer time overlaps?",
 "The backend returns HTTP 409 Conflict and the frontend displays the conflict detail."),
("How does attendance work?",
 "POST /api/attendance/check-in reads member expiry, calculates membership status and inserts an attendance record."),
("How does dashboard data update?",
 "Frontend load functions call dashboard/chart APIs. Data is refreshed every 60 seconds."),
("How does Chart.js receive data?",
 "FastAPI constructs labels and datasets from database records and returns JSON; JavaScript creates Chart.js canvases."),
("Are dashboard charts fake or hardcoded?",
 "No. The chart endpoint queries current database records and transforms them into chart datasets."),
("What is the use of SQLite?",
 "It stores local extension features such as goals, workouts, availability, notifications and tickets."),
("How does SQLite connection work?",
 "extensions_db.py creates sqlite3 connections with the local database path and row_factory configured."),
("How are SQLite records initialized?",
 "init_extensions_db() creates tables if absent and seeds the exercise library only if it is empty."),
("How are API errors handled?",
 "Backend HTTPException/custom handlers return JSON detail; frontend fetch functions check status and display it."),
("How is CORS configured?",
 "FastAPI allows all origins, methods and headers in the current implementation."),
("How do you run the backend?",
 "python -m uvicorn main:app --app-dir backend --host 0.0.0.0 --port 8000 --reload"),
("How do you run the frontend?",
 "python -m http.server 3000 --directory frontend"),
("How do you test if an API works?",
 "Use /api/health or Swagger /docs, or send requests with browser/Postman/curl-style tools."),
("What health endpoint exists?",
 "GET /api/health verifies the application and reports Supabase connectivity."),
("How does Admin portal differ from Member portal?",
 "Admin can manage records and analytics; Member sees linked personal records and profile features."),
("How does Trainer portal differ?",
 "Trainer sees assigned trainees, schedules, workout tools and attendance-related functions."),
("How are Pydantic relation names handled?",
 "AliasChoices accepts Supabase names such as membership_plans/trainers and simpler names such as plan/trainer."),
("What happens if database credentials are missing?",
 "get_supabase_client() raises HTTP 503 with a clear credentials message."),
("What happens if a dashboard query fails?",
 "The dashboard endpoint raises HTTP 500 with a dashboard or chart error detail."),
("How is data validation done?",
 "Pydantic Field constraints and Literal types validate values such as duration, price and status."),
("How do you verify a student implementation in viva?",
 "Open role login, create/read/update/delete an actual record, show the database/API response and refresh the dashboard."),
]

for i, (question, answer) in enumerate(viva, 1):
    p = doc.add_paragraph()
    p.paragraph_format.keep_with_next = True
    r = p.add_run(f"Q{i}. {question}")
    r.bold = True
    r.font.color.rgb = RGBColor(31, 78, 121)
    doc.add_paragraph(answer)

add_heading(doc, "12. Conclusion", 1)
add_body(doc, "FitTrack is a complete role-based web application in which the browser frontend communicates with a FastAPI REST backend. FastAPI communicates with cloud Supabase PostgreSQL for main gym records and local SQLite for extension features. Authentication uses role-specific login records and bearer tokens. Pydantic validates API models, Chart.js presents live database values and the three portals provide role-specific operations.")
add_body(doc, "The implementation can be explained as a clear three-component flow: JavaScript UI → FastAPI REST endpoints → Supabase/SQLite database.")

doc.save(OUTPUT)
print(str(OUTPUT))
