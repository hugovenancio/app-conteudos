#!/usr/bin/env python3
"""Gera uma Bíblia do eBible.org (ficheiro *_vpl.txt) no formato da app.

    python3 -I scripts/build_biblia_ebible.py <x_vpl.txt> <raiz-do-repo> <id> \
        <nome> <abrev> <crédito> [<app>/src/data/bible/ara] [--notice=<texto>]

Escreve biblias/<id>/<0..65>-v1.json ({"<capítulo>": ["v1", …]}, como
src/data/bible/ara/<n>.json da app) e o índice biblias/<id>/es-v1.json.
Só entram os 66 livros do cânon protestante (os deuterocanónicos que algumas
edições trazem ficam de fora).

Alterações ao texto da fonte (que as licenças CC pedem que se indiquem):
  * parênteses rectos de palavras acrescentadas pelos tradutores: tiram-se
    os parênteses, fica a palavra;
  * espaços repetidos reduzidos a um;
  * versículos que a fonte junta num só (ex.: 2:11-12) ou omite (variantes
    textuais, ex.: Mt 17:21): o texto fica no primeiro número e as casas
    seguintes ficam vazias (""), para manter a numeração da app.
"""
import collections
import json
import os
import re
import sys

ORDER = ("GEN EXO LEV NUM DEU JOS JDG RUT 1SA 2SA 1KI 2KI 1CH 2CH EZR NEH EST JOB PSA PRO "
         "ECC SOL ISA JER LAM EZE DAN HOS JOE AMO OBA JON MIC NAH HAB ZEP HAG ZEC MAL "
         "MAT MAR LUK JOH ACT ROM 1CO 2CO GAL EPH PHI COL 1TH 2TH 1TI 2TI TIT PHM HEB JAM "
         "1PE 2PE 1JO 2JO 3JO JUD REV").split()
assert len(ORDER) == 66

# Capítulos em que a ARA da app tem outra contagem que a KJV (os mesmos do
# teste da app): aqui não se acrescentam casas vazias até ao tamanho da ARA.
ARA_DIVERGENT = {(6, 5), (8, 20), (9, 23), (10, 21), (10, 22), (18, 119), (42, 7), (46, 13), (63, 1), (65, 12)}


def clean(t):
    t = t.replace("[", "").replace("]", "")
    return re.sub(r"\s+", " ", t).strip()


def main(src, root, bid, name, abbrev, credit, ara_dir=None, notice=None):
    verses = collections.defaultdict(lambda: collections.defaultdict(dict))
    for line in open(src, encoding="utf-8-sig"):
        line = line.rstrip("\n")
        if not line.strip():
            continue
        parts = line.split(" ", 2)
        code, ref = parts[0], parts[1]
        text = parts[2] if len(parts) > 2 else ""
        if code not in ORDER:
            continue
        ch, vs = ref.split(":")
        verses[code][int(ch)][int(vs)] = clean(text)

    outdir = os.path.join(root, "biblias", bid)
    os.makedirs(outdir, exist_ok=True)
    index = {"id": bid, "name": name, "abbrev": abbrev, "lang": "es", "credit": credit, "books": {}}
    if notice:
        index["notice"] = notice
    problems, empty, diffs = [], [], []
    total = 0
    for b, code in enumerate(ORDER):
        if code not in verses:
            problems.append(f"livro {code} ausente")
            continue
        ara = json.load(open(os.path.join(ara_dir, f"{b}.json"), encoding="utf-8")) if ara_dir else None
        book = {}
        for ch in sorted(verses[code]):
            got = verses[code][ch]
            pad = ara is not None and (b, ch) not in ARA_DIVERGENT
            n = max(max(got), len(ara.get(str(ch), [])) if pad else 0)
            arr = [got.get(v, "") for v in range(1, n + 1)]
            if not arr[0]:
                problems.append(f"{code} {ch}:1 vazio")
            empty += [f"{code} {ch}:{i + 1}" for i, t in enumerate(arr) if not t]
            if ara is not None and len(ara.get(str(ch), [])) != len(arr) and (b, ch) not in ARA_DIVERGENT:
                diffs.append(f"{code} {ch}: {len(arr)} vs ARA {len(ara.get(str(ch), []))}")
            book[str(ch)] = arr
            total += len(arr)
        if ara is not None and len(book) != len(ara):
            problems.append(f"{code}: {len(book)} capítulos, ARA {len(ara)}")
        rel = f"biblias/{bid}/{b}-v1.json"
        with open(os.path.join(root, rel), "w", encoding="utf-8") as f:
            json.dump(book, f, ensure_ascii=False, separators=(",", ":"))
        index["books"][str(b)] = rel
    with open(os.path.join(outdir, "es-v1.json"), "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=1)
    print(f"{bid}: {len(index['books'])} livros, {total} versículos, {len(empty)} casas vazias")
    if empty:
        print("  vazias:", ", ".join(empty[:40]) + (" …" if len(empty) > 40 else ""))
    for d in diffs:
        print("  difere da ARA:", d)
    for p in problems:
        print("PROBLEMA:", p)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--notice=")]
    notice = next((a[len("--notice="):] for a in sys.argv[1:] if a.startswith("--notice=")), None)
    main(*args[:6], args[6] if len(args) > 6 else None, notice=notice)
