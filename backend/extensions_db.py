"""
SQLite Extensions Data Store for FitTrack.
Handles extended relational entities:
- workout_plans & workout_exercises
- member_workout_logs
- fitness_goals
- trainer_availability
- notifications
- support_tickets
- announcements
- exercise_library
"""
import sqlite3
import os
import uuid
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "fittrack_extensions.db"

def get_db():
    conn = sqlite3.connect(str(DB_PATH), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_extensions_db():
    conn = get_db()
    cur = conn.cursor()
    
    # 1. workout_plans
    cur.execute("""
    CREATE TABLE IF NOT EXISTS workout_plans (
        id TEXT PRIMARY KEY,
        trainer_id TEXT,
        member_id TEXT NOT NULL,
        title TEXT NOT NULL,
        goal TEXT,
        notes TEXT,
        created_at TEXT NOT NULL
    );
    """)

    # 2. workout_exercises
    cur.execute("""
    CREATE TABLE IF NOT EXISTS workout_exercises (
        id TEXT PRIMARY KEY,
        workout_plan_id TEXT NOT NULL,
        day_of_week TEXT NOT NULL,
        exercise_name TEXT NOT NULL,
        category TEXT,
        sets INTEGER NOT NULL,
        reps INTEGER NOT NULL,
        rest_seconds INTEGER NOT NULL DEFAULT 60,
        order_idx INTEGER NOT NULL DEFAULT 0,
        FOREIGN KEY (workout_plan_id) REFERENCES workout_plans(id) ON DELETE CASCADE
    );
    """)

    # 3. member_workout_logs
    cur.execute("""
    CREATE TABLE IF NOT EXISTS member_workout_logs (
        id TEXT PRIMARY KEY,
        member_id TEXT NOT NULL,
        exercise_id TEXT,
        exercise_name TEXT NOT NULL,
        completed_date TEXT NOT NULL,
        sets_done INTEGER NOT NULL,
        reps_done INTEGER NOT NULL,
        created_at TEXT NOT NULL
    );
    """)

    # 4. fitness_goals
    cur.execute("""
    CREATE TABLE IF NOT EXISTS fitness_goals (
        id TEXT PRIMARY KEY,
        member_id TEXT NOT NULL,
        goal_text TEXT NOT NULL,
        target_date TEXT,
        status TEXT NOT NULL DEFAULT 'IN_PROGRESS',
        progress_pct INTEGER NOT NULL DEFAULT 0,
        created_at TEXT NOT NULL
    );
    """)

    # 5. trainer_availability
    cur.execute("""
    CREATE TABLE IF NOT EXISTS trainer_availability (
        id TEXT PRIMARY KEY,
        trainer_id TEXT NOT NULL,
        day_of_week TEXT NOT NULL,
        start_time TEXT NOT NULL,
        end_time TEXT NOT NULL,
        is_active INTEGER NOT NULL DEFAULT 1
    );
    """)

    # 6. notifications
    cur.execute("""
    CREATE TABLE IF NOT EXISTS notifications (
        id TEXT PRIMARY KEY,
        recipient_role TEXT NOT NULL,
        recipient_id TEXT,
        title TEXT NOT NULL,
        message TEXT NOT NULL,
        type TEXT NOT NULL DEFAULT 'info',
        is_read INTEGER NOT NULL DEFAULT 0,
        created_at TEXT NOT NULL
    );
    """)

    # 7. support_tickets
    cur.execute("""
    CREATE TABLE IF NOT EXISTS support_tickets (
        id TEXT PRIMARY KEY,
        member_id TEXT NOT NULL,
        member_name TEXT,
        subject TEXT NOT NULL,
        category TEXT NOT NULL,
        message TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'OPEN',
        admin_reply TEXT,
        created_at TEXT NOT NULL,
        updated_at TEXT
    );
    """)

    # 8. announcements
    cur.execute("""
    CREATE TABLE IF NOT EXISTS announcements (
        id TEXT PRIMARY KEY,
        trainer_id TEXT,
        trainer_name TEXT,
        title TEXT NOT NULL,
        message TEXT NOT NULL,
        target_type TEXT NOT NULL DEFAULT 'ALL',
        created_at TEXT NOT NULL
    );
    """)

    # 9. exercise_library
    cur.execute("""
    CREATE TABLE IF NOT EXISTS exercise_library (
        id TEXT PRIMARY KEY,
        trainer_id TEXT,
        name TEXT NOT NULL,
        category TEXT NOT NULL,
        default_sets INTEGER NOT NULL DEFAULT 3,
        default_reps INTEGER NOT NULL DEFAULT 10,
        instructions TEXT
    );
    """)

    conn.commit()

    # Seed default exercises into exercise_library if empty
    cur.execute("SELECT COUNT(*) FROM exercise_library")
    if cur.fetchone()[0] == 0:
        seed_exercises = [
            (str(uuid.uuid4()), None, "Barbell Bench Press", "Chest", 4, 8, "Control the descent to mid-chest; press explosively."),
            (str(uuid.uuid4()), None, "Incline Dumbbell Press", "Chest", 3, 10, "30-degree incline; full contraction at top."),
            (str(uuid.uuid4()), None, "Barbell Deadlift", "Back", 4, 6, "Keep spine neutral, hinge at hips, engage lats."),
            (str(uuid.uuid4()), None, "Lat Pulldown", "Back", 3, 12, "Pull elbows straight down towards ribs."),
            (str(uuid.uuid4()), None, "Barbell Back Squat", "Legs", 4, 8, "Break at hips and knees, hit parallel depth."),
            (str(uuid.uuid4()), None, "Romanian Deadlift", "Legs", 3, 10, "Focus on hamstring stretch and glute squeeze."),
            (str(uuid.uuid4()), None, "Overhead Shoulder Press", "Shoulders", 4, 8, "Strict press overhead with braced core."),
            (str(uuid.uuid4()), None, "Dumbbell Lateral Raise", "Shoulders", 4, 15, "Lead with elbows, pause slightly at top."),
            (str(uuid.uuid4()), None, "Hanging Leg Raise", "Core", 3, 15, "Control swing; engage lower abdominals."),
            (str(uuid.uuid4()), None, "Plank Hold (60s)", "Core", 3, 1, "Keep straight line from head to heels."),
            (str(uuid.uuid4()), None, "HIIT Rowing Intervals", "Cardio", 5, 1, "30s sprint / 30s rest cycle.")
        ]
        cur.executemany("INSERT INTO exercise_library (id, trainer_id, name, category, default_sets, default_reps, instructions) VALUES (?, ?, ?, ?, ?, ?, ?)", seed_exercises)
        conn.commit()

    conn.close()

# Auto-initialize on import
init_extensions_db()
