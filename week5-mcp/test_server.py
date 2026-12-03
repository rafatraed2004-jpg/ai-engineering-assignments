import httpx
import server

def test_tools(monkeypatch):
    data = [{"name": {"common": "Germany", "official": "Federal Republic of Germany"}, "cca3": "DEU", "capital": ["Berlin"], "currencies": {"EUR": {"name": "Euro"}}, "languages": {"deu": "German"}, "borders": ["FRA"]}]
    monkeypatch.setattr(server, "_countries", data)
    assert server.search_countries("germ")[0]["capital"] == "Berlin"
    assert server.get_country_details("Germany")["borders"] == ["FRA"]
    assert server.get_country_details("missing")["error"]
    assert server.search_countries(" ")[0]["error"]
    assert server.search_countries("germ", 0)[0]["error"]

def test_timeout(monkeypatch):
    def fail():
        raise httpx.ReadTimeout("test")
    monkeypatch.setattr(server, "load_countries", fail)
    assert "timed out" in server.search_countries("Germany")[0]["error"]
    assert "timed out" in server.get_country_details("Germany")["error"]
