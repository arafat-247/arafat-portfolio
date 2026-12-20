#!/usr/bin/env python3
"""Draft new reporting case studies from Arafat's own published stories.

Runs in the deploy workflow after new stories are fetched. It never publishes
anything: drafts go to content/case-study-drafts.json, which the site does not
build. A draft becomes public only when it is promoted with
scripts/promote_case_study.py after its written sections are filled in.

Everything a draft holds is taken word for word from the saved story:
key figures, evidence sentences, one quote with its speaker, co-authors and
related stories from the archive. Nothing is invented.
"""
from __future__ import annotations

import html
import json
import re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "content"
ARTICLES = CONTENT / "articles"
STUDIES = CONTENT / "case-studies.json"
DRAFTS = CONTENT / "case-study-drafts.json"

POOL_SIZE = 12          # how many open drafts to keep at most
MIN_WORDS = 600         # short items rarely make a case study
MIN_FIGURES = 3         # the story must carry at least this many numeric facts
SINCE = "2023-01-01"    # older stories are left alone
OWN_NAMES = ("arafat rahaman", "md arafat rahaman", "arafat")
WRITTEN_FIELDS = ("title", "description", "question", "reporting_note", "why_it_matters")

STOP = set("""a an the of in on at to for and or but with without from by as is are was were be been being
this that these those it its into over under after before about amid against between than more most less
new govt government bangladesh dhaka says said will can not no yet still why how what who when where
""".split())

NUM_RE = re.compile(r"(?<![\w/])(?:Tk\s*)?\d[\d,]*(?:\.\d+)?(?:\s*(?:percent|%|lakh|crore|million|billion))?", re.I)
QUOTE_RE = re.compile(r"[\u201c\"]([^\u201d\"]{40,320})[\u201d\"]")
SAID_AFTER = re.compile(r"[\u201d\"]\s*,?\s*(?:said|says|told)\s+([A-Z][\w.'\- ]{2,60}?)(?:,|\.|\s+(?:of|at|from|who|adding|told)\b)")
SAID_BEFORE = re.compile(r"([A-Z][\w.'\- ]{2,60}?)\s+(?:said|says|told [\w ]{2,30}?)[,:]\s*[\u201c\"]")


def load_json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return default


def paragraphs(body_html: str) -> list[str]:
    parts = re.split(r"</p>|<br\s*/?>", body_html or "", flags=re.I)
    out = []
    for p in parts:
        t = html.unescape(re.sub(r"<[^>]+>", " ", p))
        t = re.sub(r"\s+", " ", t).strip()
        if t:
            out.append(t)
    return out


def sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z\u201c\"])", text) if s.strip()]


def coauthors(article: dict) -> list[str]:
    raw = str(article.get("original_authors") or "")
    raw = re.sub(r"[\[\]']", "", raw)
    names = [n.strip() for n in re.split(r",| and ", raw) if n.strip()]
    return [n for n in names if n.lower() not in OWN_NAMES]


def is_bylined(article: dict) -> bool:
    if article.get("status") != "published":
        return False
    if article.get("credit_type_override") == "contribution":
        return False
    return str(article.get("verified_author")).lower() == "true"


def figure_sentences(paras: list[str]) -> list[str]:
    found = []
    for p in paras:
        if QUOTE_RE.search(p):
            continue  # keep figures to the reporter's own sentences
        for s in sentences(p):
            nums = [n for n in NUM_RE.findall(s) if not re.fullmatch(r"(19|20)\d\d", n.strip())]
            if nums and 50 <= len(s) <= 260:
                found.append(s)
    return found


UNIT_RE = re.compile(r"(?:Tk\s*)?\d[\d,]*(?:\.\d+)?\s*(?:percent|%|lakh|crore|million|billion)?", re.I)


def clean_value(m: re.Match, s: str) -> str | None:
    value = m.group(0).strip().rstrip(",.")
    before = s[max(0, m.start() - 1):m.start()]
    after = s[m.end():m.end() + 1]
    if before in ("-", "/") or before.isalpha() or after in ("-", "/") or after.isalpha():
        return None                      # GPA-5, class-3, 400-year, 2024-25
    digits = re.sub(r"\D", "", value.split(".")[0])
    has_unit = bool(re.search(r"percent|%|lakh|crore|million|billion|tk", value, re.I))
    if re.fullmatch(r"(19|20)\d\d", digits) and not has_unit:
        return None                      # a year, not a figure
    if len(digits) < 2 and not has_unit:
        return None                      # single digits rarely stand alone
    return value


def figure_cards(lines: list[str]) -> list[list[str]]:
    """Turn evidence sentences into [value, label] pairs, both taken from the sentence."""
    cards, seen = [], set()
    for s in lines:
        for m in UNIT_RE.finditer(s):
            value = clean_value(m, s)
            if not value or value in seen:
                continue
            rest = s[m.end():].strip(" ,;:")
            label = re.split(r"[,;:(]| according to | while | but | as per ", rest)[0].strip().rstrip(".")
            if (12 <= len(label) <= 90 and label[:1].isalpha() and len(label.split()) >= 3
                    and not label[-1].isdigit() and not re.match(r"(?:to|and|or|from|than)\b", label)):
                cards.append([value, label])
                seen.add(value)
                break
        if len(cards) == 3:
            break
    return cards


def find_voice(paras: list[str]) -> list[str]:
    for i, p in enumerate(paras):
        for m in QUOTE_RE.finditer(p):
            quote = m.group(1).strip()
            if quote.endswith(","):
                quote = quote[:-1] + "."
            window = p[max(0, m.start() - 120): m.end() + 140]
            who = None
            a = SAID_AFTER.search(p, m.end() - 1)
            if a and a.start() - m.end() < 4:
                who = a.group(1)
            if not who:
                b = None
                for b in SAID_BEFORE.finditer(window):
                    pass
                if b:
                    who = b.group(1)
            if who:
                who = re.sub(r"^(?:But|And|However|Contacted)\s+", "", who).strip()
                if who.lower() not in ("he", "she", "they", "it", "the official", "an official"):
                    return [quote, who]
    return []


def title_words(title: str) -> set[str]:
    words = re.findall(r"[a-z]{4,}", title.lower())
    return {w for w in words if w not in STOP}


def related(article: dict, pool: list[dict]) -> list[str]:
    mine = title_words(article.get("title", ""))
    scored = []
    for other in pool:
        if other is article or other.get("local_url") == article.get("local_url"):
            continue
        overlap = len(mine & title_words(other.get("title", "")))
        if overlap >= 2:
            scored.append((overlap, str(other.get("date_published", "")), other["local_url"]))
    scored.sort(reverse=True)
    return [u for _, _, u in scored[:3]]


def slugify(title: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return s[:70].rstrip("-")


def score(article: dict, figs: int, voice: bool) -> float:
    words = int(article.get("word_count") or 0)
    return round(min(words, 1400) / 200 + figs * 1.5 + (3 if voice else 0), 2)


def build_draft(article: dict, pool: list[dict]) -> dict | None:
    paras = paragraphs(article.get("body_html", ""))
    lines = figure_sentences(paras)
    if len(lines) < MIN_FIGURES:
        return None
    voice = find_voice(paras)
    cards = figure_cards(lines)
    if len(cards) < 2:
        return None
    return {
        "status": "draft",
        "slug": slugify(article.get("title", "")),
        "source_path": article["local_url"],
        "source_title": article.get("title", ""),
        "source_url": article.get("source_url", ""),
        "date_published": str(article.get("date_published", ""))[:10],
        "coauthors": coauthors(article),
        "figures": cards,
        "evidence": lines[:3],
        "voice": voice,
        "related": related(article, pool),
        "topics": [t for t in [str(article.get("category") or "").strip()] if t and t.lower() != "news"],
        "title": "",
        "description": "",
        "question": "",
        "reporting_note": "",
        "why_it_matters": "",
        "score": score(article, len(lines), bool(voice)),
        "needs": list(WRITTEN_FIELDS),
    }


def main() -> None:
    articles = []
    for f in ARTICLES.glob("*.json"):
        a = load_json(f, None)
        if isinstance(a, dict) and a.get("local_url"):
            articles.append(a)
    own = [a for a in articles if is_bylined(a)]
    published_paths = {s.get("source_path") for s in load_json(STUDIES, {}).get("case_studies", [])}
    data = load_json(DRAFTS, {"drafts": []})
    drafts = [d for d in data.get("drafts", []) if d.get("source_path") not in published_paths]
    known = {d["source_path"] for d in drafts} | published_paths | set(data.get("dismissed", []))

    candidates = []
    for a in own:
        if a["local_url"] in known:
            continue
        if a.get("stream") != "reporting":
            continue
        if str(a.get("date_published", "")) < SINCE or int(a.get("word_count") or 0) < MIN_WORDS:
            continue
        d = build_draft(a, own)
        if d:
            candidates.append(d)
    candidates.sort(key=lambda d: (d["score"], d["date_published"]), reverse=True)

    room = max(0, POOL_SIZE - len(drafts))
    added = candidates[:room]
    drafts += added
    drafts.sort(key=lambda d: (d.get("score", 0), d.get("date_published", "")), reverse=True)
    for d in drafts:
        d["needs"] = [f for f in WRITTEN_FIELDS if not str(d.get(f) or "").strip()]
    out = {
        "note": "Drafts are not shown on the site. Fill in the written fields, then run scripts/promote_case_study.py SLUG.",
        "updated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "dismissed": data.get("dismissed", []),
        "drafts": drafts,
    }
    DRAFTS.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Case study drafts: {len(drafts)} open, {len(added)} new, {len(candidates)} candidates")


if __name__ == "__main__":
    main()
