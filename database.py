
import sqlite3
import json
from pathlib import Path
from datetime import datetime, timezone

# Store the database in the project root.
BASE_DIR = Path(__file__).resolve().parent
DATABASE_PATH = BASE_DIR / "motor_insurance.db"


def get_connection():
    """Create a connection to the SQLite database."""
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    """Create the executions table if it doesn't exist."""

    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS executions (
                id TEXT PRIMARY KEY,
                prompt TEXT NOT NULL,
                details_json TEXT,
                status TEXT NOT NULL DEFAULT 'parsed',
                policy_number TEXT,
                message TEXT,
                error TEXT,
                created_at TEXT NOT NULL,
                completed_at TEXT
            )
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_executions_created_at
            ON executions(created_at)
        """)


def create_execution(execution_id, prompt, details):
    """Save a new policy request and its extracted details."""

    now = datetime.now(timezone.utc).isoformat()

    with get_connection() as connection:
        connection.execute("""
            INSERT INTO executions (
                id, prompt, details_json, status, created_at
            )
            VALUES (?, ?, ?, 'parsed', ?)
        """, (
            execution_id,
            prompt,
            json.dumps(details),
            now
        ))



def update_execution(
    execution_id,
    status,
    policy_number=None,
    message=None,
    error=None
):
    """Update an execution's status and final result."""

    completed_at = None

    if status in ("success", "failed"):
        completed_at = datetime.now(timezone.utc).isoformat()

    with get_connection() as connection:
        connection.execute("""
            UPDATE executions
            SET status = ?,
                policy_number = ?,
                message = ?,
                error = ?,
                completed_at = ?
            WHERE id = ?
        """, (
            status,
            policy_number,
            message,
            error,
            completed_at,
            execution_id
        ))



def get_execution(execution_id):
    """Retrieve one execution by its ID."""

    with get_connection() as connection:
        row = connection.execute("""
            SELECT * FROM executions WHERE id = ?
        """, (execution_id,)).fetchone()

        return dict(row) if row else None


def get_all_executions():
    """Retrieve execution history, newest first."""

    with get_connection() as connection:
        rows = connection.execute("""
            SELECT * FROM executions
            ORDER BY created_at DESC
        """).fetchall()

        return [dict(row) for row in rows]
