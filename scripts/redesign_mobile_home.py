"""Bold, colourful portfolio phone homepage.

Runs after apply_approved_mobile_home.py and replaces the phone-only homepage
content (everything inside the mobile section except the shared site footer)
with a personal, cinematic portfolio layout: portrait hero, press-pass
profile card, selected-work showcase, project index, recognition, photo strip,
research and contact. The desktop desk homepage is not touched.
"""
from __future__ import annotations

import html
import re
import json
from datetime import datetime
from pathlib import Path

from palette import apply_tone
from theme import THEME, apply_theme, home_extra

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'dist'
HOME = DIST / 'index.html'
CONTENT = ROOT / 'content'
SITE = ROOT / 'site'
STYLE_ID = 'mobile-portfolio-home-v3'
DESKTOP_STYLE_ID = 'desktop-portfolio-home-v1'
# Computers keep the desk homepage until the user approves the colourful one.
DESKTOP_HOME = True
THUMBS = 'assets/thumbs'

STREAM_LABELS = {'reporting': 'Reporting', 'opinion': 'Opinion', 'thoughts': 'Thoughts'}
BEATS = ['Education', 'Governance', 'Rights & justice', 'Public accountability', 'Youth & civic life']
TICKER = ['Education', 'Governance', 'Public accountability', 'Rights & justice', 'Youth & civic life', 'Data stories', 'Photography']


def esc(value) -> str:
    return html.escape(str(value or ''), quote=True)


def load_json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return default


def date_label(value, short=False) -> str:
    try:
        moment = datetime.fromisoformat(str(value).replace('Z', '+00:00'))
    except ValueError:
        return ''
    return moment.strftime('%b %Y') if short else f'{moment.day} {moment.strftime("%b %Y")}'


def safe_asset(value) -> str:
    path = str(value or '').strip().lstrip('/')
    if not path or '..' in path.split('/') or '\\' in path:
        return ''
    return path if (SITE / path).is_file() else ''


def thumb(src: str, width: int = 640) -> str:
    """Write a small webp copy into dist for fast phone loading; fall back to the original."""
    source = SITE / src
    if not source.is_file():
        return src
    try:
        from PIL import Image
    except ImportError:
        return src
    name = Path(src).stem.replace(' ', '-').replace('(', '').replace(')', '') + f'-w{width}.webp'
    target = DIST / THUMBS / name
    if not target.is_file():
        target.parent.mkdir(parents=True, exist_ok=True)
        with Image.open(source) as image:
            image = image.convert('RGB')
            if image.width > width:
                image = image.resize((width, round(image.height * width / image.width)), Image.LANCZOS)
            image.save(target, 'WEBP', quality=72, method=6)
    return f'{THUMBS}/{name}'


def published_work():
    items = []
    folder = CONTENT / 'articles'
    if folder.is_dir():
        for path in folder.glob('*.json'):
            item = load_json(path, None)
            if isinstance(item, dict):
                items.append(item)
    items += [p for p in load_json(CONTENT / 'posts.json', {}).get('posts', []) if isinstance(p, dict)]

    def bylined(item):
        if item.get('credit_type_override') == 'contribution':
            return False
        if item.get('source_url') and not item.get('verified_author'):
            return False
        return True

    work = [i for i in items if i.get('status') == 'published' and i.get('local_url') and bylined(i)]
    work.sort(key=lambda i: str(i.get('date_published') or ''), reverse=True)
    return work


def href(item) -> str:
    return str(item.get('local_url') or '').lstrip('/')


# ---------------------------------------------------------------- blocks

NAV = [
    ('about/', 'About'), ('all-work/', 'All work'), ('reporting/', 'Reporting'), ('opinion/', 'Opinion & Analysis'),
    ('thoughts/', 'Thoughts'), ('photography/', 'Photography'), ('case-studies/', 'Case studies'),
    ('about/#research', 'Research'), ('contact/', 'Contact'),
]


def hero_block(work, settings) -> str:
    nav = ''.join(f'<a href="{esc(link)}">{esc(label)}</a>' for link, label in NAV)
    portrait = thumb('assets/portraits/contact.webp', 600)
    org = settings.get('organisation', 'The Daily Star')
    return (
        '<header class="cc-bar"><a class="cc-logo" href="./">ARAFAT<span>.</span></a>'
        f'<nav class="cc-links" aria-label="Main navigation">{nav}</nav>'
        '<details class="cc-menu"><summary>Menu</summary>'
        f'<nav class="cc-menu-panel" aria-label="Main navigation">{nav}</nav></details></header>'
        '<section class="cc-hero" aria-labelledby="portal-home-title">'
        '<div class="cc-outline" aria-hidden="true">JOURNALIST</div>'
        f'<div class="cc-pic"><img src="{esc(portrait)}" alt="Arafat Rahaman smiling outdoors" width="230" height="230" fetchpriority="high" decoding="async">'
        '<span class="cc-st cc-st1">Education</span><span class="cc-st cc-st2">Governance</span>'
        f'<span class="cc-st cc-st3">{len(work)} stories</span></div>'
        '<h1 id="portal-home-title">Arafat Rahaman</h1>'
        f'<p class="cc-sub"><span class="cc-beatline">Reporting on <b class="cc-beat" data-beats="{esc("|".join(BEATS))}">{esc(BEATS[0])}</b></span>'
        f'Journalist at {esc(org)}, telling stories of people, power and policy in Bangladesh.</p>'
        '<div class="cc-btns"><a class="cc-btn cc-btn-white" href="#cc-work">See my work</a>'
        '<a class="cc-btn cc-btn-line" href="#cc-contact">Say hello</a></div></section>'
    )


def ticker_block() -> str:
    words = ''.join(f'<span>{esc(w)}</span>' for w in TICKER)
    return f'<div class="cc-ticker" aria-hidden="true"><div class="cc-ticker-track">{words}{words}</div></div>'


def about_block(settings) -> str:
    bio = str(settings.get('biography') or '').split('\n')[0]
    parts = bio.split('. ')
    short_bio = '. '.join(parts[1:3]).strip()
    # The card is headed "About me", so speak in the first person.
    short_bio = short_bio.replace(', he has ', ', I have ').replace('His work ', 'My work ').replace(' he has ', ' I have ')
    if short_bio and not short_bio.endswith('.'):
        short_bio += '.'
    pills = ['Staff Reporter', settings.get('organisation', 'The Daily Star'), 'Dhaka', 'Since 2017', 'University of Rajshahi']
    chips = ''.join(f'<li>{esc(x)}</li>' for x in pills)
    return (
        '<section class="cc-sec" aria-labelledby="cc-about-title">'
        '<div class="cc-card cc-about"><span class="cc-kick">About me</span>'
        '<h2 id="cc-about-title">Field reporting, public records and data, focused on people.</h2>'
        f'<p>{esc(short_bio)}</p><ul class="cc-pills">{chips}</ul>'
        '<a class="cc-more" href="about/">Full profile <span aria-hidden="true">→</span></a></div></section>'
    )


def stats_block(work, settings) -> str:
    awards = {r.get('title'): r for r in settings.get('recognition', [])}
    studies = load_json(CONTENT / 'case-studies.json', {}).get('case_studies', [])
    tiles = [('cc-yellow', str(len(work)), 'bylined stories')]
    if 'Youth of the Year Award' in awards:
        tiles.append(('cc-coral', awards['Youth of the Year Award'].get('year', ''), 'Youth of the Year, The Daily Star'))
    if 'AccessFest Fellowship' in awards:
        tiles.append(('cc-white', awards['AccessFest Fellowship'].get('year', ''), 'AccessFest Fellow, IRE'))
    tiles.append(('cc-mint', str(len(studies)), 'reporting case studies'))
    items = ''.join(f'<li class="{c}"><b>{esc(n)}</b><span>{esc(t)}</span></li>' for c, n, t in tiles)
    return f'<section class="cc-sec cc-sec-tight" aria-label="At a glance"><ul class="cc-stats">{items}</ul></section>'


def work_block(work) -> str:
    picks = work[:6]
    if not picks:
        return ''
    cards = []
    for n, item in enumerate(picks, 1):
        cover = safe_asset(item.get('cover_image'))
        label = STREAM_LABELS.get(str(item.get('stream') or ''), 'Story')
        media = (f'<img src="{esc(thumb(cover))}" alt="" loading="lazy" decoding="async">' if cover
                 else f'<span class="cc-noimg cc-tone-{n % 3}" aria-hidden="true">{esc(label)}</span>')
        cards.append(
            f'<a class="cc-story" href="{esc(href(item))}"><span class="cc-story-media">{media}<i>{n:02d}</i></span>'
            f'<span class="cc-story-copy"><small>{esc(label)}</small><strong>{esc(item.get("title"))}</strong>'
            f'<em>{esc(date_label(item.get("date_published")))}</em></span></a>'
        )
    return (
        '<section class="cc-sec" id="cc-work" aria-labelledby="cc-work-title">'
        '<div class="cc-head"><h2 id="cc-work-title">Selected work</h2><a href="all-work/">All work <span aria-hidden="true">→</span></a></div>'
        f'<div class="cc-scroll">{"".join(cards)}</div></section>'
    )


def projects_block() -> str:
    studies = load_json(CONTENT / 'case-studies.json', {}).get('case_studies', [])
    studies = sorted([s for s in studies if s.get('slug')], key=lambda s: str(s.get('date_published') or ''), reverse=True)[:5]
    if not studies:
        return ''
    rows = ''.join(
        f'<li><a href="case-studies/{esc(s["slug"])}/"><b>{n}</b><span><strong>{esc(s.get("title"))}</strong>'
        f'<small>{esc(date_label(s.get("date_published"), short=True))}</small></span><i aria-hidden="true">→</i></a></li>'
        for n, s in enumerate(studies, 1)
    )
    return (
        '<section class="cc-band" aria-labelledby="cc-projects-title">'
        '<div class="cc-head"><h2 id="cc-projects-title">Behind the reporting</h2><a href="case-studies/">All <span aria-hidden="true">→</span></a></div>'
        '<p class="cc-lede">Case studies on how stories were reported: the question, the evidence and the method.</p>'
        f'<ol class="cc-projects">{rows}</ol></section>'
    )


def recognition_block(settings) -> str:
    awards = settings.get('recognition', [])
    if not awards:
        return ''
    rows = ''.join(
        f'<li><span class="cc-year">{esc(a.get("year"))}</span><span><strong>{esc(a.get("title"))}</strong>'
        f'<small>{esc(a.get("organisation"))}</small></span></li>'
        for a in awards
    )
    return (
        '<section class="cc-sec" aria-labelledby="cc-awards-title">'
        '<div class="cc-head"><h2 id="cc-awards-title">Awards &amp; fellowships</h2></div>'
        f'<ul class="cc-card cc-awards">{rows}</ul></section>'
    )


def lens_block() -> str:
    photos = [p for p in load_json(CONTENT / 'photos.json', {}).get('photos', []) if p.get('status') == 'published']
    picks = [p for p in photos if safe_asset(p.get('src'))][:8]
    if not picks:
        return ''
    figs = ''.join(
        f'<figure><img src="{esc(thumb(p["src"], 520))}" alt="{esc(p.get("alt"))}" loading="lazy" decoding="async">'
        f'<figcaption>{esc(p.get("caption"))}</figcaption></figure>'
        for p in picks
    )
    return (
        '<section class="cc-sec" aria-labelledby="cc-lens-title">'
        f'<div class="cc-head"><h2 id="cc-lens-title">Through my lens</h2><a href="photography/">{len(photos)} photos <span aria-hidden="true">→</span></a></div>'
        f'<div class="cc-scroll cc-lens">{figs}</div></section>'
    )


HOME_PAPERS = 2


def research_block(settings) -> str:
    papers = settings.get('research', [])
    if not papers:
        return ''

    def paper(p):
        bits = [date_label(p.get('date')) if p.get('date') else '', str(p.get('venue') or '')]
        co = ', '.join(str(c) for c in p.get('coauthors', []) if c)
        if co:
            bits.append(f'With {co}')
        meta = ' · '.join(esc(b) for b in bits if b)
        small = f'<small>{meta}</small>' if meta else ''
        title = esc(p.get('title'))
        doi = str(p.get('doi') or '').strip()
        if doi and re.fullmatch(r'10\.\d{4,9}/[^\s"<>]+', doi):
            title = f'<a href="https://doi.org/{esc(doi)}" rel="noopener">{title}</a>'
        return f'<li class="cc-card"><span class="cc-tag">{esc(p.get("status"))}</span><strong>{title}</strong>{small}</li>'

    more = f'All {len(papers)} papers' if len(papers) > HOME_PAPERS else 'More'
    return (
        '<section class="cc-sec" aria-labelledby="cc-research-title">'
        f'<div class="cc-head"><h2 id="cc-research-title">Research</h2><a href="about/#research">{more} <span aria-hidden="true">→</span></a></div>'
        f'<ul class="cc-papers">{"".join(paper(p) for p in papers[:HOME_PAPERS])}</ul></section>'
    )


def explore_block(work) -> str:
    counts = {k: 0 for k in STREAM_LABELS}
    for item in work:
        if item.get('stream') in counts:
            counts[item['stream']] += 1
    photos = [p for p in load_json(CONTENT / 'photos.json', {}).get('photos', []) if p.get('status') == 'published']
    tiles = [
        ('cc-coral', 'reporting/', 'Reporting', counts['reporting']),
        ('cc-yellow', 'opinion/', 'Opinion & Analysis', counts['opinion']),
        ('cc-mint', 'thoughts/', 'Thoughts', counts['thoughts']),
        ('cc-white', 'photography/', 'Photography', len(photos)),
    ]
    items = ''.join(f'<a class="{c}" href="{esc(l)}"><b>{n}</b><span>{esc(t)}</span><i aria-hidden="true">↗</i></a>' for c, l, t, n in tiles)
    return (
        '<section class="cc-sec" aria-labelledby="cc-explore-title">'
        '<div class="cc-head"><h2 id="cc-explore-title">Explore</h2></div>'
        f'<div class="cc-tiles">{items}</div></section>'
    )


def contact_block(settings) -> str:
    email = settings.get('email', '')
    linkedin = settings.get('social', {}).get('linkedin', '')
    buttons = ''
    if email:
        buttons += f'<a class="cc-btn cc-btn-dark" href="mailto:{esc(email)}">Email me</a>'
    if linkedin.startswith('https://'):
        buttons += f'<a class="cc-btn cc-btn-darkline" href="{esc(linkedin)}" rel="me noopener">LinkedIn</a>'
    return (
        '<section class="cc-contact" id="cc-contact" aria-labelledby="cc-contact-title">'
        '<span class="cc-st cc-st-contact">Open to story leads</span>'
        '<h2 id="cc-contact-title">Got a story?<br>Say hello.</h2>'
        '<p>For reporting enquiries, story leads and professional correspondence.</p>'
        f'<div class="cc-btns">{buttons}</div></section>'
    )


CSS = r"""
@media(max-width:800px){
body.home .portalhome-mobile{background:#0c5a52!important}
body.home .portalhome-mobile>.cc{
  --teal:#0c5a52;--teal2:#08443e;--coral:#ff7a59;--yellow:#ffd34d;--mint:#9fe0cf;--white:#ffffff;--ink:#0b2f2b;--soft:#cfe7e2;
  --sans:system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;
  display:block;overflow:hidden;background:var(--teal);color:#fff;font-family:var(--sans);text-align:left;-webkit-font-smoothing:antialiased;
}
.cc *{box-sizing:border-box}
.cc h1,.cc h2,.cc p,.cc ul,.cc ol,.cc li,.cc figure{margin:0;padding:0;list-style:none;letter-spacing:normal;text-transform:none;text-shadow:none}
.cc a{color:inherit;text-decoration:none;-webkit-tap-highlight-color:transparent}
.cc img{display:block;max-width:100%}
.cc i,.cc em{font-style:normal}

/* bar + menu */
.cc .cc-bar{position:relative;z-index:30;display:flex;align-items:center;justify-content:space-between;padding:16px 20px}
.cc .cc-logo{font:900 17px/1 var(--sans);letter-spacing:.06em}
.cc .cc-logo span{color:var(--coral)}
.cc .cc-menu{position:relative}
.cc .cc-links{display:none}
.cc .cc-menu>summary{list-style:none;cursor:pointer;display:flex;align-items:center;gap:8px;height:40px;padding:0 16px;border-radius:999px;background:var(--coral);color:var(--ink);font:800 13.5px/1 var(--sans)}
.cc .cc-menu>summary::-webkit-details-marker{display:none}
.cc .cc-menu>summary:before{content:"";width:14px;height:8px;border-top:2px solid currentColor;border-bottom:2px solid currentColor}
.cc .cc-menu[open]>summary{background:#fff}
.cc .cc-menu-panel{position:absolute;right:0;top:calc(100% + 10px);display:grid;gap:2px;width:min(80vw,270px);padding:10px;border-radius:22px;background:#fff;box-shadow:0 20px 40px rgb(0 0 0 / 30%)}
.cc .cc-menu-panel a{padding:12px 14px;border-radius:14px;font:700 16px/1.1 var(--sans);color:var(--ink)}
.cc .cc-menu-panel a:active,.cc .cc-menu-panel a:focus-visible{background:#ffe6de}

/* hero */
.cc .cc-hero{position:relative;padding:0 20px 34px;text-align:center}
.cc .cc-outline{margin:0 -6px;font:900 clamp(40px,14.2vw,104px)/.85 var(--sans);letter-spacing:-.05em;color:transparent;-webkit-text-stroke:1.5px rgb(255 255 255 / 30%);white-space:nowrap;text-align:center;padding:14px 0 0}
.cc .cc-pic{position:relative;width:min(62vw,240px);aspect-ratio:1;margin:6px auto 0}
.cc .cc-pic img{width:100%;height:100%;border-radius:50%;object-fit:cover;border:6px solid var(--coral)}
.cc .cc-st{position:absolute;padding:8px 13px;border-radius:999px;font:800 12.5px/1 var(--sans);white-space:nowrap;box-shadow:0 8px 16px rgb(0 0 0 / 25%)}
.cc .cc-st1{top:14px;left:-38px;background:var(--yellow);color:#3a2a00;transform:rotate(-10deg)}
.cc .cc-st2{bottom:30px;right:-36px;background:#fff;color:var(--teal);transform:rotate(8deg)}
.cc .cc-st3{bottom:-6px;left:-14px;background:var(--coral);color:var(--ink);transform:rotate(-4deg)}
.cc .cc-hero h1{margin-top:30px;font:900 clamp(38px,11.5vw,48px)/1 var(--sans);letter-spacing:-.035em;color:#fff}
.cc .cc-sub{max-width:30ch;margin:12px auto 0;font:400 16px/1.5 var(--sans);color:var(--soft)}
.cc .cc-btns{display:flex;flex-wrap:wrap;justify-content:center;gap:10px;margin-top:22px}
.cc .cc-btn{display:inline-flex;align-items:center;justify-content:center;height:50px;padding:0 22px;border-radius:999px;font:800 15px/1 var(--sans)}
.cc .cc-btn-white{background:#fff;color:var(--teal)}
.cc .cc-btn-line{border:2px solid #fff;color:#fff}
.cc .cc-btn-dark{background:var(--ink);color:#fff}
.cc .cc-btn-darkline{border:2px solid var(--ink);color:var(--ink)}

/* ticker */
.cc .cc-ticker{overflow:hidden;background:var(--yellow);color:#3a2a00;transform:rotate(-2deg);margin:6px -10px 0;box-shadow:0 10px 20px rgb(0 0 0 / 18%)}
.cc .cc-ticker-track{display:flex;width:max-content;animation:cc-marquee 24s linear infinite}
.cc .cc-ticker span{display:flex;align-items:center;gap:16px;padding:13px 0 13px 16px;font:900 15px/1 var(--sans);text-transform:uppercase;letter-spacing:.04em;white-space:nowrap}
.cc .cc-ticker span:after{content:"●";font-size:8px;color:var(--coral)}
@keyframes cc-marquee{to{transform:translateX(-50%)}}
@media(prefers-reduced-motion:reduce){.cc .cc-ticker-track{animation:none}}

/* sections */
.cc .cc-sec{padding:40px 20px 0}
.cc .cc-sec-tight{padding-top:14px}
.cc .cc-head{display:flex;align-items:baseline;justify-content:space-between;gap:12px;margin-bottom:16px}
.cc .cc-head h2{font:900 27px/1.05 var(--sans);letter-spacing:-.025em;color:#fff}
.cc .cc-head a{flex:none;font:800 13.5px/1 var(--sans);color:var(--yellow)}
.cc .cc-card{border-radius:26px;background:#fff;color:var(--ink)}
.cc .cc-kick{display:inline-block;padding:7px 12px;border-radius:999px;background:var(--mint);color:var(--ink);font:800 12px/1 var(--sans)}

/* about */
.cc .cc-about{padding:22px 20px}
.cc .cc-about h2{margin-top:14px;font:900 24px/1.12 var(--sans);letter-spacing:-.02em;color:var(--ink)}
.cc .cc-about p{margin-top:12px;font:400 15.5px/1.55 var(--sans);color:#3f5a56}
.cc .cc-pills{display:flex;flex-wrap:wrap;gap:7px;margin-top:16px}
.cc .cc-pills li{padding:8px 12px;border-radius:999px;background:#eef6f4;color:var(--teal);font:700 12.5px/1 var(--sans)}
.cc .cc-more{display:inline-block;margin-top:18px;font:800 14px/1 var(--sans);color:#d4502f}

/* stats */
.cc .cc-stats{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.cc .cc-stats li{display:grid;align-content:space-between;gap:16px;min-height:118px;padding:16px;border-radius:22px}
.cc .cc-stats b{font:900 36px/1 var(--sans);letter-spacing:-.03em}
.cc .cc-stats span{font:700 13px/1.25 var(--sans)}
.cc .cc-yellow{background:var(--yellow);color:#3a2a00}
.cc .cc-coral{background:var(--coral);color:var(--ink)}
.cc .cc-white{background:#fff;color:var(--teal)}
.cc .cc-mint{background:var(--mint);color:var(--ink)}

/* horizontal scroll */
.cc .cc-scroll{display:flex;gap:12px;overflow-x:auto;margin:0 -20px!important;padding:4px 20px 10px!important;scroll-snap-type:x mandatory;scroll-padding-inline:20px;scrollbar-width:none}
.cc .cc-scroll::-webkit-scrollbar{display:none}
.cc .cc-story{flex:0 0 76%;scroll-snap-align:start;overflow:hidden;border-radius:26px;background:#fff;color:var(--ink)}
.cc .cc-story-media{position:relative;display:block;aspect-ratio:16/11;overflow:hidden;background:#e7f1ee}
.cc .cc-story-media img{width:100%;height:100%;object-fit:cover;transform:scale(1.08)}
.cc .cc-story-media i{position:absolute;top:12px;left:12px;display:grid;place-items:center;width:40px;height:40px;border-radius:50%;background:var(--yellow);color:#3a2a00;font:900 14px/1 var(--sans);transform:rotate(-8deg)}
.cc .cc-noimg{display:grid;place-items:end start;width:100%;height:100%;padding:16px;font:900 24px/1 var(--sans);color:#fff}
.cc .cc-tone-0{background:var(--coral)}.cc .cc-tone-1{background:var(--teal2)}.cc .cc-tone-2{background:#e0a92a}
.cc .cc-story-copy{display:grid;gap:8px;padding:16px 18px 20px}
.cc .cc-story-copy small{justify-self:start;padding:6px 10px;border-radius:999px;background:#ffe6de;color:#b8401f;font:800 11px/1 var(--sans);letter-spacing:.04em;text-transform:uppercase}
.cc .cc-story-copy strong{font:800 19px/1.25 var(--sans);letter-spacing:-.01em}
.cc .cc-story-copy em{font:600 12.5px/1 var(--sans);color:#6b8581}

/* projects band */
.cc .cc-band{margin-top:44px;padding:36px 20px 30px;background:var(--teal2);border-radius:34px 34px 0 0}
.cc .cc-lede{margin:-6px 0 16px;font:400 15px/1.5 var(--sans);color:var(--soft)}
.cc .cc-projects{display:grid;gap:10px}
.cc .cc-projects a{display:grid;grid-template-columns:40px 1fr 18px;align-items:center;gap:12px;padding:16px;border-radius:20px;background:rgb(255 255 255 / 8%);border:1px solid rgb(255 255 255 / 12%)}
.cc .cc-projects b{display:grid;place-items:center;width:40px;height:40px;border-radius:50%;background:var(--coral);color:var(--ink);font:900 16px/1 var(--sans)}
.cc .cc-projects strong{display:block;font:700 15.5px/1.3 var(--sans);color:#fff}
.cc .cc-projects small{display:block;margin-top:5px;font:700 11.5px/1 var(--sans);color:var(--mint);letter-spacing:.04em;text-transform:uppercase}
.cc .cc-projects i{color:var(--yellow);font-weight:800}

/* awards */
.cc .cc-awards{padding:6px 18px}
.cc .cc-awards li{display:grid;grid-template-columns:66px 1fr;gap:12px;align-items:center;padding:14px 0;border-bottom:1px solid #e3eeeb}
.cc .cc-awards li:last-child{border-bottom:0}
.cc .cc-year{justify-self:start;padding:7px 10px;border-radius:12px;background:var(--yellow);color:#3a2a00;font:900 14px/1 var(--sans);transform:rotate(-4deg)}
.cc .cc-awards strong{display:block;font:800 15.5px/1.25 var(--sans);color:var(--ink)}
.cc .cc-awards small{display:block;margin-top:4px;font:500 13px/1.3 var(--sans);color:#5d7773}

/* photos as polaroids */
.cc .cc-lens figure{flex:0 0 58%;scroll-snap-align:start;padding:10px 10px 14px;border-radius:6px;background:#fff;box-shadow:0 12px 24px rgb(0 0 0 / 25%)}
.cc .cc-lens figure:nth-child(odd){transform:rotate(-2deg)}
.cc .cc-lens figure:nth-child(even){transform:rotate(2deg)}
.cc .cc-lens img{width:100%;aspect-ratio:1;object-fit:cover}
.cc .cc-lens figcaption{margin-top:10px;font:700 13px/1.3 var(--sans);color:var(--ink)}

/* research */
.cc .cc-papers{display:grid;gap:10px}
.cc .cc-papers li{display:grid;gap:9px;padding:18px}
.cc .cc-tag{justify-self:start;padding:6px 11px;border-radius:999px;background:var(--coral);color:var(--ink);font:800 11.5px/1 var(--sans)}
.cc .cc-papers strong{font:800 17px/1.3 var(--sans);color:var(--ink)}
.cc .cc-papers small{font:500 13px/1.35 var(--sans);color:#5d7773}

/* explore */
.cc .cc-tiles{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.cc .cc-tiles a{position:relative;display:grid;align-content:space-between;gap:22px;min-height:128px;padding:16px;border-radius:22px}
.cc .cc-tiles b{font:900 34px/1 var(--sans);letter-spacing:-.03em}
.cc .cc-tiles span{font:800 14.5px/1.2 var(--sans)}
.cc .cc-tiles i{position:absolute;top:14px;right:16px;font-weight:800}

/* contact */
.cc .cc-contact{position:relative;margin:44px 20px 40px;padding:34px 22px 26px;border-radius:30px;background:var(--coral);color:var(--ink)}
.cc .cc-st-contact{top:-14px;right:18px;background:var(--yellow);color:#3a2a00;transform:rotate(5deg)}
.cc .cc-contact h2{font:900 38px/1 var(--sans);letter-spacing:-.035em;color:var(--ink)}
.cc .cc-contact p{margin-top:12px;font:500 15.5px/1.5 var(--sans);color:#4a1f12}
.cc .cc-contact .cc-btns{justify-content:flex-start}
}
""".strip()

DESKTOP_CSS = r"""
@media(min-width:801px){
body.home{background:#0c5a52!important;padding:0!important;margin:0!important}
body.home aside.identity,body.home header.desktophead,body.home header.mobilehead,body.home nav.mobilemenu,body.home section.deskhome,body.home .menubackdrop{display:none!important}
body.home .portalhome-mobile{display:block!important;width:100%!important;max-width:none!important;margin:0!important;padding:0!important;border:0!important;border-radius:0!important;box-shadow:none!important;background:#0c5a52!important;grid-column:1/-1!important}
body.home .portalhome-mobile>.cc{
  --teal:#0c5a52;--teal2:#08443e;--coral:#ff7a59;--yellow:#ffd34d;--mint:#9fe0cf;--white:#ffffff;--ink:#0b2f2b;--soft:#cfe7e2;
  --sans:system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;
  --gutter:max(40px,calc((100vw - 1180px)/2));
  display:grid;grid-template-columns:[full-start] var(--gutter) [main-start] minmax(0,1fr) minmax(0,1fr) [main-end] var(--gutter) [full-end];
  column-gap:0;overflow:hidden;background:var(--teal);color:#fff;font-family:var(--sans);text-align:left;-webkit-font-smoothing:antialiased;
}
.cc>*{grid-column:main-start/main-end;min-width:0}
.cc *{box-sizing:border-box}
.cc h1,.cc h2,.cc p,.cc ul,.cc ol,.cc li,.cc figure{margin:0;padding:0;list-style:none;letter-spacing:normal;text-transform:none;text-shadow:none}
.cc a{color:inherit;text-decoration:none}
.cc img{display:block;max-width:100%}
.cc i,.cc em{font-style:normal}

/* top bar with links */
.cc .cc-bar{grid-column:full-start/full-end;position:sticky;top:0;z-index:30;display:flex;align-items:center;justify-content:space-between;padding:18px var(--gutter);background:rgb(12 90 82 / 92%);backdrop-filter:blur(8px)}
.cc .cc-logo{font:900 20px/1 var(--sans);letter-spacing:.06em}
.cc .cc-logo span{color:var(--coral)}
.cc .cc-menu{display:none}
.cc .cc-links{display:flex;gap:4px}
.cc .cc-links a{padding:10px 13px;border-radius:999px;font:700 14px/1 var(--sans);color:#e7f4f1;transition:background .2s,color .2s}
.cc .cc-links a:hover,.cc .cc-links a:focus-visible{background:var(--coral);color:var(--ink)}
.cc .cc-links a[href="contact/"]{background:#fff;color:var(--teal)}

/* hero: words left, photo right */
.cc .cc-hero{position:relative;display:grid;grid-template-columns:1.15fr .85fr;grid-template-areas:"outline outline" "title pic" "sub pic" "btns pic";column-gap:40px;align-items:start;padding:10px 0 56px}
.cc .cc-outline{grid-area:outline;font:900 clamp(110px,13vw,190px)/.85 var(--sans);letter-spacing:-.05em;color:transparent;-webkit-text-stroke:1.5px rgb(255 255 255 / 26%);white-space:nowrap}
.cc .cc-pic{grid-area:pic;position:relative;width:min(100%,360px);aspect-ratio:1;justify-self:center;margin-top:-90px}
.cc .cc-pic img{width:100%;height:100%;border-radius:50%;object-fit:cover;border:8px solid var(--coral)}
.cc .cc-st{position:absolute;padding:10px 16px;border-radius:999px;font:800 14px/1 var(--sans);white-space:nowrap;box-shadow:0 8px 16px rgb(0 0 0 / 25%)}
.cc .cc-st1{top:24px;left:-44px;background:var(--yellow);color:#3a2a00;transform:rotate(-10deg)}
.cc .cc-st2{bottom:56px;right:-40px;background:#fff;color:var(--teal);transform:rotate(8deg)}
.cc .cc-st3{bottom:0;left:-10px;background:var(--coral);color:var(--ink);transform:rotate(-4deg)}
.cc .cc-hero h1{grid-area:title;align-self:end;margin-top:0;font:900 clamp(56px,6.2vw,84px)/.98 var(--sans);letter-spacing:-.04em;color:#fff}
.cc .cc-sub{grid-area:sub;max-width:34ch;margin-top:18px;font:400 20px/1.5 var(--sans);color:var(--soft)}
.cc .cc-btns{display:flex;flex-wrap:wrap;gap:12px;margin-top:26px}
.cc .cc-hero .cc-btns{grid-area:btns}
.cc .cc-btn{display:inline-flex;align-items:center;justify-content:center;height:54px;padding:0 26px;border-radius:999px;font:800 16px/1 var(--sans);transition:transform .2s}
.cc .cc-btn:hover{transform:translateY(-2px)}
.cc .cc-btn-white{background:#fff;color:var(--teal)}
.cc .cc-btn-line{border:2px solid #fff;color:#fff}
.cc .cc-btn-dark{background:var(--ink);color:#fff}
.cc .cc-btn-darkline{border:2px solid var(--ink);color:var(--ink)}

/* ticker */
.cc .cc-ticker{grid-column:full-start/full-end;overflow:hidden;background:var(--yellow);color:#3a2a00;transform:rotate(-1.2deg);margin:0 -20px;box-shadow:0 10px 20px rgb(0 0 0 / 18%)}
.cc .cc-ticker-track{display:flex;width:max-content;animation:cc-marquee 34s linear infinite}
.cc .cc-ticker span{display:flex;align-items:center;gap:20px;padding:16px 0 16px 20px;font:900 17px/1 var(--sans);text-transform:uppercase;letter-spacing:.04em;white-space:nowrap}
.cc .cc-ticker span:after{content:"●";font-size:9px;color:var(--coral)}
@keyframes cc-marquee{to{transform:translateX(-50%)}}
@media(prefers-reduced-motion:reduce){.cc .cc-ticker-track{animation:none}}

/* shared section bits */
.cc .cc-sec{padding:64px 0 0}
.cc .cc-head{display:flex;align-items:baseline;justify-content:space-between;gap:12px;margin-bottom:20px}
.cc .cc-head h2{font:900 36px/1.05 var(--sans);letter-spacing:-.025em;color:#fff}
.cc .cc-head a{flex:none;font:800 15px/1 var(--sans);color:var(--yellow)}
.cc .cc-head a:hover{text-decoration:underline}
.cc .cc-card{border-radius:28px;background:#fff;color:var(--ink)}
.cc .cc-kick{display:inline-block;padding:8px 13px;border-radius:999px;background:var(--mint);color:var(--ink);font:800 13px/1 var(--sans)}

/* about + numbers side by side */
.cc>section[aria-labelledby="cc-about-title"]{grid-column:main-start/span 1;padding-right:12px}
.cc>section[aria-label="At a glance"]{grid-column:span 1/main-end;padding:64px 0 0 12px}
.cc .cc-about{height:100%;padding:32px}
.cc .cc-about h2{margin-top:16px;font:900 28px/1.15 var(--sans);letter-spacing:-.02em;color:var(--ink)}
.cc .cc-about p{margin-top:14px;font:400 16.5px/1.6 var(--sans);color:#3f5a56}
.cc .cc-pills{display:flex;flex-wrap:wrap;gap:8px;margin-top:18px}
.cc .cc-pills li{padding:9px 13px;border-radius:999px;background:#eef6f4;color:var(--teal);font:700 13px/1 var(--sans)}
.cc .cc-more{display:inline-block;margin-top:20px;font:800 15px/1 var(--sans);color:#d4502f}
.cc .cc-stats{display:grid;grid-template-columns:1fr 1fr;gap:12px;height:100%}
.cc .cc-stats li{display:grid;align-content:space-between;gap:16px;min-height:150px;padding:22px;border-radius:24px;transition:transform .2s}
.cc .cc-stats li:hover{transform:rotate(-1.5deg) scale(1.02)}
.cc .cc-stats b{font:900 48px/1 var(--sans);letter-spacing:-.03em}
.cc .cc-stats span{font:700 15px/1.25 var(--sans)}
.cc .cc-yellow{background:var(--yellow);color:#3a2a00}
.cc .cc-coral{background:var(--coral);color:var(--ink)}
.cc .cc-white{background:#fff;color:var(--teal)}
.cc .cc-mint{background:var(--mint);color:var(--ink)}

/* selected work as a 3-column grid */
.cc .cc-scroll{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:18px;overflow:visible;margin:0;padding:0}
.cc .cc-story{display:block;overflow:hidden;border-radius:26px;background:#fff;color:var(--ink);transition:transform .25s,box-shadow .25s}
.cc .cc-story:hover{transform:translateY(-6px);box-shadow:0 22px 40px rgb(0 0 0 / 28%)}
.cc .cc-story-media{position:relative;display:block;aspect-ratio:16/10;overflow:hidden;background:#e7f1ee}
.cc .cc-story-media img{width:100%;height:100%;object-fit:cover;transform:scale(1.08);transition:transform .4s}
.cc .cc-story:hover .cc-story-media img{transform:scale(1.14)}
.cc .cc-story-media i{position:absolute;top:14px;left:14px;display:grid;place-items:center;width:44px;height:44px;border-radius:50%;background:var(--yellow);color:#3a2a00;font:900 15px/1 var(--sans);transform:rotate(-8deg)}
.cc .cc-noimg{display:grid;place-items:end start;width:100%;height:100%;padding:18px;font:900 28px/1 var(--sans);color:#fff}
.cc .cc-tone-0{background:var(--coral)}.cc .cc-tone-1{background:var(--teal2)}.cc .cc-tone-2{background:#e0a92a}
.cc .cc-story-copy{display:grid;gap:9px;padding:18px 20px 22px}
.cc .cc-story-copy small{justify-self:start;padding:6px 10px;border-radius:999px;background:#ffe6de;color:#b8401f;font:800 11.5px/1 var(--sans);letter-spacing:.04em;text-transform:uppercase}
.cc .cc-story-copy strong{font:800 19px/1.3 var(--sans);letter-spacing:-.01em;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
.cc .cc-story-copy em{font:600 13px/1 var(--sans);color:#6b8581}

/* behind the reporting */
.cc .cc-band{margin-top:72px;padding:40px;background:var(--teal2);border-radius:34px}
.cc .cc-lede{margin:-8px 0 20px;max-width:60ch;font:400 17px/1.5 var(--sans);color:var(--soft)}
.cc .cc-projects{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.cc .cc-projects a{display:grid;grid-template-columns:44px 1fr 18px;align-items:center;gap:14px;height:100%;padding:18px;border-radius:20px;background:rgb(255 255 255 / 8%);border:1px solid rgb(255 255 255 / 12%);transition:background .2s}
.cc .cc-projects a:hover{background:rgb(255 255 255 / 16%)}
.cc .cc-projects b{display:grid;place-items:center;width:44px;height:44px;border-radius:50%;background:var(--coral);color:var(--ink);font:900 17px/1 var(--sans)}
.cc .cc-projects strong{display:block;font:700 16.5px/1.3 var(--sans);color:#fff}
.cc .cc-projects small{display:block;margin-top:6px;font:700 12px/1 var(--sans);color:var(--mint);letter-spacing:.04em;text-transform:uppercase}
.cc .cc-projects i{color:var(--yellow);font-weight:800}

/* awards and research side by side */
.cc>section[aria-labelledby="cc-awards-title"]{order:20;grid-column:main-start/span 1;padding-right:12px}
.cc>section[aria-labelledby="cc-research-title"]{order:21;grid-column:span 1/main-end;padding-left:12px}
.cc>section[aria-labelledby="cc-lens-title"]{order:22}
.cc>section[aria-labelledby="cc-explore-title"]{order:23}
.cc>.cc-contact{order:24}
.cc .cc-awards{padding:8px 24px}
.cc .cc-awards li{display:grid;grid-template-columns:72px 1fr;gap:14px;align-items:center;padding:16px 0;border-bottom:1px solid #e3eeeb}
.cc .cc-awards li:last-child{border-bottom:0}
.cc .cc-year{justify-self:start;padding:8px 11px;border-radius:12px;background:var(--yellow);color:#3a2a00;font:900 15px/1 var(--sans);transform:rotate(-4deg)}
.cc .cc-awards strong{display:block;font:800 16px/1.25 var(--sans);color:var(--ink)}
.cc .cc-awards small{display:block;margin-top:4px;font:500 13.5px/1.3 var(--sans);color:#5d7773}
.cc .cc-papers{display:grid;gap:12px}
.cc .cc-papers li{display:grid;gap:10px;padding:22px}
.cc .cc-tag{justify-self:start;padding:7px 12px;border-radius:999px;background:var(--coral);color:var(--ink);font:800 12px/1 var(--sans)}
.cc .cc-papers strong{font:800 18px/1.3 var(--sans);color:var(--ink)}
.cc .cc-papers small{font:500 14px/1.35 var(--sans);color:#5d7773}

/* photos as polaroids */
.cc .cc-lens{grid-template-columns:repeat(4,minmax(0,1fr));gap:26px;padding:8px 6px}
.cc .cc-lens figure{padding:12px 12px 16px;border-radius:6px;background:#fff;box-shadow:0 12px 24px rgb(0 0 0 / 25%);transition:transform .25s}
.cc .cc-lens figure:nth-child(odd){transform:rotate(-2deg)}
.cc .cc-lens figure:nth-child(even){transform:rotate(2deg)}
.cc .cc-lens figure:hover{transform:rotate(0) scale(1.04);z-index:2}
.cc .cc-lens img{width:100%;aspect-ratio:1;object-fit:cover}
.cc .cc-lens figcaption{margin-top:10px;font:700 13.5px/1.3 var(--sans);color:var(--ink);display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}

/* explore */
.cc .cc-tiles{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}
.cc .cc-tiles a{position:relative;display:grid;align-content:space-between;gap:26px;min-height:160px;padding:22px;border-radius:24px;transition:transform .2s}
.cc .cc-tiles a:hover{transform:translateY(-4px) rotate(-1deg)}
.cc .cc-tiles b{font:900 46px/1 var(--sans);letter-spacing:-.03em}
.cc .cc-tiles span{font:800 16px/1.2 var(--sans)}
.cc .cc-tiles i{position:absolute;top:18px;right:20px;font-weight:800}

/* contact */
.cc .cc-contact{position:relative;display:grid;grid-template-columns:1fr auto;grid-template-areas:"title btns" "text btns";column-gap:40px;align-items:center;margin:72px 0 64px;padding:48px 52px;border-radius:34px;background:var(--coral);color:var(--ink)}
.cc .cc-st-contact{top:-16px;right:40px;background:var(--yellow);color:#3a2a00;transform:rotate(5deg)}
.cc .cc-contact h2{grid-area:title;font:900 52px/1 var(--sans);letter-spacing:-.035em;color:var(--ink)}
.cc .cc-contact p{grid-area:text;margin-top:14px;font:500 18px/1.5 var(--sans);color:#4a1f12}
.cc .cc-contact .cc-btns{grid-area:btns;margin-top:0}
/* round 3: selected work as one lead story and a compact list; explore straight after it */
.cc #cc-work .cc-scroll{grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);grid-auto-rows:auto;gap:10px 20px}
.cc #cc-work .cc-story:first-child{grid-row:1/span 5;display:flex;flex-direction:column}
.cc #cc-work .cc-story:first-child .cc-story-media{flex:1;aspect-ratio:auto;min-height:260px}
.cc #cc-work .cc-story:first-child .cc-story-copy strong{font-size:22px}
.cc #cc-work .cc-story:not(:first-child){display:grid;grid-template-columns:128px minmax(0,1fr);align-items:center;border-radius:18px}
.cc #cc-work .cc-story:not(:first-child) .cc-story-media{aspect-ratio:auto;height:88px}
.cc #cc-work .cc-story:not(:first-child) .cc-story-media i{top:7px;left:7px;width:28px;height:28px;font-size:11px}
.cc #cc-work .cc-story:not(:first-child) .cc-story-copy{gap:5px;padding:8px 16px}
.cc #cc-work .cc-story:not(:first-child) .cc-story-copy small{padding:4px 8px;font-size:10px}
.cc #cc-work .cc-story:not(:first-child) .cc-story-copy strong{font-size:15.5px;line-height:1.28;-webkit-line-clamp:2}
.cc #cc-work .cc-story:not(:first-child) .cc-story-copy em{font-size:12px}
.cc #cc-work .cc-story:not(:first-child):hover{transform:translateX(4px)}
.cc>section[aria-labelledby="cc-explore-title"]{order:0;padding-top:40px}
.cc>section[aria-labelledby="cc-explore-title"] .cc-head{margin-bottom:14px}
.cc .cc-tiles{gap:12px}
.cc .cc-tiles a{min-height:0;gap:10px;padding:16px 20px;border-radius:20px}
.cc .cc-tiles b{font-size:32px}
.cc .cc-tiles span{font-size:15px}
.cc .cc-tiles i{top:14px;right:16px}
}
""".strip()


# Motion around the hero photo that plays once each time the visitor changes
# scroll direction (or the photo comes back into view): the dashed ring turns
# once and the three labels move to new spots around the photo.
MOTION_CSS = r"""
.cc .cc-pic::before{content:"";position:absolute;inset:-16px;border-radius:50%;border:3px dashed var(--yellow);opacity:.8;pointer-events:none}
.cc .cc-pic::after{content:"";position:absolute;inset:-16px;border-radius:50%;background:radial-gradient(circle at 50% 0,var(--yellow) 0 7px,transparent 8px);pointer-events:none}
.cc .cc-pic img{position:relative;z-index:1}
.cc .cc-st{z-index:2}
.cc .cc-pic.js .cc-st{top:var(--y);left:var(--x);right:auto;bottom:auto;transform:translate(-50%,-50%) rotate(var(--r));transition:top .9s cubic-bezier(.5,0,.2,1),left .9s cubic-bezier(.5,0,.2,1),transform .9s cubic-bezier(.5,0,.2,1)}
.cc .cc-pic.spin::before,.cc .cc-pic.spin::after{animation:cc-turn 1.2s cubic-bezier(.5,0,.2,1)}
.cc .cc-pic.spin img{animation:cc-pop 1.2s ease}
@keyframes cc-turn{to{rotate:360deg}}
.cc .cc-beatline{display:block;margin-bottom:8px;font:800 14px/1.3 var(--sans);letter-spacing:.02em;color:var(--yellow)}
.cc .cc-beat{display:inline-block;color:var(--soft);transition:opacity .35s ease,translate .35s ease}
.cc .cc-beat.out{opacity:0;translate:0 8px}
.cc .cc-outline,.cc .cc-pic{will-change:translate}
.cc.rise .cc-story{opacity:0;translate:0 28px;transition:opacity .7s ease,translate .7s cubic-bezier(.2,.7,.2,1)}
.cc.rise .cc-story.in{opacity:1;translate:0 0}
@keyframes cc-pop{40%{scale:1.03}}
@media (prefers-reduced-motion:reduce){.cc .cc-beat{transition:none}.cc.rise .cc-story{opacity:1;translate:none;transition:none}.cc .cc-pic.js .cc-st{transition:none}.cc .cc-pic.spin::before,.cc .cc-pic.spin::after,.cc .cc-pic.spin img{animation:none}}
""".strip()

MOTION_JS = r"""
(()=>{const pic=document.querySelector('.cc .cc-pic');if(!pic)return;
const slots=[[10,14,-10],[96,30,7],[98,78,8],[70,102,-4],[18,96,-4],[-2,55,-8]];
const st=[...pic.querySelectorAll('.cc-st')],base=[0,2,4];let k=0;
const place=()=>st.forEach((e,i)=>{const s=slots[(base[i]+k)%slots.length];e.style.setProperty('--x',s[0]+'%');e.style.setProperty('--y',s[1]+'%');e.style.setProperty('--r',s[2]+'deg')});
place();pic.classList.add('js');
if(matchMedia('(prefers-reduced-motion: reduce)').matches)return;
let lastY=scrollY,dir=0,lastT=0;
const play=()=>{const n=Date.now();if(n-lastT<900)return;lastT=n;k++;place();pic.classList.remove('spin');void pic.offsetWidth;pic.classList.add('spin')};
const seen=()=>{const r=pic.getBoundingClientRect();return r.bottom>0&&r.top<innerHeight};
addEventListener('scroll',()=>{const y=scrollY,d=y>lastY?1:y<lastY?-1:0;lastY=y;if(!d||d===dir)return;dir=d;if(seen())play()},{passive:true});
new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting&&lastT)play()}),{threshold:.35}).observe(pic);
const cc=pic.closest('.cc'),outline=cc&&cc.querySelector('.cc-outline');
let tick=false;const depth=()=>{tick=false;const y=Math.min(scrollY,1000);if(outline)outline.style.translate=`0 ${(y*.32).toFixed(1)}px`;pic.style.translate=`0 ${(y*-.07).toFixed(1)}px`};
addEventListener('scroll',()=>{if(!tick){tick=true;requestAnimationFrame(depth)}},{passive:true});
const beat=cc&&cc.querySelector('.cc-beat');
if(beat){const list=(beat.dataset.beats||'').split('|').filter(Boolean);let b=0;setInterval(()=>{if(document.hidden||list.length<2)return;beat.classList.add('out');setTimeout(()=>{b=(b+1)%list.length;beat.textContent=list[b];beat.classList.remove('out')},360)},2800)}
const count=el=>{const t=el.textContent.trim(),m=t.match(/^(\d+)(\D*)$/);if(!m)return;const n=+m[1];if(n>=1900&&n<=2100)return;const t0=performance.now(),d=1400;const f=now=>{const p=Math.min(1,Math.max(0,(now-t0)/d)),e=1-Math.pow(1-p,3);el.textContent=Math.round(n*e)+m[2];if(p<1)requestAnimationFrame(f)};el.textContent='0'+m[2];requestAnimationFrame(f)};
const nums=cc?[...cc.querySelectorAll('.cc-stats b')]:[];
const io1=new IntersectionObserver(es=>es.forEach(e=>{if(e.isIntersecting){io1.unobserve(e.target);count(e.target)}}),{threshold:.6});nums.forEach(n=>io1.observe(n));
const cards=cc?[...cc.querySelectorAll('.cc-story')]:[];
if(cards.length){cc.classList.add('rise');const io2=new IntersectionObserver(es=>{let k=0;es.forEach(e=>{if(e.isIntersecting){io2.unobserve(e.target);const el=e.target;setTimeout(()=>el.classList.add('in'),k++*140)}})},{threshold:.15,rootMargin:'0px 0px -6% 0px'});cards.forEach(c=>io2.observe(c))}
})();
""".strip()


def paint(css: str) -> str:
    return apply_theme(css) if THEME else apply_tone(css)


def main() -> None:
    if not HOME.is_file():
        raise FileNotFoundError('dist/index.html does not exist; run the build first')
    source = HOME.read_text(encoding='utf-8')
    start = source.find('<section class="portalhome portalhome-mobile"')
    if start < 0:
        raise RuntimeError('Phone homepage section is missing')
    inner = source.find('>', start) + 1
    footer = source.find('<footer class="sitefooter"', inner)
    if footer < 0:
        raise RuntimeError('Shared site footer is missing from the phone homepage')

    settings = load_json(CONTENT / 'settings.json', {})
    work = published_work()
    markup = (
        '<div class="cc">'
        + hero_block(work, settings)
        + ticker_block()
        + about_block(settings)
        + stats_block(work, settings)
        + work_block(work)
        + explore_block(work)
        + projects_block()
        + recognition_block(settings)
        + lens_block()
        + research_block(settings)
        + contact_block(settings)
        + '</div>'
    )
    source = source[:inner] + markup + source[footer:]
    for old_id in ('mobile-editorial-home-v1', 'mobile-portfolio-home-v2', STYLE_ID):
        marker = f'<style id="{old_id}">'
        while marker in source:
            a = source.find(marker)
            b = source.find('</style>', a) + len('</style>')
            source = source[:a] + source[b:]
    marker = f'<style id="{DESKTOP_STYLE_ID}">'
    while marker in source:
        a = source.find(marker)
        b = source.find('</style>', a) + len('</style>')
        source = source[:a] + source[b:]
    source = source.replace('</head>', f'<style id="{STYLE_ID}">\n{paint(CSS)}\n</style></head>', 1)
    if DESKTOP_HOME:
        source = source.replace('</head>', f'<style id="{DESKTOP_STYLE_ID}">\n{paint(DESKTOP_CSS)}\n</style></head>', 1)
    marker = f'<style id="{STYLE_ID}-motion">'
    while marker in source:
        a = source.find(marker)
        b = source.find('</style>', a) + len('</style>')
        source = source[:a] + source[b:]
    source = source.replace('</head>', f'<style id="{STYLE_ID}-motion">\n{paint(MOTION_CSS)}\n</style></head>', 1)
    marker = f'<script id="{STYLE_ID}-motion-js">'
    while marker in source:
        a = source.find(marker)
        b = source.find('</script>', a) + len('</script>')
        source = source[:a] + source[b:]
    source = source.replace('</body>', f'<script id="{STYLE_ID}-motion-js">\n{MOTION_JS}\n</script></body>', 1)
    extra = home_extra()
    if extra:
        source = source.replace('</head>', f'<style id="{DESKTOP_STYLE_ID}-theme">{extra}</style></head>', 1)
    HOME.write_text(source, encoding='utf-8')
    print(f'Portfolio phone homepage applied: {len(work)} bylined works, desktop untouched')


if __name__ == '__main__':
    main()
