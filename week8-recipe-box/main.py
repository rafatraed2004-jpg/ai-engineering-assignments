"""Recipe Box — starter app for Week 8.

A tiny FastAPI service for recipes and tags, with a static frontend. Use it as the
playground for concurrent multi-agent work and a generator-critic loop.

Run:
    pip install -r requirements.txt
    uvicorn main:app --reload
    # open http://localhost:8000/
Test:
    pytest
"""
import json
import re
import sqlite3
from contextlib import closing
from decimal import MAX_EMAX, MIN_EMIN, Decimal, DecimalException, Underflow, localcontext
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from pydantic import BaseModel

BASE = Path(__file__).parent
DB_PATH = BASE / "recipes.db"
INGREDIENT_QUANTITY = re.compile(r"^(\s*)([0-9]+(?:/[0-9]+|\.[0-9]+)?)(?=\s|$)")
QUANTITY_CONTINUATION = re.compile(r"^\s+(?:(?:[0-9]+\s*)?[/⁄]|[-–]\s*[0-9])")
MIN_QUANTITY_EXPONENT = -324
MAX_QUANTITY_EXPONENT = 308

app = FastAPI(title="Recipe Box")


def get_db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with closing(get_db()) as conn:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS recipes (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                title       TEXT NOT NULL,
                ingredients TEXT NOT NULL,  -- JSON list of strings
                tags        TEXT NOT NULL   -- JSON list of strings
            )"""
        )
        conn.commit()


init_db()


class RecipeIn(BaseModel):
    title: str
    ingredients: list[str] = []
    tags: list[str] = []


def _row_to_recipe(row: sqlite3.Row) -> dict:
    return {
        "id": row["id"],
        "title": row["title"],
        "ingredients": json.loads(row["ingredients"]),
        "tags": json.loads(row["tags"]),
    }


@app.get("/")
def index():
    return FileResponse(BASE / "static" / "index.html")


@app.get("/shopping-list")
def shopping_list(ids: str) -> list[str]:
    try:
        recipe_ids = list(dict.fromkeys(int(part) for part in ids.split(",")))
        if any(not 0 < recipe_id < 2**63 for recipe_id in recipe_ids):
            raise ValueError
    except ValueError:
        raise HTTPException(status_code=422, detail="ids must be comma-separated positive recipe IDs") from None

    ingredients = {}
    with closing(get_db()) as conn:
        for recipe_id in recipe_ids:
            row = conn.execute("SELECT ingredients FROM recipes WHERE id = ?", (recipe_id,)).fetchone()
            if row is None:
                raise HTTPException(status_code=404, detail="unknown recipe")
            ingredients.update(dict.fromkeys(json.loads(row["ingredients"])))
    return list(ingredients)


@app.post("/recipes")
def create_recipe(recipe: RecipeIn):
    with closing(get_db()) as conn:
        cur = conn.execute(
            "INSERT INTO recipes (title, ingredients, tags) VALUES (?, ?, ?)",
            (recipe.title, json.dumps(recipe.ingredients), json.dumps(recipe.tags)),
        )
        conn.commit()
        rid = cur.lastrowid
    return {"id": rid, **recipe.model_dump()}


@app.get("/recipes")
def list_recipes(tag: str | None = None):
    with closing(get_db()) as conn:
        rows = conn.execute("SELECT * FROM recipes ORDER BY id").fetchall()
    recipes = [_row_to_recipe(row) for row in rows]
    if tag is None:
        return recipes
    return [recipe for recipe in recipes if tag in recipe["tags"]]


@app.get("/recipes/{recipe_id}")
def get_recipe(recipe_id: int):
    with closing(get_db()) as conn:
        row = conn.execute("SELECT * FROM recipes WHERE id = ?", (recipe_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="unknown recipe")
    return _row_to_recipe(row)


def _scale_ingredient(ingredient: str, factor: Decimal) -> str:
    quantity = INGREDIENT_QUANTITY.match(ingredient)
    if quantity is None:
        return ingredient

    leading_space, amount = quantity.groups()
    suffix = ingredient[quantity.end():]
    if QUANTITY_CONTINUATION.match(suffix):
        # Mixed fractions, spaced fractions, and ranges are outside this format.
        return ingredient

    numerator, separator, denominator = amount.partition("/")
    value = Decimal(numerator)
    divisor = Decimal(denominator) if separator else Decimal(1)
    if divisor.is_zero():
        return ingredient

    range_error = "scaled quantity is outside the supported range"
    with localcontext() as context:
        # Keep every input digit through multiplication and allow for a terminating
        # fraction to have more decimal places than its denominator has digits.
        context.prec = max(
            28,
            len(value.as_tuple().digits)
            + len(factor.as_tuple().digits)
            + 4 * len(denominator),
        )
        context.Emax = MAX_EMAX
        context.Emin = MIN_EMIN
        context.traps[Underflow] = True
        try:
            scaled = value * factor / divisor
        except DecimalException as error:
            raise HTTPException(status_code=422, detail=range_error) from error

    if scaled.is_zero():
        return f"{leading_space}0{suffix}"
    if not MIN_QUANTITY_EXPONENT <= scaled.adjusted() <= MAX_QUANTITY_EXPONENT:
        raise HTTPException(status_code=422, detail=range_error)

    formatted = format(scaled, "f")
    if "." in formatted:
        formatted = formatted.rstrip("0").rstrip(".")
    return f"{leading_space}{formatted}{suffix}"


@app.get("/recipes/{recipe_id}/scaled")
def scale_recipe(
    recipe_id: int,
    factor: Annotated[Decimal, Query(gt=0, allow_inf_nan=False)],
):
    recipe = get_recipe(recipe_id)
    recipe["ingredients"] = [
        _scale_ingredient(item, factor) for item in recipe["ingredients"]
    ]
    return recipe
