"""BM25 ranking for the local document search (German material, German or English questions).

BM25 (Robertson & Zaragoza 2009): a rare question word counts more than a common one, a
repeated word counts less each time, long excerpts get no bonus.  Added for this material:

- part and type numbers ("8MR-2211.04") are matched as a whole, besides their parts;
- a question word inside a longer word ("Achse" in "Hubachse") counts, but less;
- technical words also look for their counterpart in the other language (GLOSSARY).

The IDF is the always-positive form, so it also works for one or two short files.
Compare changes with tools/eval_retrieval.py.
"""
from __future__ import annotations

import math
import re
from collections import Counter
from functools import lru_cache

K1, B = 1.2, 0.75
PART_WEIGHT = 0.5      # a question word found only inside a longer word
MIN_PART = 4           # shorter words are never looked for inside others
MAX_TERMS = 200        # a pasted text as question: its first words are enough and keep the search fast
EXPANSION_WEIGHT = 0.5  # synonyms and translations added to the question

STOPWORDS = frozenset("""
aber als am an auch auf aus bei beim bin bis da damit dann das dass dem den denn der des dessen die dies diese dieser
dieses doch dort du durch ein eine einem einen einer eines er es etwas für gegen gibt hab habe haben hat hatte hier ich
ihr im in ins ist ja kann kein keine können man mehr mein mit muss nach noch nur ob oder ohne sein sich sie sind so
soll über um und uns unter vom von vor war warum was weil welche welchem welchen welcher welches wenn wer werden wie
wieso wird wo wofür wozu wurde wurden zu zum zur zwischen
a an and are as at be been but by can did do does for from has have how i if in into is it its me my of on or our
should that the their there these this those to was we were what when where which who why will with you your
""".split())

GLOSSARY = {
    "actuator": "aktor antrieb", "assembly": "baugruppe", "axis": "achse", "axes": "achsen", "ball": "kugel",
    "base": "grundplatte gestell", "bearing": "lager", "belt": "riemen zahnriemen", "bolt": "schraube",
    "bracket": "halter", "bushing": "büchse buchse", "cable": "kabel leitung", "carriage": "schlitten",
    "chain": "kette", "clamp": "klemm spann", "column": "säule", "connector": "stecker anschluss",
    "conveyor": "förder rollenbahn", "count": "zählen mitzählen", "coupling": "kupplung", "cover": "abdeckung",
    "cylinder": "zylinder", "datasheet": "datenblatt", "diameter": "durchmesser", "dimension": "abmessung maß",
    "drawing": "zeichnung", "drive": "antrieb", "ejector": "ejektor", "electric": "elektrisch", "feed": "zuführ",
    "fixture": "aufnahme vorrichtung", "force": "kraft", "frame": "gestell rahmen", "gear": "getriebe zahnrad",
    "gantry": "portal", "grip": "greif", "gripper": "greifer", "guide": "führung", "height": "höhe",
    "holder": "halter aufnahme", "hose": "schlauch", "housing": "gehäuse",
    "interface": "schnittstelle anschluss", "length": "länge", "lift": "hub",
    "lifter": "ausheber hub", "load": "last", "manual": "handbuch", "material": "werkstoff material",
    "measure": "messen", "mount": "montage befestigung", "pallet": "palette", "part": "teil bauteil",
    "pillar": "säule", "plate": "platte", "pressure": "druck", "pump": "pumpe", "quantity": "menge anzahl",
    "rail": "schiene", "robot": "roboter", "roller": "rolle", "rotary": "dreh rund", "rotate": "drehen",
    "rotation": "dreh rotation", "screw": "schraube", "shaft": "welle", "slide": "schlitten", "speed": "geschwindigkeit",
    "spindle": "spindel", "spring": "feder", "stroke": "hub", "suction": "saug", "supplier": "lieferant",
    "supply": "versorgung", "swivel": "schwenk", "table": "tisch", "tool": "werkzeug", "torque": "drehmoment",
    "vacuum": "vakuum", "valve": "ventil", "weight": "gewicht", "width": "breite", "wire": "leitung draht",
    "workpiece": "werkstück",
    # Manuals and data sheets.
    "accuracy": "genauigkeit", "adjust": "einstell justier", "air": "luft druckluft", "ambient": "umgebung",
    "angle": "winkel", "clean": "reinig", "connection": "anschluss verbindung", "current": "strom",
    "cycle": "zyklus takt", "damage": "schaden beschädig", "delivery": "lieferung", "disposal": "entsorg",
    "energy": "energie", "error": "fehler störung", "fasten": "befestig", "finger": "finger", "jaw": "backe",
    "lubricate": "schmier", "maintenance": "wartung", "manufacturer": "hersteller", "maximum": "maximal höchst",
    "motor": "motor", "noise": "lärm geräusch", "operating": "betrieb", "payload": "traglast nutzlast",
    "permissible": "zulässig", "pitch": "steigung", "position": "position stellung", "power": "leistung",
    "reach": "reichweite", "repair": "reparatur reparier", "repeatability": "wiederholgenauigkeit",
    "replace": "austausch tausch ersetz", "safety": "sicherheit", "seal": "dichtung", "sensor": "sensor fühler",
    "spare": "ersatzteil", "storage": "lagerung", "switch": "schalter", "temperature": "temperatur",
    "tension": "spannung", "tighten": "anzieh", "tolerance": "toleranz", "transport": "transport",
    "voltage": "spannung", "warranty": "gewährleistung garantie", "wear": "verschleiß",
}

_ENGLISH: dict[str, set[str]] = {}
for _english, _german in GLOSSARY.items():
    for _term in _german.split():
        _ENGLISH.setdefault(_term, set()).add(_english)

_JOINED = re.compile(r"\w+(?:[.\-/]\w+)+")
_HAN = "\u4e00-\u9fff"
_WORD = re.compile(rf"[^\W_{_HAN}]{{2,}}")
_HAN_RUN = re.compile(rf"[{_HAN}]{{2,}}")


def excerpt(chunk: dict) -> str:
    """What is searched and sent: the text, after the table header or sentence it belongs to."""
    return "\n".join(filter(None, (chunk.get("lead"), chunk["text"])))


def words(text: str) -> list[str]:
    """Lower-case words of two or more characters, each part number also as a whole.

    Chinese has no spaces: it is cut into overlapping pairs of characters."""
    text = text.lower()
    pairs = [run[i:i + 2] for run in _HAN_RUN.findall(text) for i in range(len(run) - 1)]
    numbers = [part for part in _JOINED.findall(text) if any(char.isdigit() for char in part)]
    return _WORD.findall(text) + numbers + pairs


@lru_cache(maxsize=8192)
def _counts(text: str) -> tuple[Counter, int]:
    counts = Counter(word for word in words(text) if word not in STOPWORDS)
    return counts, sum(counts.values())


def translations(question: str) -> set[str]:
    """Counterparts of the technical words in the question: English to German and German to English."""
    out: set[str] = set()
    for word in words(question):
        for form in (word, word[:-1] if word.endswith("s") else word, word[:-2] if word.endswith(("es", "ed")) else word):
            if form in GLOSSARY:
                out.update(GLOSSARY[form].split())
                break
        for german, english in _ENGLISH.items():
            # "Betriebsdruck" contains two known words; short ones only count at the start or end.
            if german in word if len(german) > 5 else word.startswith(german) or word.endswith(german):
                out |= english
    return out - set(words(question))


def question_terms(question: str, extra: set[str] | frozenset[str] = frozenset(), glossary: bool = True) -> dict[str, float]:
    """The words to look for and their weights."""
    terms = {word: 1.0 for word in words(question) if word not in STOPWORDS}
    for word in set(extra) | (translations(question) if glossary else set()):
        terms.setdefault(word, EXPANSION_WEIGHT)
    return terms


def bm25(texts: list[str], terms: dict[str, float], part_weight: float = PART_WEIGHT) -> list[float]:
    """One score per text; 0.0 means no question word occurs in it."""
    if not texts or not terms:
        return [0.0] * len(texts)
    counted = [_counts(text) for text in texts]
    # word -> its texts and counts, so a question word touches only the texts that contain it
    postings: dict[str, list[tuple[int, int]]] = {}
    for index, (counts, _length) in enumerate(counted):
        for word, number in counts.items():
            postings.setdefault(word, []).append((index, number))
    average = sum(length for _counted, length in counted) / len(counted) or 1.0
    scores = [0.0] * len(texts)
    for term, weight in list(terms.items())[:MAX_TERMS]:
        longer = [word for word in postings if len(word) > len(term) and term in word] \
            if part_weight and len(term) >= MIN_PART and term.isalpha() else []
        frequencies: dict[int, float] = {}
        for word, share in [(term, 1.0), *((word, part_weight) for word in longer)]:
            for index, number in postings.get(word, ()):
                frequencies[index] = frequencies.get(index, 0.0) + share * number
        if not frequencies:
            continue
        idf = math.log(1 + (len(texts) - len(frequencies) + 0.5) / (len(frequencies) + 0.5))
        for index, frequency in frequencies.items():
            norm = K1 * (1 - B + B * counted[index][1] / average)
            scores[index] += weight * idf * frequency * (K1 + 1) / (frequency + norm)
    return scores
