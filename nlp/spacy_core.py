"""spaCy part of PixelPulse.

Owner: spacy-expert agent.

Runs only at build time (spaCy has no browser build). It gives the app:
  * named entities from en_core_web_sm,
  * consoles, brands and game series from a custom EntityRuler,
  * noun chunks ("what people talk about"),
  * lemmas (most used adjectives and verbs),
  * aspect/opinion pairs found with the dependency parse,
  * displaCy renders for the page.
"""
from __future__ import annotations

from collections import Counter, defaultdict

import spacy
from spacy import displacy
from spacy.language import Language

MODEL = "en_core_web_sm"

# ---------------------------------------------------------------------------
# EntityRuler vocabulary. Lower-case matching unless listed in CASE_SENSITIVE.
# ---------------------------------------------------------------------------
PLATFORMS = {
    "PlayStation 5": ["ps5", "playstation 5"],
    "PlayStation 4": ["ps4", "playstation 4", "ps4 pro"],
    "PlayStation 3": ["ps3", "playstation 3"],
    "PlayStation 2": ["ps2", "playstation 2"],
    "PlayStation": ["playstation", "psx", "ps1"],
    "PS Vita": ["ps vita", "vita", "psvita"],
    "PSP": ["psp"],
    "Xbox One": ["xbox one", "xbone", "xbox 1"],
    "Xbox 360": ["xbox 360", "x360"],
    "Xbox Series X": ["xbox series x", "series x", "xbox series s"],
    "Xbox": ["xbox"],
    "Nintendo Switch": ["nintendo switch", "switch lite", "switch oled"],
    "Wii U": ["wii u", "wiiu"],
    "Wii": ["wii"],
    "Nintendo 3DS": ["3ds", "nintendo 3ds", "2ds", "3ds xl"],
    "Nintendo DS": ["nintendo ds", "dsi", "ds lite"],
    "GameCube": ["gamecube", "game cube"],
    "Nintendo 64": ["n64", "nintendo 64"],
    "Game Boy": ["gameboy", "game boy", "gba", "game boy advance"],
    "Steam Deck": ["steam deck"],
    "Steam": ["steam"],
    "Super Nintendo": ["snes", "super nintendo", "super nes"],
    "Kinect": ["kinect"],
    "Oculus": ["oculus", "oculus rift", "oculus quest"],
}
BRANDS = {
    "Nintendo": ["nintendo"], "Sony": ["sony"], "Microsoft": ["microsoft"],
    "Sega": ["sega"], "Logitech": ["logitech"], "Razer": ["razer"],
    "Corsair": ["corsair"], "HyperX": ["hyperx"], "Turtle Beach": ["turtle beach"],
    "SteelSeries": ["steelseries"], "Ubisoft": ["ubisoft"],
    "Activision": ["activision"], "Bethesda": ["bethesda"], "Capcom": ["capcom"],
    "Square Enix": ["square enix", "squaresoft"], "Rockstar": ["rockstar"],
    "Blizzard": ["blizzard"], "PowerA": ["powera", "power a"],
    "8BitDo": ["8bitdo"], "Amazon": ["amazon"], "Konami": ["konami"],
    "Bandai Namco": ["bandai namco", "namco", "bandai"], "Atari": ["atari"],
    "Electronic Arts": ["electronic arts"], "Astro": ["astro"],
    "Hori": ["hori"], "PDP": ["pdp"], "Redragon": ["redragon"],
    "SanDisk": ["sandisk"], "Samsung": ["samsung"], "Apple": ["apple"],
    "Disney": ["disney"], "Lego": ["lego"], "GameStop": ["gamestop"],
    "Walmart": ["walmart"], "Best Buy": ["best buy"], "Thrustmaster": ["thrustmaster"],
}
GAMES = {
    "The Legend of Zelda": ["zelda", "legend of zelda", "breath of the wild"],
    "Mario": ["mario", "super mario", "mario kart", "mario party"],
    "Call of Duty": ["call of duty", "cod", "black ops", "modern warfare"],
    "Halo": ["halo"], "Skyrim": ["skyrim", "elder scrolls"], "Fallout": ["fallout"],
    "Minecraft": ["minecraft"], "The Sims": ["sims", "the sims"],
    "Pokemon": ["pokemon", "pokémon"], "Final Fantasy": ["final fantasy"],
    "Assassin's Creed": ["assassin's creed", "assassins creed"],
    "Resident Evil": ["resident evil"],
    "Grand Theft Auto": ["grand theft auto", "gta"], "Madden": ["madden"],
    "FIFA": ["fifa"], "Just Dance": ["just dance"],
    "Gears of War": ["gears of war", "gears"], "Destiny": ["destiny"],
    "Battlefield": ["battlefield"], "Animal Crossing": ["animal crossing"],
    "Super Smash Bros": ["smash bros", "super smash bros", "smash brothers"],
    "Kingdom Hearts": ["kingdom hearts"], "Borderlands": ["borderlands"],
    "Far Cry": ["far cry"], "Diablo": ["diablo"], "Tomb Raider": ["tomb raider"],
    "God of War": ["god of war"], "Uncharted": ["uncharted"],
    "The Last of Us": ["last of us"], "Dark Souls": ["dark souls"],
    "Mass Effect": ["mass effect"], "Bioshock": ["bioshock"],
    "Metal Gear": ["metal gear", "metal gear solid"], "Sonic": ["sonic"],
    "Kirby": ["kirby"], "Donkey Kong": ["donkey kong"], "Metroid": ["metroid"],
    "Star Wars": ["star wars"], "Batman": ["batman"], "Spider-Man": ["spider-man", "spiderman"],
    "Guitar Hero": ["guitar hero"], "Rock Band": ["rock band"],
    "World of Warcraft": ["world of warcraft", "warcraft"], "Fortnite": ["fortnite"],
    "Overwatch": ["overwatch"], "The Witcher": ["witcher"], "Dragon Age": ["dragon age"],
    "Need for Speed": ["need for speed"], "Forza": ["forza"], "Gran Turismo": ["gran turismo"],
    "Mortal Kombat": ["mortal kombat"], "Street Fighter": ["street fighter"],
    "Monster Hunter": ["monster hunter"], "Persona": ["persona"],
    "Red Dead Redemption": ["red dead", "red dead redemption"],
    "Splatoon": ["splatoon"], "Fire Emblem": ["fire emblem"], "Tetris": ["tetris"],
    "Wii Sports": ["wii sports"], "Wii Fit": ["wii fit"], "Skylanders": ["skylanders"],
    "NBA 2K": ["nba 2k", "2k"], "Dead Space": ["dead space"], "Dragon Quest": ["dragon quest"],
}
# Short or ambiguous names that must match with exact capitalisation.
CASE_SENSITIVE = {
    "PLATFORM": {"Nintendo Switch": ["Switch"], "Nintendo DS": ["DS"], "PC": ["PC"],
                 "NES": ["NES"]},
    "BRAND": {"Electronic Arts": ["EA"]},
    "GAME": {},
}

RULER_LABELS = ("PLATFORM", "BRAND", "GAME")
MODEL_LABELS = ("PERSON", "ORG", "GPE", "PRODUCT", "WORK_OF_ART", "NORP", "LOC", "FAC")
SHOWN_LABELS = RULER_LABELS + MODEL_LABELS

LABEL_NAMES = {
    "PLATFORM": "Consoles & platforms",
    "BRAND": "Brands & companies",
    "GAME": "Game series",
    "PERSON": "People",
    "ORG": "Organizations",
    "GPE": "Countries & cities",
    "PRODUCT": "Products",
    "WORK_OF_ART": "Titles",
    "NORP": "Nationalities & groups",
    "LOC": "Locations",
    "FAC": "Facilities",
}

# Fix round after the first evaluation (reports/evaluation.md): the model kept
# tagging hardware and gamer jargon as organizations, and lower-case slang as
# people or places. These model entities are dropped.
JARGON = {
    "usb", "rgb", "dlc", "fps", "ai", "lol", "npc", "rpg", "hdmi", "led", "cd",
    "dvd", "hd", "vr", "os", "ui", "pvp", "mmo", "dpi", "aux", "wifi", "lot",
    "qi", "tv", "omg", "imo", "ac",
}


def is_noise(ent) -> bool:
    """True for model entities that the fix round removes."""
    text = ent.text.strip()
    if text.lower() in JARGON:
        return True
    return len(ent) == 1 and text.islower()


# Nouns that are too vague to be a useful aspect.
VAGUE = {
    "thing", "one", "lot", "bit", "way", "time", "day", "year", "month", "week",
    "people", "person", "guy", "kid", "kids", "son", "daughter", "husband",
    "wife", "everything", "something", "anything", "nothing", "reason", "part",
    "kind", "sort", "star", "review", "hour", "minute", "other", "others",
}


def build_nlp() -> Language:
    """en_core_web_sm with an EntityRuler placed BEFORE the statistical NER."""
    nlp = spacy.load(MODEL)
    ruler = nlp.add_pipe("entity_ruler", before="ner", config={"phrase_matcher_attr": None})
    patterns = []
    for label, table in (("PLATFORM", PLATFORMS), ("BRAND", BRANDS), ("GAME", GAMES)):
        for canonical, variants in table.items():
            for variant in variants:
                tokens = [{"LOWER": t.lower_} for t in nlp.make_doc(variant)]
                patterns.append({"label": label, "pattern": tokens, "id": canonical})
    for label, table in CASE_SENSITIVE.items():
        for canonical, variants in table.items():
            for variant in variants:
                tokens = [{"ORTH": t.text} for t in nlp.make_doc(variant)]
                patterns.append({"label": label, "pattern": tokens, "id": canonical})
    ruler.add_patterns(patterns)
    return nlp


# ---------------------------------------------------------------------------
# Per-document extraction
# ---------------------------------------------------------------------------
def entities(doc) -> list[dict]:
    """Entities to show. Model entities removed by the fix round carry
    "dropped": True so the evaluation can report before and after."""
    out = []
    for ent in doc.ents:
        if ent.label_ not in SHOWN_LABELS:
            continue
        from_ruler = bool(ent.ent_id_)
        out.append(
            {
                "text": ent.text,
                "label": ent.label_,
                "start": ent.start_char,
                "end": ent.end_char,
                "name": ent.ent_id_ if from_ruler else ent.text.strip(),
                "src": "ruler" if from_ruler else "model",
                "dropped": (not from_ruler) and is_noise(ent),
            }
        )
    return out


def chunk_phrase(chunk) -> str | None:
    """A noun chunk without determiners/pronouns, lemmatised head."""
    root = chunk.root
    if root.pos_ not in ("NOUN", "PROPN") or root.lemma_.lower() in VAGUE:
        return None
    parts = [
        t.lower_ for t in chunk
        if t.i < root.i and t.dep_ in ("compound", "amod") and t.pos_ in ("NOUN", "PROPN")
    ]
    parts.append(root.lemma_.lower())
    phrase = " ".join(parts)
    return phrase if len(phrase) > 2 and phrase.replace(" ", "").isalpha() else None


def aspect_name(head) -> str | None:
    """'battery life' from the token 'life' (compound nouns joined)."""
    if head.pos_ not in ("NOUN", "PROPN"):
        return None
    lemma = head.lemma_.lower()
    if lemma in VAGUE or not lemma.isalpha() or len(lemma) < 3:
        return None
    left = [t.lower_ for t in head.lefts if t.dep_ == "compound" and t.is_alpha]
    return " ".join(left + [lemma])


def opinion_phrase(adj, negated: bool) -> str:
    """Adjective plus its intensifiers, e.g. 'not very good'."""
    mods = [t.lower_ for t in adj.lefts if t.dep_ == "advmod"]
    if any(t.dep_ == "neg" for t in adj.lefts):
        negated = True
    return " ".join((["not"] if negated else []) + mods + [adj.lower_])


def aspect_pairs(doc) -> list[dict]:
    """(aspect noun, opinion adjective) pairs from two dependency patterns.

    Pattern A, attributive:  "great graphics"      adj --amod--> noun
    Pattern B, predicative:  "the sound is clear"  noun <--nsubj-- verb --acomp--> adj
    Coordinated adjectives ("clear and loud") are followed through conj.
    """
    pairs = []

    def add(noun, adj, negated, pattern):
        name = aspect_name(noun)
        if name and adj.pos_ == "ADJ":
            pairs.append(
                {
                    "aspect": name,
                    "opinion": opinion_phrase(adj, negated),
                    "pattern": pattern,
                    "sentence": adj.sent.text.strip(),
                }
            )

    for tok in doc:
        if tok.dep_ == "amod" and tok.pos_ == "ADJ":
            add(tok.head, tok, False, "amod")
            for conj in tok.conjuncts:
                if conj.pos_ == "ADJ" and conj.i > tok.i:
                    add(tok.head, conj, False, "amod")
        elif tok.dep_ == "acomp" and tok.pos_ == "ADJ":
            verb = tok.head
            negated = any(c.dep_ == "neg" for c in verb.children)
            subjects = [c for c in verb.children if c.dep_ in ("nsubj", "nsubjpass")]
            for subj in subjects:
                add(subj, tok, negated, "nsubj+acomp")
                for conj in tok.conjuncts:
                    if conj.pos_ == "ADJ" and conj.i > tok.i:
                        add(subj, conj, negated, "nsubj+acomp")
    return pairs


def analyze_doc(doc) -> dict:
    chunks = [p for p in (chunk_phrase(c) for c in doc.noun_chunks) if p]
    return {
        "ents": entities(doc),
        "chunks": chunks,
        "pairs": aspect_pairs(doc),
        "adj": [t.lemma_.lower() for t in doc if t.pos_ == "ADJ" and t.is_alpha and not t.is_stop],
        "verb": [t.lemma_.lower() for t in doc if t.pos_ == "VERB" and t.is_alpha and not t.is_stop],
        "tokens": len(doc),
        "sents": sum(1 for _ in doc.sents),
    }


# ---------------------------------------------------------------------------
# Whole-dataset statistics
# ---------------------------------------------------------------------------
def corpus_stats(results: list[dict]) -> dict:
    by_label: dict[str, Counter] = defaultdict(Counter)
    src: dict[tuple[str, str], str] = {}
    review_hits: dict[tuple[str, str], set] = defaultdict(set)
    for idx, res in enumerate(results):
        for ent in res["ents"]:
            key = (ent["label"], ent["name"])
            by_label[ent["label"]][ent["name"]] += 1
            src[key] = ent["src"]
            review_hits[key].add(idx)

    ent_tables = []
    for label in SHOWN_LABELS:
        counter = by_label.get(label)
        if not counter:
            continue
        ent_tables.append(
            {
                "label": label,
                "title": LABEL_NAMES[label],
                "explain": (
                    "custom label added with the EntityRuler"
                    if label in RULER_LABELS else spacy.explain(label)
                ),
                "source": "ruler" if label in RULER_LABELS else "model",
                "total": sum(counter.values()),
                "unique": len(counter),
                "items": [
                    {"name": n, "count": c, "reviews": len(review_hits[(label, n)])}
                    for n, c in counter.most_common(14)
                ],
            }
        )

    chunks = Counter(c for res in results for c in res["chunks"])
    adjs = Counter(a for res in results for a in res["adj"])
    verbs = Counter(v for res in results for v in res["verb"])
    total_ents = sum(len(r["ents"]) for r in results)
    ruler_ents = sum(1 for r in results for e in r["ents"] if e["src"] == "ruler")
    return {
        "entities": ent_tables,
        "entity_total": total_ents,
        "entity_from_ruler": ruler_ents,
        "entity_from_model": total_ents - ruler_ents,
        "noun_chunks": [{"phrase": p, "count": c} for p, c in chunks.most_common(24)],
        "adjectives": [{"lemma": w, "count": c} for w, c in adjs.most_common(18)],
        "verbs": [{"lemma": w, "count": c} for w, c in verbs.most_common(18)],
        "token_total": sum(r["tokens"] for r in results),
        "sentence_total": sum(r["sents"] for r in results),
        "pair_total": sum(len(r["pairs"]) for r in results),
    }


# ---------------------------------------------------------------------------
# displaCy
# ---------------------------------------------------------------------------
ENT_COLORS = {
    "PLATFORM": "#7df9ff", "BRAND": "#ffd166", "GAME": "#ff8fd8",
    "PERSON": "#b9a7ff", "ORG": "#9be7c4", "GPE": "#ffb38a", "PRODUCT": "#a8d1ff",
    "WORK_OF_ART": "#e6c9ff", "NORP": "#d3f2a0", "LOC": "#ffc9c9", "FAC": "#cfd8dc",
}


def render_entities(doc) -> str:
    return displacy.render(
        doc, style="ent", page=False, jupyter=False,
        options={"ents": list(SHOWN_LABELS), "colors": ENT_COLORS},
    )


def render_parse(doc) -> str:
    return displacy.render(
        doc, style="dep", page=False, jupyter=False,
        options={
            "compact": True, "bg": "transparent", "color": "#e9ecff",
            "distance": 105, "font": "Space Grotesk, sans-serif", "word_spacing": 30,
        },
    )
