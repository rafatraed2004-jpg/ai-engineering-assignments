const { test, before, after, beforeEach } = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { once } = require("node:events");

const dir = fs.mkdtempSync(path.join(os.tmpdir(), "event-rsvp-"));
const file = path.join(dir, "data.json");
process.env.RSVP_DATA_FILE = file;
const app = require("./index");
const event = { title: "Book club", location: "Library", dateTime: "2028-02-29T11:45", capacity: 2 };
let server;
let url;

before(async () => {
  server = app.listen(0, "127.0.0.1");
  await once(server, "listening");
  url = "http://127.0.0.1:" + server.address().port + "/api/events";
});
beforeEach(() => fs.rmSync(file, { force: true }));
after(async () => {
  await new Promise(resolve => server.close(resolve));
  fs.rmSync(dir, { recursive: true, force: true });
});

async function request(method, suffix, body, expected = 200) {
  const response = await fetch(url + suffix, {
    method,
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const data = await response.json();
  assert.equal(response.status, expected, JSON.stringify(data));
  return data;
}

async function create(capacity = 2) {
  return (await request("POST", "", { ...event, capacity }, 201)).event;
}

function reply(email, status, expected = 201) {
  return request("POST", "/1/rsvps", { name: "Reader", email, status }, expected);
}

test("create, update, read from disk, list and delete an event", async () => {
  const created = await create();
  assert.equal(created.id, 1);
  await request("PUT", "/1", { ...event, title: "Friday club" });
  assert.equal(JSON.parse(fs.readFileSync(file, "utf8")).events[0].title, "Friday club");
  assert.equal((await request("GET", "")).events[0].title, "Friday club");
  await request("DELETE", "/1");
  await request("GET", "/1", undefined, 404);
  assert.deepEqual((await request("GET", "")).events, []);
});

test("accept a leap day and reject impossible dates, including on edit", async () => {
  const invalid = { ...event, dateTime: "2027-02-30T11:45" };
  await request("POST", "", invalid, 400);
  await create();
  await request("PUT", "/1", invalid, 400);
  assert.equal((await request("GET", "/1")).event.dateTime, event.dateTime);
});

test("reject missing fields, fractional seats and invalid contact details", async () => {
  for (const changes of [{title: " "}, {location: ""}, {capacity: 1.5}, {capacity: 0}]) {
    await request("POST", "", { ...event, ...changes }, 400);
  }
  await create();
  await reply("missing-domain", "yes", 400);
  await reply("guest@example.org", "maybe", 400);
  assert.equal((await request("GET", "/1")).event.rsvpCount, 0);
});

test("repeating yes keeps one seat and changing to no releases it", async () => {
  await create(1);
  await reply("guest@example.org", "yes");
  const repeat = await reply("Guest@Example.org", "yes", 200);
  assert.equal(repeat.event.yesCount, 1);
  assert.equal(repeat.event.rsvpCount, 1);
  const blocked = await reply("other@example.org", "yes", 400);
  assert.deepEqual(blocked.errors, ["Event full"]);
  const cancelled = await reply("guest@example.org", "no", 200);
  assert.equal(cancelled.event.yesCount, 0);
  assert.equal((await reply("other@example.org", "yes")).event.yesCount, 1);
});

test("two requests for the last seat yield exactly one booking", async () => {
  await create(1);
  const responses = await Promise.all(["a", "b"].map(name =>
    fetch(url + "/1/rsvps", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name, email: name + "@example.org", status: "yes" }),
    })
  ));
  assert.deepEqual(responses.map(r => r.status).sort(), [201, 400]);
  assert.equal((await request("GET", "/1")).event.yesCount, 1);
});

test("a full event allows no replies and blocks capacity reductions", async () => {
  await create(2);
  await reply("first@example.org", "yes");
  await reply("second@example.org", "yes");
  await reply("third@example.org", "no");
  await request("PUT", "/1", { ...event, capacity: 1 }, 400);
  const current = (await request("GET", "/1")).event;
  assert.equal(current.capacity, 2);
  assert.equal(current.yesCount, 2);
  assert.equal(current.rsvpCount, 3);
  assert.equal(current.rsvps, undefined);
});

test("for duplicate replies saved by the original app the last answer wins", async () => {
  await create();
  await reply("guest@example.org", "yes");
  const data = JSON.parse(fs.readFileSync(file, "utf8"));
  data.events[0].rsvps.push({id: 2, name: "Guest", email: "Guest@example.org", status: "no"});
  data.nextRsvpId = 3;
  fs.writeFileSync(file, JSON.stringify(data));
  const current = (await request("GET", "/1")).event;
  assert.equal(current.yesCount, 0);
  assert.equal(current.rsvpCount, 1);
});
