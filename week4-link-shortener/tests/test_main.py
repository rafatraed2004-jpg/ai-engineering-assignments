from fastapi.testclient import TestClient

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
