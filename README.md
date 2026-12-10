# Office Hours Queue

A command line queue for university office hours. A student joins an
instructor's open session with a short description of what they need help
with, and the instructor works through the queue in order. Everything is kept
in a local SQLite database.

## Epics and stories

The work is planned as four epics, 16 stories and 40 points. The story list and
estimates are in `docs/week4/estimation`, and the sprint split is in
`docs/week4/forecast`.

| Epic | Stories | Points | What it covers |
| --- | --- | --- | --- |
| Session Management | OHQ-01 to OHQ-04 | 10 | Open a session, close it, view the current session status, view previous sessions |
| Queue Registration | OHQ-05 to OHQ-08 | 10 | See open sessions, join a queue with a topic, block duplicate entries, leave before being called |
| Queue Monitoring | OHQ-09 to OHQ-12 | 10 | Current queue position, estimated waiting time, request status, position updating as students are served |
| Queue Administration | OHQ-13 to OHQ-16 | 10 | Ordered list of waiting students with topics, call the next student, mark a student done, students served during a session |

Acceptance scenarios for the session and queue stories are in
`docs/week4/stories`, the product vision is in `docs/project/Vision`, and the
project's definition of done is in `docs/project/definition of done`.

## Running the web interface (Docker)

    docker compose up --build

Then open http://localhost:8000. Stop it with Ctrl+C, or `docker compose down`.
The queue is kept in a Docker volume (`ohq-data`), so it survives a restart.
`docker compose down -v` throws the queue away as well.

## Running the web interface without Docker

    pip install -r requirements.txt
    python src/webapp.py

Then open http://localhost:8000. The same server the image runs is
`gunicorn --chdir src --bind 0.0.0.0:8000 webapp:app`.

The page covers both sides. Instructor: open a session, close it, see the
session status and the counts, the waiting list in order with each student's
topic, call the next student, mark someone done, see who was served this
session, and see previous sessions. Student: see the open sessions, join with a
topic, check your position and estimated wait, and leave before you are called.

The web interface does not reimplement the queue rules. It calls the same
modules as the console menu (`session_management`, `student_queue`,
`instructor_controls`, `queue_display`) and shows the messages they return, so
both front ends behave the same way.

## Running the console menu

Python 3.11 or newer. The console app uses the standard library only, so there
is nothing to install. If `python` is not on your PATH, use `python3`.

    cd src
    python main.py

The menu covers both sides: instructor options (sessions, calling the next
student, marking students done, session history) and student options (joining,
leaving, checking your position and waiting time).

The first run creates `src/office_hours.db`. That file is ignored by git. The
web interface uses the same database, unless `OHQ_DATABASE_PATH` points
somewhere else (the Docker image points it at `/app/data/office_hours.db`).

## Tests

From the repository root:

    python -m unittest discover -s tests -v

That runs 51 tests. `src` comes first on the import path, so the tests exercise
the application modules. `queue_display.py` now lives in `src`, next to the
modules it belongs with. The copy in `tests/` is left over from before the move
and is no longer imported.

## Behaviour scenarios

The scenarios in `docs/week4/stories` are written as Gherkin feature files in
`features/`, with step definitions in `features/steps/` that call the same
application functions as the tests:

    python -m behave features

That runs 12 scenarios.

## CI

`.github/workflows/ci.yml` runs on every push and pull request:

1. installs `requirements-dev.txt` (behave, coverage and ruff) if it exists
2. runs `python -m compileall -q src` to catch syntax errors
3. runs the unit tests under coverage
4. runs the behaviour scenarios under the same coverage run
5. fails the build if total coverage of the application modules is under 80%

The pipeline runs on Python 3.11. Coverage is measured over every module in
`src`. Test files themselves are not counted, so the number reflects the
application code only.

## Repository layout

    .github/workflows/ci.yml    CI pipeline
    docs/project/               vision and definition of done
    docs/week4/                 estimation, forecast and story scenarios
    src/database.py             SQLite connection and table setup
    src/session_management.py   opening, closing, status and history of sessions
    src/student_queue.py        joining and leaving a queue
    src/queue_display.py        queue order, position and waiting time
    src/instructor_controls.py  call next, mark done, students served
    src/main.py                 the command line menu
    src/webapp.py               the web interface (Flask, over the same modules)
    src/templates/index.html    the one page the web interface renders
    Dockerfile                  image for the web interface
    docker-compose.yml          one service, port 8000, named volume for the queue
    requirements.txt            Flask and gunicorn (web interface only)
    requirements-dev.txt        behave, coverage and ruff (tests and CI)
    features/                   Gherkin scenarios and step definitions
    tests/                      unit tests

