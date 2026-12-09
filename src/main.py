
from database import initialize_database

# Import functions written by the other team members.
from session_management import (
    open_session,
    close_session,
    get_session_status,
    get_previous_sessions,
    get_open_sessions,
)
from student_queue import join_queue, leave_queue
from queue_display import (
    get_queue,
    get_position,
    get_estimated_wait,
    get_request_status,
)
from instructor_controls import call_next, mark_done, get_served_students


def display_menu():
    print("\n" + "=" * 35)
    print("       OFFICE HOURS QUEUE")
    print("=" * 35)
    print("1. Open office-hours session")
    print("2. Close office-hours session")
    print("3. View current session status")
    print("4. View previous office-hours sessions")
    print("5. View open office-hours sessions")
    print("6. Join queue")
    print("7. View queue")
    print("8. Call next student")
    print("9. Mark student as done")
    print("10. View students served this session")
    print("11. Check my queue position and status")
    print("12. Leave queue")
    print("13. Exit")
    print("=" * 35)


def open_session_menu():
    instructor = input("Enter instructor name: ").strip()

    if not instructor:
        print("Instructor name cannot be empty.")
        return

    success, message = open_session(instructor)
    print(message)


def close_session_menu():
    success, message = close_session()
    print(message)


def session_status_menu():
    status = get_session_status()

    if status is None:
        print("No office-hours session is currently open.")
        return

    print("\nCURRENT SESSION")
    print("-" * 50)
    print(f"Session ID:  {status['id']}")
    print(f"Instructor:  {status['instructor_name']}")
    print(f"Status:      {status['status']}")
    print(f"Opened at:   {status['created_at']}")
    print(f"Waiting:     {status['waiting']}")
    print(f"Being served:{status['called']}")
    print(f"Served:      {status['done']}")
    print(f"Left queue:  {status['left']}")
    print("-" * 50)


def previous_sessions_menu():
    sessions = get_previous_sessions()

    if not sessions:
        print("There are no previous office-hours sessions.")
        return

    print("\nPREVIOUS SESSIONS")
    print("-" * 70)

    for session in sessions:
        print(
            f"Session {session['id']} | "
            f"Instructor: {session['instructor_name']} | "
            f"Opened: {session['created_at']} | "
            f"Closed: {session['closed_at']} | "
            f"Joined: {session['total_joined']} | "
            f"Served: {session['total_served']}"
        )

    print("-" * 70)


def open_sessions_menu():
    sessions = get_open_sessions()

    if not sessions:
        print("No office-hours session is open right now.")
        return

    print("\nOPEN SESSIONS")
    print("-" * 60)

    for session in sessions:
        print(
            f"Session {session['id']} | "
            f"Instructor: {session['instructor_name']} | "
            f"Opened: {session['created_at']} | "
            f"Students in queue: {session['in_queue']}"
        )

    print("-" * 60)


def join_queue_menu():
    student = input("Enter student name: ").strip()
    topic = input("Enter your question/topic: ").strip()

    if not student or not topic:
        print("Both name and topic are required.")
        return

    success, message = join_queue(student, topic)
    print(message)


def view_queue_menu():
    queue = get_queue()

    if not queue:
        print("The queue is currently empty.")
        return

    print("\nCURRENT QUEUE")
    print("-" * 50)

    for student in queue:
        if student["position"] is None:
            position = "-"
        else:
            position = student["position"]

        print(
            f"Position: {position} | "
            f"Entry: {student['entry_id']} | "
            f"Name: {student['student_name']} | "
            f"Topic: {student['topic']} | "
            f"Status: {student['status']}"
        )

    print("-" * 50)


def call_next_menu():
    success, message = call_next()
    print(message)


def mark_done_menu():
    entry_id = input("Enter the queue entry ID: ").strip()

    if not entry_id.isdigit():
        print("Please enter a valid entry ID.")
        return

    success, message = mark_done(int(entry_id))
    print(message)


def served_students_menu():
    served = get_served_students()

    if not served:
        print("No students have been served in this session yet.")
        return

    print("\nSTUDENTS SERVED")
    print("-" * 60)

    for index, student in enumerate(served, start=1):
        print(
            f"{index}. {student['student_name']} | "
            f"Topic: {student['topic']} | "
            f"Joined: {student['joined_at']} | "
            f"Called: {student['called_at']} | "
            f"Done: {student['done_at']}"
        )

    print("-" * 60)
    print(f"Total served: {len(served)}")


def my_status_menu():
    student = input("Enter your name: ").strip()

    if not student:
        print("Student name cannot be empty.")
        return

    request = get_request_status(student)

    if request is None:
        print("You are not in the queue for the current session.")
        return

    print("\nYOUR REQUEST")
    print("-" * 50)
    print(f"Name:    {request['student_name']}")
    print(f"Topic:   {request['topic']}")
    print(f"Status:  {request['status_label']}")
    print(f"Entry:   {request['entry_id']}")
    print(f"Joined:  {request['joined_at']}")

    if request["position"] is not None:
        print(f"Position: {request['position']}")
        print(f"Students ahead of you: {request['students_ahead']}")

        estimate = get_estimated_wait(student)
        if estimate is not None:
            print(
                f"Estimated waiting time: about "
                f"{estimate['estimated_minutes']} minutes "
                f"(average service time "
                f"{estimate['average_minutes']} minutes)"
            )

    print("-" * 50)


def leave_queue_menu():
    student = input("Enter your name: ").strip()

    if not student:
        print("Student name cannot be empty.")
        return

    success, message = leave_queue(student)
    print(message)


def main():
    # Create database tables before starting the application.
    initialize_database()

    print("\nWelcome to the Office Hours Queue System!")

    while True:
        display_menu()

        choice = input("Select an option (1-13): ").strip()

        if choice == "1":
            open_session_menu()

        elif choice == "2":
            close_session_menu()

        elif choice == "3":
            session_status_menu()

        elif choice == "4":
            previous_sessions_menu()

        elif choice == "5":
            open_sessions_menu()

        elif choice == "6":
            join_queue_menu()

        elif choice == "7":
            view_queue_menu()

        elif choice == "8":
            call_next_menu()

        elif choice == "9":
            mark_done_menu()

        elif choice == "10":
            served_students_menu()

        elif choice == "11":
            my_status_menu()

        elif choice == "12":
            leave_queue_menu()

        elif choice == "13":
            print("Thank you for using the Office Hours Queue System.")
            break

        else:
            print("Invalid option. Please select a number between 1 and 13.")


if __name__ == "__main__":
    main()
