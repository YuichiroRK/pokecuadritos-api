import os
import json
import sqlite3
from contextlib import closing
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

ROOT = Path(__file__).resolve().parent
BASE = os.getenv("PUBLIC_URL", "http://127.0.0.1:8000").rstrip("/")
DB = ROOT / "catalog.sqlite"
STATS = ("hp", "attack", "defense", "special-attack", "special-defense", "speed")
CHART = json.loads((ROOT / "elements.json").read_text(encoding="utf8"))
app = FastAPI(title="Atlas de criaturas", docs_url=None, redoc_url=None, openapi_url=None)
app.add_middleware(GZipMiddleware, minimum_size=768)


@app.middleware("http")
async def cache(request, call_next):
    if request.method not in {"GET", "HEAD"}:
        return JSONResponse({"detail":"Solo lectura"}, status_code=405, headers={"Allow":"GET, HEAD"})
    response = await call_next(request)
    if response.status_code == 200:
        response.headers["Cache-Control"] = "public, max-age=86400" if request.url.path.startswith("/assets/") else "max-age=300"
    return response


def query(sql, *args):
    with closing(sqlite3.connect(DB.as_uri()+"?mode=ro", uri=True)) as db:
        db.row_factory = sqlite3.Row
        return db.execute(sql, args).fetchall()


def lookup(table, key):
    field = "id" if key.isascii() and key.isdigit() else "name"
    rows = query(f"SELECT * FROM {table} WHERE {field}=?", key.lower())
    if not rows:
        raise HTTPException(404, "Recurso desconocido")
    return rows[0]


def ref(kind, row):
    return {"name":row["name"], "url":f"{BASE}/api/v2/{kind}/{row['id']}/"}


@app.get("/health")
def health():
    query("SELECT id FROM creature LIMIT 1")
    return {"status":"ok"}


@app.get("/version")
def version():
    return {"catalog":"1.0.0"}


@app.get("/api/v2/creature/")
def listing(limit:int=Query(20,ge=1,le=200), offset:int=Query(0,ge=0)):
    total = query("SELECT count(*) FROM creature")[0][0]
    def page(start):
        return f"{BASE}/api/v2/creature/?limit={limit}&offset={start}"
    return {"count":total,"next":page(offset+limit) if offset+limit<total else None,
            "previous":page(max(0,offset-limit)) if offset else None,
            "results":[ref("creature",r) for r in query("SELECT id,name FROM creature ORDER BY id LIMIT ? OFFSET ?",limit,offset)]}


@app.get("/api/v2/creature/{key}")
@app.get("/api/v2/creature/{key}/")
def creature(key:str):
    row = lookup("creature",key)
    i = row["id"]
    assets = BASE+"/assets/"
    types = query("SELECT element.*,slot FROM affinity JOIN element ON element.id=affinity.element WHERE affinity.id=? ORDER BY slot",i)
    sprites = {side+suffix:assets+f"sprites/{variant}{side}/{i}.png" for side in ("front","back") for suffix,variant in (("_default",""),("_shiny","shiny/"))}
    sprites["other"] = {"official-artwork":{"front_default":assets+f"artwork/{i}.webp","front_shiny":assets+f"artwork/shiny/{i}.webp"}}
    return {"id":i,"name":row["name"],"description":row["description"],"sprites":sprites,
            "height":3 + i % 19,"weight":12 + 7 * (i % 49),
            "base_experience":48 + (i-1)%3*45,"capture_rate":180 - (i-1)%3*45,
            "region":{"name":"jardines-de-luma"},"generation":{"name":"primer-brote"},
            "abilities":[{"slot":1,"ability":{"name":"pulso-de-"+types[0]["name"]}}],
            "moves":[{"move":{"name":"eco-de-"+t["name"]}} for t in types],
            "cries":{"latest":assets+f"cries/{i}.ogg","legacy":None},
            "types":[{"slot":t["slot"],"type":ref("type",t)} for t in types],
            "stats":[{"base_stat":40+(i*(j+3)+17*j)%61,"stat":{"name":s,"url":f"{BASE}/api/v2/stat/{j+1}/"}} for j,s in enumerate(STATS)]}


@app.get("/api/v2/stat/{i}/")
def stat(i:int):
    if not 1 <= i <= len(STATS):
        raise HTTPException(404)
    return {"id":i,"name":STATS[i-1]}


@app.get("/api/v2/type/{key}")
@app.get("/api/v2/type/{key}/")
def element(key:str):
    row = lookup("element",key)
    members = query("SELECT creature.id,name,slot FROM affinity JOIN creature ON creature.id=affinity.id WHERE element=? ORDER BY slot,creature.id",row["id"])
    rules = CHART.get(row["name"], {})
    elements = query("SELECT * FROM element ORDER BY id")
    relations = {}
    for rule, label in (("double","double"),("half","half"),("zero","no")):
        relations[label+"_damage_to"] = [ref("type", e) for e in elements if e["name"] in rules.get(rule, [])]
        relations[label+"_damage_from"] = [ref("type", e) for e in elements if row["name"] in CHART.get(e["name"], {}).get(rule, [])]
    return {**row,"damage_relations":relations,"creatures":[{"slot":r["slot"],"creature":ref("creature",r)} for r in members]}


@app.get("/api/v2/species/{key}")
@app.get("/api/v2/species/{key}/")
def species(key:str):
    row = lookup("creature",key)
    return {"id":row["id"],"name":row["name"],"evolution_chain":{"name":str(row["family"]),"url":f"{BASE}/api/v2/evolution-chain/{row['family']}/"}}


@app.get("/api/v2/evolution-chain/{i}")
@app.get("/api/v2/evolution-chain/{i}/")
def chain(i:int):
    children = []
    for row in query("SELECT id,name FROM creature WHERE family=? ORDER BY id DESC",i):
        children = [{"species":ref("species",row),"evolves_to":children}]
    if not children:
        raise HTTPException(404)
    return {"id":i,"chain":children[0]}


app.mount("/assets", StaticFiles(directory=ROOT/"assets"), name="assets")
