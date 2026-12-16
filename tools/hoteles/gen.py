#!/usr/bin/env python3
"""Genera las landings de hoteles de cookarobot.com a partir de la plantilla de clínicas.

Reutiliza tools/clinicas/base.html (la landing dental tal cual se importó del artboard) y los
helpers de tools/clinicas/gen.py. Cuatro casos de uso con nombres provisionales, más un índice:

    /hoteles        hub con las cuatro tarjetas (como /clinicas)
    /hotel1         Operaciones: ronda de pisos y mantenimiento por voz y foto, estado de planta
    /hotel2         Cobro y administración: cuentas por cobrar, facturas de proveedor, no-shows
    /hotel3         Huésped y reputación: WhatsApp con el huésped, extras, reseñas, voz para reservas
    /hotel4         Datos y análisis: un espacio de datos bajo control y agentes analistas

Cada variante cambia TODOS los textos (BASE_T + sus propias sustituciones), las fotos simuladas,
el widget central, la ficha, los iconos y la escena del hero. Escribe en ../../index.html entre:

    <!-- hoteles:start --> … <!-- hoteles:end -->            hub + landings + microinteracciones
    <!-- hoteles-card:start --> … <!-- hoteles-card:end -->  la tarjeta de sector (home y /sectores)

y añade el filtro «Hoteles» a /sectores y las claves a la lista L del router si faltan.

Uso:  python tools/hoteles/gen.py
"""
import io
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "clinicas"))
import gen as cg  # noqa: E402  (tools/clinicas/gen.py)

INDEX = os.path.join(HERE, "..", "..", "index.html")
rep, raw, svg_tag, ico = cg.rep, cg.raw, cg.svg_tag, cg.ico
ORDER = ["hotel1", "hotel2", "hotel3", "hotel4"]

ICON_BED = '<path d="M3 18v-8a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2v8"/><path d="M3 14h18M7 8V6h4v2M13 8V6h4v2"/>'
ICON_STAR = '<path d="M12 3l2.7 5.6 6.1.9-4.4 4.3 1 6.1-5.4-2.9-5.4 2.9 1-6.1L3.2 9.5l6.1-.9z"/>'
ICON_EURO = '<path d="M17 6.5A6.5 6.5 0 0 0 7 10H4M7 14H4a6.5 6.5 0 0 0 10 3.5M5 12h9"/>'
ICON_CHAT = '<path d="M4 5h16v11H9l-5 4z"/><path d="M8 9h8M8 12h5"/>'
ICON_CHART = '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>'
ICON_DB = '<ellipse cx="12" cy="6" rx="8" ry="3"/><path d="M4 6v12c0 1.7 3.6 3 8 3s8-1.3 8-3V6M4 12c0 1.7 3.6 3 8 3s8-1.3 8-3"/>'
ICON_SHIELD = '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6z"/><path d="M9 12l2 2 4-4"/>'


# ----------------------------------------------------------------------------- fotos simuladas (100×100)
def _room():
    return ('<rect width="100" height="100" fill="#EDE6DA"/><rect y="68" width="100" height="32" fill="#C9B79C"/>'
            '<rect x="62" y="12" width="26" height="30" rx="2" fill="#BFD9F2" stroke="#FFFFFF" stroke-width="2.5"/><path d="M75 12v30M62 27h26" stroke="#FFFFFF" stroke-width="2"/>'
            '<rect x="10" y="34" width="46" height="16" rx="2" fill="#6B4F3A"/><rect x="8" y="48" width="50" height="22" rx="3" fill="#F7F3EC" stroke="#D9D2C5"/>'
            '<rect x="12" y="44" width="16" height="9" rx="3" fill="#FFFFFF" stroke="#D9D2C5"/><rect x="31" y="44" width="16" height="9" rx="3" fill="#FFFFFF" stroke="#D9D2C5"/>'
            '<path d="M8 58h50v12H8z" fill="#8A9BD6"/><rect x="8" y="70" width="50" height="4" fill="#6E7FB8"/>')


def _bath():
    tiles = "".join(f'<path d="M{i*20} 0v100" stroke="#FFFFFF" stroke-width="1.2"/>' for i in range(1, 5)) + "".join(f'<path d="M0 {i*20}h100" stroke="#FFFFFF" stroke-width="1.2"/>' for i in range(1, 5))
    return ('<rect width="100" height="100" fill="#DDE7EE"/>' + tiles +
            '<rect x="30" y="10" width="40" height="30" rx="3" fill="#C9D9E6" stroke="#FFFFFF" stroke-width="2"/>'
            '<ellipse cx="50" cy="66" rx="26" ry="11" fill="#FFFFFF" stroke="#B9C7D3" stroke-width="1.5"/><ellipse cx="50" cy="66" rx="18" ry="6.5" fill="#EEF3F7"/>'
            '<path d="M50 52v-8a4 4 0 0 1 8 0" fill="none" stroke="#8F96B8" stroke-width="3" stroke-linecap="round"/><rect x="24" y="77" width="52" height="16" rx="2" fill="#F4F7FA" stroke="#B9C7D3"/>')


def _tap(marked=True):
    return ('<rect width="100" height="100" fill="#DDE7EE"/><ellipse cx="50" cy="78" rx="34" ry="12" fill="#FFFFFF" stroke="#B9C7D3" stroke-width="1.5"/>'
            '<rect x="42" y="56" width="16" height="12" rx="3" fill="#A6ADC4"/><path d="M50 56V36a10 10 0 0 1 20 0v4" fill="none" stroke="#8F96B8" stroke-width="6" stroke-linecap="round"/>'
            '<rect x="64" y="38" width="12" height="6" rx="2" fill="#8F96B8"/><path d="M70 50c-3 4-3 7 0 7s3-3 0-7z" fill="#3F8BE5"/><path d="M70 62c-3 4-3 7 0 7s3-3 0-7z" fill="#3F8BE5" opacity=".7"/>'
            + ('<circle cx="70" cy="58" r="16" fill="none" stroke="#7B5CF0" stroke-width="1.6" stroke-dasharray="4 3"/>' if marked else ""))


def _carpet(marked=True):
    pat = "".join(f'<circle cx="{x}" cy="{y}" r="2.2" fill="#B04A4A" opacity=".55"/>' for x in range(8, 100, 16) for y in range(8, 100, 16))
    return ('<rect width="100" height="100" fill="#8E3A3A"/>' + pat +
            '<path d="M38 46c8-10 26-8 28 4 2 12-12 20-24 13-7-4-8-11-4-17z" fill="#4A1E1E" opacity=".85"/><path d="M44 50c3-4 11-3 12 2 0 5-6 8-10 5-3-2-3-5-2-7z" fill="#2D1010" opacity=".8"/>'
            + ('<circle cx="52" cy="54" r="21" fill="none" stroke="#C9D2FF" stroke-width="1.6" stroke-dasharray="4 3"/>' if marked else ""))


def _closet():
    return ('<rect width="100" height="100" fill="#EDE6DA"/><rect x="14" y="6" width="72" height="90" rx="2" fill="#F7F3EC" stroke="#CFC6B6" stroke-width="2"/>'
            '<path d="M14 24h72" stroke="#CFC6B6" stroke-width="2"/><path d="M24 24v-8h52v8" fill="none" stroke="#8F96B8" stroke-width="2"/>'
            '<path d="M34 30q-3 20 2 56h10q5-36 2-56z" fill="#FFFFFF" stroke="#D9D2C5"/><path d="M58 30q-3 20 2 56h10q5-36 2-56z" fill="#FFFFFF" stroke="#D9D2C5" opacity=".5" stroke-dasharray="3 2"/>'
            '<path d="M38 30v-5h4v5M62 30v-5h4v5" stroke="#8F96B8" stroke-width="1.5" fill="none"/><circle cx="66" cy="55" r="12" fill="none" stroke="#7B5CF0" stroke-width="1.6" stroke-dasharray="4 3"/>')


def _minibar():
    bottles = "".join(f'<rect x="{x}" y="{y}" width="7" height="16" rx="2" fill="{c}"/>' for x, y, c in [(22, 24, "#3F8BE5"), (32, 24, "#2E8B57"), (42, 24, "#E5A33F"), (22, 52, "#B04A4A"), (34, 52, "#F2F2F2"), (46, 52, "#3F5BF0")])
    return ('<rect width="100" height="100" fill="#2B2F3A"/><rect x="14" y="12" width="72" height="80" rx="4" fill="#3A3F4D" stroke="#5B6172" stroke-width="2"/>'
            '<path d="M14 44h72M14 72h72" stroke="#5B6172" stroke-width="2"/>' + bottles + '<rect x="60" y="30" width="18" height="10" rx="2" fill="#E9A39A"/><rect x="62" y="58" width="16" height="10" rx="2" fill="#F2E3D6"/>')


def _breakfast():
    return ('<rect width="100" height="100" fill="#D9C4A1"/><circle cx="46" cy="54" r="28" fill="#FFFFFF" stroke="#D9D2C5" stroke-width="2"/><circle cx="46" cy="54" r="21" fill="#F7F3EC"/>'
            '<path d="M32 56c4-10 20-14 28-6 4 5-2 12-10 12-9 0-16-1-18-6z" fill="#E5A33F"/><path d="M36 52c6-2 14-3 20 0" stroke="#C97F1E" stroke-width="1.5" fill="none"/>'
            '<circle cx="78" cy="30" r="12" fill="#FFFFFF" stroke="#D9D2C5" stroke-width="2"/><circle cx="78" cy="30" r="8" fill="#5A3A22"/><path d="M90 26q6 4 0 9" fill="none" stroke="#D9D2C5" stroke-width="2.5"/>')


def _spa():
    return ('<rect width="100" height="100" fill="#D6EBE7"/><path d="M0 70q25-14 50 0t50 0v30H0z" fill="#8CCBC0"/><path d="M0 80q25-12 50 0t50 0v20H0z" fill="#5FB3A5"/>'
            '<rect x="30" y="18" width="40" height="30" rx="4" fill="#FFFFFF" stroke="#C9DDD8" stroke-width="2"/><path d="M36 26h28M36 33h28M36 40h20" stroke="#C9DDD8" stroke-width="3" stroke-linecap="round"/>'
            '<circle cx="80" cy="18" r="6" fill="#FFFFFF" opacity=".8"/><circle cx="88" cy="28" r="4" fill="#FFFFFF" opacity=".6"/>')


def _doc(acc, marked=False, kind="factura"):
    lines = "".join(f'<rect x="22" y="{y}" width="{w}" height="3.5" rx="1.5" fill="#CFD3E0"/>' for y, w in [(40, 50), (48, 42), (56, 54), (64, 36)])
    hot = '<rect x="20" y="53" width="60" height="9" rx="3" fill="none" stroke="#7B5CF0" stroke-width="1.5" stroke-dasharray="4 3"/>' if marked else ""
    head = f'<rect x="14" y="8" width="72" height="22" rx="3" fill="{acc}"/><rect x="22" y="15" width="30" height="4" rx="2" fill="#FFFFFF" opacity=".9"/><rect x="22" y="22" width="18" height="3" rx="1.5" fill="#FFFFFF" opacity=".6"/>'
    foot = '<rect x="22" y="78" width="26" height="4" rx="2" fill="#8F96B8"/><rect x="58" y="76" width="20" height="8" rx="2" fill="#121833"/>' if kind == "factura" else '<rect x="22" y="76" width="56" height="8" rx="2" fill="#EEF0FA"/><path d="M26 80h20M50 80h24" stroke="#8F96B8" stroke-width="2"/>'
    return f'<rect width="100" height="100" fill="#EEF0FA"/><rect x="14" y="8" width="72" height="84" rx="3" fill="#FFFFFF" stroke="#D9DCEA"/>{head}{lines}{foot}{hot}'


def _source(kind):
    bg, acc = {"pms": ("#121833", "#7D91FF"), "conta": ("#1E2A6B", "#6FD39C"), "ota": ("#3F5BF0", "#FFFFFF"), "chm": ("#2B3566", "#E5A33F")}[kind]
    icon = {"pms": '<rect x="30" y="34" width="40" height="30" rx="4" fill="none" stroke="ACC" stroke-width="4"/><path d="M30 44h40M42 34v30" stroke="ACC" stroke-width="3"/>',
            "conta": '<path d="M34 64V48M46 64V38M58 64V52M70 64V30" stroke="ACC" stroke-width="6" stroke-linecap="round"/>',
            "ota": '<circle cx="50" cy="50" r="18" fill="none" stroke="ACC" stroke-width="4"/><path d="M32 50h36M50 32c-8 10-8 26 0 36M50 32c8 10 8 26 0 36" stroke="ACC" stroke-width="3" fill="none"/>',
            "chm": '<rect x="28" y="30" width="18" height="14" rx="3" fill="ACC"/><rect x="54" y="30" width="18" height="14" rx="3" fill="ACC"/><rect x="41" y="56" width="18" height="14" rx="3" fill="ACC"/><path d="M37 44v6h26v-6M50 50v6" stroke="ACC" stroke-width="2.5" fill="none"/>'}[kind].replace("ACC", acc)
    label = {"pms": "PMS", "conta": "CONTABILIDAD", "ota": "OTAs", "chm": "CHANNEL MGR"}[kind]
    return f'<rect width="100" height="100" fill="{bg}"/>{icon}<text x="50" y="86" text-anchor="middle" font-size="9" font-weight="700" fill="{acc}" font-family="Poppins, Inter, sans-serif" letter-spacing="1">{label}</text>'


def _chart(kind="bars"):
    if kind == "line":
        return ('<rect width="100" height="100" fill="#FFFFFF"/><path d="M10 80h80" stroke="#E6E7EE" stroke-width="1.5"/><path d="M10 64L30 58 50 50 70 40 90 26" fill="none" stroke="#3F5BF0" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
                '<path d="M10 64L30 58 50 50 70 40 90 26V80H10z" fill="#3F5BF0" opacity=".12"/><circle cx="90" cy="26" r="5" fill="#3F5BF0"/>')
    return ('<rect width="100" height="100" fill="#FFFFFF"/><path d="M12 82h76" stroke="#E6E7EE" stroke-width="1.5"/>'
            '<rect x="16" y="46" width="12" height="36" rx="3" fill="#C9D2FF"/><rect x="34" y="34" width="12" height="48" rx="3" fill="#7D91FF"/><rect x="52" y="52" width="12" height="30" rx="3" fill="#C9D2FF"/><rect x="70" y="22" width="12" height="60" rx="3" fill="#3F5BF0"/>')


PHOTOS = {
    "hotel1": {
        "Frontal": ("Habitación", _room), "Oclusal": ("Baño", _bath), "Lateral": ("Grifo del lavabo", _tap),
        "Foto frontal del caso": ("Moqueta · mancha", _carpet), "Oclusal superior": ("Grifo del lavabo", _tap), "Lateral derecha": ("Armario · falta albornoz", _closet),
        "Foto frontal": ("Moqueta", _carpet), "Oclusal inferior": ("Baño", _bath), "Lateral izquierda": ("Cama", _room), "Radiografía": ("Minibar", _minibar),
        "Antes del tratamiento": ("Habitación 312", _room), "Después del tratamiento": ("Desayuno", _breakfast), "Antes": ("Habitación", _room), "Después": ("Desayuno", _breakfast),
    },
    "hotel2": {
        "Frontal": ("Factura de agencia", lambda: _doc("#3F5BF0")), "Oclusal": ("Factura de proveedor", lambda: _doc("#2E8B57")), "Lateral": ("Extracto", lambda: _doc("#121833", kind="extracto")),
        "Foto frontal del caso": ("Factura Pescados Mar", lambda: _doc("#2E8B57", marked=True)), "Oclusal superior": ("Albarán 0921", lambda: _doc("#8F96B8", kind="extracto")), "Lateral derecha": ("Pedido P-2211", lambda: _doc("#E5A33F")),
        "Foto frontal": ("Factura", lambda: _doc("#2E8B57")), "Oclusal inferior": ("Albarán", lambda: _doc("#8F96B8", kind="extracto")), "Lateral izquierda": ("Pedido", lambda: _doc("#E5A33F")), "Radiografía": ("Extracto bancario", lambda: _doc("#121833", kind="extracto")),
        "Antes del tratamiento": ("Facturas", lambda: _doc("#3F5BF0")), "Después del tratamiento": ("Extracto", lambda: _doc("#121833", kind="extracto")), "Antes": ("Facturas", lambda: _doc("#3F5BF0")), "Después": ("Extracto", lambda: _doc("#121833", kind="extracto")),
    },
    "hotel3": {
        "Frontal": ("Habitación", _room), "Oclusal": ("Desayuno", _breakfast), "Lateral": ("Spa", _spa),
        "Foto frontal del caso": ("Habitación superior", _room), "Oclusal superior": ("Desayuno", _breakfast), "Lateral derecha": ("Spa", _spa),
        "Foto frontal": ("Habitación", _room), "Oclusal inferior": ("Desayuno", _breakfast), "Lateral izquierda": ("Spa", _spa), "Radiografía": ("Minibar", _minibar),
        "Antes del tratamiento": ("Habitación 312", _room), "Después del tratamiento": ("Desayuno", _breakfast), "Antes": ("Habitación", _room), "Después": ("Desayuno", _breakfast),
    },
    "hotel4": {
        "Frontal": ("PMS", lambda: _source("pms")), "Oclusal": ("Contabilidad", lambda: _source("conta")), "Lateral": ("OTAs", lambda: _source("ota")),
        "Foto frontal del caso": ("Margen por canal", _chart), "Oclusal superior": ("Ocupación", lambda: _chart("line")), "Lateral derecha": ("Channel manager", lambda: _source("chm")),
        "Foto frontal": ("Margen por canal", _chart), "Oclusal inferior": ("PMS", lambda: _source("pms")), "Lateral izquierda": ("Contabilidad", lambda: _source("conta")), "Radiografía": ("OTAs", lambda: _source("ota")),
        "Antes del tratamiento": ("Ocupación", lambda: _chart("line")), "Después del tratamiento": ("Margen", _chart), "Antes": ("Ocupación", lambda: _chart("line")), "Después": ("Margen", _chart),
    },
}
HERO_FOTOS = {
    "hotel1": [("Moqueta · mancha", _carpet), ("Grifo del lavabo", _tap), ("Armario · falta albornoz", _closet)],
    "hotel2": [("Factura F-0380", lambda: _doc("#3F5BF0", marked=True)), ("Factura F-0381", lambda: _doc("#3F5BF0")), ("Extracto", lambda: _doc("#121833", kind="extracto"))],
    "hotel3": [("Habitación superior", _room), ("Desayuno", _breakfast), ("Spa", _spa)],
    "hotel4": [("PMS", lambda: _source("pms")), ("Contabilidad", lambda: _source("conta")), ("OTAs", lambda: _source("ota"))],
}


# ----------------------------------------------------------------------------- widgets centrales
def _pal(dark):
    return dict(ink="#FFFFFF" if dark else "#121833", sub="#C3C7DA" if dark else "#545B78", fill="#232B52" if dark else "#FFFFFF", line="#3A4685" if dark else "#C9D2FF")


ROOMS = [("301", "ok"), ("302", "ok"), ("303", "cli"), ("304", "ok"), ("305", "cli"), ("306", "pend"),
         ("307", "ok"), ("308", "ok"), ("309", "pend"), ("310", "cli"), ("311", "ok"), ("312", "inc"),
         ("313", "ok"), ("314", "cli"), ("315", "ok"), ("316", "pend"), ("317", "ok"), ("318", "blk")]
COL = {"ok": ("#2E8B57", "#FFFFFF"), "cli": ("#3F5BF0", "#FFFFFF"), "pend": ("#C9D2FF", "#121833"), "inc": ("#E5484D", "#FFFFFF"), "blk": ("#8F96B8", "#FFFFFF")}


def planta(dark, big=False):
    p = _pal(dark)
    w, hgt, gap = 34, 22, 4
    cells = []
    for i, (n, st) in enumerate(ROOMS):
        x, y = (i % 6) * (w + gap), (i // 6) * (hgt + gap)
        bg, fg = COL[st]
        ring = f'<rect x="{x-1.5}" y="{y-1.5}" width="{w+3}" height="{hgt+3}" rx="7" fill="none" stroke="#E5484D" stroke-width="1.2" stroke-dasharray="3 2"/>' if st == "inc" else ""
        cells.append(f'{ring}<rect x="{x}" y="{y}" width="{w}" height="{hgt}" rx="5" fill="{bg}"/><text x="{x+w/2}" y="{y+hgt/2+3.2}" text-anchor="middle" font-size="9" font-weight="700" fill="{fg}" font-family="Poppins, Inter, sans-serif">{n}</text>')
    W, H = 6 * w + 5 * gap, 3 * hgt + 2 * gap
    svg = f'<svg viewBox="-2 -2 {W+4} {H+4}" style="width: 100%; max-width: {"460px" if big else "300px"}; display: block; margin: 0 auto" aria-hidden="true">{"".join(cells)}</svg>'
    chips = "".join(f'<span style="display: inline-flex; align-items: center; gap: 5px; font-size: {"11px" if big else "9px"}; font-weight: 700; padding: 3px 8px; border-radius: 99px; background: {p["fill"]}; border: 1px solid {p["line"]}; color: {p["ink"]}"><i style="width: 7px; height: 7px; border-radius: 4px; background: {COL[s][0]}"></i>{t}</span>' for t, s in [("Lista", "ok"), ("Ocupada", "cli"), ("Pendiente", "pend"), ("Incidencia", "inc"), ("Bloqueada", "blk")])
    hdr = f'<p style="margin: 0; font-size: 12px; font-weight: 700; color: {p["sub"]}">Planta 3 · 18 habitaciones · 14 salidas hoy</p>' if big else ""
    return f'{hdr}{svg}<div style="display: flex; gap: 6px; flex-wrap: wrap; justify-content: center">{chips}</div>'


def aging(dark, big=False):
    p = _pal(dark)
    rows = [("0–30 días", "21.600 €", 100, "#3F5BF0"), ("31–60 días", "9.120 €", 42, "#7B5CF0"), ("61–90 días", "2.340 €", 11, "#E5A33F"), ("+90 días", "880 €", 4, "#E5484D")]
    fs = "12px" if big else "10px"
    out = "".join(
        f'<div style="display: grid; grid-template-columns: {"86px" if big else "66px"} 1fr {"74px" if big else "58px"}; align-items: center; gap: 8px"><p style="margin: 0; font-size: {fs}; font-weight: 700; color: {p["ink"]}; white-space: nowrap">{l}</p>'
        f'<div style="height: {"12px" if big else "9px"}; border-radius: 6px; background: {p["fill"]}; border: 1px solid {p["line"]}; overflow: hidden"><i style="display: block; height: 100%; width: {w}%; background: {c}; border-radius: 6px"></i></div>'
        f'<p style="margin: 0; font-size: {fs}; font-weight: 800; color: {p["ink"]}; text-align: right; font-variant-numeric: tabular-nums; white-space: nowrap">{v}</p></div>' for l, v, w, c in rows)
    hdr = f'<p style="margin: 0; font-size: 12px; font-weight: 700; color: {p["sub"]}">Pendiente de cobro · 33.940 € · 31 facturas</p>' if big else ""
    chip = f'<span style="font-size: {"11px" if big else "9px"}; font-weight: 700; padding: 3px 8px; border-radius: 99px; background: #E5484D; color: #FFFFFF">Viajes Norte · 2.340 € · 31 d</span>'
    return f'{hdr}<div style="display: flex; flex-direction: column; gap: {"8px" if big else "5px"}">{out}</div><div style="display: flex; gap: 6px; flex-wrap: wrap">{chip}</div>'


def reviews(dark, big=False):
    p = _pal(dark)
    rows = [("Booking", "8/10", "«Great location, breakfast could…»", "Respondida", "#2E8B57"), ("Google", "3★", "«Ruido por la noche en la 204»", "Dirección", "#E5484D"), ("TripAdvisor", "5/5", "«Le personnel est adorable»", "Respondida", "#2E8B57")]
    fs = "12px" if big else "10px"
    out = "".join(
        f'<div style="display: flex; align-items: center; gap: 8px; padding: {"8px 10px" if big else "5px 8px"}; border-radius: 10px; background: {p["fill"]}; border: 1px solid {p["line"]}">'
        f'<p style="margin: 0; font-size: {fs}; font-weight: 800; color: {p["ink"]}; flex: none; width: {"74px" if big else "64px"}">{s}</p><p style="margin: 0; font-size: {fs}; font-weight: 700; color: {p["ink"]}; flex: none">{n}</p>'
        f'<p style="margin: 0; font-size: {fs}; color: {p["sub"]}; flex: 1; min-width: 0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis">{t}</p>'
        f'<span style="font-size: {"10px" if big else "8px"}; font-weight: 700; padding: 2px 7px; border-radius: 99px; background: {c}; color: #FFFFFF; flex: none">{st}</span></div>' for s, n, t, st, c in rows)
    hdr = f'<p style="margin: 0; font-size: 12px; font-weight: 700; color: {p["sub"]}">Noviembre · 43 reseñas · nota media 8,7</p>' if big else ""
    return f'{hdr}<div style="display: flex; flex-direction: column; gap: {"8px" if big else "5px"}">{out}</div>'


def kpis(dark, big=False):
    p = _pal(dark)
    tiles = [("Ocupación", "78 %", "+4 pts"), ("ADR", "142 €", "+6 €"), ("RevPAR", "111 €", "+9 €"), ("Margen", "31 %", "+2 pts")]
    fs = ("11px", "18px") if big else ("8px", "13px")
    out = "".join(f'<div style="flex: 1; min-width: 0; padding: {"10px 12px" if big else "6px 8px"}; border-radius: 10px; background: {p["fill"]}; border: 1px solid {p["line"]}"><p style="margin: 0; font-size: {fs[0]}; color: {p["sub"]}; white-space: nowrap">{l}</p><p style="margin: 0; font-size: {fs[1]}; font-weight: 800; color: {p["ink"]}; line-height: 1.1; white-space: nowrap">{v} <span style="font-size: {fs[0]}; color: #2E8B57">{d}</span></p></div>' for l, v, d in tiles)
    ch = [("Directa", 34, "#3F5BF0"), ("Booking", 19, "#7B5CF0"), ("Expedia", 17, "#C9D2FF"), ("Agencias", 22, "#E5A33F")]
    bars = "".join(f'<div style="display: grid; grid-template-columns: {"70px" if big else "52px"} 1fr 36px; align-items: center; gap: 8px"><p style="margin: 0; font-size: {fs[0]}; font-weight: 700; color: {p["ink"]}">{l}</p><div style="height: {"10px" if big else "7px"}; border-radius: 5px; background: {p["fill"]}; border: 1px solid {p["line"]}; overflow: hidden"><i style="display: block; height: 100%; width: {w*2.6}%; background: {c}"></i></div><p style="margin: 0; font-size: {fs[0]}; font-weight: 800; color: {p["ink"]}; text-align: right">{w} %</p></div>' for l, w, c in ch)
    hdr = f'<p style="margin: 0; font-size: 12px; font-weight: 700; color: {p["sub"]}">Noviembre · frente a noviembre de 2025 · margen por canal</p>' if big else ""
    return f'{hdr}<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(clamp({"112px, calc((472px - 100%) * 999)" if big else "76px, calc((319px - 100%) * 999)"}, 45%), 1fr)); gap: {"8px" if big else "5px"}">{out}</div><div style="display: flex; flex-direction: column; gap: {"6px" if big else "4px"}">{bars}</div>'


# ----------------------------------------------------------------------------- sellos (88px, 120×120)
BADGE = {
    "hotel": '<rect x="22" y="30" width="76" height="76" rx="8" fill="#FFFFFF" stroke="#C9D2FF" stroke-width="10"/><path d="M14 30h92" stroke="#7D91FF" stroke-width="10" stroke-linecap="round"/><g fill="#3F5BF0"><rect x="38" y="46" width="12" height="12" rx="3"/><rect x="58" y="46" width="12" height="12" rx="3"/><rect x="78" y="46" width="12" height="12" rx="3"/><rect x="38" y="66" width="12" height="12" rx="3"/><rect x="58" y="66" width="12" height="12" rx="3"/><rect x="78" y="66" width="12" height="12" rx="3"/></g><rect x="52" y="84" width="16" height="22" rx="3" fill="#7D91FF"/>',
    "guest": '<rect x="34" y="10" width="52" height="100" rx="12" fill="#FFFFFF" stroke="#C9D2FF" stroke-width="8"/><path d="M44 62V50a3 3 0 0 1 3-3h26a3 3 0 0 1 3 3v12" fill="none" stroke="#3F5BF0" stroke-width="5" stroke-linecap="round"/><path d="M42 62h36M48 47v-4h8v4M64 47v-4h8v4" stroke="#3F5BF0" stroke-width="4" stroke-linecap="round" fill="none"/><path d="M48 86h24" stroke="#7D91FF" stroke-width="6" stroke-linecap="round"/>',
    "euro": '<circle cx="60" cy="60" r="40" fill="#FFFFFF" stroke="#C9D2FF" stroke-width="10"/><path d="M76 44a20 20 0 0 0-32 12h-8M36 64h8a20 20 0 0 0 32 12M40 60h26" fill="none" stroke="#3F5BF0" stroke-width="7" stroke-linecap="round"/>',
    "pay": '<rect x="34" y="10" width="52" height="100" rx="12" fill="#FFFFFF" stroke="#C9D2FF" stroke-width="8"/><rect x="42" y="34" width="36" height="24" rx="5" fill="#3F5BF0"/><path d="M42 42h36" stroke="#FFFFFF" stroke-width="4"/><path d="M48 80l8 8 16-16" stroke="#7D91FF" stroke-width="7" fill="none" stroke-linecap="round" stroke-linejoin="round"/>',
    "chat": '<path d="M18 26h84v52H54l-24 20V78H18z" fill="#FFFFFF" stroke="#C9D2FF" stroke-width="10" stroke-linejoin="round"/><path d="M38 46h44M38 60h28" stroke="#3F5BF0" stroke-width="7" stroke-linecap="round"/>',
    "db": '<ellipse cx="60" cy="34" rx="38" ry="14" fill="#FFFFFF" stroke="#C9D2FF" stroke-width="10"/><path d="M22 34v52c0 8 17 14 38 14s38-6 38-14V34" fill="#FFFFFF" stroke="#C9D2FF" stroke-width="10"/><path d="M22 60c0 8 17 14 38 14s38-6 38-14" fill="none" stroke="#7D91FF" stroke-width="8"/><circle cx="60" cy="34" r="8" fill="#3F5BF0"/>',
    "shield": '<path d="M60 12l40 14v30c0 26-17 42-40 50-23-8-40-24-40-50V26z" fill="#FFFFFF" stroke="#C9D2FF" stroke-width="10" stroke-linejoin="round"/><path d="M44 60l12 12 22-24" fill="none" stroke="#3F5BF0" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>',
}
AVATAR = {
    "company": '<rect width="100" height="100" fill="#EEF0FA"/><rect x="26" y="30" width="48" height="52" rx="4" fill="#3F5BF0"/><path d="M20 30h60" stroke="#7B5CF0" stroke-width="6" stroke-linecap="round"/><g fill="#FFFFFF"><rect x="34" y="40" width="8" height="8" rx="1.5"/><rect x="46" y="40" width="8" height="8" rx="1.5"/><rect x="58" y="40" width="8" height="8" rx="1.5"/><rect x="34" y="54" width="8" height="8" rx="1.5"/><rect x="46" y="54" width="8" height="8" rx="1.5"/><rect x="58" y="54" width="8" height="8" rx="1.5"/><rect x="44" y="68" width="12" height="14" rx="2"/></g>',
    "db": '<rect width="100" height="100" fill="#121833"/><ellipse cx="50" cy="32" rx="28" ry="10" fill="#7D91FF"/><path d="M22 32v36c0 6 12 10 28 10s28-4 28-10V32" fill="#3F5BF0"/><path d="M22 50c0 6 12 10 28 10s28-4 28-10" fill="none" stroke="#C9D2FF" stroke-width="3"/><ellipse cx="50" cy="32" rx="28" ry="10" fill="none" stroke="#C9D2FF" stroke-width="3"/>',
}


# ----------------------------------------------------------------------------- textos base (hotel1) y variantes
BASE_T = {
    "Un portal para la clínica, casos clínicos que se hacen solos con voz y foto, y un portal para cada paciente. Conectados y trabajando con agentes de IA.":
        "Un portal para el hotel, partes de operaciones que se hacen solos con voz y foto, y un portal para cada huésped. Conectados y trabajando con agentes de IA.",
    "Lo que firma el dentista en la clínica llega solo al portal del paciente. Sin volver a teclear nada.": "Lo que cierra el equipo en el hotel llega solo al huésped. Sin volver a teclear nada.",
    "01 · CLÍNICA": ("01 · HOTEL", 2), "Portal de la clínica": ("Portal del hotel", 3),
    "Agenda, pacientes, cobros y un copiloto al que se le habla.": "Facturación, cobros, proveedores, reseñas y un copiloto al que se le habla.",
    "02 · CASOS CLÍNICOS": ("02 · OPERACIONES", 2), "Casos clínicos con IA": ("Partes con IA", 3),
    "El dentista habla y hace fotos. La IA prepara el informe y el presupuesto.": "Pisos y mantenimiento hablan y hacen fotos. La IA abre el parte y la orden de trabajo.",
    "03 · PACIENTE": ("03 · HUÉSPED", 2), "Portal del paciente": ("Portal del huésped", 3),
    "Citas, su estudio, presupuesto, pagos y mensajes, desde el móvil.": "Llegada, estancia, extras, factura y mensajes, desde el móvil.",
    # 01
    "Todo lo que hoy hacéis en el software de gestión, en una herramienta vuestra y con IA.": "Todo lo que hoy repartís entre el PMS, el Excel y el correo, en una herramienta vuestra y con IA.",
    "Pacientes e historial": "Cuentas por cobrar", "Ficha, alertas médicas, fotos y radiografías en una sola vista.": "Agencias, empresas y grupos: quién debe qué, desde cuándo y el recordatorio ya enviado.",
    "Agenda": "Proveedores y reseñas", "Semana de un vistazo, lista de espera y recordatorios por WhatsApp.": "Facturas leídas y casadas con el pedido; reseñas con la respuesta propuesta en su idioma.",
    "Periodontograma": "Estado de planta", "Las dos arcadas, comparadas con la revisión anterior.": "Cada habitación con su estado y sus incidencias, comparado con ayer.",
    "Datáfono, link de pago y domiciliación, con VeriFactu.": "Datáfono, link de pago, cargo de no-show y domiciliación, con VeriFactu.",
    "HISTORIAL": "CUENTA POR COBRAR", "Martina R. · 9 años": "Viajes Norte S.L. · agencia", "Ortodoncia infantil · revisión 6 de 18": "Crédito a 30 días · 4 facturas abiertas",
    "Alergia: látex": "Vencido: 31 días", "Brackets": "Agencia",
    "Revisión": "Recordatorio", "Cambio de arco. Encía algo inflamada en el 4.2.": "Segundo recordatorio por email, con el extracto. Abierto, sin respuesta.",
    "Fotos": "Vencimiento", "6 fotos intraorales, clasificadas por zona.": "F-2026-0380 vence sin pago y pasa a cuentas por cobrar.",
    "Colocación": "Facturas", "Brackets superiores e inferiores.": "Cuatro facturas de grupos de septiembre: 2.340 € en total.",
    "Cobrado en diciembre": "Cobrado en noviembre", "↑ 12 % frente a noviembre": "↑ 8 % frente a octubre",
    "Cuota ortodoncia": "No-show · hab. 207", "Datáfono · F-2026-0412": "Cargo a tarjeta · F-2026-0412", "150 €": "145 €",
    "Limpieza": "Evento · sala Goya", "60 €": "5.800 €", "Fase 2 · ortodoncia": "Empresa Alfa · mensual",
    "CASO CLÍNICO · FOTOS": "RONDA · FOTOS", " Clasificadas por zona y unidas al caso": " Clasificadas por zona y unidas al parte",
    # 02
    "El dentista habla y hace fotos durante la consulta. La IA ordena el expediente y prepara el caso. Nada sale sin su firma.":
        "La gobernanta y mantenimiento hablan y hacen fotos durante la ronda. La IA ordena el parte y abre lo que haga falta. Nada se cierra sin su visto bueno.",
    "Hoy · Gabinete 1": "Hoy · Planta 3", "Elige paciente": "Elige habitación",
    "Martina R.": "301", "09:30 · Ortodoncia infantil": "Salida · 11:00", "Pablo S.": "312", "10:15 · Brackets": "Salida · revisión",
    "Elena G.": "305", "11:00 · Primera visita": "Cliente · limpieza", "Hugo M.": "318", "12:00 · Sellados": "Bloqueada · mantenimiento",
    "1 · Paciente": "1 · Habitación", "Pablo S. · Brackets": ("312 · Salida", 2),
    "«…cambio de arco, ": "«…mancha en la moqueta, ", "encía inflamada en el 4.2": "el grifo del lavabo gotea", ", reforzar higiene…»": ", falta un albornoz…»",
    "Cambios para la ficha": "Cambios para el parte", "Enviar al expediente": "Enviar a recepción",
    "Encía inflamada en el 4.2": "Grifo del lavabo gotea", "→ Periodontograma": "→ Mantenimiento",
    "Cambio de arco 0.016 NiTi": "Moqueta · limpieza en profundidad", "→ Plan": "→ Pisos",
    "Reforzar higiene en casa": "Falta un albornoz", "→ Recomendaciones": "→ Lencería",
    "Próxima revisión en 6 semanas": "Habitación lista a las 14:10", "→ Agenda": "→ Recepción",
    "CASO LISTO PARA FIRMAR": "PARTE LISTO PARA CERRAR", "Informe, plan, presupuesto y consentimiento, con vuestras plantillas.": "Orden de trabajo, aviso a recepción y lista de reposición, con vuestras plantillas.",
    # 03
    "La clínica en su bolsillo. Un paciente que entiende su tratamiento lo acepta antes y vuelve.": "El hotel en su bolsillo. Un huésped que lo tiene todo claro llega antes, gasta más y deja una reseña.",
    "Sin contraseñas. Rellena su cuestionario antes de venir.": "Sin contraseñas ni app. Hace el check-in y sube su documento antes de llegar.",
    "Pide y mueve citas": "Pide lo que necesita", "Ve los huecos libres reales y recibe recordatorios.": "Hora de llegada, parking, cuna o late check-out, por WhatsApp o desde el portal.",
    "Entiende su caso": "Añade extras", "Su estudio con fotos, un vídeo de la doctora y las fases.": "Desayuno, habitación superior, spa o traslado, con un toque y al precio del día.",
    "Acepta y paga": "Paga y se lleva la factura", "En una vez, por fases o domiciliado. Facturas siempre a mano.": "Al llegar, al salir o domiciliado si es empresa. Facturas siempre a mano.",
    "Hola, Pablo": "Hola, Hugo", "Tu tratamiento": "Tu estancia", "Antes": "Habitación", "Objetivo": "Desayuno",
    "Revisión 6 de 18": "Noche 1 de 3 · hab. 312", "PRÓXIMA CITA": "LLEGADA", "Martes 16 · 10:30": "Martes 16 · 19:00", "Aceptar y pagar": "Añadir late check-out",
    # 04
    "Se añaden cuando queráis: cada agente se implanta una vez, adaptado a vuestro flujo de trabajo, y se paga solo por lo que trabaja.": "Se añaden cuando queráis: cada agente se implanta una vez, adaptado a vuestra operativa, y se paga solo por lo que trabaja.",
    "Agente de estudio clínico": "Agente de cobro a agencias y empresas", "De fotos, radiografías y dictado salen el informe, el plan y el presupuesto.": "Reclama cada factura vencida por email y teléfono, con el tono del hotel, y escala cuando toca.",
    "Agente de seguimiento": "Agente de facturas de proveedor", "Documenta cada revisión del tratamiento hasta el alta.": "Lee, casa con pedido y albarán, y detecta duplicados y subidas de precio.",
    "Agente de ingesta": "Agente de reseñas", "Pasa el dictado y las fotos de la visita al expediente.": "Responde en el idioma del huésped en menos de 24 horas y avisa a dirección de las quejas reales.",
    "Agente de presupuestos": "Agente de no-shows", "Lo que se ve en una revisión se convierte en presupuesto, con vuestras tarifas.": "Detecta la reserva no presentada, aplica vuestra política y cobra la tarjeta.",
    "Llama para confirmar citas, recordar revisiones y llenar los huecos con la lista de espera.": "Confirma llegadas, avisa de cambios y rellena huecos con la lista de espera.",
    "Agente de cobros": "Agente de partes", "Datáfono, link de pago y domiciliación, con VeriFactu y Holded.": "Pasa el dictado y las fotos de la ronda al parte y a la orden de trabajo.",
    "Agente de voz para citas médicas": "Agente de voz para reservas",
    "Atiende al paciente por voz, por teléfono o desde la app: entiende lo que necesita, mira la agenda real y le da, mueve o cancela la cita. Las dudas clínicas pasan siempre al equipo.":
        "Atiende por teléfono o desde la web: entiende lo que necesita, mira la disponibilidad real y crea, mueve o cancela la reserva. Las peticiones especiales pasan siempre al equipo.",
    "Cita creada": "Reserva creada", "«Quería mover la revisión de mi hija al jueves por la tarde.» → ": "«Quería una doble con vistas para el puente, dos noches.» → ", "Jueves 18 · 17:30": "Vie 5 – Dom 7 · doble superior",
    # datos
    "El dato es de la clínica": "El dato es del hotel", "Infraestructura en cuentas de la clínica, cifrada y en Europa. Vosotros decidís quién entra y qué ve.": "Infraestructura en cuentas del hotel, cifrada y en Europa. Vosotros decidís quién entra y qué ve.",
    "DATOS DE SALUD": "DATOS DE HUÉSPEDES", "Base de datos e IA a nombre de la clínica, en servidores europeos.": "Base de datos e IA a nombre del hotel, en servidores europeos.",
    "Pensado para datos de salud": "Pensado para datos de huéspedes", "RGPD, accesos por persona y registro de quién ve y hace qué.": "RGPD, parte de viajeros, accesos por persona y registro de quién ve y hace qué.",
    "La IA no diagnostica": "La IA no decide precios", "Prepara borradores. La decisión y la firma son del dentista.": "Prepara borradores y propuestas. La decisión es del hotel, y las tarjetas nunca pasan por nosotros.",
    # cómo
    "Dos meses en total. Primero la clínica, que ya usáis en el mes 1; después los casos clínicos con IA y el portal del paciente.": "Dos meses en total. Primero el portal del hotel, que ya usáis en el mes 1; después los partes con IA y el portal del huésped.",
    "De vuestra operativa a una clínica con agentes": "De vuestra operativa a un hotel con agentes",
    "Nos sentamos con vuestro equipo, vemos cómo trabajáis hoy y recogemos vuestras plantillas, tarifas y procesos.": "Nos sentamos con recepción, pisos y administración, vemos cómo trabajáis hoy y recogemos vuestras tarifas, políticas y plantillas.",
    "Construimos vuestra plataforma por fases: primero la clínica, después los casos clínicos y el portal del paciente.": "Construimos vuestra plataforma por fases: primero el hotel, después los partes con IA y el portal del huésped, conectados a vuestro PMS.",
    "Agentizamos tu clínica": "Agentizamos tu hotel", "Implantamos los agentes de IA que necesitéis, ajustados a vuestro flujo y afinados con vuestros dictados reales.": "Implantamos los agentes de IA que necesitéis, ajustados a vuestro flujo y afinados con vuestros partes y facturas reales.",
    "vuestra clínica?": "vuestro hotel?",
}

AGENTS_H1 = [("Cobros", "Reclamando a Viajes Norte…", "2.340 € cobrados · 31 días", "#2E8B57", cg.ICON_CARD), ("Reseñas", "Respondiendo en Booking…", "Respuesta publicada · inglés", "#3F5BF0", ICON_STAR), ("Llamadas", "Llamando a Hugo M.…", "Llegada confirmada · 19:00", "#7B5CF0", cg.ICON_PHONE)]

SPECS = {
    "hotel1": dict(
        name="Operaciones", short="Operaciones", acc="#C2410C", soft="#FFEDD5",
        kicker="COOK A ROBOT PARA HOTELES · OPERACIONES", h1="Tu hotel,", icon=ICON_BED,
        scene=dict(patient=("Habitación 312", "Salida · revisión de pisos", ["Planta 3", "Salida 11:00"]), avatar="312",
                   title="Ronda en directo", mic="DICTADO POR VOZ", ia="LA IA ENTIENDE",
                   dictado="«312, mancha en la moqueta junto a la ventana. El grifo del lavabo gotea. Falta un albornoz…»",
                   entendido=[("Moqueta", "limpieza en profundidad"), ("Grifo lavabo", "orden a mantenimiento"), ("Albornoz", "reposición · lencería")],
                   informe=["Habitación 312 lista a las 14:10 salvo el grifo.", "Orden de trabajo abierta a mantenimiento.", "Reposición de albornoz pedida a lencería."], report="PARTE · BORRADOR IA",
                   presupuesto="85", plabel="Coste estimado", fotos="3 fotos · por zona", send="Enviar a recepción", agents=AGENTS_H1),
        widget="Estado de planta", wfn=planta, wtitle="ESTADO DE PLANTA · PLANTA 3",
        stats=[("Listas", "11"), ("Con incidencia", "1"), ("Pendientes", "3")], legend=("Incidencia abierta", "↓ 3 incidencias menos que ayer"),
        dict=("Dictado habitación a habitación:", "«312, el grifo del lavabo gotea, falta un albornoz»"),
        cobrado="184.200 €", avatar="company", badges=("hotel", "guest"), T={},
        card_p="Ronda de pisos y mantenimiento por voz y foto, estado de planta al minuto, partes y órdenes de trabajo que se abren solos.",
        card_metrics=[("18", "habitaciones por planta, con su estado"), ("32 s", "parte de habitación dictado por voz"), ("7", "agentes de IA adicionales")],
    ),
    "hotel2": dict(
        name="Cobro y administración", short="Cobro", acc="#2E8B57", soft="#DCFCE7",
        kicker="COOK A ROBOT PARA HOTELES · COBRO Y ADMINISTRACIÓN", h1="Tu hotel cobra,", icon=ICON_EURO,
        scene=dict(patient=("Viajes Norte S.L.", "Agencia · crédito a 30 días", ["4 facturas", "Vencido 31 d"]), avatar="VN",
                   title="Reclamación en directo", mic="LLAMADA DEL AGENTE", ia="EL AGENTE ENTIENDE",
                   dictado="«Buenos días, llamo de Hotel Mirador por las cuatro facturas de septiembre, 2.340 euros vencidos desde el día 3…»",
                   entendido=[("Promesa", "pago el viernes 13"), ("F-0380", "pide copia · enviada"), ("Contacto", "nuevo email de contabilidad")],
                   informe=["Viajes Norte promete el pago el viernes 13.", "Copia de F-2026-0380 enviada a su contabilidad.", "Si no entra, recordatorio el lunes y escalado."], report="RESUMEN · BORRADOR IA",
                   presupuesto="1.920", plabel="Cobrado hoy", fotos="3 facturas · del extracto", send="Anotar en la cuenta",
                   agents=[("Proveedores", "Casando F-7731 con el pedido…", "1.204 € · lista para contabilizar", "#3F5BF0", cg.ICON_DOC), ("No-shows", "Cargando hab. 207…", "145 € cobrados · VeriFactu", "#2E8B57", cg.ICON_CARD), ("Recordatorios", "Enviando 12 recordatorios…", "12 enviados · 3 abiertos", "#7B5CF0", cg.ICON_PHONE)]),
        widget="Cartera por antigüedad", wfn=aging, wtitle="CARTERA POR ANTIGÜEDAD · NOVIEMBRE",
        stats=[("Pendiente", "33.940 €"), ("+30 días", "12.340 €"), ("Cobrado hoy", "1.920 €")], legend=("Vencido más de 30 días", "↓ 3 facturas menos que en octubre"),
        dict=("Dictado tras la llamada:", "«Viajes Norte promete el pago el viernes 13»"),
        cobrado="184.200 €", avatar="company", badges=("euro", "pay"),
        T={
            "Un portal para la clínica, casos clínicos que se hacen solos con voz y foto, y un portal para cada paciente. Conectados y trabajando con agentes de IA.":
                "Un portal para administración, facturas de agencias y proveedores que se leen solas, y un portal de pagos para cada cliente. Conectados y trabajando con agentes de IA.",
            "Lo que firma el dentista en la clínica llega solo al portal del paciente. Sin volver a teclear nada.": "Lo que administración cierra llega solo al cliente y a contabilidad. Sin volver a teclear nada.",
            "01 · CLÍNICA": ("01 · ADMINISTRACIÓN", 2), "Portal de la clínica": ("Portal de administración", 3),
            "Agenda, pacientes, cobros y un copiloto al que se le habla.": "Cuentas por cobrar, proveedores, cobros y un copiloto al que se le habla.",
            "02 · CASOS CLÍNICOS": ("02 · FACTURAS", 2), "Casos clínicos con IA": ("Facturas con IA", 3),
            "El dentista habla y hace fotos. La IA prepara el informe y el presupuesto.": "La IA lee cada factura, la casa con la reserva o el pedido y la deja contabilizada.",
            "03 · PACIENTE": ("03 · CLIENTE", 2), "Portal del paciente": ("Portal del cliente", 3),
            "Citas, su estudio, presupuesto, pagos y mensajes, desde el móvil.": "Agencias y empresas ven sus facturas y extractos y pagan desde el móvil.",
            "Todo lo que hoy hacéis en el software de gestión, en una herramienta vuestra y con IA.": "Todo lo que hoy repartís entre el PMS, contabilidad, el Excel y el correo, en una herramienta vuestra y con IA.",
            "Agenda": "Facturas de proveedor", "Semana de un vistazo, lista de espera y recordatorios por WhatsApp.": "Leídas y casadas con pedido y albarán; duplicados y subidas de precio avisados.",
            "Periodontograma": "Cartera por antigüedad", "Las dos arcadas, comparadas con la revisión anterior.": "Lo pendiente por días de retraso, comparado con el mes pasado.",
            "CASO CLÍNICO · FOTOS": "FACTURAS · PROVEEDORES", " Clasificadas por zona y unidas al caso": " Leídas, casadas con el pedido y contabilizadas",
            "El dentista habla y hace fotos durante la consulta. La IA ordena el expediente y prepara el caso. Nada sale sin su firma.":
                "La IA lee la factura y administración dicta lo que haga falta. La IA la casa con el pedido, prepara el asiento y avisa a compras. Nada se contabiliza sin su visto bueno.",
            "Hoy · Gabinete 1": "Hoy · Bandeja de facturas", "Elige paciente": "Elige factura",
            "Martina R.": "Lavandería Sol", "09:30 · Ortodoncia infantil": "F-7731 · 1.204 €", "Pablo S.": "Pescados Mar", "10:15 · Brackets": "F-0921 · 618 €",
            "Elena G.": "Energía Sur", "11:00 · Primera visita": "F-3310 · 3.410 € · duplicada", "Hugo M.": "Viajes Norte", "12:00 · Sellados": "Extracto · 4 facturas",
            "1 · Paciente": "1 · Factura", "Pablo S. · Brackets": ("Pescados Mar · F-0921", 2),
            "«…cambio de arco, ": "«…Pescados Mar, 618 euros, ", "encía inflamada en el 4.2": "la merluza ha subido un nueve por ciento", ", reforzar higiene…»": ", que lo revise compras…»",
            "6 fotos · 1 dictado": "1 factura · 1 dictado", "Fotos clasificadas por zona": "Líneas casadas con el pedido", "Cambios para la ficha": "Cambios para contabilidad", "Enviar al expediente": "Enviar a contabilidad", "3 · Fotos": "3 · Revisión",
            "Encía inflamada en el 4.2": "Merluza 24 kg · +9 % sobre octubre", "→ Periodontograma": "→ Compras",
            "Cambio de arco 0.016 NiTi": "Casada con el pedido P-2211", "→ Plan": "→ Contabilidad",
            "Reforzar higiene en casa": "Pago a 30 días · vence el 12 dic", "→ Recomendaciones": "→ Tesorería",
            "Próxima revisión en 6 semanas": "Albarán 0921 sin firmar", "→ Agenda": "→ Recepción de mercancía",
            "CASO LISTO PARA FIRMAR": "FACTURA LISTA PARA CONTABILIZAR", "Informe, plan, presupuesto y consentimiento, con vuestras plantillas.": "Asiento, vencimiento y aviso a compras, con vuestras reglas.",
            "La clínica en su bolsillo. Un paciente que entiende su tratamiento lo acepta antes y vuelve.": "La cuenta en su bolsillo. Una agencia que ve claro lo que debe paga antes y discute menos.",
            "Sin contraseñas. Rellena su cuestionario antes de venir.": "Sin contraseñas. Ve sus facturas, abonos y el extracto al día.",
            "Pide y mueve citas": "Descarga y reclama", "Ve los huecos libres reales y recibe recordatorios.": "Facturas y extractos a mano; una incidencia se abre con un toque y llega a administración.",
            "Entiende su caso": "Paga lo que elija", "Su estudio con fotos, un vídeo de la doctora y las fases.": "Una factura, varias o todo el saldo, con tarjeta o transferencia.",
            "Acepta y paga": "Domicilia si quiere", "En una vez, por fases o domiciliado. Facturas siempre a mano.": "Empresas con cargo mensual y recibo automático, con VeriFactu.",
            "Hola, Pablo": "Hola, Viajes Norte", "Tu tratamiento": "Tu cuenta", "Antes": "Facturas", "Objetivo": "Extracto",
            "Revisión 6 de 18": "4 facturas · 2.340 €", "PRÓXIMA CITA": "PRÓXIMO VENCIMIENTO", "Martes 16 · 10:30": "Viernes 13 · 2.340 €", "Aceptar y pagar": "Pagar ahora",
            "Agente de ingesta": "Agente de conciliación", "Pasa el dictado y las fotos de la visita al expediente.": "Casa cada ingreso del banco con su factura y marca lo que no cuadra.",
            "Agente de llamadas": "Agente de recordatorios", "Llama para confirmar citas, recordar revisiones y llenar los huecos con la lista de espera.": "Avisa antes del vencimiento y después, por email y SMS, con el extracto adjunto.",
            "Agente de cobros": "Agente de contabilidad", "Datáfono, link de pago y domiciliación, con VeriFactu y Holded.": "Prepara los asientos y los envía a vuestro programa, con VeriFactu.",
            "Agente de voz para citas médicas": "Agente de voz para cobros",
            "Atiende al paciente por voz, por teléfono o desde la app: entiende lo que necesita, mira la agenda real y le da, mueve o cancela la cita. Las dudas clínicas pasan siempre al equipo.":
                "Llama a agencias y empresas con facturas vencidas, entiende la respuesta y anota la promesa de pago o la incidencia. Lo que necesita criterio pasa siempre a administración.",
            "Cita creada": "Promesa de pago", "«Quería mover la revisión de mi hija al jueves por la tarde.» → ": "«Os lo pagamos el viernes, mandadme la copia de la 0380.» → ", "Jueves 18 · 17:30": "Viernes 13 · 2.340 €",
            "DATOS DE SALUD": "DATOS DE FACTURACIÓN", "Pensado para datos de salud": "Pensado para datos de facturación", "RGPD, accesos por persona y registro de quién ve y hace qué.": "RGPD, facturas y datos bancarios cifrados, accesos por persona y registro de quién ve y hace qué.",
            "La IA no diagnostica": "La IA no cobra sola", "Prepara borradores. La decisión y la firma son del dentista.": "Prepara reclamaciones y asientos. Quién cobra, cuánto y cuándo lo decide administración.",
            "Dos meses en total. Primero la clínica, que ya usáis en el mes 1; después los casos clínicos con IA y el portal del paciente.": "Dos meses en total. Primero el portal de administración, que ya usáis en el mes 1; después las facturas con IA y el portal del cliente.",
            "Nos sentamos con vuestro equipo, vemos cómo trabajáis hoy y recogemos vuestras plantillas, tarifas y procesos.": "Nos sentamos con administración y recepción, vemos cómo cobráis y contabilizáis hoy y recogemos vuestras condiciones, plantillas y cuentas.",
            "Construimos vuestra plataforma por fases: primero la clínica, después los casos clínicos y el portal del paciente.": "Construimos vuestra plataforma por fases: primero administración, después las facturas con IA y el portal del cliente, conectados a vuestro PMS y a contabilidad.",
            "Implantamos los agentes de IA que necesitéis, ajustados a vuestro flujo y afinados con vuestros dictados reales.": "Implantamos los agentes de IA que necesitéis, ajustados a vuestro flujo y afinados con vuestras facturas y cuentas reales.",
        },
        card_p="Cuentas por cobrar de agencias y empresas, facturas de proveedor leídas y casadas, no-shows cobrados y un portal de pagos para cada cliente.",
        card_metrics=[("31 d", "de media para cobrar a una agencia, a la vista"), ("0", "facturas de proveedor tecleadas"), ("7", "agentes de IA adicionales")],
    ),
    "hotel3": dict(
        name="Huésped y reputación", short="Huésped", acc="#7B5CF0", soft="#EDE9FE",
        kicker="COOK A ROBOT PARA HOTELES · HUÉSPED Y REPUTACIÓN", h1="Tu huésped,", icon=ICON_CHAT,
        scene=dict(patient=("Hugo Martín", "Hab. 312 · llega hoy", ["Booking", "Inglés"]), avatar="HM",
                   title="Conversación en directo", mic="WHATSAPP · HUÉSPED", ia="LA IA ENTIENDE",
                   dictado="«Hi! We land at 6pm. Could we get a late check-out on Sunday and a cot for the baby?»",
                   entendido=[("Llegada", "18:00 · confirmada"), ("Late check-out", "domingo · 25 € · propuesto"), ("Cuna", "pedida a pisos")],
                   informe=["Hi Hugo, see you at 6pm. Late check-out on Sunday until 2pm is 25 €.", "A cot will be ready in room 312.", "Shall I add breakfast for 14 € per person?"], report="RESPUESTA · BORRADOR IA",
                   presupuesto="65", plabel="Extras vendidos", fotos="3 extras · propuestos", send="Enviar por WhatsApp",
                   agents=[("Reseñas", "Respondiendo en Booking…", "Respuesta publicada · inglés", "#3F5BF0", ICON_STAR), ("Llamadas", "Llamando a Elena G.…", "Llegada confirmada · 21:00", "#7B5CF0", cg.ICON_PHONE), ("Reservas", "Cotizando doble superior…", "Reserva creada · 2 noches", "#2E8B57", ICON_BED)]),
        widget="Reseñas", wfn=reviews, wtitle="RESEÑAS · NOVIEMBRE",
        stats=[("Respondidas", "41"), ("Sin responder", "2"), ("Nota media", "8,7")], legend=("Queja real, avisada a dirección", "↑ 0,3 puntos más que en octubre"),
        dict=("Respuesta propuesta:", "«Thank you, Anna. We've fixed the shower pressure in 204»"),
        cobrado="9.640 €", avatar="adult", badges=("chat", "guest"),
        T={
            "Un portal para la clínica, casos clínicos que se hacen solos con voz y foto, y un portal para cada paciente. Conectados y trabajando con agentes de IA.":
                "Un portal para recepción, conversaciones con el huésped que se atienden solas por WhatsApp y voz, y un portal para cada huésped. Conectados y trabajando con agentes de IA.",
            "Lo que firma el dentista en la clínica llega solo al portal del paciente. Sin volver a teclear nada.": "Lo que recepción decide llega solo al huésped, en su idioma. Sin volver a teclear nada.",
            "01 · CLÍNICA": ("01 · RECEPCIÓN", 2), "Portal de la clínica": ("Portal de recepción", 3),
            "Agenda, pacientes, cobros y un copiloto al que se le habla.": "Llegadas, conversaciones, reseñas, extras y un copiloto al que se le habla.",
            "02 · CASOS CLÍNICOS": ("02 · CONVERSACIONES", 2), "Casos clínicos con IA": ("Conversaciones con IA", 3),
            "El dentista habla y hace fotos. La IA prepara el informe y el presupuesto.": "El huésped escribe o llama. La IA responde, vende el extra y avisa a quien toque.",
            "Todo lo que hoy hacéis en el software de gestión, en una herramienta vuestra y con IA.": "Todo lo que hoy repartís entre el PMS, el WhatsApp del hotel, el correo y las OTAs, en una herramienta vuestra y con IA.",
            "Pacientes e historial": "Llegadas del día", "Ficha, alertas médicas, fotos y radiografías en una sola vista.": "Quién llega, a qué hora, con qué peticiones y qué falta por preparar.",
            "Agenda": "Conversaciones", "Semana de un vistazo, lista de espera y recordatorios por WhatsApp.": "WhatsApp, email y teléfono en una bandeja, con la respuesta propuesta en su idioma.",
            "Periodontograma": "Reseñas", "Las dos arcadas, comparadas con la revisión anterior.": "Booking, Google y TripAdvisor, respondidas en 24 h y comparadas con el mes pasado.",
            "Cobros": "Extras y upselling", "Datáfono, link de pago y domiciliación, con VeriFactu.": "Desayuno, late check-out, habitación superior y spa, propuestos en el momento justo.",
            "HISTORIAL": "HUÉSPED", "Martina R. · 9 años": "Hugo M. · 2.ª estancia", "Ortodoncia infantil · revisión 6 de 18": "Doble superior · 16–19 dic · Booking",
            "Alergia: látex": "Llega 18:00", "Brackets": "Inglés",
            "12 nov": "Hoy", "Revisión": "Mensaje", "Cambio de arco. Encía algo inflamada en el 4.2.": "Pide late check-out y cuna. Respondido en inglés en 2 minutos.",
            "3 oct": "Ayer", "Fotos": "Check-in online", "6 fotos intraorales, clasificadas por zona.": "Documento subido y parte de viajeros enviado.",
            "1 sep": "12 nov", "Colocación": "Reserva", "Brackets superiores e inferiores.": "Desde Booking, 3 noches, desayuno no incluido.",
            "COBROS Y FACTURAS": "EXTRAS VENDIDOS", "Cobrado en diciembre": "Vendido en noviembre", "↑ 12 % frente a noviembre": "↑ 18 % frente a octubre",
            "Cuota ortodoncia": "Late check-out · hab. 312", "Datáfono · F-2026-0412": "WhatsApp · propuesto por la IA", "150 €": "25 €",
            "Limpieza": "Desayuno · 2 personas", "Link de pago · F-2026-0413": "Portal del huésped", "60 €": "28 €", "Fase 2 · ortodoncia": "Habitación superior", "Domiciliación SEPA": "Propuesta antes de llegar",
            "VeriFactu ✓": "Reseña pedida ✓", "Cada factura, registrada y con su QR": "Al salir, por WhatsApp, solo si la estancia fue bien", "Al día": "62 % responden",
            "CASO CLÍNICO · FOTOS": "EXTRAS · FOTOS", " Clasificadas por zona y unidas al caso": " Propuestos con foto en el momento justo",
            "El dentista habla y hace fotos durante la consulta. La IA ordena el expediente y prepara el caso. Nada sale sin su firma.":
                "El huésped escribe por WhatsApp o llama. La IA responde en su idioma, vende el extra y avisa a recepción o a pisos. Nada sale fuera de vuestras reglas.",
            "Hoy · Gabinete 1": "Hoy · Bandeja", "Elige paciente": "Elige conversación",
            "Martina R.": "Anna K.", "09:30 · Ortodoncia infantil": "Booking · pregunta por el parking", "Pablo S.": "Hugo M. · 312", "10:15 · Brackets": "WhatsApp · late check-out",
            "Elena G.": "Grupo Alfa", "11:00 · Primera visita": "Email · factura del evento", "Hugo M.": "Marc V.", "12:00 · Sellados": "Llamada · cambio de fecha",
            "1 · Paciente": "1 · Conversación", "Pablo S. · Brackets": ("Hugo M. · hab. 312", 2),
            "«…cambio de arco, ": "«…we land at six, ", "encía inflamada en el 4.2": "can we park at the hotel", ", reforzar higiene…»": " and leave late on Sunday?…»",
            "6 fotos · 1 dictado": "1 respuesta · 1 extra", "Fotos clasificadas por zona": "Respuesta en su idioma", "Dictado transcrito": "Extra propuesto con precio", "Cambios para la ficha": "Aviso a pisos: cuna", "Enviar al expediente": "Enviar por WhatsApp", "3 · Fotos": "3 · Respuesta",
            "Encía inflamada en el 4.2": "Llegada a las 18:00", "→ Periodontograma": "→ Recepción",
            "Cambio de arco 0.016 NiTi": "Late check-out domingo · 25 €", "→ Plan": "→ Extras",
            "Reforzar higiene en casa": "Cuna para el bebé", "→ Recomendaciones": "→ Pisos",
            "Próxima revisión en 6 semanas": "Plaza de parking reservada", "→ Agenda": "→ Recepción",
            "CASO LISTO PARA FIRMAR": "RESPUESTA LISTA PARA ENVIAR", "Informe, plan, presupuesto y consentimiento, con vuestras plantillas.": "En su idioma, con el extra y los avisos a cada equipo, con vuestras reglas.",
            "Agente de estudio clínico": "Agente de reseñas", "De fotos, radiografías y dictado salen el informe, el plan y el presupuesto.": "Responde en el idioma del huésped en menos de 24 horas y avisa a dirección de las quejas reales.",
            "Agente de seguimiento": "Agente de upselling", "Documenta cada revisión del tratamiento hasta el alta.": "Propone el extra adecuado a cada huésped antes de llegar y durante la estancia.",
            "Agente de ingesta": "Agente de check-in", "Pasa el dictado y las fotos de la visita al expediente.": "Recoge el documento, envía el parte de viajeros y prepara la llave digital.",
            "Agente de presupuestos": "Agente de no-shows", "Lo que se ve en una revisión se convierte en presupuesto, con vuestras tarifas.": "Detecta la reserva no presentada, aplica vuestra política y cobra la tarjeta.",
            "Agente de cobros": "Agente post-estancia", "Datáfono, link de pago y domiciliación, con VeriFactu y Holded.": "Pide la reseña a quien salió contento y avisa a dirección del resto.",
            "La IA no diagnostica": "La IA no promete lo que no hay", "Prepara borradores. La decisión y la firma son del dentista.": "Responde con la disponibilidad y las reglas que le dais. Las excepciones pasan a recepción.",
            "Dos meses en total. Primero la clínica, que ya usáis en el mes 1; después los casos clínicos con IA y el portal del paciente.": "Dos meses en total. Primero el portal de recepción, que ya usáis en el mes 1; después las conversaciones con IA y el portal del huésped.",
            "Nos sentamos con vuestro equipo, vemos cómo trabajáis hoy y recogemos vuestras plantillas, tarifas y procesos.": "Nos sentamos con recepción y dirección, vemos qué os preguntan los huéspedes hoy y recogemos vuestras tarifas, extras y tono.",
            "Construimos vuestra plataforma por fases: primero la clínica, después los casos clínicos y el portal del paciente.": "Construimos vuestra plataforma por fases: primero recepción, después las conversaciones con IA y el portal del huésped, conectados a vuestro PMS y a las OTAs.",
            "Implantamos los agentes de IA que necesitéis, ajustados a vuestro flujo y afinados con vuestros dictados reales.": "Implantamos los agentes de IA que necesitéis, ajustados a vuestro flujo y afinados con vuestras conversaciones y reseñas reales.",
        },
        card_p="Check-in online, WhatsApp con el huésped en su idioma, extras propuestos en el momento justo, reseñas respondidas y un agente de voz para reservas.",
        card_metrics=[("24 h", "para responder cada reseña, como mucho"), ("2 min", "de respuesta al huésped por WhatsApp"), ("7", "agentes de IA adicionales")],
    ),
    "hotel4": dict(
        name="Datos y análisis", short="Datos", acc="#2563EB", soft="#DBEAFE",
        kicker="COOK A ROBOT PARA HOTELES · DATOS Y ANÁLISIS", h1="Tus datos,", icon=ICON_CHART,
        scene=dict(patient=("Dirección", "Pregunta a los datos del hotel", ["PMS", "Contabilidad", "OTAs"]), avatar="DIR",
                   title="Pregunta en directo", mic="PREGUNTA POR VOZ", ia="EL ANALISTA RESPONDE",
                   dictado="«¿Qué canal nos deja más margen este mes y cuánto nos está costando Booking en comisiones?»",
                   entendido=[("Margen", "web directa · 34 %"), ("Comisiones Booking", "18.420 € · 15,2 %"), ("Tendencia", "directa +6 pts frente a octubre")],
                   informe=["La web directa deja un 34 % de margen; Booking, un 19 %.", "Comisiones OTA de noviembre: 18.420 €, un 15,2 % de su venta.", "Propuesta: oferta directa a los 312 repetidores de Booking."], report="INFORME · BORRADOR IA",
                   presupuesto="212.400", plabel="Margen del mes", fotos="3 fuentes · conectadas", send="Enviar a dirección",
                   agents=[("Datos", "Cargando PMS y contabilidad…", "Al día · 06:10 · 0 errores", "#3F5BF0", ICON_DB), ("Analista", "Calculando margen por canal…", "Informe listo · con origen", "#7B5CF0", ICON_CHART), ("Control", "Revisando accesos…", "0 incidencias · RGPD", "#2E8B57", ICON_SHIELD)]),
        widget="Cuadro de mando", wfn=kpis, wtitle="CUADRO DE MANDO · NOVIEMBRE",
        stats=[("Ocupación", "78 %"), ("Comisiones OTA", "15,2 %"), ("RevPAR", "111 €")], legend=("Fuera del objetivo", "↑ 9 € de RevPAR más que en 2025"),
        dict=("Pregunta por voz:", "«¿Qué canal nos deja más margen este mes?»"),
        cobrado="212.400 €", avatar="db", badges=("db", "shield"),
        T={
            "Un portal para la clínica, casos clínicos que se hacen solos con voz y foto, y un portal para cada paciente. Conectados y trabajando con agentes de IA.":
                "Un solo espacio con los datos del PMS, el channel manager, contabilidad y las OTAs, bajo vuestro control, y agentes analistas que responden en lenguaje natural. Conectados y trabajando con agentes de IA.",
            "Lo que firma el dentista en la clínica llega solo al portal del paciente. Sin volver a teclear nada.": "Cada cifra sale de una sola fuente, con su origen y su fecha. Sin volver a pegar un Excel.",
            "01 · CLÍNICA": ("01 · DATOS", 2), "Portal de la clínica": ("Espacio de datos", 3),
            "Agenda, pacientes, cobros y un copiloto al que se le habla.": "PMS, channel manager, contabilidad y OTAs en un sitio, en vuestra cuenta.",
            "02 · CASOS CLÍNICOS": ("02 · ANALISTAS", 2), "Casos clínicos con IA": ("Agentes analistas", 3),
            "El dentista habla y hace fotos. La IA prepara el informe y el presupuesto.": "Preguntas en lenguaje natural, informes que se hacen solos y alertas cuando algo se tuerce.",
            "03 · PACIENTE": ("03 · CONTROL", 2), "Portal del paciente": ("Control del dato", 3),
            "Citas, su estudio, presupuesto, pagos y mensajes, desde el móvil.": "Quién ve qué, de dónde sale cada cifra y registro de cada acceso. RGPD de serie.",
            "Todo lo que hoy hacéis en el software de gestión, en una herramienta vuestra y con IA.": "Todo lo que hoy vive repartido en el PMS, el channel manager, contabilidad, las OTAs y tres Excel, en un espacio vuestro y con IA.",
            "Pacientes e historial": "Todas las fuentes", "Ficha, alertas médicas, fotos y radiografías en una sola vista.": "PMS, channel manager, contabilidad, OTAs y Excel, cargados cada noche sin tocar nada.",
            "Agenda": "Una sola verdad", "Semana de un vistazo, lista de espera y recordatorios por WhatsApp.": "Cada cifra con su origen y su fecha. Se acabaron tres informes con tres totales.",
            "Periodontograma": "Cuadro de mando", "Las dos arcadas, comparadas con la revisión anterior.": "Ocupación, ADR, RevPAR y margen por canal, comparados con el año pasado.",
            "Cobros": "Alertas", "Datáfono, link de pago y domiciliación, con VeriFactu.": "Si el pick-up de la semana que viene cae o una OTA sube la comisión, aviso al móvil.",
            "HISTORIAL": "FUENTE DE DATOS", "Martina R. · 9 años": "PMS · Opera Cloud", "Ortodoncia infantil · revisión 6 de 18": "Reservas, estancias y folios · cada noche",
            "Alergia: látex": "Al día 06:10", "Brackets": "1,2 M filas",
            "12 nov": "Hoy", "Revisión": "Carga", "Cambio de arco. Encía algo inflamada en el 4.2.": "2.140 reservas nuevas, 0 errores. Listo a las 06:10.",
            "3 oct": "Ayer", "Fotos": "Cambio", "6 fotos intraorales, clasificadas por zona.": "Nuevo tipo de tarifa detectado y mapeado a «Directa · flexible».",
            "1 sep": "12 nov", "Colocación": "Conexión", "Brackets superiores e inferiores.": "Alta de la fuente con permisos de solo lectura.",
            "COBROS Y FACTURAS": "ANALISTA · INFORME SEMANAL", "Cobrado en diciembre": "Margen de noviembre", "↑ 12 % frente a noviembre": "↑ 11 % frente a 2025",
            "Cuota ortodoncia": "Directa · web", "Datáfono · F-2026-0412": "34 % de margen · +6 pts", "150 €": "72.300 €",
            "Limpieza": "Booking", "Link de pago · F-2026-0413": "19 % de margen · 18.420 € de comisión", "60 €": "61.900 €", "Fase 2 · ortodoncia": "Grupos y eventos", "Domiciliación SEPA": "Cierre el día 5",
            "VeriFactu ✓": "Enviado a dirección ✓", "Cada factura, registrada y con su QR": "Cada lunes a las 08:00, con las cifras y su origen", "Al día": "Al día",
            "CASO CLÍNICO · FOTOS": "FUENTES · CONECTADAS", " Clasificadas por zona y unidas al caso": " Cargadas cada noche, con su origen en cada cifra",
            "El dentista habla y hace fotos durante la consulta. La IA ordena el expediente y prepara el caso. Nada sale sin su firma.":
                "Dirección pregunta por voz o por escrito. El analista mira los datos reales, responde con la cifra y su origen y prepara el informe. Nada sale sin vuestra revisión.",
            "Hoy · Gabinete 1": "Hoy · Preguntas", "Elige paciente": "Elige pregunta",
            "Martina R.": "Ocupación próxima semana", "09:30 · Ortodoncia infantil": "Revenue · hoy", "Pablo S.": "Margen por canal", "10:15 · Brackets": "Dirección · hoy",
            "Elena G.": "Coste de personal por estancia", "11:00 · Primera visita": "RR. HH. · ayer", "Hugo M.": "Comisiones OTA 2026", "12:00 · Sellados": "Finanzas · lunes",
            "1 · Paciente": "1 · Pregunta", "Pablo S. · Brackets": ("Margen por canal", 2),
            "«…cambio de arco, ": "«…qué canal nos deja más margen, ", "encía inflamada en el 4.2": "y cuánto pagamos a Booking", ", reforzar higiene…»": " este mes…»",
            "6 fotos · 1 dictado": "4 cifras · 1 informe", "Fotos clasificadas por zona": "Cifras con su origen", "Dictado transcrito": "Pregunta transcrita", "Cambios para la ficha": "Gráfico listo", "Enviar al expediente": "Enviar a dirección", "3 · Fotos": "3 · Informe",
            "Encía inflamada en el 4.2": "Web directa · 34 % de margen", "→ Periodontograma": "→ Canal",
            "Cambio de arco 0.016 NiTi": "Booking · 18.420 € de comisión", "→ Plan": "→ Coste",
            "Reforzar higiene en casa": "312 repetidores de Booking", "→ Recomendaciones": "→ Oportunidad",
            "Próxima revisión en 6 semanas": "Informe el lunes a las 08:00", "→ Agenda": "→ Agenda",
            "CASO LISTO PARA FIRMAR": "INFORME LISTO PARA ENVIAR", "Informe, plan, presupuesto y consentimiento, con vuestras plantillas.": "Cifras, gráfico, origen de cada dato y propuesta, con vuestras plantillas.",
            "La clínica en su bolsillo. Un paciente que entiende su tratamiento lo acepta antes y vuelve.": "El dato en vuestra mano. Un hotel que sabe de dónde sale cada cifra decide antes y discute menos.",
            "Entra con un código": "Todo en vuestra cuenta", "Sin contraseñas. Rellena su cuestionario antes de venir.": "Base de datos e IA a vuestro nombre, en la UE. Nada sale a terceros.",
            "Pide y mueve citas": "Quién ve qué", "Ve los huecos libres reales y recibe recordatorios.": "Dirección, revenue, finanzas y recepción ven lo suyo, y cada acceso queda registrado.",
            "Entiende su caso": "De dónde sale cada cifra", "Su estudio con fotos, un vídeo de la doctora y las fases.": "Cada número lleva su fuente y su fecha. Un toque y ves la fila original.",
            "Acepta y paga": "RGPD de serie", "En una vez, por fases o domiciliado. Facturas siempre a mano.": "Datos de huéspedes seudonimizados para el análisis; acceso y borrado automatizados.",
            "Hola, Pablo": "Hola, Dirección", "Tu tratamiento": "Tu hotel hoy", "Antes": "Ocupación", "Objetivo": "Margen",
            "Revisión 6 de 18": "Semana 50 · 78 % de ocupación", "PRÓXIMA CITA": "ALERTA", "Martes 16 · 10:30": "Booking · comisión +1 pt", "Aceptar y pagar": "Ver el origen",
            "Agente de estudio clínico": "Agente analista", "De fotos, radiografías y dictado salen el informe, el plan y el presupuesto.": "Responde preguntas de negocio con cifras y su origen, por voz o por escrito.",
            "Agente de seguimiento": "Agente de informes", "Documenta cada revisión del tratamiento hasta el alta.": "El semanal y el mensual, hechos y enviados solos con vuestras plantillas.",
            "Agente de ingesta": "Agente de alertas", "Pasa el dictado y las fotos de la visita al expediente.": "Vigila ocupación, pick-up, comisiones y costes y avisa al móvil.",
            "Agente de presupuestos": "Agente de carga", "Lo que se ve en una revisión se convierte en presupuesto, con vuestras tarifas.": "Trae cada noche PMS, channel manager, contabilidad y OTAs, y mapea lo nuevo.",
            "Agente de llamadas": "Agente de calidad del dato", "Llama para confirmar citas, recordar revisiones y llenar los huecos con la lista de espera.": "Detecta duplicados, huecos y cifras que no cuadran entre fuentes.",
            "Agente de cobros": "Agente de RGPD", "Datáfono, link de pago y domiciliación, con VeriFactu y Holded.": "Atiende derechos de acceso y borrado y seudonimiza lo que va a análisis.",
            "Agente de voz para citas médicas": "Agente de voz para dirección",
            "Atiende al paciente por voz, por teléfono o desde la app: entiende lo que necesita, mira la agenda real y le da, mueve o cancela la cita. Las dudas clínicas pasan siempre al equipo.":
                "Pregunta por teléfono o desde el móvil: entiende qué quieres saber, mira los datos reales y responde con la cifra y de dónde sale. Lo que no está en los datos, lo dice.",
            "Cita creada": "Respuesta con origen", "«Quería mover la revisión de mi hija al jueves por la tarde.» → ": "«¿Cómo vamos de ocupación para el puente?» → ", "Jueves 18 · 17:30": "Puente · 91 % · PMS a las 21:10",
            "DATOS DE SALUD": "DATOS DEL HOTEL", "Pensado para datos de salud": "Pensado para datos sensibles", "RGPD, accesos por persona y registro de quién ve y hace qué.": "RGPD, seudonimización para el análisis, accesos por persona y registro de quién ve y hace qué.",
            "La IA no diagnostica": "La IA no inventa cifras", "Prepara borradores. La decisión y la firma son del dentista.": "Responde solo con lo que hay en los datos y enseña el origen. Si no está, lo dice.",
            "Dos meses en total. Primero la clínica, que ya usáis en el mes 1; después los casos clínicos con IA y el portal del paciente.": "Dos meses en total. Primero el espacio de datos, que ya usáis en el mes 1; después los agentes analistas y el control del dato.",
            "Nos sentamos con vuestro equipo, vemos cómo trabajáis hoy y recogemos vuestras plantillas, tarifas y procesos.": "Nos sentamos con dirección, revenue y finanzas, vemos qué informes hacéis hoy y de dónde sale cada cifra.",
            "Construimos vuestra plataforma por fases: primero la clínica, después los casos clínicos y el portal del paciente.": "Construimos vuestra plataforma por fases: primero el espacio de datos, después los analistas y el control del dato, conectados a vuestro PMS, channel manager y contabilidad.",
            "Implantamos los agentes de IA que necesitéis, ajustados a vuestro flujo y afinados con vuestros dictados reales.": "Implantamos los agentes analistas que necesitéis, afinados con vuestras preguntas e informes reales.",
        },
        card_p="Un solo espacio con los datos del PMS, el channel manager, contabilidad y las OTAs, bajo vuestro control, y agentes analistas que responden por voz o por escrito.",
        card_metrics=[("1", "espacio de datos, en vuestra cuenta"), ("4", "fuentes cargadas cada noche"), ("7", "agentes de IA adicionales")],
    ),
}


# ----------------------------------------------------------------------------- una landing
def build(slug, base):
    sp = SPECS[slug]
    sc = sp["scene"]
    cg.FOTOS = [svg_tag(l, "width: 100%; aspect-ratio: 1; border-radius: 8px; overflow: hidden; display: block; flex: none") + f() + "</svg>" for l, f in HERO_FOTOS[slug]]
    spec = dict(scene=dict(sc, widget=sp["widget"], wtitle=sp["wtitle"]), icon=sp["icon"], widget_light=sp["wfn"](False), widget=sp["widget"], stats=sp["stats"], legend=sp["legend"], dict=sp["dict"])
    scene = cg.scene_main(spec, slug)
    scene = raw(scene, "Consulta en directo", sc["title"])
    scene = raw(scene, "DICTADO POR VOZ", sc["mic"])
    scene = raw(scene, "LA IA ENTIENDE", sc["ia"])
    scene = raw(scene, ">Presupuesto<", f'>{sc["plabel"]}<')
    scene = raw(scene, "INFORME · BORRADOR IA", sc["report"])
    scene = raw(scene, ">Enviar al portal <svg", f'>{sc["send"]} <svg')
    scene = raw(scene, ">PS<", f'>{sc["avatar"]}<')
    h = base.replace("l-clinicas-{SLUG}", f"l-{slug}").replace("clinicas-{SLUG}", slug).replace("clinicas/{SLUG}", slug)
    h = h.replace("{SCENE_MAIN}", scene).replace("{SCENE_AGENTS}", cg.scene_agents(spec))
    h = raw(h, 'Tu clínica,<br><span style="color: #7D91FF">con agentes</span>', f'{sp["h1"]}<br><span style="color: {cg.ACC_H1}">con agentes de IA</span>')
    h = raw(h, f'<h1 style="margin: 0 0 24px; font-size: clamp(46px, 6.2vw, 88px); line-height: 1; letter-spacing: -2.5px; color: {cg.INK_H1}">', f'<h1 style="margin: 0 0 24px; font-size: clamp(40px, 4.7vw, 66px); line-height: 1.02; letter-spacing: -2px; color: {cg.INK_H1}">')
    h = rep(h, "COOK A ROBOT PARA CLÍNICAS DENTALES", sp["kicker"])
    h = raw(h, '<a class="back" href="/#casos">← Volver a Cook a Robot</a>', '<a class="back" href="/hoteles">← Todos los casos de uso</a>')
    # microinteracciones: marcas en la plantilla
    h = raw(h, ">Grabando<", '><i class="rec"></i>Grabando<')
    h = raw(h, ">03:42<", '><span class="tick">03:42</span><')
    i = h.index(">«…cambio de arco, <")
    j = h.rfind("<p ", 0, i)
    h = h[:j] + '<p class="typer" ' + h[j + 3:]
    # widget central: la tarjeta grande del periodontograma
    a = h.index('<div style="background: #FFFFFF; border: 1px solid #E6E7EE; border-radius: 22px; padding: 24px; display: flex; flex-direction: column; gap: 16px; box-shadow: 0 18px 50px rgba(30,40,90,.07); "><p style="margin: 0; font-size: 12px; font-weight: 700; letter-spacing: 2px; color: #3F5BF0">PERIODONTOGRAMA · PABLO S.</p>')
    b = h.index('<div style="background: #FFFFFF; border: 1px solid #E6E7EE; border-radius: 22px', a + 10)
    h = h[:a] + cg.widget_card(spec, sp["wfn"](False, big=True)).replace(f'{sp["widget"].upper()} · PABLO S.', sp["wtitle"]) + "\n" + h[b:]
    # textos
    T = dict(BASE_T)
    T.update(sp["T"])
    for old, new in T.items():
        n = 1
        if isinstance(new, tuple):
            new, n = new
        h = rep(h, old, new, n)
    h = raw(h, ">18.420 €<", f'><span class="cnt">{sp["cobrado"].replace(" €", "")}</span> €<')
    # rail, pestañas e iconos
    h = raw(h, 'aria-label="Periodontograma" class="cl-rail"', f'aria-label="{sp["widget"]}" class="cl-rail"')
    h = h.replace('aria-label="Casos clínicos"', 'aria-label="Partes"').replace('aria-label="Agenda"', 'aria-label="Reservas"')
    h = raw(h, cg.ICON_TOOTH, sp["icon"])
    h = cg.swap_badge(h, cg.ARCH_D0, BADGE[sp["badges"][0]])
    h = cg.swap_badge(h, cg.CHAIR_D0, BADGE[sp["badges"][1]])
    # fotos simuladas (13: las 3 del hero ya son propias)
    done = []
    ph = PHOTOS[slug]

    def photo(m):
        style, label = m.group(1), m.group(2)
        if label not in ph:
            return m.group(0)
        done.append(label)
        name, fn = ph[label]
        return svg_tag(name, style) + fn() + "</svg>"
    h = re.sub(r'<svg viewBox="0 0 100 100" style="([^"]+)" role="img" aria-label="([^"]+)">.*?</svg>', photo, h, flags=re.S)
    if len(done) != 13:
        raise SystemExit(f"{slug}: esperaba 13 fotos, sustituidas {len(done)}: {done}")
    # retrato de la ficha
    a = h.index('aria-label="Martina, niña castaña sonriendo con brackets"')
    close = h.index(">", a) + 1
    b = h.index("</svg>", a)
    if sp["avatar"] == "adult":
        por = h[a:b]
        por = re.sub(r'<rect x="(37\.6|43\.6|49\.4|55\.2|61\.2)" y="66\.2"[^>]*/>', "", por)
        por = por.replace('<path d="M37.4 67.7 Q50 68.8 62.6 67.7" stroke="#6B7386" stroke-width="0.9" fill="none"/>', "")
        por = re.sub(r'<circle cx="(22|78)" cy="54" r="11" fill="#7A4A2B"/>', "", por)
        por = re.sub(r'<circle cx="(22|78)" cy="44" r="3\.5" fill="#7B5CF0"/>', "", por)
        h = h[:a] + por.replace("Martina, niña castaña sonriendo con brackets", "Hugo, huésped sonriendo") + h[b:]
    else:
        h = h[:close] + AVATAR[sp["avatar"]] + h[b:]
        h = h.replace("Martina, niña castaña sonriendo con brackets", {"company": "Viajes Norte, agencia de viajes", "db": "Base de datos del hotel"}[sp["avatar"]])
    return cg.app_clara(h) if cg.APP_CLARA else h


# ----------------------------------------------------------------------------- tarjetas y hub
CARD_T = [
    ("Panel de la clínica", "Panel del hotel"), ("Clínicas", "Hoteles", 3), ("Clínica Dental Vera", "Hotel Mirador"), ("3 sedes · 14 boxes · agentes activos", "2 hoteles · 180 habitaciones · agentes activos"),
    ("Agenda", "Reservas"), ("Pacientes", "Cuentas por cobrar"), ("Historia clínica", "Proveedores"), ("Portal paciente", "Portal huésped"),
    ("Panel de la clínica · hoy", "Panel del hotel · hoy"), ("Lo que los agentes han hecho hoy entre la agenda, el paciente y el equipo clínico.", "Lo que los agentes han hecho hoy entre recepción, pisos, administración y el huésped."),
    ("Confirmaciones", "Reseñas"), ("Planes trat.", "Proveedores"),
    ("Paciente", "Cuenta"), ("Cita sin confirmar", "Factura vencida 31 d"), ("L. Ortega", "Viajes Norte"), ("no responde · 3 intentos", "sin respuesta · 2 recordatorios"),
    ("Presupuesto > 3.000 €", "Reseña de 1 estrella"), ("M. Rius", "Booking"), ("aprobación del doctor", "queja de ruido · dirección"),
    ("Alergia detectada", "Precio +9 %"), ("A. Vidal", "Pescados Mar"), ("historia incompleta", "subida sin aviso"),
    ("Reprogramar", "Factura duplicada"), ("C. Pons", "Energía Sur"), ("baja del Dr. Soler", "misma referencia"),
]


def _card_base(tpl):
    c = raw(tpl, "</svg>Presupuestos</span>", "</svg>Reseñas</span>")
    c = raw(c, "<span>Presupuestos</span>", "<span>Partes</span>")
    for old, new in [("<b>148</b><span>citas hoy</span>", "<b>184 k€</b><span>cobrado este mes</span>"), ("<b>142</b><span>confirmadas por el agente</span>", "<b>23</b><span>facturas de proveedor casadas</span>"),
                     ("<b>9</b><span>huecos cubiertos</span>", "<b>41</b><span>reseñas respondidas</span>"), ("<b>4</b><span>sin confirmar</span>", "<b>4</b><span>facturas vencidas +30 d</span>")]:
        c = raw(c, old, new)
    for item in CARD_T:
        c = rep(c, item[0], item[1], item[2] if len(item) > 2 else 1)
    return c


def _card_text(c, p, metrics):
    c = re.sub(r"<p>Un portal para la clínica.*?</p>", "<p>" + p + "</p>", c, count=1, flags=re.S)
    m = "".join(f"<div><b>{b}</b><span>{s}</span></div>" for b, s in metrics)
    return re.sub(r'<div class="smetrics">.*?</div>\n', f'<div class="smetrics">{m}</div>\n', c, count=1, flags=re.S)


def sector_card(tpl):
    """La tarjeta «Hoteles» de la home y /sectores: lleva al hub."""
    c = _card_base(tpl).replace('href="/clinicas"', 'href="/hoteles" data-cat="hoteles"')
    c = raw(c, "--acc:#0EA5A4;--acc-soft:#E6F7F7", "--acc:#C2410C;--acc-soft:#FFEDD5")
    return _card_text(c, "Cuatro casos de uso con agentes de IA: operaciones de pisos y mantenimiento, cobro y administración, huésped y reputación, y datos con analistas.",
                      [("4", "casos de uso, cada uno con su landing"), ("32 s", "parte dictado por voz"), ("7", "agentes de IA adicionales por caso")])


def hub_card(slug, tpl):
    sp = SPECS[slug]
    c = _card_base(tpl).replace('href="/clinicas"', f'href="/{slug}" data-cat="hoteles"')
    c = raw(c, "--acc:#0EA5A4;--acc-soft:#E6F7F7", f'--acc:{sp["acc"]};--acc-soft:{sp["soft"]}')
    c = raw(c, '<div class="kicker"><i></i>Hoteles</div>', f'<div class="kicker"><i></i>Hoteles · {slug}</div>')
    c = raw(c, "<h3>Hoteles</h3>", f'<h3>{sp["name"]}</h3>')
    return _card_text(c, sp["card_p"], sp["card_metrics"])


def hub(tpl):
    cards = "\n".join(hub_card(s, tpl) for s in ORDER)
    tags = "".join(f"<b>{SPECS[s]['name']}</b>" for s in ORDER)
    return ('<div class="landing" id="l-hoteles" hidden>\n  <div class="wrap">\n    <a class="back" href="/#casos">← Volver</a>\n    <header class="ahero">\n      <div class="kicker"><i></i>Hoteles</div>\n      <h1>Tu hotel, con agentes de IA.</h1>\n'
            '      <p class="lead">Cuatro casos de uso, cada uno con su landing y las pantallas de ese equipo: operaciones de pisos y mantenimiento, cobro y administración, huésped y reputación, y datos con agentes analistas. Entra en el tuyo.</p>\n'
            f'      <div class="atags">{tags}</div>\n    </header>\n    <div class="sectors">\n' + cards + "\n    </div>\n  </div>\n</div>\n")


# ----------------------------------------------------------------------------- escribir
def splice(doc, start, end, body, after):
    if start in doc:
        a = doc.index(start)
        b = doc.index(end) + len(end)
        return doc[:a] + start + "\n" + body + end + doc[b:]
    a = doc.index(after) + len(after)
    return doc[:a] + "\n" + start + "\n" + body + end + doc[a:]


def main():
    base = io.open(os.path.join(cg.HERE, "base.html"), encoding="utf-8").read()
    tpl = io.open(os.path.join(cg.HERE, "card.html"), encoding="utf-8").read()
    doc = io.open(INDEX, encoding="utf-8").read()

    sel = ":is(" + ",".join(f"#l-{s}" for s in ORDER) + ")"  # un solo selector: una coma rompería las reglas compuestas
    mi = cg.MI.replace('[id^="l-clinicas-"]', sel).replace(
        "Clínicas · microinteracciones (tools/clinicas/gen.py)", "Hoteles · microinteracciones (tools/hoteles/gen.py)")
    body = hub(tpl) + "".join(build(s, base) for s in ORDER) + mi
    doc = splice(doc, "<!-- hoteles:start -->", "<!-- hoteles:end -->", body, "<!-- clinicas:end -->")

    c = sector_card(tpl) + "\n"
    if "<!-- hoteles-card:start -->" not in doc:
        out, rest = "", doc
        for _ in range(2):  # home + /sectores: detrás de la tarjeta de hospitales
            a = rest.index('<a class="sector" href="/hospitales"')
            b = rest.index("</a>", a) + 4
            out += rest[:b] + "\n<!-- hoteles-card:start -->\n" + c + "<!-- hoteles-card:end -->"
            rest = rest[b:]
        doc = out + rest
    else:
        parts = doc.split("<!-- hoteles-card:start -->")
        out = parts[0]
        for p in parts[1:]:
            out += "<!-- hoteles-card:start -->\n" + c + p[p.index("<!-- hoteles-card:end -->"):]
        doc = out
    if doc.count("<!-- hoteles-card:start -->") != 2:
        raise SystemExit("esperaba 2 tarjetas de hoteles")

    if 'data-f="hoteles"' not in doc:
        doc = doc.replace('<b data-f="industria">Industria</b>', '<b data-f="industria">Industria</b><b data-f="hoteles">Hoteles</b>')
    m = re.search(r"var L=\{([^}]*)\}", doc)
    keys = m.group(1)
    for k in ["hoteles"] + ORDER:
        if f"{k}:1" not in keys:
            keys += f",{k}:1"
    doc = doc[:m.start(1)] + keys + doc[m.end(1):]

    io.open(INDEX, "w", encoding="utf-8", newline="\n").write(doc)
    for s in ORDER:
        print(f"  /{s:<8} {SPECS[s]['name']}")
    print(f"index.html: hub /hoteles + {len(ORDER)} landings, 2 tarjetas, {len(doc)/1e6:.2f} MB")


if __name__ == "__main__":
    main()
