#!/usr/bin/env python3
"""Monta /clinicalorien: la propuesta para Lorien Clínicas como presentación estática.

El deck vive aquí como lo escribió Claude Slides: deck.json (orden, tipografías),
deck.css (estilos compartidos) y slides/<id>.html (una <section> de 1920×1080 por
diapositiva, con las notas en su <aside>). Este script los junta en
clinicalorien/index.html: un visor propio sin dependencias (teclado, clic,
gestos, pantalla completa, #n en la URL) que escala cada diapositiva al tamaño
de la ventana. Las imágenes del deck están en clinicalorien/img/.

Uso:  python tools/clinicalorien/make.py
"""
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "clinicalorien")
sys.stdout.reconfigure(encoding="utf-8")

BASE_CSS = """
* { margin: 0; box-sizing: border-box }
html, body { height: 100%; background: #0B1020 }
body { font: 32px/1.2 'Poppins', Arial, sans-serif; overflow: hidden; -webkit-font-smoothing: antialiased }
#stage { position: fixed; left: 50%; top: 50%; width: 1920px; height: 1080px; transform-origin: 0 0 }
#stage > section { position: absolute; inset: 0; width: 1920px !important; height: 1080px !important; overflow: hidden !important; isolation: isolate; opacity: 0; visibility: hidden; transition: opacity .35s ease, visibility 0s .35s }
#stage > section.on { opacity: 1; visibility: visible; transition: opacity .35s ease }
section aside, noscript { display: none !important }
h1 { font-size: 96px; font-weight: 600 }
h2 { font-size: 64px; font-weight: 600 }
h3 { font-size: 44px; font-weight: 600 }
p, li, h1, h2, h3, td, th { overflow-wrap: break-word; text-wrap: pretty }
table { width: 100%; border-collapse: separate; border-spacing: 0; border: solid #0003; border-width: 2px 0 0 2px }
th, td { padding: .35em .6em; text-align: left; border: solid #0003; border-width: 0 2px 2px 0 }
x-shape, x-icon, x-embed { display: block }
img { max-width: 100% }
#ui { position: fixed; right: 18px; bottom: 14px; transition: opacity .6s; display: flex; gap: 8px; align-items: center; font: 600 13px/1 'Poppins', Arial, sans-serif; color: #C3C7DA; z-index: 10; opacity: .85 }
#ui button { all: unset; cursor: pointer; width: 34px; height: 34px; border-radius: 10px; background: #1B2450; color: #FFFFFF; display: inline-flex; align-items: center; justify-content: center }
#ui button:hover { background: #3F5BF0 }
#ui span { padding: 0 8px; font-variant-numeric: tabular-nums }
#bar { position: fixed; left: 0; bottom: 0; height: 3px; background: #3F5BF0; width: 0; transition: width .3s; z-index: 10 }
#hint { position: fixed; left: 50%; bottom: 18px; transform: translateX(-50%); padding: 8px 14px; border-radius: 10px; background: #1B2450; color: #FFFFFF; font: 500 13px/1.3 'Poppins', Arial, sans-serif; z-index: 10; transition: opacity .6s }
@media (hover: none) { #ui button.k { display: none } }
"""

JS = r"""
(function(){
var s=document.querySelectorAll('#stage > section'),n=s.length,i=0,st=document.getElementById('stage'),cnt=document.getElementById('cnt'),bar=document.getElementById('bar'),hint=document.getElementById('hint');
function fit(){var k=Math.min(innerWidth/1920,innerHeight/1080);st.style.transform='translate('+(-960*k)+'px,'+(-540*k)+'px) scale('+k+')';}
function go(j,push){j=Math.max(0,Math.min(n-1,j));if(j===i&&s[j].classList.contains('on'))return;s[i].classList.remove('on');i=j;s[i].classList.add('on');cnt.textContent=(i+1)+' / '+n;bar.style.width=((i+1)/n*100)+'%';if(push!==false)history.replaceState(null,'','#'+(i+1));}
function fromHash(){var m=/^#(\d+)$/.exec(location.hash);go(m?parseInt(m[1],10)-1:0,false);}
addEventListener('resize',fit);addEventListener('hashchange',fromHash);
addEventListener('keydown',function(e){if(e.altKey||e.ctrlKey||e.metaKey)return;var k=e.key;if(k==='ArrowRight'||k==='ArrowDown'||k===' '||k==='PageDown'||k==='Enter'){e.preventDefault();go(i+1);}else if(k==='ArrowLeft'||k==='ArrowUp'||k==='PageUp'||k==='Backspace'){e.preventDefault();go(i-1);}else if(k==='Home'){go(0);}else if(k==='End'){go(n-1);}else if(k==='f'||k==='F'){fs();}});
addEventListener('click',function(e){if(e.target.closest('#ui, a, button'))return;go(e.clientX<innerWidth*0.3?i-1:i+1);});
var x0=null;addEventListener('touchstart',function(e){x0=e.touches[0].clientX;},{passive:true});addEventListener('touchend',function(e){if(x0===null)return;var d=e.changedTouches[0].clientX-x0;x0=null;if(Math.abs(d)>40)go(d<0?i+1:i-1);});
function fs(){var d=document;if(d.fullscreenElement){d.exitFullscreen();}else{d.documentElement.requestFullscreen&&d.documentElement.requestFullscreen();}}
document.getElementById('prev').onclick=function(){go(i-1);};document.getElementById('next').onclick=function(){go(i+1);};document.getElementById('full').onclick=fs;
s.forEach(function(sec){var kids=Array.prototype.slice.call(sec.children),seen=false;kids.forEach(function(el){var cs=getComputedStyle(el);if(cs.position==='absolute'&&!seen){if(cs.zIndex==='auto')el.style.zIndex='-1';}else if(cs.position!=='absolute'&&el.tagName!=='ASIDE')seen=true;});});
document.querySelectorAll('#stage > section *').forEach(function(el){var p=el.parentElement,cs=getComputedStyle(p);if(cs.display==='flex'&&cs.flexDirection==='column'&&parseFloat(getComputedStyle(el).flexGrow)>0&&!el.style.minHeight)el.style.minHeight='0';});
var ui=document.getElementById('ui'),tm;function wake(){ui.style.opacity='.85';clearTimeout(tm);tm=setTimeout(function(){ui.style.opacity='.2';},2500);}addEventListener('mousemove',wake);addEventListener('keydown',wake);wake();
fit();fromHash();setTimeout(function(){hint.style.opacity='0';},3500);
})();
"""


def build(src=HERE, out=OUT, name="clinicalorien"):
    """Junta el deck de `src` (deck.json, deck.css, slides/) en `out`/index.html; las imágenes ya están en `out`/img/.
    Lo reutiliza tools/presentaciones/make.py para las presentaciones por especialidad."""
    deck = json.load(open(os.path.join(src, "deck.json"), encoding="utf-8"))
    css = open(os.path.join(src, "deck.css"), encoding="utf-8").read()
    imgs = {f[:-4] for f in os.listdir(os.path.join(out, "img")) if f.endswith(".png")}
    sections, missing = [], set()
    for sid in deck["order"]:
        s = open(os.path.join(src, "slides", sid + ".html"), encoding="utf-8").read().strip()
        assert s.startswith("<section") and s.endswith("</section>"), sid

        def blob(m):
            if m.group(1) not in imgs:
                missing.add(m.group(1))
            return 'src="img/' + m.group(1) + '.png"'

        s = re.sub(r'src="/_blob/([0-9a-f]+)"', blob, s)
        sections.append(s)
    if missing:
        raise SystemExit(f"faltan imágenes en {name}/img/: " + ", ".join(sorted(missing)))
    fonts = "".join(f'<link rel="stylesheet" href="{html.escape(f["href"])}">' for f in deck["faces"].values() if f.get("href"))
    title = html.escape(deck["title"])
    page = (
        "<!DOCTYPE html>\n<html lang=\"es\">\n<head>\n<meta charset=\"utf-8\">\n"
        f"<title>{title}</title>\n"
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        '<meta name="robots" content="noindex, nofollow">\n'
        f'<meta name="description" content="{title}. Presentación de Cook a Robot.">\n'
        '<link rel="stylesheet" href="/fonts/poppins.css">'  # Poppins local (tools/fonts.py): sin llamadas a Google
        f"\n<style>{BASE_CSS}</style>\n<style>\n{css}\n</style>\n</head>\n<body>\n"
        '<div id="stage">\n' + "\n".join(sections) + "\n</div>\n"
        '<div id="bar"></div>\n'
        '<div id="hint">← → para pasar · F pantalla completa</div>\n'
        '<div id="ui"><button id="prev" class="k" aria-label="Anterior">‹</button><span id="cnt">1 / 1</span><button id="next" class="k" aria-label="Siguiente">›</button>'
        '<button id="full" aria-label="Pantalla completa"><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg></button></div>\n'
        f"<script>{JS}</script>\n</body>\n</html>\n"
    )
    dst = os.path.join(out, "index.html")
    open(dst, "w", encoding="utf-8", newline="\n").write(page)
    print(f"{name}/index.html: {len(sections)} diapositivas, {len(imgs)} imágenes, {os.path.getsize(dst) / 1024:.0f} KB")


if __name__ == "__main__":
    build()
