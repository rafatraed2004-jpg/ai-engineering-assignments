import pytest
from fastapi.testclient import TestClient

import main


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(main, "DB_PATH", tmp_path / "recipes.db")
    main.init_db()
    with TestClient(main.app) as client:
        yield client


def create_recipe(client, title, ingredients):
    response = client.post("/recipes", json={"title": title, "ingredients": ingredients})
    assert response.status_code == 200
    return response.json()["id"]


def test_shopping_list_deduplicates_in_request_order(client):
    pancakes = create_recipe(client, "Pancakes", ["flour", "milk", "flour"])
    coffee = create_recipe(client, "Coffee", ["coffee", "milk"])

    response = client.get("/shopping-list", params={"ids": f"{coffee}, {pancakes},{coffee}"})

    assert response.status_code == 200
    assert response.json() == ["coffee", "milk", "flour"]


def test_shopping_list_from_recipe_without_ingredients(client):
    recipe_id = create_recipe(client, "Empty", [])
    response = client.get("/shopping-list", params={"ids": str(recipe_id)})
    assert response.status_code == 200
    assert response.json() == []


def test_shopping_list_rejects_unknown_recipe(client):
    recipe_id = create_recipe(client, "Coffee", ["coffee"])
    response = client.get("/shopping-list", params={"ids": f"{recipe_id},{recipe_id + 1}"})
    assert response.status_code == 404


@pytest.mark.parametrize("ids", ["", "1,", "1,,2", "a", "0", "-1", str(2**63)])
def test_shopping_list_rejects_invalid_ids(client, ids):
    response = client.get("/shopping-list", params={"ids": ids})
    assert response.status_code == 422
