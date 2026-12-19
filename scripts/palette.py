"""Colour tone for the colourful portfolio style.

The style scripts write their CSS with the original bright colours; apply_tone()
swaps them for the chosen tone so both the homepage and the inner pages match.
"""
from __future__ import annotations

TONE = 'deep'  # 'bright' keeps the original, lighter colours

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


def apply_tone(css: str) -> str:
    if TONE != 'deep':
        return css
    for old, new in DEEP.items():
        css = css.replace(old, new).replace(old.upper(), new)
    return css
