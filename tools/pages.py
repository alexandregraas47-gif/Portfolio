"""Génère les pages des destinations (public/<slug>/{index,role,project,extras}.html).
Lancer : python3 tools/pages.py   ·   textes : tools/hubs.py (bulles, résumés) et tools/content.py (pages)"""
import html, os
from hubs import *
from content import C, BG, LEAD
P=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','public','')
FILES=['role','project','extras']
esc=lambda s:html.escape(s,quote=True)
L=lambda t:t if isinstance(t,str) else '<span data-fr="%s">%s</span>'%(esc(t[1]),t[0])
en=lambda t:t if isinstance(t,str) else t[0]
ARROW='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 12H4m0 0 7-7m-7 7 7 7" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>'
def head(title,desc,css):
    links=''.join(f'<link rel="stylesheet" href="../{c}">\n' for c in ['site.css']+css)
    return f'<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n<title>{esc(title)} · Alexandre Graas</title>\n<meta name="description" content="{esc(html.unescape(desc))}">\n<meta name="color-scheme" content="dark">\n<link rel="icon" href="../favicon.svg" type="image/svg+xml">\n{links}</head>\n'
def body(d,b=None):
    return f'<body data-root="../" data-dest="{d["slug"]}"'+(f' class="sub" data-bubble="{b}"' if b else '')+(f' data-lang-key="{d["lang"]}"' if d.get('lang') else '')+'>\n'
def langs(d,c): return f'<div class="{c}" role="group" aria-label="Language / Langue"><button data-lang="en" aria-pressed="true">EN</button><button data-lang="fr" aria-pressed="false">FR</button></div>' if d.get('lang') else ''
def write(p,t): open(P+p,'w').write(t)
MINI='<figure class="mini"><div id="mini" role="img" aria-label="Globe: the flight from Luxembourg to Cairns via Munich and Singapore"></div><figcaption>Luxembourg → Cairns</figcaption></figure>'
def hub(d,nxt):
    f=bool(d.get('lang')); T=lambda t:L(t) if f else en(t); li=sm=''
    def skip(b):   # visiteur pressé : résumé suivant sans repasser par les bulles
        i=FILES.index(b)
        if i==2: return f'<button type="button" class="ag-btn sm-n">{T(("I have seen enough, go back","J’ai tout vu, retour"))}</button>'
        k=FILES[i+1]; return f'<button type="button" class="ag-btn sm-n" data-to="{k}">{T(("In a hurry? Next summary","Pressé ? Résumé suivant"))} ({i+2}/3)</button>'
    for b in FILES:
        x=d['bub'][b]; q=SUM[d['slug']][b]; name=T(x[1] or BN[b]); st=x[3] if len(x)>3 else ''
        li+=f'    <li><a class="bub" data-b="{b}" href="{b}.html" data-cur="Open"><span class="o"><img src="{x[0]}" alt="" style="{st}"><span class="no-b" aria-hidden="true">{FILES.index(b)+1}</span></span><b>{name}</b><small>{T(x[2])}</small><span class="st">Click here</span></a></li>\n'
        pts=''.join(f'<li><b>{T(u)}</b>{T(v)}</li>' for u,v in q[1])
        sm+=f'<section class="sm" id="sm-{b}" role="dialog" aria-modal="true" aria-labelledby="t-{b}"><button type="button" class="bk sm-x">{ARROW}{T(("Back","Retour"))}</button><div class="sm-in"><div class="sm-ph"><img class="bl" src="{x[0]}" alt="" loading="lazy"><img class="ct" src="{x[0]}" alt="" loading="lazy"></div><div class="sm-tx"><div class="in"><p class="k">{T(d["h1"])} · {T(("In short","En bref"))}</p><h2 id="t-{b}" tabindex="-1" style="outline:none">{name}</h2><p class="l">{T(q[0])}</p><ul>{pts}</ul><div class="sm-b"><a class="ag-btn solid" href="{b}.html">{T(("Read the full story →","Lire en détail →"))}</a>{skip(b)}</div></div></div></div></section>\n'
    write(d['slug']+'/index.html',head(d['name'],d['desc'],['dst.css','hub.css'])+body(d)+langs(d,'hb-lang')+f'''
<a class="bk bk-top" href="../index.html#flights">{ARROW}{T(("Departures","Départs"))}</a>
<main class="hb">
  <div class="bg" style="background-image:url({d['bg']})"></div>
  <div class="ag-wrap">
    <div class="hb-top"><div><p class="kind">{T(d['kind'])}</p><h1>{T(d['h1'])}</h1></div><p class="tag">{T(d['tag'])}</p>{MINI if d['slug']=='australia' else ''}</div>
    <p class="gd" aria-live="polite"></p>
    <ul class="hb-b">
{li}    <li class="rte" aria-hidden="true"><i></i><i class="d"></i><span class="pl2"><svg viewBox="0 0 24 24"><path fill="currentColor" d="M21 16v-2l-8-5V3.5a1.5 1.5 0 0 0-3 0V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5z"/></svg></span></li>
    </ul>
    <div class="hb-f"><a class="ag-btn mn" href="../index.html#flights"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 4 4 9l5 5M4 9h10a6 6 0 0 1 0 12h-3" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>{T(("Back to menu","Retour au menu"))}</a><a class="ag-btn nx" href="../{nxt['slug']}/index.html">{T(('Next destination: ','Prochaine destination : '))}{nxt['name']} →</a></div>
  </div>
</main>
{sm}<footer class="ag-foot"><span>{T(d['foot'])}</span></footer>
{'<script src="../ife.js"></script>' if d['slug']=='australia' else ''}<script src="../hub.js"></script>
<script src="../site.js"></script>
</body>
</html>
''')
# vol et porte de chaque destination, comme sur le tableau des départs
FL={'ksi-saturn':('AG 001','A10'),'fashion-lab':('AG 002','A09'),'globalcareer':('AG 003','A08'),'child-n-fun':('AG 005','A11'),'australia':('AG 007','A07')}
def bgu(t): a=t.split('|'); return '|'.join([f'img/{a[0]}.webp']+a[1:])
PLANE='<span class="pl" aria-hidden="true"><svg viewBox="0 0 24 24"><path fill="currentColor" d="M21 16v-2l-8-5V3.5a1.5 1.5 0 0 0-3 0V9l-8 5v2l8-2.5V19l-2 1.5V22l3.5-1 3.5 1v-1.5L13 19v-5.5z"/></svg></span>'
def page(d,b):
    f=bool(d.get('lang')); T=lambda t:L(t) if f else en(t); x=d['bub'][b]; c=C[d['slug']][b]
    nav=''.join(f'<a href="{k}.html" data-b="{k}"'+(' aria-current="page"' if k==b else '')+f'><i>{FILES.index(k)+1}</i>{T(NAV[d["slug"]].get(k) or BN[k])}</a>' for k in FILES)
    tb=''.join(f'<button role="tab" id="tb{i}" aria-controls="pn{i}" aria-selected="{"true" if i==0 else "false"}">{T(t[0])}</button>' for i,t in enumerate(c['tabs']))
    pn=''.join(f'<section class="pn{" st" if t[0][0]=="What I learned" else ""}" id="pn{i}" role="tabpanel" aria-labelledby="tb{i}" data-bg="{bgu(BG[d["slug"]][b][i])}"{"" if i==0 else " hidden"}>\n<p class="ld">{T(LEAD[d["slug"]][b][i])}</p>\n{t[1](T)}\n</section>\n' for i,t in enumerate(c['tabs']))
    js=''.join(f'<script src="{s}"></script>\n' for s in c.get('js',[])+['../hub.js','../dst.js','../site.js'])
    write(f'{d["slug"]}/{b}.html',head(en(x[1] or BN[b])+' · '+d['name'],en(c['sub']),['dst.css'])+body(d,b)+f'''<header class="nv"><a class="bk" href="index.html">{ARROW}{T(d['h1'])}</a><nav class="nv-b" aria-label="{esc(d['name'])}">{nav}</nav><div class="nv-r"><a href="../index.html#contact">Contact</a>{langs(d,'lang')}</div></header>
<main class="dp">
<aside><div class="tk"><div class="tk-h"><span>{FL[d['slug']][0]}</span><span>{T(('Gate','Porte'))} {FL[d['slug']][1]}</span></div><div class="tk-b"><h1>{T(x[1] or BN[b])}</h1><p>{T(c['sub'])}</p></div><div class="pf"></div><div class="tb" role="tablist">{tb}{PLANE}</div><div class="bar" aria-hidden="true"></div></div></aside>
<div class="rt"><div class="pns">
{pn}</div>
<div class="ft"><span class="wh" aria-live="polite"></span><button type="button" class="ag-btn" id="nx"></button><a class="ag-btn solid" id="end" href="index.html" hidden>{T(('Done. Back to the bubbles →','Terminé. Retour aux bulles →'))}</a></div></div>
</main>
<div class="lx" role="dialog" aria-modal="true" aria-label="Photo"><button type="button" class="bk">{ARROW}{T(('Back','Retour'))}</button><div><button type="button" class="ar a" aria-label="Previous">‹</button><img alt=""><button type="button" class="ar b" aria-label="Next">›</button></div><p></p></div>
{js}</body>
</html>
''')
NAV={'ksi-saturn':{},'fashion-lab':{},'globalcareer':{'extras':('The results','Les résultats')},'child-n-fun':{'project':'Charity','extras':'The results'},'australia':{}}
if __name__=='__main__':
    for i,d in enumerate(D):
        hub(d,D[(i+1)%len(D)])
        for b in FILES: page(d,b)
