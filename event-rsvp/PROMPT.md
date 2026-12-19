Build a small Event RSVP web app.

Entities
- Event: title, description, date/time, location, capacity (integer).
- RSVP: attendee name, email, status (yes or no), linked to an event.

Features
- Create, view, edit and delete events.
- On an event page, a visitor can RSVP yes or no with their name and email.
- Enforce capacity: block new yes RSVPs once the event is full and show “Event full”.
- Show a live count of yes RSVPs vs. capacity on each event.
- Basic validation (required fields, valid email) and friendly error messages.

Tech
- Use a small local Node.js and Express server with a persistent JSON file, HTML, CSS and plain JavaScript. Use a single npm start command, with no paid services or external setup. Keep the file structure simple and easy to export.
- A clean, simple interface with a list of events, event details with the RSVP form, and a create event form. Use responsive layouts, clear labels, and readable date and attendance information.

Deliverable
- A running app with a README describing local setup and use. Keep it in the private workspace for export. Do not deploy it.
