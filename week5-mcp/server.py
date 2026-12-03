"""Data Explorer — MCP server skeleton for Week 5.

Wraps an open country dataset and exposes it to an agent as MCP tools over STDIO.
One tool is implemented as a worked example; finish the second (and improve error
handling) to complete the assignment.

Data source: the open `mledoze/countries` dataset (the data REST Countries was built
on), served as one JSON file from GitHub. No API key. It is fetched over HTTPS on the
first call and cached in memory, so HTTP errors and timeouts are still real failure
modes your tools must handle.

Setup:
    pip install -r requirements.txt
Run (STDIO) — register this command in your MCP client (e.g. Claude Desktop / an IDE):
    python server.py
"""
import httpx
from mcp.server.fastmcp import FastMCP

DATA_URL = "https://raw.githubusercontent.com/mledoze/countries/master/countries.json"
# Each country has a 3-letter `cca3` code; its flag lives at this URL.
FLAG_URL = "https://raw.githubusercontent.com/mledoze/countries/master/data/{cca3}.svg"

mcp = FastMCP("data-explorer")

_countries: list[dict] | None = None  # in-memory cache of the dataset


def load_countries() -> list[dict]:
    """Download the dataset once and cache it. Raises httpx.HTTPError on failure."""
    global _countries
    if _countries is None:
        resp = httpx.get(DATA_URL, timeout=30, follow_redirects=True)
        resp.raise_for_status()
        data = resp.json()
        if not isinstance(data, list) or not all(isinstance(c, dict) and isinstance(c.get("name"), dict) and isinstance(c["name"].get("common"), str) and isinstance(c["name"].get("official"), str) for c in data):
            raise ValueError("invalid country dataset")
        _countries = data
    return _countries


@mcp.tool()
def search_countries(query: str, limit: int = 5) -> list[dict]:
    """Search countries by name. Returns a list of {name, capital, region, subregion}.

    This tool is a WORKED EXAMPLE — study how it validates input, fetches the data,
    handles errors, and returns model-friendly data.
    """
    if not isinstance(query, str) or not query.strip():
        return [{"error": "query must not be empty"}]
    if not isinstance(limit, int) or isinstance(limit, bool) or not 1 <= limit <= 50:
        return [{"error": "limit must be between 1 and 50"}]
    try:
        countries = load_countries()
    except httpx.TimeoutException:
        return [{"error": "upstream request timed out"}]
    except (httpx.HTTPError, ValueError):
        return [{"error": "unable to load country dataset"}]

    q = query.strip().lower()
    matches = [
        c for c in countries
        if q in c["name"]["common"].lower() or q in c["name"]["official"].lower()
    ]
    # No matches is not an error: return an empty list.
    results = []
    for c in matches[:limit]:
        results.append(
            {
                "name": c["name"]["common"],
                "capital": (c.get("capital") or [None])[0],
                "region": c.get("region"),
                "subregion": c.get("subregion"),
            }
        )
    return results


# TODO: Implement a SECOND tool, get_country_details(name), returning currencies,
# languages, borders, and the flag URL. Reuse the error-handling pattern above.
# Useful fields on each country record:
#   c["currencies"]  -> {"EUR": {"name": "Euro", "symbol": "€"}, ...}
#   c["languages"]   -> {"deu": "German", ...}
#   c["borders"]     -> ["AUT", "BEL", ...]   (cca3 codes of neighbours)
#   c["cca3"]        -> "DEU"                  (use FLAG_URL.format(cca3=...))
# @mcp.tool()
# def get_country_details(name: str) -> dict:
#     ...


@mcp.tool()
def get_country_details(name: str) -> dict:
    """Return currencies, languages, borders and flag URL for a country."""
    if not isinstance(name, str) or not name.strip():
        return {"error": "name must not be empty"}
    try:
        countries = load_countries()
    except httpx.TimeoutException:
        return {"error": "upstream request timed out"}
    except (httpx.HTTPError, ValueError):
        return {"error": "unable to load country dataset"}
    q = name.strip().casefold()
    for c in countries:
        if q in (c["name"]["common"].casefold(), c["name"]["official"].casefold()):
            return {"name": c["name"]["common"], "currencies": c.get("currencies") or {},
                    "languages": c.get("languages") or {}, "borders": c.get("borders") or [],
                    "flag_url": FLAG_URL.format(cca3=c["cca3"].lower()) if c.get("cca3") else None}
    return {"error": "country not found"}


if __name__ == "__main__":
    mcp.run()
