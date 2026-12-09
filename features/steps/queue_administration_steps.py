from behave import given, then, when
from queue_display import get_queue, get_request_status

from instructor_controls import call_next
from session_management import open_session
from student_queue import join_queue

INSTRUCTOR = "Dr Ahmed"


@given("there are students waiting in the queue")
def step_students_waiting(context):
    success, message = open_session(INSTRUCTOR)
    assert success, message
    for name in ("Sara", "Omar"):
        success, message = join_queue(name, "Question from " + name)
        assert success, message
    context.first_student = "Sara"


@given("there are no students waiting")
def step_no_students_waiting(context):
    success, message = open_session(INSTRUCTOR)
    assert success, message


@when("the instructor selects Call Next")
def step_call_next(context):
    context.result = call_next()


@then("the first waiting student becomes Called")
def step_first_called(context):
    success, message = context.result
    assert success, message
    queue = get_queue()
    assert queue[0]["student_name"] == context.first_student, queue[0]
    assert queue[0]["status"] == "Called", queue[0]["status"]


@then("the student is notified of their status")
def step_student_sees_status(context):
    request = get_request_status(context.first_student)
    assert request is not None, "the student is not in the queue"
    assert request["status_label"] == "Called", request["status_label"]


@then("the system indicates that the queue is empty")
def step_queue_empty(context):
    success, message = context.result
    assert not success, message
    assert "queue is empty" in message, message
