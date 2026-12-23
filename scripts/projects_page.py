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
DESC = ('Work by Arafat Rahaman beyond the newsroom: chupichupi, '
        'an anonymous chat site they founded and designed, and their academic research.')

MAIN = '''<main id="main"><section class="page projectspage" data-projects="1"><header class="pageintro" data-cx-word="BEYOND"><div><span class="eyebrow">Outside my reporting</span><h1>Beyond the newsroom</h1><p>Work outside my journalism: a chat site I founded and designed, and my academic research.</p></div></header>
<article class="projectcard"><a class="projectshot" href="https://chupichupi.xyz/" rel="noopener" aria-label="Open chupichupi"><img src="../assets/projects/chupichupi.webp" alt="The chupichupi welcome page" width="1266" height="800" loading="lazy" decoding="async"></a>
<div class="projectcopy"><span class="eyebrow">Founder and designer</span><h2>chupichupi</h2>
<p class="projecttag" lang="bn">চুপিচুপি বলো, কেউ জেনে যাবে!</p>
<p>A free place to say things without a name, in Bangla, English or Banglish. I came up with it, named it and designed it, and it went live on 17 December 2026.</p>
<ul class="projectfacts"><li><span>Role</span><strong>Founder and designer</strong></li><li><span>Launched</span><strong>17 Dec 2026</strong></li><li><span>Price</span><strong>Free, no ads</strong></li></ul>
<a class="projectlink" href="https://chupichupi.xyz/" rel="noopener">Visit chupichupi.xyz ↗</a></div></article>
<div class="projectpair">
<section class="projectsec" aria-labelledby="pj-what"><h2 id="pj-what">What it does</h2><p>You share one personal link, on Facebook, WhatsApp or anywhere. Anyone who opens it can write to you without a name, and each person gets their own two-way chat, so you can talk back and forth rather than only receive messages.</p><p>There is no sign-up, no phone number and no name to give. Pop-ups say only that someone wrote, never what they wrote.</p></section>
<section class="projectsec" aria-labelledby="pj-role"><h2 id="pj-role">My role</h2><ul class="projectrole"><li>Came up with the idea of a personal link that opens a separate anonymous chat for each person.</li><li>Named it চুপিচুপি and designed the site, from the welcome page to the chat.</li><li>Launched it on 17 December 2026 and kept adding to it, with new features almost every day since.</li></ul></section>
</div>
<section class="projectsec" aria-labelledby="pj-feat"><h2 id="pj-feat">Inside chupichupi</h2><ul class="projectfeatures">
<li><b>Meet someone new</b><span>One-to-one random chats for people 18 and older, matched by shared interests. The other person shows up as a bird, like Doel or Shalik.</span></li>
<li><b>Anonymous groups</b><span>One invite link for friends or colleagues. Everyone gets an animal name, and nobody sees who anyone is.</span></li>
<li><b>Listen together</b><span>Paste a YouTube link in a chat, and once the other person says yes, the song plays for both of you.</span></li>
<li><b>Play</b><span>Small games inside a chat, such as Same Vibe, Two Truths, One Lie and Kata-kuti.</span></li>
<li><b>Voice calls</b><span>In private chats after a three-day streak, when both people allow them.</span></li>
<li><b>A pet owl</b><span>Every link gets an owl egg that hatches and grows as you chat.</span></li>
</ul></section>
<section class="projectsec projectlook" aria-labelledby="pj-look"><h2 id="pj-look">A look inside</h2><div class="projectshots">
<figure><img src="../assets/projects/chupichupi-phone-welcome.webp" alt="chupichupi welcome page on a phone" width="405" height="717" loading="lazy" decoding="async"><figcaption>The welcome page on a phone</figcaption></figure>
<figure><img src="../assets/projects/chupichupi-phone-about.webp" alt="chupichupi About page on a phone" width="405" height="717" loading="lazy" decoding="async"><figcaption>The About page: what it offers and who it is for</figcaption></figure>
<div class="projectvisit"><p>chupichupi works in any phone browser. There is no app to install.</p><a class="projectlink" href="https://chupichupi.xyz/" rel="noopener">Visit chupichupi.xyz ↗</a></div>
</div></section><!--research--></section></main>'''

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
.projecttag{margin:0 0 10px!important;font:700 19px/1.35 var(--cx-sans)!important;color:var(--cx-coral-ink,#8e4a35)!important}
.projectpair{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin:16px 0}
.projectsec{margin:16px 0;padding:22px 24px;border-radius:22px;background:var(--cx-card,#eee7da);border:1px solid var(--cx-line,#c9bba3)}
.projectpair .projectsec{margin:0}
.projectsec h2{margin:0 0 12px;font:800 21px/1.15 var(--cx-sans);color:var(--cx-ink,#0b2f2b)}
.projectsec p{margin:0 0 10px;font:400 16px/1.6 var(--cx-serif);color:var(--cx-ink,#0b2f2b)}
.projectsec p:last-child{margin-bottom:0}
.projectrole{margin:0;padding:0;list-style:none;display:grid;gap:10px}
.projectrole li{position:relative;padding-left:22px;font:400 16px/1.55 var(--cx-serif);color:var(--cx-ink,#0b2f2b)}
.projectrole li::before{content:"";position:absolute;left:2px;top:.55em;width:9px;height:9px;border-radius:50%;background:var(--cx-coral,#c27a62)}
.projectfeatures{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin:0;padding:0;list-style:none}
.projectfeatures li{display:grid;gap:6px;align-content:start;padding:14px 16px;border-radius:16px;background:var(--cx-cream,#ddd3c1)}
.projectfeatures b{font:800 15.5px/1.2 var(--cx-sans);color:var(--cx-ink,#0b2f2b)}
.projectfeatures span{font:400 14.5px/1.5 var(--cx-sans);color:var(--cx-soft,#3f5b57)}
.projectshots{display:grid;grid-template-columns:minmax(0,200px) minmax(0,200px) minmax(0,1fr);gap:18px;align-items:start}
.projectshots figure{margin:0}
.projectshots img{display:block;width:100%;height:auto;border-radius:18px;border:1px solid var(--cx-line,#c9bba3);box-shadow:0 10px 24px rgb(11 47 43 / 14%)}
.projectshots figcaption{margin-top:8px;font:500 13px/1.4 var(--cx-sans);color:var(--cx-soft,#55706c)}
.projectvisit{align-self:center;display:grid;gap:14px;justify-items:start;padding:22px;border-radius:18px;background:var(--cx-cream,#ddd3c1)}
.projectvisit p{margin:0;font:400 16px/1.55 var(--cx-serif)}
.projectresearch .eyebrow{display:inline-block;margin-bottom:8px}
.researchlist{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:14px 0 0;padding:0;list-style:none}
.researchlist li{display:grid;gap:5px;align-content:start;padding:14px 16px;border-radius:16px;background:var(--cx-cream,#ddd3c1)}
.researchlist a{font:800 15.5px/1.3 var(--cx-sans);color:var(--cx-ink,#0b2f2b);text-decoration:none}
.researchlist a:hover{text-decoration:underline}
.researchlist a.doilink{font:700 12.5px/1.3 var(--cx-sans);color:var(--cx-coral-ink,#8e4a35);text-decoration:underline;text-underline-offset:2px;overflow-wrap:anywhere}
.researchlist small{display:block;padding:2px 0}
.researchlist span{font:500 13.5px/1.45 var(--cx-sans);color:var(--cx-soft,#3f5b57)}
.researchlist small{font:600 12px/1.3 var(--cx-sans);color:var(--cx-soft,#55706c);overflow-wrap:anywhere}
@media(max-width:900px){.projectfeatures{grid-template-columns:1fr 1fr}}
@media(max-width:760px){.projectpair{grid-template-columns:1fr;gap:14px;margin:14px 0}.projectsec{margin:14px 0;padding:18px 16px;border-radius:18px}.projectsec h2{font-size:19px}.projectfeatures{grid-template-columns:1fr;gap:8px}.projectfeatures li{padding:12px 14px}.projectshots{grid-template-columns:1fr 1fr;gap:12px}.projectvisit{grid-column:1/-1}.researchlist{grid-template-columns:1fr;gap:8px}.researchlist li{padding:12px 14px}.projecttag{font-size:17px!important}}
@media(max-width:760px){.projectcard{grid-template-columns:1fr;gap:18px;padding:14px;border-radius:20px}.projectfacts{grid-template-columns:1fr 1fr}.projectfacts li:last-child{grid-column:1/-1}.projectcopy p{font-size:16px}}
</style>'''

ABOUT_NOTE = ('<aside class="membership projectnote" aria-label="Beyond the newsroom"><span class="eyebrow">Beyond the newsroom</span>'
              '<div><strong>Founder and designer of chupichupi</strong><p>An anonymous chat site launched in December 2026. '
              '<a href="../beyond-the-newsroom/">See it in Beyond the newsroom →</a></p></div></aside>')
CONTACT_LINE = ('<p class="projectline">Writing about chupichupi, the anonymous chat site I founded and designed? '
                'Use the same email. <a href="../beyond-the-newsroom/">See Beyond the newsroom →</a></p>')


MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October',
          'November', 'December']


def research_html() -> str:
    """The four papers, from content/settings.json, the same data About uses."""
    try:
        papers = json.loads((ROOT / 'content' / 'settings.json').read_text(encoding='utf-8')).get('research') or []
    except (OSError, ValueError):
        return ''
    if not papers:
        return ''
    items = []
    for p in papers:
        url = 'https://doi.org/' + p['doi']
        y, m, d = (int(x) for x in p['date'].split('-'))
        meta = ' · '.join(x for x in (p.get('status', ''), f'{d} {MONTHS[m - 1]} {y}', p.get('venue', '')) if x)
        co = f'<span>With {esc(", ".join(p["coauthors"]))}</span>' if p.get('coauthors') else ''
        items.append(f'<li><a href="{esc(url)}" rel="noopener">{esc(p["title"])}</a><span>{esc(meta)}</span>{co}'
                     f'<small>DOI: <a class="doilink" href="{esc(url)}" rel="noopener">{esc(p["doi"])}</a></small></li>')
    return ('<section class="projectsec projectresearch" id="research" aria-labelledby="pj-research">'
            '<span class="eyebrow">Research</span><h2 id="pj-research">Academic research</h2>'
            f'<p>Papers on Bangladesh\'s secondary schools and on trust in the press, with DOI links.</p>'
            f'<ul class="researchlist">{"".join(items)}</ul></section>')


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
                      'creator': {'@type': 'Person', '@id': f'{SITE}/about/#person', 'name': 'Arafat Rahaman', 'url': f'{SITE}/about/'},
                      'publisher': {'@id': 'https://chupichupi.xyz/#organization'}}}
    s = re.sub(r'<script type="application/ld\+json">.*?</script>',
               '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>', s, count=1, flags=re.S)
    s = s.replace('data-section="contact"', 'data-section="beyond"').replace('data-page="contact-index-html"', 'data-page="beyond-the-newsroom-index-html"')
    s = re.sub(r'\saria-current="page"', '', s)
    main = MAIN.replace('<!--research-->', research_html())
    s = re.sub(r'<main id="main">.*?</main>', lambda m: main, s, count=1, flags=re.S)
    s = re.sub(r'<style data-projects-style>.*?</style>', '', s, flags=re.S)
    s = re.sub(r'<p class="projectline">.*?</p>', '', s, flags=re.S)
    s = s.replace('</head>', CSS + '</head>', 1)
    out = DIST / 'beyond-the-newsroom'
    out.mkdir(exist_ok=True)
    (out / 'index.html').write_text(s, encoding='utf-8')
    (DIST / 'assets' / 'projects').mkdir(parents=True, exist_ok=True)
    for img in (ROOT / 'site' / 'assets' / 'projects').glob('*.webp'):
        shutil.copy2(img, DIST / 'assets' / 'projects' / img.name)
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


ORG_LD = {'@context': 'https://schema.org', '@type': 'Organization', '@id': 'https://chupichupi.xyz/#organization',
          'name': 'chupichupi', 'alternateName': 'চুপিচুপি', 'url': 'https://chupichupi.xyz/',
          'description': 'A free anonymous chat site made in Bangladesh, in Bangla, English or Banglish.',
          'foundingDate': '2026-12-17', 'areaServed': 'Bangladesh',
          'founder': {'@type': 'Person', '@id': f'{SITE}/about/#person', 'name': 'Arafat Rahaman', 'url': f'{SITE}/about/'}}
ORG_TAG = ('<script type="application/ld+json" data-founder-ld="1">'
           + json.dumps(ORG_LD, ensure_ascii=False) + '</script>')


def add_founder_ld(path: Path) -> None:
    """Tell search engines that Arafat Rahaman founded chupichupi. Nothing visible changes."""
    if not path.is_file():
        return
    s = path.read_text(encoding='utf-8')
    s = re.sub(r'<script type="application/ld\+json" data-founder-ld="1">.*?</script>', '', s, flags=re.S)
    path.write_text(s.replace('</head>', ORG_TAG + '</head>', 1), encoding='utf-8')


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


HOME_MENU = True   # Beyond the newsroom in the homepage menu bar

HOME_CSS = ('<style data-home-beyond>'
            '.cc .cc-links a{white-space:nowrap}'
            '@media(min-width:801px) and (max-width:1139px){.cc .cc-links{display:none!important}.cc .cc-menu{display:block!important;position:relative}'
            '.cc .cc-menu>summary{list-style:none;cursor:pointer;display:flex;align-items:center;gap:8px;height:40px;padding:0 16px;border-radius:999px;background:var(--coral);color:var(--ink);font:800 13.5px/1 var(--sans)}'
            '.cc .cc-menu>summary::-webkit-details-marker{display:none}'
            '.cc .cc-menu>summary:before{content:"";width:14px;height:8px;border-top:2px solid currentColor;border-bottom:2px solid currentColor}'
            '.cc .cc-menu[open]>summary{background:#eee7da}'
            '.cc .cc-menu-panel{position:absolute;right:0;top:calc(100% + 10px);display:grid;gap:2px;width:270px;padding:10px;border-radius:22px;background:#eee7da;box-shadow:0 20px 40px rgb(0 0 0 / 30%)}'
            '.cc .cc-menu-panel a{padding:12px 14px;border-radius:14px;font:700 16px/1.1 var(--sans);color:var(--ink)}'
            '.cc .cc-menu-panel a:hover,.cc .cc-menu-panel a:focus-visible{background:#ead2c6}}'
            '@media(min-width:1140px) and (max-width:1300px){.cc .cc-links{gap:2px!important}.cc .cc-links a{padding:9px 8px!important;font-size:12.5px!important}}'
            '</style>')


def add_home() -> None:
    home = DIST / 'index.html'
    if not home.is_file():
        return
    s = home.read_text(encoding='utf-8')
    if 'data-home-beyond' in s:
        return
    new = s
    if HOME_MENU:
        link = '<a href="beyond-the-newsroom/">Beyond the newsroom</a>'
        for cls in ('cc-links', 'cc-menu-panel'):
            new = re.sub(r'(<nav class="' + cls + r'"[^>]*>(?:(?!</nav>).)*?<a href="case-studies/">Case studies</a>)',
                         lambda m: m.group(1) + link, new, count=1, flags=re.S)
    if new != s:
        new = new.replace('</head>', HOME_CSS + '</head>', 1)
        home.write_text(new, encoding='utf-8')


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
    add_home()
    add_founder_ld(DIST / 'about' / 'index.html')
    add_founder_ld(DIST / 'beyond-the-newsroom' / 'index.html')
    add_to_sitemap()
    print(f'Beyond the newsroom page {"added" if made else "skipped"}; links added to {linked} pages')


if __name__ == '__main__':
    main()
