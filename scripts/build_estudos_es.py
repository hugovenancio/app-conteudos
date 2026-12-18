#!/usr/bin/env python3
"""Gera os estudos em espanhol a partir dos rascunhos traduzidos.

    python3 -I scripts/build_estudos_es.py [pt_id …]

Rascunhos: scripts/estudos-es/<pt_id>.json — mesma forma que
src/data/studies/<pt_id>.json da app (Study), já traduzidos. Saída:
estudos/<pt_id>-es/es-v1.json (id "<pt_id>-es", language "es").

Citações bíblicas: no texto, «{{RV:Juan 3:16}}» é trocado pelo texto da
Reina-Valera 1909 (biblias/rv1909). Num segmento `memory`, "text": "{{RV}}"
recebe o texto da sua `reference`. Assim as citações usam a mesma tradução
que a Bíblia em espanhol da app.
"""
import glob
import json
import os
import re
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

NAMES_ES = ["Génesis", "Éxodo", "Levítico", "Números", "Deuteronomio", "Josué", "Jueces", "Rut",
            "1 Samuel", "2 Samuel", "1 Reyes", "2 Reyes", "1 Crónicas", "2 Crónicas", "Esdras",
            "Nehemías", "Ester", "Job", "Salmos", "Proverbios", "Eclesiastés", "Cantares", "Isaías",
            "Jeremías", "Lamentaciones", "Ezequiel", "Daniel", "Oseas", "Joel", "Amós", "Abdías",
            "Jonás", "Miqueas", "Nahúm", "Habacuc", "Sofonías", "Hageo", "Zacarías", "Malaquías",
            "Mateo", "Marcos", "Lucas", "Juan", "Hechos", "Romanos", "1 Corintios", "2 Corintios",
            "Gálatas", "Efesios", "Filipenses", "Colosenses", "1 Tesalonicenses", "2 Tesalonicenses",
            "1 Timoteo", "2 Timoteo", "Tito", "Filemón", "Hebreos", "Santiago", "1 Pedro", "2 Pedro",
            "1 Juan", "2 Juan", "3 Juan", "Judas", "Apocalipsis"]
ALIASES = {"salmo": 18, "cantar de los cantares": 21}
ABBREV_ES = ["Gn", "Éx", "Lv", "Nm", "Dt", "Jos", "Jue", "Rt", "1 S", "2 S", "1 R", "2 R", "1 Cr",
             "2 Cr", "Esd", "Neh", "Est", "Job", "Sal", "Pr", "Ec", "Cnt", "Is", "Jer", "Lm", "Ez",
             "Dn", "Os", "Jl", "Am", "Abd", "Jon", "Mi", "Nah", "Hab", "Sof", "Hag", "Zac", "Mal",
             "Mt", "Mr", "Lc", "Jn", "Hch", "Ro", "1 Co", "2 Co", "Gá", "Ef", "Fil", "Col", "1 Ts",
             "2 Ts", "1 Ti", "2 Ti", "Tit", "Flm", "He", "Stg", "1 P", "2 P", "1 Jn", "2 Jn", "3 Jn",
             "Jud", "Ap"]


def key(s):
    s = unicodedata.normalize("NFD", s.lower())
    return re.sub(r"[\u0300-\u036f]", "", s).strip()


BOOK = {key(n): i for i, n in enumerate(NAMES_ES)}
BOOK.update({key(a): i for i, a in enumerate(ABBREV_ES)})
BOOK.update(ALIASES)
_bible = {}


def book(i):
    if i not in _bible:
        _bible[i] = json.load(open(os.path.join(ROOT, f"biblias/rv1909/{i}-v1.json"), encoding="utf-8"))
    return _bible[i]


def parse_ref(ref):
    """«Juan 3:16», «Mateo 5:3-12», «Juan 4:21, 23», «Salmos 23» → (livro, cap, [versículos])."""
    m = re.fullmatch(r"\s*((?:[123]\s)?[^\d:]+?)\s+(\d+)(?::([\d\s,\-–]+))?\s*", ref)
    if not m:
        raise ValueError(f"referência inválida: {ref!r}")
    b = BOOK.get(key(m.group(1)))
    if b is None:
        raise ValueError(f"livro desconhecido: {ref!r}")
    ch = m.group(2)
    if b in (30, 56, 62, 63, 64) and not m.group(3):  # «Judas 21»
        ch, verses = "1", [int(m.group(2))]
    elif not m.group(3):
        verses = list(range(1, len(book(b)[ch]) + 1))
    else:
        verses = []
        for part in m.group(3).split(","):
            part = part.strip()
            if not part:
                continue
            if re.search(r"[-–]", part):
                a, z = re.split(r"\s*[-–]\s*", part)
                verses += list(range(int(a), int(z) + 1))
            else:
                verses.append(int(part))
    chap = book(b).get(ch)
    if chap is None:
        raise ValueError(f"capítulo inexistente: {ref!r}")
    for v in verses:
        if v < 1 or v > len(chap):
            raise ValueError(f"versículo inexistente: {ref!r}")
    return b, ch, verses


_titles = None


def verse_text(b, ch, v):
    global _titles
    t = book(b)[ch][v - 1]
    if b == 18 and v == 1:
        # Os títulos dos Salmos vêm no v. 1; numa citação não fazem falta.
        if _titles is None:
            _titles = json.load(open(os.path.join(ROOT, "scripts", "rv1909-titulos-salmos.json"), encoding="utf-8"))
        title = (_titles.get(ch) or "").rstrip("¡¿ ")
        if title and t.startswith(title):
            t = t[len(title):].strip()
            t = t[:1].upper() + t[1:]
    if b == 18 and ch == "119" and (v - 1) % 8 == 0:
        # Letras hebraicas do acróstico («Aleph.», «Beth», …) no início de cada estrofe.
        t = re.sub(r"^[A-Z][a-z]+\.?\s+", "", t)
        t = t[:1].upper() + t[1:]
    return t


def rv_text(ref):
    b, ch, verses = parse_ref(ref)
    return " ".join(verse_text(b, ch, v) for v in verses)


def expand(s, where):
    def sub(m):
        try:
            return rv_text(m.group(1))
        except ValueError as e:
            raise SystemExit(f"{where}: {e}")
    return re.sub(r"\{\{RV:([^}]+)\}\}", sub, s)


def build(pt_id):
    src = os.path.join(ROOT, "scripts", "estudos-es", f"{pt_id}.json")
    d = json.load(open(src, encoding="utf-8"))
    d["id"] = f"{pt_id}-es"
    d["language"] = "es"
    for day in d["days"]:
        for seg in day["segments"]:
            where = f"{pt_id} dia {day['day']} {seg['id']}"
            if "reference" in seg:
                parse_ref(seg["reference"])  # valida
            if seg["kind"] == "memory" and seg.get("text") == "{{RV}}":
                seg["text"] = rv_text(seg["reference"])
            for k in ("body", "prompt", "text", "title"):
                if isinstance(seg.get(k), str):
                    seg[k] = expand(seg[k], where)
                    if "{{" in seg[k]:
                        raise SystemExit(f"{where}: marcador por expandir")
    out = os.path.join(ROOT, "estudos", d["id"], "es-v1.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(f"{d['id']}: {len(d['days'])} dias → {os.path.relpath(out, ROOT)}")


if __name__ == "__main__":
    ids = sys.argv[1:] or sorted(os.path.basename(p)[:-5] for p in glob.glob(os.path.join(ROOT, "scripts", "estudos-es", "*.json")))
    for i in ids:
        build(i)
