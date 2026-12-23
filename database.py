import sqlite3
from pathlib import Path
from datetime import datetime, date, timedelta


APP_DIR = Path.home() / "Library" / "Application Support" / "Mimidoro"
DB_FILE = APP_DIR / "mimidoro.db"


class Database:

    def __init__(self):
        APP_DIR.mkdir(parents=True, exist_ok=True)
        self.db_path = DB_FILE
        self.create_tables()

    def connect(self):
        return sqlite3.connect(self.db_path)

    def create_tables(self):
        with self.connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    completed INTEGER NOT NULL DEFAULT 0,
                    pomodoros INTEGER NOT NULL DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            conn.execute("""
                CREATE TABLE IF NOT EXISTS focus_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    task_id INTEGER,
                    duration_seconds INTEGER NOT NULL,
                    completed_at TEXT NOT NULL
                )
            """)

    def add_task(self, title):
        with self.connect() as conn:
            cursor = conn.execute(
                "INSERT INTO tasks (title) VALUES (?)",
                (title,)
            )
            return cursor.lastrowid

    def get_tasks(self):
        with self.connect() as conn:
            conn.row_factory = sqlite3.Row

            return conn.execute("""
                SELECT *
                FROM tasks
                ORDER BY completed ASC, id DESC
            """).fetchall()

    def update_task(self, task_id, title):
        with self.connect() as conn:
            conn.execute(
                "UPDATE tasks SET title = ? WHERE id = ?",
                (title, task_id)
            )

    def complete_task(self, task_id, completed):
        with self.connect() as conn:
            conn.execute(
                "UPDATE tasks SET completed = ? WHERE id = ?",
                (int(completed), task_id)
            )

    def delete_task(self, task_id):
        with self.connect() as conn:
            conn.execute(
                "DELETE FROM tasks WHERE id = ?",
                (task_id,)
            )

    def add_pomodoro(self, task_id):
        with self.connect() as conn:
            conn.execute("""
                UPDATE tasks
                SET pomodoros = pomodoros + 1
                WHERE id = ?
            """, (task_id,))

    def add_focus_session(self, task_id, duration_seconds):
        completed_at = datetime.now().astimezone().isoformat()

        with self.connect() as conn:
            conn.execute("""
                INSERT INTO focus_sessions (
                    task_id,
                    duration_seconds,
                    completed_at
                )
                VALUES (?, ?, ?)
            """, (
                task_id,
                duration_seconds,
                completed_at
            ))

    def get_today_stats(self):
        today = datetime.now().astimezone().date().isoformat()

        with self.connect() as conn:
            result = conn.execute("""
                SELECT
                    COUNT(*) AS sessions,
                    COALESCE(SUM(duration_seconds), 0) AS seconds
                FROM focus_sessions
                WHERE substr(completed_at, 1, 10) = ?
            """, (today,)).fetchone()

        return {
            "sessions": result[0],
            "seconds": result[1]
        }

    def get_completed_tasks_count(self):
        with self.connect() as conn:
            result = conn.execute("""
                SELECT COUNT(*)
                FROM tasks
                WHERE completed = 1
            """).fetchone()

        return result[0]

    def get_weekly_stats(self):
        from datetime import timedelta

        today = datetime.now().astimezone().date()

        results = []

        with self.connect() as conn:
            for i in range(6, -1, -1):
                day = today - timedelta(days=i)

                result = conn.execute("""
                    SELECT COALESCE(SUM(duration_seconds), 0)
                    FROM focus_sessions
                    WHERE substr(completed_at, 1, 10) = ?
                """, (day.isoformat(),)).fetchone()

                results.append({
                    "date": day.isoformat(),
                    "minutes": result[0] / 60
                })

        return results

    def get_monthly_stats(self):
        today = datetime.now().astimezone().date()
        month_prefix = today.strftime("%Y-%m")

        with self.connect() as conn:
            result = conn.execute("""
              SELECT 
                  COUNT(*) AS sessions,
                  COALESCE(SUM(duration_seconds), 0) AS seconds
              FROM focus_sessions
              WHERE substr(completed_at, 1, 7) = ?
            """, (month_prefix,)).fetchone()

        return {
            "sessions": result[0],
            "seconds": result[1]
        }

    def get_study_streak(self):
        with self.connect() as conn:
            rows = conn.execute("""
                SELECT DISTINCT substr(completed_at, 1, 10)
                FROM focus_sessions
                ORDER BY 1 ASC
            """).fetchall()

        study_days = {
            date.fromisoformat(row[0])
            for row in rows
        }

        if not study_days:
            return {
                "current": 0,
                "longest": 0
            }

        today = datetime.now().astimezone().date()

        # Calculate current streak
        current = 0

        if today in study_days:
            check_day = today
        elif today - timedelta(days=1) in study_days:
            check_day = today - timedelta(days=1)
        else:
            check_day = None

        while check_day is not None and check_day in study_days:
            current += 1
            check_day -= timedelta(days=1)

        # Calculate longest streak
        longest = 0
        streak = 0
        previous_day = None

        for day in sorted(study_days):
            if previous_day is not None and day == previous_day + timedelta(days=1):
                streak += 1
            else:
                streak = 1

            longest = max(longest, streak)
            previous_day = day

        return {
            "current": current,
            "longest": longest
        }