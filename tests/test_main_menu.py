import io
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

TESTS = Path(__file__).resolve().parent
SRC = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC))
sys.path.append(str(TESTS))

import database
import main as app


class MainMenuTests(unittest.TestCase):
    """Drive the command line menu the way a user would."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.original_path = database.DATABASE_PATH
        database.DATABASE_PATH = Path(self.tmp.name) / "test.db"

    def tearDown(self):
        database.DATABASE_PATH = self.original_path
        self.tmp.cleanup()

    def run_menu(self, answers):
        output = io.StringIO()
        with mock.patch("builtins.input", side_effect=answers), \
                redirect_stdout(output):
            app.main()
        return output.getvalue()

    def test_full_instructor_and_student_round_trip(self):
        output = self.run_menu([
            "1", "Dr Ahmed",            # open a session
            "3",                        # current session status
            "5",                        # open sessions
            "6", "Sara", "Recursion",   # join the queue
            "7",                        # view the queue
            "11", "Sara",               # check my position
            "8",                        # call next
            "9", "1",                   # mark entry 1 as done
            "10",                       # students served
            "12", "Nobody",             # leave the queue
            "2",                        # close the session
            "4",                        # previous sessions
            "13",                       # exit
        ])

        self.assertIn("Office-hours session opened successfully.", output)
        self.assertIn("CURRENT SESSION", output)
        self.assertIn("OPEN SESSIONS", output)
        self.assertIn("Added to the queue at position 1", output)
        self.assertIn("CURRENT QUEUE", output)
        self.assertIn("Estimated waiting time: about 5 minutes", output)
        self.assertIn("Now serving Sara", output)
        self.assertIn("Sara marked as done", output)
        self.assertIn("STUDENTS SERVED", output)
        self.assertIn("Total served: 1", output)
        self.assertIn("Nobody is not in the queue.", output)
        self.assertIn("PREVIOUS SESSIONS", output)
        self.assertIn("Thank you for using the Office Hours Queue System.", output)

    def test_invalid_choice_is_reported(self):
        output = self.run_menu(["99", "13"])
        self.assertIn("Invalid option", output)

    def test_empty_answers_are_rejected(self):
        output = self.run_menu([
            "1", "",        # empty instructor name
            "6", "", "",    # empty name and topic
            "9", "abc",     # non numeric entry id
            "11", "",       # empty name
            "12", "",       # empty name
            "13",
        ])
        self.assertIn("Instructor name cannot be empty.", output)
        self.assertIn("Both name and topic are required.", output)
        self.assertIn("Please enter a valid entry ID.", output)
        self.assertIn("Student name cannot be empty.", output)

    def test_empty_state_messages(self):
        output = self.run_menu([
            "3",    # status with nothing open
            "4",    # previous sessions with nothing closed
            "5",    # open sessions with nothing open
            "7",    # queue with nothing in it
            "10",   # served students with nothing served
            "11", "Sara",   # student not in a queue
            "13",
        ])
        self.assertIn("No office-hours session is currently open.", output)
        self.assertIn("There are no previous office-hours sessions.", output)
        self.assertIn("No office-hours session is open right now.", output)
        self.assertIn("The queue is currently empty.", output)
        self.assertIn("No students have been served in this session yet.", output)
        self.assertIn("You are not in the queue for the current session.", output)


if __name__ == "__main__":
    unittest.main()
