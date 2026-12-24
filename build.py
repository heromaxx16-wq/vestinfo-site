#!/usr/bin/env python3
"""Genereaza site-ul VestInfo din stiri.json. Rulare: python3 build.py"""
import json, html, re, shutil, os
from pathlib import Path
from datetime import datetime
from urllib.parse import quote
R=Path(__file__).resolve().parent; OUT=R/"public"
SITE="https://heromaxx16-wq.github.io/vestinfo-site"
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
    return f'''<a class="card" href="{pre}stiri/{n["slug"]}.html"><img src="{pre}img/stiri/{n["poza"]}" alt="" loading="lazy" width="1080" height="607">
<span class="ct"><span class="meta"><b>{E(n["tag"])}</b><time datetime="{n["data"]}">{data(n["data"])}</time></span><{h}>{E(n["titlu"])}</{h}></span></a>'''
CSS='''<style>
.news{padding:clamp(36px,5vw,64px) 0}
.news h2{font-size:clamp(28px,4vw,44px);font-weight:800;margin-bottom:22px}
.cards{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,270px),1fr));gap:18px}
.card{display:flex;flex-direction:column;background:var(--card);border:1px solid var(--line);border-radius:18px;overflow:hidden;text-decoration:none}
.card:hover h3{color:var(--red)}.card:focus-visible{outline:3px solid var(--red);outline-offset:2px}
.card img{width:100%;height:auto;aspect-ratio:16/9;object-fit:cover;display:block}
.ct{display:block;padding:16px 18px 20px}.card h3{font-size:19px;line-height:1.25}
.meta{display:flex;flex-wrap:wrap;gap:4px 12px;font-size:14px;color:var(--soft);margin-bottom:8px}.meta b{color:var(--red)}
.all{margin-top:24px;background:var(--card);border:1.5px solid var(--line);color:var(--ink)}
@media(max-width:600px){.home .card{flex-direction:row}.home .card img{flex:0 0 112px;width:112px;min-height:112px;height:auto;aspect-ratio:auto;object-position:70% 50%}.home .ct{padding:12px 14px}.home .card h3{font-size:17px}}
.art{padding:clamp(24px,4vw,56px) 0}
.ag{max-width:760px;margin:0 auto}.ag figure{margin:0 0 24px}.ag figcaption{font-size:13px;color:var(--soft);margin-top:6px}
.ag img{width:100%;height:auto;border-radius:18px;display:block}
.art h1{font-size:clamp(28px,4vw,44px);font-weight:900;line-height:1.12;margin-bottom:18px}
.art .txt p{font-size:18px;line-height:1.65;max-width:65ch;margin:0 0 16px}
.back{display:inline-block;margin-bottom:18px;font-weight:600;padding:8px 0}
.fbx{background:#1877f2;color:#fff}.shr{display:flex;flex-wrap:wrap;gap:10px;margin:26px 0}
.fol{border-top:1px solid var(--line);padding-top:20px}.fol p{margin:0 0 12px;font-weight:600}
</style>'''
def og(t,d,url,img,typ):
    return "".join(f'<meta property="og:{k}" content="{E(v)}">\n' for k,v in dict(title=t,description=d,url=url,image=img,type=typ,site_name="VestInfo",locale="ro_RO").items())+f'<meta name="description" content="{E(d)}">\n<meta name="twitter:card" content="summary_large_image">\n<link rel="canonical" href="{E(url)}">\n'
grid=lambda ns,pre="":'<div class="cards">'+"".join(card(n,pre) for n in ns)+"</div>"
gol='<p>Primele știri apar în curând.</p>'
# pagina principala
sec=f'<section class="news home" id="stiri"><div class="wrap"><h2>Ultimele știri</h2>{grid(news[:8]) if news else gol}<a class="btn all" href="stiri/">Toate știrile</a></div></section>'
idx=base.replace("<!--CSS-->",CSS+og("VestInfo – știri locale și naționale","Știri din Caraș-Severin și din toată țara, zilnic.",SITE+"/",SITE+"/img/news.jpg","website")).replace("<!--STIRI-->",sec)
(OUT/"index.html").write_text(idx,encoding="utf-8")
# pagini interioare: acelasi antet si subsol
head=base[:base.index("<!--HERO-->")]; foot=base[base.index("<!--FOOT-->"):base.index("<!--/FOOT-->")]
def inner(title,meta,body):
    p=(head+body+foot+'<script>document.getElementById("y").textContent=new Date().getFullYear();document.querySelectorAll("[data-copy]").forEach(b=>b.onclick=async()=>{try{await navigator.clipboard.writeText(location.href);b.textContent="Link copiat"}catch(e){b.textContent="Copiază din bara de adresă"}})</script></body></html>')
    p=p.replace("<!--CSS-->",CSS+meta); p=re.sub(r"<title>.*?</title>",lambda m:f"<title>{E(title)}</title>",p)
    p=re.sub(r'(src|href)="img/',r'\1="../img/',p); return re.sub(r'href="#',r'href="../index.html#',p)
ico="VestInfo"
for n in news:
    url=f"{SITE}/stiri/{n['slug']}.html"; desc=n["text"][0]; desc=desc if len(desc)<=180 else desc[:177].rsplit(" ",1)[0]+"…"
    ld=json.dumps({"@context":"https://schema.org","@type":"NewsArticle","headline":n["titlu"],"datePublished":n["data"],"image":[f"{SITE}/img/stiri/{n['poza']}"],"publisher":{"@type":"Organization","name":"VestInfo"}},ensure_ascii=False).replace("<","\\u003c")
    alte=[m for m in news if m is not n][:4]
    body=f'''<main class="art"><div class="wrap"><div class="ag" style="margin-bottom:0"><a class="back" href="./">← Toate știrile</a></div>
<article class="ag"><figure><img src="../img/stiri/{n["poza"]}" alt="{E(n["titlu"])}" width="1080" height="607"><figcaption>Foto: {E(n["credit"])}</figcaption></figure>
<div class="txt"><div class="meta"><b>{E(n["tag"])}</b><time datetime="{n["data"]}">{data(n["data"])}</time></div><h1>{E(n["titlu"])}</h1>
{"".join(f"<p>{E(p)}</p>" for p in n["text"])}
<div class="shr"><a class="btn fbx" target="_blank" rel="noopener" href="https://www.facebook.com/sharer/sharer.php?u={quote(url,safe="")}">Distribuie pe Facebook</a><a class="btn all" style="margin:0" target="_blank" rel="noopener" href="https://wa.me/?text={quote(n["titlu"]+" "+url,safe="")}">WhatsApp</a><button class="btn all" style="margin:0" type="button" data-copy>Copiază linkul</button></div>
<div class="fol"><p>Vrei să afli primul? Urmărește VestInfo.</p><div class="cta" style="display:flex;flex-wrap:wrap;gap:10px"><a class="btn red" target="_blank" rel="noopener" href="https://www.facebook.com/VestInfo">Urmărește pe Facebook</a><a class="btn all" style="margin:0" target="_blank" rel="noopener" href="https://www.instagram.com/vestinfo02">Instagram</a></div></div>
</div></article></div></main>
{f'<section class="news home"><div class="wrap"><h2>Mai multe știri</h2>{grid(alte,"../")}</div></section>' if alte else ""}'''
    (OUT/"stiri"/f"{n['slug']}.html").write_text(inner(n["titlu"]+" | VestInfo",og(n["titlu"],desc,url,f"{SITE}/img/stiri/{n['poza']}","article")+f'<script type="application/ld+json">{ld}</script>',body),encoding="utf-8")
(OUT/"stiri/index.html").write_text(inner("Toate știrile | VestInfo",og("Toate știrile | VestInfo","Toate știrile publicate de VestInfo.",SITE+"/stiri/",SITE+"/img/news.jpg","website"),f'<main class="news"><div class="wrap"><h1 style="font-size:clamp(30px,4vw,46px);margin-bottom:22px">Toate știrile</h1>{grid(news,"../") if news else gol}</div></main>'),encoding="utf-8")
urls=[SITE+"/",SITE+"/stiri/"]+[f"{SITE}/stiri/{n['slug']}.html" for n in news]
(OUT/"sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+"".join(f"<url><loc>{u}</loc></url>" for u in urls)+"</urlset>")
(OUT/"robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
print(len(news),"stiri")
