"""Rebuild the release from the versioned manifest. Never renumber published IDs."""
import colorsys
import json
import math
import sqlite3
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
TYPES = "normal fighting flying poison ground rock bug ghost steel fire water grass electric psychic ice dragon dark fairy".split()


def color(hue, light):
    return tuple(round(255 * c) for c in colorsys.hls_to_rgb(hue % 1, light, .68))


def portrait(row, back, shiny):
    i = row["id"]
    hue = (i * .618 + .43 * shiny) % 1
    image = Image.new("RGBA", (96, 96))
    pen = ImageDraw.Draw(image)
    ink = color(hue, .16)
    skin = color(hue, .47)
    accent = color(hue + .14, .73)
    w, h = 18 + i % 11, 16 + i // 3 % 12
    for side in (-1, 1):
        x = 48 + side * (w - 6)
        pen.ellipse((x-7, 65, x+8, 84), fill=ink)
        tip = 10 + i % 17
        pen.polygon([(x-8, 41), (x+side*(7+i%8), tip), (x+9, 42)], fill=accent, outline=ink)
    bounds = (48-w, 51-h, 48+w, 51+h)
    if i % 3 == 0:
        pen.rounded_rectangle(bounds, radius=8, fill=skin, outline=ink, width=2)
    else:
        pen.ellipse(bounds, fill=skin, outline=ink, width=2)
    for n in range(2 + i % 4):
        x = 42 + n * 3
        pen.polygon([(x, 39), (x+3, 34+i%5), (x+4, 41)], fill=accent)
    if not back:
        for x in (38, 58):
            pen.ellipse((x-3, 47, x+3, 54), fill=ink)
            pen.point((x-1, 48), fill="white")
        pen.arc((44, 53, 52, 60), 10, 170, fill=ink)
    return image


def save_image(image, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path)


def media(row):
    i = row["id"]
    for shiny in (False, True):
        for back in (False, True):
            image = portrait(row, back, shiny)
            variant = "shiny/" if shiny else ""
            side = "back" if back else "front"
            save_image(image, ROOT / f"assets/sprites/{variant}{side}/{i}.png")
            if not back:
                save_image(image.resize((384,384), Image.Resampling.NEAREST), ROOT / f"assets/artwork/{variant}{i}.webp")
    t = np.arange(10000) / 22050
    phase = 2 * math.pi * ((180 + i * 3) * t + (90 + i % 31) * t*t)
    signal = .35 * np.sin(math.pi * t / t[-1])**2 * np.sin(phase + np.sin(t * (24+i%25)))
    path = ROOT / f"assets/cries/{i}.ogg"
    path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(path, signal, 22050, subtype="VORBIS")


def build():
    rows = json.loads((ROOT / "catalog.json").read_text(encoding="utf8"))
    target = ROOT / "catalog.sqlite"
    temp = target.with_suffix(".new")
    temp.unlink(missing_ok=True)
    db = sqlite3.connect(temp)
    db.executescript("""
        PRAGMA foreign_keys=ON;
        CREATE TABLE element(id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL);
        CREATE TABLE creature(id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL, family INTEGER NOT NULL, description TEXT NOT NULL);
        CREATE INDEX by_family ON creature(family,id);
        CREATE TABLE affinity(id INTEGER REFERENCES creature, element INTEGER REFERENCES element, slot INTEGER CHECK(slot IN (1,2)), PRIMARY KEY(id,element), UNIQUE(id,slot));
        CREATE INDEX by_element ON affinity(element,id);
    """)
    for i, name in enumerate(TYPES, 1):
        db.execute("INSERT INTO element VALUES(?,?)", (i,name))
        icon = Image.new("RGBA", (64,64))
        pen = ImageDraw.Draw(icon)
        pen.regular_polygon((32,32,28), 3+i%6, rotation=i*9, fill=color(i/18,.35))
        pen.text((32,32),name[:2].upper(),anchor="mm",fill="white",font_size=18)
        save_image(icon, ROOT / f"assets/types/{name}.png")
    for row in rows:
        db.execute("INSERT INTO creature VALUES(:id,:name,:family,:description)",row)
        for slot, name in enumerate(row["types"],1):
            db.execute("INSERT INTO affinity VALUES(?,?,?)",(row["id"],TYPES.index(name)+1,slot))
        media(row)
    db.commit()
    db.close()
    temp.replace(target)


if __name__ == "__main__":
    build()
