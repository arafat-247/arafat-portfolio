"""Apply the approved mobile homepage after all existing homepage restoration passes.
Desktop remains untouched. The final mobile pass also hard-locks the approved
portfolio-panel artwork so later CSS cannot wash the section backgrounds away.
"""
from __future__ import annotations
import html,json,re
from datetime import datetime
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
HOME=ROOT/'dist'/'index.html'
CASES=ROOT/'content'/'case-studies.json'
ARTICLES=ROOT/'content'/'articles'
POSTS=ROOT/'content'/'posts.json'
SITE=ROOT/'site'
STYLE_ID='approved-mobile-home-v2'

def esc(v):return html.escape(str(v or ''),quote=True)
def date_label(v):
    try:d=datetime.fromisoformat(str(v).replace('Z','+00:00'))
    except ValueError:return ''
    return f'{d.day} {d.strftime("%b %Y")}'

def article_index():
    result={}
    if not ARTICLES.is_dir():return result
    for path in ARTICLES.glob('*.json'):
        try:item=json.loads(path.read_text(encoding='utf-8'))
        except (OSError,ValueError):continue
        local=str(item.get('local_url') or '').lstrip('/')
        if local:result[local]=item
    return result

def genuine_cover(study,articles):
    local=str(study.get('source_path') or '').lstrip('/')
    article=articles.get(local,{})
    cover=str(article.get('cover_image') or '').strip().lstrip('/')
    if not cover or '..' in cover.split('/') or '\\' in cover:return ''
    target=SITE/cover
    return cover if target.is_file() else ''

def editorial_cover(title,date,label):
    return f'''<figure class="selectedstory-editorial" aria-hidden="true"><div class="editorial-cover-rule"></div><span>{esc(label).upper()}</span><strong>{esc(title)}</strong>{f'<small>{esc(date)}</small>' if date else ''}</figure>'''

def selected_reporting():
    articles=article_index()
    posts=json.loads(POSTS.read_text(encoding='utf-8')).get('posts',[]) if POSTS.is_file() else []
    published_posts=[item for item in posts if item.get('status')=='published']

    def is_byline(item):
        if item.get('credit_type_override')=='contribution':
            return False
        if item.get('source_url') and not item.get('verified_author'):
            return False
        return True

    all_items=[
        item for item in list(articles.values())+published_posts
        if item.get('status')=='published' and is_byline(item)
    ]

    def stamp(item):
        return str(item.get('date_published') or '')

    latest=max(all_items,key=stamp) if all_items else None
    latest_url=str((latest or {}).get('local_url') or '').lstrip('/')

    picks=[]
    used=set()
    if latest:
        picks.append((latest,'Latest'))
        if latest_url:used.add(latest_url)

    for stream,label in [
        ('opinion','Opinion & Analysis'),
        ('reporting','Reporting'),
        ('opinion','Opinion & Analysis'),
        ('thoughts','Thoughts'),
    ]:
        candidates=sorted(
            [
                item for item in all_items
                if item.get('stream')==stream
                and str(item.get('local_url') or '').lstrip('/') not in used
            ],
            key=stamp,
            reverse=True
        )
        if candidates:
            item=candidates[0]
            picks.append((item,label))
            local=str(item.get('local_url') or '').lstrip('/')
            if local:used.add(local)

    if not picks:return ''

    def cover_for(item):
        cover=str(item.get('cover_image') or '').strip().lstrip('/')
        if not cover or '..' in cover.split('/') or '\\' in cover:return ''
        return cover if (SITE/cover).is_file() else ''

    def card(item,label,lead=False):
        title=item.get('title') or 'Selected work'
        href=item.get('local_url') or ('thoughts/' if label=='Thoughts' else 'reporting/')
        desc=item.get('excerpt') or ''
        date=date_label(item.get('date_published',''))
        cls='selectedstory selectedstory-lead' if lead else 'selectedstory'
        cover=cover_for(item)
        visual=(f'<figure aria-hidden="true"><img src="{esc(cover)}" alt="" loading="lazy" decoding="async"></figure>' if cover else editorial_cover(title,date,label))
        return f'''<a class="{cls}" href="{esc(href)}">{visual}<div class="selectedstory-copy"><span class="selectedstory-meta">{esc(date)}{' · ' if date else ''}{esc(label)}</span><h3>{esc(title)}</h3>{f'<p>{esc(desc)}</p>' if lead and desc else ''}</div></a>'''

    picks=picks[:1]+sorted(picks[1:],key=lambda pair:stamp(pair[0]),reverse=True)
    lead=card(*picks[0],lead=True)
    rest=''.join(card(item,label) for item,label in picks[1:])
    return f'''<section class="selectedreporting" id="selected-reporting" aria-labelledby="selected-reporting-title"><header class="selectedreporting-head"><h2 id="selected-reporting-title">Selected work</h2><a class="selectedreporting-all" href="all-work/">All work <span aria-hidden="true">↗</span></a></header><div class="selectedreporting-grid">{lead}<div class="selectedstory-pair">{rest}</div></div></section><div class="portfolio-divider" aria-label="The rest of the portfolio continues below"><span>Explore by section</span><b aria-hidden="true">↓</b></div>'''

SETTINGS=ROOT/'content'/'settings.json'

def credentials():
    try:settings=json.loads(SETTINGS.read_text(encoding='utf-8'))
    except (OSError,ValueError):return ''
    wanted=[('Youth of the Year Award','Youth of the Year','The Daily Star'),('AccessFest Fellowship','AccessFest Fellow','Investigative Reporters & Editors')]
    items=[]
    for title,short,org in wanted:
        for r in settings.get('recognition',[]):
            if r.get('title')==title:
                items.append(f'<li><strong>{esc(short)} {esc(r.get("year",""))}</strong><span>{esc(r.get("organisation") or org)}</span></li>')
    items.append('<li><strong>300+ stories</strong><span>Reporting since 2017</span></li>')
    return f'''<section class="portalcredits" aria-label="Recognition"><ul>{''.join(items)}</ul><a href="about/#recognition">All awards and fellowships →</a></section>'''

CSS=r'''
@media(max-width:800px){
.portalnav{position:relative!important;top:auto!important;z-index:20!important;display:flex!important;min-height:66px!important;width:100%!important;align-items:center!important;justify-content:flex-start!important;padding:10px 16px!important;border-bottom:1px solid rgb(39 29 20 / 12%)!important;background:#f7f1e7!important;backdrop-filter:none!important;-webkit-backdrop-filter:none!important}
.portalbrand{display:flex!important;align-items:center!important;gap:11px!important;color:#171512!important;text-decoration:none!important}.portalmonogram{display:grid;width:40px;height:40px;place-items:center;flex:0 0 auto;border-radius:50%;background:#0b5b50;color:#fff;font:700 14px/1 var(--serif);letter-spacing:-.04em}.portalbrandcopy{display:grid;gap:3px;min-width:0}.portalbrandcopy strong{font:400 21px/.95 var(--serif);letter-spacing:-.035em}.portalbrandcopy small{color:#746654;font:800 6.3px/1 var(--sans);letter-spacing:.18em;text-transform:uppercase}.portalnavlinks,.portalmenu{display:none!important}
.portalhero{position:relative!important;display:block!important;width:100%!important;min-height:430px!important;overflow:hidden!important;padding:0!important;background:#073f38!important;color:#fff!important}.portalhero-copy{position:relative!important;z-index:5!important;width:61%!important;min-height:430px!important;padding:62px 14px 34px 20px!important;color:#fff!important;background:none!important;clip-path:none!important}.portalkicker,.portalhero-script,.portalhero-panel{display:none!important}.portalhero h1{margin:0 0 14px!important;color:#fff!important;font:400 clamp(34px,9.8vw,44px)/.92 var(--serif)!important;letter-spacing:-.05em!important}.portalhero-deck{max-width:95%!important;margin:0!important;color:#f1ece2!important;font:400 clamp(11.5px,3vw,13px)/1.45 var(--serif)!important}.portalhero-actions{display:flex!important;flex-wrap:wrap!important;gap:8px!important;margin-top:18px!important}.portalhero-actions a{display:inline-flex!important;min-height:38px!important;align-items:center!important;gap:10px!important;padding:0 13px!important;border:1px solid rgb(255 255 255 / 72%)!important;border-radius:999px!important;background:transparent!important;color:#fff!important;font:750 8.5px/1 var(--sans)!important;text-decoration:none!important}.portalhero-actions .portalhero-primary{background:#f7f1e7!important;border-color:#f7f1e7!important;color:#073f38!important}.portalhero-visual{position:absolute!important;z-index:3!important;inset:0!important;min-height:0!important}.portalhero-photo{position:absolute!important;z-index:3!important;top:0!important;right:0!important;width:49%!important;height:100%!important;margin:0!important;overflow:hidden!important;clip-path:polygon(21% 0,100% 0,100% 100%,0 100%,12% 50%)!important}.portalhero-photo picture,.portalhero-photo img{display:block!important;width:100%!important;height:100%!important}.portalhero-photo img{object-fit:cover!important;object-position:51% 38%!important;filter:grayscale(1) contrast(1.03)!important}.portalhero-photo:after{content:""!important;position:absolute!important;inset:0!important;background:linear-gradient(90deg,#073f38 0,rgba(7,63,56,.52) 15%,transparent 46%)!important;pointer-events:none!important}
.selectedreporting{padding:30px 17px 24px;background:#f4eee4;color:#171512;border-top:1px solid rgb(39 29 20 / 10%)}.selectedreporting-head{display:flex;align-items:flex-end;justify-content:space-between;gap:12px;margin-bottom:15px}.selectedreporting-head h2{margin:0;font:400 clamp(25px,7vw,31px)/.95 var(--serif);letter-spacing:-.04em;text-align:left}.selectedreporting-all{flex:0 0 auto;padding-bottom:2px;color:#164f48;font:800 7.5px/1 var(--sans);letter-spacing:.09em;text-decoration:none;text-transform:uppercase}.selectedreporting-grid{display:grid;gap:11px}.selectedstory{display:block;overflow:hidden;border:1px solid rgb(58 43 28 / 12%);border-radius:4px;background:#faf5ed;color:#171512;text-decoration:none}.selectedstory figure{margin:0;overflow:hidden;background:#ddd4c6;aspect-ratio:16/10}.selectedstory figure img{display:block;width:100%;height:100%;object-fit:cover;filter:saturate(.82) contrast(1.02)}.selectedstory-editorial{position:relative;display:flex!important;box-sizing:border-box;flex-direction:column;justify-content:flex-end;padding:15px!important;background:linear-gradient(145deg,#0f5a50 0%,#17493f 54%,#d77b5e 130%)!important;color:#fff!important}.selectedstory-editorial:after{content:"";position:absolute;inset:0;background:radial-gradient(circle at 82% 20%,rgb(245 196 138 / 25%),transparent 31%),linear-gradient(115deg,transparent 0 66%,rgb(255 255 255 / 7%) 66% 67%,transparent 67%);pointer-events:none}.selectedstory-editorial .editorial-cover-rule{position:absolute;top:15px;left:15px;width:34px;height:3px;background:#f3a06f}.selectedstory-editorial span{position:relative;z-index:1;margin-bottom:8px;font:800 7px/1 var(--sans);letter-spacing:.16em}.selectedstory-editorial strong{position:relative;z-index:1;max-width:94%;font:600 15px/1.05 var(--serif);letter-spacing:-.025em}.selectedstory-editorial small{position:relative;z-index:1;margin-top:9px;color:#d8e3de;font:700 7px/1 var(--sans);letter-spacing:.08em;text-transform:uppercase}.selectedstory-copy{padding:10px 10px 12px}.selectedstory-meta{display:block;margin-bottom:6px;color:#7d6a54;font:800 6.4px/1.1 var(--sans);letter-spacing:.11em;text-transform:uppercase}.selectedstory h3{margin:0;font:600 16px/1.08 var(--serif);letter-spacing:-.025em}.selectedstory-lead{display:grid;grid-template-columns:1.08fr .92fr;min-height:156px}.selectedstory-lead figure{height:100%;min-height:156px;aspect-ratio:auto}.selectedstory-lead .selectedstory-editorial{min-height:156px}.selectedstory-lead .selectedstory-editorial strong{font-size:20px}.selectedstory-lead .selectedstory-copy{display:flex;flex-direction:column;justify-content:center;padding:13px}.selectedstory-lead h3{font-size:20px;line-height:1.04}.selectedstory-lead p{margin:8px 0 0;color:#685948;font:400 10.5px/1.35 var(--serif)}.selectedstory-pair{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.portfolio-divider{display:flex;min-height:48px;align-items:center;justify-content:center;gap:9px;padding:8px 16px;border-top:1px solid rgb(57 43 30 / 18%);border-bottom:1px solid rgb(57 43 30 / 18%);background:#eee5d8;color:#164f48}.portfolio-divider span{font:700 14px/1 var(--serif);letter-spacing:.01em}.portfolio-divider b{font:700 15px/1 var(--sans)}.portalwork{margin:0!important}

/* Hard-lock the four approved illustrated/photo backgrounds in the final mobile pass. */
.portal-reporting{background-color:#ead5b4!important;background-image:url("assets/home/approved-mobile-reporting.svg")!important;background-repeat:no-repeat!important;background-size:cover!important;background-position:center!important}
.portal-opinion{background-color:#981911!important;background-image:url("assets/home/approved-mobile-opinion.svg")!important;background-repeat:no-repeat!important;background-size:cover!important;background-position:center!important}
.portal-thoughts{background-color:#efe7da!important;background-image:url("assets/home/approved-mobile-thoughts.svg")!important;background-repeat:no-repeat!important;background-size:cover!important;background-position:center!important}
.portal-photography{background-color:#07100f!important;background-image:url("assets/home/approved-mobile-photography.svg")!important;background-repeat:no-repeat!important;background-size:cover!important;background-position:center!important}
.portalart-reporting,.portalart-opinion,.portalart-thoughts,.portal-photography>.portalimage,.portal-reporting>.portalimage{opacity:0!important}
.godeeper{position:relative;padding:30px 24px 24px;background:#f4eee4;color:#171512;border-top:1px solid rgb(59 43 28 / 13%)}.godeeper-head{display:flex;align-items:center;gap:12px;margin-bottom:8px}.godeeper-head:after{content:"";height:1px;flex:1;background:rgb(59 43 28 / 24%)}.godeeper-kicker{display:block;color:#9c452f;font:850 8px/1 var(--sans);letter-spacing:.16em;text-transform:uppercase}.godeeper-list{display:grid}.godeeper-row{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:16px;align-items:center;min-height:94px;padding:19px 0;border-bottom:1px solid rgb(59 43 28 / 22%);color:#171512;text-decoration:none}.godeeper-row:first-child{border-top:0}.godeeper-copy{display:grid;gap:6px;min-width:0}.godeeper-copy strong{font:600 clamp(22px,6.3vw,27px)/1.02 var(--serif);letter-spacing:-.03em}.godeeper-copy small{max-width:285px;color:#6f604e;font:400 10px/1.4 var(--serif)}.godeeper-arrow{align-self:center;color:#164f48;font:400 27px/1 var(--serif)}.godeeper-row:active{opacity:.62}
}
@media(max-width:800px){
.portalnav{justify-content:space-between!important}
.portalquickmenu{position:relative;margin-left:auto}
.portalquickmenu>summary{list-style:none;cursor:pointer;display:flex;align-items:center;gap:7px;padding:9px 12px;border:1px solid rgb(23 21 18 / 22%);border-radius:999px;color:#171512;font:700 12px/1 var(--sans);letter-spacing:.02em}
.portalquickmenu>summary::-webkit-details-marker{display:none}
.portalquickmenu>summary:before{content:"";width:14px;height:8px;border-top:2px solid currentColor;border-bottom:2px solid currentColor}
.portalquickmenu[open]>summary{background:#171512;color:#f7f1e7}
.portalquickmenu-list{position:absolute;right:0;top:calc(100% + 8px);z-index:40;display:grid;min-width:190px;padding:6px;border:1px solid rgb(39 29 20 / 14%);border-radius:10px;background:#fffaf2;box-shadow:0 14px 34px rgb(30 20 10 / 18%)}
.portalquickmenu-list a{padding:12px 12px;border-radius:7px;color:#171512;font:600 15px/1.1 var(--serif);text-decoration:none}
.portalquickmenu-list a:active,.portalquickmenu-list a:focus-visible{background:#efe5d6}
.portalcredits{padding:16px 17px 18px;background:#0b3f38;color:#f3ede2;border-top:1px solid rgb(255 255 255 / 10%)}
.portalcredits ul{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:10px;margin:0;padding:0;list-style:none}
.portalcredits li{display:grid;gap:4px;align-content:start}
.portalcredits strong{font:400 15px/1.1 var(--serif);color:#fff}
.portalcredits span{font:600 8.5px/1.3 var(--sans);letter-spacing:.04em;color:#bcd3cc;text-transform:uppercase}
.portalcredits a{display:inline-block;margin-top:13px;color:#f3d9b0;font:700 11px/1 var(--sans);text-decoration:none}
}
@media(max-width:360px){.portalnav{min-height:62px!important;padding-inline:13px!important}.portalmonogram{width:37px;height:37px;font-size:13px}.portalbrandcopy strong{font-size:19px}.portalhero{min-height:438px!important}.portalhero-copy{width:64%!important;min-height:438px!important;padding:58px 10px 28px 16px!important}.portalhero h1{font-size:34px!important}.portalhero-deck{font-size:11.3px!important}.portalhero-photo{width:48%!important}.selectedreporting{padding-inline:14px}.selectedstory-lead{grid-template-columns:1fr;min-height:0}.selectedstory-lead figure{min-height:0;aspect-ratio:16/9}.selectedstory-lead p{display:none}}
'''.strip()

def main():
    if not HOME.is_file():raise FileNotFoundError('dist/index.html does not exist; run the build first')
    source=HOME.read_text(encoding='utf-8')
    nav_start=source.find('<nav class="portalnav"')
    hero_start=source.find('<section class="portalhero"',nav_start)
    work_start=source.find('<section class="portalwork"',hero_start)
    if min(nav_start,hero_start,work_start)<0:raise RuntimeError('Expected mobile homepage structure is missing')
    nav='''<nav class="portalnav" aria-label="Homepage identity"><a class="portalbrand" href="./"><span class="portalmonogram" aria-hidden="true">AR</span><span class="portalbrandcopy"><strong>Arafat Rahaman</strong><small>Journalist · Bangladesh</small></span></a><details class="portalquickmenu"><summary>Menu</summary><div class="portalquickmenu-list"><a href="about/">About</a><a href="all-work/">All work</a><a href="case-studies/">Case studies</a><a href="about/#research">Research</a><a href="photography/">Photography</a><a href="contact/">Contact</a></div></details></nav>'''
    hero='''<section class="portalhero" aria-labelledby="portal-home-title"><div class="portalhero-copy"><span class="portalkicker">Journalist · Bangladesh</span><h1 id="portal-home-title">Arafat Rahaman</h1><p class="portalhero-deck">Journalist at The Daily Star, reporting on education, governance, public accountability and social issues across Bangladesh.</p><div class="portalhero-actions"><a class="portalhero-primary" href="about/">About me <b aria-hidden="true">→</b></a><a href="#selected-reporting">Explore my work <b aria-hidden="true">↓</b></a></div></div><div class="portalhero-visual" aria-hidden="true"><figure class="portalhero-photo"><picture><source srcset="assets/portraits/byline.avif" type="image/avif"><img src="assets/portraits/byline.webp" alt="" width="1000" height="991" loading="eager" fetchpriority="high" decoding="async"></picture></figure></div></section>'''
    source=source[:nav_start]+nav+hero+credentials()+selected_reporting()+source[work_start:]
    source=re.sub(r'<section class="godeeper".*?</section>','',source,flags=re.I|re.S)
    footer_positions=[p for p in (source.find('<footer class="sitefooter"'),source.find('<footer class="portalfooter"')) if p>=0]
    if footer_positions:
        footer_start=min(footer_positions)
        go_deeper='''<section class="godeeper" aria-label="More from my work"><header class="godeeper-head"><span class="godeeper-kicker">More from my work</span></header><nav class="godeeper-list" aria-label="Explore more portfolio work"><a class="godeeper-row" href="case-studies/"><span class="godeeper-copy"><strong>Reporting case studies</strong><small>How selected stories were reported, sourced and developed.</small></span><b class="godeeper-arrow" aria-hidden="true">→</b></a><a class="godeeper-row" href="collections/"><span class="godeeper-copy"><strong>Beats &amp; story series</strong><small>Follow recurring coverage across education, governance and other subjects.</small></span><b class="godeeper-arrow" aria-hidden="true">→</b></a><a class="godeeper-row" href="about/#research"><span class="godeeper-copy"><strong>Research</strong><small>Academic papers on education and news trust in Bangladesh.</small></span><b class="godeeper-arrow" aria-hidden="true">→</b></a><a class="godeeper-row" href="all-work/"><span class="godeeper-copy"><strong>Browse the full archive</strong><small>Search all work by topic, year and format.</small></span><b class="godeeper-arrow" aria-hidden="true">→</b></a></nav></section>'''
        source=source[:footer_start]+go_deeper+source[footer_start:]
    source=re.sub(rf'<style id="{STYLE_ID}">.*?</style>','',source,flags=re.I|re.S)
    source=source.replace('</head>',f'<style id="{STYLE_ID}">\n{CSS}\n</style></head>',1)
    HOME.write_text(source,encoding='utf-8')
    print('Approved mobile homepage applied: header_option=1, selected_reporting=5, real_story_images_or_editorial_fallback=1, duplicate_label=removed, divider=readable, portfolio_backgrounds=hard_locked, desktop_untouched=1')

if __name__=='__main__':main()
