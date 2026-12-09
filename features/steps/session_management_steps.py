from behave import given, then, when

from session_management import (
    close_session,
    get_previous_sessions,
    get_session_status,
    open_session,
)
from student_queue import join_queue

INSTRUCTOR = "Dr Ahmed"


@given("the instructor is logged in")
def step_instructor_is_logged_in(context):
    # The application has no login: the menu is the instructor's console.
    context.instructor = INSTRUCTOR


@given("no session is currently active")
def step_no_session_active(context):
    assert get_session_status() is None, "a session was already open"


@given("an office-hours session is open")
def step_session_is_open(context):
    success, message = open_session(INSTRUCTOR)
    assert success, message


@given("the instructor already has an open session")
def step_instructor_has_open_session(context):
    context.instructor = INSTRUCTOR
    success, message = open_session(INSTRUCTOR)
    assert success, message


@given("there is no active session")
def step_no_active_session(context):
    assert get_session_status() is None, "a session was already open"


@when("the instructor opens an office-hours session")
def step_open_session(context):
    context.result = open_session(context.instructor)


@when("the instructor attempts to open another session")
def step_open_another_session(context):
    context.result = open_session(context.instructor)


@when("the instructor closes the session")
def step_close_session(context):
    context.result = close_session()


@when("the instructor attempts to close a session")
def step_close_session_again(context):
    context.result = close_session()


@then("the session status becomes Open")
def step_status_is_open(context):
    status = get_session_status()
    assert status is not None, "no session is open"
    assert status["status"] == "Open", status["status"]


@then("the session status becomes Closed")
def step_status_is_closed(context):
    previous = get_previous_sessions()
    assert previous, "no closed session was recorded"
    assert previous[0]["status"] == "Closed", previous[0]["status"]
    assert previous[0]["closed_at"] is not None


@then("students can join the queue")
def step_students_can_join(context):
    success, message = join_queue("Sara", "Recursion in my assignment")
    assert success, message


@then("students cannot join the queue")
def step_students_cannot_join(context):
    success, message = join_queue("Sara", "Recursion in my assignment")
    assert not success, message
    assert "no open office-hours session" in message, message


@then("the system prevents the duplicate session")
def step_duplicate_prevented(context):
    success, message = context.result
    assert not success, message
    assert "already open" in message, message


@then("the system displays an appropriate error")
def step_close_error(context):
    success, message = context.result
    assert not success, message
    assert "no open session" in message, message
