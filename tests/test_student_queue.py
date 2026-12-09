import sys
import tempfile
import unittest
from pathlib import Path

TESTS = Path(__file__).resolve().parent
SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))
sys.path.append(str(TESTS))

from queue_display import get_request_status

import database
from session_management import open_session
from student_queue import get_active_entry, join_queue, leave_queue


class StudentQueueTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.original_path = database.DATABASE_PATH
        database.DATABASE_PATH = Path(self.tmp.name) / "test.db"
        database.initialize_database()

    def tearDown(self):
        database.DATABASE_PATH = self.original_path
        self.tmp.cleanup()

    def test_join_queue_success(self):
        open_session("Dr Ahmed")
        success, message = join_queue("Sara", "Recursion in my assignment")
        self.assertTrue(success)
        self.assertIn("position 1", message)

    def test_join_without_open_session(self):
        success, message = join_queue("Sara", "Recursion")
        self.assertFalse(success)
        self.assertIn("no open office-hours session", message)

    def test_join_requires_name(self):
        open_session("Dr Ahmed")
        success, message = join_queue("  ", "Recursion")
        self.assertFalse(success)
        self.assertIn("cannot be empty", message)

    def test_join_requires_topic(self):
        open_session("Dr Ahmed")
        success, message = join_queue("Sara", "   ")
        self.assertFalse(success)
        self.assertIn("describe your topic", message)

    def test_join_rejects_very_short_topic(self):
        open_session("Dr Ahmed")
        success, message = join_queue("Sara", "hi")
        self.assertFalse(success)
        self.assertIn("at least", message)

    def test_join_rejects_very_long_topic(self):
        open_session("Dr Ahmed")
        success, message = join_queue("Sara", "x" * 201)
        self.assertFalse(success)
        self.assertIn("under 200", message)

    def test_duplicate_join_keeps_original_position(self):
        open_session("Dr Ahmed")
        join_queue("Sara", "Recursion")
        join_queue("Omar", "Pointers")
        success, message = join_queue("Sara", "Something else")
        self.assertFalse(success)
        self.assertIn("already in the queue", message)

        request = get_request_status("Sara")
        self.assertEqual(request["position"], 1)
        self.assertEqual(request["topic"], "Recursion")

    def test_student_can_rejoin_after_being_served(self):
        open_session("Dr Ahmed")
        join_queue("Sara", "Recursion")

        conn = database.get_connection()
        try:
            conn.execute(
                "UPDATE queue_entries SET status = 'Done' WHERE student_name = ?",
                ("Sara",),
            )
            conn.commit()
        finally:
            conn.close()

        success, message = join_queue("Sara", "A different question")
        self.assertTrue(success)
        self.assertIn("position 1", message)

    def test_leave_queue(self):
        open_session("Dr Ahmed")
        join_queue("Sara", "Recursion")
        success, message = leave_queue("Sara")
        self.assertTrue(success)
        self.assertIn("left the queue", message)
        self.assertIsNone(get_request_status("Sara")["position"])

    def test_leave_when_not_in_queue(self):
        open_session("Dr Ahmed")
        success, message = leave_queue("Nobody")
        self.assertFalse(success)
        self.assertIn("not in the queue", message)

    def test_leave_after_being_called_is_refused(self):
        open_session("Dr Ahmed")
        join_queue("Sara", "Recursion")

        conn = database.get_connection()
        try:
            conn.execute(
                "UPDATE queue_entries SET status = 'Called' WHERE student_name = ?",
                ("Sara",),
            )
            conn.commit()
        finally:
            conn.close()

        success, message = leave_queue("Sara")
        self.assertFalse(success)
        self.assertIn("already been called", message)

    def test_leave_without_open_session(self):
        success, message = leave_queue("Sara")
        self.assertFalse(success)
        self.assertIn("no open office-hours session", message)

    def test_get_active_entry_returns_the_queued_student(self):
        open_session("Dr Ahmed")
        join_queue("Sara", "Recursion")

        entry = get_active_entry("Sara")
        self.assertIsNotNone(entry)
        self.assertEqual(entry["student_name"], "Sara")
        self.assertEqual(entry["status"], "Waiting")

    def test_get_active_entry_returns_none_when_not_queued(self):
        open_session("Dr Ahmed")
        self.assertIsNone(get_active_entry("Nobody"))
        self.assertIsNone(get_active_entry(""))


if __name__ == "__main__":
    unittest.main()
