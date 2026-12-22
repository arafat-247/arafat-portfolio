#!/usr/bin/env python3
"""Topic-based "Read next" at the end of every story page.

The end of each story used to show the three nearest stories from the same
section. This picks the three stories closest in subject instead: same story
series first, then same beat, then the most shared distinctive words in the
headline and summary. Only bylined pieces are suggested. The card design is
unchanged: cards are reused from the existing blocks where possible.
"""
from __future__ import annotations

import html
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
sys.path.insert(0, str(ROOT / "scripts"))

SECTION_RE = re.compile(r'<section class="portfolio-related" data-seo-related="1".*?</section>', re.S)
CARD_RE = re.compile(r'<article class="portfolio-related-card">.*?</article>', re.S)
HREF_RE = re.compile(r'<a class="portfolio-related-card__image" href="([^"]+)"')
STOP = set("""a an the of in on at to for and or but with from by as is are was were be been this that these those it its
into over under after before about amid against between than more most less new govt government bangladesh dhaka says said
will can not no yet still why how what who when where their they them his her he she we our you your has have had do does
did one two three year years per cent percent also only just all any some many much very up down out off here there
""".split())
MIN_SCORE = 8  # weaker matches keep the existing block
WORD_RE = re.compile(r"[a-z][a-z0-9\-]+")


def words(text: str) -> set[str]:
    return {w for w in WORD_RE.findall(text.casefold()) if w not in STOP}


def load_items():
    data = json.loads((DIST / "data" / "portfolio-features.json").read_text(encoding="utf-8"))
    bodies = {}
    for f in (ROOT / "content" / "articles").glob("*.json"):
        art = json.loads(f.read_text(encoding="utf-8"))
        text = html.unescape(re.sub(r"<[^>]+>", " ", art.get("body_html", "")))
        bodies[art.get("local_url")] = " ".join(text.split()[:180])
    items = []
    for a in data.get("articles", []):
        series = a.get("series") or []
        if isinstance(series, str):
            try:
                series = json.loads(series)
            except json.JSONDecodeError:
                series = []
        a["series"] = series
        a["title_words"] = words(a.get("title", ""))
        a["words"] = words(f'{a.get("title", "")} {a.get("excerpt", "")} {bodies.get(a.get("local_url"), "")}')
        items.append(a)
    return items, {d["slug"]: d for d in data.get("beats", [])}, {d["slug"]: d for d in data.get("series", [])}


def pick(item: dict, pool: list[dict], idf: dict) -> list[dict]:
    scored = []
    for other in pool:
        if other["local_url"] == item["local_url"]:
            continue
        s = sum(idf.get(w, 0) for w in item["words"] & other["words"]) / 4
        s += sum(idf.get(w, 0) for w in item["title_words"] & other["title_words"])
        if set(item["series"]) & set(other["series"]):
            s += 6
        if item.get("beat") not in (None, "other") and other.get("beat") == item.get("beat"):
            s += 2
        if s >= MIN_SCORE:
            scored.append((s, str(other.get("date_published", "")), other))
    scored.sort(key=lambda t: (t[0], t[1]), reverse=True)
    out, seen_titles = [], set()
    for _, _, other in scored:
        key = other.get("title", "").casefold()[:40]
        if key in seen_titles:
            continue
        seen_titles.add(key)
        out.append(other)
        if len(out) == 3:
            break
    return out


def heading(item: dict, beats: dict, series: dict) -> tuple[str, str, str]:
    if item["series"] and item["series"][0] in series:
        d = series[item["series"][0]]
        return d["title"], f'/collections/{d["slug"]}/', f'All on {d["title"].lower()}'
    if item.get("beat") in beats:
        d = beats[item["beat"]]
        return d["title"], f'/collections/{d["slug"]}/', f'All on {d["title"].lower()}'
    return "my reporting", "/all-work/", "All my work"


def main() -> int:
    import build_case_studies as bcs
    items, beats, series = load_items()
    pool = [a for a in items if a.get("credit_type") == "byline" and a.get("local_url", "").startswith(("stories/", "thoughts/"))]
    df = Counter(w for a in pool for w in a["words"])
    idf = {w: math.log(len(pool) / n) for w, n in df.items() if n > 1}
    by_url = {a["local_url"]: a for a in items}

    pages = list((DIST / "stories").glob("*/index.html")) + list((DIST / "thoughts").glob("*/index.html"))
    cards: dict[str, str] = {}
    for page in pages:
        m = SECTION_RE.search(page.read_text(encoding="utf-8"))
        if m:
            for card in CARD_RE.findall(m.group(0)):
                h = HREF_RE.search(card)
                if h:
                    cards.setdefault(h.group(1), card)

    changed = 0
    bcs.TITLES = bcs.story_titles()
    for page in pages:
        rel = page.parent.relative_to(DIST).as_posix() + "/"
        item = by_url.get(rel)
        doc = page.read_text(encoding="utf-8")
        m = SECTION_RE.search(doc)
        if not item or not m:
            continue
        chosen = pick(item, pool, idf)
        if len(chosen) < 3:
            continue
        topic, link, link_label = heading(item, beats, series)
        grid = ""
        for other in chosen:
            href = "/" + other["local_url"]
            grid += cards.get(href) or bcs.related_card(href, other.get("title", ""))
        block = (
            '<section class="portfolio-related" data-seo-related="1" aria-label="Read next">'
            '<div class="portfolio-related__head"><div>'
            '<span class="portfolio-related__kicker">Read next</span>'
            '<h2>More on this topic</h2></div>'
            f'<a class="portfolio-related__all" href="{link}">{html.escape(link_label)} →</a>'
            '</div>'
            f'<div class="portfolio-related__grid">{grid}</div>'
            '</section>'
        )
        page.write_text(doc[: m.start()] + block + doc[m.end():], encoding="utf-8")
        changed += 1
    print(f"Read next: {changed} story pages now suggest stories on the same subject")
    return 0


if __name__ == "__main__":
    sys.exit(main())
