#!/usr/bin/env python3
"""Gera a Bíblia Reina-Valera 1909 (domínio público) no formato da app.

    python3 -I scripts/build_rv1909.py <spaRV1909_vpl.txt> <raiz-do-repo> [<app>/src/data/bible/ara]

O terceiro argumento (opcional) compara o número de versículos por capítulo
com a ARA da app.

Fonte: https://ebible.org/Scriptures/spaRV1909_vpl.zip (eBible.org, domínio
público). Um ficheiro por livro, com a mesma forma que
src/data/bible/ara/<n>.json da app: {"<capítulo>": ["versículo 1", …]}.
Índice: biblias/rv1909/es-v1.json.

Limpeza aplicada ao texto:
  * capitulares: a edição impressa põe em maiúsculas a primeira palavra do
    capítulo («EN el principio», «Y YO me paré»); passa a «En el principio»,
    «Y yo me paré». Nomes próprios («Y JESÚS») ficam «Jesús».
  * palavras acrescentadas pelos tradutores vêm entre [ ] (itálico no
    impresso): tiram-se os parênteses rectos, fica a palavra.
  * versificação: a fonte segue a numeração espanhola antiga (Vulgata) em
    alguns capítulos e encaixa-a à força nas casas da KJV, deixando
    versículos vazios e juntando dois versículos num só. REPAIRS reparte e
    desloca esses versículos para a numeração da app (a da ARA/KJV). Cada
    ponto de corte foi conferido à mão com a KJV.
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

CAPS = r"[A-ZÁÉÍÓÚÑÜ]"
CAPWORD = re.compile(rf"\b{CAPS}{{2,}}\b")


# (op, livro, capítulo, versículo, argumentos) — aplicadas por esta ordem,
# sobre a lista de versículos já sem as casas vazias.
REPAIRS = [
    # Números 12:16 está em 13:1; 13:32-33 vêm juntos.
    ("split", "NUM", 13, 33, ["También vimos allí gigantes"]),
    ("first_to_prev", "NUM", 13, 1),
    # Números 29:40 está em 30:1; 30:15-16 juntos.
    ("split", "NUM", 30, 16, ["Estas son las ordenanzas"]),
    ("first_to_prev", "NUM", 30, 1),
    # 1 Samuel 23:29 está em 24:1; 24:21-22 juntos.
    ("split", "1SA", 24, 22, ["Entonces David juró"]),
    ("first_to_prev", "1SA", 24, 1),
    # 2 Samuel 20:25-26 juntos.
    ("split", "2SA", 20, 25, ["é Ira Jaireo"]),
    # 2 Crónicas 33:10-11 juntos.
    ("split", "2CH", 33, 10, ["por lo cual Jehová trajo"]),
    # Job 35:15-16 juntos.
    ("split", "JOB", 35, 15, ["por eso Job abrió"]),
    # Job: 38:39-41 estão em 39:1-3; 39:27-30 e 40:1-5 vêm todos em 39:30.
    ("split", "JOB", 39, 30, ["Ella habita", "Desde allí acecha", "Sus pollos chupan",
                              "A más de eso respondió", "¿Es sabiduría", "Y respondió Job",
                              "He aquí que yo soy vil", "Una vez hablé"]),
    ("first_to_prev", "JOB", 39, 3),
    ("last_to_next", "JOB", 39, 5),
    # Oseias 11:12 está em 12:1; 12:13-14 juntos.
    ("split", "HOS", 12, 14, ["Enojado ha Ephraim"]),
    ("first_to_prev", "HOS", 12, 1),
    # Jonas 1:17 está em 2:1; 2:9-10 juntos.
    ("split", "JON", 2, 10, ["Y mandó Jehová al pez"]),
    ("first_to_prev", "JON", 2, 1),
    # Actos 19:40-41 juntos.
    ("split", "ACT", 19, 40, ["Y habiendo dicho esto"]),
    # 2 Coríntios 13:12-13 juntos.
    ("split", "2CO", 13, 12, ["Todos los santos os saludan"]),
]


def upper_first(t):
    for i, c in enumerate(t):
        if c.isalpha():
            return t[:i] + c.upper() + t[i + 1:]
    return t


def apply_repairs(books):
    for op in REPAIRS:
        kind, code, ch = op[0], op[1], op[2]
        chap = books[code][ch]
        if kind == "split":
            v, markers = op[3], op[4]
            text = chap[v - 1]
            parts, rest = [], text
            for m in markers:
                i = rest.find(m)
                if i <= 0:
                    raise SystemExit(f"marcador não encontrado: {code} {ch}:{v} «{m}»")
                parts.append(rest[:i].strip())
                rest = rest[i:]
            parts.append(rest.strip())
            chap[v - 1:v] = [upper_first(p) for p in parts]
        elif kind == "first_to_prev":
            n = op[3]
            books[code][ch - 1].extend(upper_first(x) for x in chap[:n])
            del chap[:n]
            chap[0] = upper_first(chap[0])
        elif kind == "last_to_next":
            n = op[3]
            books[code][ch + 1][0:0] = chap[-n:]
            del chap[-n:]


def main(src, out_root, ara_dir=None):
    verses = collections.OrderedDict()
    for line in open(src, encoding="utf-8"):
        line = line.rstrip("\n")
        if not line.strip():
            continue
        code, ref, text = line.split(" ", 2)
        ch, vs = ref.split(":")
        verses.setdefault(code, collections.OrderedDict()).setdefault(int(ch), []).append((int(vs), text))

    # Frequência de formas, para decidir se uma palavra é nome próprio.
    freq = collections.Counter()
    for code in verses:
        for ch in verses[code].values():
            for _, t in ch:
                for w in re.findall(r"\b\w+\b", t):
                    freq[w] += 1

    def fix_word(w, first):
        title = w[0] + w[1:].lower()
        lower = w.lower()
        if first or freq[title] > freq[lower]:
            return title
        return lower

    fixes = 0
    psalm_titles = {}

    def fix_dropcap(code, ch, vs, t):
        nonlocal fixes
        m = CAPWORD.search(t)
        if not m:
            return t
        prefix = t[: m.start()]
        ok = re.fullmatch(r"[\s¡¿(«\"]*", prefix) or re.fullmatch(rf"[¡¿]?{CAPS}\s+", prefix)
        two = re.fullmatch(rf"([¡¿]?{CAPS})\s+({CAPS})\s+", prefix)  # «Y Á SUS discípulos»
        if two:
            ok = True
            t = f"{two.group(1)} {two.group(2).lower()} " + t[m.start():]
            prefix = t[: len(prefix)]
            m = CAPWORD.search(t)
        # títulos dos Salmos, «Las sentencias de Salomón.», letras do Salmo 119
        if not ok and (vs == 1 or (code == "PSA" and ch == 119)) and re.search(rf"[.:?]\s+[¡¿]?(?:{CAPS}\s+)?$", prefix):
            ok = True
        if not ok:
            return t
        # sequência de palavras em maiúsculas separadas por um espaço
        run = re.compile(rf"{CAPS}{{2,}}(?:\s{CAPS}+)*\b")
        r = run.match(t, m.start())
        words = r.group(0).split(" ")
        sentence_start = not re.search(r"\w", re.sub(r".*[.:]\s+", "", prefix)) if prefix else True
        out = []
        for i, w in enumerate(words):
            out.append(fix_word(w, first=(i == 0 and sentence_start)))
        fixes += 1
        if code == "PSA" and vs == 1 and re.search(r"[.:?]\s+[¡¿]?$", prefix):
            psalm_titles.setdefault(str(ch), prefix.rstrip())
        return t[: r.start()] + " ".join(out) + t[r.end():]

    os.makedirs(os.path.join(out_root, "biblias", "rv1909"), exist_ok=True)
    index = {
        "id": "rv1909",
        "name": "Reina-Valera 1909",
        "abbrev": "RV1909",
        "lang": "es",
        "credit": "Dominio público",
        "books": {},
    }
    problems = []
    total = 0
    books = {}
    dropped = []
    for code in ORDER:
        if code not in verses:
            problems.append(f"livro {code} ausente")
            continue
        books[code] = {}
        for ch, vs_list in verses[code].items():
            nums = [v for v, _ in vs_list]
            if nums != list(range(1, len(nums) + 1)):
                problems.append(f"{code} {ch}: numeração {nums[:3]}…{nums[-3:]} não contínua")
            arr = []
            for v, t in vs_list:
                t = t.replace("[", "").replace("]", "")
                t = fix_dropcap(code, ch, v, fix_dropcap(code, ch, v, t))
                t = re.sub(r"\s+", " ", t).strip()
                if not t:
                    dropped.append(f"{code} {ch}:{v}")
                    continue
                arr.append(t)
            books[code][ch] = arr
    print(f"{len(dropped)} casas vazias na fonte: {', '.join(dropped)}")
    apply_repairs(books)
    for b, code in enumerate(ORDER):
        if code not in books:
            continue
        book = {}
        for ch, arr in books[code].items():
            for i, t in enumerate(arr):
                if not t.strip():
                    problems.append(f"{code} {ch}:{i + 1} vazio")
            book[str(ch)] = arr
            total += len(arr)
            if ara_dir:
                ara = json.load(open(os.path.join(ara_dir, f"{b}.json"), encoding="utf-8"))
                if len(ara.get(str(ch), [])) != len(arr):
                    print(f"  difere da ARA: {code} {ch}: RV1909 {len(arr)}, ARA {len(ara.get(str(ch), []))}")
        if ara_dir and len(book) != len(ara):
            problems.append(f"{code}: {len(book)} capítulos, ARA {len(ara)}")
        rel = f"biblias/rv1909/{b}-v1.json"
        with open(os.path.join(out_root, rel), "w", encoding="utf-8") as f:
            json.dump(book, f, ensure_ascii=False, separators=(",", ":"))
        index["books"][str(b)] = rel
    with open(os.path.join(out_root, "biblias", "rv1909", "es-v1.json"), "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=1)
    # Títulos dos Salmos (vêm no v. 1): para quem cita o versículo sem o título.
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "rv1909-titulos-salmos.json"), "w", encoding="utf-8") as f:
        json.dump(psalm_titles, f, ensure_ascii=False, indent=0)
    print(f"{len(psalm_titles)} títulos de Salmos")
    print(f"{len(index['books'])} livros, {total} versículos, {fixes} capitulares corrigidas")
    for p in problems:
        print("PROBLEMA:", p)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
