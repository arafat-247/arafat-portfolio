"""Motion for the menu bar: entrance, gliding highlight, animated phone menu, hide on scroll.

Appended to the colourful site.css and site.js by colourful_site.py. The look stays the same;
only movement is added, and nothing loops. Reduced-motion settings switch it off.
"""

MENU_CSS = r"""
/* ---- menu bar motion (same colours and layout) ---- */
@keyframes cxBarIn{from{transform:translateY(-100%)}to{transform:none}}
@keyframes cxRise{from{opacity:0;transform:translateY(-8px)}to{opacity:1;transform:none}}
@keyframes cxDot{0%{opacity:0;transform:translateY(-14px)}60%{opacity:1;transform:translateY(2px)}100%{transform:none}}
.cx-bar{animation:cxBarIn .5s cubic-bezier(.2,.8,.2,1) backwards;transition:box-shadow .25s,padding .25s,transform .38s cubic-bezier(.2,.8,.2,1)!important}
.cx-bar.cx-hide{transform:translateY(-110%)}
.cx-logo{display:inline-block;animation:cxRise .45s .12s backwards}
.cx-logo span{display:inline-block;animation:cxDot .6s .5s backwards}
.cx-logo:hover span{transform:translateY(-3px);transition:transform .2s}
.cx-links{position:relative}
.cx-links a,.cx-logo{white-space:nowrap}
.nb-nav a.nb-beyond{grid-column:1/-1}
@media(min-width:1000px) and (max-width:1079px){.cx-links a{padding:8px 8px!important;font-size:13px!important}}
.cx-links a{position:relative;z-index:1;animation:cxRise .4s backwards;background:transparent!important;transition:color .3s!important}
.cx-links a.cx-hot{color:var(--cx-teal)!important}
.cx-ind{position:absolute;z-index:0;top:0;height:100%;left:0;width:0;border-radius:999px;background:#eee7da;opacity:0;transition:left .4s cubic-bezier(.2,.8,.2,1),width .4s cubic-bezier(.2,.8,.2,1),opacity .25s}
.cx-menu>summary{transition:background .25s,transform .15s}
.cx-menu>summary:active{transform:scale(.95)}
.cx-menu>summary:before{display:none!important}
.cx-burger{position:relative;width:14px;height:10px}
.cx-burger i{position:absolute;left:0;width:14px;height:2px;border-radius:2px;background:currentColor;transition:transform .3s cubic-bezier(.2,.8,.2,1),top .3s}
.cx-burger i:first-child{top:0}.cx-burger i:last-child{top:8px}
.cx-menu[open]:not(.cx-closing) .cx-burger i:first-child{top:4px;transform:rotate(45deg)}
.cx-menu[open]:not(.cx-closing) .cx-burger i:last-child{top:4px;transform:rotate(-45deg)}
@keyframes cxPanelIn{from{opacity:0;transform:scale(.6) translateY(-8px)}to{opacity:1;transform:none}}
@keyframes cxPanelOut{from{opacity:1;transform:none}to{opacity:0;transform:scale(.85) translateY(-6px)}}
@keyframes cxLinkIn{from{opacity:0;transform:translateX(14px)}to{opacity:1;transform:none}}
.cx-menu-panel{transform-origin:top right;animation:cxPanelIn .42s cubic-bezier(.34,1.32,.64,1) both!important}
.cx-menu.cx-closing .cx-menu-panel{animation:cxPanelOut .2s ease-in forwards!important}
.cx-menu-panel a{animation:cxLinkIn .36s cubic-bezier(.2,.8,.2,1) backwards;transition:background .2s,transform .15s}
.cx-menu-panel a:active{transform:scale(.97)}
.cx-menu-panel a.cx-on{background:#ead2c6}
@media(prefers-reduced-motion:reduce){.cx-bar,.cx-logo,.cx-logo span,.cx-links a,.cx-menu-panel,.cx-menu-panel a{animation:none!important}.cx-ind,.cx-bar{transition:none!important}}
"""

MENU_JS = r"""
(()=>{'use strict';
const bar=document.querySelector('.cx-bar');if(!bar)return;
const reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
const sec=document.body.dataset.section||'';
const map={about:'about/',work:'all-work/',reporting:'reporting/',opinion:'opinion/',thoughts:'thoughts/',photography:'photography/','case-studies':'case-studies/',collections:'collections/',contact:'contact/',beyond:'beyond-the-newsroom/'};
const want=map[sec];
document.querySelectorAll('.cx-links a,.cx-menu-panel a').forEach(a=>{if(want&&(a.getAttribute('href')||'').endsWith(want))a.classList.add('cx-on')});
const nav=bar.querySelector('.cx-links');
if(nav){
 const links=[...nav.querySelectorAll('a')];
 links.forEach((a,i)=>a.style.animationDelay=(160+i*45)+'ms');
 const ind=document.createElement('span');ind.className='cx-ind';ind.setAttribute('aria-hidden','true');nav.prepend(ind);
 const home=links.find(a=>a.classList.contains('cx-on'));let cur=home;
 const go=a=>{cur=a;links.forEach(x=>x.classList.toggle('cx-hot',x===a));if(!a){ind.style.opacity=0;return}ind.style.opacity=1;ind.style.left=a.offsetLeft+'px';ind.style.width=a.offsetWidth+'px'};
 links.forEach(a=>{a.addEventListener('mouseenter',()=>go(a));a.addEventListener('focus',()=>go(a))});
 nav.addEventListener('mouseleave',()=>go(home));
 setTimeout(()=>go(home),reduce?0:700);
 addEventListener('resize',()=>go(cur),{passive:true});
}
const menu=bar.querySelector('.cx-menu');
if(menu){
 const sum=menu.querySelector('summary');
 sum.innerHTML='<span class="cx-burger" aria-hidden="true"><i></i><i></i></span><span class="cx-mlabel">Menu</span>';
 const label=sum.querySelector('.cx-mlabel');
 menu.querySelectorAll('.cx-menu-panel a').forEach((a,i)=>a.style.animationDelay=(60+i*32)+'ms');
 const close=()=>{if(!menu.open||menu.classList.contains('cx-closing'))return;label.textContent='Menu';
  if(reduce){menu.removeAttribute('open');return}
  menu.classList.add('cx-closing');setTimeout(()=>{menu.removeAttribute('open');menu.classList.remove('cx-closing')},200)};
 sum.addEventListener('click',e=>{if(menu.open){e.preventDefault();close()}});
 menu.addEventListener('toggle',()=>{if(menu.open)label.textContent='Close'});
 addEventListener('click',e=>{if(menu.open&&!menu.contains(e.target)){e.stopPropagation();close()}},true);
 addEventListener('keydown',e=>{if(e.key==='Escape')close()});
}
let last=scrollY;
addEventListener('scroll',()=>{const y=scrollY;if(menu&&menu.open){last=y;return}
 if(y>last+6&&y>160)bar.classList.add('cx-hide');else if(y<last-6||y<90)bar.classList.remove('cx-hide');last=y},{passive:true});
})();
"""
