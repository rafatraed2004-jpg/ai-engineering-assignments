(function () {
  const app = document.getElementById("app");
  const API = "/api";

  function el(tag, attrs, children) {
    const node = document.createElement(tag);
    if (attrs) {
      for (const [key, value] of Object.entries(attrs)) {
        if (key === "class") node.className = value;
        else if (key.startsWith("on") && typeof value === "function") {
          node.addEventListener(key.slice(2).toLowerCase(), value);
        } else if (value !== undefined && value !== null && value !== false) {
          node.setAttribute(key, value === true ? "" : value);
        }
      }
    }
    (children || []).forEach((child) => {
      if (child === null || child === undefined) return;
      node.appendChild(typeof child === "string" ? document.createTextNode(child) : child);
    });
    return node;
  }

  function formatDate(iso) {
    const d = new Date(iso);
    if (isNaN(d.getTime())) return iso;
    return d.toLocaleString(undefined, {
      weekday: "short",
      year: "numeric",
      month: "short",
      day: "numeric",
      hour: "numeric",
      minute: "2-digit",
    });
  }

  function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
  }

  async function apiFetch(url, options) {
    const res = await fetch(url, {
      headers: { "Content-Type": "application/json" },
      ...options,
    });
    let body = null;
    try { body = await res.json(); } catch (e) { body = null; }
    if (!res.ok) {
      const messages = body && body.errors ? body.errors : ["Something went wrong. Please try again."];
      const err = new Error(messages[0]);
      err.messages = messages;
      err.status = res.status;
      throw err;
    }
    return body;
  }

  function errorAlert(messages, extraClass) {
    return el("div", { class: "alert alert-error " + (extraClass || ""), role: "alert" }, [
      el("ul", null, messages.map((m) => el("li", null, [m]))),
    ]);
  }

  function countBar(event) {
    const pct = Math.min(100, Math.round((event.yesCount / event.capacity) * 100));
    const full = event.yesCount >= event.capacity;
    return el("div", null, [
      el("div", { class: "count-bar", "aria-hidden": "true" }, [
        el("div", {
          class: "count-bar-fill" + (full ? " full" : ""),
          style: "width:" + pct + "%",
        }),
      ]),
    ]);
  }

  function capacityBadge(event) {
    const full = event.yesCount >= event.capacity;
    return el("span", { class: "badge " + (full ? "badge-full" : "badge-ok") }, [
      event.yesCount + " / " + event.capacity + " going" + (full ? " · Event full" : ""),
    ]);
  }

  // ---------- Views ----------

  async function showEventList() {
    app.innerHTML = '<div class="loading">Loading events…</div>';
    try {
      const data = await apiFetch(API + "/events");
      renderEventList(data.events);
    } catch (err) {
      app.innerHTML = "";
      app.appendChild(errorAlert(err.messages || [err.message]));
    }
  }

  function renderEventList(events) {
    app.innerHTML = "";
    app.appendChild(el("h1", null, ["Upcoming events"]));
    app.appendChild(el("p", { class: "page-sub" }, [
      "Browse the events below and RSVP with your name and email.",
    ]));

    if (!events.length) {
      app.appendChild(el("div", { class: "form-card" }, [
        el("h2", null, ["No events yet"]),
        el("p", { class: "section-muted" }, ["Create your first event to start collecting RSVPs."]),
        el("a", { class: "btn btn-primary", href: "#/new" }, ["+ New Event"]),
      ]));
      return;
    }

    const list = el("div", { class: "event-list" });
    events.forEach((event) => {
      list.appendChild(
        el("a", { class: "event-card", href: "#/event/" + event.id }, [
          el("div", { class: "detail-header" }, [
            el("h2", null, [event.title]),
            capacityBadge(event),
          ]),
          event.description ? el("p", { class: "event-desc" }, [event.description]) : null,
          el("div", { class: "event-meta" }, [
            el("span", null, ["📅 " + formatDate(event.dateTime)]),
            el("span", null, ["📍 " + event.location]),
          ]),
          countBar(event),
        ])
      );
    });
    app.appendChild(list);
  }

  async function showEventDetail(id) {
    app.innerHTML = '<div class="loading">Loading event…</div>';
    let data;
    try {
      data = await apiFetch(API + "/events/" + id);
    } catch (err) {
      app.innerHTML = "";
      app.appendChild(el("a", { class: "back-link", href: "#/" }, ["← All events"]));
      app.appendChild(errorAlert([err.status === 404 ? "This event no longer exists." : err.message]));
      return;
    }
    renderEventDetail(data.event);
  }

  function renderEventDetail(event) {
    const full = event.yesCount >= event.capacity;
    app.innerHTML = "";

    app.appendChild(el("a", { class: "back-link", href: "#/" }, ["← All events"]));

    const card = el("div", { class: "detail-card" }, [
      el("div", { class: "detail-header" }, [
        el("h1", null, [event.title]),
        el("div", { class: "detail-actions" }, [
          el("a", { class: "btn btn-secondary", href: "#/edit/" + event.id }, ["Edit"]),
          el("button", { class: "btn btn-danger", onclick: () => deleteEvent(event) }, ["Delete"]),
        ]),
      ]),
      event.description ? el("p", { class: "event-desc" }, [event.description]) : null,
      el("div", { class: "meta-grid" }, [
        el("div", { class: "meta-item" }, [
          el("div", { class: "meta-label" }, ["Date & time"]),
          el("div", null, [formatDate(event.dateTime)]),
        ]),
        el("div", { class: "meta-item" }, [
          el("div", { class: "meta-label" }, ["Location"]),
          el("div", null, [event.location]),
        ]),
        el("div", { class: "meta-item" }, [
          el("div", { class: "meta-label" }, ["Attendance"]),
          el("div", null, [
            el("span", { class: "yes-count" }, [String(event.yesCount)]),
            " of " + event.capacity + " seats filled",
          ]),
        ]),
      ]),
      countBar(event),
      full ? el("div", { class: "alert alert-full", style: "margin-top:16px;margin-bottom:0" }, ["Event full — no more yes RSVPs can be accepted."]) : null,
    ]);
    app.appendChild(card);

    // RSVP form
    const nameInput = el("input", { type: "text", id: "rsvp-name", name: "name", placeholder: "Jane Doe", required: true });
    const emailInput = el("input", { type: "email", id: "rsvp-email", name: "email", placeholder: "jane@example.com", required: true });
    const statusInput = el("input", { type: "hidden", id: "rsvp-status", name: "status" });
    const formError = el("div", { class: "hidden" });
    const yesBtn = el("button", { type: "button", class: "btn btn-yes", onclick: () => choose("yes") }, ["Yes, count me in"]);
    const noBtn = el("button", { type: "button", class: "btn btn-no", onclick: () => choose("no") }, ["No, can't make it"]);

    function choose(value) {
      statusInput.value = value;
      yesBtn.classList.toggle("btn-yes", value !== "no");
      yesBtn.style.outline = value === "yes" ? "2px solid var(--success)" : "";
      noBtn.style.outline = value === "no" ? "2px solid var(--danger)" : "";
    }

    if (full) yesBtn.disabled = true;

    const form = el("form", { class: "field", novalidate: true });
    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      formError.className = "hidden";
      const name = nameInput.value.trim();
      const email = emailInput.value.trim();
      const status = statusInput.value;

      const clientErrors = [];
      if (!name) clientErrors.push("Name is required.");
      if (!email) clientErrors.push("Email is required.");
      else if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) clientErrors.push("Please enter a valid email address.");
      if (!status) clientErrors.push("Please choose Yes or No.");
      if (clientErrors.length) {
        formError.className = "alert alert-error";
        formError.innerHTML = "";
        formError.appendChild(errorAlert(clientErrors));
        return;
      }

      try {
        const result = await apiFetch(API + "/events/" + event.id + "/rsvps", {
          method: "POST",
          body: JSON.stringify({ name, email, status }),
        });
        renderEventDetail(result.event);
        const notice = el("div", { class: "alert alert-success", role: "status" }, [
          status === "yes" ? "Thanks " + name + "! Your yes RSVP has been recorded." : "Your response has been recorded.",
        ]);
        app.insertBefore(notice, app.firstChild.nextSibling);
        window.scrollTo({ top: 0, behavior: "smooth" });
      } catch (err) {
        formError.className = "";
        formError.innerHTML = "";
        const messages = err.messages || [err.message];
        const isFull = messages.some((m) => m.toLowerCase() === "event full");
        formError.appendChild(
          isFull
            ? el("div", { class: "alert alert-full", role: "alert" }, ["Event full — this event has reached capacity."])
            : errorAlert(messages)
        );
      }
    });

    form.appendChild(formError);
    form.appendChild(statusInput);
    form.appendChild(el("div", { class: "rsvp-form-row" }, [
      el("div", { class: "field" }, [el("label", { for: "rsvp-name" }, ["Your name"]), nameInput]),
      el("div", { class: "field" }, [el("label", { for: "rsvp-email" }, ["Your email"]), emailInput]),
    ]));
    form.appendChild(el("div", { class: "field" }, [
      el("label", null, ["Will you attend? ", el("span", { class: "hint" }, ["Choose yes or no"])]),
      el("div", { class: "rsvp-choice" }, [yesBtn, noBtn]),
    ]));
    form.appendChild(el("button", { class: "btn btn-primary btn-block", type: "submit" }, ["Send RSVP"]));

    const rsvpCard = el("div", { class: "form-card" }, [
      el("h2", null, ["RSVP to this event"]),
      el("p", { class: "section-muted" }, ["Use the same email to change your answer."]),
      full ? el("p", { class: "section-muted" }, ["This event is at capacity, but you can still let the host know you can't make it."]) : null,
      form,
    ]);
    app.appendChild(rsvpCard);

    if (event.rsvpCount > 0) {
      app.appendChild(el("div", { class: "form-card" }, [
        el("h2", null, ["Responses (" + event.rsvpCount + ")"]),
        el("p", { class: "section-muted" }, [
          event.yesCount + " yes · " + (event.rsvpCount - event.yesCount) + " no",
        ]),
      ]));
    }
  }

  async function deleteEvent(event) {
    if (!window.confirm("Delete “" + event.title + "” and all of its RSVPs? This cannot be undone.")) return;
    try {
      await apiFetch(API + "/events/" + event.id, { method: "DELETE" });
      location.hash = "#/";
    } catch (err) {
      alert("Could not delete the event: " + (err.messages || [err.message]).join(" "));
    }
  }

  function showEventForm(editId) {
    app.innerHTML = "";
    const isEdit = editId !== null;
    app.appendChild(el("a", { class: "back-link", href: isEdit ? "#/event/" + editId : "#/" }, [
      isEdit ? "← Back to event" : "← All events",
    ]));
    app.appendChild(el("h1", null, [isEdit ? "Edit event" : "Create a new event"]));

    const title = el("input", { type: "text", id: "ev-title", name: "title", placeholder: "Team Meetup", required: true });
    const description = el("textarea", { id: "ev-desc", name: "description", placeholder: "What is this event about?" });
    const dateTime = el("input", { type: "datetime-local", id: "ev-date", name: "dateTime", required: true });
    const locationInput = el("input", { type: "text", id: "ev-loc", name: "location", placeholder: "Community Hall, Main St", required: true });
    const capacity = el("input", { type: "number", id: "ev-cap", name: "capacity", min: "1", step: "1", placeholder: "40", required: true });
    const formError = el("div", { class: "hidden" });

    const form = el("form", { novalidate: true });
    form.appendChild(formError);
    form.appendChild(el("div", { class: "field" }, [el("label", { for: "ev-title" }, ["Title *"]), title]));
    form.appendChild(el("div", { class: "field" }, [el("label", { for: "ev-desc" }, ["Description"]), description]));
    form.appendChild(el("div", { class: "form-row" }, [
      el("div", { class: "field" }, [el("label", { for: "ev-date" }, ["Date & time *"]), dateTime]),
      el("div", { class: "field" }, [el("label", { for: "ev-cap" }, ["Capacity * ", el("span", { class: "hint" }, ["max number of yes RSVPs"])]), capacity]),
    ]));
    form.appendChild(el("div", { class: "field" }, [el("label", { for: "ev-loc" }, ["Location *"]), locationInput]));
    form.appendChild(el("div", { class: "form-actions" }, [
      el("button", { class: "btn btn-primary", type: "submit" }, [isEdit ? "Save changes" : "Create event"]),
      el("a", { class: "btn btn-secondary", href: isEdit ? "#/event/" + editId : "#/" }, ["Cancel"]),
    ]));

    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      formError.className = "hidden";

      const clientErrors = [];
      if (!title.value.trim()) clientErrors.push("Title is required.");
      if (!dateTime.value) clientErrors.push("Date and time are required.");
      if (!locationInput.value.trim()) clientErrors.push("Location is required.");
      if (!capacity.value || Number(capacity.value) < 1 || !Number.isInteger(Number(capacity.value))) {
        clientErrors.push("Capacity must be a whole number of at least 1.");
      }
      if (clientErrors.length) {
        formError.className = "";
        formError.innerHTML = "";
        formError.appendChild(errorAlert(clientErrors));
        window.scrollTo({ top: 0, behavior: "smooth" });
        return;
      }

      const payload = {
        title: title.value.trim(),
        description: description.value.trim(),
        dateTime: dateTime.value,
        location: locationInput.value.trim(),
        capacity: Number(capacity.value),
      };

      try {
        if (isEdit) {
          await apiFetch(API + "/events/" + editId, { method: "PUT", body: JSON.stringify(payload) });
          location.hash = "#/event/" + editId;
        } else {
          const result = await apiFetch(API + "/events", { method: "POST", body: JSON.stringify(payload) });
          location.hash = "#/event/" + result.event.id;
        }
      } catch (err) {
        formError.className = "";
        formError.innerHTML = "";
        formError.appendChild(errorAlert(err.messages || [err.message]));
        window.scrollTo({ top: 0, behavior: "smooth" });
      }
    });

    const card = el("div", { class: "form-card" }, [form]);
    app.appendChild(card);

    if (isEdit) {
      apiFetch(API + "/events/" + editId)
        .then((data) => {
          const ev = data.event;
          title.value = ev.title;
          description.value = ev.description || "";
          const d = new Date(ev.dateTime);
          if (!isNaN(d.getTime())) {
            const pad = (n) => String(n).padStart(2, "0");
            dateTime.value = d.getFullYear() + "-" + pad(d.getMonth() + 1) + "-" + pad(d.getDate()) +
              "T" + pad(d.getHours()) + ":" + pad(d.getMinutes());
          }
          locationInput.value = ev.location;
          capacity.value = ev.capacity;
        })
        .catch((err) => {
          formError.className = "";
          formError.innerHTML = "";
          formError.appendChild(errorAlert(err.messages || [err.message]));
        });
    }
  }

  // ---------- Router ----------

  function route() {
    const hash = location.hash || "#/";
    const newMatch = hash.match(/^#\/new$/);
    const editMatch = hash.match(/^#\/edit\/(\d+)$/);
    const eventMatch = hash.match(/^#\/event\/(\d+)$/);

    window.scrollTo(0, 0);

    if (newMatch) showEventForm(null);
    else if (editMatch) showEventForm(Number(editMatch[1]));
    else if (eventMatch) showEventDetail(Number(eventMatch[1]));
    else showEventList();
  }

  window.addEventListener("hashchange", route);
  route();
})();
