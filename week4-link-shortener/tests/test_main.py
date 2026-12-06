import sqlite3
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing

from fastapi.testclient import TestClient

import main
from main import app

client = TestClient(app)


def test_shorten_and_redirect():
    r = client.post("/shorten", json={"url": "https://example.com"})
    assert r.status_code == 200
    code = r.json()["code"]
    assert code
    r2 = client.get(f"/{code}", follow_redirects=False)
    assert r2.status_code == 307
    assert r2.headers["location"] == "https://example.com"


def test_rejects_bad_url():
    r = client.post("/shorten", json={"url": "ftp://nope"})
    assert r.status_code == 400


def test_unknown_code_404():
    r = client.get("/does-not-exist", follow_redirects=False)
    assert r.status_code == 404

def test_click_counter():
    url = "https://example.org"
    code = client.post("/shorten", json={"url": url}).json()["code"]
    assert client.get(f"/stats/{code}").json() == {"url": url, "clicks": 0}
    for _ in range(2):
        assert client.get(f"/{code}", follow_redirects=False).status_code == 307
    assert client.get(f"/stats/{code}").json()["clicks"] == 2

def test_stats_unknown():
    assert client.get("/stats/not-a-real-code").status_code == 404


def test_existing_links_survive_concurrent_initialization(tmp_path, monkeypatch):
    path = tmp_path / "old-links.db"
    with closing(sqlite3.connect(path)) as conn, conn:
        conn.executescript(
            "CREATE TABLE links (id INTEGER PRIMARY KEY, code TEXT UNIQUE, url TEXT NOT NULL);"
            "INSERT INTO links VALUES (1, 'old', 'https://example.org');"
        )
    monkeypatch.setattr(main, "DB_PATH", path)

    with ThreadPoolExecutor(max_workers=2) as pool:
        first = pool.submit(main.init_db)
        second = pool.submit(main.init_db)
        first.result()
        second.result()

    assert client.get("/stats/old").json() == {"url": "https://example.org", "clicks": 0}
    client.get("/old", follow_redirects=False)
    assert client.get("/stats/old").json() == {"url": "https://example.org", "clicks": 1}
