#!/usr/bin/env python3
"""Add a "Beyond the newsroom" page (chupichupi) and point to it from the menu, About, Contact and the
footer of inner pages. The homepage is left alone.

Runs near the end of the deploy, after read_next.py. Running it twice changes nothing.
"""
from __future__ import annotations

import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / 'dist'
SITE = 'https://arafatrahaman.com'
MARK = 'data-projects="1"'

TITLE = 'Beyond the newsroom — Arafat Rahaman'
DESC = ('Work by Arafat Rahaman beyond the newsroom, including chupichupi, '
        'an anonymous chat site they founded and designed.')

MAIN = '''<main id="main"><section class="page projectspage" data-projects="1"><header class="pageintro" data-cx-word="BEYOND"><div><span class="eyebrow">Outside my reporting</span><h1>Beyond the newsroom</h1><p>Work outside my journalism that I founded, designed and run.</p></div></header>
<article class="projectcard"><a class="projectshot" href="https://chupichupi.xyz/" rel="noopener" aria-label="Open chupichupi"><img src="../assets/projects/chupichupi.webp" alt="The chupichupi welcome page" width="1266" height="800" loading="lazy" decoding="async"></a>
<div class="projectcopy"><span class="eyebrow">Founder and designer</span><h2>chupichupi</h2>
<p>An anonymous chat site. Share one personal link, and each person who writes to you gets a separate, anonymous two-way chat, with games, songs and voice calls inside it.</p>
<ul class="projectfacts"><li><span>Role</span><strong>Founder and designer</strong></li><li><span>Launched</span><strong>December 2026</strong></li><li><span>Price</span><strong>Free, no sign-up</strong></li></ul>
<a class="projectlink" href="https://chupichupi.xyz/" rel="noopener">Visit chupichupi.xyz ↗</a></div></article></section></main>'''

CSS = '''<style data-projects-style>
.projectcard{display:grid;grid-template-columns:minmax(0,1.15fr) minmax(0,1fr);gap:28px;align-items:center;margin:8px 0 10px;padding:22px;border-radius:24px;background:var(--cx-card,#eee7da);border:1px solid var(--cx-line,#c9bba3)}
.projectshot{display:block;overflow:hidden;border-radius:16px;box-shadow:0 14px 30px rgb(11 47 43 / 18%);transition:transform .3s}
.projectshot:hover{transform:translateY(-3px)}
.projectshot img{display:block;width:100%;height:auto}
.projectcopy h2{margin:6px 0 10px;font:800 clamp(26px,3vw,34px)/1.05 var(--cx-sans);color:var(--cx-ink,#0b2f2b)}
.projectcopy p{margin:0 0 16px;font:400 16.5px/1.6 var(--cx-serif);color:var(--cx-ink,#0b2f2b)}
.projectfacts{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin:0 0 18px;padding:0;list-style:none}
.projectfacts li{display:grid;gap:4px;padding:10px 12px;border-radius:14px;background:var(--cx-cream,#ddd3c1)}
.projectfacts span{font:700 10.5px/1 var(--cx-sans);letter-spacing:.1em;text-transform:uppercase;color:var(--cx-soft,#55706c)}
.projectfacts strong{font:800 13.5px/1.25 var(--cx-sans);color:var(--cx-ink,#0b2f2b)}
.projectlink{display:inline-flex;align-items:center;min-height:42px;padding:0 18px;border-radius:999px;background:var(--cx-coral,#c27a62);color:#fff!important;text-decoration:none!important;font:800 14px/1 var(--cx-sans)}
.projectnote a,.projectline a{font-weight:800}
.projectline{margin:18px 0 0;padding:14px 18px;border-radius:16px;background:var(--cx-card,#eee7da);border:1px solid var(--cx-line,#c9bba3);font:500 15px/1.5 var(--cx-sans);color:var(--cx-ink,#0b2f2b)}
@media(max-width:760px){.projectcard{grid-template-columns:1fr;gap:18px;padding:14px;border-radius:20px}.projectfacts{grid-template-columns:1fr 1fr}.projectfacts li:last-child{grid-column:1/-1}.projectcopy p{font-size:16px}}
</style>'''

ABOUT_NOTE = ('<aside class="membership projectnote" aria-label="Beyond the newsroom"><span class="eyebrow">Beyond the newsroom</span>'
              '<div><strong>Founder and designer of chupichupi</strong><p>An anonymous chat site launched in December 2026. '
              '<a href="../beyond-the-newsroom/">See it in Beyond the newsroom →</a></p></div></aside>')
CONTACT_LINE = ('<p class="projectline">Writing about chupichupi, the anonymous chat site I founded and designed? '
                'Use the same email. <a href="../beyond-the-newsroom/">See Beyond the newsroom →</a></p>')


def esc(s: str) -> str:
    return s.replace('&', '&amp;').replace('"', '&quot;').replace('<', '&lt;').replace('>', '&gt;')


def build_page() -> bool:
    src = DIST / 'contact' / 'index.html'
    if not src.is_file():
        return False
    s = src.read_text(encoding='utf-8')
    s = re.sub(r'<title>.*?</title>', f'<title>{esc(TITLE)}</title>', s, count=1, flags=re.S)
    s = re.sub(r'(<meta (?:name|property)="(?:description|og:description|twitter:description)" content=")[^"]*"',
               lambda m: m.group(1) + esc(DESC) + '"', s)
    s = re.sub(r'(<meta (?:property|name)="(?:og:title|twitter:title)" content=")[^"]*"',
               lambda m: m.group(1) + esc(TITLE) + '"', s)
    s = s.replace(f'{SITE}/contact/', f'{SITE}/beyond-the-newsroom/')
    ld = {'@context': 'https://schema.org', '@type': 'CollectionPage', '@id': f'{SITE}/beyond-the-newsroom/#webpage',
          'url': f'{SITE}/beyond-the-newsroom/', 'name': TITLE, 'description': DESC,
          'isPartOf': {'@type': 'WebSite', '@id': f'{SITE}/#website', 'url': f'{SITE}/'},
          'hasPart': {'@type': 'WebSite', 'name': 'chupichupi', 'url': 'https://chupichupi.xyz/',
                      'creator': {'@type': 'Person', 'name': 'Arafat Rahaman', 'url': f'{SITE}/about/'}}}
    s = re.sub(r'<script type="application/ld\+json">.*?</script>',
               '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>', s, count=1, flags=re.S)
    s = s.replace('data-section="contact"', 'data-section="beyond"').replace('data-page="contact-index-html"', 'data-page="beyond-the-newsroom-index-html"')
    s = re.sub(r'\saria-current="page"', '', s)
    s = re.sub(r'<main id="main">.*?</main>', lambda m: MAIN, s, count=1, flags=re.S)
    s = re.sub(r'<style data-projects-style>.*?</style>', '', s, flags=re.S)
    s = re.sub(r'<p class="projectline">.*?</p>', '', s, flags=re.S)
    s = s.replace('</head>', CSS + '</head>', 1)
    out = DIST / 'beyond-the-newsroom'
    out.mkdir(exist_ok=True)
    (out / 'index.html').write_text(s, encoding='utf-8')
    img = ROOT / 'site' / 'assets' / 'projects' / 'chupichupi.webp'
    if img.is_file():
        (DIST / 'assets' / 'projects').mkdir(parents=True, exist_ok=True)
        shutil.copy2(img, DIST / 'assets' / 'projects' / 'chupichupi.webp')
    return True


def add_links(path: Path) -> bool:
    s = path.read_text(encoding='utf-8')
    if 'data-projects-links' in s:
        return False
    root = '../' * (len(path.relative_to(DIST).parts) - 1)
    new = s
    # menu bar (desktop links and phone panel), after Case studies
    new = re.sub(r'(<a href="[^"]*case-studies/">Case studies</a>)(?=(?:(?!</nav>).)*</nav>)',
                 lambda m: m.group(1) + f'<a href="{root}beyond-the-newsroom/">Beyond the newsroom</a>', new, flags=re.S)
    # footer: phone name band and computer footer
    new = new.replace('<a href="/about/">About</a><a href="/contact/">Contact</a></nav>',
                      '<a href="/about/">About</a><a href="/contact/">Contact</a><a class="nb-beyond" href="/beyond-the-newsroom/">Beyond the newsroom</a></nav>', 1)
    new = new.replace('<a href="/contact/">Contact</a><a href="/all-work/">Complete index</a>',
                      '<a href="/contact/">Contact</a><a href="/beyond-the-newsroom/">Beyond the newsroom</a><a href="/all-work/">Complete index</a>', 1)
    if new == s:
        return False
    new = new.replace('<body ', '<body data-projects-links="1" ', 1)
    path.write_text(new, encoding='utf-8')
    return True


def add_section_bits() -> None:
    about = DIST / 'about' / 'index.html'
    if about.is_file():
        s = about.read_text(encoding='utf-8')
        if 'projectnote' not in s and '<aside class="membership"' in s:
            s = s.replace('<aside class="membership"', ABOUT_NOTE + '<aside class="membership"', 1)
            s = s.replace('</head>', CSS + '</head>', 1)
            about.write_text(s, encoding='utf-8')
    contact = DIST / 'contact' / 'index.html'
    if contact.is_file():
        s = contact.read_text(encoding='utf-8')
        if 'projectline' not in s and '<section class="cx-cta"' in s:
            s = s.replace('<section class="cx-cta"', CONTACT_LINE + '<section class="cx-cta"', 1)
            s = s.replace('</head>', CSS + '</head>', 1)
            contact.write_text(s, encoding='utf-8')


def add_to_sitemap() -> None:
    sm = DIST / 'sitemap.xml'
    if not sm.is_file():
        return
    s = sm.read_text(encoding='utf-8')
    loc = f'<loc>{SITE}/beyond-the-newsroom/</loc>'
    if loc in s:
        return
    s = s.replace(f'<url><loc>{SITE}/contact/</loc></url>',
                  f'<url><loc>{SITE}/contact/</loc></url><url>{loc}</url>', 1)
    sm.write_text(s, encoding='utf-8')


def main() -> None:
    if not DIST.is_dir():
        raise FileNotFoundError('dist does not exist; run the build first')
    made = build_page()
    pages = [p for p in DIST.rglob('*.html')
             if p != DIST / 'index.html' and p.name != '404.html' and 'admin' not in p.relative_to(DIST).parts]
    linked = sum(add_links(p) for p in pages)
    add_section_bits()
    add_to_sitemap()
    print(f'Beyond the newsroom page {"added" if made else "skipped"}; links added to {linked} pages')


if __name__ == '__main__':
    main()
