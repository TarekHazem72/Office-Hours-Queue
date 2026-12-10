"""
Web interface for the Office Hours Queue.

This file is a thin layer over the same modules the console menu uses:
session_management, student_queue, instructor_controls and queue_display.
The rules (who may join, when a session can close, what the waiting time is)
live in those modules. This layer only renders them and shows the messages
they return, so the web page and the console menu behave the same way.
"""

import os
from pathlib import Path

from flask import Flask, flash, redirect, render_template, request, url_for

import database
from instructor_controls import call_next, get_served_students, mark_done
from queue_display import (
    get_average_service_minutes,
    get_estimated_wait,
    get_queue,
    get_request_status,
)
from session_management import (
    close_session,
    get_open_sessions,
    get_previous_sessions,
    get_session_status,
    open_session,
)
from student_queue import join_queue, leave_queue


def _flash_result(result):
    """Show the (success, message) pair a module returned."""
    ok, message = result
    flash(message, "ok" if ok else "error")


def create_app():
    app = Flask(__name__)
    app.secret_key = os.environ.get("OHQ_SECRET_KEY", "office-hours-queue-local")

    # database.py keeps the SQLite file next to the source code. In a container
    # we point it at a mounted volume instead, so the queue survives a restart.
    override = os.environ.get("OHQ_DATABASE_PATH")
    if override:
        database.DATABASE_PATH = Path(override)

    database.initialize_database()

    @app.get("/")
    def index():
        current = get_session_status()
        student_name = (request.args.get("student") or "").strip()

        student_status = get_request_status(student_name) if student_name else None
        estimated_wait = None
        if student_status is not None and student_status["position"] is not None:
            estimated_wait = get_estimated_wait(student_name)

        return render_template(
            "index.html",
            current=current,
            open_sessions=get_open_sessions(),
            queue=get_queue(),
            served=get_served_students() if current is not None else [],
            previous=get_previous_sessions(),
            average_minutes=round(get_average_service_minutes(), 1),
            student_name=student_name,
            student_status=student_status,
            estimated_wait=estimated_wait,
        )

    @app.post("/session/open")
    def session_open():
        _flash_result(open_session(request.form.get("instructor_name", "")))
        return redirect(url_for("index"))

    @app.post("/session/close")
    def session_close():
        _flash_result(close_session())
        return redirect(url_for("index"))

    @app.post("/queue/join")
    def queue_join():
        name = request.form.get("student_name", "")
        _flash_result(join_queue(name, request.form.get("topic", "")))
        # Take the student straight to their place in the queue.
        return redirect(url_for("index", student=name.strip()) + "#my-status")

    @app.post("/queue/leave")
    def queue_leave():
        _flash_result(leave_queue(request.form.get("student_name", "")))
        return redirect(url_for("index"))

    @app.post("/queue/call-next")
    def queue_call_next():
        _flash_result(call_next())
        return redirect(url_for("index"))

    @app.post("/queue/done")
    def queue_done():
        entry_id = request.form.get("entry_id", "").strip()
        if not entry_id.isdigit():
            flash("Please choose a queue entry to mark as done.", "error")
        else:
            _flash_result(mark_done(int(entry_id)))
        return redirect(url_for("index"))

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=False)
