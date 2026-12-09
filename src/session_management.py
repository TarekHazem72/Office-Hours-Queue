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


def count_entries_by_status(cursor, session_id):
    """Return a dict of queue status to number of entries for a session."""
    counts = {"Waiting": 0, "Called": 0, "Done": 0, "Left": 0}
    cursor.execute(
        """
        SELECT status, COUNT(*) AS total
        FROM queue_entries
        WHERE session_id = ?
        GROUP BY status
        """,
        (session_id,),
    )
    for row in cursor.fetchall():
        counts[row["status"]] = row["total"]
    return counts


def get_session_status():
    """
    Return the currently open session with live queue counts, or None.

    The returned dict is what the instructor sees when checking whether a
    session is active: OHQ-03.
    """
    session = get_active_session()
    if session is None:
        return None

    conn = None
    try:
        conn = get_connection()
        counts = count_entries_by_status(conn.cursor(), session["id"])
    finally:
        if conn is not None:
            conn.close()

    return {
        "id": session["id"],
        "instructor_name": session["instructor_name"],
        "status": session["status"],
        "created_at": session["created_at"],
        "closed_at": session["closed_at"],
        "waiting": counts["Waiting"],
        "called": counts["Called"],
        "done": counts["Done"],
        "left": counts["Left"],
        "is_open": True,
    }


def get_previous_sessions(limit=10):
    """
    Return closed sessions, newest first, with how many students joined and
    how many were served: OHQ-04.
    """
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT
                s.id,
                s.instructor_name,
                s.status,
                s.created_at,
                s.closed_at,
                (SELECT COUNT(*) FROM queue_entries q
                    WHERE q.session_id = s.id) AS total_joined,
                (SELECT COUNT(*) FROM queue_entries q
                    WHERE q.session_id = s.id AND q.status = 'Done')
                    AS total_served
            FROM sessions s
            WHERE s.status = 'Closed'
            ORDER BY s.id DESC
            LIMIT ?
            """,
            (limit,),
        )
        return [
            {
                "id": row["id"],
                "instructor_name": row["instructor_name"],
                "status": row["status"],
                "created_at": row["created_at"],
                "closed_at": row["closed_at"],
                "total_joined": row["total_joined"],
                "total_served": row["total_served"],
            }
            for row in cursor.fetchall()
        ]
    finally:
        if conn is not None:
            conn.close()


def get_open_sessions():
    """
    Return every open session with its current queue size, for students
    looking for an instructor who is available: OHQ-05.
    """
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT
                s.id,
                s.instructor_name,
                s.created_at,
                (SELECT COUNT(*) FROM queue_entries q
                    WHERE q.session_id = s.id
                    AND q.status IN ('Waiting', 'Called')) AS in_queue
            FROM sessions s
            WHERE s.status = 'Open'
            ORDER BY s.id
            """
        )
        return [
            {
                "id": row["id"],
                "instructor_name": row["instructor_name"],
                "created_at": row["created_at"],
                "in_queue": row["in_queue"],
            }
            for row in cursor.fetchall()
        ]
    finally:
        if conn is not None:
            conn.close()
