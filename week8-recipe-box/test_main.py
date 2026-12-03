from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_create_and_get_recipe():
    r = client.post(
        "/recipes",
        json={"title": "Pancakes", "ingredients": ["flour", "milk"], "tags": ["breakfast"]},
    )
    assert r.status_code == 200
    rid = r.json()["id"]
    r2 = client.get(f"/recipes/{rid}")
    assert r2.status_code == 200
    assert r2.json()["title"] == "Pancakes"
    assert r2.json()["tags"] == ["breakfast"]


def test_list_recipes():
    client.post("/recipes", json={"title": "Toast"})
    r = client.get("/recipes")
    assert r.status_code == 200
    assert any(rec["title"] == "Toast" for rec in r.json())


def test_unknown_recipe_404():
    r = client.get("/recipes/99999")
    assert r.status_code == 404

def test_tag_filter():
    rid = client.post("/recipes", json={"title":"Salad","tags":["lunch"]}).json()["id"]
    assert any(r["id"] == rid for r in client.get("/recipes", params={"tag":"lunch"}).json())
    assert all("lunch" in r["tags"] for r in client.get("/recipes", params={"tag":"lunch"}).json())

def test_shopping_list():
    a = client.post("/recipes", json={"title":"A","ingredients":["milk","flour"]}).json()["id"]
    b = client.post("/recipes", json={"title":"B","ingredients":["milk","eggs"]}).json()["id"]
    assert client.get("/shopping-list", params={"ids":f"{a},{b}"}).json() == ["milk","flour","eggs"]
    assert client.get("/shopping-list", params={"ids":"invalid"}).status_code == 422

def test_scale_recipe():
    rid = client.post("/recipes", json={"title":"Cake","ingredients":["200 g flour","salt"]}).json()["id"]
    assert client.get(f"/recipes/{rid}/scaled", params={"factor":2}).json()["ingredients"] == ["400 g flour","salt"]
    assert client.get(f"/recipes/{rid}/scaled", params={"factor":0}).status_code == 422
