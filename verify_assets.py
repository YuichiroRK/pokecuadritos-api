"""Generate or verify the per-file provenance ledger before publishing."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def inventory():
    files = sorted(p for p in (ROOT / "assets").rglob("*") if p.is_file())
    return [{"file": p.relative_to(ROOT).as_posix(),
             "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
             "source": "build_catalog.py", "origin": "project-generated"}
            for p in files]


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    ledger = ROOT / "asset-provenance.json"
    if args.write:
        ledger.write_text(json.dumps(inventory(), indent=2)+"\n", encoding="utf8")
    elif json.loads(ledger.read_text(encoding="utf8")) != inventory():
        raise SystemExit("El registro de archivos y procedencia difiere de los recursos")

