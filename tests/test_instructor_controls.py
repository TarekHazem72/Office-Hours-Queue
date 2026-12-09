import sys
import tempfile
import unittest
from pathlib import Path

TESTS = Path(__file__).resolve().parent
SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))
sys.path.insert(0, str(TESTS))

import database
from session_management import open_session, close_session
from student_queue import join_queue
from queue_display import get_queue
from instructor_controls import call_next, mark_done, get_served_students


class InstructorControlsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.original_path = database.DATABASE_PATH
        database.DATABASE_PATH = Path(self.tmp.name) / "test.db"
        database.initialize_database()

    def tearDown(self):
        database.DATABASE_PATH = self.original_path
        self.tmp.cleanup()

    def _entry_id(self, name):
        for entry in get_queue():
            if entry["student_name"] == name:
                return entry["entry_id"]
        return None

    def test_call_next_without_session(self):
        success, message = call_next()
        self.assertFalse(success)
        self.assertIn("no open session", message)

    def test_call_next_on_empty_queue(self):
        open_session("Dr Ahmed")
        success, message = call_next()
        self.assertFalse(success)
        self.assertIn("queue is empty", message)

    def test_call_next_marks_first_waiting_student(self):
        open_session("Dr Ahmed")
        join_queue("Sara", "Recursion")
        join_queue("Omar", "Pointers")

        success, message = call_next()
        self.assertTrue(success)
        self.assertIn("Sara", message)

        queue = get_queue()
        self.assertEqual(queue[0]["student_name"], "Sara")
        self.assertEqual(queue[0]["status"], "Called")
        self.assertEqual(queue[1]["status"], "Waiting")

    def test_call_next_is_refused_while_someone_is_served(self):
        open_session("Dr Ahmed")
        join_queue("Sara", "Recursion")
        join_queue("Omar", "Pointers")
        call_next()

        success, message = call_next()
        self.assertFalse(success)
        self.assertIn("already being served", message)

    def test_mark_done_advances_the_queue(self):
        open_session("Dr Ahmed")
        join_queue("Sara", "Recursion")
        join_queue("Omar", "Pointers")
        call_next()

        success, message = mark_done(self._entry_id("Sara"))
        self.assertTrue(success)
        self.assertIn("queue has advanced", message)

        queue = get_queue()
        self.assertEqual([entry["student_name"] for entry in queue], ["Omar"])
        self.assertEqual(queue[0]["position"], 1)

        success, _ = call_next()
        self.assertTrue(success)

    def test_mark_done_unknown_entry(self):
        open_session("Dr Ahmed")
        success, message = mark_done(999)
        self.assertFalse(success)
        self.assertIn("no queue entry", message.lower())

    def test_mark_done_twice_is_refused(self):
        open_session("Dr Ahmed")
        join_queue("Sara", "Recursion")
        entry_id = self._entry_id("Sara")
        call_next()
        mark_done(entry_id)

        success, message = mark_done(entry_id)
        self.assertFalse(success)
        self.assertIn("already marked as done", message)

    def test_mark_done_without_session(self):
        success, message = mark_done(1)
        self.assertFalse(success)
        self.assertIn("no open session", message)

    def test_served_students_history(self):
        open_session("Dr Ahmed")
        join_queue("Sara", "Recursion")
        join_queue("Omar", "Pointers")
        call_next()
        mark_done(self._entry_id("Sara"))
        call_next()
        mark_done(self._entry_id("Omar"))

        served = get_served_students()
        self.assertEqual([student["student_name"] for student in served],
                         ["Sara", "Omar"])
        self.assertEqual(served[0]["topic"], "Recursion")
        self.assertIsNotNone(served[0]["called_at"])
        self.assertIsNotNone(served[0]["done_at"])

    def test_served_students_empty(self):
        open_session("Dr Ahmed")
        self.assertEqual(get_served_students(), [])

    def test_served_students_of_most_recent_closed_session(self):
        open_session("Dr Ahmed")
        join_queue("Sara", "Recursion")
        call_next()
        mark_done(self._entry_id("Sara"))
        close_session()

        served = get_served_students()
        self.assertEqual(len(served), 1)
        self.assertEqual(served[0]["student_name"], "Sara")


if __name__ == "__main__":
    unittest.main()
