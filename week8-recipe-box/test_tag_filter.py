from fastapi.testclient import TestClient

import main


def test_filters_recipes_by_full_tag_and_preserves_default_listing(monkeypatch, tmp_path):
    monkeypatch.setattr(main, "DB_PATH", tmp_path / "recipes.db")
    main.init_db()
    client = TestClient(main.app)

    first = client.post(
        "/recipes", json={"title": "Pancakes", "tags": ["sweet", "breakfast"]}
    ).json()
    other = client.post(
        "/recipes", json={"title": "Sandwich", "tags": ["breakfast-for-lunch"]}
    ).json()
    untagged = client.post("/recipes", json={"title": "Toast"}).json()
    last = client.post(
        "/recipes", json={"title": "Oatmeal", "tags": ["breakfast"]}
    ).json()

    response = client.get("/recipes", params={"tag": "breakfast"})
    assert response.status_code == 200
    assert response.json() == [first, last]
    assert client.get("/recipes", params={"tag": "dinner"}).json() == []
    assert client.get("/recipes").json() == [first, other, untagged, last]
