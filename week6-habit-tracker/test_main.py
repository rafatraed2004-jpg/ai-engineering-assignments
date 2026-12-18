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


def test_weekly_summary():
    from datetime import date, timedelta

    today = date.today()
    hid = client.post("/habits", json={"name": "Walk"}).json()["id"]
    for day in (
        today,
        today - timedelta(days=6),
        today - timedelta(days=7),
        today + timedelta(days=1),
    ):
        assert (
            client.post(
                f"/habits/{hid}/checkin", json={"day": day.isoformat()}
            ).status_code
            == 200
        )
    assert client.get(f"/habits/{hid}/summary").json() == {"count": 2}


def test_summary_unknown():
    assert client.get("/habits/99999/summary").status_code == 404


def test_summary_isolated_by_habit():
    from datetime import date

    a = client.post("/habits", json={"name": "Walk"}).json()["id"]
    b = client.post("/habits", json={"name": "Read"}).json()["id"]
    assert (
        client.post(
            f"/habits/{b}/checkin", json={"day": date.today().isoformat()}
        ).status_code
        == 200
    )
    assert client.get(f"/habits/{a}/summary").json() == {"count": 0}


def test_summary_excludes_malformed_legacy_checkins(tmp_path, monkeypatch):
    from contextlib import closing
    from datetime import date, timedelta

    import main

    monkeypatch.setattr(main, "DB_PATH", tmp_path / "habits.db")
    main.init_db()
    habit_id = client.post("/habits", json={"name": "Walk"}).json()["id"]
    day = (date.today() - timedelta(days=1)).isoformat()
    with closing(main.get_db()) as conn, conn:
        conn.executemany(
            "INSERT INTO checkins (habit_id, day) VALUES (?, ?)",
            [(habit_id, day), (habit_id, day + "T12:00:00")],
        )

    assert client.get(f"/habits/{habit_id}/summary").json() == {"count": 1}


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


def test_summary_counts_two_checkins_on_the_same_day():
    from datetime import date

    habit = client.post("/habits", json={"name": "Drink water"})
    assert habit.status_code == 200
    path = f"/habits/{habit.json()['id']}"
    today = date.today().isoformat()
    for _ in range(2):
        checkin = client.post(f"{path}/checkin", json={"day": today})
        assert checkin.status_code == 200

    assert client.get(f"{path}/summary").json() == {"count": 2}
