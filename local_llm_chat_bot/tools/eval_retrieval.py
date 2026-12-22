"""Compare the local search with the scoring it replaced: python tools/eval_retrieval.py [--details]

Questions: tools/retrieval_questions.json.  Texts: the German assembly records, the codebook and
the workshop class definitions of this repository (each record or section is one excerpt), mixed
with invented English manual excerpts.
R@3 / R@6 = questions whose right excerpt is among the first 3 / 6; MRR = mean of 1/rank.
"Weighted" counts German 90 % and English 10 %, the expected use.  Not part of the package.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(HERE.parent))
import lexical_search  # noqa: E402
import local_document_library as library  # noqa: E402

RECORDS = REPO / "thesis" / "fehler_analyse_detailed_records.md"
SECTIONS = {"C:": REPO / "docs" / "Codebook_Baugruppenklassifikation_V2_Text.md",
            "W:": REPO / "workshop" / "Klassendefinition_Workshop.md"}


def excerpts() -> list[tuple[str, str]]:
    data = json.loads((HERE / "retrieval_questions.json").read_text(encoding="utf-8"))
    out = [(f"E{number}", text) for number, text in enumerate(data["english_excerpts"], 1)]
    for block in re.split(r"\n(?=#{2,4} )", RECORDS.read_text(encoding="utf-8")):
        match = re.match(r"### Excel 第 (\d+)", block)
        if match:
            out.append((f"R{match[1]}", block.split("\n", 1)[1]))
    for prefix, path in SECTIONS.items():
        for block in re.split(r"\n(?=#{1,3} )", path.read_text(encoding="utf-8")):
            out.append((prefix + block.split("\n")[0].strip("# "), block))
    return out


def old_scores(question: str, texts: list[str]) -> list[float]:
    """The scoring before BM25: 10 points per question word found anywhere, up to 8 for Chinese characters."""
    words = library._expanded_tokens(question)
    chars = set(re.findall(r"[\u4e00-\u9fff]", question))
    return [10 * sum(1 for word in words if word in text.lower()) + min(8, len(chars & set(text))) for text in texts]


def new_scores(question: str, texts: list[str]) -> list[float]:
    return lexical_search.bm25(texts, lexical_search.question_terms(question))


def rank(scores: list[float], gold: list[int]) -> float:
    """Rank of the best right excerpt; excerpts with the same score share the middle rank."""
    best = max(scores[index] for index in gold)
    others = [score for index, score in enumerate(scores) if index not in gold]
    return 1 + sum(score > best for score in others) + sum(score == best for score in others) / 2


def evaluate() -> tuple[list[dict], dict[str, list[float]]]:
    items = excerpts()
    texts = [text for _name, text in items]
    questions = json.loads((HERE / "retrieval_questions.json").read_text(encoding="utf-8"))["questions"]
    ranks: dict[str, list[float]] = {"old": [], "new": []}
    for question in questions:
        gold = [index for index, (name, _text) in enumerate(items)
                if any(name == key or (key.startswith("C:") and name.startswith(key)) for key in question["gold"])]
        if not gold:
            raise SystemExit(f"No excerpt for {question['gold']}")
        ranks["old"].append(rank(old_scores(question["q"], texts), gold))
        ranks["new"].append(rank(new_scores(question["q"], texts), gold))
    return questions, ranks


def mrr(values: list[float]) -> float:
    return sum(1 / value for value in values) / len(values)


if __name__ == "__main__":
    questions, ranks = evaluate()
    groups = [("German", "lang", "de"), ("English", "lang", "en"), ("de->en text", "kind", "english text"), ("part numbers", "kind", "id"),
              ("same words", "kind", "word"), ("compounds", "kind", "compound"), ("other words", "kind", "sense")]
    print(f"{'':14}{'n':>3}  {'R@3 old/new':>12} {'R@6 old/new':>12} {'MRR old/new':>13}")
    for label, field, value in groups:
        pair = [[r for r, q in zip(ranks[key], questions) if q[field] == value] for key in ("old", "new")]
        cells = [f"{sum(r <= k for r in pair[0])}/{sum(r <= k for r in pair[1])}" for k in (3, 6)]
        print(f"{label:14}{len(pair[0]):>3}  {cells[0]:>12} {cells[1]:>12} {mrr(pair[0]):>7.2f}/{mrr(pair[1]):.2f}")
    weighted = [0.9 * mrr([r for r, q in zip(ranks[key], questions) if q["lang"] == "de"])
                + 0.1 * mrr([r for r, q in zip(ranks[key], questions) if q["lang"] == "en"]) for key in ("old", "new")]
    better = sum(new < old for old, new in zip(ranks["old"], ranks["new"]))
    worse = sum(new > old for old, new in zip(ranks["old"], ranks["new"]))
    print(f"Weighted MRR (90 % German) {weighted[0]:.2f} -> {weighted[1]:.2f}; per question: {better} better, {worse} worse")
    if "--details" in sys.argv:
        for question, old, new in zip(questions, ranks["old"], ranks["new"]):
            print(f"{old:6.1f} -> {new:5.1f}  {question['q']}")
