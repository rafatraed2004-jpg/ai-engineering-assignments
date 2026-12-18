# Event RSVP

A small Event RSVP web app: create events, share them, and let people RSVP yes or no with their name and email. Attendance is capped — once an event is full, new "yes" RSVPs are blocked and the page shows **Event full**.

Everything runs locally on your machine. Data is stored in a single JSON file (`data.json`), no external services or accounts required.

## Features

- Create, view, edit, and delete events (title, description, date/time, location, capacity).
- RSVP to an event with your name, email, and a yes/no answer.
- Capacity enforcement: "yes" RSVPs are blocked once the event is full, with a clear "Event full" message.
- Live attendance count (yes RSVPs vs. capacity) shown on every event, with a progress bar.
- Validation for required fields and email format, with friendly error messages.

## Requirements

- [Node.js](https://nodejs.org) (any recent version, 16 or later recommended). No database or other setup needed.

## Getting started

```bash
npm install
npm start
```

Then open **http://localhost:3000** in your browser.

To use a different port, run `PORT=4000 npm start` (or set the `PORT` environment variable on Windows).

## How to use

1. **Home page** — lists all events with date, location, and how many people are going (e.g. `3 / 40 going`). A red **Event full** badge appears when an event is at capacity.
2. **New Event** (top-right button) — fill in the title, description, date & time, capacity, and location, then create the event.
3. **Event page** — shows all details, the attendance count, and the RSVP form. Enter your name and email, choose **Yes** or **No**, and send. You'll see a confirmation when it's recorded.
4. **Edit / Delete** — buttons on the event page. Deleting an event also removes its RSVPs. Capacity can't be lowered below the number of existing "yes" RSVPs.

## How data is stored

All events and RSVPs are saved in `data.json` in the project root. The file is created automatically on first write. To back up or reset the app, copy or delete that file (with the server stopped).

## Project structure

```
index.js          Express server + JSON file storage + REST API
public/
  index.html      App shell (single page, hash-based navigation)
  app.js          All frontend logic (list, detail, forms)
  styles.css      Styling
data.json         Created automatically; holds events and RSVPs
```

## API (for reference)

| Method | Path | Description |
| --- | --- | --- |
| GET | `/api/events` | List all events with attendance counts |
| GET | `/api/events/:id` | Get one event |
| POST | `/api/events` | Create an event |
| PUT | `/api/events/:id` | Update an event |
| DELETE | `/api/events/:id` | Delete an event (and its RSVPs) |
| POST | `/api/events/:id/rsvps` | Add an RSVP; returns `Event full` if capacity is reached |
