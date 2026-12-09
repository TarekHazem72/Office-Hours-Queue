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
from session_management import open_session, get_session_status
from student_queue import join_queue
from queue_display import (
    get_queue,
    get_position,
    get_estimated_wait,
    get_request_status,
    get_average_service_minutes,
    DEFAULT_SERVICE_MINUTES,
)


class QueueDisplayTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.original_path = database.DATABASE_PATH
        database.DATABASE_PATH = Path(self.tmp.name) / "test.db"
        database.initialize_database()

    def tearDown(self):
        database.DATABASE_PATH = self.original_path
        self.tmp.cleanup()

    def _set_status(self, name, status):
        conn = get_connection()
        try:
            conn.execute(
                "UPDATE queue_entries SET status = ? WHERE student_name = ?",
                (status, name),
            )
            conn.commit()
        finally:
            conn.close()

    def test_queue_is_empty_without_session(self):
        self.assertEqual(get_queue(), [])

    def test_queue_keeps_join_order_with_positions(self):
        open_session("Dr Ahmed")
        join_queue("Sara", "Recursion")
        join_queue("Omar", "Pointers")
        join_queue("Mona", "Big O")

        queue = get_queue()
        self.assertEqual([entry["student_name"] for entry in queue],
                         ["Sara", "Omar", "Mona"])
        self.assertEqual([entry["position"] for entry in queue], [1, 2, 3])
        self.assertEqual(queue[0]["topic"], "Recursion")
        self.assertTrue(all(entry["status"] == "Waiting" for entry in queue))

    def test_called_student_has_no_position(self):
        open_session("Dr Ahmed")
        join_queue("Sara", "Recursion")
        join_queue("Omar", "Pointers")
        self._set_status("Sara", "Called")

        queue = get_queue()
        self.assertIsNone(queue[0]["position"])
        self.assertEqual(queue[0]["status"], "Called")
        self.assertEqual(queue[1]["position"], 1)

    def test_request_status_for_waiting_student(self):
        open_session("Dr Ahmed")
        join_queue("Sara", "Recursion")
        join_queue("Omar", "Pointers")
        join_queue("Mona", "Big O")

        request = get_request_status("Mona")
        self.assertEqual(request["status"], "Waiting")
        self.assertEqual(request["status_label"], "Waiting")
        self.assertEqual(request["position"], 3)
        self.assertEqual(request["students_ahead"], 2)

    def test_request_status_counts_student_being_served(self):
        open_session("Dr Ahmed")
        join_queue("Sara", "Recursion")
        join_queue("Omar", "Pointers")
        self._set_status("Sara", "Called")

        request = get_request_status("Omar")
        self.assertEqual(request["position"], 1)
        self.assertEqual(request["students_ahead"], 1)

    def test_request_status_labels(self):
        open_session("Dr Ahmed")
        join_queue("Sara", "Recursion")
        self._set_status("Sara", "Done")
        self.assertEqual(get_request_status("Sara")["status_label"], "Completed")

    def test_request_status_unknown_student(self):
        open_session("Dr Ahmed")
        self.assertIsNone(get_request_status("Nobody"))

    def test_position_helper(self):
        open_session("Dr Ahmed")
        join_queue("Sara", "Recursion")
        self.assertEqual(get_position("Sara"), 1)

    def test_default_average_service_time(self):
        open_session("Dr Ahmed")
        self.assertEqual(get_average_service_minutes(), DEFAULT_SERVICE_MINUTES)

    def test_estimated_wait_uses_position_and_average(self):
        open_session("Dr Ahmed")
        join_queue("Sara", "Recursion")
        join_queue("Omar", "Pointers")
        join_queue("Mona", "Big O")

        estimate = get_estimated_wait("Mona")
        self.assertEqual(estimate["position"], 3)
        self.assertEqual(estimate["estimated_minutes"], 15)

    def test_estimated_wait_for_first_student(self):
        open_session("Dr Ahmed")
        join_queue("Sara", "Recursion")

        estimate = get_estimated_wait("Sara")
        self.assertEqual(estimate["position"], 1)
        self.assertEqual(estimate["estimated_minutes"], 5)

    def test_average_service_time_from_served_students(self):
        open_session("Dr Ahmed")
        session_id = get_session_status()["id"]

        conn = get_connection()
        try:
            for name in ("Old One", "Old Two"):
                conn.execute(
                    """
                    INSERT INTO queue_entries
                        (session_id, student_name, topic, status,
                         joined_at, called_at, done_at)
                    VALUES (?, ?, ?, 'Done',
                            datetime('now', '-30 minutes'),
                            datetime('now', '-20 minutes'),
                            datetime('now', '-10 minutes'))
                    """,
                    (session_id, name, "past question"),
                )
            conn.commit()
        finally:
            conn.close()

        self.assertAlmostEqual(get_average_service_minutes(), 10.0, places=1)

        join_queue("Sara", "Recursion")
        join_queue("Omar", "Pointers")
        estimate = get_estimated_wait("Omar")
        self.assertEqual(estimate["estimated_minutes"], 20)

    def test_estimated_wait_unknown_student(self):
        open_session("Dr Ahmed")
        self.assertIsNone(get_estimated_wait("Nobody"))


if __name__ == "__main__":
    unittest.main()
