# Project memory

## Product intent & audience

- Event RSVP web app for small events: organizers create/manage events; visitors RSVP yes/no with name + email.
- Fully local, self-contained tool — no deployment, kept in private workspace for export; README documents local setup.

## Brand personality & voice

- Friendly, plain-language error messages ("friendly" validation tone per spec).
- Simple, approachable copy: e.g. "3 / 40 going", red "Event full" badge.

## Visual design & UX direction

- Single-page responsive interface (works on phones and desktops).
- Home: event list showing date, location, live going count with progress bar; "Event full" badge when at capacity.
- Event page: full details + RSVP form (name, email, yes/no); Yes disabled once full.
- Create/edit forms: clear labels, required-field and email validation, friendly errors; delete confirmation dialog.
- Readable date and attendance information emphasized.

## Decisions, constraints & rationale

- Stack: Node.js + Express server, plain HTML/CSS/JS frontend, single `data.json` file for persistence — chosen for zero external setup, no paid services, and easy export.
- Single `npm start` launch; server on http://localhost:3000.
- Capacity enforcement on server side: blocks new yes RSVPs when full; no RSVPs still accepted.
- Edit guard: capacity cannot be lowered below current yes-RSVP count; delete requires confirmation.
- Client + server validation (required fields, valid email format).
- Test data cleaned up after verification; app ships with empty event list.

## Open questions & assumptions

- Assumes single-user/local use; no authentication or multi-user conflict handling.
- No duplicate-RSVP prevention by email defined — repeat submissions from same email currently allowed.
- Data file location/backup strategy not addressed beyond the single `data.json` next to code.
- Timezone handling for dates assumed local; not clarified.