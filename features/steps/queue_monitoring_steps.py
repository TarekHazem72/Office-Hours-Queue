from behave import given, then, when

from queue_display import get_average_service_minutes, get_estimated_wait
from session_management import open_session
from student_queue import join_queue

INSTRUCTOR = "Dr Ahmed"
STUDENTS = ["Sara", "Omar", "Mona"]


@given("the student's queue position is {position:d}")
def step_position_is(context, position):
    success, message = open_session(INSTRUCTOR)
    assert success, message
    for name in STUDENTS[:position]:
        success, message = join_queue(name, "Question from " + name)
        assert success, message
    context.student = STUDENTS[position - 1]


@given("the average service time is {minutes:d} minutes")
def step_average_service_time(context, minutes):
    # Nobody has been served yet, so the session falls back to its default.
    average = get_average_service_minutes()
    assert average == float(minutes), average


@when("the system calculates the estimated waiting time")
def step_calculate_estimate(context):
    context.estimate = get_estimated_wait(context.student)


@then("the estimated waiting time is {minutes:d} minutes")
def step_estimate_is(context, minutes):
    assert context.estimate is not None, "no estimate was produced"
    assert context.estimate["estimated_minutes"] == minutes, context.estimate
