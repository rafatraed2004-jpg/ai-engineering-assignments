# Event RSVP

Create an event, set the number of seats and collect replies. The event list and detail page show how many guests have said yes.

## Run locally

Use Node.js 20 or newer with npm. The app was tested with Node.js 24. From the event-rsvp directory, run

```sh
npm ci
npm start
```

Open http://127.0.0.1:3000. Stop the server with Ctrl+C. Run `npm test` to run the seven API tests. The tests use a temporary directory and an unused local port.

## Try a one-seat event

1. Choose **New Event**, add a title, date, time and location, and set capacity to 1. Saving opens the event page.
2. Enter a name and email and choose **Yes**. The page shows one filled seat and **Event full**.
3. Use the same email and choose **No**. The seat becomes available again. A different visitor can now take it.
4. Edit the event and save it. Restart the server and check that the change persists. Delete the event to remove it and its replies.

## Storage and settings

No account or environment variables are required. The server listens on the local computer. Optional settings are `PORT` (default 3000) and `RSVP_DATA_FILE` (default data.json next to index.js). The parent directory must already exist and be writable. The file contains guest names and email addresses. Keep it outside public/ and out of Git.

One email identifies one response per event, ignoring case. The most recent answer wins. Dates use local wall-clock time. This is a single-process classroom demo with a shared local file and no sign-in. Run one server per data file.

[Prompt](PROMPT.md) · [Evaluation and fixes](writeup.md)
