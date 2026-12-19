const path = require("path");
const fs = require("fs");
const express = require("express");

const app = express();
const PORT = process.env.PORT || 3000;
const DATA_FILE = process.env.RSVP_DATA_FILE || path.join(__dirname, "data.json");

app.use(express.json());
app.use(express.static(path.join(__dirname, "public")));

function loadData() {
  try {
    const raw = fs.readFileSync(DATA_FILE, "utf8");
    const parsed = JSON.parse(raw);
    // Older exports appended each reply. The last answer per address wins.
    for (const event of parsed.events) {
      const latest = new Map();
      for (const reply of event.rsvps) {
        latest.set(reply.email.trim().toLowerCase(), reply);
      }
      event.rsvps = [...latest.values()];
    }
    return parsed;
  } catch (err) {
    if (err.code !== "ENOENT") throw err;
    return { events: [], nextEventId: 1, nextRsvpId: 1 };
  }
}

function saveData(data) {
  const tempFile = DATA_FILE + ".tmp";
  fs.writeFileSync(tempFile, JSON.stringify(data, null, 2), "utf8");
  fs.renameSync(tempFile, DATA_FILE);
}

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

function eventWithCount(event) {
  const yesCount = event.rsvps.filter((r) => r.status === "yes").length;
  return { ...event, rsvps: undefined, yesCount, rsvpCount: event.rsvps.length };
}

function validateEventInput(body) {
  const errors = [];
  const title = String(body.title || "").trim();
  const description = String(body.description || "").trim();
  const dateTime = String(body.dateTime || "").trim();
  const location = String(body.location || "").trim();
  const capacityRaw = body.capacity;

  if (!title) errors.push("Title is required.");
  // Compare calendar fields without converting the local event time to another zone.
  const stamp = dateTime + ":00.000Z";
  const date = new Date(stamp);
  if (!dateTime) {
    errors.push("Date and time are required.");
  } else if (!Number.isFinite(date.getTime()) || date.toISOString() !== stamp) {
    errors.push("Please provide a valid date and time.");
  }
  if (!location) errors.push("Location is required.");

  const capacity = Number(capacityRaw);
  if (capacityRaw === undefined || capacityRaw === null || String(capacityRaw).trim() === "") {
    errors.push("Capacity is required.");
  } else if (!Number.isInteger(capacity) || capacity < 1) {
    errors.push("Capacity must be a whole number of at least 1.");
  }

  return {
    errors,
    values: { title, description, dateTime, location, capacity },
  };
}

function validateRsvpInput(body) {
  const errors = [];
  const name = String(body.name || "").trim();
  const email = String(body.email || "").trim().toLowerCase();
  const status = String(body.status || "").trim().toLowerCase();

  if (!name) errors.push("Name is required.");
  if (!email) errors.push("Email is required.");
  else if (!EMAIL_RE.test(email)) errors.push("Please enter a valid email address.");
  if (!["yes", "no"].includes(status)) errors.push("RSVP status must be yes or no.");

  return { errors, values: { name, email, status } };
}

function findEvent(data, id) {
  return data.events.find((e) => e.id === id);
}

app.get("/api/events", (req, res) => {
  const data = loadData();
  res.json({ events: data.events.map((e) => eventWithCount(e)) });
});

app.get("/api/events/:id", (req, res) => {
  const data = loadData();
  const event = findEvent(data, Number(req.params.id));
  if (!event) return res.status(404).json({ error: "Event not found." });
  res.json({ event: eventWithCount(event) });
});

app.post("/api/events", (req, res) => {
  const { errors, values } = validateEventInput(req.body);
  if (errors.length) return res.status(400).json({ errors });

  const data = loadData();
  const event = {
    id: data.nextEventId,
    ...values,
    rsvps: [],
  };
  data.nextEventId += 1;
  data.events.push(event);
  saveData(data);
  res.status(201).json({ event: eventWithCount(event) });
});

app.put("/api/events/:id", (req, res) => {
  const data = loadData();
  const event = findEvent(data, Number(req.params.id));
  if (!event) return res.status(404).json({ error: "Event not found." });

  const { errors, values } = validateEventInput(req.body);
  if (errors.length) return res.status(400).json({ errors });

  if (values.capacity < event.rsvps.filter((r) => r.status === "yes").length) {
    return res.status(400).json({
      errors: ["Capacity cannot be lower than the number of current yes RSVPs."],
    });
  }

  Object.assign(event, values);
  saveData(data);
  res.json({ event: eventWithCount(event) });
});

app.delete("/api/events/:id", (req, res) => {
  const data = loadData();
  const index = data.events.findIndex((e) => e.id === Number(req.params.id));
  if (index === -1) return res.status(404).json({ error: "Event not found." });
  data.events.splice(index, 1);
  saveData(data);
  res.json({ ok: true });
});

app.post("/api/events/:id/rsvps", (req, res) => {
  const data = loadData();
  const event = findEvent(data, Number(req.params.id));
  if (!event) return res.status(404).json({ error: "Event not found." });

  const { errors, values } = validateRsvpInput(req.body);
  if (errors.length) return res.status(400).json({ errors });

  const previous = event.rsvps.find((r) => r.email.trim().toLowerCase() === values.email);
  const needsSeat = values.status === "yes" && previous?.status !== "yes";
  if (needsSeat && eventWithCount(event).yesCount >= event.capacity) {
    return res.status(400).json({ errors: ["Event full"] });
  }

  if (previous) {
    Object.assign(previous, values);
  } else {
    event.rsvps.push({ id: data.nextRsvpId++, ...values });
  }
  saveData(data);
  res.status(previous ? 200 : 201).json({ event: eventWithCount(event) });
});

if (require.main === module) {
  app.listen(PORT, "127.0.0.1", () => {
    console.log(`Event RSVP app running at http://127.0.0.1:${PORT}`);
  });
}

module.exports = app;
