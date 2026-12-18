# Week 9 — Event RSVP

## How the app was built

The project took one [prompt](PROMPT.md) in Bolt. It generated the event forms, the Express server, local JSON storage and a README. Codex tested the [original export](https://github.com/rafatraed2004-jpg/ai-engineering-assignments/tree/8efe8fd9c58968ff52a5f79d00978caa87fcfe7e/event-rsvp) and edited the downloaded source directly. There was no second Bolt prompt.

## What needed fixing

**Saving an event left the form open.** In Chromium, creating an event returned 201 and editing it returned 200, but the page stayed on the form both times. A field named `location` hid the browser's location object. Renaming the field to `locationInput` in `public/app.js` lets the browser open the event after either save.

**One guest could take two seats.** On a two-seat event, sending Yes twice with the same email filled both seats. Sending No then added a third reply and left the event full. The server now uses one reply per email per event. A new answer updates the earlier one. Changing Yes to No frees a seat. The code also uses the latest reply when reading old duplicate entries.

**February 30 was accepted.** The original API saved `2027-02-30T12:30` because JavaScript rolled the date into March. The server now checks that the parsed calendar date and time match the input. An impossible date returns 400, while February 29, 2028 still works.

## Verification

All seven API tests passed with `npm test`. When two requests competed for the last seat, one succeeded and one received an error. A Chromium check at a 390-pixel viewport covered creating and editing an event, changing Yes to No, reloading the page and deleting the event.

## Reflection

Bolt got the forms and server running faster than writing both from scratch. The save bug showed why checking the database alone can miss what the visitor sees. If the app updated itself, a small change to the way it counts replies could let the same person take several seats. The repeat-reply and last-seat tests should run before accepting any update.
