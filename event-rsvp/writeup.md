# Event RSVP — Generate and critique

Codex generated this local Flask and SQLite implementation from the
[course prompt](https://github.com/scottyUX/Software-engineering-in-the-age-of-ai/blob/main/assignments/09-software-factory-and-the-future/starter/PROMPT.md).
The requirements were an event list and detail view, event CRUD, persistent
RSVPs with capacity enforcement, validation, and local-run instructions.
This workspace had no authorized Bolt session. The app is a Codex-generated
implementation, and the course's Bolt export step is pending.

## Iterations

1. Generate an Event RSVP app from the starter prompt using a compact
   full-stack implementation with Flask, SQLite, HTML, and CSS.
2. Review input validation and error recovery. Preserve rejected RSVP
   form values and require a canonical local date before storing it.

## Issues found and fixed

- **Lost RSVP form data.** When the server rejected a mistyped email,
  the response reset the form. The follow-up renders the name, entered email,
  and attendance choice from the failed request.
- **Noncanonical dates.** Python's date parser accepted unpadded dates,
  but the browser date control and text sort expect a canonical value.
  The follow-up checks the parsed date round-trip before storage.

The two added tests failed on the initial generated code and passed after
the fixes. The seven-test suite covers persistence, CRUD, validation, and
capacity under concurrent requests. A headless Chromium walkthrough also
verified creation, yes/no RSVP, full-capacity rejection, editing, and
deletion using the rendered forms.

## Reflection notes from the Codex run

Generating the initial implementation made it quick to get a complete form
and data flow. Testing the failed form submission and sort assumptions
took deliberate review. An unattended version could easily introduce a
capacity race, so a concurrent last-seat test should gate updates to the
reservation logic.
