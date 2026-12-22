#!/usr/bin/env python3
"""Give the e-paper view a print-newspaper look.

Runs near the end of the deploy, after colourful_site.py. It appends a style and a small
script to dist/epaper.css and dist/epaper.js (loaded only when someone opens the e-paper view):
newspaper masthead, dateline strip, big serif headline, justified columns with rules, drop cap,
black-and-white photo, and a pull quote repeated from the story. On phones it shows as one
readable column. Running it twice changes nothing.
"""
from pathlib import Path

DIST = Path(__file__).resolve().parent.parent / 'dist'
MARK = '/* print-newspaper e-paper */'

NOISE = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='2' stitchTiles='stitch'/%3E%3CfeColorMatrix values='0 0 0 0 .35 0 0 0 0 .3 0 0 0 0 .22 0 0 0 .09 0'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E"
D = '#epaper-dialog'
PRINT_CSS = r"""
#D{background:#2b2926;color:#efe9dc;border-radius:6px}
#D .epaper-toolbar{background:#151412;border-bottom:1px solid #3a3733}
#D .epaper-toolbar-title strong{font:700 15px/1 Georgia,"Times New Roman",serif;letter-spacing:.01em;text-transform:none}
#D .epaper-toolbar-title span{font:italic 400 11px/1.2 Georgia,serif;color:#a9a397}
#D .epaper-tools button{border-radius:2px;border:1px solid #5a554d;background:transparent;font:700 10.5px/1 Georgia,serif;letter-spacing:.06em;text-transform:uppercase;color:#efe9dc;padding:0 10px;transition:background .2s,transform .15s}
#D .epaper-tools button:hover{background:#efe9dc;color:#151412}
#D .epaper-tools button:active{transform:scale(.94)}
#D .epaper-viewport{background:#2b2926 radial-gradient(ellipse at 50% 0,#3b3833,#22201d 75%)}
#D .epaper-sheet{position:relative;background:#eee8da url("NOISE");color:#1a1916;border:0;padding:16px 26px 30px;box-shadow:0 1px 0 #d6cfbf,0 22px 50px rgb(0 0 0 / 50%)}
#D .epaper-sheet::after{content:"arafatrahaman.com  \2022  E-paper  \2022  Page 1";display:block;margin-top:14px;padding-top:5px;border-top:1px solid #1a1916;font:700 7px/1 Georgia,serif;letter-spacing:.16em;text-transform:uppercase;text-align:center}
#D .epaper-nameplate{display:grid;grid-template-columns:1fr auto 1fr;align-items:center;gap:14px;padding:4px 0 6px;border-bottom:0}
#D .epaper-nameplate::before{content:"Journalist\A The Daily Star";white-space:pre;justify-self:start;padding:5px 8px;border:1px solid #1a1916;font:700 7px/1.35 Georgia,serif;letter-spacing:.1em;text-transform:uppercase;text-align:center}
#D .epaper-nameplate>div{justify-items:center;text-align:center}
#D .epaper-nameplate strong{font:900 46px/.9 "Times New Roman",Georgia,serif;letter-spacing:-.02em}
#D .epaper-nameplate span{margin-top:4px;font:italic 400 9px/1 Georgia,serif;letter-spacing:.04em;text-transform:none}
#D .epaper-nameplate>b{justify-self:end;padding:5px 8px;border:1px solid #1a1916;font:700 7px/1.35 Georgia,serif;letter-spacing:.14em;text-align:center}
#D .epaper-strip{justify-content:center;gap:0;padding:4px 0;border-top:3px double #1a1916;border-bottom:1px solid #1a1916;font:700 7px/1 Georgia,serif;letter-spacing:.14em}
#D .epaper-strip span+span::before{content:"\2022";margin:0 12px}
#D .epaper-lead{padding:12px 0 10px;border-bottom:2px solid #1a1916}
#D .epaper-section{display:inline-block;margin-bottom:7px;padding:3px 6px;background:#1a1916;color:#eee8da;font:700 7px/1 Georgia,serif;letter-spacing:.16em}
#D .epaper-lead h2{max-width:none;font:900 52px/.92 "Times New Roman",Georgia,serif;letter-spacing:-.025em}
#D .epaper-lead>p{max-width:760px;margin-top:8px;font:italic 400 15px/1.28 Georgia,serif;color:#2e2c27}
#D .epaper-byline{display:inline-block;margin-top:9px;padding:4px 0;border-top:1px solid #1a1916;border-bottom:1px solid #1a1916;font:700 7.5px/1 Georgia,serif;letter-spacing:.14em}
#D .epaper-topgrid{gap:16px;margin-top:12px;grid-template-columns:minmax(0,1fr) minmax(0,1.1fr)}
#D .epaper-intro,#D .epaper-columns{font:400 11.6px/1.36 Georgia,"Times New Roman",serif;color:#1a1916;column-rule:1px solid #8e877a;text-align:justify;hyphens:auto}
#D .epaper-intro p,#D .epaper-columns p{margin:0;text-indent:1.1em}
#D .epaper-intro p:first-child{text-indent:0}
#D .epaper-intro p:first-child::first-line{font-variant:small-caps;letter-spacing:.03em}
#D .epaper-intro p:first-child:first-letter{float:left;margin:.04em .08em 0 0;font:900 3.6em/.78 "Times New Roman",Georgia,serif}
#D .epaper-columns{margin-top:12px;padding-top:10px;border-top:1px solid #1a1916}
#D .epaper-columns p:has(>strong:only-child){margin:.8em 0 .45em;padding:3px 0;border-top:1px solid #1a1916;border-bottom:1px solid #1a1916;break-inside:avoid;text-indent:0;text-align:center;font-size:10.5px;letter-spacing:.12em;break-after:avoid}
#D .epaper-topgrid>.cover img{filter:grayscale(1) contrast(1.12) brightness(1.03);max-height:300px}
#D .epaper-topgrid>.cover{position:relative}
#D .epaper-topgrid>.cover figcaption:empty{display:none}
@media(min-width:801px){#D .epaper-topgrid>.cover{align-self:stretch;display:flex;flex-direction:column}#D .epaper-topgrid>.cover img{flex:1 1 auto;height:0;min-height:220px;max-height:none!important;object-fit:cover}#D .epaper-topgrid>.cover::before{height:100%}}
#D .epaper-topgrid>.cover::before{content:"";position:absolute;left:0;right:0;top:0;height:min(300px,calc(100% - 18px));background:radial-gradient(rgb(0 0 0 / 18%) .6px,transparent .9px) 0 0/3px 3px;mix-blend-mode:multiply;pointer-events:none}
#D .epaper-topgrid>.cover figcaption{padding-top:4px;border-bottom:1px solid #8e877a;padding-bottom:4px;font:italic 400 8px/1.3 Georgia,serif;color:#3a3732}
#D .ep-pull{break-inside:avoid;margin:.7em 0 .8em;padding:7px 0;border-top:3px double #1a1916;border-bottom:1px solid #1a1916;font:italic 700 14.5px/1.2 Georgia,serif;text-align:left;text-indent:0!important}
@keyframes epLift{from{opacity:0;transform:perspective(1400px) translateY(26px) rotateX(6deg)}to{opacity:1;transform:none}}
@keyframes epFade{from{opacity:0}to{opacity:1}}
#D[open]::backdrop{animation:epFade .3s ease-out}
#D .epaper-stage{animation:epLift .6s .08s cubic-bezier(.2,.8,.2,1) both;transform-origin:top center}
#D .epaper-sheet.ep-zoom{transition:transform .32s cubic-bezier(.2,.8,.2,1)}
@media(max-width:800px){
 #D .epaper-tools [data-epaper-fit],#D .epaper-tools [data-epaper-zoom-out],#D .epaper-tools [data-epaper-zoom-in]{display:none}
 #D .epaper-tools button{font-size:10px;min-height:32px}
 #D .epaper-viewport{display:block;padding:8px}
 #D .epaper-stage{width:100%!important;height:auto!important}
 #D .epaper-sheet{width:100%;transform:none!important;padding:12px 14px 20px}
 #D .epaper-sheet::after{font-size:8.5px}
 #D .epaper-nameplate{grid-template-columns:1fr;gap:6px}
 #D .epaper-nameplate::before,#D .epaper-nameplate>b{display:none}
 #D .epaper-nameplate strong{font-size:34px}
 #D .epaper-nameplate span{font-size:11px}
 #D .epaper-strip{font-size:8.5px;flex-wrap:wrap}
 #D .epaper-strip span+span::before{margin:0 7px}
 #D .epaper-section{font-size:9px}
 #D .epaper-lead h2{font-size:31px;line-height:1}
 #D .epaper-lead>p{font-size:16px;line-height:1.35}
 #D .epaper-byline{font-size:9.5px;line-height:1.3}
 #D .epaper-topgrid{grid-template-columns:1fr}
 #D .epaper-topgrid>.cover{order:-1}
 #D .epaper-topgrid>.cover figcaption{font-size:11px}
 #D .epaper-intro,#D .epaper-columns{column-count:1;font-size:16px;line-height:1.55;text-align:left;hyphens:manual}
 #D .epaper-columns p:has(>strong:only-child){font-size:13px}
 #D .ep-pull{font-size:19px}
}
@media(prefers-reduced-motion:reduce){#D .epaper-stage,#D[open]::backdrop{animation:none}}
"""

PRINT_CSS = PRINT_CSS.replace('#D', D).replace('NOISE', NOISE)

PRINT_JS = r"""
(()=>{const d=document.getElementById('epaper-dialog');if(!d)return;
const t=d.querySelector('.epaper-toolbar-title');if(t){t.querySelector('strong').textContent='E-paper';t.querySelector('span').textContent='Print edition'}
const cols=d.querySelector('.epaper-columns');
if(cols&&!cols.querySelector('.ep-pull')){const ps=[...cols.querySelectorAll('p')];
 const q=ps.find(p=>/^[\u201c"]/.test(p.textContent.trim())&&p.textContent.length>50&&p.textContent.length<260);
 if(q&&ps.length>6){const m=/^[\u201c"]([^\u201d"]+)[\u201d"]/.exec(q.textContent.trim());if(m){const b=document.createElement('blockquote');b.className='ep-pull';b.setAttribute('aria-hidden','true');b.textContent='\u201c'+m[1].trim().replace(/[,;:\s]+$/,'').replace(/([^.!?])$/,'$1.')+'\u201d';const qi=ps.indexOf(q);let ai=qi<ps.length/2?Math.min(ps.length-2,qi+Math.max(6,Math.floor(ps.length/3))):Math.max(1,qi-Math.max(6,Math.floor(ps.length/3)));if(Math.abs(ai-qi)>=4)ps[ai].after(b)}}}
let zt;d.addEventListener('click',e=>{const s=d.querySelector('.epaper-sheet');if(s&&e.target.closest&&e.target.closest('[data-epaper-zoom-in],[data-epaper-zoom-out],[data-epaper-fit]')){s.classList.add('ep-zoom');clearTimeout(zt);zt=setTimeout(()=>s.classList.remove('ep-zoom'),400)}},true);
})();
"""


def main() -> None:
    css, js, port = DIST / 'epaper.css', DIST / 'epaper.js', DIST / 'portfolio.js'
    if not css.is_file() or not js.is_file():
        print('E-paper print style: no e-paper files, skipped')
        return
    text = css.read_text(encoding='utf-8')
    if MARK not in text:
        css.write_text(text + '\n' + MARK + '\n' + PRINT_CSS, encoding='utf-8')
    text = js.read_text(encoding='utf-8')
    if MARK not in text:
        js.write_text(text + '\n' + MARK + '\n' + PRINT_JS, encoding='utf-8')
    if port.is_file():
        text = port.read_text(encoding='utf-8')
        new = (text.replace("epaper.css?v='+assetVersion;", "epaper.css?v='+assetVersion+'.np1';")
                   .replace("epaper.js?v='+assetVersion;", "epaper.js?v='+assetVersion+'.np1';"))
        if new != text:
            port.write_text(new, encoding='utf-8')
    print('E-paper print style added')


if __name__ == '__main__':
    main()
