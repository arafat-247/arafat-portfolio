#!/usr/bin/env python3
"""Build the CV page and the "By the numbers" charts page.

Every fact comes from content/settings.json or from figures printed word for
word in Arafat's own saved stories. Nothing is invented. Each chart names and
links the story its figures come from.

Pages are made from the built About page, so they share the site's header,
footer, styles and scripts.
"""
from __future__ import annotations

import html
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
SETTINGS = json.loads((ROOT / "content" / "settings.json").read_text(encoding="utf-8"))
SITE = "https://arafatrahaman.com"
CV_PDF = "assets/cv/arafat-rahaman-cv.pdf"
NEWSLETTER = None  # set to a sign-up form address once a service is chosen

e = html.escape

PAGE_CSS = """
.xpage{display:grid;gap:18px;grid-template-columns:minmax(0,1fr)}
.xpage>*,.xcols>*,.chartgrid>*{min-width:0}
.xcard p{overflow-wrap:anywhere}
.xcard{background:#eee7da;border:1px solid #c9bba3;border-radius:22px;padding:22px 24px;color:#1f2b28}
.xcard h2{font-size:1.15rem;margin:0 0 12px;letter-spacing:-.01em}
.xcard p{margin:0 0 8px;line-height:1.6}
.xcard .eyebrow{display:inline-block;margin-bottom:8px}
.xrow{display:grid;grid-template-columns:120px 1fr;gap:6px 18px;padding:10px 0;border-top:1px solid #d8ccb6}
.xrow:first-of-type{border-top:0}
.xrow>span{font-weight:700;color:#94553f;font-size:.88rem;padding-top:2px}
.xrow strong{display:block;font-size:1rem}
.xrow small{display:block;color:#4d5a55;font-size:.88rem;margin-top:2px;line-height:1.5}
.xrow a{color:#173e38}
.xtop{display:flex;flex-wrap:wrap;gap:10px 14px;align-items:center;justify-content:space-between}
.xtop p{margin:0;color:#3f4b47}
.xbtn{display:inline-flex;align-items:center;gap:8px;background:#173e38;color:#f1ead9!important;border-radius:999px;padding:10px 18px;font-weight:700;text-decoration:none;font-size:.92rem}
.xtags{display:flex;flex-wrap:wrap;gap:8px;margin:0;padding:0;list-style:none}
.xtags li{background:#e2d6bf;border-radius:999px;padding:5px 12px;font-size:.86rem}
.xlinks a{color:#173e38;margin-right:14px;white-space:nowrap;line-height:1.9}
.xcols{display:grid;grid-template-columns:1fr 1fr;gap:18px}
.chart{margin:4px 0 0;padding:0;list-style:none;display:grid;gap:9px}
.chart li{display:grid;grid-template-columns:minmax(110px,180px) 1fr 62px;gap:10px;align-items:center;font-size:.9rem}
.chart .bar{height:14px;border-radius:999px;background:#e0d4bd;overflow:hidden}
.chart .bar i{display:block;height:100%;border-radius:999px;background:#86ab9c}
.chart li.hi .bar i{background:#a9654e}
.chart li.lo .bar i{background:#d3b273}
.chart b{text-align:right;font-variant-numeric:tabular-nums}
.pair{display:grid;gap:3px}
.pair .bar{height:10px}
.legend{display:flex;gap:16px;font-size:.84rem;margin:2px 0 10px;color:#3f4b47}
.legend span::before{content:"";display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:6px;background:var(--c);vertical-align:-1px}
.src{margin-top:12px!important;font-size:.84rem;color:#4d5a55}
.src a{color:#173e38}
.chartgrid{display:grid;grid-template-columns:1fr 1fr;gap:18px}
@media(max-width:800px){.xcols,.chartgrid{grid-template-columns:1fr}.xrow{grid-template-columns:1fr}.chart li{grid-template-columns:96px 1fr 54px;font-size:.84rem}.xcard{padding:18px}}
@media print{.siteheader,header.siteheader,.sitefooter,footer,.skiplink,.xbtn,nav{display:none!important}body{background:#fff!important}
 .page,.xcard{box-shadow:none!important}.xcard{border:0;border-top:1px solid #bbb;border-radius:0;background:#fff;padding:12px 0;break-inside:avoid}
 .pageintro{background:#fff!important;color:#000!important;padding:0!important;box-shadow:none!important}.pageintro *{color:#000!important}}
"""


def story_link(path: str) -> str:
    return "../" + path


def article_by_path(path: str) -> dict:
    for f in (ROOT / "content" / "articles").glob("*.json"):
        a = json.loads(f.read_text(encoding="utf-8"))
        if a.get("local_url") == path:
            return a
    raise SystemExit(f"missing story {path}")


def story_text(a: dict) -> str:
    t = html.unescape(re.sub(r"<[^>]+>", " ", a.get("body_html", "")))
    return re.sub(r"\s+", " ", t.replace("\u2019", "'"))


def template() -> str:
    return (DIST / "about" / "index.html").read_text(encoding="utf-8")


def make_page(slug: str, title: str, description: str, word: str, main_html: str) -> str:
    doc = template()
    doc = re.sub(r'<script type="application/ld\+json"[^>]*>.*?</script>', "", doc, flags=re.S)
    full = f"{title} — Arafat Rahaman"
    doc = re.sub(r"<title>[^<]*</title>", f"<title>{e(full)}</title>", doc, count=1)
    for pat, val in (
        (r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{e(description)}">'),
        (r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{SITE}/{slug}/">'),
        (r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{e(full)}">'),
        (r'<meta name="twitter:title" content="[^"]*">', f'<meta name="twitter:title" content="{e(full)}">'),
        (r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{e(description)}">'),
        (r'<meta name="twitter:description" content="[^"]*">', f'<meta name="twitter:description" content="{e(description)}">'),
        (r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{SITE}/{slug}/">'),
    ):
        doc = re.sub(pat, val.replace("\\", "\\\\"), doc, count=1)
    doc = doc.replace('data-page="about-index-html" data-section="about"', f'data-page="{slug}-index-html" data-section="{slug}"', 1)
    doc = doc.replace(' aria-current="page"', "")
    doc = doc.replace("</head>", f"<style id=\"extras-css\">{PAGE_CSS}</style></head>", 1)
    start, end = doc.index('<main id="main">'), doc.index("</main>")
    main = (f'<main id="main"><section class="page {slug}page"><header class="pageintro" data-cx-word="{e(word)}">'
            f'{main_html}</section>')
    return doc[:start] + main + doc[end:]


# ---------------------------------------------------------------- CV page

def cv_main() -> str:
    s = SETTINGS
    social = s.get("social", {})
    bio = s["biography"].split("\n\n")[0]
    intro = (f'<div><span class="eyebrow">Curriculum vitae</span><h1>Arafat Rahaman</h1>'
             f'<p>{e(s["title"])} · {e(s["organisation"])} · {e(s["location"])}</p></div></header>')
    contact = (f'<div class="xcard xtop"><p><a href="mailto:{e(s["email"])}">{e(s["email"])}</a> · arafatrahaman.com'
               f'{" · ORCID " + e(social["orcid"].rsplit("/", 1)[-1]) if social.get("orcid") else ""}</p>'
               f'<a class="xbtn" href="../{CV_PDF}" download>Download CV (PDF)</a></div>')
    profile = (f'<div class="xcard"><span class="eyebrow">Profile</span><p>{e(bio)}</p>'
               '<ul class="xtags">' + "".join(f"<li>{e(a)}</li>" for a in s.get("areas", [])) + "</ul></div>")
    exp = "".join(
        f'<div class="xrow"><span>{e(c["years"].replace("-", "–"))}</span><div><strong>{e(c["role"])}</strong>'
        f'<small>{e(c["organisation"])} · {e(c["location"])}</small></div></div>' for c in s.get("career", []))
    edu = "".join(
        f'<div class="xrow"><span>{e(d["year"])}</span><div><strong>{e(d["degree"])}</strong>'
        f'<small>{e(d["subject"])} · {e(d["institution"])}</small></div></div>' for d in s.get("education", []))
    rec = "".join(
        f'<div class="xrow"><span>{e(r["year"])}</span><div><strong>{e(r["title"])}</strong>'
        f'<small>{e(r["organisation"])}</small></div></div>' for r in s.get("recognition", []))
    mem = s.get("membership") or {}
    if mem.get("name"):
        rec += (f'<div class="xrow"><span>Since {e(mem["since"])}</span><div><strong>Member, {e(mem["name"])}</strong>'
                f'<small>{e(mem.get("detail", ""))}</small></div></div>')
    papers = ""
    for p in s.get("research", []):
        bits = [p.get("status", ""), p.get("date", "")]
        if p.get("venue"):
            bits.append(p["venue"])
        co = f' With {", ".join(p["coauthors"])}.' if p.get("coauthors") else ""
        papers += (f'<div class="xrow"><span>{e(p.get("date", "")[:4])}</span><div><strong>{e(p["title"])}</strong>'
                   f'<small>{e(" · ".join(b for b in bits if b))}.{e(co)} '
                   f'<a href="https://doi.org/{e(p["doi"])}">doi.org/{e(p["doi"])}</a></small></div></div>')
    labels = [("The Daily Star author page", "daily_star"), ("Muck Rack", "muck_rack"), ("ORCID", "orcid"),
              ("ResearchGate", "researchgate"), ("LinkedIn", "linkedin")]
    links = "".join(f'<a href="{e(social[k])}" rel="me noopener">{e(l)}</a>' for l, k in labels if social.get(k))
    return (intro + '<div class="xpage">' + contact + profile +
            f'<div class="xcols"><div class="xcard"><h2>Experience</h2>{exp}</div>'
            f'<div class="xcard"><h2>Education</h2>{edu}</div></div>'
            f'<div class="xcard"><h2>Research</h2>{papers}</div>'
            f'<div class="xcard"><h2>Awards, fellowships and membership</h2>{rec}</div>'
            f'<div class="xcard"><h2>Profiles</h2><p class="xlinks">{links}</p></div></div>')


# ---------------------------------------------------------------- charts

CHARTS = [
    {
        "title": "SSC 2026: pass rate by education board",
        "path": "stories/ssc-pass-rate-hits-19-year-low/",
        "rows": [("Dhaka", "71.63"), ("Jashore", "66.27"), ("Cumilla", "65.42"), ("Rajshahi", "63.67"),
                 ("Barishal", "60.35"), ("Chattogram", "59.48"), ("Sylhet", "58.33"), ("Dinajpur", "58.05"),
                 ("Mymensingh", "57.39")],
        "note": "Nine general boards. Their combined pass rate, 64.05 percent, was the lowest since 2007.",
    },
    {
        "title": "SSC pass rate by group, 2025 and 2026",
        "pairs": [("Science", "85.68", "80.64"), ("Business studies", "66.32", "64.29"), ("Humanities", "53.87", "48.74")],
        "paths": ["stories/ssc-pass-rate-plunges-to-a-16-year-low/", "stories/ssc-pass-rate-hits-19-year-low/"],
        "note": "All nine general boards. Humanities students had the lowest pass rate in both years.",
    },
    {
        "title": "HSC 2026: city against outlying district",
        "path": "stories/hsc-result-shock-deep-urban-rural-divide-laid-bare/",
        "rows": [("Dhaka metropolis", "79.33", "hi"), ("Manikganj", "38.25", "lo"),
                 ("Chattogram metropolis", "66.20", "hi"), ("Khagrachhari", "29.85", "lo"),
                 ("Sylhet district", "57.62", "hi"), ("Moulvibazar", "43.84", "lo")],
        "note": "Pass rates in percent. The overall pass rate under the nine general boards was 51.62 percent.",
    },
    {
        "title": "What an earlier school technology project left behind",
        "path": "stories/govt-plans-tk-21-900cr-digital-makeover-for-schools/",
        "rows": [("Unusable laptops", "24"), ("Unusable projectors", "14"), ("Training fell short", "56")],
        "note": ("Share of surveyed teachers, from a government evaluation of the ICT for Education Project, "
                 "three years after equipment reached schools in 2015."),
    },
]


def check(text: str, value: str, path: str) -> None:
    if value not in text:
        raise SystemExit(f"figure {value} not found in {path}")


def source_line(paths: list[str]) -> str:
    out = []
    for p in paths:
        a = article_by_path(p)
        out.append(f'<a href="{story_link(p)}">{e(a["title"])}</a> ({e(a["date_published"][:10])})')
    return '<p class="src">Source: ' + "; ".join(out) + ", The Daily Star. Reported by Arafat Rahaman.</p>"


def chart_card(c: dict) -> str:
    body = ""
    if "rows" in c:
        text = story_text(article_by_path(c["path"]))
        top = max(float(r[1]) for r in c["rows"])
        scale = 100 if top > 60 else top * 1.15
        for row in c["rows"]:
            label, value = row[0], row[1]
            cls = f' class="{row[2]}"' if len(row) > 2 else ""
            check(text, value, c["path"])
            body += (f'<li{cls}><span>{e(label)}</span><div class="bar"><i style="width:{float(value) / scale * 100:.1f}%"></i></div>'
                     f'<b>{e(value)}%</b></li>')
        src = source_line([c["path"]])
    else:
        texts = [story_text(article_by_path(p)) for p in c["paths"]]
        body = ""
        for label, a, b in c["pairs"]:
            check(texts[0], a, c["paths"][0]); check(texts[1], b, c["paths"][1])
            body += (f'<li><span>{e(label)}</span><div class="pair">'
                     f'<div class="bar"><i style="width:{float(a):.1f}%;background:#d3b273"></i></div>'
                     f'<div class="bar"><i style="width:{float(b):.1f}%;background:#a9654e"></i></div></div>'
                     f'<b>{e(a)}<br>{e(b)}</b></li>')
        body = ('</ul><div class="legend"><span style="--c:#d3b273">2025</span><span style="--c:#a9654e">2026</span></div>'
                '<ul class="chart">' + body)
        src = source_line(c["paths"])
    return (f'<figure class="xcard"><h2>{e(c["title"])}</h2><ul class="chart">{body}</ul>'
            f'<p class="src" style="margin-top:10px">{e(c["note"])}</p>{src}</figure>')


def charts_main() -> str:
    intro = ('<div><span class="eyebrow">By the numbers</span><h1>Charts from my reporting</h1>'
             '<p>Key figures from my published stories. Each chart links to the story its numbers come from.</p></div></header>')
    cards = "".join(chart_card(c) for c in CHARTS)
    return intro + f'<div class="xpage chartgrid">{cards}</div>'


# ---------------------------------------------------------------- newsletter

NEWSLETTER_CSS = """
.newsbox{max-width:1100px;margin:28px auto;background:#eee7da;border:1px solid #c9bba3;border-radius:22px;padding:22px 24px;display:grid;grid-template-columns:1fr auto;gap:14px 24px;align-items:center;color:#1f2b28}
.newsbox h2{margin:4px 0 4px;font-size:1.2rem}.newsbox p{margin:0;color:#3f4b47}
.newsbox form{display:flex;gap:8px;flex-wrap:wrap}
.newsbox input{min-width:240px;border:1px solid #b9a98e;border-radius:999px;padding:10px 16px;background:#f6f1e7;font:inherit}
.newsbox button{border:0;border-radius:999px;padding:10px 18px;background:#173e38;color:#f1ead9;font-weight:700;font:inherit;font-weight:700}
@media(max-width:800px){.newsbox{grid-template-columns:1fr;margin:20px 14px;padding:18px}.newsbox input{min-width:0;flex:1}}
"""


def newsletter_box(action: str) -> str:
    return ('<section class="newsbox" aria-label="Newsletter"><div><span class="eyebrow">Newsletter</span>'
            '<h2>Get my new stories by email</h2><p>A short email when new reporting is out. Unsubscribe any time.</p></div>'
            f'<form action="{e(action)}" method="post" target="_blank"><input type="email" name="email" required '
            'placeholder="Your email address" aria-label="Your email address"><button type="submit">Subscribe</button></form></section>')


def add_newsletter(action: str) -> int:
    n = 0
    for page in [DIST / "index.html", *(DIST / "stories").glob("*/index.html")]:
        doc = page.read_text(encoding="utf-8")
        if "newsbox" in doc or "</main>" not in doc:
            continue
        doc = doc.replace("</head>", f"<style id=\"news-css\">{NEWSLETTER_CSS}</style></head>", 1)
        anchor = '<footer class="sitefooter"' if '<footer class="sitefooter"' in doc else "</main>"
        doc = doc.replace(anchor, newsletter_box(action) + anchor, 1)
        page.write_text(doc, encoding="utf-8")
        n += 1
    return n


# ---------------------------------------------------------------- links

def link_from_about() -> None:
    about = DIST / "about" / "index.html"
    doc = about.read_text(encoding="utf-8")
    old = '<a class="textlink" href="../contact/">Get in touch →</a>'
    if old in doc and "../cv/" not in doc:
        doc = doc.replace(old, old + ' <a class="textlink" href="../cv/" style="margin-left:16px">View my CV →</a>'
                          ' <a class="textlink" href="../charts/" style="margin-left:16px">Charts from my reporting →</a>', 1)
        about.write_text(doc, encoding="utf-8")


def add_to_sitemap(slugs: list[str]) -> None:
    sm = DIST / "sitemap.xml"
    if not sm.exists():
        return
    doc = sm.read_text(encoding="utf-8")
    add = "".join(f"<url><loc>{SITE}/{s}/</loc></url>" for s in slugs if f"{SITE}/{s}/" not in doc)
    sm.write_text(doc.replace("</urlset>", add + "</urlset>"), encoding="utf-8")


def main(argv: list[str]) -> int:
    pages = {
        "cv": ("CV", "Curriculum vitae of Arafat Rahaman, journalist at The Daily Star: experience, education, research and awards.", "CV", cv_main()),
        "charts": ("Charts from my reporting", "Key figures from Arafat Rahaman's reporting for The Daily Star, each linked to its story.", "DATA", charts_main()),
    }
    for slug, (title, desc, word, body) in pages.items():
        out = DIST / slug / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(make_page(slug, title, desc, word, body), encoding="utf-8")
    link_from_about()
    add_to_sitemap(list(pages))
    action = NEWSLETTER or ("#preview" if "--newsletter-preview" in argv else None)
    n = add_newsletter(action) if action else 0
    print(f"extras: CV and charts pages built, {len(CHARTS)} charts checked against their stories, newsletter box on {n} pages")
    return 0




# ---------------------------------------------------------------- printable CV
# Used only to regenerate site/assets/cv/arafat-rahaman-cv.pdf:
#   python3 scripts/extras_pages.py --cv-print /tmp/cv.html  (then print it to PDF)

def cv_print_html() -> str:
    s = SETTINGS
    social = s.get("social", {})
    def rows(items):
        return "".join(f'<div class="r"><span>{e(a)}</span><div><b>{e(b)}</b><small>{c}</small></div></div>' for a, b, c in items)
    exp = rows((c["years"].replace("-", "–"), c["role"], e(f'{c["organisation"]} · {c["location"]}')) for c in s["career"])
    edu = rows((d["year"], d["degree"], e(f'{d["subject"]} · {d["institution"]}')) for d in s["education"])
    res = rows((p["date"][:4], p["title"], e(" · ".join(x for x in [p.get("status"), p.get("venue")] if x))
                + (e(f' · With {", ".join(p["coauthors"])}') if p.get("coauthors") else "")
                + f' · doi.org/{e(p["doi"])}') for p in s["research"])
    rec = [(r["year"], r["title"], e(r["organisation"])) for r in s["recognition"]]
    m = s.get("membership") or {}
    if m.get("name"):
        rec.append((f'Since {m["since"]}', f'Member, {m["name"]}', e(m.get("detail", ""))))
    links = " · ".join(e(social[k].split("//", 1)[-1].rstrip("/")) for k in ("daily_star", "muck_rack", "orcid", "researchgate", "linkedin") if social.get(k))
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>Arafat Rahaman CV</title><style>
@page{{size:A4;margin:16mm 16mm}}body{{font-family:Inter,'Helvetica Neue',Arial,sans-serif;color:#1f2b28;font-size:10.5pt;line-height:1.45;margin:0}}
header{{border-bottom:3px solid #173e38;padding-bottom:10px;margin-bottom:12px}}h1{{font-size:24pt;margin:0;color:#173e38;letter-spacing:-.02em}}
.sub{{color:#94553f;font-weight:700;margin-top:2px}}.contact{{color:#4d5a55;font-size:9.5pt;margin-top:6px}}
h2{{font-size:10pt;letter-spacing:.12em;text-transform:uppercase;color:#173e38;margin:14px 0 6px;border-bottom:1px solid #c9bba3;padding-bottom:3px}}
p{{margin:0 0 6px}}.r{{display:grid;grid-template-columns:78px 1fr;gap:10px;padding:3px 0;break-inside:avoid}}.r span{{color:#94553f;font-weight:700;font-size:9.5pt}}
.r b{{display:block}}.r small{{display:block;color:#4d5a55;font-size:9pt}}.areas{{color:#4d5a55;font-size:9.5pt}}.links{{font-size:9pt;color:#4d5a55}}
</style></head><body><header><h1>Arafat Rahaman</h1><div class="sub">{e(s["title"])}, {e(s["organisation"])} · {e(s["location"])}</div>
<div class="contact">{e(s["email"])} · arafatrahaman.com{" · ORCID " + e(social["orcid"].rsplit("/",1)[-1]) if social.get("orcid") else ""}</div></header>
<h2>Profile</h2><p>{e(s["biography"].split(chr(10)*2)[0])}</p><p class="areas">Reporting areas: {e(", ".join(s.get("areas", [])))}</p>
<h2>Experience</h2>{exp}<h2>Education</h2>{edu}<h2>Research</h2>{res}<h2>Awards, fellowships and membership</h2>{rows(rec)}
<h2>Profiles</h2><p class="links">{links}</p></body></html>"""


if __name__ == "__main__":
    if "--cv-print" in sys.argv:
        Path(sys.argv[sys.argv.index("--cv-print") + 1]).write_text(cv_print_html(), encoding="utf-8")
    else:
        sys.exit(main(sys.argv[1:]))
