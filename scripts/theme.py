"""Restrained editorial themes for the portfolio style.

The colourful style scripts write their CSS with the original bright colours.
apply_theme() rewrites each declaration by what the colour is doing there
(a background, a text colour, a border or a shadow), so one source of CSS can
become a calm dark or light theme with a single muted accent.
"""
from __future__ import annotations

import re

THEME = 'dark'  # 'dark', 'light', or '' to keep the colourful palette

TEAL, TEAL2, CORAL, YELLOW, MINT = 'var(--cx-teal)', 'var(--cx-teal2)', 'var(--cx-coral)', 'var(--cx-yellow)', 'var(--cx-mint)'
INK, SOFT, CREAM = 'var(--cx-ink)', 'var(--cx-soft)', 'var(--cx-cream)'
H_TEAL, H_TEAL2, H_CORAL, H_YELLOW, H_MINT = 'var(--teal)', 'var(--teal2)', 'var(--coral)', 'var(--yellow)', 'var(--mint)'
H_INK, H_SOFT, H_WHITE = 'var(--ink)', 'var(--soft)', 'var(--white)'

ACCENT = '#b5543d'  # muted brick red, the one accent in both themes

PALETTES = {
    'dark': dict(page='#121417', hero='#1a1d21', card='#1b1e22', card2='#24282d', foot='#0c0d0f', line='#2d3136',
                 text='#ece8e0', body='#cfcac1', soft='#9da2a7', accent=ACCENT, accent_text='#d98a72', on_accent='#fbf4ec',
                 shadow='rgb(0 0 0', glass='rgb(255 255 255'),
    'light': dict(page='#f4f0e8', hero='#ebe5da', card='#fbf8f2', card2='#ece6db', foot='#1d1e20', line='#ddd5c6',
                  text='#1d1e20', body='#33342f', soft='#6c6a63', accent=ACCENT, accent_text='#9c4330', on_accent='#fbf4ec',
                  shadow='rgb(60 45 25', glass='rgb(29 30 32'),
}


def _maps(p):
    bg = {TEAL: p['hero'], H_TEAL: p['page'], '#0c5a52': p['page'], TEAL2: p['foot'], H_TEAL2: p['card2'], '#08443e': p['card2'],
          CORAL: p['accent'], H_CORAL: p['accent'], '#ff7a59': p['accent'],
          YELLOW: p['card2'], H_YELLOW: p['card2'], '#ffd34d': p['card2'], MINT: p['card2'], H_MINT: p['card2'], '#9fe0cf': p['card2'],
          '#e0a92a': p['card2'], CREAM: p['page'], '#fbf5ec': p['page'], '#ffffff': p['card'], '#fff': p['card'], H_WHITE: p['card'],
          INK: p['accent'], H_INK: p['accent'], '#0b2f2b': p['accent'],
          '#eef6f4': p['card2'], '#ffe6de': p['card2'], '#e7f1ee': p['card2'], '#f6faf9': p['card2'], '#eafaf5': p['card2'],
          '#fff8df': p['card2'], '#e6f4f1': p['card2'], '#eef2f0': p['card2']}
    fg = {TEAL: p['accent_text'], H_TEAL: p['accent_text'], '#0c5a52': p['accent_text'], CORAL: p['accent_text'], H_CORAL: p['accent_text'],
          YELLOW: p['accent_text'], H_YELLOW: p['accent_text'], '#ffd34d': p['accent_text'], '#ff7a59': p['accent_text'],
          '#fff': p['text'], '#ffffff': p['text'], H_WHITE: p['text'], INK: p['text'], H_INK: p['text'], '#0b2f2b': p['text'],
          SOFT: p['soft'], H_SOFT: p['soft'], '#3a2a00': p['text'], '#b8401f': p['accent_text'], '#c4472a': p['accent_text'],
          '#d4502f': p['accent_text'], '#304a46': p['body'], '#1d2f2c': p['body'], '#3f5a56': p['body'], '#4a1f12': p['soft'],
          '#d4ebe6': p['soft'], '#cfe7e2': p['soft'], '#e3f3ef': p['soft'], '#e6f4f1': p['soft'], '#e7f4f1': p['soft'],
          '#5d7773': p['soft'], '#6b8581': p['soft'], '#55706c': p['soft'], MINT: p['accent_text'], H_MINT: p['accent_text']}
    line = {TEAL: p['accent'], CORAL: p['accent'], H_CORAL: p['accent'], '#fff': p['line'], '#ffffff': p['line'], INK: p['text'],
            H_INK: p['text'], '#e6eeec': p['line'], '#eef2f0': p['line'], '#e3eeeb': p['line'], '#e6ddd0': p['line'], H_TEAL: p['line']}
    return bg, fg, line


def _swap(value: str, table: dict) -> str:
    for old in sorted(table, key=len, reverse=True):
        value = re.sub(re.escape(old) + r'(?![0-9a-fA-F\w-])', table[old], value)
    return value


def apply_theme(css: str) -> str:
    p = PALETTES.get(THEME)
    if not p:
        return css
    bg, fg, line = _maps(p)

    def decl(m):
        prop, value = m.group(1), m.group(2)
        name = prop.strip().lower()
        if name.startswith('--'):
            return m.group(0)
        if 'shadow' in name:
            value = re.sub(r'rgb\((?:12 90 82|11 47 43|8 40 36|0 0 0)', p['shadow'], value)
        elif name.startswith('background'):
            value = _swap(value, bg)
        elif name == 'color' or name == 'fill':
            value = _swap(value, fg)
        elif name.startswith('border') or 'stroke' in name or name.startswith('outline'):
            value = _swap(value, line)
        value = value.replace('rgb(255 255 255', p['glass']).replace('rgb(12 90 82', p['shadow'])
        return f'{prop}:{value}'

    return re.sub(r'([\w-]+)\s*:\s*([^;{}]+)', decl, css)


def _p():
    return PALETTES[THEME]


def inner_extra() -> str:
    """Calm finishing rules for inner pages, written after the mapped style."""
    if THEME not in PALETTES:
        return ''
    p = _p()
    return f"""
html:has(body.cx),html body.cx{{background:{p['page']}!important}}
html body.cx .pageintro,html body.cx .featurehero,html body.cx .photohero,html body.cx .collectionintro,html body.cx .storyhead.storyhero,html body.cx .casepanel,html body.cx .research-compact,html body.cx .publication-strip{{border:1px solid {p['line']}!important;box-shadow:none!important}}
html body.cx .pageintro::after,html body.cx .featurehero::after,html body.cx .photohero::after,html body.cx .collectionintro::after,html body.cx .cx-cta::after{{display:none!important}}
html body.cx [data-cx-word]::before{{-webkit-text-stroke-color:{p['glass']} / 8%)!important}}
html body.cx .featurecard,html body.cx .workitem,html body.cx .casecard,html body.cx .collectioncard,html body.cx .aboutlead,html body.cx .coverage,html body.cx .career-timeline,html body.cx .education-compact,html body.cx .recognition,html body.cx .membership,html body.cx .featuretools,html body.cx .tools,html body.cx .contactgrid>*,html body.cx .photogrid figure,html body.cx .caseblock,html body.cx .caseoriginal,html body.cx .portfolio-related,html body.cx .viewcontrols,html body.cx .savedcopy{{border:1px solid {p['line']}!important;box-shadow:none!important}}
html body.cx .archive-total,html body.cx .photoindex,html body.cx .featurecount,html body.cx .aboutfacts>div{{border:1px solid {p['line']}!important;transform:none!important}}
html body.cx .archive-total strong,html body.cx .photoindex strong,html body.cx .featurecount strong,html body.cx .aboutfacts strong{{color:{p['accent_text']}!important}}
html body.cx .eyebrow,html body.cx .casekicker,html body.cx .storykicker>*,html body.cx .timeline-year,html body.cx .awardyear,html body.cx .photonumber{{background:transparent!important;color:{p['accent_text']}!important;border:1px solid {p['accent_text']}!important;transform:none!important}}
html body.cx .cx-cta{{background:{p['card']}!important;border:1px solid {p['line']}!important;color:{p['text']}!important}}
html body.cx .cx-cta h2{{color:{p['text']}!important}}html body.cx .cx-cta p{{color:{p['soft']}!important}}
html body.cx .cx-cta a{{background:{p['accent']}!important;color:{p['on_accent']}!important;border:0!important}}
html body.cx .cx-cta a+a{{background:transparent!important;color:{p['text']}!important;border:1.5px solid {p['line']}!important}}
html body.cx .contactgrid>*::before{{background:transparent!important;color:{p['accent_text']}!important;border:1.5px solid {p['accent_text']}!important}}
html body.cx .featuretools button,html body.cx .tools button,html body.cx .loadmore,html body.cx button[data-load-more],html body.cx .workitem .read,html body.cx .casecard .textlink,html body.cx .collectioncard small,html body.cx .bodycopy>p:first-child::first-letter{{color:{p['on_accent']}!important}}
html body.cx .cx-menu>summary{{background:{p['card2']}!important;color:{p['text']}!important}}
html body.cx .cx-links a:hover,html body.cx .cx-links a[aria-current="page"]{{background:{p['card2']}!important;color:{p['text']}!important}}
html body.cx .cx-bar{{border-bottom:1px solid {p['line']}!important;box-shadow:none!important}}
html body.cx .bodycopy{{color:{p['body']}!important}}
html body.cx .sitefooter{{border-top:1px solid {p['line']}!important}}
html body.cx .aboutfacts>div,html body.cx .aboutfacts>div:nth-child(2),html body.cx .aboutfacts>div:nth-child(3){{background:{p['card']}!important;color:{p['text']}!important}}
html body.cx .aboutfacts>div *{{color:inherit}}html body.cx .aboutfacts>div strong{{color:{p['accent_text']}!important}}
html body.cx .membership strong,html body.cx .membership h3,html body.cx .membership a{{color:{p['text']}!important;opacity:1!important}}
html body.cx .membership p,html body.cx .membership span:not(.eyebrow){{color:{p['soft']}!important;opacity:1!important}}
html body.cx .membership{{opacity:1!important;filter:none!important}}
html body.cx .savedcopy strong,html body.cx .savedcopy b{{color:{p['text']}!important}}
html body.cx .savedcopy{{border-left:4px solid {p['accent']}!important}}
"""


def home_extra() -> str:
    """Calm finishing rules for the homepage (all widths)."""
    if THEME not in PALETTES:
        return ''
    p = _p()
    return f"""
body.home{{background:{p['page']}!important}}
body.home .portalhome-mobile,body.home .portalhome-mobile>.cc{{background:{p['page']}!important}}
.cc .cc-bar{{background:{p['page']}!important;border-bottom:1px solid {p['line']}}}
.cc .cc-outline{{-webkit-text-stroke-color:{p['glass']} / 10%)!important}}
.cc .cc-pic img{{border-color:{p['line']}!important;border-width:3px!important}}
.cc .cc-st{{background:{p['card']}!important;color:{p['text']}!important;border:1px solid {p['line']};box-shadow:none!important}}
.cc .cc-ticker{{transform:none!important;margin-inline:0!important;background:transparent!important;color:{p['soft']}!important;border-top:1px solid {p['line']};border-bottom:1px solid {p['line']};box-shadow:none!important}}
.cc .cc-ticker span:after{{color:{p['accent']}!important}}
.cc .cc-card,.cc .cc-story,.cc .cc-lens figure,.cc .cc-stats li,.cc .cc-tiles a,.cc .cc-projects a{{border:1px solid {p['line']}!important;box-shadow:none!important}}
.cc .cc-stats li,.cc .cc-tiles a{{background:{p['card']}!important;color:{p['text']}!important}}
.cc .cc-stats b,.cc .cc-tiles b{{color:{p['accent_text']}!important}}
.cc .cc-tiles i{{color:{p['soft']}!important}}
.cc .cc-stats li:hover,.cc .cc-tiles a:hover{{transform:translateY(-3px)!important}}
.cc .cc-band{{background:{p['card']}!important;border:1px solid {p['line']}}}
.cc .cc-band .cc-head h2{{color:{p['text']}!important}}
.cc .cc-projects a{{background:{p['card2']}!important}}
.cc .cc-projects strong{{color:{p['text']}!important}}.cc .cc-projects small{{color:{p['soft']}!important}}
.cc .cc-projects b{{color:{p['on_accent']}!important}}
.cc .cc-year,.cc .cc-kick,.cc .cc-story-media i{{background:transparent!important;color:{p['accent_text']}!important;border:1px solid {p['accent_text']};transform:none!important}}
.cc .cc-story-media i{{background:{p['card']}!important}}
.cc .cc-tag{{background:transparent!important;color:{p['accent_text']}!important;border:1px solid {p['accent_text']}}}
.cc .cc-story-copy small,.cc .cc-pills li{{background:{p['card2']}!important;color:{p['soft']}!important}}
.cc .cc-lens figure,.cc .cc-lens figure:nth-child(odd),.cc .cc-lens figure:nth-child(even){{background:{p['card']}!important;transform:none!important;border-radius:14px!important}}
.cc .cc-lens figcaption{{color:{p['soft']}!important}}
.cc .cc-head a{{color:{p['accent_text']}!important}}
.cc .cc-contact{{background:{p['card']}!important;color:{p['text']}!important;border:1px solid {p['line']}}}
.cc .cc-contact h2{{color:{p['text']}!important}}.cc .cc-contact p{{color:{p['soft']}!important}}
.cc .cc-st-contact{{display:none!important}}
.cc .cc-btn-dark,.cc .cc-btn-white{{background:{p['accent']}!important;color:{p['on_accent']}!important;border:0!important}}
.cc .cc-btn-line,.cc .cc-btn-darkline{{background:transparent!important;color:{p['text']}!important;border:1.5px solid {p['line']}!important}}
.cc .cc-menu>summary{{background:{p['card2']}!important;color:{p['text']}!important}}
.cc .cc-menu-panel{{background:{p['card']}!important;border:1px solid {p['line']}}}
.cc .cc-menu-panel a{{color:{p['text']}!important}}
.cc .cc-links a{{color:{p['soft']}!important}}
.cc .cc-links a:hover,.cc .cc-links a[href="contact/"]{{background:{p['card2']}!important;color:{p['text']}!important}}
.cc .cc-noimg{{color:{p['text']}!important}}
.cc .cc-hero h1,.cc .cc-head h2{{color:{p['text']}!important}}
.cc .cc-sub{{color:{p['soft']}!important}}
body.home .sitefooter{{background:{p['foot']}!important;border-top:1px solid {p['line']}}}
"""
