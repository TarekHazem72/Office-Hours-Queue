# User feedback record

Written 10 December 2026. Covers the deployed app at
https://office-hours-queue.onrender.com, which was serving the same page
template as `main` at commit 0130a50 (the style block on the deployed page and
the style block in `src/templates/index.html` are byte for byte the same).

## Who did the testing

This is a structured walkthrough of the deployed app, not a session with
outside users.

The walkthrough was run by the team's AI assistant, working the app as two
first-time users: one student and one instructor. Every observation below came
from using the running app and reading what it actually displayed. The
sentences in quotes are copied from the pages the app returned. There are no
quotes from other people in this document because no other people were
involved.

That is the honest position to put in front of the examiner, and it is worth
saying plainly: what follows is real evidence about the product, collected
from the real deployment, by one tester rather than several. If real
participants are found later, add them in the last section and keep this
walkthrough as the baseline they were measured against.

## What was tested and how

Target: the deployed app, https://office-hours-queue.onrender.com.

Starting state: a fresh database, no open session, no previous sessions, and
the page showing `Average service time in this session: 5.0 minutes.`

Method: the app was driven the way the web page drives it. Every action below
was a real form submission to the running app, and every quoted sentence is
what the app sent back in the resulting page. Nothing was filled in from the
source code.

Names typed into the app were `Walkthrough Student A`, `Walkthrough Student B`,
`Walkthrough Student C` and `Walkthrough Instructor`, so that no real person's
name is attached to test data.

Two passes of the same script were run: the first to use the app, the second
to capture the complete log. The live database now holds two closed sessions
from those passes, both visible under Previous sessions.

## The three tasks a tester is given

Task 1, student. Find the open session, join it with your topic, check your
place, check it again after someone else has been served, try to join a second
time, and try to leave once you have been called.

Task 2, instructor. Open a session, work the queue, mark a student done, close
the session, and look at previous sessions.

Task 3, edge cases. Use the app before any session exists, and try the obvious
wrong things: a blank name, a topic that is too short, marking an entry done
without choosing one.

## What was observed

### Task 1, as a student

| Step | What was done | What the screen said |
| --- | --- | --- |
| 1 | Opened the site with nothing set up | `No office-hours session is open.` The first card on the page is `Current session`, with an `Instructor name` field and an `Open session` button. |
| 2 | Joined before any session existed | `There is no open office-hours session to join.` |
| 3 | Checked status for a name that had never joined | `Walkthrough Student A is not in the queue for the current session.` |
| 4 | Joined after the instructor opened a session | `Added to the queue at position 1 (entry 3).` |
| 5 | Looked at the status card | `Walkthrough Student A`, the topic, a `Waiting` pill, `Position 1`, `0 student(s) ahead of you.`, `Estimated wait: about 5 minutes (average service time 5.0 minutes).`, `Entry 3 · joined 2026-12-10 10:37:27` |
| 6 | Joined a second time | `Walkthrough Student A is already in the queue for this session. The existing place is kept.` The place was kept: still position 1. |
| 7 | A third student joined with the topic `ab` | `Please describe your topic in at least 3 characters.` |
| 8 | Checked status after the instructor called them | The pill became `Called`, the position and the estimate disappeared, and the card read `It is your turn.` |
| 9 | Tried to leave after being called | `Walkthrough Student A has already been called, so the place cannot be left from here. Please speak to the instructor.` |
| 10 | The second student checked their place after the first was marked done | `Position 1`, `0 student(s) ahead of you.`, `Estimated wait: about 0 minutes (average service time 0.0 minutes).` |

Things worth noting from the student side:

- The student's place is only reachable by typing the exact name into the
  `Check status` box. There is no link back to it, no stored identity and no
  refresh, so a student who closes the tab has to type their name again. A
  mistyped name produces the same message as a person who never joined, which
  is `Walkthrough Student A is not in the queue for the current session.`
- Any name typed into that box shows that student's topic. In the walkthrough,
  the second student's topic appeared on the page when their name was typed,
  with no sign-in of any kind.
- The estimate of 5 minutes appeared while the student was first in line, with
  nobody ahead of them and nobody being served. The estimate counts the
  student's own service slot, so first in line always reads one full average.
- After one service that took under a minute, the session average became 0.0
  minutes and the next student was told `about 0 minutes`.
- The join confirmation sits at the top of the page while the browser lands on
  the status card further down, so on a phone the confirmation is above what
  is on screen.

### Task 2, as an instructor

| Step | What was done | What the screen said |
| --- | --- | --- |
| 1 | Opened a session with a blank instructor name | `Instructor name cannot be empty.` |
| 2 | Opened a session as `Walkthrough Instructor` | `Office-hours session opened successfully.` The session card showed the instructor, `Opened at 2026-12-10 10:37:27`, `Status Open`, and four counters: waiting, being served, served, left queue. |
| 3 | Clicked `Call next student` with an empty queue | `The queue is empty. There are no students waiting.` |
| 4 | Clicked `Call next student` with two students waiting | `Now serving Walkthrough Student A (entry 3). Topic: Recursion in my lab 4 binary tree code` |
| 5 | Clicked `Mark done` with nothing chosen, then with a non-numeric id | `Please choose a queue entry to mark as done.` Both times. |
| 6 | Marked the called student done | `Walkthrough Student A marked as done. The queue has advanced.` The served table then showed the called and done times and `Total served: 1`. |
| 7 | Closed the session | `Office-hours session closed successfully.` The waiting student's entry disappeared from every view. |
| 8 | The waiting student checked their status after the close | `No session is open right now.` |
| 9 | Looked at `Previous sessions` | Session `1`, the instructor, opened and closed times, `Joined 2`, `Served 1`. |
| 10 | Clicked close again | `There is no open session to close.` |

Things worth noting from the instructor side:

- Every row of the waiting list, including rows still marked `Waiting`, carries
  its own `Mark done` button. An instructor can mark done a student they never
  called. This was not exercised, but the button is on the row.
- Closing the session left the waiting student with no message at all. The
  previous-session row records `Joined 2` and `Served 1` and nothing about the
  student who was never seen. There is no way to open a past session.
- Times are shown as `2026-12-10 10:37:27` with no timezone. The local time in
  Cairo at that moment was 12:37, so the times on the page are UTC and two
  hours behind a student's phone.

## Findings

F1. A student left waiting when the session closes is told nothing, and the
record loses them. High. Evidence: Task 2, steps 7, 8, 9.

F2. The wait estimate answers a different question from the one a student asks.
It counts the student's own slot, so first in line with nobody being served
reads 5 minutes, and it collapses to 0 minutes after one fast service. The
figure is also presented as this session's average when no service has
finished, on the landing page, where it says `Average service time in this
session: 5.0 minutes.` High. Evidence: Task 1, steps 5, 10.

F3. A student is a typed name. The place in the queue does not survive closing
the tab, a typo is indistinguishable from never having joined, and anyone can
read another student's topic by typing their name. Medium, and it needs a
product decision rather than a patch. Evidence: Task 1, steps 3, 10.

F4. Instructor and student controls share one page with no separation. The
first card a student sees is `Current session`, an instructor action. The
layout splits into two columns only above 900 pixels wide, so on a phone the
instructor cards come first and the student has to scroll past them. Medium.
Evidence: Task 1, step 1, and the media query in `src/templates/index.html`.

F5. Times are UTC with no label. Low. Evidence: Task 2, steps 2 and 9.

F6. A student can be marked done without being called, because the button is
on every row. Low, but it contradicts the rule the project states that one
student is served at a time in order. Evidence: Task 2, step 4.

What worked, and is worth keeping:

- The refusal messages are specific and say what to do next. `Please speak to
  the instructor` is better than a bare rejection.
- The duplicate guard keeps the original place and says that it did.
- The `Called` state is unmistakable: the pill changes, the estimate goes
  away, and the card says `It is your turn.`
- The instructor's `Call next` message repeats the student's topic, which is
  the thing the instructor needs in that moment.

## The two stories these findings produced

Both are written to be pasted into Jira as Sprint 4 items. Point values are a
suggestion on the scale already used in `docs/week4/estimation`. Neither has
been reviewed by the Product Owner yet.

### Story 1. Tell waiting students when the session ends, and record who was never served

Summary: `OHQ-17 Close a session without losing the students who are still waiting`

Description:

As a student waiting in the queue
I want to be told when the session has ended and that I was not seen
So that I stop waiting for a turn that is not coming, and can ask the
instructor directly

Acceptance criteria:

```
Scenario: A waiting student is shown that the session ended
  Given the student is Waiting in the queue of an open session
  When the instructor closes the session
  Then the student's status shows that the session has ended
  And it says the student was not served
  And it tells the student who to speak to

Scenario: The closed session keeps a record of unserved students
  Given a session is closed with two students joined and one served
  When the instructor views previous sessions
  Then the session shows how many students joined and how many were served
  And it shows how many were left waiting
  And the instructor can open the session to see who was left waiting and
      their topics

Scenario: Closing with students still waiting asks first
  Given the session has students Waiting or Called
  When the instructor closes the session
  Then the app says how many students are still waiting
  And the instructor can cancel and go back
```

INVEST:

- Independent: touches the close path and the previous-sessions view only.
- Negotiable: a warning before closing, a `Left` status for the stranded
  entries, and a past-session detail page can be delivered separately.
- Valuable: it removes the worst silent failure in the app, where a student
  waits for a session that has already finished.
- Estimable: the functions involved are `close_session`,
  `get_previous_sessions` and `get_request_status`, all small.
- Small: one sprint item, no schema change needed if a `Left` status is used.
- Testable: the scenarios above map onto unit tests around `close_session`.

Notes: the cheapest version is to mark the remaining `Waiting` and `Called`
entries as `Left` inside `close_session` and add a `left_waiting` count to
`get_previous_sessions`. The student-facing message needs a way to look up a
closed session's entries by name, which `get_request_status` does not do today
because it only looks at the active session.

### Story 2. Make the wait estimate tell the student the truth

Summary: `OHQ-18 Make the estimated wait mean the time until my turn`

Description:

As a student waiting in the queue
I want the wait estimate to mean the time until my turn starts
So that I can decide whether to wait or come back later

Acceptance criteria:

```
Scenario: First in line with nobody being served
  Given the student is the only Waiting entry in the session
  And no student is being served
  When the student checks their place
  Then the app says they are next
  And it does not show a wait of one full average service time

Scenario: One student being served
  Given one student is being served and the student is next
  When the student checks their place
  Then the estimate is about one average service time

Scenario: The estimate says what it is based on
  Given at least one student has been marked done in the session
  When the student checks their place
  Then the estimate is described as an estimate
  And it says how many finished services it is averaged over

Scenario: No service has finished yet
  Given no student has been marked done in the session
  When the student checks their place
  Then the app says the figure is a default
  And it does not present that figure as this session's average

Scenario: One very fast service does not flatten the estimate
  Given only one student has been served and it took under a minute
  When the next student checks their place
  Then the estimate is not shown as zero minutes
```

INVEST:

- Independent: the estimate lives in `get_estimated_wait` and the average in
  `get_average_service_minutes`, and nothing else calls them for a rule.
- Negotiable: whether first in line reads "you are next" or `about 0 minutes`
  is a wording decision, and a minimum sample size for the average is a
  separate choice.
- Valuable: a wrong estimate is the number a student plans their day around.
- Estimable: one function and its template block.
- Small: comfortably one sprint item.
- Testable: each scenario is a unit test on `get_estimated_wait`.

Notes: today `slots = students_ahead + 1` counts the student's own service, so
position 1 reads one full average. The minimum change is to report the time
until the turn starts, which is `students_ahead` slots plus the student being
served if there is one, and to label the first-in-line case plainly. The
default of 5.0 minutes is a reasonable stand-in but should be labelled as a
default on the page, which the template already does once a session is open and
does not do on the landing page.

## Other findings that did not become stories

F3, identity, is a product decision, not a sprint item: it means choosing
between a per-student link, a session code, or real accounts, and that changes
the shape of the app. Worth a spike in the next sprint rather than a story
now.

F4, the layout, is a template change: a student view that opens on the student
cards, or a heading that says which card is for whom.

F5, the timezone, is a bug rather than a story. The times come from
`CURRENT_TIMESTAMP`, which is UTC, and are printed with no label.

F6, marking done without calling, is a rule the code does not enforce. The
button belongs on the row of the student who is `Called`.

## Sessions with external participants

None yet. When they happen, add one row per participant here and keep the rest
of this document as it is.

| Date | Participant | Background | Task given | What they did | What they said |
| --- | --- | --- | --- | --- | --- |

A participant session is worth running with the same three tasks above, so the
answers line up with the walkthrough.

## Limits of this record

- One tester, acting as two users. No external participants, so there is no
  independent evidence about how someone unfamiliar with the app behaves.
- The two users were simulated in sequence, not at the same moment, so nothing
  here tests two people acting at once.
- Web interface only. The console menu in `src/main.py` was not exercised.
- The mobile layout was read from the CSS breakpoint, not seen on a phone.
- The `left queue` counter was never incremented: the one attempt to leave was
  refused because the student had already been called.
- Whether the queue survives a redeploy on Render was not tested.
- The walkthrough left two closed sessions and their test entries in the live
  database. They appear under Previous sessions. Resetting the database clears
  them: `docker compose down -v` locally, or the volume on Render.

## How to repeat this walkthrough

1. Open the deployed app with no session open. Note what the first card offers.
2. As the instructor, open a session and try `Call next student` on an empty
   queue.
3. As a student, join with a topic, then read the status card closely.
4. Join again with the same name and confirm the place is kept.
5. As the instructor, call the next student, then mark them done.
6. As the second student, check the place and the estimate.
7. Close the session and read what the waiting student is told.
8. Read `Previous sessions` and look for the student who was never seen.
