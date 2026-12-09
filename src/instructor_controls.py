
from database import get_connection
from session_management import get_active_session


def _entry_columns(cursor):
    """Return the column names of queue_entries."""
    rows = cursor.execute("PRAGMA table_info(queue_entries)").fetchall()
    return {row["name"] for row in rows}


def call_next():
    """
    Move the first waiting student to Called: OHQ-14.

    Only one student is served at a time, so the call is refused while someone
    else is still marked as called.
    """
    session = get_active_session()
    if session is None:
        return False, "There is no open session. Open a session before calling students."

    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        columns = _entry_columns(cursor)

        cursor.execute(
            """
            SELECT id, student_name
            FROM queue_entries
            WHERE session_id = ? AND status = 'Called'
            ORDER BY id
            LIMIT 1
            """,
            (session["id"],),
        )
        already_called = cursor.fetchone()
        if already_called is not None:
            return False, (
                "{0} is already being served. Mark them as done first.".format(
                    already_called["student_name"]
                )
            )

        cursor.execute(
            """
            SELECT id, student_name, topic
            FROM queue_entries
            WHERE session_id = ? AND status = 'Waiting'
            ORDER BY joined_at, id
            LIMIT 1
            """,
            (session["id"],),
        )
        next_student = cursor.fetchone()
        if next_student is None:
            return False, "The queue is empty. There are no students waiting."

        if "called_at" in columns:
            cursor.execute(
                """
                UPDATE queue_entries
                SET status = 'Called', called_at = CURRENT_TIMESTAMP
                WHERE id = ?
                """,
                (next_student["id"],),
            )
        else:
            cursor.execute(
                "UPDATE queue_entries SET status = 'Called' WHERE id = ?",
                (next_student["id"],),
            )
        conn.commit()

        return True, (
            "Now serving {0} (entry {1}). Topic: {2}".format(
                next_student["student_name"],
                next_student["id"],
                next_student["topic"],
            )
        )
    finally:
        if conn is not None:
            conn.close()


def mark_done(entry_id):
    """
    Mark a student as done so the queue advances: OHQ-15.

    The entry has to belong to the open session and still be in the queue.
    """
    session = get_active_session()
    if session is None:
        return False, "There is no open session."

    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        columns = _entry_columns(cursor)

        cursor.execute(
            """
            SELECT id, student_name, status
            FROM queue_entries
            WHERE id = ? AND session_id = ?
            """,
            (entry_id, session["id"]),
        )
        entry = cursor.fetchone()
        if entry is None:
            return False, (
                "There is no queue entry {0} in the current session.".format(
                    entry_id
                )
            )

        if entry["status"] == "Done":
            return False, "{0} is already marked as done.".format(entry["student_name"])

        if entry["status"] == "Left":
            return False, "{0} has left the queue.".format(entry["student_name"])

        if "done_at" in columns and "called_at" in columns:
            cursor.execute(
                """
                UPDATE queue_entries
                SET status = 'Done',
                    done_at = CURRENT_TIMESTAMP,
                    called_at = COALESCE(called_at, CURRENT_TIMESTAMP)
                WHERE id = ?
                """,
                (entry["id"],),
            )
        elif "done_at" in columns:
            cursor.execute(
                """
                UPDATE queue_entries
                SET status = 'Done', done_at = CURRENT_TIMESTAMP
                WHERE id = ?
                """,
                (entry["id"],),
            )
        else:
            cursor.execute(
                "UPDATE queue_entries SET status = 'Done' WHERE id = ?",
                (entry["id"],),
            )
        conn.commit()

        return True, (
            "{0} marked as done. The queue has advanced.".format(
                entry["student_name"]
            )
        )
    finally:
        if conn is not None:
            conn.close()


def get_served_students(session_id=None):
    """
    Return the students served during a session: OHQ-16.

    Without a session id this uses the open session, or the most recent
    session when nothing is open.
    """
    if session_id is None:
        session = get_active_session()
        if session is not None:
            session_id = session["id"]
        else:
            session_id = _most_recent_session_id()
        if session_id is None:
            return []

    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        columns = _entry_columns(cursor)

        if "done_at" in columns and "called_at" in columns:
            cursor.execute(
                """
                SELECT id, student_name, topic, joined_at, called_at, done_at
                FROM queue_entries
                WHERE session_id = ? AND status = 'Done'
                ORDER BY done_at, id
                """,
                (session_id,),
            )
        else:
            cursor.execute(
                """
                SELECT id, student_name, topic, joined_at,
                       NULL AS called_at, NULL AS done_at
                FROM queue_entries
                WHERE session_id = ? AND status = 'Done'
                ORDER BY id
                """,
                (session_id,),
            )

        return [
            {
                "entry_id": row["id"],
                "student_name": row["student_name"],
                "topic": row["topic"],
                "joined_at": row["joined_at"],
                "called_at": row["called_at"],
                "done_at": row["done_at"],
            }
            for row in cursor.fetchall()
        ]
    finally:
        if conn is not None:
            conn.close()


def _most_recent_session_id():
    """Return the id of the newest session, or None."""
    conn = None
    try:
        conn = get_connection()
        row = conn.execute(
            "SELECT id FROM sessions ORDER BY id DESC LIMIT 1"
        ).fetchone()
        return row["id"] if row is not None else None
    finally:
        if conn is not None:
            conn.close()
