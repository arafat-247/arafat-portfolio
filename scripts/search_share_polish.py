"""Final search and link-preview polish on the built site.

- adds PNG and Apple touch icons next to the SVG favicon
- names the site in preview titles of section pages
- gives story pages an image description that matches the story
- adds author tags for articles
- gives each reporting case study its own preview card with its lead figure
"""
from __future__ import annotations

import html
import json
import re
from hashlib import sha256
from pathlib import Path

from PIL import Image, ImageDraw

from social_cards import (ACCENT, GREEN, HEIGHT, INK, MUTED, SANS_BOLD_FONTS, SANS_FONTS, WIDTH,
                          fit_headline, load_font)

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'dist'
CONTENT = ROOT / 'content'
SITE = 'https://arafatrahaman.com'
NAME = 'Arafat Rahaman'

ICON_RE = re.compile(r'<link rel="icon" href="(?P<prefix>[^"]*?)assets/favicon\.svg" type="image/svg\+xml">')
META_RE = lambda prop: re.compile(r'<meta (?:property|name)="' + re.escape(prop) + r'" content="([^"]*)">')


def meta(source: str, prop: str) -> str:
    m = META_RE(prop).search(source)
    return html.unescape(m.group(1)) if m else ''


def set_meta(source: str, prop: str, value: str) -> str:
    esc = html.escape(value, quote=True)
    pattern = META_RE(prop)
    attr = 'name' if prop.startswith('twitter:') else 'property'
    if pattern.search(source):
        return pattern.sub(lambda m: m.group(0).split(' content=')[0] + f' content="{esc}">', source, count=1)
    return source.replace('</head>', f'<meta {attr}="{prop}" content="{esc}"></head>', 1)


def add_icons(source: str) -> str:
    if 'rel="apple-touch-icon"' in source:
        return source
    m = ICON_RE.search(source)
    if not m:
        return source
    p = m.group('prefix')
    extra = (f'<link rel="icon" href="{p}assets/favicon.png" type="image/png" sizes="96x96">'
             f'<link rel="apple-touch-icon" href="{p}assets/apple-touch-icon.png">')
    return source[:m.end()] + extra + source[m.end():]


def case_card(study: dict) -> str:
    out = DIST / 'assets' / 'social'
    out.mkdir(parents=True, exist_ok=True)
    figures = study.get('figures') or []
    lead = figures[0] if figures else None
    key = json.dumps([study.get('slug'), study.get('title'), lead, study.get('date_published'), 'v2'], ensure_ascii=False)
    filename = f"case-{study['slug']}-{sha256(key.encode()).hexdigest()[:8]}.jpg"
    target = out / filename
    if target.is_file():
        return 'assets/social/' + filename
    image = Image.new('RGB', (WIDTH, HEIGHT), GREEN)
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((40, 40, WIDTH - 40, HEIGHT - 40), radius=26, outline=(116, 150, 128), width=2)
    draw.text((90, 92), 'REPORTING CASE STUDY', font=load_font(SANS_BOLD_FONTS, 20), fill=ACCENT)
    draw.rounded_rectangle((90, 128, 190, 134), radius=3, fill=ACCENT)
    font, lines, spacing = fit_headline(draw, study.get('title'), 640 if lead else 1000, 260)
    y = 160
    for line in lines:
        draw.text((90, y), line, font=font, fill=INK)
        y += draw.textbbox((0, 0), 'Ag', font=font)[3] + spacing
    if lead:
        value, label = str(lead[0]), str(lead[1])
        x0 = 780
        draw.line((x0 - 30, 160, x0 - 30, 420), fill=(91, 139, 124), width=1)
        vf = load_font(SANS_BOLD_FONTS, 60)
        while draw.textlength(value, font=vf) > 330 and vf.size > 30:
            vf = load_font(SANS_BOLD_FONTS, vf.size - 4)
        draw.text((x0, 170), value, font=vf, fill=(217, 173, 111))
        lf = load_font(SANS_FONTS, 22)
        words, row, ly = label.split(), '', 170 + vf.size + 24
        for w in words:
            trial = (row + ' ' + w).strip()
            if draw.textlength(trial, font=lf) > 330 and row:
                draw.text((x0, ly), row, font=lf, fill=MUTED); ly += 30; row = w
            else:
                row = trial
        if row:
            draw.text((x0, ly), row, font=lf, fill=MUTED)
    draw.line((90, 482, WIDTH - 90, 482), fill=(91, 139, 124), width=1)
    draw.text((90, 505), 'ARAFAT RAHAMAN', font=load_font(SANS_BOLD_FONTS, 22), fill=INK)
    sub = 'Behind the reporting · arafatrahaman.com'
    draw.text((90, 540), sub, font=load_font(SANS_FONTS, 18), fill=MUTED)
    image.save(target, 'JPEG', quality=84, optimize=True, progressive=True)
    return 'assets/social/' + filename


def polish_sitemap() -> int:
    path = DIST / 'sitemap.xml'
    xml = path.read_text(encoding='utf-8')
    have = set(re.findall(r'<loc>([^<]*)</loc>', xml))
    add = []
    for page in sorted((DIST / 'collections').glob('*/index.html')):
        url = f"{SITE}/collections/{page.parent.name}/"
        head = page.read_text(encoding='utf-8')[:4000]
        if url not in have and 'noindex' not in head:
            add.append(f'<url><loc>{url}</loc></url>')
    if add:
        xml = xml.replace('</urlset>', ''.join(add) + '</urlset>')
        path.write_text(xml, encoding='utf-8')
    return len(add)


def polish_feed() -> int:
    from email.utils import format_datetime
    from datetime import datetime, timezone
    path = DIST / 'feed.xml'
    if not path.is_file():
        return 0
    xml = path.read_text(encoding='utf-8')
    dates = dict(re.findall(r'<loc>([^<]*)</loc><lastmod>([^<]*)</lastmod>', (DIST / 'sitemap.xml').read_text(encoding='utf-8')))
    count = 0

    def add_date(m):
        nonlocal count
        item = m.group(0)
        link = re.search(r'<link>([^<]*)</link>', item)
        if '<pubDate>' in item or not link or link.group(1) not in dates:
            return item
        try:
            d = datetime.strptime(dates[link.group(1)][:10], '%Y-%m-%d').replace(hour=6, tzinfo=timezone.utc)
        except ValueError:
            return item
        count += 1
        return item.replace('</item>', f'<pubDate>{format_datetime(d)}</pubDate><author>{NAME}</author></item>')

    xml = re.sub(r'<item>.*?</item>', add_date, xml, flags=re.S)
    if 'xmlns:atom' not in xml:
        xml = xml.replace('<rss version="2.0">', '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">', 1)
        xml = xml.replace('<channel>', f'<channel><atom:link href="{SITE}/feed.xml" rel="self" type="application/rss+xml"/><language>en</language>', 1)
    path.write_text(xml, encoding='utf-8')
    return count


def research_schema() -> int:
    settings = json.loads((CONTENT / 'settings.json').read_text(encoding='utf-8'))
    papers = settings.get('research') or []
    page = DIST / 'about' / 'index.html'
    if not papers or not page.is_file():
        return 0
    source = page.read_text(encoding='utf-8')
    if 'id="research-schema"' in source:
        return 0
    items = []
    for p in papers:
        doi = str(p.get('doi') or '').strip()
        if not p.get('title') or not re.fullmatch(r'10\.\d{4,9}/[^\s"<>]+', doi):
            continue
        authors = [{'@id': f'{SITE}/about/#person', 'name': NAME}] + [{'@type': 'Person', 'name': str(c)} for c in p.get('coauthors', []) if c]
        item = {'@type': 'ScholarlyArticle', 'name': p['title'], 'author': authors,
                'url': f'https://doi.org/{doi}', 'sameAs': f'https://doi.org/{doi}',
                'identifier': {'@type': 'PropertyValue', 'propertyID': 'DOI', 'value': doi}}
        if p.get('date'):
            item['datePublished'] = str(p['date'])
        if p.get('status'):
            item['creativeWorkStatus'] = str(p['status'])
        items.append(item)
    if not items:
        return 0
    data = {'@context': 'https://schema.org', '@graph': items}
    tag = '<script type="application/ld+json" id="research-schema">' + json.dumps(data, ensure_ascii=False).replace('</', '<\\/') + '</script>'
    page.write_text(source.replace('</head>', tag + '</head>', 1), encoding='utf-8')
    return len(items)


NOT_FOUND_MAIN = (
    '<main id="main"><section class="page nfpage"><header class="pageintro" data-cx-word="404"><div>'
    '<span class="eyebrow">Error 404</span><h1>Page not found</h1>'
    '<p>This page has moved or no longer exists. Here are a few places to pick up from.</p></div></header>'
    '<nav class="nflinks" aria-label="Places to go">'
    '<a class="nfmain" href="./">Go to the homepage</a><a href="reporting/">Reporting</a>'
    '<a href="case-studies/">Case studies</a><a href="contact/">Contact</a></nav></section>'
)
NOT_FOUND_CSS = (
    '<style id="nf-css">body[data-section="404"]{min-height:100vh;background:#122f2a}'
    'body[data-section="404"] main,body[data-section="404"] .page{min-height:0!important}'
    '.nflinks{display:flex;flex-wrap:wrap;gap:10px;margin:20px 0 4px}'
    '.nflinks a{display:inline-flex;align-items:center;border:1.5px solid #173e38;color:#173e38;border-radius:999px;'
    'padding:10px 18px;font-weight:700;text-decoration:none;font-size:.95rem}'
    '.nflinks a.nfmain{background:#173e38;color:#f1ead9}'
    '@media(max-width:800px){.nflinks a{flex:1 1 calc(50% - 10px);justify-content:center;padding:10px 12px}'
    '.nflinks a.nfmain{flex-basis:100%}}</style>'
)


def fix_not_found_page() -> bool:
    """GitHub Pages serves 404.html at whatever address was missed, so its
    relative links to styles and pages break below the top level. A base
    address makes them resolve from the site root everywhere."""
    page = DIST / '404.html'
    if not page.exists():
        return False
    doc = page.read_text(encoding='utf-8')
    if '<base href="/">' in doc:
        return False
    doc = re.sub(r'(<head[^>]*>)', r'\1<base href="/"><meta name="robots" content="noindex">', doc, count=1)
    doc = doc.replace('</head>', NOT_FOUND_CSS + '</head>', 1)
    start, end = doc.find('<main id="main">'), doc.find('</main>')
    if start != -1 and end != -1:
        doc = doc[:start] + NOT_FOUND_MAIN + doc[end:]
    page.write_text(doc, encoding='utf-8')
    return True


def main() -> None:
    fix_not_found_page()
    studies = json.loads((CONTENT / 'case-studies.json').read_text(encoding='utf-8')).get('case_studies', [])
    by_slug = {s['slug']: s for s in studies if s.get('slug')}
    changed = cards = 0
    for path in DIST.rglob('*.html'):
        rel = path.relative_to(DIST).as_posix()
        if rel.startswith('admin/'):
            continue
        source = path.read_text(encoding='utf-8')
        if '<head' not in source or 'og:title' not in source:
            continue
        new = add_icons(source)
        if '<meta name="author"' not in new:
            new = new.replace('</head>', f'<meta name="author" content="{NAME}"></head>', 1)
        og_type = meta(new, 'og:type')
        title = meta(new, 'og:title')
        parts = rel.split('/')
        if parts[0] == 'case-studies' and len(parts) == 3 and parts[1] in by_slug:
            study = by_slug[parts[1]]
            img = SITE + '/' + case_card(study)
            cards += 1
            new = set_meta(new, 'og:type', 'article')
            new = set_meta(new, 'og:image', img)
            new = set_meta(new, 'twitter:image', img)
            alt = f'Reporting case study: {title}'
            new = set_meta(new, 'og:image:alt', alt)
            new = set_meta(new, 'twitter:image:alt', alt)
            if study.get('date_published') and 'article:published_time' not in new:
                new = set_meta(new, 'article:published_time', str(study['date_published']))
            og_type = 'article'
        elif og_type == 'article' and '/assets/social/' in meta(new, 'og:image'):
            alt = f'{title}, reported by {NAME}'
            new = set_meta(new, 'og:image:alt', alt)
            new = set_meta(new, 'twitter:image:alt', alt)
        if og_type == 'article':
            if 'article:author' not in new:
                new = new.replace('</head>', f'<meta property="article:author" content="{SITE}/about/"></head>', 1)
        elif title and NAME not in title:
            new = set_meta(new, 'og:title', f'{title} — {NAME}')
            new = set_meta(new, 'twitter:title', f'{title} — {NAME}')
        if new != source:
            path.write_text(new, encoding='utf-8')
            changed += 1
    print(f'Search and sharing polish: {changed} pages updated, {cards} case study cards, '
          f'{polish_sitemap()} topic pages added to sitemap, {polish_feed()} feed dates, {research_schema()} papers described')


if __name__ == '__main__':
    main()
