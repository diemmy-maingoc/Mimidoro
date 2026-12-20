import sqlite3
from pathlib import Path
from datetime import datetime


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