"""Bring every inner page into the bold, colourful portfolio style.

Runs near the end of the deploy (after finish_site.py, before the final
validate.py). It writes one shared stylesheet and one small script into
dist/assets/colourful/ and adds them to every inner page, together with a new
top bar. The page content, links and filters stay as they are; only the look
and the motion change. The homepage (phone and computer) is left alone.
"""
from __future__ import annotations

import re
from pathlib import Path

from palette import apply_tone, inner_extra_css
from theme import THEME, apply_theme, inner_extra

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / 'dist'
ASSET_DIR = DIST / 'assets' / 'colourful'
VERSION = '16'

# The new style is live for phones only for now (the user's choice on 2026-12-19).
# Computer-width screens keep the existing design until it is approved.
PHONE_MAX = 800
# Set to True once the computer version is approved.
ALL_WIDTHS = True

NAV = [
    ('about/', 'About'), ('all-work/', 'Work'), ('reporting/', 'Reporting'), ('opinion/', 'Opinion'),
    ('thoughts/', 'Thoughts'), ('photography/', 'Photos'), ('case-studies/', 'Case studies'),
    ('collections/', 'Topics'), ('contact/', 'Contact'),
]

WORDS = {
    'about': 'ABOUT', 'work': 'ARCHIVE', 'reporting': 'REPORTING', 'opinion': 'OPINION', 'thoughts': 'THOUGHTS',
    'photography': 'PHOTOS', 'contact': 'HELLO', 'topics': 'TOPICS', 'case-studies': 'PROJECTS', 'stories': 'STORY',
}

BODY_RE = re.compile(r'<body class="inner"([^>]*)>', re.I)
HERO_RE = re.compile(r'<header class="(pageintro[^"]*|featurehero|photohero|collectionintro|storyhead storyhero)"', re.I)

CSS = r"""
/* Colourful portfolio skin for inner pages */
:root{--cx-teal:#0c5a52;--cx-teal2:#08443e;--cx-coral:#ff7a59;--cx-yellow:#ffd34d;--cx-mint:#9fe0cf;--cx-ink:#0b2f2b;--cx-soft:#55706c;--cx-cream:#fbf5ec;--cx-card:#ffffff;--cx-line:#e6ddd0;
  --cx-sans:system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;--cx-serif:"Source Serif 4","Libre Baskerville",Georgia,serif}
html body.cx{background:var(--cx-cream)!important;color:var(--cx-ink)!important;font-family:var(--cx-sans)!important}
html body.cx *{box-sizing:border-box}
html body.cx::before,html body.cx::after{display:none!important}

/* old chrome off, new bar on */
html body.cx aside.identity,html body.cx header.desktophead,html body.cx header.mobilehead,html body.cx nav.mobilemenu,html body.cx .menubackdrop{display:none!important}
html body.cx .right{margin:0!important;padding:0!important;width:100%!important;max-width:none!important;min-height:0!important;background:transparent!important;border:0!important;box-shadow:none!important;border-radius:0!important}
html body.cx main#main{display:block!important;width:100%!important;max-width:1180px!important;margin:0 auto!important;padding:0 20px 70px!important;background:transparent!important;border:0!important;box-shadow:none!important}
html body.cx .page{background:transparent!important;border:0!important;box-shadow:none!important;padding:0!important;margin:0!important;max-width:none!important;width:100%!important}

.cx-bar{position:sticky;top:0;z-index:60;display:flex;align-items:center;justify-content:space-between;gap:14px;padding:12px 20px;background:var(--cx-teal);color:#fff;transition:box-shadow .25s,padding .25s}
.cx-bar.cx-scrolled{box-shadow:0 10px 26px rgb(8 40 36 / 28%);padding-block:9px}
.cx-logo{font:900 17px/1 var(--cx-sans);letter-spacing:.06em;color:#fff!important;text-decoration:none!important}
.cx-logo span{color:var(--cx-coral)}
.cx-links{display:none;gap:4px;align-items:center}
.cx-links a{padding:9px 13px;border-radius:999px;color:#e3f3ef!important;text-decoration:none!important;font:700 14px/1 var(--cx-sans);transition:background .2s,color .2s}
.cx-links a:hover,.cx-links a[aria-current="page"]{background:#fff;color:var(--cx-teal)!important}
.cx-menu{position:relative}
.cx-menu>summary{list-style:none;cursor:pointer;display:flex;align-items:center;gap:8px;height:40px;padding:0 16px;border-radius:999px;background:var(--cx-coral);color:var(--cx-ink);font:800 13.5px/1 var(--cx-sans)}
.cx-menu>summary::-webkit-details-marker{display:none}
.cx-menu>summary:before{content:"";width:14px;height:8px;border-top:2px solid currentColor;border-bottom:2px solid currentColor}
.cx-menu[open]>summary{background:#fff}
.cx-menu-panel{position:absolute;right:0;top:calc(100% + 10px);display:grid;gap:2px;width:min(80vw,270px);padding:10px;border-radius:22px;background:#fff;box-shadow:0 20px 40px rgb(0 0 0 / 28%);animation:cx-pop .18s ease-out}
.cx-menu-panel a{padding:12px 14px;border-radius:14px;color:var(--cx-ink)!important;text-decoration:none!important;font:700 16px/1.1 var(--cx-sans)}
.cx-menu-panel a:hover,.cx-menu-panel a[aria-current="page"]{background:#ffe6de}
@keyframes cx-pop{from{opacity:0;transform:translateY(-6px) scale(.98)}to{opacity:1;transform:none}}
.cx-progress{position:fixed;left:0;top:0;z-index:70;height:4px;width:0;background:linear-gradient(90deg,var(--cx-coral),var(--cx-yellow));transition:width .1s linear}
@media(min-width:1000px){.cx-links{display:flex}.cx-menu{display:none}.cx-bar{padding-inline:max(20px,calc((100vw - 1180px)/2 + 20px))}}

/* page hero bands */
html body.cx .pageintro,html body.cx .featurehero,html body.cx .photohero,html body.cx .collectionintro,html body.cx .storyhead.storyhero{
  position:relative!important;overflow:hidden!important;isolation:isolate;display:grid!important;gap:20px!important;align-items:end!important;
  margin:20px 0 26px!important;padding:clamp(28px,5vw,54px) clamp(20px,4vw,48px)!important;border:0!important;border-radius:34px!important;
  background:var(--cx-teal)!important;color:#fff!important;box-shadow:0 18px 40px rgb(12 90 82 / 22%)!important;min-height:0!important;text-align:left!important}
html body.cx [data-cx-word]::before{content:attr(data-cx-word);position:absolute;z-index:-1;left:-6px;top:-8px;font:900 clamp(84px,18vw,200px)/.85 var(--cx-sans);letter-spacing:-.05em;color:transparent;-webkit-text-stroke:1.5px rgb(255 255 255 / 18%);white-space:nowrap;pointer-events:none}
html body.cx .pageintro::after,html body.cx .featurehero::after,html body.cx .photohero::after,html body.cx .collectionintro::after{content:"";position:absolute;z-index:-1;right:-60px;bottom:-80px;width:220px;height:220px;border-radius:50%;background:var(--cx-coral);opacity:.9}
@media(min-width:800px){html body.cx .pageintro,html body.cx .featurehero,html body.cx .photohero{grid-template-columns:1fr auto!important}}
html body.cx .pageintro h1,html body.cx .featurehero h1,html body.cx .photohero h1,html body.cx .collectionintro h1,html body.cx .storyhero h1{margin:10px 0 0!important;color:#fff!important;font:900 clamp(40px,8vw,78px)/.98 var(--cx-sans)!important;letter-spacing:-.04em!important;text-shadow:none!important;max-width:16ch}
html body.cx .storyhero h1{font-size:clamp(34px,6.4vw,62px)!important;max-width:20ch}
html body.cx .pageintro p,html body.cx .featurehero p,html body.cx .photohero p,html body.cx .collectionintro p,html body.cx .storyhero .standfirst{color:#d4ebe6!important;font:400 clamp(16px,2vw,19px)/1.5 var(--cx-sans)!important;max-width:58ch;margin-top:12px!important}
html body.cx .eyebrow,html body.cx .casekicker{display:inline-block!important;padding:7px 12px!important;border-radius:999px!important;background:var(--cx-yellow)!important;color:#3a2a00!important;font:800 11.5px/1 var(--cx-sans)!important;letter-spacing:.06em!important;text-transform:uppercase!important;transform:rotate(-3deg);border:0!important}
html body.cx .collectionintro>a,html body.cx .featurelinks a{display:inline-flex!important;margin:14px 8px 0 0!important;padding:10px 15px!important;border-radius:999px!important;background:#fff!important;color:var(--cx-teal)!important;font:800 13.5px/1 var(--cx-sans)!important;text-decoration:none!important;transition:transform .2s}
html body.cx .collectionintro>a:hover,html body.cx .featurelinks a:hover{transform:translateY(-2px)}

/* number tiles */
html body.cx .archive-total,html body.cx .photoindex,html body.cx .featurecount,html body.cx .archive-totals button{display:grid!important;gap:6px!important;align-content:end!important;min-width:150px!important;padding:16px 18px!important;border:0!important;border-radius:22px!important;background:var(--cx-yellow)!important;color:#3a2a00!important;box-shadow:none!important;transform:rotate(2deg);text-align:left!important}
html body.cx .archive-totals{display:flex!important;flex-wrap:wrap!important;gap:10px!important;border:0!important;background:none!important}
html body.cx .archive-totals button{cursor:pointer;transform:none;transition:transform .2s,background .2s}
html body.cx .archive-totals button[aria-pressed="false"]{background:rgb(255 255 255 / 14%)!important;color:#fff!important}
html body.cx .archive-totals button:hover{transform:translateY(-2px)}
html body.cx .archive-total strong,html body.cx .photoindex strong,html body.cx .archive-totals strong{font:900 clamp(34px,5vw,48px)/1 var(--cx-sans)!important;color:inherit!important;letter-spacing:-.03em}
html body.cx .archive-total span,html body.cx .photoindex span,html body.cx .archive-totals span{font:800 12px/1.2 var(--cx-sans)!important;letter-spacing:.04em!important;text-transform:uppercase!important;color:inherit!important}
html body.cx .featurecount{display:inline-grid!important;min-width:0!important;margin:16px 0 0!important;padding:9px 14px!important;font:800 13px/1 var(--cx-sans)!important;transform:rotate(-2deg)}

/* filters */
html body.cx .featuretools,html body.cx .tools{display:grid!important;grid-template-columns:repeat(auto-fit,minmax(170px,1fr))!important;gap:12px!important;margin:0 0 22px!important;padding:18px!important;border:0!important;border-radius:26px!important;background:#fff!important;box-shadow:0 10px 30px rgb(11 47 43 / 8%)!important}
html body.cx .featuretools label,html body.cx .tools label{display:grid!important;gap:7px!important;color:var(--cx-soft)!important;font:800 11.5px/1 var(--cx-sans)!important;letter-spacing:.06em!important;text-transform:uppercase!important}
html body.cx input[type=search],html body.cx select{width:100%!important;height:46px!important;padding:0 14px!important;border:2px solid #e6eeec!important;border-radius:14px!important;background:#f6faf9!important;color:var(--cx-ink)!important;font:600 15px/1 var(--cx-sans)!important;text-transform:none!important;letter-spacing:0!important;transition:border-color .2s,box-shadow .2s}
html body.cx input[type=search]:focus,html body.cx select:focus{outline:0!important;border-color:var(--cx-teal)!important;box-shadow:0 0 0 4px rgb(12 90 82 / 15%)!important}
html body.cx .featuretools button,html body.cx .tools button,html body.cx .filtertoggle,html body.cx .loadmore,html body.cx button[data-load-more]{align-self:end;height:46px!important;padding:0 20px!important;border:0!important;border-radius:999px!important;background:var(--cx-coral)!important;color:var(--cx-ink)!important;font:800 14px/1 var(--cx-sans)!important;cursor:pointer;transition:transform .15s}
html body.cx .featuretools button:active,html body.cx .tools button:active,html body.cx .filtertoggle:active{transform:scale(.96)}
html body.cx .count,html body.cx [class*="resultcount"]{color:var(--cx-soft)!important;font:700 13px/1 var(--cx-sans)!important}

/* cards: archive, lists, topics, case studies */
html body.cx .featuregrid,html body.cx .work-list,html body.cx .casecards,html body.cx .collectioncards{display:grid!important;grid-template-columns:repeat(auto-fill,minmax(min(100%,300px),1fr))!important;gap:16px!important;margin:0!important;border:0!important}
html body.cx .featurecard,html body.cx .workitem,html body.cx .casecard,html body.cx .collectioncard{position:relative!important;display:flex!important;flex-direction:column!important;gap:12px!important;margin:0!important;padding:18px!important;border:0!important;border-radius:26px!important;background:#fff!important;color:var(--cx-ink)!important;box-shadow:0 8px 24px rgb(11 47 43 / 7%)!important;text-decoration:none!important;transition:transform .25s cubic-bezier(.2,.8,.2,1),box-shadow .25s!important;overflow:hidden}
html body.cx .featurecard:hover,html body.cx .workitem:hover,html body.cx .casecard:hover,html body.cx .collectioncard:hover{transform:translateY(-5px) rotate(-.4deg);box-shadow:0 18px 36px rgb(11 47 43 / 14%)!important}
html body.cx .featurecard:active,html body.cx .workitem:active,html body.cx .casecard:active,html body.cx .collectioncard:active{transform:scale(.98)}
html body.cx .featurecard figure{margin:-18px -18px 2px!important;aspect-ratio:16/10;overflow:hidden;border-radius:0!important;background:#e7f1ee}
html body.cx .featurecard figure img{width:100%!important;height:100%!important;object-fit:cover!important;transition:transform .5s}
html body.cx .featurecard:hover figure img{transform:scale(1.05)}
html body.cx .featuremeta,html body.cx .workmeta{display:flex!important;flex-wrap:wrap!important;gap:6px!important;border:0!important;margin:0!important;padding:0!important}
html body.cx .featuremeta>*,html body.cx .workmeta span{padding:6px 10px!important;border-radius:999px!important;background:#eef6f4!important;color:var(--cx-teal)!important;font:800 11px/1 var(--cx-sans)!important;letter-spacing:.03em!important;text-transform:uppercase!important;border:0!important}
html body.cx .featuremeta b{background:#ffe6de!important;color:#b8401f!important}
html body.cx .featurecard h2,html body.cx .workitem h2,html body.cx .casecard h2,html body.cx .collectioncard h3{margin:0!important;font:800 clamp(18px,2.2vw,21px)/1.25 var(--cx-sans)!important;letter-spacing:-.01em!important;color:var(--cx-ink)!important}
html body.cx .featurecard h2 a,html body.cx .workitem h2 a,html body.cx .casecard h2 a{color:inherit!important;text-decoration:none!important}
html body.cx .featurecard h2 a::after,html body.cx .workitem h2 a::after,html body.cx .casecard h2 a::after{content:"";position:absolute;inset:0}
html body.cx .featurecard p,html body.cx .workitem p,html body.cx .casecard p,html body.cx .collectioncard p{margin:0!important;color:var(--cx-soft)!important;font:400 15px/1.5 var(--cx-sans)!important}
html body.cx .workitem{display:grid!important;grid-template-columns:1fr!important;grid-template-rows:none!important;grid-auto-rows:auto!important;align-content:start!important;min-height:0!important}
html body.cx .workitem>*{grid-column:1!important;grid-row:auto!important;margin:0!important}
html body.cx .workcopy{display:grid!important;gap:8px!important}
html body.cx .workitem::before,html body.cx .workitem::after,html body.cx .featurecard::before,html body.cx .casecard::before,html body.cx .collectioncard::before{display:none!important}
html body.cx .workitem .read span{display:inline!important;position:static!important;width:auto!important;height:auto!important;clip:auto!important;margin-right:4px}
html body.cx .workitem .read,html body.cx .casecard .textlink,html body.cx .collectioncard small{justify-self:start;align-self:flex-start;margin-top:auto!important;padding:9px 14px!important;border-radius:999px!important;background:var(--cx-coral)!important;color:var(--cx-ink)!important;font:800 13px/1 var(--cx-sans)!important;text-decoration:none!important;border:0!important}
html body.cx .collectioncard>span{align-self:flex-start;padding:6px 10px;border-radius:999px;background:var(--cx-mint);color:var(--cx-ink);font:800 11px/1 var(--cx-sans);text-transform:uppercase;letter-spacing:.05em}
html body.cx .collectioncards .collectioncard:nth-child(3n+2){background:#fff8df!important}
html body.cx .collectioncards .collectioncard:nth-child(3n+3){background:#eafaf5!important}
html body.cx .collectionsection{margin:0 0 34px!important;border:0!important;padding:0!important}
html body.cx .collectionsection>h2,html body.cx section>header h2,html body.cx .coverage h2,html body.cx .recognition h2,html body.cx .education-compact h2,html body.cx .career-timeline h2,html body.cx .portfolio-related h2{margin:0 0 16px!important;font:900 clamp(26px,3.6vw,36px)/1.05 var(--cx-sans)!important;letter-spacing:-.025em!important;color:var(--cx-ink)!important}
html body.cx .casekicker{transform:none;background:var(--cx-mint)!important;color:var(--cx-ink)!important;align-self:flex-start}

/* about */
html body.cx .aboutlead{display:grid!important;grid-template-columns:1fr!important;gap:22px!important;margin:0 0 22px!important;padding:22px!important;border:0!important;border-radius:30px!important;background:#fff!important;box-shadow:0 8px 24px rgb(11 47 43 / 7%)!important}
@media(min-width:800px){html body.cx .aboutlead{grid-template-columns:320px 1fr!important;align-items:center!important;padding:30px!important}}
html body.cx .aboutlead figure{position:relative;margin:0 auto!important;width:min(70vw,300px)!important;aspect-ratio:1!important;border:0!important;background:none!important;box-shadow:none!important;transform:none!important}
html body.cx .aboutlead figure::before,html body.cx .aboutlead figure::after{display:none!important}
html body.cx .aboutlead figure img{width:100%!important;height:100%!important;object-fit:cover!important;border-radius:50%!important;border:7px solid var(--cx-coral)!important;box-shadow:none!important;filter:none!important}
html body.cx .biocopy p{color:#304a46!important;font:400 17px/1.65 var(--cx-sans)!important}
html body.cx .biocopy .textlink,html body.cx .textlink{color:#c4472a!important;font-weight:800!important;text-decoration:none!important}
html body.cx .aboutfacts{display:grid!important;grid-template-columns:repeat(auto-fit,minmax(160px,1fr))!important;gap:12px!important;margin:0 0 34px!important;border:0!important;background:none!important}
html body.cx .aboutfacts>div{display:grid!important;gap:8px!important;padding:18px!important;border:0!important;border-radius:24px!important;background:var(--cx-yellow)!important;color:#3a2a00!important}
html body.cx .aboutfacts>div:nth-child(2){background:var(--cx-coral)!important;color:var(--cx-ink)!important}
html body.cx .aboutfacts>div:nth-child(3){background:var(--cx-mint)!important;color:var(--cx-ink)!important}
html body.cx .aboutfacts strong{font:900 32px/1 var(--cx-sans)!important;color:inherit!important}
html body.cx .aboutfacts span{font:700 13.5px/1.3 var(--cx-sans)!important;color:inherit!important}
html body.cx .coverage,html body.cx .career-timeline,html body.cx .education-compact,html body.cx .recognition,html body.cx .membership,html body.cx aside[aria-label="Professional profiles"]{margin:0 0 30px!important;padding:24px!important;border:0!important;border-radius:30px!important;background:#fff!important;box-shadow:0 8px 24px rgb(11 47 43 / 7%)!important}
html body.cx .coverage ul{display:flex!important;flex-wrap:wrap!important;gap:8px!important;margin:0!important;padding:0!important}
html body.cx .coverage li{list-style:none!important;padding:11px 15px!important;border-radius:999px!important;background:#eef6f4!important;color:var(--cx-teal)!important;font:800 14px/1 var(--cx-sans)!important;border:0!important}
html body.cx .coverage li:nth-child(2n){background:#ffe6de!important;color:#b8401f!important}
html body.cx .timeline-item,html body.cx .recognition li,html body.cx .education-compact li{display:grid!important;grid-template-columns:96px 1fr!important;gap:14px!important;align-items:center!important;padding:14px 0!important;border:0!important;border-bottom:1px solid #eef2f0!important;background:none!important}
html body.cx .education-compact li{grid-template-columns:1fr!important}
html body.cx .timeline-year,html body.cx .awardyear{justify-self:start;padding:8px 11px!important;border-radius:12px!important;background:var(--cx-yellow)!important;color:#3a2a00!important;font:900 13.5px/1 var(--cx-sans)!important;transform:rotate(-3deg);border:0!important}
html body.cx .timeline-copy h3,html body.cx .recognition h3,html body.cx .education-compact strong{margin:0!important;font:800 17px/1.25 var(--cx-sans)!important;color:var(--cx-ink)!important}
html body.cx .timeline-copy p,html body.cx .recognition p,html body.cx .education-compact span{color:var(--cx-soft)!important;font:500 14px/1.4 var(--cx-sans)!important}
html body.cx .timeline-copy>span{color:#c4472a!important;font:800 11px/1 var(--cx-sans)!important;text-transform:uppercase;letter-spacing:.06em}
html body.cx .research-compact{background:var(--cx-teal)!important;color:#fff!important}
html body.cx .research-compact h2,html body.cx .research-compact strong{color:#fff!important}
html body.cx .research-compact span:not(.eyebrow){color:#cfe7e2!important}
html body.cx .research-compact li{border-bottom-color:rgb(255 255 255 / 14%)!important}

/* contact */
html body.cx .contactgrid{display:grid!important;grid-template-columns:repeat(auto-fit,minmax(240px,1fr))!important;gap:14px!important;border:0!important}
html body.cx .contactgrid>*{display:grid!important;gap:10px!important;min-height:190px!important;padding:22px!important;border:0!important;border-radius:28px!important;background:var(--cx-coral)!important;color:var(--cx-ink)!important;text-decoration:none!important;transition:transform .25s!important;box-shadow:none!important}
html body.cx .contactgrid>*:nth-child(2){background:var(--cx-yellow)!important;color:#3a2a00!important}
html body.cx .contactgrid>*:nth-child(3){background:var(--cx-mint)!important}
html body.cx .contactgrid a:hover{transform:translateY(-5px) rotate(-1deg)}
html body.cx .contactgrid span{font:800 12px/1 var(--cx-sans)!important;letter-spacing:.08em!important;text-transform:uppercase!important;color:inherit!important}
html body.cx .contactgrid strong{font:900 clamp(20px,3vw,26px)/1.15 var(--cx-sans)!important;color:inherit!important;word-break:break-word}
html body.cx .contactgrid i{align-self:end;font:800 14px/1 var(--cx-sans)!important;font-style:normal!important;color:inherit!important}

/* photography */
html body.cx .photobar{display:flex!important;flex-wrap:wrap!important;justify-content:space-between!important;align-items:center!important;gap:12px!important;margin:0 0 18px!important;border:0!important;padding:0!important}
html body.cx .viewcontrols{display:flex!important;gap:6px!important;padding:5px!important;border:0!important;border-radius:999px!important;background:#fff!important}
html body.cx .viewcontrols button{height:40px!important;padding:0 16px!important;border:0!important;border-radius:999px!important;background:transparent!important;color:var(--cx-teal)!important;font:800 13.5px/1 var(--cx-sans)!important}
html body.cx .viewcontrols button[aria-pressed="true"]{background:var(--cx-teal)!important;color:#fff!important}
html body.cx .photobar>a{color:#c4472a!important;font:800 14px/1 var(--cx-sans)!important;text-decoration:none!important}
html body.cx .photogrid figure{border:0!important;border-radius:22px!important;overflow:hidden!important;background:#fff!important;box-shadow:0 8px 22px rgb(11 47 43 / 10%)!important;transition:transform .3s!important}
html body.cx .photogrid figure:hover{transform:translateY(-4px) rotate(-.6deg)}
html body.cx .photogrid img{transition:transform .6s!important}
html body.cx .photogrid figure:hover img{transform:scale(1.05)}
html body.cx .photonumber{background:var(--cx-yellow)!important;color:#3a2a00!important;border:0!important;border-radius:999px!important;font:900 12px/1 var(--cx-sans)!important}

/* story pages */
html body.cx .storyhead.storyhero{grid-template-columns:1fr!important}
html body.cx .storyhero-copy{background:transparent!important;border:0!important;padding:0!important;color:#fff!important;box-shadow:none!important}
html body.cx .storyhero-visual.storyhero-art{display:none!important}
html body.cx .storyhero-visual.storyhero-photo{border-radius:24px!important;overflow:hidden!important;border:0!important;max-height:460px}
@media(min-width:900px){html body.cx .storyhead.storyhero:has(.storyhero-photo){grid-template-columns:1.2fr 1fr!important}}
html body.cx .storyhero a,html body.cx .storyhero .storykicker *{color:#fff!important}
html body.cx .storykicker>*,html body.cx .storyhero .storycategory,html body.cx .storyhero .storytype{display:inline-block!important;padding:7px 12px!important;border-radius:999px!important;background:var(--cx-yellow)!important;color:#3a2a00!important;font:800 11.5px/1 var(--cx-sans)!important;letter-spacing:.06em!important;text-transform:uppercase!important;border:0!important;text-decoration:none!important}
html body.cx .storykicker>*:nth-child(2){background:var(--cx-mint)!important;color:var(--cx-ink)!important}
html body.cx .storykicker>a:first-child{background:transparent!important;color:#cfe7e2!important;padding-left:0!important}
html body.cx .storyfooter{border-top:1px solid rgb(255 255 255 / 18%)!important;color:#d4ebe6!important}
html body.cx .storyfooter *{color:#e6f4f1!important;border-color:rgb(255 255 255 / 25%)!important}
html body.cx .storyactions button{background:rgb(255 255 255 / 12%)!important;color:#fff!important;border:1px solid rgb(255 255 255 / 30%)!important;border-radius:999px!important;font:800 12.5px/1 var(--cx-sans)!important}
html body.cx .storyactions button:hover{background:#fff!important;color:var(--cx-teal)!important}
html body.cx .storymain{max-width:720px!important;margin:0 auto!important;padding:0 !important;background:transparent!important;border:0!important;box-shadow:none!important}
html body.cx .bodycopy{color:#1d2f2c!important;font:400 clamp(18px,2.2vw,20px)/1.78 var(--cx-serif)!important}
html body.cx .bodycopy p{margin:0 0 1.15em!important;color:inherit!important;font:inherit!important}
html body.cx .bodycopy>p:first-child::first-letter{float:left;margin:.08em .12em 0 0;padding:.06em .14em;border-radius:14px;background:var(--cx-coral);color:#fff;font:900 3.2em/.9 var(--cx-sans)}
html body.cx .bodycopy strong{font-family:var(--cx-sans)!important;color:var(--cx-teal)!important;letter-spacing:.02em}
html body.cx .savedcopy{border:0!important;border-radius:20px!important;background:#eafaf5!important;border-left:6px solid var(--cx-teal)!important;color:#304a46!important}
html body.cx .savedcopy a{color:#c4472a!important}
html body.cx .publication-strip{border:0!important;border-radius:26px!important;background:var(--cx-teal)!important;color:#fff!important;padding:20px!important}
html body.cx .publication-strip *{color:#fff!important}
html body.cx .publication-strip__action{display:inline-flex!important;padding:11px 16px!important;border-radius:999px!important;background:var(--cx-yellow)!important;color:#3a2a00!important;font:800 13.5px/1 var(--cx-sans)!important;text-decoration:none!important}
html body.cx .portfolio-related{margin-top:44px!important;padding:26px!important;border:0!important;border-radius:30px!important;background:#fff!important}
html body.cx .portfolio-related article{border:0!important;border-radius:20px!important;background:#f6faf9!important;transition:transform .25s}
html body.cx .portfolio-related article:hover{transform:translateY(-4px)}

/* case study detail */
html body.cx .breadcrumbs{margin-top:18px!important;color:var(--cx-soft)!important;font:700 13px/1.4 var(--cx-sans)!important}
html body.cx .breadcrumbs a{color:#c4472a!important;text-decoration:none!important}
html body.cx .casegrid{display:grid!important;grid-template-columns:1fr!important;gap:16px!important}
@media(min-width:900px){html body.cx .casegrid{grid-template-columns:1.6fr 1fr!important;align-items:start!important}}
html body.cx .caseblock,html body.cx .casepanel,html body.cx .caseoriginal{padding:22px!important;border:0!important;border-radius:26px!important;background:#fff!important;box-shadow:0 8px 24px rgb(11 47 43 / 7%)!important;margin:0 0 14px!important}
html body.cx .casepanel{background:var(--cx-teal)!important;color:#fff!important;position:sticky;top:84px}
html body.cx .casepanel *{color:#fff!important}
html body.cx .casepanel .textlink{color:var(--cx-yellow)!important}
html body.cx .caseblock h2,html body.cx .casepanel h2{font:900 22px/1.2 var(--cx-sans)!important;margin:8px 0 10px!important}
html body.cx .caseblock p,html body.cx .caseevidence li{color:#304a46!important;font:400 16px/1.6 var(--cx-sans)!important}
html body.cx .caseevidence li{position:relative;padding-left:22px!important;list-style:none!important;margin-bottom:8px}
html body.cx .caseevidence li::before{content:"";position:absolute;left:0;top:.6em;width:10px;height:10px;border-radius:50%;background:var(--cx-coral)}

/* footer */
html body.cx .sitefooter{margin:0!important;border-radius:34px 34px 0 0!important;background:var(--cx-teal2)!important}
html body.cx .sitefooter a:hover{color:var(--cx-yellow)!important}

/* leftovers from the previous design */
html body.cx .right::before,html body.cx .right::after,html body.cx main#main::before,html body.cx main#main::after,html body.cx .page::before,html body.cx .page::after,html body.cx .storyhero-copy::before,html body.cx .storyhero-copy::after,html body.cx .contactgrid>*::before,html body.cx .contactgrid>*::after,html body.cx .aboutlead::before,html body.cx .aboutlead::after{display:none!important}
html:has(body.cx){background:#fbf5ec!important}
html body.cx .storykicker-sep{display:none!important}
html body.cx .storyhero-copy .back{display:inline-block!important;margin-bottom:12px!important;color:#cfe7e2!important;font:800 12.5px/1 var(--cx-sans)!important;letter-spacing:.04em!important;text-transform:uppercase!important;text-decoration:none!important}
html body.cx .storyhero .byline span,html body.cx .storyhero .byline small,html body.cx .storyhero .byline time{color:#cfe7e2!important;opacity:1!important}
html body.cx .casehero h1{font-size:clamp(32px,5vw,56px)!important;max-width:22ch!important}
html body.cx .casehero{grid-template-columns:1fr!important}
html body.cx .pageintro,html body.cx .featurehero,html body.cx .photohero,html body.cx .collectionintro,html body.cx .storyhead.storyhero{width:100%!important;max-width:none!important}

/* one size system for every page (round 2) */
html body.cx .pageintro,html body.cx .featurehero,html body.cx .photohero,html body.cx .collectionintro,html body.cx .storyhead.storyhero{margin:16px 0 22px!important;padding:clamp(22px,4vw,38px) clamp(18px,3.5vw,40px)!important;border-radius:28px!important;gap:14px!important;box-shadow:0 12px 28px rgb(12 90 82 / 18%)!important}
html body.cx [data-cx-word]::before{font-size:clamp(64px,14vw,150px)!important;-webkit-text-stroke-color:rgb(255 255 255 / 14%)!important}
html body.cx .pageintro::after,html body.cx .featurehero::after,html body.cx .photohero::after,html body.cx .collectionintro::after{width:150px;height:150px;right:-50px;bottom:-60px}
html body.cx .pageintro h1,html body.cx .featurehero h1,html body.cx .photohero h1,html body.cx .collectionintro h1{font-size:clamp(30px,6.4vw,54px)!important;line-height:1.02!important;margin-top:8px!important}
html body.cx .casehero h1{font-size:clamp(26px,4.6vw,42px)!important}
html body.cx .pageintro p,html body.cx .featurehero p,html body.cx .photohero p,html body.cx .collectionintro p{font-size:clamp(15px,1.6vw,17px)!important;margin-top:8px!important}
html body.cx .eyebrow,html body.cx .casekicker{padding:6px 10px!important;font-size:10.5px!important}
html body.cx .archive-total,html body.cx .photoindex,html body.cx .archive-totals button{min-width:120px!important;padding:12px 16px!important;border-radius:18px!important;gap:4px!important}
html body.cx .archive-total strong,html body.cx .photoindex strong,html body.cx .archive-totals strong{font-size:clamp(26px,3.6vw,34px)!important}
html body.cx .archive-total span,html body.cx .photoindex span,html body.cx .archive-totals span{font-size:11px!important}
html body.cx .featurelinks a,html body.cx .collectionintro>a{margin-top:10px!important;padding:8px 13px!important;font-size:13px!important}

/* story top card: compact */
html body.cx .storyhead.storyhero{padding:clamp(20px,3.5vw,32px)!important;gap:10px!important}
html body.cx .storyhero h1{font-size:clamp(26px,5.4vw,42px)!important;line-height:1.08!important;letter-spacing:-.03em!important;margin-top:6px!important;max-width:24ch}
html body.cx .storyhero .standfirst{font-size:clamp(15px,1.7vw,17px)!important;line-height:1.5!important;margin-top:8px!important}
html body.cx .storyhero-copy .back{margin-bottom:8px!important;font-size:11px!important}
html body.cx .storykicker{gap:6px!important;margin:0!important}
html body.cx .storykicker>*,html body.cx .storyhero .storycategory,html body.cx .storyhero .storytype{padding:5px 9px!important;font-size:10.5px!important}
html body.cx .storyfooter{display:flex!important;flex-wrap:wrap!important;align-items:center!important;gap:10px 16px!important;margin-top:14px!important;padding-top:14px!important}
html body.cx .storyfooter .byline{display:flex!important;align-items:center!important;gap:10px!important}
html body.cx .storyfooter .byline img{width:38px!important;height:38px!important;border-radius:50%!important;object-fit:cover!important}
html body.cx .storyfooter .byline strong{font:800 13.5px/1.2 var(--cx-sans)!important}
html body.cx .storyfooter .byline span,html body.cx .storyfooter .byline small{font:500 12px/1.3 var(--cx-sans)!important}
html body.cx .storypublication{display:none!important}
html body.cx .storyactions{display:flex!important;flex-wrap:wrap!important;gap:6px!important;margin-left:auto!important}
html body.cx .storyactions button{height:32px!important;padding:0 12px!important;font-size:12px!important}
html body.cx .storyhero-visual.storyhero-photo{max-height:300px!important}
html body.cx .bodycopy>p:first-child::first-letter{font-size:2.6em}
html body.cx .savedcopy{padding:14px 16px!important;font-size:14px!important;line-height:1.5!important;margin-bottom:22px!important}

/* cards: same size everywhere */
html body.cx .featurecard,html body.cx .workitem,html body.cx .casecard,html body.cx .collectioncard{padding:16px!important;gap:10px!important;border-radius:22px!important}
html body.cx .featurecard figure{margin:-16px -16px 0!important;aspect-ratio:16/9!important}
html body.cx .featurecard h2,html body.cx .workitem h2,html body.cx .casecard h2,html body.cx .collectioncard h3{font-size:18px!important;line-height:1.3!important}
html body.cx .featurecard p,html body.cx .workitem p,html body.cx .casecard p,html body.cx .collectioncard p{font-size:14.5px!important;display:-webkit-box;-webkit-line-clamp:3;-webkit-box-orient:vertical;overflow:hidden}
html body.cx .featuremeta>*,html body.cx .workmeta span{padding:5px 9px!important;font-size:10.5px!important}
html body.cx .workitem .read,html body.cx .casecard .textlink,html body.cx .collectioncard small{padding:8px 13px!important;font-size:12.5px!important}
html body.cx .collectionsection>h2,html body.cx section>header h2,html body.cx .coverage h2,html body.cx .recognition h2,html body.cx .education-compact h2,html body.cx .career-timeline h2,html body.cx .portfolio-related h2{font-size:clamp(22px,3vw,28px)!important;margin-bottom:12px!important}
html body.cx .aboutlead{padding:20px!important;border-radius:24px!important}
html body.cx .aboutlead figure{width:min(56vw,220px)!important}
@media(min-width:800px){html body.cx .aboutlead{grid-template-columns:240px 1fr!important}}
html body.cx .biocopy p{font-size:16px!important}
html body.cx .aboutfacts>div{padding:14px 16px!important;border-radius:20px!important;gap:4px!important}
html body.cx .aboutfacts strong{font-size:26px!important}
html body.cx .coverage,html body.cx .career-timeline,html body.cx .education-compact,html body.cx .recognition,html body.cx .membership,html body.cx aside[aria-label="Professional profiles"],html body.cx .caseblock,html body.cx .casepanel,html body.cx .caseoriginal,html body.cx .portfolio-related{padding:20px!important;border-radius:24px!important}
html body.cx .timeline-copy h3,html body.cx .recognition h3,html body.cx .education-compact strong{font-size:16px!important}

/* contact: tidy list of ways to reach me */
html body.cx .contactgrid{grid-template-columns:1fr!important;gap:10px!important;max-width:720px!important}
@media(min-width:900px){html body.cx .contactgrid{grid-template-columns:repeat(3,1fr)!important;max-width:none!important}}
html body.cx .contactgrid>*{position:relative!important;display:grid!important;grid-template-columns:44px 1fr auto!important;grid-template-rows:auto auto!important;align-items:center!important;column-gap:14px!important;row-gap:3px!important;min-height:0!important;padding:16px 18px!important;border-radius:22px!important;background:#fff!important;color:var(--cx-ink)!important;box-shadow:0 8px 24px rgb(11 47 43 / 7%)!important}
html body.cx .contactgrid>*:nth-child(2),html body.cx .contactgrid>*:nth-child(3){background:#fff!important;color:var(--cx-ink)!important}
html body.cx .contactgrid>*::before{content:"@"!important;display:grid!important;place-items:center;grid-column:1;grid-row:1 / span 2;width:44px!important;height:44px!important;border-radius:50%;background:var(--cx-coral)!important;color:var(--cx-ink);font:900 17px/1 var(--cx-sans);position:static!important}
html body.cx .contactgrid>*:nth-child(2)::before{content:"in"!important;background:var(--cx-yellow)!important;color:#3a2a00}
html body.cx .contactgrid>*:nth-child(3)::before{content:"⌂"!important;background:var(--cx-mint)!important}
html body.cx .contactgrid span{grid-column:2;grid-row:1;font-size:11px!important;color:var(--cx-soft)!important}
html body.cx .contactgrid strong{grid-column:2;grid-row:2;font-size:16.5px!important;line-height:1.25!important}
html body.cx .contactgrid i{grid-column:3;grid-row:1 / span 2;align-self:center!important;padding:8px 12px;border-radius:999px;background:#eef6f4;color:var(--cx-teal)!important;font-size:12.5px!important;white-space:nowrap}
html body.cx .contactgrid>div i{background:transparent;color:var(--cx-soft)!important;padding:0}
@media(max-width:420px){html body.cx .contactgrid i{display:none!important}}
html body.cx .contactgrid a:hover{transform:translateY(-3px)!important}

/* contact layout + call-to-action card */
html body.cx .contactgrid{grid-template-columns:1fr!important;max-width:none!important}
html body.cx .contactpage{display:grid!important;grid-template-columns:1fr!important;gap:0 18px!important;align-items:start!important}
html body.cx .contactpage>header{grid-column:1 / -1}
@media(min-width:900px){html body.cx .contactpage{grid-template-columns:1.25fr 1fr!important}html body.cx .contactgrid{grid-template-columns:1fr!important}}
.cx-cta{position:relative;overflow:hidden;margin-top:10px;padding:22px 20px;border-radius:22px;background:var(--cx-coral);color:var(--cx-ink)}
.cx-cta::after{content:"";position:absolute;right:-46px;top:-46px;width:96px;height:96px;border-radius:50%;background:var(--cx-yellow);opacity:.9}
.cx-cta h2{position:relative;margin:0 0 8px;font:900 clamp(22px,3vw,28px)/1.1 var(--cx-sans);letter-spacing:-.02em;color:var(--cx-ink)}
.cx-cta p{position:relative;max-width:30ch;margin:0 0 16px;font:500 15px/1.5 var(--cx-sans);color:#4a1f12}
.cx-cta div{position:relative;display:flex;flex-wrap:wrap;gap:8px}
.cx-cta a{display:inline-flex;align-items:center;height:42px;padding:0 16px;border-radius:999px;background:var(--cx-ink);color:#fff!important;font:800 13.5px/1 var(--cx-sans);text-decoration:none!important;transition:transform .15s}
.cx-cta a+a{background:transparent;color:var(--cx-ink)!important;border:2px solid var(--cx-ink)}
.cx-cta a:active{transform:scale(.96)}
@media(min-width:900px){.cx-cta{margin-top:0}}

/* reveal motion */
html body.cx .cx-reveal{opacity:0;transform:translateY(22px);transition:opacity .6s ease,transform .6s cubic-bezier(.2,.8,.2,1)}
html body.cx .cx-reveal.cx-in{opacity:1;transform:none}
@media(prefers-reduced-motion:reduce){html body.cx .cx-reveal{opacity:1!important;transform:none!important;transition:none!important}html body.cx *{animation:none!important;transition:none!important}}
/* case study pages: calmer type sizes */
html body.cx .casehero h1{font-size:clamp(22px,3.6vw,34px)!important;line-height:1.12!important}
html body.cx .casehero p,html body.cx .casebyline{font-size:clamp(14px,1.4vw,15.5px)!important}
html body.cx .caseblock h2,html body.cx .casepanel h2{font-size:clamp(18px,1.9vw,20px)!important}
html body.cx .caseblock p,html body.cx .caseevidence li,html body.cx .casepanel p,html body.cx .caserelated a,html body.cx .casevoice blockquote p{font-size:15px!important;line-height:1.6!important}
html body.cx .casefigs b{font-size:clamp(21px,2.6vw,30px)!important}
html body.cx .casefigs span{font-size:13px!important}
html body.cx .casecard h2{font-size:clamp(16.5px,1.8vw,19px)!important}
html body.cx .casecard p{font-size:14px!important}
/* story ends and footer (round 3) */
@media(min-width:801px){
html body.cx .portfolio-related{margin-top:32px!important;padding:20px 22px!important;border-radius:24px!important}
html body.cx .portfolio-related h2{font-size:20px!important;margin:0!important}
html body.cx .portfolio-related__head{margin-bottom:14px!important;align-items:end!important}
html body.cx .portfolio-related__grid{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:12px!important}
html body.cx .portfolio-related article.portfolio-related-card{display:grid!important;grid-template-columns:92px minmax(0,1fr)!important;gap:12px!important;align-items:center!important;min-height:0!important;padding:8px!important;border-radius:16px!important}
html body.cx .portfolio-related-card__image{display:block!important;width:92px!important;height:92px!important;aspect-ratio:auto!important;border-radius:12px!important;overflow:hidden!important}
html body.cx .portfolio-related-card__image img{width:100%!important;height:100%!important;object-fit:cover!important}
html body.cx .portfolio-related-card__body{padding:0!important}
html body.cx .portfolio-related-card h3{font-size:14.5px!important;line-height:1.25!important;margin:2px 0 4px!important}
html body.cx .portfolio-related-card p{display:none!important}
html body.cx .portfolio-related-card__more{font-size:11px!important}
html body.cx.inner .sitefooter{border-radius:0!important;max-width:none!important;width:auto!important;margin:0!important;border-top:0!important}
}
@media(max-width:800px){
html body.cx .portfolio-related{padding:18px 16px!important}
html body.cx .portfolio-related h2{font-size:20px!important;margin:0 0 4px!important}
html body.cx .portfolio-related__head{display:block!important;margin-bottom:12px!important}
}
/* contact page on computers: no empty sheet, cards in one row (round 4) */
@media(min-width:801px){
html body.cx[data-section="contact"] main#main{min-height:0!important}
html body.cx .contactpage{display:block!important}
html body.cx .contactpage .contactgrid{display:grid!important;grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:14px!important;margin:0!important}
html body.cx .contactpage .contactgrid>*{min-height:0!important;grid-template-columns:44px minmax(0,1fr)!important;grid-template-rows:auto auto auto!important;align-content:start!important}
html body.cx .contactpage .contactgrid>*::before{grid-row:1 / span 3!important;align-self:start!important}
html body.cx .contactpage .contactgrid strong{word-break:normal!important;overflow-wrap:anywhere!important}
html body.cx .contactpage .contactgrid i{grid-column:2!important;grid-row:3!important;justify-self:start!important;margin-top:8px!important}
html body.cx[data-section="contact"]{min-height:100vh!important}
html body.cx .contactpage .cx-cta{display:grid!important;grid-template-columns:minmax(0,1fr) auto!important;grid-template-areas:"t b" "p b"!important;align-items:center!important;column-gap:32px!important;margin:16px 0 0!important;padding:26px 30px!important}
html body.cx .contactpage .cx-cta h2{grid-area:t;margin:0!important}
html body.cx .contactpage .cx-cta p{grid-area:p;margin:6px 0 0!important}
html body.cx .contactpage .cx-cta>div{grid-area:b;margin:0!important;flex-wrap:nowrap!important}
}
""".strip()

JS = r"""
(function(){
  if (window.matchMedia && !window.matchMedia('(max-width: __PHONE_MAX__px)').matches) return;
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var bar = document.querySelector('.cx-bar');
  var progress = document.querySelector('.cx-progress');
  var body = document.querySelector('.bodycopy');
  function onScroll(){
    if (bar) bar.classList.toggle('cx-scrolled', window.scrollY > 8);
    if (progress && body){
      var r = body.getBoundingClientRect();
      var total = body.offsetHeight - window.innerHeight * 0.6;
      var done = Math.min(1, Math.max(0, -r.top / Math.max(1, total)));
      progress.style.width = (done * 100).toFixed(1) + '%';
    }
  }
  window.addEventListener('scroll', onScroll, {passive:true}); onScroll();
  document.addEventListener('click', function(e){
    var menu = document.querySelector('.cx-menu[open]');
    if (menu && !menu.contains(e.target)) menu.removeAttribute('open');
  });
  if (reduce || !('IntersectionObserver' in window)) return;
  var sel = '.featurecard,.workitem,.casecard,.collectioncard,.aboutfacts>div,.coverage,.career-timeline,.education-compact,.recognition,.contactgrid>*,.photogrid figure,.caseblock,.portfolio-related article';
  var items = Array.prototype.slice.call(document.querySelectorAll(sel)).slice(0, 80);
  var io = new IntersectionObserver(function(entries){
    entries.forEach(function(en){ if (en.isIntersecting){ en.target.classList.add('cx-in'); io.unobserve(en.target); } });
  }, {rootMargin:'0px 0px -8% 0px', threshold:0.08});
  items.forEach(function(el, i){
    var r = el.getBoundingClientRect();
    if (r.top < window.innerHeight) return;
    el.classList.add('cx-reveal'); el.style.transitionDelay = ((i % 3) * 70) + 'ms'; io.observe(el);
  });
  var nums = document.querySelectorAll('.archive-total strong,.photoindex strong,.aboutfacts strong,.archive-totals strong');
  var nio = new IntersectionObserver(function(entries){
    entries.forEach(function(en){
      if (!en.isIntersecting) return; nio.unobserve(en.target);
      var el = en.target, m = /^(\d+)(.*)$/.exec(el.textContent.trim()); if (!m) return;
      var end = parseInt(m[1], 10), suffix = m[2], start = null;
      if (end < 10 || end > 100000) return;
      function step(t){ if (start === null) start = t; var p = Math.min(1, (t - start) / 900);
        el.textContent = Math.round(end * (1 - Math.pow(1 - p, 3))) + suffix; if (p < 1) requestAnimationFrame(step); }
      requestAnimationFrame(step);
    });
  }, {threshold:0.4});
  Array.prototype.forEach.call(nums, function(n){ nio.observe(n); });
})();
""".strip()


def bar_markup(root: str, section: str) -> str:
    def link(href, label):
        key = href.strip('/').split('/')[0]
        current = ' aria-current="page"' if key and (key == section or (key == 'all-work' and section == 'work')
                                                    or (key == 'collections' and section == 'topics')) else ''
        return f'<a href="{root}{href}"{current}>{label}</a>'
    links = ''.join(link(h, l) for h, l in NAV)
    return (
        f'<div class="cx-progress" aria-hidden="true"></div>'
        f'<header class="cx-bar"><a class="cx-logo" href="{root}./">ARAFAT<span>.</span></a>'
        f'<nav class="cx-links" aria-label="Main navigation">{links}</nav>'
        f'<details class="cx-menu"><summary>Menu</summary><nav class="cx-menu-panel" aria-label="Main navigation">'
        f'<a href="{root}./">Home</a>{links}</nav></details></header>'
    )


def section_of(path: Path, attrs: str) -> str:
    match = re.search(r'data-section="([^"]*)"', attrs)
    section = match.group(1) if match else ''
    first = path.relative_to(DIST).parts[0]
    if first in ('stories',):
        return 'stories'
    if first == 'case-studies':
        return 'case-studies'
    return section or first


def skin(path: Path) -> bool:
    source = path.read_text(encoding='utf-8')
    match = BODY_RE.search(source)
    if not match or 'http-equiv="refresh"' in source or 'class="cx-bar"' in source:
        return False
    attrs = match.group(1)
    # Work the path back to the site root from the file's own depth; some
    # generated pages carry a data-root copied from another page's template.
    root = '../' * (len(path.relative_to(DIST).parts) - 1)
    section = section_of(path, attrs)
    word = WORDS.get(section, '')
    source = source[:match.start()] + f'<body class="inner cx"{attrs}>' + bar_markup(root, section) + source[match.end():]
    if word:
        source = HERO_RE.sub(lambda m: f'<header class="{m.group(1)}" data-cx-word="{word}"', source, count=1)
    head_add = f'<link rel="stylesheet" href="{root}assets/colourful/site.css?v={VERSION}">'
    source = source.replace('</head>', head_add + '</head>', 1)
    source = source.replace('</body>', f'<script src="{root}assets/colourful/site.js?v={VERSION}" defer></script></body>', 1)
    if path.relative_to(DIST).parts[0] == 'contact':
        source = add_contact_card(source)
    path.write_text(source, encoding='utf-8')
    return True


def add_contact_card(source: str) -> str:
    """A clear call to action beside the contact list, using links already on the page."""
    email = re.search(r'href="(mailto:[^"]+)"', source)
    linkedin = re.search(r'href="(https://[a-z]+\.linkedin\.com/[^"]+)"', source)
    daily_star = re.search(r'href="(https://www\.thedailystar\.net/author/[^"]+)"', source)
    links = ''
    if email:
        links += f'<a href="{email.group(1)}">Email me</a>'
    if linkedin:
        links += f'<a href="{linkedin.group(1)}" rel="me noopener">LinkedIn</a>'
    if daily_star:
        links += f'<a href="{daily_star.group(1)}" rel="noopener">My Daily Star page</a>'
    card = ('<section class="cx-cta" aria-labelledby="cx-cta-title"><h2 id="cx-cta-title">Got a story or a lead?</h2>'
            '<p>Send a tip, a document or a story idea, or write about professional work.</p>'
            f'<div>{links}</div></section>')
    marker = '<div class="contactgrid">'
    start = source.find(marker)
    if start < 0:
        return source
    end = source.find('</div></div>', start)
    if end < 0:
        return source
    end += len('</div></div>')
    return source[:end] + card + source[end:]


def phone_only_css() -> str:
    """Scope the whole style to phone widths; wider screens keep the old pages."""
    if ALL_WIDTHS:
        if THEME:
            return apply_theme(CSS) + '\n' + inner_extra()
        return apply_tone(CSS) + '\n' + inner_extra_css()
    return (f'@media (max-width:{PHONE_MAX}px){{\n{apply_tone(CSS)}\n}}\n'
            f'@media (min-width:{PHONE_MAX + 1}px){{.cx-progress,.cx-bar,.cx-cta{{display:none!important}}}}\n')


def main() -> None:
    if not DIST.is_dir():
        raise FileNotFoundError('dist does not exist; run the build first')
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    from menu_motion import MENU_CSS, MENU_JS
    (ASSET_DIR / 'site.css').write_text(phone_only_css() + '\n' + MENU_CSS, encoding='utf-8')
    limit = '100000' if ALL_WIDTHS else str(PHONE_MAX)
    (ASSET_DIR / 'site.js').write_text(JS.replace('__PHONE_MAX__', limit) + '\n' + MENU_JS, encoding='utf-8')
    changed = sum(skin(p) for p in DIST.rglob('*.html') if 'admin' not in p.relative_to(DIST).parts)
    print(f'Colourful skin applied to {changed} inner pages')


if __name__ == '__main__':
    main()
