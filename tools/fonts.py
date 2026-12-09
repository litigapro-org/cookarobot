#!/usr/bin/env python3
"""Trae Poppins a fonts/ para servirla desde cookarobot.com, sin llamar a Google.

Lee fonts/google.css (la hoja que devuelve fonts.googleapis.com a un navegador
moderno), se queda con los bloques latin y latin-ext, descarga cada woff2 a
fonts/ y escribe fonts/poppins.css con los @font-face apuntando a los archivos
locales. Así ninguna visita manda su IP a Google (protección de datos).

Uso:  python tools/fonts.py
"""
import os
import re
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(os.path.dirname(HERE), "fonts")
sys.stdout.reconfigure(encoding="utf-8")

css = open(os.path.join(FONTS, "google.css"), encoding="utf-8").read()
blocks = re.findall(r"/\* (latin(?:-ext)?) \*/\s*@font-face \{(.*?)\}", css, flags=re.S)
out, n = [], 0
for subset, body in blocks:
    weight = re.search(r"font-weight: (\d+)", body).group(1)
    url = re.search(r"url\((https://fonts\.gstatic\.com/[^)]+\.woff2)\)", body).group(1)
    rng = re.search(r"unicode-range: ([^;]+);", body).group(1)
    name = f"poppins-{weight}-{subset}.woff2"
    path = os.path.join(FONTS, name)
    if not os.path.exists(path):
        urllib.request.urlretrieve(url, path)
        n += 1
    out.append(
        "@font-face {\n  font-family: 'Poppins';\n  font-style: normal;\n"
        f"  font-weight: {weight};\n  font-display: swap;\n"
        f"  src: url(/fonts/{name}) format('woff2');\n  unicode-range: {rng};\n}}"
    )
open(os.path.join(FONTS, "poppins.css"), "w", encoding="utf-8", newline="\n").write(
    "/* Poppins (OFL 1.1), servida desde cookarobot.com. Generado por tools/fonts.py */\n" + "\n".join(out) + "\n"
)
print(f"{len(blocks)} caras, {n} archivos descargados, fonts/poppins.css escrito")
