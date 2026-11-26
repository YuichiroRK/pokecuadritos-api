from urllib.parse import urlsplit
from itertools import combinations
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_grid_and_links():
    pairs = set()
    page = "/api/v2/creature/?limit=100"
    seen = set()
    while page:
        data = client.get(page).json()
        for ref in data["results"]:
            c = client.get(urlsplit(ref["url"]).path).json()
            assert c["id"] not in seen
            seen.add(c["id"])
            types = sorted(t["type"]["name"] for t in c["types"])
            pairs.add(tuple(types))
            assert len(c["stats"]) == 6
            for url in [c["cries"]["latest"],c["sprites"]["back_shiny"],c["sprites"]["other"]["official-artwork"]["front_default"]]:
                assert client.get(urlsplit(url).path).status_code == 200
        page = urlsplit(data["next"]).path+"?"+urlsplit(data["next"]).query if data["next"] else None
    assert len(seen) == 171
    elements = [client.get(f"/api/v2/type/{i}").json() for i in range(1,19)]
    assert all(e["creatures"] for e in elements)
    assert set(combinations(sorted(e["name"] for e in elements),2)) <= pairs


def test_evolution_and_errors():
    species = client.get("/api/v2/species/albebris").json()
    root = client.get(urlsplit(species["evolution_chain"]["url"]).path).json()["chain"]
    assert root["species"]["name"] == "albebris"
    assert len(root["evolves_to"]) == 1
    assert client.get("/api/v2/creature/missing").status_code == 404
    assert client.get("/api/v2/creature/?limit=-1").status_code == 422
    assert client.get("/health").json()["status"] == "ok"
