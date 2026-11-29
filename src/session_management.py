import sqlite3

from database import get_connection


def open_session(instructor_name):
    """Open a session for an instructor if none is currently open."""
    if not isinstance(instructor_name, str) or not instructor_name.strip():
        return False, "Instructor name cannot be empty."

    instructor_name = instructor_name.strip()
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id FROM sessions WHERE status = ? LIMIT 1",
            ("Open",),
        )
        if cursor.fetchone() is not None:
            return False, "An office-hours session is already open."

        cursor.execute(
            "INSERT INTO sessions (instructor_name, status) VALUES (?, ?)",
            (instructor_name, "Open"),
        )
        conn.commit()
        return True, "Office-hours session opened successfully."
    finally:
        if conn is not None:
            conn.close()


def close_session():
    """Close the currently open session, if one exists."""
    session = get_active_session()
    if session is None:
        return False, "There is no open session to close."

    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE sessions
            SET status = ?, closed_at = CURRENT_TIMESTAMP
            WHERE id = ? AND status = ?
            """,
            ("Closed", session["id"], "Open"),
        )
        if cursor.rowcount == 0:
            return False, "There is no open session to close."

        conn.commit()
        return True, "Office-hours session closed successfully."
    finally:
        if conn is not None:
            conn.close()


def get_active_session():
    """Return the open session as a sqlite3.Row, or None."""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT id, instructor_name, status, created_at, closed_at
            FROM sessions
            WHERE status = ?
            ORDER BY id DESC
            LIMIT 1
            """,
            ("Open",),
        )
        return cursor.fetchone()
    finally:
        if conn is not None:
            conn.close()
