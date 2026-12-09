#!/usr/bin/env python3
"""Saca a tools/i18n/strings.json todas las frases visibles de la web (index.html y pages/*.html).

Una frase = un nodo de texto entre etiquetas (también dentro de los SVG de las maquetas),
un atributo visible (placeholder, alt, title, aria-label, la description de la home) o
un literal de JS que se enseña al usuario. Las frases se guardan tal cual (con entidades
HTML), porque es lo que luego se sustituye literalmente al generar /en y /fr.

Uso:  python tools/i18n/extract.py      → strings.json (lista) y un resumen
"""
import io, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.stdout.reconfigure(encoding="utf-8")
ATTRS = ("placeholder", "alt", "title", "aria-label")
SKIP = re.compile(r"^(https?://|mailto:|[\d\s.,:;%€$+\-–—·/()&;#]*$|&[a-z]+;$)")

def visible(t):
    t = t.strip()
    return t and re.search(r"[A-Za-zÀ-ÿ]{2}", t) and not SKIP.match(t)

def strings_of(html):
    out = []
    scripts = re.findall(r"<script\b[^>]*>(.*?)</script>", html, flags=re.S)
    body = re.sub(r"<(script|style)\b[^>]*>.*?</\1>", "", html, flags=re.S)
    svgs = re.findall(r"<svg\b.*?</svg>", body, flags=re.S)  # rótulos de las maquetas: caben en poco sitio
    for m in re.finditer(r">([^<]+)<", "".join(svgs)):
        if visible(m.group(1)): out.append(("svg", m.group(1).strip()))
    for m in re.finditer(r">([^<]+)<", re.sub(r"<svg\b.*?</svg>", "", body, flags=re.S)):
        if visible(m.group(1)): out.append(("text", m.group(1).strip()))
    for a, v in re.findall(r"\b(%s)=\"([^\"]*)\"" % "|".join(ATTRS), body):
        if visible(v): out.append(("attr", v))
    for v in re.findall(r'<meta name="description" content="([^"]*)"', html):
        out.append(("attr", v))
    for js in scripts:  # literales con espacio y letras: lo que se pinta con textContent/innerHTML
        for lit in re.findall(r"'((?:[^'\\]|\\.)*)'", js):
            if " " in lit and re.search(r"[a-záéíóúñ]{3}", lit) and not re.search(r"[{}();]|\\n|^[ .,:%#\"\[]|\"\]|^msg $", lit) and len(lit) < 300:
                out.append(("js", lit))
    return out

def main():
    seen, rows = {}, []
    for f in ["index.html"] + sorted("pages/" + p for p in os.listdir(os.path.join(ROOT, "pages")) if p.endswith(".html")):
        for kind, t in strings_of(io.open(os.path.join(ROOT, f), encoding="utf-8").read()):
            if t not in seen:
                seen[t] = 1; rows.append({"t": t, "k": kind, "f": f.split("/")[0]})
    io.open(os.path.join(HERE, "strings.json"), "w", encoding="utf-8", newline="\n").write(json.dumps(rows, ensure_ascii=False, indent=0))
    by = {}
    for r in rows: by[(r["f"], r["k"])] = by.get((r["f"], r["k"]), 0) + 1
    print(len(rows), "frases,", sum(len(r["t"]) for r in rows), "caracteres;", by)
    return rows

if __name__ == "__main__":
    main()
