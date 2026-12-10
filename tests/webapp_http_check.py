"""HTTP smoke check for the web interface.

This is not a unit test: it drives a running server over HTTP. Start the app
first, then run it:

    docker compose up --build        (or: python src/webapp.py)
    python tests/webapp_http_check.py

It opens a session, joins three students, checks the queue order and the
positions, calls the next student, marks them done, checks that the second
student moved up, closes the session and checks the history. It exits non-zero
if any check fails.
"""

import http.cookiejar
import re
import sys
import urllib.parse
import urllib.request

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"

jar = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))

results = []


def get(path):
    with opener.open(BASE + path) as response:
        return response.status, response.read().decode()


def post(path, data):
    body = urllib.parse.urlencode(data).encode()
    with opener.open(BASE + path, body) as response:
        return response.status, response.read().decode()


def check(label, condition, detail=""):
    results.append((bool(condition), label, detail))
    print(("PASS " if condition else "FAIL ") + label + ((" :: " + detail) if detail and not condition else ""))


def queue_rows(html):
    """Return [(entry_id, name, position, status)] from the waiting list table."""
    rows = []
    for chunk in html.split("<tr>")[1:]:
        if 'name="entry_id"' not in chunk:
            continue
        entry = re.search(r'name="entry_id" value="(\d+)"', chunk)
        cells = re.findall(r"<td[^>]*>(.*?)</td>", chunk, re.S)
        if not entry or len(cells) < 4:
            continue
        clean = [re.sub(r"<[^>]+>", "", cell).strip() for cell in cells]
        rows.append((int(entry.group(1)), clean[1], clean[0], clean[3]))
    return rows


def main():
    status, html = get("/")
    check("home page loads", status == 200)
    check("home page says no session is open", "No office-hours session is open." in html)

    status, html = post("/session/open", {"instructor_name": "Dr. Salma"})
    check("open session returns the page", status == 200)
    check("session opened message", "Office-hours session opened successfully." in html)
    check("current session shows the instructor", "Dr. Salma" in html)
    check("current session shows Open status", '<span class="pill open">Open</span>' in html)

    status, html = post("/queue/join", {"student_name": "Mona", "topic": "Recursion in the binary tree lab"})
    check("Mona joins at position 1", "Added to the queue at position 1" in html)
    check("join lands on the student status card", 'id="my-status"' in html)
    check("Mona sees Position 1", "Position 1" in html)
    check("Mona sees an estimated wait", "Estimated wait: about" in html)

    status, html = post("/queue/join", {"student_name": "Omar", "topic": "SQL joins in the report query"})
    check("Omar joins at position 2", "Added to the queue at position 2" in html)

    status, html = post("/queue/join", {"student_name": "Hala", "topic": "Docker networking question"})
    check("Hala joins at position 3", "Added to the queue at position 3" in html)

    status, html = get("/")
    rows = queue_rows(html)
    check("three students in the waiting list", len(rows) == 3, str(rows))
    check("queue order is Mona, Omar, Hala", [r[1] for r in rows] == ["Mona", "Omar", "Hala"], str(rows))
    check("positions are 1, 2, 3", [r[2] for r in rows] == ["1", "2", "3"], str(rows))
    check("topics are shown", "Recursion in the binary tree lab" in html and "Docker networking question" in html)
    check("waiting count is 3", "<li><span>3</span>waiting</li>" in html)

    status, html = post("/queue/join", {"student_name": "Mona", "topic": "second try"})
    check("duplicate join is refused", "is already in the queue for this session" in html)

    mona_id = rows[0][0]

    status, html = post("/queue/call-next", {})
    check("call next reports Mona", "Now serving Mona" in html)
    rows = queue_rows(html)
    check("Mona is marked Called", any(r[1] == "Mona" and r[3] == "Called" for r in rows), str(rows))
    check("Omar moved up to position 1", any(r[1] == "Omar" and r[2] == "1" for r in rows), str(rows))
    check("Hala moved up to position 2", any(r[1] == "Hala" and r[2] == "2" for r in rows), str(rows))
    check("Mona has no waiting position", any(r[1] == "Mona" and r[2] in ("-", "&ndash;", "\u2013") for r in rows), str(rows))

    status, html = post("/queue/call-next", {})
    check("second call next is refused while Mona is served", "Mona is already being served" in html)

    status, html = get("/?student=Omar")
    check("Omar is told it is not his turn", "Position 1" in html)
    check("Omar sees 1 student ahead (Mona is being served)", "1 student(s) ahead of you" in html)

    status, html = get("/?student=Mona")
    check("Mona sees Called status", "It is your turn." in html)

    status, html = post("/queue/leave", {"student_name": "Mona"})
    check("a called student cannot leave", "has already been called" in html)

    status, html = post("/queue/leave", {"student_name": "Hala"})
    check("Hala leaves the queue", "Hala left the queue." in html)
    status, html = get("/?student=Hala")
    check("Hala's status shows Left", "Left" in html and "Hala" in html)
    check("Hala is gone from the waiting list", all(r[1] != "Hala" for r in queue_rows(html)))

    status, html = post("/queue/done", {"entry_id": str(mona_id)})
    check("Mona marked done", "Mona marked as done" in html)
    check("served list has Mona", "Total served: 1" in html)
    status, html = get("/")
    check("served table lists Mona's topic", "Recursion in the binary tree lab" in html and "Total served: 1" in html)
    check("Omar is still waiting", any(r[1] == "Omar" and r[3] == "Waiting" for r in queue_rows(html)))

    status, html = get("/?student=Omar")
    check("Omar's estimate after the first student", "Estimated wait: about" in html)
    check("Omar has 0 students ahead", "0 student(s) ahead of you" in html)

    status, html = post("/queue/done", {"entry_id": "999"})
    check("marking a missing entry is refused", "There is no queue entry 999" in html)

    status, html = post("/session/close", {})
    check("session closed", "Office-hours session closed successfully." in html)
    check("no session open after close", "No office-hours session is open." in html)
    check("previous sessions lists the closed session", "Dr. Salma" in html and "Previous sessions" in html)
    check("previous session joined count is 3", re.search(r"<td>3</td>\s*<td>1</td>", html) is not None)

    status, html = post("/session/close", {})
    check("closing again is refused", "There is no open session to close." in html)

    status, html = get("/?student=Omar")
    check("status check without an open session", "No session is open right now." in html)

    failures = [r for r in results if not r[0]]
    print(f"\n{len(results)} checks, {len(failures)} failed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
