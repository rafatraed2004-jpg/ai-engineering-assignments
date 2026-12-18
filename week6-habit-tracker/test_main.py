from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_create_and_list_habit():
    r = client.post("/habits", json={"name": "Read 20 minutes"})
    assert r.status_code == 200
    hid = r.json()["id"]
    r2 = client.get("/habits")
    assert r2.status_code == 200
    assert any(h["id"] == hid for h in r2.json())


def test_checkin_flow():
    hid = client.post("/habits", json={"name": "Stretch"}).json()["id"]
    r = client.post(f"/habits/{hid}/checkin", json={"day": "2026-09-22"})
    assert r.status_code == 200
    r2 = client.get(f"/habits/{hid}/checkins")
    assert r2.json() == ["2026-09-22"]


def test_checkin_unknown_habit_404():
    r = client.post("/habits/99999/checkin", json={"day": "2026-09-22"})
    assert r.status_code == 404


def test_blank_name():
    assert client.post("/habits", json={"name": "  "}).status_code == 422


def test_invalid_date():
    hid = client.post("/habits", json={"name": "Walk"}).json()["id"]
    assert (
        client.post(f"/habits/{hid}/checkin", json={"day": "2026-02-30"}).status_code
        == 422
    )


def test_noncanonical_date():
    hid = client.post("/habits", json={"name": "Walk"}).json()["id"]
    r = client.post(f"/habits/{hid}/checkin", json={"day": "2026-W01-1"})
    assert r.status_code == 422
    assert r.json()["detail"] == "day must be YYYY-MM-DD"


def test_leap_day_validation_preserves_only_valid_checkins():
    habit = client.post("/habits", json={"name": "Walk"})
    assert habit.status_code == 200
    path = f"/habits/{habit.json()['id']}"

    invalid = client.post(f"{path}/checkin", json={"day": "2023-02-29"})
    assert invalid.status_code == 422
    assert invalid.json()["detail"] == "day must be YYYY-MM-DD"
    valid = client.post(f"{path}/checkin", json={"day": "2024-02-29"})
    assert valid.status_code == 200
    assert client.get(f"{path}/checkins").json() == ["2024-02-29"]
