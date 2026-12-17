"""Localización de cookarobot.com: genera la web en inglés y francés a partir del español.

Lo usa build.py. Cada idioma es una copia de index.html (y de las páginas legales)
con cada frase sustituida por su traducción, servida bajo /en/ y /fr/ con las rutas
traducidas (/en/hospitals, /fr/hopitaux). Las traducciones viven en parts/<lang>-N.json
(diccionarios frase española → frase traducida; las frases salen de extract.py). Una frase
sin traducción se queda en español: `faltan(lang)` las lista.

Cómo encaja con el router de index.html: antes de </head> se inyecta window.__I18N con el
prefijo del idioma y la tabla de slugs; parse() quita el prefijo y traduce cada tramo de la
ruta al slug español, así los ids de las landings (l-hospitales…) no cambian.
"""
import glob
import io
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
LANGS = ["es", "en", "fr"]
NOMBRES = {"es": "Español", "en": "English", "fr": "Français"}

# slug español → slug del idioma, tramo a tramo (/clinicas/dental → /en/clinics/dental)
SLUGS = {
    "en": {
        "sectores": "sectors", "automatizaciones": "automations", "seguridad": "security",
        "despachos": "law-firms", "fondos": "investment-funds", "hospitales": "hospitals",
        "mantenimiento": "industry-maintenance", "gestorias": "agencies-insurance",
        "ingesta": "document-ingestion", "cita": "book-a-call", "clinicas": "clinics", "dental": "dental",
        "dermatologia": "dermatology", "estetica": "aesthetic", "oftalmologia": "ophthalmology",
        "general": "general", "pediatria": "paediatrics", "hoteles": "hotels", "hotel1": "hotel1", "hotel2": "hotel2", "hotel3": "hotel3", "hotel4": "hotel4", "aviso-legal": "legal-notice", "privacidad": "privacy", "cookies": "cookies",
    },
    "fr": {
        "sectores": "secteurs", "automatizaciones": "automatisations", "seguridad": "securite",
        "despachos": "cabinets-avocats", "fondos": "fonds-investissement", "hospitales": "hopitaux",
        "mantenimiento": "industrie-maintenance", "gestorias": "cabinets-gestion-assurances",
        "ingesta": "ingestion-documentaire", "cita": "rendez-vous", "clinicas": "cliniques", "dental": "dentaire",
        "dermatologia": "dermatologie", "estetica": "esthetique", "oftalmologia": "ophtalmologie",
        "general": "generale", "pediatria": "pediatrie", "hoteles": "hotels", "hotel1": "hotel1", "hotel2": "hotel2", "hotel3": "hotel3", "hotel4": "hotel4", "aviso-legal": "mentions-legales", "privacidad": "confidentialite", "cookies": "cookies",
    },
}
SLUGS["es"] = {}
ATTRS = ("placeholder", "alt", "title", "aria-label")
FIJAS = ("/fonts/", "/clinicalorien", "/presentaciones")  # rutas que no cambian de idioma


def load(lang):
    """Diccionario frase → traducción, unión de parts/<lang>-*.json (vacío para es)."""
    dic = {}
    for f in sorted(glob.glob(os.path.join(HERE, "parts", f"{lang}-*.json"))):
        dic.update(json.load(io.open(f, encoding="utf-8")))
    return dic


def path_for(lang, es_path):
    """'/clinicas/dental' → '/en/clinics/dental'; '/' → '/en/'; en español, igual."""
    if lang == "es" or es_path.startswith(FIJAS):
        return es_path
    if es_path in ("", "/"):
        return f"/{lang}/"
    return f"/{lang}/" + "/".join(SLUGS[lang].get(seg, seg) for seg in es_path.strip("/").split("/"))


def _href(lang, path):
    """Mapea una ruta interna con su #ancla: '/#productos' → '/en/#productos'."""
    base, _, frag = path.partition("#")
    return path_for(lang, base or "/") + ("#" + frag if frag else "")


def localize(doc, lang, dic):
    """Devuelve doc con las frases traducidas, los enlaces internos bajo /<lang>/ y window.__I18N."""
    if lang == "es":
        return doc

    def tx(m):
        raw = m.group(1)
        core = raw.strip()
        if core in dic:
            lead = raw[: len(raw) - len(raw.lstrip())]
            trail = raw[len(raw.rstrip()):]
            return ">" + lead + dic[core] + trail + "<"
        return m.group(0)

    def attr(m):
        return f'{m.group(1)}="{dic.get(m.group(2), m.group(2))}"'

    def js(m):  # literal '…' de un script: se traduce entero, escapando comillas
        key = m.group(1)
        if key in dic:
            return "'" + dic[key].replace("\\", "\\\\").replace("'", "\\'") + "'"
        return m.group(0)

    parts = re.split(r"(<(?:script|style)\b[^>]*>.*?</(?:script|style)>)", doc, flags=re.S)
    for i, p in enumerate(parts):
        if i % 2 == 1:
            if p.startswith("<script"):
                parts[i] = re.sub(r"'((?:[^'\\]|\\.)*)'", js, p)
            continue
        p = re.sub(r">([^<]+)<", tx, p)
        p = re.sub(r"\b(%s)=\"([^\"]*)\"" % "|".join(ATTRS), attr, p)
        p = re.sub(r'(<meta name="description" content=")([^"]*)"', lambda m: m.group(1) + dic.get(m.group(2), m.group(2)) + '"', p)
        parts[i] = p
    doc = "".join(parts)
    # enlaces internos (también los escritos en JS como href=\"/…\")
    doc = re.sub(r'href=(\\?")(/[^"\\?]*)', lambda m: "href=" + m.group(1) + _href(lang, m.group(2)), doc)
    doc = doc.replace('<html lang="es"', f'<html lang="{lang}"', 1)
    i18n = {"prefix": lang, "base": f"/{lang}/", "fwd": SLUGS[lang], "rev": {v: k for k, v in SLUGS[lang].items()}}
    doc = doc.replace("</head>", f"<script>window.__I18N={json.dumps(i18n, ensure_ascii=False)}</script>\n</head>", 1)
    return doc


def alternates(site, es_path):
    """<link rel=alternate hreflang> de una página en los tres idiomas (+ x-default = español)."""
    links = [f'<link rel="alternate" hreflang="{l}" href="{site}{path_for(l, es_path)}">' for l in LANGS]
    links.append(f'<link rel="alternate" hreflang="x-default" href="{site}{es_path}">')
    return "\n".join(links)


def switch_links(doc, es_path):
    """Apunta el selector de idioma (a[data-lang]) a la misma página en cada idioma."""
    return re.sub(r'data-lang="(es|en|fr)" href="[^"]*"', lambda m: f'data-lang="{m.group(1)}" href="{path_for(m.group(1), es_path)}"', doc)


def faltan(lang, strings_json=os.path.join(HERE, "strings.json")):
    """Frases de strings.json sin traducción en <lang>."""
    dic = load(lang)
    return [r["t"] for r in json.load(io.open(strings_json, encoding="utf-8")) if r["t"] not in dic]


def json_ld(site, lang, es_path, name_desc):
    """Datos estructurados (schema.org) de la home: Organization + WebSite, para la ficha de marca en Google."""
    org = {
        "@type": "Organization", "@id": site + "/#org", "name": "Cook a Robot", "legalName": "Santana Digital, S.L.",
        "url": site + "/", "email": "team@cookarobot.com", "description": name_desc,
        "address": {"@type": "PostalAddress", "streetAddress": "Calle del Calvario, 13", "postalCode": "28012", "addressLocality": "Madrid", "addressCountry": "ES"},
        "brand": [{"@type": "Brand", "name": n} for n in ("Cook a Robot", "LitigaPro Agents", "DocPro Agents", "AnalystPro Agents", "ClinicRobot Agents")],
    }
    web = {"@type": "WebSite", "url": site + path_for(lang, "/"), "name": "Cook a Robot", "inLanguage": lang, "publisher": {"@id": site + "/#org"}}
    data = {"@context": "https://schema.org", "@graph": [org, web]}
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + "</script>"

