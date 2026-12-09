from behave import given, then, when
from queue_display import get_position, get_request_status

from instructor_controls import call_next, mark_done
from session_management import close_session, get_session_status, open_session
from student_queue import join_queue

INSTRUCTOR = "Dr Ahmed"
STUDENT = "Sara"
TOPIC = "Recursion in my assignment"


@given("the student is not already in the queue")
def step_not_in_queue(context):
    assert get_request_status(STUDENT) is None, "the student was already queued"


@given("an office-hours session is closed")
def step_session_closed(context):
    success, message = open_session(INSTRUCTOR)
    assert success, message
    success, message = close_session()
    assert success, message


@given("the student already has a place in an open queue")
def step_has_place(context):
    success, message = open_session(INSTRUCTOR)
    assert success, message
    success, message = join_queue(STUDENT, TOPIC)
    assert success, message
    request = get_request_status(STUDENT)
    context.entry_id = request["entry_id"]
    context.position = get_position(STUDENT)


@given("the student has completed their previous request")
def step_completed_previous(context):
    success, message = open_session(INSTRUCTOR)
    assert success, message
    success, message = join_queue(STUDENT, TOPIC)
    assert success, message
    context.entry_id = get_request_status(STUDENT)["entry_id"]
    success, message = call_next()
    assert success, message
    success, message = mark_done(context.entry_id)
    assert success, message


@given("the office-hours session is still open")
def step_session_still_open(context):
    status = get_session_status()
    assert status is not None and status["status"] == "Open"


@when("the student submits a topic and joins")
def step_join(context):
    context.result = join_queue(STUDENT, TOPIC)


@when("the student attempts to join")
def step_join_closed(context):
    context.result = join_queue(STUDENT, TOPIC)


@when("the student attempts to join again")
def step_join_again(context):
    context.result = join_queue(STUDENT, TOPIC)


@then("the student is added to the queue")
def step_added(context):
    success, message = context.result
    assert success, message


@then("the student receives a queue position")
def step_has_position(context):
    request = get_request_status(STUDENT)
    assert request is not None, "the student is not in the queue"
    assert request["position"] == 1, request["position"]
    assert request["status"] == "Waiting", request["status"]


@then("the system rejects the request")
def step_rejected(context):
    success, message = context.result
    assert not success, message
    assert "no open office-hours session" in message, message


@then("the system rejects the second entry")
def step_rejects_second(context):
    success, message = context.result
    assert not success, message
    assert "already in the queue" in message, message


@then("the original queue position is preserved")
def step_position_preserved(context):
    assert get_position(STUDENT) == context.position
    assert get_request_status(STUDENT)["entry_id"] == context.entry_id


@then("the system evaluates the request as a new entry")
def step_new_entry(context):
    success, message = context.result
    assert success, message
    request = get_request_status(STUDENT)
    assert request["status"] == "Waiting", request["status"]
    assert request["entry_id"] != context.entry_id, "the old entry was reused"
