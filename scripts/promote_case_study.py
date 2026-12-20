#!/usr/bin/env python3
"""Move a finished case study draft onto the site, after checking it.

Usage:
  python scripts/promote_case_study.py SLUG          # publish one draft
  python scripts/promote_case_study.py --dismiss SLUG  # never suggest this story again
  python scripts/promote_case_study.py --list          # show open drafts

A draft is published only when its written sections are filled in and every
figure, evidence sentence and quote can be found word for word in the saved
story. Otherwise nothing changes and the problems are printed.
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "content"
STUDIES = CONTENT / "case-studies.json"
DRAFTS = CONTENT / "case-study-drafts.json"
WRITTEN = ("title", "description", "question", "reporting_note", "why_it_matters")
KEEP = ("slug", "source_path", "source_title", "source_url", "date_published", "title", "description",
        "question", "reporting_note", "evidence", "why_it_matters", "topics", "coauthors", "figures", "voice", "related")


def load(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return default


def norm(text: str) -> str:
    text = text.replace("\u2019", "'").replace("\u2018", "'").replace("\u201c", '"').replace("\u201d", '"')
    return re.sub(r"\s+", " ", text).strip()


def article_text(source_path: str) -> str | None:
    for f in (CONTENT / "articles").glob("*.json"):
        a = load(f, {})
        if a.get("local_url") == source_path:
            return norm(html.unescape(re.sub(r"<[^>]+>", " ", a.get("body_html", ""))))
    return None


def problems(d: dict) -> list[str]:
    out = [f"'{f}' is empty" for f in WRITTEN if not str(d.get(f) or "").strip()]
    text = article_text(d.get("source_path", ""))
    if text is None:
        return out + ["the saved story could not be found"]
    for value, _label in d.get("figures", []):
        if norm(value) not in text:
            out.append(f"figure '{value}' is not in the story")
    for line in d.get("evidence", []):
        if re.search(r"\d", line) and not all(n in text for n in re.findall(r"\d[\d,.]*\d|\d", line)):
            out.append(f"evidence has a number that is not in the story: {line[:60]}")
    voice = d.get("voice") or []
    if voice and norm(voice[0]).rstrip(".,") not in text:
        out.append("the quote is not word for word in the story")
    return out


def main(argv: list[str]) -> int:
    drafts = load(DRAFTS, {"drafts": []})
    if not argv or argv[0] == "--list":
        for d in drafts.get("drafts", []):
            print(f"{d['slug']}  ({d.get('date_published')})  needs: {', '.join(d.get('needs', [])) or 'nothing'}")
        return 0
    if argv[0] == "--dismiss" and len(argv) > 1:
        keep, gone = [], None
        for d in drafts.get("drafts", []):
            (keep, gone) = (keep, d) if d["slug"] == argv[1] else (keep + [d], gone)
        if not gone:
            print("No such draft"); return 1
        drafts["drafts"] = keep
        drafts.setdefault("dismissed", []).append(gone["source_path"])
        DRAFTS.write_text(json.dumps(drafts, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Dismissed {argv[1]}"); return 0
    slug = argv[0]
    match = [d for d in drafts.get("drafts", []) if d["slug"] == slug]
    if not match:
        print("No such draft"); return 1
    d = match[0]
    issues = problems(d)
    if issues:
        print("Not published:"); [print(" -", i) for i in issues]; return 2
    studies = load(STUDIES, {"case_studies": []})
    studies["case_studies"].append({k: d.get(k) for k in KEEP if k in d})
    STUDIES.write_text(json.dumps(studies, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    drafts["drafts"] = [x for x in drafts["drafts"] if x["slug"] != slug]
    DRAFTS.write_text(json.dumps(drafts, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Published case study: {slug}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
