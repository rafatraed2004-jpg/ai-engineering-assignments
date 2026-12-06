# Event RSVP

A local Flask and SQLite application for creating events and collecting RSVPs.

Requires Python 3.10 or newer. Install with
`python -m pip install -r requirements.txt`, then run `python app.py` and
open http://127.0.0.1:3000. No credentials are needed. Set `RSVP_DB` to use
a different SQLite file, `PORT` to change the local port, or `RSVP_SESSION_KEY`
to keep the session key stable across restarts.

Run `python -m unittest -v` to check CRUD, persistence, RSVP updates,
capacity, concurrency, and invalid input. Event dates are local wall-clock
times. The event editor is intended for a local demo with trusted users.
