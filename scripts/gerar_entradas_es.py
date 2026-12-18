#!/usr/bin/env python3
"""Gera as entradas do manifest para as edições em espanhol.

    python3 -I scripts/gerar_entradas_es.py <pasta-da-app>

Lê os ficheiros já gerados (livros/*-es, devocionais/*-es, estudos/*-es) e as
cores/temas dos catálogos da app (src/data/books/catalog.ts e
src/data/devotionals/catalog.ts), e escreve scripts/entradas/livros-es.json,
devocionais-es.json e estudos-es.json. Só entra o que existe em disco.
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CREDIT = "© Ellen G. White Estate"
AUTHOR = "Elena G. de White"

# Descrições curtas em espanhol (pt_id → (subtítulo, descrição)).
LIVROS = {
    "caminho-a-cristo": ("Vida cristiana", "El pequeño clásico sobre cómo el pecador encuentra a Cristo: arrepentimiento, confesión, consagración, fe y crecimiento. La puerta de entrada a toda la obra de Elena G. de White."),
    "o-maior-discurso-de-cristo": ("El Sermón del Monte", "Comentario, versículo por versículo, del Sermón del Monte: las bienaventuranzas, el Padrenuestro, la ley y la gracia."),
    "parabolas-de-jesus": ("Las parábolas de Jesús", "Las parábolas de Cristo explicadas una por una: el sembrador, la oveja perdida, el hijo pródigo, los talentos y muchas más."),
    "historia-da-redencao": ("El gran plan de salvación", "Un resumen de toda la historia de la redención, desde la caída de Lucifer hasta la tierra nueva."),
    "educacao": ("Educación cristiana", "Los principios de la verdadera educación: el desarrollo armonioso de las facultades físicas, mentales y espirituales."),
    "eventos-finais": ("Los últimos días", "Una compilación sobre los acontecimientos finales: las señales, el zarandeo, la ley dominical, el tiempo de angustia y la segunda venida."),
    "conselhos-sobre-mordomia": ("Mayordomía cristiana", "Consejos sobre el diezmo, las ofrendas, el uso del dinero y la fidelidad a Dios en lo material."),
    "servico-cristao": ("Testificar y servir", "Consejos para que cada creyente participe en la obra de salvar almas, en su casa, en su barrio y en el mundo."),
    "primeiros-escritos": ("Visiones y escritos iniciales", "Los primeros escritos de Elena G. de White: sus visiones iniciales y los comienzos del movimiento adventista."),
    "patriarcas-e-profetas": ("El conflicto de los siglos · 1", "De la creación al reinado de David: la historia de los patriarcas y de Israel, a la luz del gran conflicto."),
    "profetas-e-reis": ("El conflicto de los siglos · 2", "De Salomón al regreso del exilio: los profetas, los reyes y el plan de Dios para su pueblo."),
    "desejado-de-todas-as-nacoes": ("El conflicto de los siglos · 3", "La vida de Jesucristo, desde Belén hasta la ascensión. Uno de los libros más leídos sobre la vida de Cristo."),
    "atos-dos-apostolos": ("El conflicto de los siglos · 4", "La historia de la iglesia primitiva: Pentecostés, Pedro, Pablo, Juan y la expansión del evangelio."),
    "o-grande-conflito": ("El conflicto de los siglos · 5", "De la destrucción de Jerusalén a la tierra nueva: la historia de la iglesia y los acontecimientos finales."),
    "ciencia-do-bom-viver": ("Salud y curación", "El ministerio de curación de Cristo y los principios de la vida sana: alimentación, hogar, trabajo y confianza en Dios."),
    "lar-adventista": ("La familia", "Consejos para el hogar cristiano: el matrimonio, la crianza de los hijos, la administración del hogar y la vida en familia."),
    "orientacao-da-crianca": ("La familia", "Consejos para padres y educadores sobre la formación de los niños, desde la cuna hasta la juventud."),
    "mensagens-escolhidas-1": ("Mensajes selectos · 1", "Artículos y manuscritos sobre la inspiración, la justificación por la fe, la naturaleza de Cristo y otros temas."),
    "mensagens-escolhidas-2": ("Mensajes selectos · 2", "Artículos y manuscritos sobre el fanatismo, la salud, la enfermedad y la vida cristiana."),
    "mensagens-escolhidas-3": ("Mensajes selectos · 3", "Artículos y manuscritos sobre la historia de la iglesia, la obra profética y los acontecimientos finales."),
    "mente-carater-e-personalidade-1": ("Mente, carácter y personalidad · 1", "Principios sobre la mente, las emociones y el desarrollo del carácter."),
    "mente-carater-e-personalidade-2": ("Mente, carácter y personalidad · 2", "Principios sobre la salud mental, las relaciones y la vida espiritual."),
    "mensagens-aos-jovens": ("Para los jóvenes", "Consejos a los jóvenes sobre la fe, la educación, las amistades, la diversión y el servicio."),
    "conselhos-sobre-saude": ("Salud", "Consejos sobre la salud, la obra médica y los principios de vida sana."),
    "testemunhos-seletos-1": ("Joyas de los testimonios · 1", "Selección de los Testimonios para la iglesia."),
    "testemunhos-seletos-2": ("Joyas de los testimonios · 2", "Selección de los Testimonios para la iglesia."),
    "testemunhos-seletos-3": ("Joyas de los testimonios · 3", "Selección de los Testimonios para la iglesia."),
    "evangelismo": ("Evangelismo", "Consejos sobre la predicación pública, el trabajo personal y los métodos de evangelización."),
    "lideranca-crista": ("Liderazgo cristiano", "Consejos para quienes dirigen en la iglesia: humildad, consejo, unidad y servicio."),
}

DEVOCIONAIS = {
    "filhos-filhas-deus": "Lecturas diarias sobre lo que significa ser hijo o hija de Dios.",
    "maranata": "Lecturas diarias sobre la segunda venida y la preparación para el encuentro con Cristo.",
    "refletindo-cristo": "Lecturas diarias sobre reflejar el carácter de Cristo en la vida diaria.",
    "este-dia-com-deus": "Lecturas diarias tomadas de los diarios y cartas de Elena G. de White, con su experiencia día a día.",
    "para-conhece-lo": "Lecturas diarias para conocer mejor a Jesús: su vida, su obra y su amor.",
    "nos-lugares-celestiais": "Lecturas diarias sobre la vida cristiana vivida en comunión con Cristo.",
    "cristo-triunfante": "Lecturas diarias que recorren el gran conflicto, de la creación a la victoria final de Cristo.",
    "maravilhosa-graca-de-deus": "Lecturas diarias sobre la gracia de Dios que salva y transforma.",
    "fe-pela-qual-eu-vivo": "Lecturas diarias sobre las grandes verdades de la fe adventista.",
    "recebereis-poder": "Lecturas diarias sobre el Espíritu Santo y su obra en la vida del creyente.",
}


def catalog(path):
    """Extrai, por id, os campos simples de um catálogo .ts da app."""
    src = open(path, encoding="utf-8").read()
    src = re.sub(r"//[^\n]*|/\*.*?\*/", "", src, flags=re.S)  # sem comentários
    out = {}
    for block in re.split(r"\n\s*\{\s*\n", src):
        m = re.search(r"\bid:\s*'([a-z0-9-]+)'", block)
        if not m:
            continue
        d = {}
        for k in ("accent", "onAccent", "theme", "tier"):
            mm = re.search(r"\b%s:\s*'([^']+)'" % k, block)
            if mm:
                d[k] = mm.group(1)
        out.setdefault(m.group(1), d)
    return out


def load(rel):
    return json.load(open(os.path.join(ROOT, rel), encoding="utf-8"))


def main(app):
    books = catalog(os.path.join(app, "src/data/books/catalog.ts"))
    devs = catalog(os.path.join(app, "src/data/devotionals/catalog.ts"))

    livros = []
    for pt, (sub, desc) in LIVROS.items():
        rel = f"livros/{pt}-es/es-v1.json"
        if not os.path.exists(os.path.join(ROOT, rel)):
            continue
        j = load(rel)
        meta = books.get(pt, {})
        extra = {"editionOf": pt, "credit": CREDIT, "year": j.get("year"), "abbrev": j.get("abbrev")}
        for k in ("theme", "accent", "onAccent"):
            if k in meta:
                extra[k] = meta[k]
        n = len(j["chapters"])
        livros.append({
            "id": f"{pt}-es", "kind": "book", "tier": "free", "version": 1,
            "files": {"es": rel},
            "title": {"es": j["title"]},
            "subtitle": {"es": f"{n} capítulos · {sub}"},
            "description": {"es": desc},
            "author": AUTHOR,
            "extra": extra,
        })

    devocionais = []
    for pt, desc in DEVOCIONAIS.items():
        rel = f"devocionais/{pt}-es/es-v1.json"
        if not os.path.exists(os.path.join(ROOT, rel)):
            continue
        j = load(rel)
        meta = devs.get(pt, {})
        extra = {"editionOf": pt, "credit": CREDIT, "year": j.get("year"), "abbrev": j.get("abbrev")}
        for k in ("accent", "onAccent"):
            if k in meta:
                extra[k] = meta[k]
        devocionais.append({
            "id": f"{pt}-es", "kind": "devotional",
            "tier": "plus" if meta.get("tier") == "plus" else "free", "version": 1,
            "files": {"es": rel},
            "title": {"es": j["title"]},
            "subtitle": {"es": f"Matutina · {len(j['readings'])} lecturas"},
            "description": {"es": desc},
            "author": AUTHOR,
            "extra": extra,
        })

    estudos = []
    for name in sorted(os.listdir(os.path.join(ROOT, "estudos"))):
        rel = f"estudos/{name}/es-v1.json"
        if not name.endswith("-es") or not os.path.exists(os.path.join(ROOT, rel)):
            continue
        j = load(rel)
        extra = {"editionOf": name[:-3]}
        for k in ("accent", "onAccent", "coverGradient", "duration", "categories", "publisher"):
            if j.get(k) is not None:
                extra[k] = j[k]
        e = {
            "id": name, "kind": "study", "tier": "free", "version": 1,
            "files": {"es": rel},
            "title": {"es": j["title"]},
            "description": {"es": j["description"]},
            "author": j.get("author", "App Adventista"),
            "extra": extra,
        }
        if j.get("subtitle"):
            e["subtitle"] = {"es": j["subtitle"]}
        estudos.append(e)

    for fname, items in (("livros-es.json", livros), ("devocionais-es.json", devocionais), ("estudos-es.json", estudos)):
        with open(os.path.join(ROOT, "scripts/entradas", fname), "w", encoding="utf-8") as f:
            json.dump(items, f, ensure_ascii=False, indent=2)
            f.write("\n")
        print(fname, len(items))


if __name__ == "__main__":
    main(sys.argv[1])
