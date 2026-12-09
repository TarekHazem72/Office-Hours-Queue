import sqlite3

from database import get_connection
from session_management import get_active_session

# Used when the session has no completed student yet, so there is no measured
# average service time to work from.
DEFAULT_SERVICE_MINUTES = 5.0


def _entry_columns(cursor):
    """Return the column names of queue_entries."""
    rows = cursor.execute("PRAGMA table_info(queue_entries)").fetchall()
    return {row["name"] for row in rows}


def get_queue(session_id=None):
    """
    Return the active queue of a session, in the order students joined.

    Each dict holds the entry id, the student name, the topic, the status and
    the 1-based position among waiting students (None for the student who is
    currently being served): OHQ-13.
    """
    session = get_active_session() if session_id is None else None
    if session_id is None and session is None:
        return []
    if session_id is None:
        session_id = session["id"]

    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT id, student_name, topic, status, joined_at
            FROM queue_entries
            WHERE session_id = ? AND status IN ('Waiting', 'Called')
            ORDER BY joined_at, id
            """,
            (session_id,),
        )
        rows = cursor.fetchall()
    finally:
        if conn is not None:
            conn.close()

    queue = []
    position = 0
    for row in rows:
        if row["status"] == "Waiting":
            position += 1
            student_position = position
        else:
            student_position = None

        queue.append(
            {
                "entry_id": row["id"],
                "position": student_position,
                "student_name": row["student_name"],
                "topic": row["topic"],
                "status": row["status"],
                "joined_at": row["joined_at"],
            }
        )
    return queue


def get_waiting_students(session_id=None):
    """Return only the students still waiting, in queue order."""
    return [entry for entry in get_queue(session_id) if entry["status"] == "Waiting"]


def get_average_service_minutes(session_id=None):
    """
    Return the average minutes a student spends being served in this session,
    or DEFAULT_SERVICE_MINUTES when no student has been served yet: OHQ-10.
    """
    session = get_active_session() if session_id is None else None
    if session_id is None and session is None:
        return DEFAULT_SERVICE_MINUTES
    if session_id is None:
        session_id = session["id"]

    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        if "called_at" not in _entry_columns(cursor):
            return DEFAULT_SERVICE_MINUTES

        cursor.execute(
            """
            SELECT
                AVG((julianday(done_at) - julianday(called_at)) * 24 * 60)
                    AS average_minutes,
                COUNT(*) AS sample_size
            FROM queue_entries
            WHERE session_id = ?
            AND status = 'Done'
            AND called_at IS NOT NULL
            AND done_at IS NOT NULL
            AND julianday(done_at) >= julianday(called_at)
            """,
            (session_id,),
        )
        row = cursor.fetchone()
    except sqlite3.OperationalError:
        return DEFAULT_SERVICE_MINUTES
    finally:
        if conn is not None:
            conn.close()

    if row is None or row["average_minutes"] is None or row["sample_size"] == 0:
        return DEFAULT_SERVICE_MINUTES

    return float(row["average_minutes"])


def get_request_status(student_name):
    """
    Return the student's place in the current session, or None.

    The dict holds the status label (Waiting, Called, Completed or Left), the
    position, how many students are ahead, the topic and the entry id:
    OHQ-09 and OHQ-11.
    """
    if not isinstance(student_name, str) or not student_name.strip():
        return None

    student_name = " ".join(student_name.split())
    session = get_active_session()
    if session is None:
        return None

    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT id, student_name, topic, status, joined_at
            FROM queue_entries
            WHERE session_id = ? AND student_name = ?
            ORDER BY id DESC
            LIMIT 1
            """,
            (session["id"], student_name),
        )
        entry = cursor.fetchone()
    finally:
        if conn is not None:
            conn.close()

    if entry is None:
        return None

    labels = {
        "Waiting": "Waiting",
        "Called": "Called",
        "Done": "Completed",
        "Left": "Left",
    }

    position = None
    students_ahead = None
    if entry["status"] == "Waiting":
        for queued in get_queue(session["id"]):
            if queued["entry_id"] == entry["id"]:
                position = queued["position"]
                break
        if position is not None:
            students_ahead = position - 1
            if any(
                queued["status"] == "Called"
                for queued in get_queue(session["id"])
            ):
                students_ahead += 1

    return {
        "entry_id": entry["id"],
        "student_name": entry["student_name"],
        "topic": entry["topic"],
        "status": entry["status"],
        "status_label": labels.get(entry["status"], entry["status"]),
        "joined_at": entry["joined_at"],
        "position": position,
        "students_ahead": students_ahead,
    }


def get_position(student_name):
    """Return the student's 1-based queue position, or None."""
    request = get_request_status(student_name)
    if request is None:
        return None
    return request["position"]


def get_estimated_wait(student_name):
    """
    Estimate how long the student still has to wait: OHQ-10.

    The estimate is the number of students still to be served before them,
    including the student currently being served, multiplied by the average
    service time of the session.
    """
    request = get_request_status(student_name)
    if request is None or request["position"] is None:
        return None

    average_minutes = get_average_service_minutes()
    students_ahead = request["students_ahead"] or 0
    slots = students_ahead + 1
    estimated_minutes = int(round(slots * average_minutes))

    return {
        "position": request["position"],
        "students_ahead": students_ahead,
        "average_minutes": round(average_minutes, 1),
        "estimated_minutes": estimated_minutes,
    }
