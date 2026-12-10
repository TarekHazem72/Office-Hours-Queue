# AI use log

This is a dated record of where AI was used on the Office Hours Queue project,
and what was actually done to check each piece of output. It is written to be
read alongside the code, not instead of it.

The AI used was an assistant working through the team's own GitHub account and
repository, with the team's approval for each change. Nothing in this log is a
claim about output quality. It records what was produced and what was run
afterwards.

## 2026-12-09

### Application modules in `src/`

AI-generated: `database.py`, `session_management.py`, `student_queue.py`,
`queue_display.py`, `instructor_controls.py` and `main.py` (the console menu).

Checked by: running the unit test suite and the behaviour scenarios against
them, and by reading the conclusion of the GitHub Actions run on the commit
that carried them. At the time of writing the suite is 51 tests and the
scenarios are 12, and both pass locally and in CI.

### Unit tests in `tests/`

AI-generated: `test_session_management.py`, `test_student_queue.py`,
`test_queue_display.py`, `test_instructor_controls.py` and
`test_main_menu.py`. 51 tests in total, covering the queue rules and a scripted
walk through every option of the console menu.

Checked by: running them with `python -m unittest discover -s tests -v`
locally, and by reading the CI run's own "Ran 51 tests ... OK" line.

### Gherkin scenarios in `features/`

AI-generated: the four `.feature` files and the step definitions in
`features/steps/`. The scenarios are the ones written in `docs/week4/stories`,
turned into executable Gherkin, 12 scenarios and 46 steps.

Checked by: running `python -m behave features` locally, and by reading the CI
run's own "12 scenarios passed, 0 failed, 0 skipped" line.

### CI pipeline, coverage gate and lint

AI-generated: the workflow changes in `.github/workflows/ci.yml` (the behave
step, the coverage gate, the ruff step, Python 3.11 only), `ruff.toml` and the
`requirements-dev.txt` / `requirements.txt` split.

AI-assisted: the ruff cleanup itself. `ruff --fix` did the mechanical part
(import sorting, f-strings, a redundant cast, a missing newline) and the
remaining findings were edited by hand.

Checked by: running every stage locally in the same order as CI (ruff, syntax
check, tests under coverage, scenarios under the same coverage run, coverage
report), and by reading the conclusion of the run that GitHub Actions reported
for each push. The coverage gate was also checked to actually fail when the
bar is not met: the same report with `--fail-under=99` exits with status 2, so
the 80 percent threshold is a real failure and not a line that always passes.

### README and `.gitignore`

AI-generated.

Checked by: running the commands the README gives (the test command, the
scenario command, the coverage command) rather than assuming they work.

### Repository history

AI action, recorded because it changed the repository: on 2026-12-09 the `main`
branch had been rewound by a force push and had lost the work above. With the
team's approval, `main` was force-pushed back to the `v1.0` commit and the
result was checked through the API afterwards: main's head, the tag `v1.0` and
the release all resolve to the same commit, and the CI run on the restored head
passed.

## 2026-12-10

### Web interface and Docker files

AI-generated: `src/webapp.py`, `src/templates/index.html`, `Dockerfile`,
`docker-compose.yml`, `.dockerignore`, `tests/webapp_http_check.py`, and the
web and Docker sections of the README.

The web interface does not reimplement the queue rules. It calls the same
modules as the console menu and shows the messages they return.

Checked by: running the Flask server locally and then running the HTTP flow
suite against it, `python tests/webapp_http_check.py http://127.0.0.1:8000`.
It reports "44 checks, 0 failed", covering opening a session, joining three
students, queue order and positions, calling the next student, marking them
done, the second student moving up, the served list, closing the session and
the history.

### What was not checked

- The Docker image build was not verified. No Docker was available in the
  environment the work was done in, so `docker compose up --build` has never
  been run for this project. The Dockerfile and compose file are therefore
  unverified as build inputs.
- The HTTP flow suite was run against the Flask development server, not against
  gunicorn inside the container. The gunicorn command in the README and the
  container's `CMD` are untested.
- No member of the team has reviewed the code line by line. Pull request #2 was
  merged without an approval; that is recorded here rather than glossed over.
- Coverage is line coverage only. It says which lines ran, not whether the
  assertions are the right ones. The scenarios and the tests are what check
  behaviour.
