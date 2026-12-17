#!/usr/bin/env python3
"""Genera _site/ para GitHub Pages a partir de index.html.

La web es un único index.html con una landing por sector, enrutada por la ruta
(/hospitales, /clinicas, /clinicas/dental…). GitHub Pages es estático, así que
para que una URL limpia responda sin redirección hace falta un archivo por
landing. Este script los genera al publicar (no se versionan):

  _site/index.html                la home
  _site/hospitales.html           /hospitales   (Pages sirve foo.html para /foo)
  _site/clinicas/index.html       /clinicas     (además de clinicas.html: al existir la carpeta
                                  clinicas/ de las especialidades, Pages la mira primero)
  _site/404.html                  cualquier otra ruta (/hospitales/, /clinicas/dental…):
                                  es la home entera y su router enseña la landing que toque
  _site/sitemap.xml, robots.txt, CNAME, .nojekyll
  _site/clinicalorien/           copia tal cual de clinicalorien/ (la presentación para Lorien,
                                  generada por tools/clinicalorien/make.py; no entra en el sitemap)
  _site/fonts/                    Poppins servida desde el propio dominio (tools/fonts.py)
  _site/privacidad.html…          las páginas legales de pages/ (tools/legal/gen.py), en el sitemap

Cada copia lleva su <title>, <meta name="description">, canonical y Open Graph,
sacados del h1 y el párrafo de apoyo de la propia landing.

Uso:  python build.py [--out _site]
"""
import html
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "tools", "i18n"))
from web_i18n import LANGS, alternates, faltan, json_ld, load, localize, path_for, switch_links  # noqa: E402

SITE = "https://cookarobot.com"
STATIC = ["clinicalorien", "presentaciones", "fonts", "img"]  # /clinicalorien: la propuesta para Lorien (tools/clinicalorien/make.py); /presentaciones/<slug>/: las presentaciones por especialidad (tools/presentaciones/make.py); /fonts: Poppins local (tools/fonts.py); /img: los pantallazos de producto de las landings
PAGES = "pages"  # páginas sueltas fuera del router (aviso legal, privacidad, cookies), generadas por tools/legal/gen.py
HERE = os.path.dirname(os.path.abspath(__file__))

sys.stdout.reconfigure(encoding="utf-8")


def text(fragment):
    s = re.sub(r"<svg.*?</svg>", "", fragment, flags=re.S)
    s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def landings(doc):
    """[(path, landing_id, title, description)] a partir de la lista L del router y los <div class="landing">."""
    keys = [k.split(":")[0] for k in re.search(r"var L=\{([^}]*)\}", doc).group(1).split(",")]
    out = []
    for lid in re.findall(r'<div class="landing[^"]*" id="l-([a-z0-9-]+)"', doc):
        top = lid.split("-")[0]
        if top not in keys:
            raise SystemExit(f"landing l-{lid} no está en la lista L del router")
        start = doc.index(f'id="l-{lid}"')
        nxt = doc.find('<div class="landing', start + 10)
        block = doc[start: nxt if nxt > 0 else len(doc)]
        h1 = re.search(r"<h1[^>]*>(.*?)</h1>", block, re.S)
        after_h1 = block[h1.end():] if h1 else block
        lead = re.search(r'<p class="lead"[^>]*>(.*?)</p>', block, re.S) or re.search(r"<p[^>]*>(.*?)</p>", after_h1, re.S)
        kick = re.search(r'<div class="kicker"><i></i>(.*?)</div>', block, re.S)
        name = text(kick.group(1)) if kick else top.capitalize()
        title = (text(h1.group(1)) if h1 else name)
        desc = text(lead.group(1)) if lead else ""
        if len(desc) > 158:
            desc = desc[:155].rsplit(" ", 1)[0] + "…"
        path = "/" + lid.replace("-", "/", 1) if lid.count("-") else "/" + lid
        out.append((path, lid, title, desc, name))
    return out


def with_head(doc, url, title, desc, extra=""):
    head = (
        f"<title>{html.escape(title)}</title>\n"
        f'<meta name="description" content="{html.escape(desc)}">\n'
        f'<link rel="canonical" href="{url}">\n'
        f'<meta property="og:title" content="{html.escape(title)}">\n'
        f'<meta property="og:description" content="{html.escape(desc)}">\n'
        f'<meta property="og:url" content="{url}">\n'
        f'<meta property="og:type" content="website">' + ("\n" + extra if extra else "")
    )
    new, n = re.subn(r"<title>.*?</title>", head, doc, count=1, flags=re.S)
    assert n == 1
    return new


def main():
    out = os.path.join(HERE, sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else "_site")
    src = open(os.path.join(HERE, "index.html"), encoding="utf-8").read()
    if os.path.isdir(out):
        shutil.rmtree(out)
    os.makedirs(out)

    def write(rel, content):
        p = os.path.join(out, rel)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        open(p, "w", encoding="utf-8", newline="\n").write(content)

    urls, rows = [], []
    for lang in LANGS:
        dic = load(lang)
        doc = localize(src, lang, dic)
        home_title = re.search(r"<title>(.*?)</title>", doc, re.S).group(1)
        home_desc = text(re.search(r'<p class="lead"[^>]*>(.*?)</p>', doc, re.S).group(1))[:158]
        pages = landings(doc)  # rutas en español: los ids de las landings no cambian de idioma

        def page_for(es_path, title, desc):
            url = SITE + path_for(lang, es_path)
            page = with_head(doc, url, title, desc, alternates(SITE, es_path))
            return switch_links(page, es_path)

        home = page_for("/", home_title, home_desc)
        home = home.replace("</head>", json_ld(SITE, lang, "/", home_desc) + "\n</head>", 1)
        write(path_for(lang, "/").lstrip("/") + "index.html", home)
        if lang == "es":
            write("404.html", home)
        urls.append(SITE + path_for(lang, "/"))
        for path, lid, title, desc, name in pages:
            page = page_for(path, f"{title} · Cook a Robot", desc or home_desc)
            rel = path_for(lang, path).lstrip("/")
            write(rel + ".html", page)
            if any(p2 != path and p2.startswith(path + "/") for p2, *_ in pages):
                write(rel + "/index.html", page)  # Pages sirve el directorio antes que foo.html
            urls.append(SITE + path_for(lang, path))
            rows.append((path_for(lang, path), title, len(desc)))
        for f in sorted(os.listdir(os.path.join(HERE, PAGES))):  # /privacidad ← privacidad.html
            if f.endswith(".html"):
                es_path = "/" + f[:-5]
                legal = localize(open(os.path.join(HERE, PAGES, f), encoding="utf-8").read(), lang, dic)
                legal = legal.replace(SITE + es_path, SITE + path_for(lang, es_path))
                legal = legal.replace("</head>", alternates(SITE, es_path) + "\n</head>", 1)
                write(path_for(lang, es_path).lstrip("/") + ".html", legal)
                urls.append(SITE + path_for(lang, es_path))
        if lang != "es":
            sin = faltan(lang)
            if sin:
                print(f"  AVISO {lang}: {len(sin)} frases sin traducir (se quedan en español), p. ej. {sin[0][:60]!r}")
    for f in ("CNAME", ".nojekyll"):
        if os.path.exists(os.path.join(HERE, f)):
            shutil.copy(os.path.join(HERE, f), out)
    for d in STATIC:  # carpetas que se sirven tal cual (ya generadas, fuera del router)
        shutil.copytree(os.path.join(HERE, d), os.path.join(out, d), ignore=shutil.ignore_patterns("google.css"))
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + "".join(f"  <url><loc>{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")

    print(f"_site generado en {out}: {len(LANGS)} idiomas, {len(urls)} URLs")
    for path, title, dl in rows:
        if not path.startswith(("/en/", "/fr/")):
            print(f"  {path:<20} {title[:70]}  (descripción {dl} car.)")


if __name__ == "__main__":
    main()
