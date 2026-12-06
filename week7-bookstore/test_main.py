import pytest
import requests
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_search_books():
    r = client.get("/books", params={"q": "Python"})
    assert r.status_code == 200
    assert any("Python" in b["title"] for b in r.json())


def test_get_book():
    r = client.get("/books/1")
    assert r.status_code == 200
    assert "title" in r.json()


def test_add_and_list_reviews():
    client.post("/reviews", json={"book_id": 1, "text": "Great read"})
    r = client.get("/reviews/1")
    assert r.status_code == 200
    assert "Great read" in r.json()

def test_search_treats_apostrophe_as_data():
    r = client.get("/books", params={"q": "O'Reilly"})
    assert r.status_code == 200
    assert r.json() == []


def test_summary_separates_review_data(monkeypatch):
    def model_response(url, *, json: dict, timeout):
        assert json["system"]
        assert json["prompt"] == '{"review_text": "I enjoyed the clear examples."}'

        class Response:
            def raise_for_status(self):
                pass

            def json(self):
                return {"response": "The reader liked the clear examples."}

        return Response()

    monkeypatch.setattr("main.requests.post", model_response)
    response = client.post("/summarize-review", json={"text": "I enjoyed the clear examples."})
    assert response.status_code == 200
    assert response.json() == {"summary": "The reader liked the clear examples."}


def test_summary_rejects_unexpected_model_output(monkeypatch):
    class Response:
        def raise_for_status(self):
            pass

        def json(self):
            return {"response": ["unexpected type"]}

    monkeypatch.setattr("main.requests.post", lambda *args, **kwargs: Response())
    response = client.post("/summarize-review", json={"text": "The book was helpful."})
    assert response.status_code == 502
    assert response.json() == {"detail": "Invalid summary response"}


@pytest.mark.parametrize("output", ["", "The pacing was strong.\rThe ending was abrupt.", "x" * 501])
def test_summary_falls_back_for_out_of_contract_text(monkeypatch, output):
    class Response:
        def raise_for_status(self):
            pass

        def json(self):
            return {"response": output}

    monkeypatch.setattr("main.requests.post", lambda *args, **kwargs: Response())
    response = client.post("/summarize-review", json={"text": "The book was helpful."})
    assert response.status_code == 200
    assert response.json() == {"summary": "No review content."}


def test_summary_hides_upstream_failure_details(monkeypatch):
    def fail(*args, **kwargs):
        raise requests.Timeout("internal backend details")

    monkeypatch.setattr("main.requests.post", fail)
    response = client.post("/summarize-review", json={"text": "The book was helpful."})
    assert response.status_code == 503
    assert response.json() == {"detail": "Review summarizer unavailable"}
