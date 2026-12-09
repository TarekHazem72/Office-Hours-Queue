import sys
import tempfile
import unittest
from pathlib import Path

TESTS = Path(__file__).resolve().parent
SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))
sys.path.insert(0, str(TESTS))

import database
from database import get_connection
from session_management import (
    open_session,
    close_session,
    get_session_status,
    get_previous_sessions,
    get_open_sessions,
)


class SessionManagementTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.original_path = database.DATABASE_PATH
        database.DATABASE_PATH = Path(self.tmp.name) / "test.db"
        database.initialize_database()

    def tearDown(self):
        database.DATABASE_PATH = self.original_path
        self.tmp.cleanup()

    def _add_student(self, session_id, name, status):
        conn = get_connection()
        try:
            conn.execute(
                """
                INSERT INTO queue_entries (session_id, student_name, topic, status)
                VALUES (?, ?, ?, ?)
                """,
                (session_id, name, "help with loops", status),
            )
            conn.commit()
        finally:
            conn.close()

    def test_open_session_success(self):
        success, message = open_session("Dr Ahmed")
        self.assertTrue(success)
        self.assertIn("opened", message)

    def test_open_session_requires_name(self):
        success, message = open_session("   ")
        self.assertFalse(success)
        self.assertIn("cannot be empty", message)

    def test_second_open_session_is_rejected(self):
        open_session("Dr Ahmed")
        success, message = open_session("Dr Mostafa")
        self.assertFalse(success)
        self.assertIn("already open", message)

    def test_close_session_without_open_session(self):
        success, message = close_session()
        self.assertFalse(success)
        self.assertIn("no open session", message)

    def test_close_session_marks_it_closed(self):
        open_session("Dr Ahmed")
        success, _ = close_session()
        self.assertTrue(success)
        self.assertIsNone(get_session_status())

    def test_session_status_reports_counts(self):
        open_session("Dr Ahmed")
        session_id = get_session_status()["id"]
        self._add_student(session_id, "Sara", "Waiting")
        self._add_student(session_id, "Omar", "Called")
        self._add_student(session_id, "Mona", "Done")

        status = get_session_status()
        self.assertEqual(status["instructor_name"], "Dr Ahmed")
        self.assertEqual(status["status"], "Open")
        self.assertEqual(status["waiting"], 1)
        self.assertEqual(status["called"], 1)
        self.assertEqual(status["done"], 1)
        self.assertTrue(status["is_open"])

    def test_previous_sessions_list_closed_sessions(self):
        open_session("Dr Ahmed")
        session_id = get_session_status()["id"]
        self._add_student(session_id, "Sara", "Done")
        close_session()

        previous = get_previous_sessions()
        self.assertEqual(len(previous), 1)
        self.assertEqual(previous[0]["id"], session_id)
        self.assertEqual(previous[0]["status"], "Closed")
        self.assertIsNotNone(previous[0]["closed_at"])
        self.assertEqual(previous[0]["total_joined"], 1)
        self.assertEqual(previous[0]["total_served"], 1)

    def test_open_session_is_not_in_previous_sessions(self):
        open_session("Dr Ahmed")
        self.assertEqual(get_previous_sessions(), [])

    def test_open_sessions_lists_queue_size(self):
        open_session("Dr Ahmed")
        session_id = get_session_status()["id"]
        self._add_student(session_id, "Sara", "Waiting")

        sessions = get_open_sessions()
        self.assertEqual(len(sessions), 1)
        self.assertEqual(sessions[0]["instructor_name"], "Dr Ahmed")
        self.assertEqual(sessions[0]["in_queue"], 1)


if __name__ == "__main__":
    unittest.main()
