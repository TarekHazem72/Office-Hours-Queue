import sqlite3

from database import get_connection
from session_management import get_active_session

# A topic is a short description of what the student needs help with.
MIN_TOPIC_LENGTH = 3
MAX_TOPIC_LENGTH = 200

ACTIVE_STATUSES = ("Waiting", "Called")


def _normalise(value):
    """Collapse whitespace in a name or topic."""
    if not isinstance(value, str):
        return ""
    return " ".join(value.split())


def join_queue(student_name, topic):
    """
    Add a student to the queue of the open session: OHQ-06 and OHQ-14.

    A student can only hold one active entry per session, so joining twice is
    rejected and the original place is kept: OHQ-07 and OHQ-15.
    """
    student_name = _normalise(student_name)
    topic = _normalise(topic)

    if not student_name:
        return False, "Student name cannot be empty."

    if not topic:
        return False, (
            "Please describe your topic so the instructor knows what you "
            "need help with."
        )

    if len(topic) < MIN_TOPIC_LENGTH:
        return False, (
            "Please describe your topic in at least "
            "{0} characters.".format(MIN_TOPIC_LENGTH)
        )

    if len(topic) > MAX_TOPIC_LENGTH:
        return False, (
            "Keep the topic under {0} characters.".format(MAX_TOPIC_LENGTH)
        )

    session = get_active_session()
    if session is None:
        return False, "There is no open office-hours session to join."

    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT id, status
            FROM queue_entries
            WHERE session_id = ? AND student_name = ?
            AND status IN ('Waiting', 'Called')
            """,
            (session["id"], student_name),
        )
        existing = cursor.fetchone()
        if existing is not None:
            return False, (
                "{0} is already in the queue for this session. "
                "The existing place is kept.".format(student_name)
            )

        try:
            cursor.execute(
                """
                INSERT INTO queue_entries (session_id, student_name, topic, status)
                VALUES (?, ?, ?, ?)
                """,
                (session["id"], student_name, topic, "Waiting"),
            )
        except sqlite3.IntegrityError:
            # The unique index is the final guard against a duplicate entry.
            return False, (
                "{0} is already in the queue for this session.".format(
                    student_name
                )
            )

        conn.commit()
        entry_id = cursor.lastrowid

        cursor.execute(
            """
            SELECT COUNT(*) FROM queue_entries
            WHERE session_id = ? AND status = 'Waiting' AND id < ?
            """,
            (session["id"], entry_id),
        )
        position = cursor.fetchone()[0] + 1

        return True, (
            "Added to the queue at position {0} (entry {1}).".format(
                position, entry_id
            )
        )
    finally:
        if conn is not None:
            conn.close()


def leave_queue(student_name):
    """
    Remove a student from the queue before they are called: OHQ-08 and OHQ-16.

    A student who has already been called is not removed here; the instructor
    has to deal with that case.
    """
    student_name = _normalise(student_name)
    if not student_name:
        return False, "Student name cannot be empty."

    session = get_active_session()
    if session is None:
        return False, "There is no open office-hours session."

    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT id, status
            FROM queue_entries
            WHERE session_id = ? AND student_name = ?
            AND status IN ('Waiting', 'Called')
            ORDER BY id DESC
            LIMIT 1
            """,
            (session["id"], student_name),
        )
        entry = cursor.fetchone()
        if entry is None:
            return False, "{0} is not in the queue.".format(student_name)

        if entry["status"] == "Called":
            return False, (
                "{0} has already been called, so the place cannot be left "
                "from here. Please speak to the instructor.".format(student_name)
            )

        cursor.execute(
            """
            UPDATE queue_entries
            SET status = 'Left'
            WHERE id = ? AND status = 'Waiting'
            """,
            (entry["id"],),
        )
        if cursor.rowcount == 0:
            return False, "{0} is not in the queue.".format(student_name)

        conn.commit()
        return True, "{0} left the queue.".format(student_name)
    finally:
        if conn is not None:
            conn.close()


def get_active_entry(student_name):
    """
    Return the student's active queue entry for the open session, or None.
    """
    student_name = _normalise(student_name)
    if not student_name:
        return None

    session = get_active_session()
    if session is None:
        return None

    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT id, session_id, student_name, topic, status, joined_at
            FROM queue_entries
            WHERE session_id = ? AND student_name = ?
            AND status IN ('Waiting', 'Called')
            ORDER BY id DESC
            LIMIT 1
            """,
            (session["id"], student_name),
        )
        return cursor.fetchone()
    finally:
        if conn is not None:
            conn.close()