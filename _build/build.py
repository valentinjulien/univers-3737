import os, re, shutil, subprocess, html
RAW="/tmp/raw"; APP="/tmp/app"; PF="/mnt/project-files"
shutil.rmtree(APP, ignore_errors=True); os.makedirs(APP+"/docs"); os.makedirs(APP+"/pages")
ROUTES={"1orabdqpurXw2nr8rHYUJd":"/docs/cultures.html","2FD5vwMFkfgTPiHpWLn1CE":"/planches.html",
"5R7suugVEx1MriuxAQPXe2":"/docs/choix.html","6ZSJLV3oY1vog3W5btP36M":"/carte-colonies.html",
"AtMhMf8zX3PYvYgQ77zMtW":"/docs/fiches.html","BwgmXUaVnWAEvKiEuJ14xZ":"/carte-terre.html",
"C4DKmXCKK4yQD19B328QGf":"/docs/robots.html","K7RdiMH2Xvdk4z8AxdhMKz":"/docs/theories.html",
"RyjtYw5EAbveYnDV8akZkk":"/vaisseaux-3d.html","T1oLKGWzu5twbm6KPyK8Kj":"/docs/droit.html",
"VfN8pkt5Jkg9bY8TFCut7v":"/docs/vaisseaux.html","Aqnp8WnxWXAe3yK13bojcA":"/docs/medecine.html",
"WRACZQ3MHHiCjjhXhw1tvi":"/docs/armes-armure.html#armes","KMx4zgFEutDBSidVqMrUWa":"/docs/armes-armure.html#armure",
"T5pR1NBtpPYHWfRLoJmNd7":"/docs/routes.html"}
def relink(s):
    return re.sub(r'https://claude\.ai/artifact/([A-Za-z0-9]+)', lambda m: ROUTES.get(m.group(1), "/"), s)
# slug, title, short, file, group
DOCS=[
("vaisseaux","Vaisseaux, stations et propulsion par distorsion","Vaisseaux et propulsion","Vaisseaux, stations et propulsion par distorsion.md","Technique"),
("armes-armure","Armes et armure","Armes et armure",["Armure nano-biotech de 3737 conception réaliste.html","Armes de 3737 conception réaliste.html"],"Technique"),
("robots","Robots et IA de l'univers","Robots et IA","Robots et IA de l'univers.html","Technique"),
("theories","Théories SF réalistes","Théories SF réalistes","Théories SF réalistes science, statut et usages narratifs.html","Science"),
("medecine","Médecine en 3737","Médecine","Médecine en 3737.md","Science"),
("fiches","Fiches planétaires : les mondes candidats","Fiches planétaires","Fiches planétaires les mondes candidats.md","Mondes"),
("cultures","Cultures, langues et biologie des colonies","Cultures et langues","Cultures, langues et biologie des colonies (3737).md","Mondes"),
("droit","Droit et géopolitique de l'univers","Droit et géopolitique","Droit et géopolitique de l'univers.md","Mondes"),
("routes","Routes galactiques de 3737","Routes galactiques","Routes galactiques de 3737.md","Mondes"),
("choix","Choix à faire (tous tranchés)","Les 80 choix","Choix à faire.html","Mondes"),
]
PAGES=[("carte-terre","La Terre en 3737","carte-3737","Cartes"),("carte-colonies","Carte des colonies","carte-galactique","Cartes"),
("vaisseaux-3d","Vaisseaux en 3D","vaisseaux-3d","Vaisseaux"),("planches","Planches des vaisseaux","vaisseaux-illustrations","Vaisseaux")]
CSS=open("/tmp/scripts/style.css").read()
open(APP+"/style.css","w").write(CSS)
def nav(active):
    out=['<nav class="side" id="side"><a class="brand" href="/">✦ Univers 3737</a>']
    groups={}
    for s,t,sh,f,g in DOCS: groups.setdefault(g,[]).append(("/docs/%s.html"%s,sh,s))
    for s,t,src,g in PAGES: groups.setdefault(g,[]).append(("/%s.html"%s,t,s))
    for g in ["Cartes","Vaisseaux","Technique","Science","Mondes"]:
        out.append('<div class="grp">%s</div>'%g)
        for href,lab,s in groups[g]:
            out.append('<a class="%s" href="%s">%s</a>'%("on" if s==active else "",href,html.escape(lab)))
    out.append('</nav>'); return "\n".join(out)
def page(title, active, body, extra_head="", full=False):
    return f'''<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="theme-color" content="#070b14"><title>{html.escape(title)} · Univers 3737</title><link rel="stylesheet" href="/style.css">{extra_head}</head>
<body class="{'full' if full else ''}"><header class="topbar"><button class="burger" onclick="document.body.classList.toggle('open')" aria-label="Menu" aria-controls="side">☰</button><a class="tb-title" href="/">✦ Univers 3737</a><span class="tb-page">{html.escape(title) if active!='home' else ''}</span>{('<a class="tb-full" href="'+full+'" target="_blank" aria-label="Plein écran">⤢</a>') if isinstance(full,str) else ''}</header>
<div class="scrim" onclick="document.body.classList.remove('open')"></div>
{nav(active)}<main>{body}</main><script>
document.querySelectorAll('.side a').forEach(a=>a.addEventListener('click',()=>document.body.classList.remove('open')));
document.addEventListener('keydown',e=>{{if(e.key==='Escape')document.body.classList.remove('open')}});
document.querySelectorAll('article table').forEach(t=>{{var h=[...t.querySelectorAll('thead th')].map(x=>x.textContent.trim());if(h.length<3)return;t.classList.add('stack');t.querySelectorAll('tbody tr').forEach(r=>[...r.cells].forEach((c,i)=>c.dataset.l=h[i]||''))}});
</script></body></html>'''
TOC_JS='''<script>(function(){var a=document.querySelector('article'),t=document.getElementById('toc');if(!a||!t)return;var hs=a.querySelectorAll('h2');if(hs.length<3){t.remove();return}
var h='<div class="toch">Sommaire</div>';hs.forEach(function(x,i){if(!x.id)x.id='s'+i;h+='<a href="#'+x.id+'">'+x.textContent+'</a>'});t.innerHTML=h})();</script>'''
def clean_html(s):
    s=re.sub(r'<p><time[^>]*>.*?</time>\s*·\s*<span data-atom="mention"[^>]*>.*?</span></p>','',s,count=1,flags=re.S)
    s=re.sub(r'<span data-atom="mention"[^>]*>.*?</span>','Valentin',s,flags=re.S)
    return relink(s)
for s,t,sh,f,g in DOCS:
    if isinstance(f,list):
        parts=[]
        for ff,aid in zip(f,["armure","armes"]):
            fr=clean_html(open(os.path.join(RAW,ff),encoding="utf-8").read())
            fr=re.sub(r'<h1([^>]*)>',lambda m:'<h2 class="part" id="%s">'%aid,fr,count=1).replace('</h1>','</h2>',1)
            parts.append(fr)
        body='<div class="doc"><div id="toc" class="toc"></div><article><h1>%s</h1>%s</article></div>'%(html.escape(t),"\n".join(parts))+TOC_JS
        open(APP+"/docs/%s.html"%s,"w",encoding="utf-8").write(page(t,s,body,""))
        continue
    p=os.path.join(RAW,f)
    if f.endswith(".md"):
        md=open(p,encoding="utf-8").read()
        md=re.sub(r'^\w{3} \d+, \d{4} · @Valentin\s*$','',md,count=1,flags=re.M)
        md=relink(md)
        frag=subprocess.run(["pandoc","-f","gfm","-t","html5","--wrap=none"],input=md,capture_output=True,text=True,check=True).stdout
        body='<div class="doc"><div id="toc" class="toc"></div><article>%s</article></div>'%frag+TOC_JS
        head=""
    elif f.endswith(".html"):
        frag=clean_html(open(p,encoding="utf-8").read())
        body='<div class="doc"><div id="toc" class="toc"></div><article>%s</article></div>'%frag+TOC_JS
        head=""
    else:
        shutil.copy(p, APP+"/docs/%s.pdf"%s)
        body=f'''<div class="doc"><article><h1>{html.escape(t)}</h1><p class="pdfnote">Version mise en page du dossier. <a href="/docs/{s}.pdf" download>Télécharger le PDF</a></p><div id="pdf" class="pdf">Chargement…</div></article></div>
<script src="https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.min.js"></script>
<script>pdfjsLib.GlobalWorkerOptions.workerSrc='https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js';
(async function(){{var box=document.getElementById('pdf');try{{var doc=await pdfjsLib.getDocument('/docs/{s}.pdf').promise;box.textContent='';
for(var i=1;i<=doc.numPages;i++){{var pg=await doc.getPage(i);var w=Math.min(box.clientWidth||800,900);var v0=pg.getViewport({{scale:1}});var sc=w/v0.width*(window.devicePixelRatio||1);
var vp=pg.getViewport({{scale:sc}});var c=document.createElement('canvas');c.width=vp.width;c.height=vp.height;c.style.width='100%';box.appendChild(c);
await pg.render({{canvasContext:c.getContext('2d'),viewport:vp}}).promise;}}}}catch(e){{box.innerHTML='Impossible d\\'afficher le PDF ici. <a href="/docs/{s}.pdf">Ouvrir le PDF</a>'}}}})();</script>'''
        head=""
    open(APP+"/docs/%s.html"%s,"w",encoding="utf-8").write(page(t,s,body,head))
# interactive pages
for s,t,src,g in PAGES:
    d=APP+"/pages/"+src; os.makedirs(d)
    h=open(os.path.join(PF,src,"index.html"),encoding="utf-8").read()
    h=re.sub(r'<a href="https://claude\.ai/artifact/([A-Za-z0-9]+)"(?: target="_blank")?', lambda m:'<a target="_top" href="%s"'%ROUTES.get(m.group(1),"/"), h)
    h=relink(h)
    open(d+"/index.html","w",encoding="utf-8").write(h)
    if src=="carte-3737": shutil.copy(os.path.join(PF,src,"data.json"), d+"/data.json")
    body=f'<iframe class="app" src="/pages/{src}/index.html" title="{html.escape(t)}" allowfullscreen></iframe><a class="newtab" href="/pages/{src}/index.html" target="_blank">Plein écran ↗</a>'
    open(APP+"/%s.html"%s,"w",encoding="utf-8").write(page(t,s,body,full="/pages/%s/index.html"%src))
# home
cards=[]
def card(href,title,txt,tag): return f'<a class="card" href="{href}"><span class="tag">{tag}</span><h3>{html.escape(title)}</h3><p>{txt}</p></a>'
desc={"carte-terre":"Mappemonde de 3737 : mers montées, blocs et capitales.","carte-colonies":"Le voisinage galactique, les colonies et les routes du MG.",
"vaisseaux-3d":"Les classes de vaisseaux à faire tourner, avec la configuration de saut.","planches":"Les plans à l'échelle de chaque classe."}
for s,t,src,g in PAGES: cards.append(card("/%s.html"%s,t,desc[s],g))
dd={"vaisseaux":"Classes, stations orbitales, moteur galactique à un million de c.","armes-armure":"L'Égide et ses 7 couches, puis les armes : individuelles, intégrées, embarquées, guerre spatiale.",
"robots":"IA étroites, IA de bord, interdits et robots.","theories":"24 théories compatibles avec la physique connue.","medecine":"Cryo, organes, implants, droit génétique.",
"fiches":"Les exoplanètes réelles colonisées en 3737.","cultures":"Fondateurs, langues, Foi de la Maintenance, corps des colons.","droit":"Métropole, compagnies à charte, traités et conflits.","routes":"Les routes du MG : artères, lignes, tournées, relais et routes grises.","choix":"Les 80 décisions qui fixent l'univers."}
for s,t,sh,f,g in DOCS: cards.append(card("/docs/%s.html"%s,sh,dd[s],g))
home=f'''<header class="hero"><div class="yr">An 3737</div><h1>Encyclopédie de l'univers</h1><p>Hard SF, un seul miracle : le moteur galactique. Tout le reste suit la physique connue. Les dossiers, les cartes et les vaisseaux du roman, au même endroit.</p></header>
<section class="cards">{''.join(cards)}</section><footer>Univers créé par Valentin · Légende des dossiers : [RÉEL] · [RECHERCHE] · [SPÉCULATIF] · [CHOIX]</footer>'''
open(APP+"/index.html","w",encoding="utf-8").write(page("Accueil","home",home))
open(APP+"/vercel.json","w").write('{"redirects":[{"source":"/docs/armes.html","destination":"/docs/armes-armure.html#armes","permanent":true},{"source":"/docs/armure.html","destination":"/docs/armes-armure.html#armure","permanent":true}],"headers":[{"source":"/(.*)","headers":[{"key":"X-Robots-Tag","value":"noindex"}]}]}')
print("ok")
