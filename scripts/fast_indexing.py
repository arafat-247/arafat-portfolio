#!/usr/bin/env python3
"""Help search engines find new stories quickly.

  python scripts/fast_indexing.py build
      Writes a news sitemap (stories from the last two days, as Google News
      asks), the IndexNow key file, and lists the news sitemap in robots.txt.

  python scripts/fast_indexing.py ping OLD_SITEMAP
      Run after deploying. Compares the new sitemap with the one that was live
      before, and tells IndexNow (used by Bing, Yandex, Seznam, Naver and
      others) about pages that are new. It sends nothing when nothing is new.

The IndexNow key is public by design: search engines check it by fetching
the key file from the site.
"""
from __future__ import annotations

import html
import json
import re
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
SITE = "https://arafatrahaman.com"
HOST = "arafatrahaman.com"
KEY = "043b7828947c4083f3fdf8fd41e65174"
NAME = "Arafat Rahaman"
LOC_RE = re.compile(r"<loc>([^<]+)</loc>")


def articles() -> list[dict]:
    out = []
    for f in (ROOT / "content" / "articles").glob("*.json"):
        a = json.loads(f.read_text(encoding="utf-8"))
        if a.get("status") == "published" and a.get("local_url") and a.get("date_published"):
            out.append(a)
    return out


def build() -> None:
    now = datetime.now(timezone.utc)
    rows = []
    for a in articles():
        try:
            when = datetime.fromisoformat(str(a["date_published"]))
        except ValueError:
            continue
        if when.tzinfo is None:
            when = when.replace(tzinfo=timezone.utc)
        if now - when <= timedelta(days=2) and (DIST / a["local_url"] / "index.html").exists():
            rows.append((when, a))
    rows.sort(key=lambda r: r[0], reverse=True)
    items = "".join(
        f"<url><loc>{SITE}/{html.escape(a['local_url'])}</loc><news:news><news:publication>"
        f"<news:name>{NAME}</news:name><news:language>en</news:language></news:publication>"
        f"<news:publication_date>{when.isoformat()}</news:publication_date>"
        f"<news:title>{html.escape(a.get('title', ''))}</news:title></news:news></url>"
        for when, a in rows[:1000]
    )
    (DIST / "news-sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        'xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">' + items + "</urlset>\n",
        encoding="utf-8",
    )
    (DIST / f"{KEY}.txt").write_text(KEY, encoding="utf-8")
    robots = DIST / "robots.txt"
    text = robots.read_text(encoding="utf-8") if robots.exists() else "User-agent: *\nAllow: /\n"
    if "news-sitemap.xml" not in text:
        text = text.rstrip("\n") + f"\nSitemap: {SITE}/news-sitemap.xml\n"
        robots.write_text(text, encoding="utf-8")
    print(f"Fast indexing: news sitemap with {len(rows)} stories from the last two days, IndexNow key file written")


def ping(old_path: str) -> int:
    new = set(LOC_RE.findall((DIST / "sitemap.xml").read_text(encoding="utf-8")))
    try:
        old = set(LOC_RE.findall(Path(old_path).read_text(encoding="utf-8")))
    except OSError:
        old = set()
    if not old:
        print("IndexNow: no earlier sitemap to compare with, sending nothing")
        return 0
    fresh = sorted(u for u in new - old if u.startswith(SITE + "/"))[:100]
    if not fresh:
        print("IndexNow: no new pages")
        return 0
    body = json.dumps({"host": HOST, "key": KEY, "keyLocation": f"{SITE}/{KEY}.txt", "urlList": fresh}).encode()
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=body,
                                 headers={"Content-Type": "application/json; charset=utf-8"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            print(f"IndexNow: sent {len(fresh)} new pages, answer {r.status}")
    except Exception as exc:  # a failed ping must never fail the deploy
        print(f"IndexNow: could not send ({exc})")
    return 0


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "build":
        build()
    elif len(sys.argv) > 2 and sys.argv[1] == "ping":
        sys.exit(ping(sys.argv[2]))
    else:
        print(__doc__)
