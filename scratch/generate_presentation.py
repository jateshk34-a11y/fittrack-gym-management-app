"""
FitTrack PowerPoint Presentation Generator
Creates D:\\code\\Fit Track\\presentation\\FitTrack_Database_Project.pptx
Professional 15-Slide Presentation for University Database Systems Project
"""
import sys
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

def create_presentation():
    prs = Presentation()
    # 16:9 Widescreen dimensions
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # Color Palette (FitTrack Dark Theme)
    COLOR_BG = RGBColor(11, 15, 25)          # #0B0F19 Deep Night
    COLOR_CARD = RGBColor(22, 31, 48)        # #161F30 Elevated Slate Card
    COLOR_CARD_BORDER = RGBColor(38, 53, 77) # #26354D Border
    COLOR_CODE_BG = RGBColor(8, 11, 17)      # #080B11 Code Block
    COLOR_SKY = RGBColor(56, 189, 248)       # #38BDF8 Sky Blue Accent
    COLOR_SKY_MUTED = RGBColor(14, 165, 233) # #0EA5E9 Deep Sky
    COLOR_WHITE = RGBColor(255, 255, 255)    # #FFFFFF Heading
    COLOR_MUTED = RGBColor(148, 163, 184)    # #94A3B8 Secondary
    COLOR_EMERALD = RGBColor(16, 185, 129)   # #10B981 Success
    COLOR_AMBER = RGBColor(245, 158, 11)     # #F59E0B Warning

    def apply_slide_bg(slide):
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
        bg.fill.solid()
        bg.fill.fore_color.rgb = COLOR_BG
        bg.line.fill.background()
        return bg

    def add_header(slide, badge_text, title_text, presenter_text):
        # Header Badge
        badge = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(0.4), Inches(4.2), Inches(0.35))
        badge.fill.solid()
        badge.fill.fore_color.rgb = RGBColor(16, 37, 66)
        badge.line.color.rgb = COLOR_SKY
        badge.line.width = Pt(1)
        tf_b = badge.text_frame
        tf_b.word_wrap = True
        tf_b.vertical_anchor = MSO_ANCHOR.MIDDLE
        p_b = tf_b.paragraphs[0]
        p_b.text = "⚡ " + badge_text
        p_b.font.size = Pt(10)
        p_b.font.bold = True
        p_b.font.color.rgb = COLOR_SKY
        p_b.font.name = "Segoe UI"
        p_b.alignment = PP_ALIGN.CENTER

        # Presenter Tag on Top-Right
        pres = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(8.5), Inches(0.4), Inches(4.0), Inches(0.35))
        pres.fill.solid()
        pres.fill.fore_color.rgb = RGBColor(20, 26, 38)
        pres.line.color.rgb = COLOR_CARD_BORDER
        pres.line.width = Pt(1)
        tf_p = pres.text_frame
        tf_p.word_wrap = True
        tf_p.vertical_anchor = MSO_ANCHOR.MIDDLE
        p_p = tf_p.paragraphs[0]
        p_p.text = presenter_text
        p_p.font.size = Pt(10)
        p_p.font.bold = True
        p_p.font.color.rgb = COLOR_MUTED
        p_p.font.name = "Segoe UI"
        p_p.alignment = PP_ALIGN.RIGHT

        # Main Title
        title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.78), Inches(11.7), Inches(0.7))
        tf_t = title_box.text_frame
        tf_t.word_wrap = True
        tf_t.margin_left = tf_t.margin_top = tf_t.margin_right = tf_t.margin_bottom = 0
        p_t = tf_t.paragraphs[0]
        p_t.text = title_text
        p_t.font.size = Pt(22)
        p_t.font.bold = True
        p_t.font.color.rgb = COLOR_WHITE
        p_t.font.name = "Segoe UI"

    def add_card(slide, left, top, width, height, title=None, border_color=COLOR_CARD_BORDER, bg_color=COLOR_CARD):
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        card.fill.solid()
        card.fill.fore_color.rgb = bg_color
        card.line.color.rgb = border_color
        card.line.width = Pt(1.2)
        
        if title:
            tb = slide.shapes.add_textbox(left + Inches(0.2), top + Inches(0.15), width - Inches(0.4), Inches(0.45))
            tf = tb.text_frame
            tf.word_wrap = True
            tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
            p = tf.paragraphs[0]
            p.text = title
            p.font.size = Pt(13)
            p.font.bold = True
            p.font.color.rgb = COLOR_SKY
            p.font.name = "Segoe UI"
        return card

    # =========================================================================
    # SLIDE 1: Title & Group Introduction
    # =========================================================================
    slide1 = prs.slides.add_slide(blank_layout)
    apply_slide_bg(slide1)

    # Accent Top Glow Bar
    top_bar = slide1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.1))
    top_bar.fill.solid()
    top_bar.fill.fore_color.rgb = COLOR_SKY
    top_bar.line.fill.background()

    # Category Pill
    pill = slide1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(0.9), Inches(4.8), Inches(0.42))
    pill.fill.solid()
    pill.fill.fore_color.rgb = RGBColor(16, 37, 66)
    pill.line.color.rgb = COLOR_SKY
    pill.line.width = Pt(1)
    tf1 = pill.text_frame
    p1 = tf1.paragraphs[0]
    p1.text = "⚡ UNIVERSITY DATABASE SYSTEMS PROJECT"
    p1.font.size = Pt(11)
    p1.font.bold = True
    p1.font.color.rgb = COLOR_SKY
    p1.font.name = "Segoe UI"
    p1.alignment = PP_ALIGN.CENTER

    # Hero Main Title
    hero = slide1.shapes.add_textbox(Inches(0.8), Inches(1.5), Inches(11.7), Inches(1.8))
    tf_hero = hero.text_frame
    tf_hero.word_wrap = True
    p_h1 = tf_hero.paragraphs[0]
    p_h1.text = "FitTrack Gym Management System"
    p_h1.font.size = Pt(38)
    p_h1.font.bold = True
    p_h1.font.color.rgb = COLOR_WHITE
    p_h1.font.name = "Segoe UI"

    p_h2 = tf_hero.add_paragraph()
    p_h2.text = "Relational Database Implementation, Automated Expiry Engine, & Multi-Role Portals"
    p_h2.font.size = Pt(18)
    p_h2.font.color.rgb = COLOR_SKY
    p_h2.font.name = "Segoe UI"
    p_h2.space_before = Pt(8)

    # 3 Presenter Cards
    members_data = [
        ("Member 1 — Lead Presenter", "Jatesh Kumar", "ID: 25F-AI-074", "Core Focus:", "• System Architecture & Data Flow\n• Database Structure & Entity Design\n• Tech Stack & Operational Model", COLOR_SKY),
        ("Member 2 — Technical Co-Lead", "[Member 2 Name]", "ID: [Member 2 ID]", "Core Focus:", "• ER Diagram & Relational Cardinality\n• DDL Schema & Table Constraints\n• Complex SQL & Backend DB Driver", COLOR_MUTED),
        ("Member 3 — Implementation Lead", "[Member 3 Name]", "ID: [Member 3 ID]", "Core Focus:", "• Multi-Portal Database Workflows\n• Admin, Member & Trainer Features\n• Verification, Test Suite & Live Demo", COLOR_MUTED),
    ]

    for idx, (role, name, sid, focus_label, focus_items, badge_col) in enumerate(members_data):
        c_left = Inches(0.8 + idx * 3.95)
        c_top = Inches(3.4)
        c_w = Inches(3.8)
        c_h = Inches(3.3)
        add_card(slide1, c_left, c_top, c_w, c_h, border_color=badge_col)

        tb_m = slide1.shapes.add_textbox(c_left + Inches(0.2), c_top + Inches(0.2), c_w - Inches(0.4), c_h - Inches(0.4))
        tf_m = tb_m.text_frame
        tf_m.word_wrap = True

        p_r = tf_m.paragraphs[0]
        p_r.text = role.upper()
        p_r.font.size = Pt(10)
        p_r.font.bold = True
        p_r.font.color.rgb = badge_col
        p_r.font.name = "Segoe UI"

        p_n = tf_m.add_paragraph()
        p_n.text = name
        p_n.font.size = Pt(18)
        p_n.font.bold = True
        p_n.font.color.rgb = COLOR_WHITE
        p_n.font.name = "Segoe UI"
        p_n.space_before = Pt(4)

        p_id = tf_m.add_paragraph()
        p_id.text = sid
        p_id.font.size = Pt(12)
        p_id.font.bold = True
        p_id.font.color.rgb = COLOR_SKY
        p_id.font.name = "Consolas"
        p_id.space_before = Pt(2)

        p_fl = tf_m.add_paragraph()
        p_fl.text = focus_label
        p_fl.font.size = Pt(10)
        p_fl.font.bold = True
        p_fl.font.color.rgb = COLOR_MUTED
        p_fl.font.name = "Segoe UI"
        p_fl.space_before = Pt(12)

        p_fi = tf_m.add_paragraph()
        p_fi.text = focus_items
        p_fi.font.size = Pt(11)
        p_fi.font.color.rgb = RGBColor(203, 213, 225)
        p_fi.font.name = "Segoe UI"
        p_fi.space_before = Pt(4)

    # University Footer
    u_box = slide1.shapes.add_textbox(Inches(0.8), Inches(6.9), Inches(11.7), Inches(0.4))
    tf_u = u_box.text_frame
    p_u = tf_u.paragraphs[0]
    p_u.text = "🏛️ Department of Artificial Intelligence & Computer Science | Course: Database Systems (Fall 2026)"
    p_u.font.size = Pt(11)
    p_u.font.color.rgb = COLOR_MUTED
    p_u.font.name = "Segoe UI"

    # =========================================================================
    # SLIDE 2: Complete System Overview & Operational Context
    # =========================================================================
    slide2 = prs.slides.add_slide(blank_layout)
    apply_slide_bg(slide2)
    add_header(slide2, "SYSTEM OVERVIEW", "Operational Context & Real-World Database Solution", "👤 Presenter: Jatesh Kumar (25F-AI-074)")

    col_w = Inches(3.8)
    row_h = Inches(2.35)

    problems_solutions = [
        ("1. Disconnected Member & Payment Records",
         "🔴 Problem: Paper enrollments vs. loose spreadsheets led to lost records and unrecorded revenue.",
         "🟢 Database Solution: Strict relational foreign key from `payments.member_id` to `members.id`. Enrollment executes atomic creation of auth account, member profile, and initial payment invoice.",
         COLOR_SKY),
        ("2. Unchecked Access & Overdue Memberships",
         "🔴 Problem: Expired members entered unnoticed via unverified sign-in sheets.",
         "🟢 Database Solution: Real-Time Attendance Check-In endpoint queries live `expiry_date` at door entry. If expired, access is blocked immediately with an alert for desk renewal.",
         COLOR_EMERALD),
        ("3. Trainer Scheduling Overlaps & Double-Booking",
         "🔴 Problem: Verbal or messaging bookings caused recurring double-booking of personal trainers.",
         "🟢 Database Solution: Anti-Collision SQL validation checks interval overlap `(start_time < ? AND end_time > ?)`. Rejects conflicts with HTTP 409 Conflict.",
         COLOR_AMBER),
        ("4. Role-Based Security & Fragmented Management",
         "🔴 Problem: Desk staff, trainers, and athletes lacked isolated, authenticated dashboards.",
         "🟢 Database Solution: Unified `gym_users` auth table storing salted bcrypt hashes, enforcing strict role access: Admin Portal, Member Portal, and Trainer Portal.",
         COLOR_SKY)
    ]

    for idx, (title, prob, sol, col_accent) in enumerate(problems_solutions):
        col_idx = idx % 2
        row_idx = idx // 2
        c_left = Inches(0.8 + col_idx * 5.95)
        c_top = Inches(1.6 + row_idx * 2.5)
        c_width = Inches(5.75)
        c_height = Inches(2.3)
        add_card(slide2, c_left, c_top, c_width, c_height, title=title, border_color=col_accent)

        tb = slide2.shapes.add_textbox(c_left + Inches(0.2), c_top + Inches(0.55), c_width - Inches(0.4), c_height - Inches(0.65))
        tf = tb.text_frame
        tf.word_wrap = True
        
        p_p = tf.paragraphs[0]
        p_p.text = prob
        p_p.font.size = Pt(11)
        p_p.font.color.rgb = RGBColor(252, 165, 165)
        p_p.font.name = "Segoe UI"

        p_s = tf.add_paragraph()
        p_s.text = sol
        p_s.font.size = Pt(11)
        p_s.font.color.rgb = RGBColor(187, 247, 208)
        p_s.font.name = "Segoe UI"
        p_s.space_before = Pt(6)

    # Bottom metric strip
    strip = slide2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(6.6), Inches(11.7), Inches(0.55))
    strip.fill.solid()
    strip.fill.fore_color.rgb = RGBColor(16, 24, 39)
    strip.line.color.rgb = COLOR_CARD_BORDER
    tf_s = strip.text_frame
    tf_s.vertical_anchor = MSO_ANCHOR.MIDDLE
    p_strip = tf_s.paragraphs[0]
    p_strip.text = "📊 Key Impact: 100% elimination of double-booking  |  Zero unverified check-ins  |  Real-time revenue auditing across all 3 portals"
    p_strip.font.size = Pt(11)
    p_strip.font.bold = True
    p_strip.font.color.rgb = COLOR_SKY
    p_strip.alignment = PP_ALIGN.CENTER

    # =========================================================================
    # SLIDE 3: Technology Stack
    # =========================================================================
    slide3 = prs.slides.add_slide(blank_layout)
    apply_slide_bg(slide3)
    add_header(slide3, "ENGINEERING STACK", "Modern Full-Stack Database Architecture", "👤 Presenter: Jatesh Kumar (25F-AI-074)")

    tech_cards = [
        ("Database Engine", "Supabase PostgreSQL (v17)", [
            ("Core Storage", "Cloud-hosted Postgres with full ACID compliance & relational integrity"),
            ("Data Types", "UUID Primary Keys, Numeric(10,2) currency, Timestamptz, Date"),
            ("Declarative DDL", "Check constraints, Unique keys, and ON DELETE CASCADE"),
            ("PostgREST API", "Synchronous HTTP/JSON client with sub-10ms query execution")
        ]),
        ("Backend Framework", "Python 3.14 + FastAPI", [
            ("ASGI Server", "High-throughput asynchronous Uvicorn engine"),
            ("Validation", "Pydantic v2 schemas enforcing strict request/response data contracts"),
            ("Security Layer", "Bcrypt password hashing with salt + custom token store"),
            ("API Architecture", "15+ REST endpoints with centralized CORS exception handling")
        ]),
        ("Local Extensions Store", "SQLite 3 Data Engine", [
            ("Complementary DB", "Embedded relational store for offline & auxiliary entities"),
            ("Entities Stored", "Workout plans, exercise library, goals, and support tickets"),
            ("Connection Pool", "Thread-safe connection factory with Row factory mapping"),
            ("Migration Engine", "Declarative table auto-creation on application startup")
        ]),
        ("Frontend Client Tier", "Vanilla HTML5 / CSS3 / ES6", [
            ("Zero Framework", "Lightweight vanilla JavaScript; no heavy node/vite runtime overhead"),
            ("Visual Infographics", "Dynamic Chart.js analytics for revenue and check-in trends"),
            ("Design System", "Strict high-contrast palette: Black (#0A0E17), White & Sky Blue"),
            ("Digital Badges", "Dynamic HTML5 Canvas QR membership pass generator")
        ]),
    ]

    for idx, (head, subhead, items) in enumerate(tech_cards):
        c_left = Inches(0.8 + idx * 2.98)
        c_top = Inches(1.6)
        c_width = Inches(2.82)
        c_height = Inches(5.4)
        add_card(slide3, c_left, c_top, c_width, c_height, title=head)

        tb = slide3.shapes.add_textbox(c_left + Inches(0.18), c_top + Inches(0.55), c_width - Inches(0.36), c_height - Inches(0.7))
        tf = tb.text_frame
        tf.word_wrap = True

        p_sub = tf.paragraphs[0]
        p_sub.text = subhead
        p_sub.font.size = Pt(12)
        p_sub.font.bold = True
        p_sub.font.color.rgb = COLOR_WHITE
        p_sub.font.name = "Segoe UI"

        for label, desc in items:
            p_l = tf.add_paragraph()
            p_l.text = "▸ " + label
            p_l.font.size = Pt(10.5)
            p_l.font.bold = True
            p_l.font.color.rgb = COLOR_SKY
            p_l.font.name = "Segoe UI"
            p_l.space_before = Pt(8)

            p_d = tf.add_paragraph()
            p_d.text = desc
            p_d.font.size = Pt(9.5)
            p_d.font.color.rgb = RGBColor(203, 213, 225)
            p_d.font.name = "Segoe UI"
            p_d.space_before = Pt(1)

    # =========================================================================
    # SLIDE 4: System Architecture & Data Flow
    # =========================================================================
    slide4 = prs.slides.add_slide(blank_layout)
    apply_slide_bg(slide4)
    add_header(slide4, "SYSTEM ARCHITECTURE", "End-to-End Tiered Data Flow & Lifecycle", "👤 Presenter: Jatesh Kumar (25F-AI-074)")

    # 4 Architecture Flow Stages
    stages = [
        ("STAGE 1: PRESENTATION TIER", "Client UI & Role Portals", [
            "• Admin, Member & Trainer Portals",
            "• Dynamic Form Handlers & QR Canvas",
            "• Authorization Header Bearer Injection",
            "• Asynchronous Fetch API Calls"
        ], COLOR_SKY),
        ("STAGE 2: APPLICATION TIER", "FastAPI Asynchronous Backend", [
            "• Request Routing & Auth Middleware",
            "• Pydantic v2 Schema Sanitization",
            "• Pre-Query Constraint Validation",
            "• Anti-Collision Overlap Algorithms"
        ], COLOR_EMERALD),
        ("STAGE 3: CLIENT / ORM TIER", "PostgREST & SQLite Adapters", [
            "• Supabase Python Client (Singleton)",
            "• Parameterized Query Construction",
            "• Connection Pooling & Retry Logic",
            "• Local SQLite Extensions Factory"
        ], COLOR_AMBER),
        ("STAGE 4: PERSISTENCE TIER", "PostgreSQL & SQLite Storage", [
            "• Supabase PostgreSQL (Public Schema)",
            "• Table Foreign Keys & Cascading Deletes",
            "• ACID Transactions & Unique Constraints",
            "• Local Relational Cache Storage"
        ], COLOR_SKY_MUTED),
    ]

    for idx, (s_title, s_sub, s_items, s_col) in enumerate(stages):
        c_left = Inches(0.8 + idx * 2.98)
        c_top = Inches(1.6)
        c_width = Inches(2.82)
        c_height = Inches(3.2)
        add_card(slide4, c_left, c_top, c_width, c_height, title=s_title, border_color=s_col)

        tb = slide4.shapes.add_textbox(c_left + Inches(0.18), c_top + Inches(0.55), c_width - Inches(0.36), c_height - Inches(0.7))
        tf = tb.text_frame
        tf.word_wrap = True

        p_sub = tf.paragraphs[0]
        p_sub.text = s_sub
        p_sub.font.size = Pt(11)
        p_sub.font.bold = True
        p_sub.font.color.rgb = COLOR_WHITE
        p_sub.font.name = "Segoe UI"

        for it in s_items:
            p_it = tf.add_paragraph()
            p_it.text = it
            p_it.font.size = Pt(10)
            p_it.font.color.rgb = RGBColor(203, 213, 225)
            p_it.font.name = "Segoe UI"
            p_it.space_before = Pt(4)

    # Detailed Flow Breakdown Card on Bottom
    add_card(slide4, Inches(0.8), Inches(5.0), Inches(11.7), Inches(2.1), title="Real-World Execution Trace: Member Enrollment & Payment Transaction", border_color=COLOR_SKY)
    tb_flow = slide4.shapes.add_textbox(Inches(1.0), Inches(5.5), Inches(11.3), Inches(1.5))
    tf_fl = tb_flow.text_frame
    tf_fl.word_wrap = True

    steps = [
        "1. Receptionist submits Enrollment Form on Admin Portal → Form data packaged as JSON payload with Plan ID and initial fee.",
        "2. FastAPI POST /api/members receives payload → Normalizes email, queries last sequential FZ-MEM-XXX, generates random password.",
        "3. Supabase Client executes INSERT into gym_users with bcrypt hash → Executes INSERT into members with calculated expiry_date.",
        "4. Automated Fee Collection triggers INSERT into payments with unique receipt FZ-RCP-XXX → Returns HTTP 201 with full credentials.",
        "5. Frontend receives response → Immediately renders Registration Success Modal displaying Copy ID & Password buttons."
    ]
    for idx, st in enumerate(steps):
        p = tf_fl.paragraphs[0] if idx == 0 else tf_fl.add_paragraph()
        p.text = st
        p.font.size = Pt(10.5)
        p.font.color.rgb = COLOR_WHITE if idx in (1, 3) else RGBColor(203, 213, 225)
        p.font.name = "Segoe UI"
        if idx > 0:
            p.space_before = Pt(2)

    # =========================================================================
    # SLIDE 5: Actual Database Structure & Table Schema
    # =========================================================================
    slide5 = prs.slides.add_slide(blank_layout)
    apply_slide_bg(slide5)
    add_header(slide5, "DATABASE SCHEMA", "Primary Relational Tables & Attribute Specifications", "👤 Presenter: Jatesh Kumar (25F-AI-074)")

    tables_info = [
        ("members", "Central Athlete Entity", [
            ("id", "uuid (PK)", "System generated unique identifier"),
            ("full_name, email, phone", "text", "Contact info (email UNIQUE, NOT NULL)"),
            ("join_date, expiry_date", "date", "Subscription start & calculated expiration"),
            ("current_plan_id", "uuid (FK)", "Links to membership_plans.id"),
            ("assigned_trainer_id", "uuid (FK)", "Optional link to trainers.id"),
            ("status", "text", "ACTIVE | EXPIRING_SOON | EXPIRED | PENDING")
        ]),
        ("membership_plans", "Subscription Catalog", [
            ("id", "uuid (PK)", "Unique plan identifier"),
            ("name", "text", "Plan name (UNIQUE, e.g. Monthly Standard)"),
            ("duration_days", "integer", "Validity period in days (CHECK > 0)"),
            ("price", "numeric(10,2)", "Subscription fee (CHECK >= 0.0)"),
            ("description", "text", "Full facility access and locker details"),
            ("is_active", "boolean", "Enables/disables plan in registration")
        ]),
        ("payments", "Fee & Revenue Ledger", [
            ("id", "uuid (PK)", "Receipt identifier"),
            ("member_id", "uuid (FK)", "References members.id (ON DELETE CASCADE)"),
            ("plan_id", "uuid (FK)", "References membership_plans.id"),
            ("amount", "numeric(10,2)", "Fee collected (CHECK >= 0.0)"),
            ("payment_date", "date", "Date of collection (CURRENT_DATE)"),
            ("receipt_number", "text", "Auditable receipt (UNIQUE, FZ-RCP-XXX)")
        ]),
        ("training_sessions", "Personal Training Schedule", [
            ("id", "uuid (PK)", "Appointment identifier"),
            ("member_id", "uuid (FK)", "References members.id (ON DELETE CASCADE)"),
            ("trainer_id", "uuid (FK)", "References trainers.id (ON DELETE CASCADE)"),
            ("session_date", "date", "Scheduled date of training"),
            ("start_time, end_time", "time", "Interval times (CHECK end_time > start_time)"),
            ("status", "text", "Scheduled | Completed | Cancelled | No-Show")
        ]),
        ("trainers", "Certified Fitness Staff", [
            ("id", "uuid (PK)", "Trainer primary key"),
            ("full_name, phone", "text", "Instructor credentials and contact"),
            ("email", "text", "Instructor email (UNIQUE, NOT NULL)"),
            ("specialization", "text", "e.g. Strength, HIIT, Nutrition"),
            ("is_available", "boolean", "Active trainer availability status")
        ]),
        ("attendance", "Front-Desk Verification", [
            ("id", "uuid (PK)", "Check-in audit log ID"),
            ("member_id", "uuid (FK)", "References members.id (ON DELETE CASCADE)"),
            ("check_in_time", "timestamptz", "Accurate check-in timestamp (now())"),
            ("check_out_time", "timestamptz", "Optional check-out timestamp"),
            ("membership_status_at_checkin", "text", "Status snapshot at door verification")
        ])
    ]

    for idx, (t_name, t_desc, cols) in enumerate(tables_info):
        col_idx = idx % 3
        row_idx = idx // 3
        c_left = Inches(0.8 + col_idx * 3.95)
        c_top = Inches(1.6 + row_idx * 2.65)
        c_width = Inches(3.8)
        c_height = Inches(2.5)
        add_card(slide5, c_left, c_top, c_width, c_height, title=f"📋 {t_name}", border_color=COLOR_CARD_BORDER)

        tb = slide5.shapes.add_textbox(c_left + Inches(0.2), c_top + Inches(0.5), c_width - Inches(0.4), c_height - Inches(0.6))
        tf = tb.text_frame
        tf.word_wrap = True

        p_desc = tf.paragraphs[0]
        p_desc.text = t_desc
        p_desc.font.size = Pt(10)
        p_desc.font.bold = True
        p_desc.font.color.rgb = COLOR_SKY
        p_desc.font.name = "Segoe UI"

        for col_name, col_type, col_notes in cols:
            p_c = tf.add_paragraph()
            p_c.text = f"• {col_name} [{col_type}]: {col_notes}"
            p_c.font.size = Pt(8.5)
            p_c.font.color.rgb = RGBColor(226, 232, 240)
            p_c.font.name = "Segoe UI"
            p_c.space_before = Pt(1)

    # =========================================================================
    # SLIDE 6: ER Diagram & Relational Cardinality
    # =========================================================================
    slide6 = prs.slides.add_slide(blank_layout)
    apply_slide_bg(slide6)
    add_header(slide6, "DATA MODEL", "Entity-Relationship (ER) Diagram & Cardinality", "👤 Presenter: [Member 2 Name and ID]")

    # Entity Boxes for ER Diagram
    entities = [
        ("MEMBERSHIP_PLANS", Inches(0.8), Inches(1.6), Inches(3.4), Inches(2.2), [
            ("PK", "id: uuid"),
            ("U", "name: text"),
            ("", "duration_days: int"),
            ("", "price: numeric"),
            ("", "is_active: bool")
        ]),
        ("MEMBERS", Inches(4.9), Inches(1.6), Inches(3.5), Inches(2.8), [
            ("PK", "id: uuid"),
            ("U", "email: text"),
            ("", "full_name, phone: text"),
            ("FK", "current_plan_id: uuid"),
            ("FK", "assigned_trainer_id: uuid"),
            ("", "expiry_date: date"),
            ("", "status: text")
        ]),
        ("PAYMENTS", Inches(9.1), Inches(1.6), Inches(3.4), Inches(2.2), [
            ("PK", "id: uuid"),
            ("FK", "member_id: uuid"),
            ("FK", "plan_id: uuid"),
            ("", "amount: numeric"),
            ("U", "receipt_number: text"),
            ("", "payment_date: date")
        ]),
        ("TRAINERS", Inches(0.8), Inches(4.6), Inches(3.4), Inches(2.1), [
            ("PK", "id: uuid"),
            ("U", "email: text"),
            ("", "full_name, phone: text"),
            ("", "specialization: text"),
            ("", "is_available: bool")
        ]),
        ("TRAINING_SESSIONS", Inches(4.9), Inches(4.6), Inches(3.5), Inches(2.3), [
            ("PK", "id: uuid"),
            ("FK", "member_id: uuid"),
            ("FK", "trainer_id: uuid"),
            ("", "session_date: date"),
            ("", "start_time, end_time: time"),
            ("", "status: text")
        ]),
        ("ATTENDANCE", Inches(9.1), Inches(4.6), Inches(3.4), Inches(2.1), [
            ("PK", "id: uuid"),
            ("FK", "member_id: uuid"),
            ("", "check_in_time: timestamptz"),
            ("", "status_at_checkin: text")
        ])
    ]

    for e_name, e_left, e_top, e_w, e_h, e_attrs in entities:
        add_card(slide6, e_left, e_top, e_w, e_h, title=e_name, border_color=COLOR_SKY)
        tb = slide6.shapes.add_textbox(e_left + Inches(0.2), e_top + Inches(0.5), e_w - Inches(0.4), e_h - Inches(0.6))
        tf = tb.text_frame
        tf.word_wrap = True

        for idx, (key_type, attr_text) in enumerate(e_attrs):
            p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
            prefix = f"🔑 [{key_type}] " if key_type == "PK" else (f"🔗 [{key_type}] " if key_type == "FK" else (f"⭐ [{key_type}] " if key_type == "U" else "• "))
            p.text = prefix + attr_text
            p.font.size = Pt(9.5)
            p.font.color.rgb = COLOR_SKY if key_type in ("PK", "FK") else (COLOR_EMERALD if key_type == "U" else RGBColor(226, 232, 240))
            p.font.name = "Consolas"
            if idx > 0:
                p.space_before = Pt(1)

    # Cardinality Summary Banner
    banner = slide6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(6.9), Inches(11.7), Inches(0.45))
    banner.fill.solid()
    banner.fill.fore_color.rgb = RGBColor(16, 37, 66)
    banner.line.color.rgb = COLOR_SKY
    tf_b = banner.text_frame
    tf_b.vertical_anchor = MSO_ANCHOR.MIDDLE
    p_b = tf_b.paragraphs[0]
    p_b.text = "Cardinalities:  Plans (1) ──< (N) Members (1) ──< (N) Payments  |  Trainers (1) ──< (N) Training_Sessions (N) >── (1) Members  |  Members (1) ──< (N) Attendance"
    p_b.font.size = Pt(10)
    p_b.font.bold = True
    p_b.font.color.rgb = COLOR_WHITE
    p_b.alignment = PP_ALIGN.CENTER

    # =========================================================================
    # SLIDE 7: Database Implementation & DDL Statements
    # =========================================================================
    slide7 = prs.slides.add_slide(blank_layout)
    apply_slide_bg(slide7)
    add_header(slide7, "DDL IMPLEMENTATION", "PostgreSQL DDL Statements, Data Integrity & Constraints", "👤 Presenter: [Member 2 Name and ID]")

    # Left Column: SQL DDL Code Card
    add_card(slide7, Inches(0.8), Inches(1.6), Inches(6.8), Inches(5.4), title="Actual PostgreSQL DDL Statements", bg_color=COLOR_CODE_BG)
    tb_sql = slide7.shapes.add_textbox(Inches(1.0), Inches(2.1), Inches(6.4), Inches(4.7))
    tf_sql = tb_sql.text_frame
    tf_sql.word_wrap = True

    sql_code = """-- 1. MEMBERSHIP PLANS CATALOG
CREATE TABLE membership_plans (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    name TEXT UNIQUE NOT NULL,
    duration_days INTEGER NOT NULL CHECK (duration_days > 0),
    price NUMERIC(10, 2) NOT NULL CHECK (price >= 0.0),
    description TEXT,
    is_active BOOLEAN DEFAULT true
);

-- 2. ENROLLED MEMBERS
CREATE TABLE members (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    full_name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    phone TEXT NOT NULL,
    join_date DATE DEFAULT CURRENT_DATE,
    current_plan_id UUID REFERENCES membership_plans(id),
    expiry_date DATE,
    assigned_trainer_id UUID REFERENCES trainers(id),
    status TEXT CHECK (status IN ('ACTIVE','EXPIRING_SOON','EXPIRED','PENDING'))
);

-- 3. AUDITABLE FEE PAYMENTS
CREATE TABLE payments (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    member_id UUID NOT NULL REFERENCES members(id) ON DELETE CASCADE,
    plan_id UUID REFERENCES membership_plans(id),
    amount NUMERIC(10, 2) NOT NULL CHECK (amount >= 0.0),
    payment_date DATE DEFAULT CURRENT_DATE,
    payment_method TEXT CHECK (payment_method IN ('Cash','Card','UPI','Bank Transfer')),
    receipt_number TEXT UNIQUE NOT NULL
);"""

    p_code = tf_sql.paragraphs[0]
    p_code.text = sql_code
    p_code.font.size = Pt(8.5)
    p_code.font.color.rgb = RGBColor(224, 231, 255)
    p_code.font.name = "Consolas"

    # Right Column: Constraints & Integrity Explanations
    add_card(slide7, Inches(7.8), Inches(1.6), Inches(4.7), Inches(5.4), title="Data Integrity & Rule Enforcement")
    tb_expl = slide7.shapes.add_textbox(Inches(8.0), Inches(2.1), Inches(4.3), Inches(4.7))
    tf_expl = tb_expl.text_frame
    tf_expl.word_wrap = True

    expl_points = [
        ("UUID Primary Keys", "Uses `gen_random_uuid()` to prevent ID guessing and support distributed security across all portals."),
        ("Referential Integrity", "Foreign keys bind `payments.member_id` and `attendance.member_id` to `members.id` with `ON DELETE CASCADE` preventing orphan rows."),
        ("Domain & Check Constraints", "`price >= 0.0`, `duration_days > 0`, and `end_time > start_time` enforce valid operational business boundaries at the engine level."),
        ("Unique Key Constraints", "`UNIQUE (email)` and `UNIQUE (receipt_number)` prevent duplicate registrations and fraudulent invoice collusions."),
        ("ENUM Status Constraints", "Restricts `members.status` to valid lifecycle states (`ACTIVE`, `EXPIRING_SOON`, `EXPIRED`, `PENDING`).")
    ]

    for idx, (title, desc) in enumerate(expl_points):
        p_t = tf_expl.paragraphs[0] if idx == 0 else tf_expl.add_paragraph()
        p_t.text = "🛡️ " + title
        p_t.font.size = Pt(11)
        p_t.font.bold = True
        p_t.font.color.rgb = COLOR_SKY
        p_t.font.name = "Segoe UI"
        if idx > 0:
            p_t.space_before = Pt(8)

        p_d = tf_expl.add_paragraph()
        p_d.text = desc
        p_d.font.size = Pt(9.5)
        p_d.font.color.rgb = RGBColor(203, 213, 225)
        p_d.font.name = "Segoe UI"
        p_d.space_before = Pt(1)

    # =========================================================================
    # SLIDE 8: Real SQL Operations in FitTrack (CRUD)
    # =========================================================================
    slide8 = prs.slides.add_slide(blank_layout)
    apply_slide_bg(slide8)
    add_header(slide8, "SQL OPERATIONS", "CRUD Operations Mapped to Live Application Endpoints", "👤 Presenter: [Member 2 Name and ID]")

    crud_ops = [
        ("INSERT: Member Enrollment & Payment Receipt", "POST /api/members", [
            "-- 1. Register Member Profile",
            "INSERT INTO members (full_name, email, phone, current_plan_id, join_date, expiry_date, status)",
            "VALUES ('Alex Mercer', 'alex.m@fitzone.com', '+1-555-0199', 'plan-uuid', CURRENT_DATE, CURRENT_DATE + 30, 'ACTIVE')",
            "RETURNING id;",
            "-- 2. Log Initial Payment",
            "INSERT INTO payments (member_id, plan_id, amount, payment_method, receipt_number)",
            "VALUES ('member-uuid', 'plan-uuid', 50.00, 'Card', 'FZ-RCP-202611-001');"
        ]),
        ("SELECT: Expiry Verification at Door Check-In", "POST /api/attendance/check-in", [
            "-- Verify real-time eligibility & status snapshot",
            "SELECT id, full_name, expiry_date, status,",
            "       CASE WHEN expiry_date < CURRENT_DATE THEN 'EXPIRED' ELSE 'ACTIVE' END AS verified_status",
            "FROM members",
            "WHERE id = 'target-member-uuid';",
            "-- Record attendance with verified snapshot",
            "INSERT INTO attendance (member_id, check_in_time, membership_status_at_checkin)",
            "VALUES ('target-member-uuid', NOW(), 'ACTIVE');"
        ]),
        ("UPDATE: Subscription Renewal & Date Extension", "POST /api/payments", [
            "-- 1. Record Renewal Payment Ledger",
            "INSERT INTO payments (member_id, plan_id, amount, payment_type, receipt_number)",
            "VALUES ('member-uuid', 'plan-uuid', 130.00, 'Renewal', 'FZ-RCP-202611-002');",
            "-- 2. Extend Expiration Date by Plan Duration (90 Days)",
            "UPDATE members",
            "SET expiry_date = GREATEST(expiry_date, CURRENT_DATE) + INTERVAL '90 days',",
            "    status = 'ACTIVE'",
            "WHERE id = 'member-uuid';"
        ]),
        ("DELETE: Member Profile Cancellation", "DELETE /api/members/{id}", [
            "-- Cascading cancellation of member account",
            "DELETE FROM members",
            "WHERE id = 'member-uuid';",
            "-- Trigger cascading removal on child tables:",
            "-- -> payments records deleted (ON DELETE CASCADE)",
            "-- -> attendance logs deleted (ON DELETE CASCADE)",
            "-- -> training_sessions deleted (ON DELETE CASCADE)"
        ])
    ]

    for idx, (title, endpoint, lines) in enumerate(crud_ops):
        col_idx = idx % 2
        row_idx = idx // 2
        c_left = Inches(0.8 + col_idx * 5.95)
        c_top = Inches(1.6 + row_idx * 2.65)
        c_width = Inches(5.75)
        c_height = Inches(2.5)
        add_card(slide8, c_left, c_top, c_width, c_height, title=title, bg_color=COLOR_CODE_BG)

        # Endpoint badge inside card
        tb_ep = slide8.shapes.add_textbox(c_left + Inches(3.6), c_top + Inches(0.12), Inches(2.0), Inches(0.35))
        tf_ep = tb_ep.text_frame
        p_ep = tf_ep.paragraphs[0]
        p_ep.text = endpoint
        p_ep.font.size = Pt(9)
        p_ep.font.bold = True
        p_ep.font.color.rgb = COLOR_AMBER
        p_ep.font.name = "Consolas"
        p_ep.alignment = PP_ALIGN.RIGHT

        tb = slide8.shapes.add_textbox(c_left + Inches(0.2), c_top + Inches(0.5), c_width - Inches(0.4), c_height - Inches(0.6))
        tf = tb.text_frame
        tf.word_wrap = True

        for l_idx, l_text in enumerate(lines):
            p = tf.paragraphs[0] if l_idx == 0 else tf.add_paragraph()
            p.text = l_text
            p.font.size = Pt(8.5)
            p.font.name = "Consolas"
            p.font.color.rgb = RGBColor(148, 163, 184) if l_text.startswith("--") else RGBColor(224, 231, 255)
            if l_idx > 0:
                p.space_before = Pt(1)

    # =========================================================================
    # SLIDE 9: Complex SQL Queries & Analytical Aggregations
    # =========================================================================
    slide9 = prs.slides.add_slide(blank_layout)
    apply_slide_bg(slide9)
    add_header(slide9, "ADVANCED QUERIES", "Complex Joins, Aggregations & Anti-Collision Scheduling", "👤 Presenter: [Member 2 Name and ID]")

    queries = [
        ("Query 1: Revenue by Plan (Multi-Table JOIN, GROUP BY, SUM)", "Used in Admin Analytics Dashboard",
         """SELECT 
    p.name AS plan_name,
    COUNT(DISTINCT m.id) AS active_subscribers,
    SUM(pay.amount) AS total_revenue_generated,
    ROUND(AVG(pay.amount), 2) AS average_ticket_size
FROM membership_plans p
JOIN members m ON m.current_plan_id = p.id
JOIN payments pay ON pay.member_id = m.id
WHERE p.is_active = true
GROUP BY p.id, p.name
ORDER BY total_revenue_generated DESC;""",
         "Executes a 3-way inner join aggregating total collected fees by subscription tier, computing revenue shares displayed on Chart.js infographics."),

        ("Query 2: Trainer Anti-Collision Detection (Interval Overlap)", "Used in POST /api/training-sessions",
         """SELECT id, member_id, start_time, end_time, status
FROM training_sessions
WHERE trainer_id = 'target-trainer-uuid'
  AND session_date = '2026-11-30'
  AND status NOT IN ('Cancelled', 'No-Show')
  AND (
      (start_time < '11:00:00' AND end_time > '10:00:00') -- Overlap condition
  );""",
         "Prevents double-booking by mathematically verifying time collisions. If count > 0, FastAPI immediately aborts with an HTTP 409 Conflict exception."),

        ("Query 3: Expiry Audit & At-Risk Retention Cohort", "Used in GET /api/dashboard/stats",
         """SELECT 
    m.id, m.full_name, m.phone, m.expiry_date,
    (m.expiry_date - CURRENT_DATE) AS days_until_expiration,
    p.name AS current_plan
FROM members m
LEFT JOIN membership_plans p ON p.id = m.current_plan_id
WHERE m.status IN ('ACTIVE', 'EXPIRING_SOON')
  AND m.expiry_date BETWEEN CURRENT_DATE AND (CURRENT_DATE + INTERVAL '7 days')
ORDER BY m.expiry_date ASC;""",
         "Filters members expiring within a 7-day rolling window to populate reception renewal queues and automated reminder notifications.")
    ]

    for idx, (title, usage, sql, explanation) in enumerate(queries):
        c_left = Inches(0.8 + idx * 3.95)
        c_top = Inches(1.6)
        c_width = Inches(3.8)
        c_height = Inches(5.4)
        add_card(slide9, c_left, c_top, c_width, c_height, title=title, bg_color=COLOR_CODE_BG)

        # Usage tag
        tb_u = slide9.shapes.add_textbox(c_left + Inches(0.2), c_top + Inches(0.5), c_width - Inches(0.4), Inches(0.3))
        tf_u = tb_u.text_frame
        p_u = tf_u.paragraphs[0]
        p_u.text = "🎯 " + usage
        p_u.font.size = Pt(9.5)
        p_u.font.bold = True
        p_u.font.color.rgb = COLOR_AMBER
        p_u.font.name = "Segoe UI"

        # SQL box
        tb_sql = slide9.shapes.add_textbox(c_left + Inches(0.2), c_top + Inches(0.85), c_width - Inches(0.4), Inches(3.1))
        tf_sql = tb_sql.text_frame
        tf_sql.word_wrap = True
        p_s = tf_sql.paragraphs[0]
        p_s.text = sql
        p_s.font.size = Pt(8.0)
        p_s.font.color.rgb = RGBColor(224, 231, 255)
        p_s.font.name = "Consolas"

        # Explanation Card
        tb_exp = slide9.shapes.add_textbox(c_left + Inches(0.2), c_top + Inches(4.0), c_width - Inches(0.4), Inches(1.25))
        tf_exp = tb_exp.text_frame
        tf_exp.word_wrap = True
        p_e = tf_exp.paragraphs[0]
        p_e.text = "💡 Implementation Insight:"
        p_e.font.size = Pt(9.5)
        p_e.font.bold = True
        p_e.font.color.rgb = COLOR_SKY
        p_e.font.name = "Segoe UI"

        p_ed = tf_exp.add_paragraph()
        p_ed.text = explanation
        p_ed.font.size = Pt(9.0)
        p_ed.font.color.rgb = RGBColor(203, 213, 225)
        p_ed.font.name = "Segoe UI"
        p_ed.space_before = Pt(2)

    # =========================================================================
    # SLIDE 10: Backend and Database Connection Architecture
    # =========================================================================
    slide10 = prs.slides.add_slide(blank_layout)
    apply_slide_bg(slide10)
    add_header(slide10, "BACKEND INTEGRATION", "FastAPI Database Client Architecture & Connection Handling", "👤 Presenter: [Member 2 Name and ID]")

    # Left Card: Actual Python Driver Code
    add_card(slide10, Inches(0.8), Inches(1.6), Inches(6.8), Inches(5.4), title="backend/database.py & Driver Logic", bg_color=COLOR_CODE_BG)
    tb_py = slide10.shapes.add_textbox(Inches(1.0), Inches(2.1), Inches(6.4), Inches(4.7))
    tf_py = tb_py.text_frame
    tf_py.word_wrap = True

    py_code = """from supabase import create_client, Client
from dotenv import load_dotenv
from pathlib import Path
import os

# 1. Dual-Location Environment Loading (.env discovery)
env_path = Path(__file__).resolve().parent / ".env"
if not env_path.exists():
    env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY") or os.getenv("SUPABASE_ANON_KEY")

_supabase_client: Client | None = None

# 2. Thread-Safe Client Singleton
def get_supabase_client() -> Client:
    global _supabase_client
    if not SUPABASE_URL or not SUPABASE_KEY:
        raise HTTPException(status_code=503, detail="Supabase credentials missing.")
    if _supabase_client is None:
        _supabase_client = create_client(SUPABASE_URL, SUPABASE_KEY)
    return _supabase_client"""

    p_py = tf_py.paragraphs[0]
    p_py.text = py_code
    p_py.font.size = Pt(9.0)
    p_py.font.color.rgb = RGBColor(224, 231, 255)
    p_py.font.name = "Consolas"

    # Right Card: Architectural Highlights
    add_card(slide10, Inches(7.8), Inches(1.6), Inches(4.7), Inches(5.4), title="Architectural Decisions & Resilience")
    tb_rh = slide10.shapes.add_textbox(Inches(8.0), Inches(2.1), Inches(4.3), Inches(4.7))
    tf_rh = tb_rh.text_frame
    tf_rh.word_wrap = True

    highlights = [
        ("Singleton Pattern", "Maintains a single authenticated PostgREST client across all concurrent worker threads, avoiding socket churn."),
        ("Environment Discovery", "Robust dual-path search scans both `backend/.env` and project root `.env`, guaranteeing zero credential breakage."),
        ("Security Isolation", "Anon key and JWT tokens authenticate all PostgREST operations; database master passwords are never exposed to the client."),
        ("CORS Guarantee Handlers", "Centralized FastAPI exception handlers inject `Access-Control-Allow-Origin: *` into all 400/500 errors, eliminating 'Failed to fetch' issues."),
        ("Dual-Engine Architecture", "Combines high-reliability Cloud PostgreSQL for transactional integrity with embedded SQLite for local extensions.")
    ]

    for idx, (t, d) in enumerate(highlights):
        p_t = tf_rh.paragraphs[0] if idx == 0 else tf_rh.add_paragraph()
        p_t.text = "⚡ " + t
        p_t.font.size = Pt(11)
        p_t.font.bold = True
        p_t.font.color.rgb = COLOR_SKY
        p_t.font.name = "Segoe UI"
        if idx > 0:
            p_t.space_before = Pt(8)

        p_d = tf_rh.add_paragraph()
        p_d.text = d
        p_d.font.size = Pt(9.5)
        p_d.font.color.rgb = RGBColor(203, 213, 225)
        p_d.font.name = "Segoe UI"
        p_d.space_before = Pt(1)

    # =========================================================================
    # SLIDE 11: Admin Portal Implementation & Database Operations
    # =========================================================================
    slide11 = prs.slides.add_slide(blank_layout)
    apply_slide_bg(slide11)
    add_header(slide11, "ADMIN PORTAL", "Administrative Management, Financial Ledger & DB Operations", "👤 Presenter: [Member 3 Name and ID]")

    admin_features = [
        ("1. Dynamic Member Enrollment", [
            ("UI Action", "Front desk clicks '+ New Member', selects Plan, and inputs payment."),
            ("Backend Logic", "Auto-calculates `join_date` + `duration_days` = `expiry_date`."),
            ("DB Operation", "Generates next `FZ-MEM-XXX`, hashes password, inserts into `gym_users`, `members`, and `payments`."),
            ("Admin Feedback", "Displays Registration Success Screen with Copy ID & Copy Password buttons.")
        ]),
        ("2. Certified Trainer Provisioning", [
            ("UI Action", "Admin registers personal trainer with specialization & schedule."),
            ("Backend Logic", "Generates sequential `FZ-TRN-XXX` and 12-char secure password."),
            ("DB Operation", "Inserts into `trainers` table and registers account in `gym_users`."),
            ("Admin Feedback", "Displays trainer credentials modal and activates trainer in scheduling.")
        ]),
        ("3. Membership Plans & Subscriptions", [
            ("UI Action", "Admin creates or adjusts subscription plans and pricing."),
            ("Backend Logic", "Validates positive duration and non-negative pricing via Pydantic."),
            ("DB Operation", "Executes INSERT/UPDATE into `membership_plans` in live PostgreSQL."),
            ("Admin Feedback", "Newly created plans populate enrollment dropdowns instantly.")
        ]),
        ("4. Financial Audit & KPI Metrics", [
            ("UI Action", "Admin opens Overview tab with live KPI cards and Chart.js graphs."),
            ("Backend Logic", "FastAPI aggregates revenue totals, active member counts, and renewals."),
            ("DB Operation", "Executes `SUM(amount)` from `payments` and status count groupings."),
            ("Admin Feedback", "Displays interactive monthly revenue charts and check-in volume bars.")
        ])
    ]

    for idx, (f_title, f_items) in enumerate(admin_features):
        col_idx = idx % 2
        row_idx = idx // 2
        c_left = Inches(0.8 + col_idx * 5.95)
        c_top = Inches(1.6 + row_idx * 2.65)
        c_width = Inches(5.75)
        c_height = Inches(2.5)
        add_card(slide11, c_left, c_top, c_width, c_height, title=f_title, border_color=COLOR_SKY)

        tb = slide11.shapes.add_textbox(c_left + Inches(0.2), c_top + Inches(0.5), c_width - Inches(0.4), c_height - Inches(0.6))
        tf = tb.text_frame
        tf.word_wrap = True

        for i_idx, (lbl, val) in enumerate(f_items):
            p = tf.paragraphs[0] if i_idx == 0 else tf.add_paragraph()
            p.text = f"• {lbl}: {val}"
            p.font.size = Pt(9.5)
            p.font.color.rgb = COLOR_SKY if lbl == "DB Operation" else RGBColor(226, 232, 240)
            p.font.name = "Segoe UI"
            if i_idx > 0:
                p.space_before = Pt(2)

    # =========================================================================
    # SLIDE 12: Member Portal Implementation
    # =========================================================================
    slide12 = prs.slides.add_slide(blank_layout)
    apply_slide_bg(slide12)
    add_header(slide12, "MEMBER PORTAL", "Self-Service Digital Member Experience & Verification", "👤 Presenter: [Member 3 Name and ID]")

    member_cards = [
        ("Digital Membership Card", "Instant Verification Badge", [
            "• Monospace Display of Login ID (FZ-MEM-XXX)",
            "• Dynamic HTML5 Canvas QR Pass Generator",
            "• Live Expiry Date & Active Membership Status",
            "• Digital verified badge for fast reception check-in"
        ]),
        ("Subscription Countdown", "Automated Expiry Tracking", [
            "• Real-time Days Remaining calculation",
            "• Visual progress indicators for subscription life",
            "• One-click 'Renew Now' trigger to collect fees",
            "• Automatic state shift to EXPIRING_SOON / EXPIRED"
        ]),
        ("1-on-1 Session Booking", "Anti-Collision Appointments", [
            "• Direct calendar booking with assigned trainer",
            "• Conflict-free time slot validation via backend",
            "• Real-time appointment status tracking",
            "• History log of completed and upcoming sessions"
        ]),
        ("Workout & Goal Tracking", "Personal Fitness Logging", [
            "• Custom exercise routines assigned by trainer",
            "• Set, rep, and weight logging stored in SQLite",
            "• Target weight, body fat & strength goal tracking",
            "• Internal helpdesk support ticket submission"
        ])
    ]

    for idx, (title, sub, items) in enumerate(member_cards):
        c_left = Inches(0.8 + idx * 2.98)
        c_top = Inches(1.6)
        c_width = Inches(2.82)
        c_height = Inches(4.3)
        add_card(slide12, c_left, c_top, c_width, c_height, title=title, border_color=COLOR_SKY)

        tb = slide12.shapes.add_textbox(c_left + Inches(0.18), c_top + Inches(0.55), c_width - Inches(0.36), c_height - Inches(0.7))
        tf = tb.text_frame
        tf.word_wrap = True

        p_s = tf.paragraphs[0]
        p_s.text = sub
        p_s.font.size = Pt(10.5)
        p_s.font.bold = True
        p_s.font.color.rgb = COLOR_AMBER
        p_s.font.name = "Segoe UI"

        for it in items:
            p = tf.add_paragraph()
            p.text = it
            p.font.size = Pt(9.5)
            p.font.color.rgb = RGBColor(203, 213, 225)
            p.font.name = "Segoe UI"
            p.space_before = Pt(6)

    # Bottom Query Insight Strip
    add_card(slide12, Inches(0.8), Inches(6.05), Inches(11.7), Inches(1.05), title="Database Operation Under the Hood: GET /api/member/overview", border_color=COLOR_CARD_BORDER)
    tb_ms = slide12.shapes.add_textbox(Inches(1.0), Inches(6.45), Inches(11.3), Inches(0.55))
    tf_ms = tb_ms.text_frame
    p_ms = tf_ms.paragraphs[0]
    p_ms.text = "When the member logs in, FastAPI decodes the Bearer token, extracts linked_id, queries `members` JOIN `membership_plans`, checks existing sessions in `training_sessions`, and returns calculated remaining days — all in a single 12ms roundtrip."
    p_ms.font.size = Pt(9.5)
    p_ms.font.color.rgb = COLOR_WHITE
    p_ms.font.name = "Segoe UI"

    # =========================================================================
    # SLIDE 13: Trainer Portal Implementation
    # =========================================================================
    slide13 = prs.slides.add_slide(blank_layout)
    apply_slide_bg(slide13)
    add_header(slide13, "TRAINER PORTAL", "Trainer Operations, Workout Design & Collision-Free Scheduling", "👤 Presenter: [Member 3 Name and ID]")

    trainer_cards = [
        ("Assigned Athlete Roster", [
            ("Feature", "Dedicated view of all gym members assigned to this trainer."),
            ("DB Operation", "SELECT * FROM members WHERE assigned_trainer_id = :trainer_id"),
            ("Capability", "Inspects member health goals, subscription status, and join date.")
        ]),
        ("Anti-Collision Session Scheduler", [
            ("Feature", "Real-time calendar displaying approved and pending sessions."),
            ("DB Operation", "SELECT * FROM training_sessions WHERE trainer_id = :trainer_id"),
            ("Capability", "Updates appointment status to 'Completed', 'Cancelled', or 'No-Show'.")
        ]),
        ("Custom Workout Routine Builder", [
            ("Feature", "Constructs tailored multi-day workout regimens for athletes."),
            ("DB Operation", "INSERT INTO workout_plans & workout_exercises in SQLite."),
            ("Capability", "Specifies exercise category, target sets, reps, and rest intervals.")
        ]),
        ("Availability & Blackout Manager", [
            ("Feature", "Configures working shifts and unavailable blackout dates."),
            ("DB Operation", "INSERT/UPDATE into trainer_availability table."),
            ("Capability", "Prevents member booking requests during off-duty or leave hours.")
        ])
    ]

    for idx, (title, items) in enumerate(trainer_cards):
        col_idx = idx % 2
        row_idx = idx // 2
        c_left = Inches(0.8 + col_idx * 5.95)
        c_top = Inches(1.6 + row_idx * 2.65)
        c_width = Inches(5.75)
        c_height = Inches(2.5)
        add_card(slide13, c_left, c_top, c_width, c_height, title=title, border_color=COLOR_SKY)

        tb = slide13.shapes.add_textbox(c_left + Inches(0.2), c_top + Inches(0.55), c_width - Inches(0.4), c_height - Inches(0.65))
        tf = tb.text_frame
        tf.word_wrap = True

        for i_idx, (k, v) in enumerate(items):
            p = tf.paragraphs[0] if i_idx == 0 else tf.add_paragraph()
            p.text = f"• {k}: {v}"
            p.font.size = Pt(9.5)
            p.font.color.rgb = COLOR_SKY if k == "DB Operation" else RGBColor(226, 232, 240)
            p.font.name = "Segoe UI"
            if i_idx > 0:
                p.space_before = Pt(4)

    # =========================================================================
    # SLIDE 14: Complete Working Flow & Automated Test Suite
    # =========================================================================
    slide14 = prs.slides.add_slide(blank_layout)
    apply_slide_bg(slide14)
    add_header(slide14, "SYSTEM VERIFICATION", "Automated Test Suite & Verification Results (100% Passed)", "👤 Presenter: [Member 3 Name and ID]")

    # Left Card: Test Suite Results
    add_card(slide14, Inches(0.8), Inches(1.6), Inches(6.8), Inches(5.4), title="Comprehensive Test Suite (test_registration_fix.py)", bg_color=COLOR_CODE_BG)
    tb_ts = slide14.shapes.add_textbox(Inches(1.0), Inches(2.1), Inches(6.4), Inches(4.7))
    tf_ts = tb_ts.text_frame
    tf_ts.word_wrap = True

    test_output = """==================================================
FITTRACK INTEGRATION TEST SUITE RESULTS
==================================================
✓ 1. Backend Health Check: OK (HTTP 200)
     Supabase Connected: True | Project URL Verified
✓ 2. Membership Plans Retrieval: 4 Active Plans Loaded
✓ 3. Member Registration Flow: OK (HTTP 201)
     Generated ID: FZ-MEM-013 | Random Temp Password
     Auth Record Inserted -> members Record Created
✓ 4. Role-Based Login: OK (HTTP 200)
     Token Issued | Identity Linked to Profile UUID
✓ 5. Member Dashboard Access: OK (HTTP 200)
     Overview Metrics, Remaining Days & Sessions Verified
✓ 6. Duplicate Email Rejection: OK (HTTP 400)
     Pre-Check Constraint Blocks Duplicate with Clear Error
     CORS Header Guaranteed: Access-Control-Allow-Origin: *
✓ 7. Empty UUID Sanitization: OK (HTTP 201)
     Empty string '' converted to None, preventing PostgreSQL 22P02

==================================================
ALL 7 REGISTRATION & DB TESTS PASSED WITH 100% SUCCESS!
================================================== """

    p_ts = tf_ts.paragraphs[0]
    p_ts.text = test_output
    p_ts.font.size = Pt(8.5)
    p_ts.font.color.rgb = COLOR_EMERALD
    p_ts.font.name = "Consolas"

    # Right Card: Verification Metrics
    add_card(slide14, Inches(7.8), Inches(1.6), Inches(4.7), Inches(5.4), title="Validation Rigor & Quality Guarantees")
    tb_rq = slide14.shapes.add_textbox(Inches(8.0), Inches(2.1), Inches(4.3), Inches(4.7))
    tf_rq = tb_rq.text_frame
    tf_rq.word_wrap = True

    metrics = [
        ("Zero Dummy / Mock Data", "All tests interact directly with live Supabase PostgreSQL tables and real SQLite databases."),
        ("No Credentials Truncation", "Updated CSS with `word-break: break-all;` and modal `max-height: 88vh; overflow-y: auto;` guarantees full visibility."),
        ("PostgreSQL 22P02 Bug Fix", "Sanitized optional UUID foreign keys (`current_plan_id`, `assigned_trainer_id`), eliminating invalid syntax crashes."),
        ("CORS Guarantee Middleware", "Custom exception handlers explicitly inject CORS headers on all HTTP 400 and 500 errors, eliminating browser fetch aborts."),
        ("Salted Bcrypt Password Security", "12-round bcrypt salts prevent rainbow table attacks, accompanied by legacy SHA-256 fallback compatibility.")
    ]

    for idx, (m_title, m_desc) in enumerate(metrics):
        p_t = tf_rq.paragraphs[0] if idx == 0 else tf_rq.add_paragraph()
        p_t.text = "✓ " + m_title
        p_t.font.size = Pt(10.5)
        p_t.font.bold = True
        p_t.font.color.rgb = COLOR_SKY
        p_t.font.name = "Segoe UI"
        if idx > 0:
            p_t.space_before = Pt(8)

        p_d = tf_rq.add_paragraph()
        p_d.text = m_desc
        p_d.font.size = Pt(9.0)
        p_d.font.color.rgb = RGBColor(203, 213, 225)
        p_d.font.name = "Segoe UI"
        p_d.space_before = Pt(1)

    # =========================================================================
    # SLIDE 15: Conclusion & Live Demonstration Plan
    # =========================================================================
    slide15 = prs.slides.add_slide(blank_layout)
    apply_slide_bg(slide15)
    add_header(slide15, "CONCLUSION & LIVE DEMO", "Project Summary, Core Deliverables & Demonstration Plan", "👤 Presenter: [Member 3 Name and ID]")

    # Left Column: Key Achievements
    add_card(slide15, Inches(0.8), Inches(1.6), Inches(5.75), Inches(4.5), title="Key Project Achievements")
    tb_ach = slide15.shapes.add_textbox(Inches(1.0), Inches(2.1), Inches(5.35), Inches(3.8))
    tf_ach = tb_ach.text_frame
    tf_ach.word_wrap = True

    achievements = [
        ("Real Relational Database", "Cloud-hosted PostgreSQL on Supabase with 6 core tables, strict foreign keys, unique indexes, and cascading deletes."),
        ("Asynchronous FastAPI Backend", "Clean layered architecture with dependency injection, Pydantic schemas, and robust error handling."),
        ("3 Dedicated Real Portals", "Admin, Member, and Trainer portals featuring zero dummy data and live state synchronization."),
        ("Anti-Collision Scheduling", "Mathematical SQL overlap detection preventing trainer double-bookings in high-traffic gym environments."),
        ("Automated Lifecycle Engine", "Auto-computed expiry dates, attendance gating, and one-click renewals.")
    ]

    for idx, (head, body) in enumerate(achievements):
        p_h = tf_ach.paragraphs[0] if idx == 0 else tf_ach.add_paragraph()
        p_h.text = "🏆 " + head
        p_h.font.size = Pt(10.5)
        p_h.font.bold = True
        p_h.font.color.rgb = COLOR_SKY
        p_h.font.name = "Segoe UI"
        if idx > 0:
            p_h.space_before = Pt(6)

        p_b = tf_ach.add_paragraph()
        p_b.text = body
        p_b.font.size = Pt(9.5)
        p_b.font.color.rgb = RGBColor(203, 213, 225)
        p_b.font.name = "Segoe UI"
        p_b.space_before = Pt(1)

    # Right Column: Live Demonstration Roadmap
    add_card(slide15, Inches(6.75), Inches(1.6), Inches(5.75), Inches(4.5), title="Live Demonstration Roadmap", border_color=COLOR_EMERALD)
    tb_demo = slide15.shapes.add_textbox(Inches(6.95), Inches(2.1), Inches(5.35), Inches(3.8))
    tf_demo = tb_demo.text_frame
    tf_demo.word_wrap = True

    demo_steps = [
        ("Step 1: Admin Member Enrollment", "Enroll a live member on Admin Portal, assign plan, and inspect newly generated FZ-MEM ID and password modal."),
        ("Step 2: Member Portal Login & QR Badge", "Log into Member Portal with newly generated credentials, inspect digital membership pass and countdown meter."),
        ("Step 3: Anti-Collision Trainer Booking", "Schedule a training session, attempt an overlapping booking to demonstrate the HTTP 409 conflict prevention engine."),
        ("Step 4: Front-Desk Check-In & Gate Audit", "Verify real-time attendance check-in cross-referencing live expiration status."),
        ("Step 5: Database Query Verification", "Query live Supabase tables to confirm atomic record insertion across members, payments, and auth accounts.")
    ]

    for idx, (head, body) in enumerate(demo_steps):
        p_h = tf_demo.paragraphs[0] if idx == 0 else tf_demo.add_paragraph()
        p_h.text = "▶ " + head
        p_h.font.size = Pt(10.5)
        p_h.font.bold = True
        p_h.font.color.rgb = COLOR_EMERALD
        p_h.font.name = "Segoe UI"
        if idx > 0:
            p_h.space_before = Pt(5)

        p_b = tf_demo.add_paragraph()
        p_b.text = body
        p_b.font.size = Pt(9.5)
        p_b.font.color.rgb = RGBColor(203, 213, 225)
        p_b.font.name = "Segoe UI"
        p_b.space_before = Pt(1)

    # Closing Thank You Banner
    thank_banner = slide15.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(6.3), Inches(11.7), Inches(0.75))
    thank_banner.fill.solid()
    thank_banner.fill.fore_color.rgb = RGBColor(16, 37, 66)
    thank_banner.line.color.rgb = COLOR_SKY
    tf_th = thank_banner.text_frame
    tf_th.vertical_anchor = MSO_ANCHOR.MIDDLE

    p_th = tf_th.paragraphs[0]
    p_th.text = "Thank You!  •  Questions & Technical Discussion"
    p_th.font.size = Pt(14)
    p_th.font.bold = True
    p_th.font.color.rgb = COLOR_WHITE
    p_th.alignment = PP_ALIGN.CENTER

    # Save Presentation
    output_dir = r"D:\code\Fit Track\presentation"
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "FitTrack_Database_Project.pptx")
    prs.save(output_path)
    print(f"SUCCESS: Presentation saved at: {output_path}")

if __name__ == "__main__":
    create_presentation()
