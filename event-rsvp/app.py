import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path

from email_validator import EmailNotValidError, validate_email
from flask import Flask, abort, flash, redirect, render_template, request, url_for

SCHEMA = """
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    starts_at TEXT NOT NULL,
    location TEXT NOT NULL,
    capacity INTEGER NOT NULL CHECK (capacity > 0)
);
CREATE TABLE IF NOT EXISTS rsvps (
    event_id INTEGER NOT NULL REFERENCES events(id) ON DELETE CASCADE,
    email TEXT NOT NULL,
    name TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('yes', 'no')),
    PRIMARY KEY (event_id, email)
);
"""

EVENTS_WITH_COUNTS = """
SELECT events.*, (
    SELECT count(*) FROM rsvps
    WHERE event_id = events.id AND status = 'yes'
) AS attending
FROM events
"""


def create_app(database=None):
    app = Flask(__name__)
    app.secret_key = os.getenv("RSVP_SESSION_KEY") or os.urandom(32)
    database = database or os.getenv("RSVP_DB", Path(__file__).with_name("events.sqlite3"))

    @contextmanager
    def connection(write=False):
        db = sqlite3.connect(database)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")
        try:
            with db:
                if write:
                    db.execute("BEGIN IMMEDIATE")
                yield db
        finally:
            db.close()

    def get_event(db, event_id):
        event = db.execute(EVENTS_WITH_COUNTS + " WHERE events.id = ?", (event_id,)).fetchone()
        if event is None:
            abort(404)
        return event

    with connection() as db:
        db.executescript(SCHEMA)

    @app.get("/")
    def index():
        with connection() as db:
            events = db.execute(EVENTS_WITH_COUNTS + " ORDER BY starts_at, id").fetchall()
        return render_template("index.html", events=events)

    @app.get("/events/<int:event_id>")
    def detail(event_id):
        with connection() as db:
            event = get_event(db, event_id)
        return render_template("event.html", event=event)

    @app.route("/events/new", methods=["GET", "POST"])
    @app.route("/events/<int:event_id>/edit", methods=["GET", "POST"])
    def event_form(event_id=None):
        with connection() as db:
            event = get_event(db, event_id) if event_id is not None else {}
        if request.method == "GET":
            return render_template("form.html", event=event, editing=event_id is not None)

        fields = {key: request.form.get(key, "").strip()
                  for key in ("title", "description", "starts_at", "location", "capacity")}
        try:
            if not fields["title"] or not fields["location"]:
                raise ValueError("Title and location are required.")
            if len(fields["title"]) > 120 or len(fields["location"]) > 160 or len(fields["description"]) > 2000:
                raise ValueError("One or more fields are too long.")
            try:
                starts_at = datetime.strptime(fields["starts_at"], "%Y-%m-%dT%H:%M")
                if starts_at.isoformat(timespec="minutes") != fields["starts_at"]:
                    raise ValueError
                capacity = int(fields["capacity"])
                if not 1 <= capacity <= 100000:
                    raise ValueError
            except ValueError:
                raise ValueError("Enter a valid date and a capacity between 1 and 100,000.") from None

            values = (fields["title"], fields["description"], fields["starts_at"], fields["location"], capacity)
            with connection(write=True) as db:
                if event_id is None:
                    event_id = db.execute(
                        "INSERT INTO events (title, description, starts_at, location, capacity) VALUES (?, ?, ?, ?, ?)",
                        values,
                    ).lastrowid
                else:
                    current = get_event(db, event_id)
                    if capacity < current["attending"]:
                        raise ValueError("Capacity cannot be lower than current attendance.")
                    db.execute(
                        "UPDATE events SET title=?, description=?, starts_at=?, location=?, capacity=? WHERE id=?",
                        (*values, event_id),
                    )
        except ValueError as exc:
            return render_template("form.html", event=fields, editing=event_id is not None, error=str(exc)), 400
        return redirect(url_for("detail", event_id=event_id), 303)

    @app.post("/events/<int:event_id>/delete")
    def delete(event_id):
        with connection(write=True) as db:
            get_event(db, event_id)
            db.execute("DELETE FROM events WHERE id=?", (event_id,))
        return redirect(url_for("index"), 303)

    @app.post("/events/<int:event_id>/rsvp")
    def rsvp(event_id):
        name = request.form.get("name", "").strip()
        entered_email = request.form.get("email", "").strip()
        status = request.form.get("status")
        form = {"name": name, "email": entered_email, "status": status}
        error = ""
        try:
            email = validate_email(entered_email, check_deliverability=False).normalized.casefold()
        except EmailNotValidError:
            error = "Enter a valid email address."
        if not name or len(name) > 120 or status not in {"yes", "no"}:
            error = "Enter a name and choose Yes or No."

        with connection(write=True) as db:
            event = get_event(db, event_id)
            if error:
                return render_template("event.html", event=event, form=form, error=error), 400
            previous = db.execute(
                "SELECT status FROM rsvps WHERE event_id=? AND email=?", (event_id, email)
            ).fetchone()
            if status == "yes" and event["attending"] >= event["capacity"] and (
                previous is None or previous["status"] != "yes"
            ):
                return render_template("event.html", event=event, form=form, error="Event full."), 409
            db.execute(
                """INSERT INTO rsvps (event_id, email, name, status) VALUES (?, ?, ?, ?)
                ON CONFLICT(event_id, email) DO UPDATE SET name=excluded.name, status=excluded.status""",
                (event_id, email, name, status),
            )
        flash("RSVP saved.")
        return redirect(url_for("detail", event_id=event_id), 303)

    return app


if __name__ == "__main__":
    create_app().run(port=int(os.getenv("PORT", "3000")))
