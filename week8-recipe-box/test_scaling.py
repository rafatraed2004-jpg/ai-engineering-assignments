import pytest
from fastapi.testclient import TestClient

from main import app


client = TestClient(app)


@pytest.fixture
def recipe():
    response = client.post(
        "/recipes",
        json={
            "title": "Scaling example",
            "ingredients": ["200 g flour", "2.5 cups milk", "2 eggs", "salt to taste"],
            "tags": ["breakfast"],
        },
    )
    assert response.status_code == 200
    return response.json()


def test_scale_quantities_without_changing_the_saved_recipe(recipe):
    url = f"/recipes/{recipe['id']}"
    response = client.get(f"{url}/scaled", params={"factor": 2})

    assert response.status_code == 200
    assert response.json() == {
        **recipe,
        "ingredients": ["400 g flour", "5 cups milk", "4 eggs", "salt to taste"],
    }
    assert client.get(url).json() == recipe


def test_fractional_batch_size(recipe):
    response = client.get(f"/recipes/{recipe['id']}/scaled", params={"factor": 0.5})

    assert response.status_code == 200
    assert response.json()["ingredients"] == ["100 g flour", "1.25 cups milk", "1 eggs", "salt to taste"]


def test_simple_ingredient_fraction_and_unsupported_quantities():
    unsupported = [
        "1/0 cup oil",
        "1/2/3 tsp salt",
        "1 / 2 cup cream",
        "1 1/2 cups water",
        "2 - 3 eggs",
    ]
    response = client.post(
        "/recipes", json={"title": "Fractions", "ingredients": ["  1/2 cup milk", *unsupported]}
    )
    assert response.status_code == 200
    recipe_id = response.json()["id"]

    scaled = client.get(f"/recipes/{recipe_id}/scaled", params={"factor": 3})

    assert scaled.status_code == 200
    assert scaled.json()["ingredients"] == ["  1.5 cup milk", *unsupported]


def test_large_integer_stays_exact():
    ingredient = "9007199254740993 g flour"
    response = client.post(
        "/recipes", json={"title": "Bulk recipe", "ingredients": [ingredient]}
    )
    assert response.status_code == 200
    recipe_id = response.json()["id"]

    scaled = client.get(f"/recipes/{recipe_id}/scaled", params={"factor": "1"})

    assert scaled.status_code == 200
    assert scaled.json()["ingredients"] == [ingredient]


def test_tiny_quantity_is_preserved_or_rejected_at_the_range_boundary():
    response = client.post(
        "/recipes", json={"title": "Small batch", "ingredients": ["0.000001 tsp salt"]}
    )
    assert response.status_code == 200
    url = f"/recipes/{response.json()['id']}/scaled"

    supported = client.get(url, params={"factor": "1e-318"})
    unsupported = client.get(url, params={"factor": "1e-319"})

    assert supported.status_code == 200
    assert supported.json()["ingredients"] == ["0." + "0" * 323 + "1 tsp salt"]
    assert unsupported.status_code == 422
    assert unsupported.json() == {"detail": "scaled quantity is outside the supported range"}


@pytest.mark.parametrize("factor", ["0", "-1", "no", "inf", "nan", "1e308"])
def test_invalid_factor_or_overflow(recipe, factor):
    response = client.get(f"/recipes/{recipe['id']}/scaled", params={"factor": factor})

    assert response.status_code == 422


def test_scale_unknown_recipe():
    response = client.get("/recipes/99999/scaled", params={"factor": 2})

    assert response.status_code == 404
