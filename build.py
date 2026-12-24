#!/usr/bin/env python3
"""Genereaza site-ul VestInfo din stiri.json. Rulare: python3 build.py"""
import json, html, re, shutil, os
from pathlib import Path
from datetime import datetime
from urllib.parse import quote
R=Path(__file__).resolve().parent; OUT=R/"public"
SITE="https://vestinfo-site.pages.dev"
E=lambda s:html.escape(s,quote=True)
LUNI="ianuarie februarie martie aprilie mai iunie iulie august septembrie octombrie noiembrie decembrie".split()
def data(s):
    d=datetime.fromisoformat(s); return f"{d.day} {LUNI[d.month-1]} {d.year}, {d:%H:%M}"
base=(R/"sablon.html").read_text(encoding="utf-8")
news=sorted(json.loads((R/"stiri.json").read_text(encoding="utf-8")),key=lambda n:n["data"],reverse=True)
for n in news:
    assert re.fullmatch(r"[a-z0-9-]+",n["slug"]),n["slug"]
    assert (R/"img/stiri"/n["poza"]).exists(),n["poza"]
assert len({n["slug"] for n in news})==len(news)
shutil.rmtree(OUT,ignore_errors=True); shutil.copytree(R/"img",OUT/"img"); (OUT/"stiri").mkdir()

def card(n,pre="",h="h3"):
    return f'''<a class="card" data-tag="{E(n["tag"])}" href="{pre}stiri/{n["slug"]}.html"><span class="im"><img src="{pre}img/stiri/{n["poza"]}" alt="" loading="lazy" width="1080" height="607"></span>
<span class="ct"><span class="meta"><b>{E(n["tag"])}</b><time datetime="{n["data"]}">{data(n["data"])}</time></span><{h}>{E(n["titlu"])}</{h}></span></a>'''
def slides(ns):
    S="".join(f'''<article class="sl{" on" if i==0 else ""}" id="sl{i}"{"" if i==0 else " inert"}><div class="ph"><span><img src="img/stiri/{n["poza"]}" alt="" width="1080" height="607"{"" if i==0 else ' loading="lazy"'}></span></div>
<div class="wrap"><div class="tx"><div class="meta"><b>{E(n["tag"])}</b><time datetime="{n["data"]}">{data(n["data"])}</time></div><h2><a href="stiri/{n["slug"]}.html">{E(n["titlu"])}</a></h2><a class="btn red" href="stiri/{n["slug"]}.html" aria-hidden="true" tabindex="-1">Citește știrea</a></div></div></article>''' for i,n in enumerate(ns))
    T="".join(f'<button type="button" class="tb{" on" if i==0 else ""}" data-i="{i}" aria-label="Știrea {i+1}: {E(n["titlu"])}"{' aria-current="true"' if i==0 else ""}><i></i><span>{E(n["titlu"])}</span></button>' for i,n in enumerate(ns))
    return f'''<section class="show" id="acasa" aria-label="Cele mai noi știri"><h1 class="vh">VestInfo: știri din Caraș-Severin și din țară</h1><div class="stage">{S}</div>
<div class="bar"><div class="wrap"><div class="tabs">{T}</div><div class="ctl"><button type="button" id="sp" aria-label="Știrea anterioară"><svg viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7"/></svg></button><button type="button" id="sx" aria-label="Oprește derularea"><svg viewBox="0 0 24 24"><path d="M9 6v12M15 6v12"/></svg></button><button type="button" id="sn" aria-label="Știrea următoare"><svg viewBox="0 0 24 24"><path d="M9 5l7 7-7 7"/></svg></button></div></div></div></section>
<div class="next" id="next" hidden><div class="wrap"><span id="nt"></span><a href="#trimite">Ai văzut ceva? Dă de veste</a></div></div>'''
SHOWCSS='''<style>
.show{--n:#0b1326;background:var(--n);color:#fff;position:relative;overflow:hidden}
.stage{display:grid}.sl{grid-area:1/1;position:relative;opacity:0;visibility:hidden;transition:opacity .5s,visibility 0s .5s}
.sl.on{opacity:1;visibility:visible;transition:opacity .5s}
.sl .wrap{position:relative;min-height:clamp(420px,46vw,560px);display:flex;align-items:center;padding-top:40px;padding-bottom:40px}
.sl .ph{position:absolute;inset:0 0 0 38%;background:var(--red);clip-path:polygon(24% 0,100% 0,100% 100%,0 100%)}
.sl .ph img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transform:scale(1.37);transform-origin:100% 100%}.sl .ph span{position:absolute;inset:0;overflow:hidden;clip-path:polygon(calc(24% + 26px) 0,100% 0,100% 100%,26px 100%)}
.tx{width:min(47%,560px)}.tx .meta{color:#c3c9dc;font-size:15px}.tx .meta b{background:var(--red);color:#fff;padding:3px 10px;border-radius:4px}
.tx h2{font-size:clamp(28px,3.9vw,52px);font-weight:800;line-height:1.08;letter-spacing:-.01em;margin:16px 0 26px;text-wrap:balance}
.tx h2 a{text-decoration:none}.tx h2 a:hover{text-decoration:underline;text-decoration-thickness:3px;text-underline-offset:5px}
.show .btn{--focus:#fff}.show a:focus-visible,.show button:focus-visible{outline-color:#fff}
.bar{position:relative;background:#111c36}.bar .wrap{display:flex;align-items:stretch;gap:20px}
.tabs{flex:1;display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:14px}
.tb{all:unset;box-sizing:border-box;cursor:pointer;padding:0 0 14px;font:500 14px/1.35 Inter,sans-serif;color:#aeb6cd}
.tb i{display:block;height:4px;margin-bottom:12px;background:rgba(255,255,255,.18);overflow:hidden}
.tb i::after{content:"";display:block;height:100%;background:var(--red);transform:scaleX(0);transform-origin:0 0}
.tb.on i::after{transform:none}.play .tb.on i::after{animation:pg 7s linear}@keyframes pg{from{transform:scaleX(0)}}
.tb span{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}.tb.on,.tb:hover{color:#fff}
.ctl{display:flex;align-items:center}.ctl button{width:44px;height:44px;border:0;background:none;color:#fff;cursor:pointer;border-radius:6px;padding:10px}.ctl button:hover{background:rgba(255,255,255,.14)}
.ctl svg{display:block;width:24px;height:24px;fill:none;stroke:currentColor;stroke-width:2.4;stroke-linecap:round;stroke-linejoin:round}
.next{background:var(--card);border-bottom:1px solid var(--line);font-weight:500}.next .wrap{display:flex;flex-wrap:wrap;gap:4px 24px;justify-content:space-between;padding-top:13px;padding-bottom:13px}.next a{color:var(--rt);font-weight:600}
@media(max-width:820px){.sl{display:flex;flex-direction:column}.sl .ph{position:relative;inset:auto;aspect-ratio:16/10;clip-path:polygon(0 0,100% 0,100% 82%,0 100%)}.sl .ph span{clip-path:polygon(0 0,100% 0,100% 78%,0 95%)}
.sl .wrap{width:100%;min-height:0;flex:1;align-items:flex-start;padding-top:14px;padding-bottom:24px}.tx{width:100%}.tx h2{margin:12px 0 18px;font-size:clamp(25px,7vw,36px)}
.bar .wrap{align-items:center;gap:10px}.tabs{gap:6px}.tb{padding:20px 0}.tb i{margin:0}.tb span{display:none}}
</style>'''
SHOWJS='''<script>
{const S=[...document.querySelectorAll('.sl')],T=[...document.querySelectorAll('.tb')],R=document.querySelector('.show'),X=document.getElementById('sx');
if(S.length>1){let c=0,t,stop=matchMedia('(prefers-reduced-motion:reduce)').matches,hold=false;
const run=()=>{clearTimeout(t);const p=!stop&&!hold&&!document.hidden;R.classList.toggle('play',p);if(p)t=setTimeout(()=>go(c+1),7000)};
const go=n=>{c=(n+S.length)%S.length;S.forEach((e,i)=>{e.classList.toggle('on',i==c);e.inert=i!=c});T.forEach((e,i)=>{e.classList.toggle('on',i==c);i==c?e.setAttribute('aria-current','true'):e.removeAttribute('aria-current')});R.classList.remove('play');void R.offsetWidth;run()};
const ic=()=>{X.setAttribute('aria-label',stop?'Pornește derularea':'Oprește derularea');X.querySelector('path').setAttribute('d',stop?'M8 5l11 7-11 7z':'M9 6v12M15 6v12')};
T.forEach(b=>b.onclick=()=>go(+b.dataset.i));document.getElementById('sn').onclick=()=>go(c+1);document.getElementById('sp').onclick=()=>go(c-1);X.onclick=()=>{stop=!stop;ic();run()};
R.addEventListener('mouseenter',()=>{hold=true;run()});R.addEventListener('mouseleave',()=>{hold=false;run()});R.addEventListener('focusin',e=>{if(e.target.matches(':focus-visible')){hold=true;run()}});R.addEventListener('focusout',()=>{hold=false;run()});
document.addEventListener('visibilitychange',run);let x0,y0;const G=document.querySelector('.stage');G.addEventListener('touchstart',e=>{x0=e.touches[0].clientX;y0=e.touches[0].clientY},{passive:true});G.addEventListener('touchend',e=>{const d=e.changedTouches[0].clientX-x0,v=e.changedTouches[0].clientY-y0;if(Math.abs(d)>45&&Math.abs(d)>Math.abs(v)*1.5)go(c+(d<0?1:-1))},{passive:true});ic();run()}else document.querySelector('.bar').hidden=true;
const p=Object.fromEntries(new Intl.DateTimeFormat('en-GB',{timeZone:'Europe/Bucharest',weekday:'short',hour:'2-digit',minute:'2-digit',hourCycle:'h23'}).formatToParts(new Date()).map(x=>[x.type,x.value])),w=['Mon','Tue','Wed','Thu','Fri','Sat','Sun'].indexOf(p.weekday),h=[12,15,18].find(h=>h>+p.hour);
document.getElementById('nt').textContent='Următoarea știre: '+(w<5&&h?'azi la '+h+':00':w<4||w==6?'mâine la 12:00':'luni la 12:00');document.getElementById('next').hidden=false}
</script>'''
LISTJS='''<script>
{const C=[...document.querySelectorAll('.card')],F=document.getElementById('flt'),Q=document.getElementById('q'),O=document.getElementById('none'),n=s=>s.toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g,'');let t='';
const u=()=>{let k=0;C.forEach(c=>{const v=(!t||c.dataset.tag==t)&&n(c.textContent).includes(n(Q.value.trim()));c.hidden=!v;k+=v});O.hidden=k>0};
F.addEventListener('click',e=>{const b=e.target.closest('button');if(!b)return;t=b.dataset.t;F.querySelectorAll('button').forEach(x=>x.setAttribute('aria-pressed',x==b));u()});Q.addEventListener('input',u)}
</script>'''
CSS='''<style>
.news{padding:clamp(36px,5vw,64px) 0}
.news h2{font-size:clamp(28px,4vw,44px);font-weight:800;margin-bottom:22px}
:root{--rt:light-dark(#c9161f,#ff6b70)}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,300px),1fr));gap:26px 22px}[hidden]{display:none!important}
.card{display:flex;flex-direction:column;text-decoration:none}.im{display:block;overflow:hidden;border-radius:8px;background:var(--line);aspect-ratio:16/9;flex:none}
.card:hover h3{text-decoration:underline;text-decoration-thickness:2px;text-underline-offset:4px}
.im img{width:100%;height:100%;object-fit:cover;display:block;transform:scale(1.37);transform-origin:100% 100%}
.ct{display:block;padding:14px 0 0}.card h3{font-size:21px;line-height:1.22;font-weight:700}
.meta{display:flex;flex-wrap:wrap;gap:4px 12px;font-size:14px;color:var(--soft);margin-bottom:8px}.meta b{color:var(--rt)}
.all{margin-top:30px}
.tools{display:flex;flex-wrap:wrap;gap:14px;align-items:center;justify-content:space-between;margin-bottom:26px}.tools input{font:16px Inter,sans-serif;color:var(--ink);background:var(--card);border:1.5px solid var(--line);border-radius:8px;padding:10px 14px;min-height:46px;width:min(100%,300px)}
#flt{display:flex;flex-wrap:wrap;gap:8px}#flt button{font:600 15px Inter,sans-serif;min-height:44px;padding:0 16px;border:1.5px solid var(--line);border-radius:6px;background:var(--card);color:var(--ink);cursor:pointer}@media(max-width:600px){#flt{flex-wrap:nowrap;overflow-x:auto;margin:0 -16px;padding:4px 16px;width:calc(100% + 32px);scrollbar-width:none}#flt button{flex:none}.tools input{width:100%}}
#flt button[aria-pressed=true]{background:light-dark(#0f1a33,#f3eee8);color:light-dark(#fff,#0b1326);border-color:transparent}
@media(max-width:600px){.home .cards{gap:0}.home .card{flex-direction:row;gap:14px;padding:16px 0;border-top:1px solid var(--line)}.home .im{width:118px;aspect-ratio:1}.home .im img{object-position:70% 50%}.home .ct{padding:0}.home .card h3{font-size:18px}}
.art{padding:clamp(24px,4vw,56px) 0}
.ag{max-width:760px;margin:0 auto}.ag figure{margin:0 0 24px}.ag figcaption{font-size:13px;color:var(--soft);margin-top:6px}

.ag img{width:100%;height:auto;border-radius:8px;display:block}
.art h1{font-size:clamp(28px,4vw,44px);font-weight:900;line-height:1.12;margin-bottom:18px}
.art .txt p{font-size:18px;line-height:1.65;max-width:65ch;margin:0 0 16px}
.back{display:inline-block;margin-bottom:18px;font-weight:600;padding:8px 0}
.shr{display:flex;flex-wrap:wrap;gap:10px;margin:26px 0}
.fol{border-top:1px solid var(--line);padding-top:20px}.fol p{margin:0 0 12px;font-weight:600}
</style>'''
def og(t,d,url,img,typ):
    return "".join(f'<meta property="og:{k}" content="{E(v)}">\n' for k,v in dict(title=t,description=d,url=url,image=img,type=typ,site_name="VestInfo",locale="ro_RO").items())+f'<meta name="description" content="{E(d)}">\n<meta name="twitter:card" content="summary_large_image">\n<link rel="canonical" href="{E(url)}">\n'
grid=lambda ns,pre="":'<div class="cards">'+"".join(card(n,pre) for n in ns)+"</div>"
gol='<p>Primele știri apar în curând.</p>'
# pagina principala
sec=f'<section class="news home" id="stiri"><div class="wrap"><h2>{"Mai multe știri" if len(news)>5 else "Ultimele știri"}</h2>{grid(news[5:5+max(3,min(9,(len(news)-5)//3*3))] if len(news)>5 else news) if news else gol}<a class="btn line all" href="stiri/">Toate știrile</a></div></section>'
idx=base.replace("<!--CSS-->",CSS+og("VestInfo – știri locale și naționale","Știri din Caraș-Severin și din toată țara, zilnic.",SITE+"/",SITE+"/img/news.jpg","website")).replace("<!--STIRI-->",sec).replace("<!--SLIDES-->",SHOWCSS+slides(news[:5])).replace("<!--SJS-->",SHOWJS)
(OUT/"index.html").write_text(idx,encoding="utf-8")
# pagini interioare: acelasi antet si subsol
head=base[:base.index("<!--HERO-->")]; foot=base[base.index("<!--FOOT-->"):base.index("<!--/FOOT-->")]
def inner(title,meta,body):
    p=(head+body+foot+'<script>document.getElementById("y").textContent=new Date().getFullYear();document.querySelectorAll("[data-copy]").forEach(b=>b.onclick=async()=>{try{await navigator.clipboard.writeText(location.href);b.textContent="Link copiat"}catch(e){b.textContent="Copiază din bara de adresă"}})</script></body></html>')
    p=p.replace("<!--CSS-->",CSS+meta); p=re.sub(r"<title>.*?</title>",lambda m:f"<title>{E(title)}</title>",p)
    p=re.sub(r'(src|href)="img/',r'\1="../img/',p); p=p.replace('href="stiri/"','href="../stiri/"'); return re.sub(r'href="#',r'href="../index.html#',p)
ico="VestInfo"
for n in news:
    url=f"{SITE}/stiri/{n['slug']}.html"; desc=n["text"][0]; desc=desc if len(desc)<=180 else desc[:177].rsplit(" ",1)[0]+"…"
    ld=json.dumps({"@context":"https://schema.org","@type":"NewsArticle","headline":n["titlu"],"datePublished":n["data"],"image":[f"{SITE}/img/stiri/{n['poza']}"],"publisher":{"@type":"Organization","name":"VestInfo"}},ensure_ascii=False).replace("<","\\u003c")
    alte=[m for m in news if m is not n][:3]
    body=f'''<main class="art"><div class="wrap"><div class="ag" style="margin-bottom:0"><a class="back" href="./">← Toate știrile</a></div>
<article class="ag"><figure><img src="../img/stiri/{n["poza"]}" alt="{E(n["titlu"])}" width="1080" height="607"><figcaption>Foto: {E(n["credit"])}</figcaption></figure>
<div class="txt"><div class="meta"><b>{E(n["tag"])}</b><time datetime="{n["data"]}">{data(n["data"])}</time></div><h1>{E(n["titlu"])}</h1>
{"".join(f"<p>{E(p)}</p>" for p in n["text"])}
<div class="shr"><a class="btn fbb" target="_blank" rel="noopener" href="https://www.facebook.com/sharer/sharer.php?u={quote(url,safe="")}">Distribuie pe Facebook</a><a class="btn line" target="_blank" rel="noopener" href="https://wa.me/?text={quote(n["titlu"]+" "+url,safe="")}">WhatsApp</a><button class="btn line" type="button" data-copy>Copiază linkul</button></div>
<div class="fol"><p>Vrei să afli primul? Urmărește VestInfo.</p><div class="cta" style="display:flex;flex-wrap:wrap;gap:10px"><a class="btn red" target="_blank" rel="noopener" href="https://www.facebook.com/VestInfo">Urmărește pe Facebook</a><a class="btn line" target="_blank" rel="noopener" href="https://www.instagram.com/vestinfo02">Instagram</a><a class="btn ttb" target="_blank" rel="noopener" href="https://www.tiktok.com/@vestinfo02">TikTok</a></div></div>
</div></article></div></main>
{f'<section class="news home"><div class="wrap"><h2>Mai multe știri</h2>{grid(alte,"../")}</div></section>' if alte else ""}'''
    (OUT/"stiri"/f"{n['slug']}.html").write_text(inner(n["titlu"]+" | VestInfo",og(n["titlu"],desc,url,f"{SITE}/img/stiri/{n['poza']}","article")+f'<script type="application/ld+json">{ld}</script>',body),encoding="utf-8")
from collections import Counter
tags="".join(f'<button type="button" data-t="{E(t)}" aria-pressed="false">{E(t)}</button>' for t,_ in Counter(n["tag"] for n in news).most_common(8))
(OUT/"stiri/index.html").write_text(inner("Toate știrile | VestInfo",og("Toate știrile | VestInfo","Toate știrile publicate de VestInfo.",SITE+"/stiri/",SITE+"/img/news.jpg","website"),f'<main class="news home"><div class="wrap"><h1 style="font-size:clamp(30px,4vw,46px);margin-bottom:22px">Toate știrile</h1><div class="tools"><div id="flt" role="group" aria-label="Alege localitatea"><button type="button" data-t="" aria-pressed="true">Toate</button>{tags}</div><input id="q" type="search" placeholder="Caută o știre" aria-label="Caută o știre"></div>{grid(news,"../") if news else gol}<p id="none" hidden>Nicio știre găsită. Încearcă alt cuvânt sau alege „Toate”.</p></div></main>{LISTJS}'),encoding="utf-8")
urls=[SITE+"/",SITE+"/stiri/"]+[f"{SITE}/stiri/{n['slug']}.html" for n in news]
(OUT/"sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+"".join(f"<url><loc>{u}</loc></url>" for u in urls)+"</urlset>")
(OUT/"robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
print(len(news),"stiri")
