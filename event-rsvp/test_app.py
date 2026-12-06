from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from app import create_app


class EventTests(TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.database = Path(temporary.name) / "events.sqlite3"
        self.app = create_app(self.database)
        self.client = self.app.test_client()
        self.fields = dict(title="Workshop", description="Bring a pen", starts_at="2026-12-10T10:00",
                           location="Room 2", capacity="1")
        response = self.client.post("/events/new", data=self.fields)
        self.endpoint = response.headers["Location"]

    def rsvp(self, email, status="yes", client=None):
        return (client or self.client).post(
            self.endpoint + "/rsvp", data=dict(name="Attendee", email=email, status=status)
        )

    def test_create_edit_delete_and_persistence(self):
        client = create_app(self.database).test_client()
        self.assertIn(b"Workshop", client.get("/").data)
        self.assertEqual(client.post(self.endpoint + "/edit", data={**self.fields, "title": "New title"}).status_code, 303)
        self.assertIn(b"New title", self.client.get(self.endpoint).data)
        self.assertEqual(self.client.post(self.endpoint + "/delete").status_code, 303)
        self.assertEqual(client.get(self.endpoint).status_code, 404)

    def test_full_event_allows_update_and_releases_seat(self):
        self.assertEqual(self.rsvp("one@example.com").status_code, 303)
        self.assertEqual(self.rsvp("ONE@example.com").status_code, 303)
        self.assertIn(b"1 / 1", self.client.get(self.endpoint).data)
        rejected = self.rsvp("two@example.com")
        self.assertEqual(rejected.status_code, 409)
        self.assertIn(b"Event full", rejected.data)
        self.assertEqual(self.rsvp("one@example.com", "no").status_code, 303)
        self.assertEqual(self.rsvp("two@example.com").status_code, 303)

    def test_concurrent_rsvps_only_one_gets_final_seat(self):
        def request(email):
            return self.rsvp(email, client=self.app.test_client()).status_code

        with ThreadPoolExecutor(max_workers=2) as executor:
            statuses = list(executor.map(request, ["one@example.com", "two@example.com"]))
        self.assertEqual(sorted(statuses), [303, 409])

    def test_capacity_cannot_drop_below_attendance(self):
        self.client.post(self.endpoint + "/edit", data={**self.fields, "capacity": 2})
        self.rsvp("one@example.com")
        self.rsvp("two@example.com")
        response = self.client.post(self.endpoint + "/edit", data=self.fields)
        self.assertEqual(response.status_code, 400)
        self.assertIn(b"2 / 2", self.client.get(self.endpoint).data)

    def test_bad_fields_return_errors(self):
        self.assertEqual(self.rsvp("invalid").status_code, 400)
        bad_fields = {**self.fields, "capacity": "0"}
        self.assertEqual(self.client.post("/events/new", data=bad_fields).status_code, 400)

    def test_invalid_rsvp_preserves_form_values(self):
        response = self.client.post(self.endpoint + "/rsvp", data={
            "name": "Jamie", "email": "typo", "status": "no",
        })
        self.assertEqual(response.status_code, 400)
        self.assertIn(b'value="Jamie"', response.data)
        self.assertIn(b'value="typo"', response.data)
        self.assertIn(b'value="no" selected', response.data)

    def test_noncanonical_dates_are_rejected(self):
        fields = {**self.fields, "starts_at": "2026-1-2T03:04"}
        response = self.client.post("/events/new", data=fields)
        self.assertEqual(response.status_code, 400)
