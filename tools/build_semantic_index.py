#!/usr/bin/env python3
"""
Gera semantic-index.json: índice semântico LOCAL do Modpack Finder.

Honestidade: isto NÃO é embeddings de IA. É um índice TF-IDF clássico
(termos do título/descrição/categorias com peso IDF) + uma camada de
"conceitos" multilíngues (PT/EN/ES) mapeados à mão: cada conceito
(ex.: "horror") agrupa sinônimos nos três idiomas, então um prompt em
português ("terror com monstros") casa com descrições em inglês.
O site usa esse índice no navegador (similaridade de cosseno) para
complementar/reranquear a busca por palavras-chave no Modrinth.
Sem backend, sem chave de API: só a API pública de busca do Modrinth.

Uso:  python3 tools/build_semantic_index.py
Saída: semantic-index.json na raiz do projeto (ao lado do index.html).
"""
import json
import math
import re
import sys
import time
import unicodedata
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path

API = "https://api.modrinth.com/v2/search"
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "semantic-index.json"

# Consultas para colher uma base ampla e popular de modpacks.
# (ordenado por downloads; o teto de documentos mantém o arquivo leve)
QUERIES = [
    "", "technology", "magic", "adventure", "horror", "rpg quests",
    "skyblock", "building decoration", "farming cozy", "survival hardcore",
    "exploration", "multiplayer", "kitchen sink", "lightweight vanilla",
    "medieval", "pokemon cobblemon", "anime", "superhero", "create",
    "zombie apocalypse", "ocean", "space", "village", "dragons",
    "realistic", "optimization performance", "dungeons bosses",
]
MAX_DOCS = 600          # teto de modpacks no índice
PAGE = 100              # limite por página da API
TOP_TERMS = 24          # termos TF-IDF guardados por documento

# Conceitos multilíngues: id -> sinônimos (PT/EN/ES, sem acento).
# O cliente usa esta mesma tabela (vai dentro do JSON) para vetorizar
# o prompt da pessoa, então os dois lados falam a mesma língua.
CONCEPTS = {
    "technology": "tecnologia technology tecnologia maquinas machines automacao automation automatizacion fabrica factory energia energy industrial create mekanism",
    "magic": "magia magic magia magico magical feitico spell bruxa witch wizard botania",
    "horror": "terror horror medo scary assustador monstro monstros monsters miedo creepypasta herobrine",
    "adventure": "aventura adventure exploracao exploration exploracion dungeon dungeons masmorra mazmorra tesouro treasure loot",
    "building": "construcao building construccion decoracao decoration decoracion moveis furniture arquitetura architecture casa house",
    "farming": "fazenda farming granja agricultura agriculture colheita crops plantar comida food cocina cozinhar cooking",
    "cozy": "cozy aconchegante acogedor fofo cute relaxante relaxing pastel cottage",
    "hardcore": "hardcore dificil difficult supervivencia sobrevivencia survival desafio challenging brutal",
    "realistic": "realista realistic realismo realism vida real temperatura temperature sede thirst",
    "quests": "missoes quests misiones rpg classes progressao progression historia story questing",
    "skyblock": "skyblock ilha isla sky void",
    "ocean": "oceano ocean oceano aquatico aquatic subaquatico underwater barco boat navio ship pirata pirate",
    "space": "espaco space espacio foguete rocket cohete planeta planet lua moon galaxia",
    "medieval": "medieval castelo castle cavaleiro knight reino kingdom dragao dragon dragones",
    "anime": "anime manga naruto demon slayer jujutsu dragon ball",
    "pokemon": "pokemon cobblemon pixelmon pikachu",
    "superhero": "superheroi superhero superheroes heroi hero marvel dc",
    "dinosaurs": "dinossauro dinossauros dinosaur dinosaurs jurassic",
    "zombie": "zumbi zumbis zombie zombies apocalipse apocalypse apocalipsis morto",
    "village": "vila village pueblo aldeia npc minecolonies comercio trade cidade city urbano urban",
    "winter": "inverno winter invierno neve snow nieve frio cold gelo ice",
    "dimensions": "dimensao dimensoes dimension dimensions nether end portal twilight",
    "animals": "animal animais animals animales pet pets mascotas cavalo horse criaturas creatures mobs",
    "combat": "combate combat armas weapons espada sword katana arco bow flecha armadura armor luta guerra war guns shooter",
    "storage": "armazenamento storage almacenamiento mochila backpack bau chest inventario inventory",
    "transport": "transporte transport transporte carro car carros cars trem train aviao plane veiculo vehicle corrida racing",
    "lightweight": "leve lightweight ligero otimizado optimization optimizacion performance vanilla qol qualidade",
    "multiplayer": "multiplayer servidor server amigos friends co-op coop party",
    "mining": "mineracao mining mineria caverna cave caves cuevas minerio ores",
    "vampire": "vampiro vampire lobisomem werewolf sobrenatural supernatural",
}

STOP = set(
    "the and for with you your this that from are can all new modpack modpacks minecraft "
    "pack packs game play playing world worlds more like into over than then them they "
    "uma para com que dos das pelo pela pelos pelas sobre entre tambem mais muito onde "
    "una para con que los las del por sobre entre tambien mas muy donde "
    "mod mods version update updated add adds adding added featuring features include includes including".split()
)


def norm(s: str) -> str:
    s = unicodedata.normalize("NFD", (s or "").lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9 ]", " ", s)


def tokens(s: str):
    return [t for t in norm(s).split() if len(t) > 2 and t not in STOP]


def fetch(query: str, offset: int):
    facets = json.dumps([["project_type:modpack"]])
    url = (
        f"{API}?query={urllib.parse.quote(query)}&limit={PAGE}&offset={offset}"
        f"&index=downloads&facets={urllib.parse.quote(facets)}"
    )
    req = urllib.request.Request(url, headers={"User-Agent": "modpack-finder-index-builder"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)["hits"]


def main():
    docs = {}
    for q in QUERIES:
        for offset in (0, PAGE):
            try:
                hits = fetch(q, offset)
            except Exception as e:  # fonte fora do ar não derruba o resto
                print(f"aviso: consulta {q!r} offset {offset} falhou: {e}", file=sys.stderr)
                continue
            for h in hits:
                docs.setdefault(h["project_id"], h)
            time.sleep(0.15)  # educado com a API pública
        print(f"consulta {q!r}: total acumulado {len(docs)}")
        if len(docs) >= MAX_DOCS * 2:
            break

    # Mantém os mais baixados até o teto (arquivo leve p/ GitHub Pages)
    packs = sorted(docs.values(), key=lambda h: -h.get("downloads", 0))[:MAX_DOCS]
    print(f"documentos no índice: {len(packs)}")

    concept_words = {cid: set(words.split()) for cid, words in CONCEPTS.items()}

    # TF por documento (título pesa mais) + conceitos detectados
    doc_tf = []
    df = Counter()
    for h in packs:
        text = f"{h['title']} {h['title']} {h.get('description','')} {' '.join(h.get('categories') or [])}"
        toks = tokens(text)
        tf = Counter(toks)
        tokset = set(toks)
        for cid, words in concept_words.items():
            hits = len(tokset & words)
            if hits:
                tf[f"@{cid}"] = hits * 3  # conceito pesa mais que termo solto
        doc_tf.append(tf)
        for t in tf:
            df[t] += 1

    n = len(packs)
    out_docs = []
    for h, tf in zip(packs, doc_tf):
        weights = {}
        for t, c in tf.items():
            if df[t] < 2 and not t.startswith("@"):
                continue  # termo único demais não ajuda a casar prompt
            idf = math.log((n + 1) / (df[t] + 1)) + 1
            weights[t] = round((1 + math.log(c)) * idf, 3)
        top = dict(sorted(weights.items(), key=lambda kv: -kv[1])[:TOP_TERMS])
        loaders = [c for c in (h.get("categories") or []) if c in ("fabric", "forge", "neoforge", "quilt")]
        out_docs.append({
            "slug": h["slug"],
            "title": h["title"],
            "description": (h.get("description") or "")[:220],
            "icon_url": h.get("icon_url"),
            "downloads": h.get("downloads", 0),
            "categories": h.get("categories") or [],
            "display_categories": h.get("display_categories") or [],
            "versions": (h.get("versions") or [])[-6:],
            "loaders": loaders,
            "date_modified": h.get("date_modified"),
            "v": top,
        })

    payload = {
        "kind": "tfidf-concepts-v1",
        "note": "Indice semantico local TF-IDF + conceitos PT/EN/ES. Nao sao embeddings de IA.",
        "generated_from": "Modrinth public search API (project_type=modpack, index=downloads)",
        "concepts": CONCEPTS,
        "docs": out_docs,
    }
    OUT.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    kb = OUT.stat().st_size / 1024
    print(f"escrito {OUT} ({kb:.0f} KB, {len(out_docs)} modpacks)")


if __name__ == "__main__":
    main()
