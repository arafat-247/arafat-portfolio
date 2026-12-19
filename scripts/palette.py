"""Colour tone for the colourful portfolio style.

The style scripts write their CSS with the original bright colours; apply_tone()
swaps them for the chosen tone so both the homepage and the inner pages match.
"""
from __future__ import annotations

TONE = 'soft'  # 'soft' = bottle green with muted accents; 'darker', 'deep', or 'bright' (original)

DEEP = {
    # brand colours
    '#0c5a52': '#073e39',  # teal
    '#08443e': '#042b27',  # dark teal
    '#ff7a59': '#e4572e',  # coral
    '#ffd34d': '#eeaa1a',  # yellow
    '#e0a92a': '#c98b12',  # dark yellow
    '#9fe0cf': '#57b49b',  # mint
    # page background, card and line colours
    '#fbf5ec': '#e6d8c2',  # cream page background
    '#ffffff': '#fcf8f1',  # card surface
    '#e6ddd0': '#d3c3aa',  # card border
    # light tints
    '#eef6f4': '#d8e8e3', '#e6f4f1': '#d3e6e0', '#eafaf5': '#d1ebe3', '#e3f3ef': '#d1e7e0',
    '#f6faf9': '#e9f0ed', '#e7f1ee': '#d2e3de', '#eef2f0': '#dde6e2', '#e6eeec': '#d6e2de',
    '#d4ebe6': '#bfdcd4', '#e3eeeb': '#d2e1dc', '#ffe6de': '#f8cdbd', '#fff8df': '#f6e2a8',
    # colours written as rgb()
    'rgb(12 90 82': 'rgb(7 62 57',
}


DARKER = dict(DEEP)
DARKER.update({
    '#0c5a52': '#05322e',  # teal
    '#08443e': '#021d1a',  # dark teal
    '#ff7a59': '#d9471f',  # coral
    '#ffd34d': '#e39b0b',  # yellow
    '#e0a92a': '#b8790a',  # dark yellow
    '#9fe0cf': '#3d9b83',  # mint
    '#fbf5ec': '#d9c6a8',  # page sheet (sand)
    '#ffffff': '#f8f2e8',  # card surface
    '#e6ddd0': '#c2ae8e',  # card border
    'rgb(12 90 82': 'rgb(5 50 46',
})

# Inner pages: a dark page with the content on a sand sheet, like the homepage's dark frame.
DARKER_INNER_CSS = """
html body.cx{background:#04201d!important}
html body.cx main#main{margin:14px auto 34px!important;padding:6px clamp(12px,2.4vw,28px) 44px!important;border-radius:30px!important;background:#d9c6a8!important;box-shadow:0 24px 60px rgb(0 0 0 / 35%)!important;max-width:1220px!important}
@media(max-width:800px){html body.cx main#main{margin:10px 8px 26px!important;width:auto!important;border-radius:24px!important}}
"""


SOFT = dict(DARKER)
SOFT.update({
    '#0c5a52': '#173e38',  # bottle green
    '#08443e': '#0f2c28',  # dark bottle green
    '#ff7a59': '#c27a62',  # muted terracotta
    '#ffd34d': '#d3b273',  # soft wheat
    '#e0a92a': '#a98c55',  # dark wheat
    '#9fe0cf': '#86ab9c',  # sage
    '#fbf5ec': '#ddd3c1',  # page sheet (soft sand)
    '#ffffff': '#eee7da',  # card surface (warm ivory, not bright white)
    '#e6ddd0': '#c9bba3',  # card border
    '#ffe6de': '#ead2c6', '#fff8df': '#ece0c2',
    '#d4502f': '#a9654e', '#b8401f': '#94553f', '#e4572e': '#c27a62', '#d9471f': '#c27a62', '#e39b0b': '#d3b273', '#eeaa1a': '#d3b273',
    'rgb(12 90 82': 'rgb(23 62 56',
})

SOFT_INNER_CSS = DARKER_INNER_CSS.replace('#04201d', '#122f2a').replace('#d9c6a8', '#ddd3c1').replace('rgb(0 0 0 / 35%)', 'rgb(0 0 0 / 22%)')


def apply_tone(css: str) -> str:
    mapping = {'deep': DEEP, 'darker': DARKER, 'soft': SOFT}.get(TONE)
    if not mapping:
        return css
    for old, new in mapping.items():
        css = css.replace(old, new).replace(old.upper(), new)
    if TONE == 'soft':
        import re
        css = re.sub(r'#fff(?![0-9a-fA-F])', '#eee7da', css, flags=re.I)
        css = re.sub(r'(?<=[:\s])white(?=[;}!\s])', '#eee7da', css)
    return css


def inner_extra_css() -> str:
    return {'darker': DARKER_INNER_CSS, 'soft': SOFT_INNER_CSS}.get(TONE, '')
