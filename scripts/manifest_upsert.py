#!/usr/bin/env python3
"""Acrescenta ou substitui entradas em manifest.json (pelo `id`).

    python3 -I scripts/manifest_upsert.py <entradas.json>

<entradas.json> é uma lista de entradas no formato do README. Mantém a ordem
das existentes, junta as novas no fim, e actualiza `updatedAt`.
"""
import datetime
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main(path):
    mf_path = os.path.join(ROOT, "manifest.json")
    mf = json.load(open(mf_path, encoding="utf-8"))
    new = json.load(open(path, encoding="utf-8"))
    by_id = {it["id"]: i for i, it in enumerate(mf["items"])}
    for e in new:
        assert re.fullmatch(r"[a-z0-9][a-z0-9-]{0,80}", e["id"]), e["id"]
        for lang, rel in (e.get("files") or {}).items():
            assert os.path.exists(os.path.join(ROOT, rel)), rel
        if e.get("cover") and not e["cover"].startswith("http"):
            assert os.path.exists(os.path.join(ROOT, e["cover"])), e["cover"]
        if e["id"] in by_id:
            mf["items"][by_id[e["id"]]] = e
        else:
            by_id[e["id"]] = len(mf["items"])
            mf["items"].append(e)
    mf["updatedAt"] = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with open(mf_path, "w", encoding="utf-8") as f:
        json.dump(mf, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"manifest: {len(mf['items'])} entradas")


if __name__ == "__main__":
    main(sys.argv[1])
