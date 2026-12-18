#!/usr/bin/env python3
"""Genera las landings de clínicas de cookarobot.com a partir de una sola plantilla.

  base.html  la landing dental tal cual se importó del artboard, con el token {SLUG}
             en ids, enlaces y script. Es LA fuente: lo que se cambie aquí sale en todas.
  card.html  la tarjeta de sector (home y /sectores), con los textos de la dental.
  gen.py     una especificación por especialidad (textos, iconos, widget propio) y la capa
             de microinteracciones compartida. Escribe en ../../index.html entre marcadores:

    <!-- clinicas:start --> … <!-- clinicas:end -->               las landings + el hub /clinicas
    <!-- clinicas-cards:start --> … <!-- clinicas-cards:end -->   las tarjetas (home y /sectores)

Uso:  python tools/clinicas/gen.py          (desde la raíz del repo o desde cualquier sitio)

Rutas resultantes: /clinicas (hub), /clinicas/dental, /clinicas/dermatologia,
/clinicas/estetica, /clinicas/oftalmologia, /clinicas/general, /clinicas/pediatria. El router de
index.html resuelve
/clinicas/x → id="l-clinicas-x"; build.py genera clinicas/x.html al publicar.
"""
import io
import math
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")
HERE = os.path.dirname(os.path.abspath(__file__))
INDEX = os.path.join(HERE, "..", "..", "index.html")
ORDER = ["dental", "dermatologia", "estetica", "oftalmologia", "general", "pediatria"]
HERO_CLARO = False  # True: hero sobre el fondo claro de la web (opción A); False: azul marino
APP_CLARA = True    # True: la app del hero en tema claro (rail oscuro), como en la propuesta de producto
ACC_H1 = "#3F5BF0" if HERO_CLARO else "#7D91FF"
INK_H1 = "#121833" if HERO_CLARO else "#FFFFFF"


# ----------------------------------------------------------------------------- helpers
def rep(h, old, new, n=1):
    """Replace a whole text node `>old<` exactly n times (fails loud otherwise)."""
    pat = ">" + old + "<"
    c = h.count(pat)
    if c != n:
        raise SystemExit(f"texto {old!r}: esperaba {n} apariciones, hay {c}")
    return h.replace(pat, ">" + new + "<")


def raw(h, old, new, n=1):
    c = h.count(old)
    if c != n:
        raise SystemExit(f"fragmento {old[:60]!r}: esperaba {n} apariciones, hay {c}")
    return h.replace(old, new)


def svg_tag(label, style):
    return f'<svg viewBox="0 0 100 100" style="{style}" role="img" aria-label="{label}">'


# ----------------------------------------------------------------------------- fotos simuladas
# Cada especialidad dibuja sus propias "fotos" (100×100). `kind` es el papel que esa foto
# tenía en la landing dental; `style` se conserva para no tocar el layout.

def derma_photo(kind, style=None):
    skin = '<rect width="100" height="100" fill="#E9B997"/><g fill="#DDA985" opacity=".55"><circle cx="18" cy="22" r="1.4"/><circle cx="71" cy="14" r="1.1"/><circle cx="84" cy="63" r="1.3"/><circle cx="26" cy="78" r="1.2"/><circle cx="60" cy="88" r="1"/><circle cx="40" cy="12" r="1"/><circle cx="90" cy="34" r="1.1"/><circle cx="12" cy="52" r="1"/></g>'
    mole = '<path d="M41 44c5-9 20-8 21 3 1 10-10 16-19 10-5-4-5-9-2-13z" fill="#5B3A29"/><path d="M47 47c3-4 10-3 10 2 0 4-5 7-9 4-2-2-2-4-1-6z" fill="#3C2416" opacity=".85"/>'
    small = '<path d="M63 30c3-4 9-3 9 2 0 4-5 7-8 4-2-2-2-4-1-6z" fill="#7A4E36"/>'
    if kind in ("Frontal", "Foto frontal del caso", "Foto frontal", "Antes", "Antes del tratamiento"):
        return skin + mole + small + ('<circle cx="51" cy="50" r="19" fill="none" stroke="#7B5CF0" stroke-width="1.6" stroke-dasharray="4 3"/>' if kind.startswith("Foto") or kind == "Frontal" else "")
    if kind in ("Después", "Después del tratamiento"):
        return skin + '<path d="M38 52c8-2 16-2 24 0" stroke="#D29A7D" stroke-width="2.2" fill="none" stroke-linecap="round"/><g stroke="#C98D6E" stroke-width="1.1"><path d="M43 49v6M49 48.6v6M55 48.6v6M61 49v6"/></g>' + small
    if kind in ("Oclusal", "Oclusal superior", "Oclusal inferior", "Radiografía"):
        # dermatoscopia: campo circular, retículo pigmentado
        net = "".join(f'<path d="M{30+i*8} 30v40" stroke="#6B3F2A" stroke-width=".7" opacity=".5"/>' for i in range(6)) + "".join(f'<path d="M30 {30+i*8}h40" stroke="#6B3F2A" stroke-width=".7" opacity=".5"/>' for i in range(6))
        polar = kind == "Radiografía"
        return ('<rect width="100" height="100" fill="#1E1410"/><circle cx="50" cy="50" r="46" fill="#F1C8A6"/>' + ('<circle cx="50" cy="50" r="46" fill="#D9A27E" opacity=".35"/>' if polar else "") + '<clipPath id="dc"><circle cx="50" cy="50" r="46"/></clipPath><g clip-path="url(#dc)">' + net + mole.replace("#5B3A29", "#4A2A1A") + '<path d="M44 46c3-2 7-2 10 0" stroke="#2A1810" stroke-width="1.2" fill="none"/></g><circle cx="50" cy="50" r="46" fill="none" stroke="#3A2A24" stroke-width="2"/><circle cx="50" cy="50" r="28" fill="none" stroke="#FFFFFF" stroke-width=".8" stroke-dasharray="3 3" opacity=".7"/>')
    # lateral: brazo
    return '<rect width="100" height="100" fill="#D8CDBF"/><path d="M28 0h44v100H28z" fill="#E9B997"/><path d="M28 0c-2 30-2 70 0 100" stroke="#D6A684" stroke-width="1.4" fill="none"/>' + small.replace("63 30", "48 38") + '<path d="M50 62c2-3 7-2 7 1 0 3-4 5-6 3-1-1-2-3-1-4z" fill="#8A5A3F"/>'


def face_svg(kind):
    """Cara frontal con zonas de tratamiento (medicina estética)."""
    base = '<rect width="100" height="100" fill="#F2E3D6"/><path d="M22 60C18 30 32 12 50 12s32 18 28 48c-2 14-8 24-8 36H30c0-12-6-22-8-36z" fill="#4A2E22"/><ellipse cx="50" cy="52" rx="23" ry="28" fill="#F1C7A8"/><path d="M27 48c2-18 12-26 23-26s21 8 23 26c-6-8-13-11-23-11s-17 3-23 11z" fill="#4A2E22"/>'
    eyes = '<ellipse cx="41" cy="50" rx="3" ry="2" fill="#2A1A12"/><ellipse cx="59" cy="50" rx="3" ry="2" fill="#2A1A12"/><path d="M36 44q5-3 10 0M54 44q5-3 10 0" stroke="#5E3820" stroke-width="1.5" fill="none" stroke-linecap="round"/><path d="M50 52v8" stroke="#D9A98E" stroke-width="1.2" fill="none"/><path d="M43 68q7 4 14 0" stroke="#C96A6A" stroke-width="2.4" fill="none" stroke-linecap="round"/>'
    wrinkles = '<g stroke="#C9977A" stroke-width=".9" fill="none" opacity=".9"><path d="M38 33q12-2 24 0M40 29q10-2 20 0"/><path d="M47 40l2 4M53 40l-2 4"/><path d="M30 52l-4-2M30 55l-4 1M70 52l4-2M70 55l4 1"/></g>'
    marks = '<g fill="none" stroke="#7B5CF0" stroke-width="1.3"><circle cx="50" cy="42" r="4"/><circle cx="43" cy="31" r="3.2"/><circle cx="57" cy="31" r="3.2"/><circle cx="31" cy="52" r="3.2"/><circle cx="69" cy="52" r="3.2"/><circle cx="50" cy="68" r="3.6"/></g><g fill="#7B5CF0"><circle cx="50" cy="42" r="1.1"/><circle cx="43" cy="31" r="1.1"/><circle cx="57" cy="31" r="1.1"/><circle cx="31" cy="52" r="1.1"/><circle cx="69" cy="52" r="1.1"/><circle cx="50" cy="68" r="1.1"/></g>'
    profile = '<rect width="100" height="100" fill="#F2E3D6"/><path d="M30 14c22-8 44 2 44 26 0 10-4 16-6 22l6 6-5 2 2 8-8 2-2 10H34c0-10-10-18-10-36 0-20 2-34 6-40z" fill="#F1C7A8"/><path d="M26 56C18 30 32 10 56 12c10 1 16 8 18 16-10-6-26-6-34 6-4 6-4 14-14 22z" fill="#4A2E22"/><ellipse cx="60" cy="46" rx="2.6" ry="1.8" fill="#2A1A12"/><path d="M66 60q6 2 4 8" stroke="#C96A6A" stroke-width="2.2" fill="none" stroke-linecap="round"/><path d="M68 50l6 4-6 3" stroke="#D9A98E" stroke-width="1.2" fill="none"/>'
    if kind in ("Oclusal", "Lateral", "Lateral derecha", "Lateral izquierda"):
        flip = ' transform="scale(-1 1) translate(-100 0)"' if "izquierda" in kind or kind == "Lateral" else ""
        return f'<g{flip}>' + profile + '<g fill="none" stroke="#7B5CF0" stroke-width="1.3"><circle cx="62" cy="34" r="3.4"/><circle cx="70" cy="46" r="3"/></g></g>'
    if kind == "Radiografía":  # análisis facial: malla
        mesh = "".join(f'<path d="M{20+i*10} 10v80" stroke="#7B5CF0" stroke-width=".5" opacity=".55"/>' for i in range(7)) + "".join(f'<path d="M10 {15+i*10}h80" stroke="#7B5CF0" stroke-width=".5" opacity=".55"/>' for i in range(8))
        return base + eyes + mesh + '<path d="M50 22v60M27 52h46" stroke="#7B5CF0" stroke-width="1" stroke-dasharray="3 2"/>'
    if kind in ("Antes", "Antes del tratamiento"):
        return base + eyes + wrinkles
    if kind in ("Después", "Después del tratamiento"):
        return base + eyes
    if kind in ("Oclusal superior", "Oclusal inferior"):  # gesto
        return base + eyes.replace("M36 44q5-3 10 0M54 44q5-3 10 0", "M36 42q5-4 10-1M54 41q5-3 10 1") + wrinkles + marks
    return base + eyes + marks


def eye_svg(kind):
    """Ojo, retinografía, OCT y topografía (oftalmología)."""
    eye = '<rect width="100" height="100" fill="#F1C7A8"/><path d="M8 50C24 26 76 26 92 50 76 74 24 74 8 50z" fill="#FFFFFF"/><circle cx="50" cy="50" r="19" fill="#3C6E9A"/>' + "".join(f'<path d="M50 50l{round(19*math.cos(a*0.5236),2)} {round(19*math.sin(a*0.5236),2)}" stroke="#2A4F72" stroke-width=".9" opacity=".8"/>' for a in range(12)) + '<circle cx="50" cy="50" r="8" fill="#0B0F1E"/><circle cx="45" cy="44" r="3" fill="#FFFFFF" opacity=".9"/><path d="M8 50C24 26 76 26 92 50" stroke="#4A2E22" stroke-width="2.4" fill="none"/>'
    fundus = '<rect width="100" height="100" fill="#1A0A06"/><circle cx="50" cy="50" r="46" fill="#C8552B"/><circle cx="50" cy="50" r="46" fill="#E0703E" opacity=".6"/><circle cx="66" cy="48" r="8" fill="#F6C27A"/><circle cx="66" cy="48" r="4" fill="#FBE0A8"/><g stroke="#7A1E12" stroke-width="2" fill="none" stroke-linecap="round"><path d="M66 48c-10-8-18-6-30-16M66 48c-10 8-18 6-30 16M66 48c-8 0-20-4-30-2M66 48c-8 0-20 4-30 2"/><path d="M36 32c-4-2-6-6-10-8M36 64c-4 2-6 6-10 8" stroke-width="1.3"/></g><circle cx="40" cy="50" r="5" fill="#8E2A18" opacity=".55"/>'
    oct_ = '<rect width="100" height="100" fill="#0B0F1E"/><path d="M0 44c20 0 30 2 42 10 6 4 10 4 16 0 12-8 22-10 42-10v30H0z" fill="#E33B2E"/><path d="M0 48c20 0 30 2 42 10 6 4 10 4 16 0 12-8 22-10 42-10v22H0z" fill="#F3A33A"/><path d="M0 52c20 0 30 2 42 10 6 4 10 4 16 0 12-8 22-10 42-10v14H0z" fill="#5BC16A"/><path d="M0 58c20 0 30 1 42 7 6 3 10 3 16 0 12-6 22-7 42-7v10H0z" fill="#2E86DE"/><path d="M0 68h100v6H0z" fill="#7B4DFF" opacity=".9"/><path d="M50 30v44" stroke="#FFFFFF" stroke-width=".8" stroke-dasharray="2 2" opacity=".7"/><rect x="8" y="8" width="38" height="8" rx="2" fill="#FFFFFF" opacity=".12"/>'
    topo = '<rect width="100" height="100" fill="#0B0F1E"/>' + "".join(f'<circle cx="50" cy="50" r="{44-i*5}" fill="{c}"/>' for i, c in enumerate(["#1F3FBF", "#2E86DE", "#2FBF9B", "#5BC16A", "#D9D53A", "#F3A33A", "#E8612E", "#E33B2E", "#B51F2E"])) + '<g stroke="#0B0F1E" stroke-width=".6" opacity=".5"><path d="M50 6v88M6 50h88M19 19l62 62M81 19L19 81"/></g>'
    if kind in ("Frontal", "Foto frontal del caso", "Foto frontal", "Lateral", "Lateral derecha", "Lateral izquierda"):
        return eye if "izquierda" not in kind and kind != "Lateral" else eye.replace('cx="45" cy="44"', 'cx="55" cy="44"')
    if kind in ("Oclusal", "Oclusal superior"):
        return fundus
    if kind == "Oclusal inferior":
        return oct_
    if kind == "Radiografía":
        return topo
    # Antes / Después: optotipos borrosos vs nítidos
    letters = '<text x="50" y="34" text-anchor="middle" font-family="Poppins, Inter, sans-serif" font-weight="800" font-size="24" fill="#121833">E</text><text x="50" y="58" text-anchor="middle" font-family="Poppins, Inter, sans-serif" font-weight="800" font-size="16" fill="#121833">F P</text><text x="50" y="78" text-anchor="middle" font-family="Poppins, Inter, sans-serif" font-weight="800" font-size="11" fill="#121833">T O Z</text><text x="50" y="92" text-anchor="middle" font-family="Poppins, Inter, sans-serif" font-weight="800" font-size="7.5" fill="#121833">L P E D</text>'
    if kind in ("Antes", "Antes del tratamiento"):
        return '<rect width="100" height="100" fill="#FFFFFF"/><defs><filter id="bl"><feGaussianBlur stdDeviation="1.7"/></filter></defs><g filter="url(#bl)" opacity=".8">' + letters + "</g>"
    return '<rect width="100" height="100" fill="#FFFFFF"/>' + letters


# ----------------------------------------------------------------------------- widgets propios
# Sustituyen al periodontograma: la tarjeta grande de «Portal de la clínica» y la diapositiva 2 del hero.

def general_svg(kind):
    """ECG, analítica, radiografía de tórax, espirometría y tensión (medicina general)."""
    grid = '<rect width="100" height="100" fill="#FDECEC"/>' + "".join(f'<path d="M{i*10} 0v100M0 {i*10}h100" stroke="#F3B9B9" stroke-width=".6"/>' for i in range(1, 10))
    beat = "M0 62h8l3-6 3 6h6l3-22 4 40 4-26 3 8h8"
    ecg = grid + f'<path d="{beat}" fill="none" stroke="#1E1E2E" stroke-width="1.6" stroke-linejoin="round"/><path d="{beat.replace("M0", "M42")}" fill="none" stroke="#1E1E2E" stroke-width="1.6" stroke-linejoin="round"/><path d="M84 62h16" fill="none" stroke="#1E1E2E" stroke-width="1.6"/>'
    if kind in ("Frontal", "Foto frontal del caso", "Foto frontal"):
        return ecg + ('<rect x="40" y="30" width="30" height="48" rx="4" fill="none" stroke="#7B5CF0" stroke-width="1.4" stroke-dasharray="4 3"/>' if kind != "Frontal" else "")
    if kind in ("Oclusal", "Oclusal superior", "Oclusal inferior"):
        rows = [("Glucosa", 46, "#3F5BF0"), ("Colesterol", 70, "#3F5BF0"), ("LDL", 86, "#E5484D"), ("HDL", 40, "#3F5BF0"), ("Creatinina", 52, "#3F5BF0")]
        bars = "".join(f'<rect x="8" y="{20+i*15}" width="84" height="9" rx="2" fill="#EEF0FA"/><rect x="8" y="{20+i*15}" width="{w*.84:.0f}" height="9" rx="2" fill="{c}"/>' for i, (_, w, c) in enumerate(rows))
        return '<rect width="100" height="100" fill="#FFFFFF"/><rect x="8" y="8" width="40" height="5" rx="1.5" fill="#C9D2FF"/>' + bars + '<path d="M70 8v88" stroke="#C9D2FF" stroke-width=".8" stroke-dasharray="2 2"/>'
    if kind in ("Lateral", "Lateral derecha", "Lateral izquierda"):
        lat = kind == "Lateral izquierda"
        ribs = "".join(f'<path d="M50 {24+i*9}q-26 2-34 12M50 {24+i*9}q26 2 34 12" stroke="#D5DCEF" stroke-width="1.4" fill="none" opacity=".8"/>' for i in range(6))
        if lat:
            return '<rect width="100" height="100" fill="#0B0F1E"/><ellipse cx="50" cy="56" rx="26" ry="36" fill="#A9B4D6" opacity=".35"/><path d="M50 14v84" stroke="#D5DCEF" stroke-width="3" opacity=".9"/>'
        return '<rect width="100" height="100" fill="#0B0F1E"/><ellipse cx="33" cy="56" rx="17" ry="30" fill="#A9B4D6" opacity=".45"/><ellipse cx="67" cy="56" rx="17" ry="30" fill="#A9B4D6" opacity=".45"/><path d="M50 14v84" stroke="#D5DCEF" stroke-width="3" opacity=".9"/>' + ribs + '<path d="M36 62c8 10 20 10 24 2" fill="#A9B4D6" opacity=".35"/>'
    if kind == "Radiografía":  # espirometría: curva flujo-volumen
        return '<rect width="100" height="100" fill="#FFFFFF"/><path d="M12 84h78M12 84V14" stroke="#C9D2FF" stroke-width="1.2"/><path d="M12 84c6-50 14-62 22-62 10 0 18 30 56 62" fill="none" stroke="#3F5BF0" stroke-width="2.2" stroke-linecap="round"/><path d="M12 84c6-44 12-54 20-54 8 0 16 24 50 54" fill="none" stroke="#C9D2FF" stroke-width="1.6" stroke-dasharray="3 3"/><circle cx="34" cy="22" r="3" fill="#E5484D"/>'
    # tensión: junio alta (rojo) / hoy en rango (verde)
    hoy = kind in ("Después", "Después del tratamiento")
    ys = [48, 52, 50, 54, 58, 62, 66] if hoy else [30, 26, 32, 28, 34, 30, 28]
    col = "#2E8B57" if hoy else "#E5484D"
    pts = " ".join(f"{14+i*12},{y}" for i, y in enumerate(ys))
    dots = "".join(f'<circle cx="{14+i*12}" cy="{y}" r="2.6" fill="{col}"/>' for i, y in enumerate(ys))
    return f'<rect width="100" height="100" fill="#FFFFFF"/><rect x="8" y="56" width="84" height="22" rx="3" fill="#2E8B57" opacity=".1"/><path d="M8 56h84M8 78h84" stroke="#2E8B57" stroke-width=".8" stroke-dasharray="2 2" opacity=".6"/><polyline points="{pts}" fill="none" stroke="{col}" stroke-width="2"/>{dots}'


# --- pediatría: curvas de crecimiento (talla en cm, OMS niños), otoscopia, garganta, vacunas, edad ósea
G_AGES = [0, .5, 1, 1.5, 2, 3, 4]
G_P3 = [46.3, 63.6, 71.3, 77.2, 81.4, 89.1, 95.4]
G_P50 = [49.9, 67.6, 75.7, 82.3, 87.1, 96.1, 103.3]
G_P97 = [53.4, 71.6, 80.2, 87.3, 93.6, 103.1, 111.2]
G_NINO = [50, 68, 76, 82.5, 87, 96]  # Pablo S., del nacimiento a los 3 años


def _smooth(pts):
    """Catmull-Rom → Bézier: una curva suave que pasa por los puntos."""
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, len(pts) - 1)]
        d += (f"C{p1[0] + (p2[0] - p0[0]) / 6:.1f} {p1[1] + (p2[1] - p0[1]) / 6:.1f} "
              f"{p2[0] - (p3[0] - p1[0]) / 6:.1f} {p2[1] - (p3[1] - p1[1]) / 6:.1f} {p2[0]:.1f} {p2[1]:.1f}")
    return d


def _gpts(vals, x0, x1, y0, y1):
    """Talla → coordenadas: 0–4 años en [x0, x1], 44–113 cm en [y1, y0] (y0 arriba)."""
    return [(x0 + a / 4 * (x1 - x0), y1 - (v - 44) / 69 * (y1 - y0)) for a, v in zip(G_AGES, vals)]


def _gband(x0, x1, y0, y1):
    lo, mid, hi = (_gpts(v, x0, x1, y0, y1) for v in (G_P3, G_P50, G_P97))
    return _smooth(hi) + "L" + _smooth(lo[::-1])[1:] + "Z", _smooth(mid), lo, mid, hi


def growth_thumb(upto=6, col="#3F5BF0", big=False):
    """Curva de talla en miniatura (100×100): banda P3–P97, P50 y la trayectoria del niño."""
    band, mid, lo, _, hi = _gband(12, 90, 12, 84)
    kid = _gpts(G_NINO[:upto], 12, 90, 12, 84)
    lx, ly = kid[-1]
    dots = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.3" fill="{col}"/>' for x, y in kid[:-1])
    tags = "".join(f'<text x="92" y="{y + 1.6:.1f}" font-size="4.6" font-weight="700" fill="#8F96B8" font-family="Poppins, Inter, sans-serif">{t}</text>' for t, (_, y) in (("P97", hi[-1]), ("P3", lo[-1]))) if big else ""
    return ('<rect width="100" height="100" fill="#FFFFFF"/><path d="M12 8v76h80" fill="none" stroke="#C9D2FF" stroke-width="1.2"/>'
            f'<path d="{band}" fill="#E3E8FD"/><path d="{mid}" fill="none" stroke="#9DABF7" stroke-width="1.1" stroke-dasharray="3 3"/>'
            f'<path d="{_smooth(kid)}" fill="none" stroke="{col}" stroke-width="2.2" stroke-linecap="round"/>{dots}'
            f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="6.5" fill="{col}" opacity=".18"/><circle cx="{lx:.1f}" cy="{ly:.1f}" r="3.4" fill="{col}" stroke="#FFFFFF" stroke-width="1.2"/>{tags}')


def pedia_svg(kind):
    """Curva de crecimiento, otoscopia, calendario vacunal, garganta, exantema y edad ósea (pediatría)."""
    if kind in ("Frontal", "Foto frontal del caso", "Foto frontal"):
        return growth_thumb(big=kind == "Foto frontal del caso")
    if kind in ("Oclusal", "Oclusal superior"):  # otoscopia: tímpano, mango del martillo y cono de luz
        return ('<rect width="100" height="100" fill="#1E1410"/><circle cx="50" cy="50" r="46" fill="#C98670"/><circle cx="50" cy="50" r="38" fill="#E2A690"/>'
                '<ellipse cx="50" cy="52" rx="27" ry="29" fill="#EBDCD2" stroke="#CFA493" stroke-width="1.4"/><ellipse cx="50" cy="52" rx="27" ry="29" fill="#F4B9A6" opacity=".28"/>'
                '<path d="M57 26c-3 8-5 17-7 26" stroke="#D9776A" stroke-width="5" fill="none" stroke-linecap="round" opacity=".35"/><path d="M57 26c-3 8-5 17-7 26" stroke="#FBF4EE" stroke-width="3" fill="none" stroke-linecap="round"/><circle cx="50" cy="52" r="2.6" fill="#FBF4EE"/>'
                '<path d="M51 55l13 17-9 2z" fill="#FFFFFF" opacity=".8"/><circle cx="50" cy="50" r="46" fill="none" stroke="#3A2A24" stroke-width="2"/>')
    if kind == "Oclusal inferior":  # calendario vacunal: dosis puestas y las dos que tocan
        cells = ""
        for r in range(4):
            for c in range(4):
                x, y = 12 + c * 20, 26 + r * 17
                if (r, c) in ((3, 2), (3, 3)):
                    cells += f'<rect x="{x}" y="{y}" width="16" height="12" rx="3" fill="#FDECEC" stroke="#E5484D" stroke-width="1" stroke-dasharray="2.4 2"/>'
                else:
                    cells += f'<rect x="{x}" y="{y}" width="16" height="12" rx="3" fill="#DDF3E6"/><path d="M{x + 4.5} {y + 6.2}l2.4 2.4 4.6-4.8" fill="none" stroke="#2E8B57" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>'
        return '<rect width="100" height="100" fill="#FFFFFF"/><rect x="12" y="10" width="42" height="5" rx="1.5" fill="#C9D2FF"/><rect x="60" y="10" width="28" height="5" rx="1.5" fill="#EEF0FA"/>' + cells
    if kind in ("Lateral", "Lateral derecha"):  # garganta: amígdalas, úvula y depresor
        return ('<rect width="100" height="100" fill="#F1C7A8"/><ellipse cx="50" cy="52" rx="42" ry="38" fill="#D0706F"/><ellipse cx="50" cy="52" rx="35" ry="31" fill="#7A1E2A"/>'
                '<path d="M22 44c8-16 48-16 56 0-10-6-46-6-56 0z" fill="#B8454E"/><rect x="29" y="24" width="42" height="7" rx="3.5" fill="#FFFFFF" opacity=".92"/>'
                '<path d="M46 36c0 8 2 13 4 13s4-5 4-13z" fill="#E77A80"/><ellipse cx="29" cy="55" rx="8" ry="11" fill="#E77A80"/><ellipse cx="71" cy="55" rx="8" ry="11" fill="#E77A80"/>'
                '<ellipse cx="50" cy="78" rx="26" ry="13" fill="#E8848C"/><rect x="42" y="66" width="16" height="36" rx="4" fill="#EAD4A9"/><path d="M50 70v30" stroke="#D8BE8C" stroke-width=".8"/>')
    if kind == "Lateral izquierda":  # piel con exantema
        dots = [(22, 24, 3), (38, 16, 2.2), (58, 22, 3.2), (78, 18, 2.4), (30, 42, 2.6), (48, 38, 3.4), (68, 44, 2.8), (86, 38, 2), (16, 60, 2.4), (36, 62, 3), (56, 60, 2.2), (74, 64, 3.2), (26, 82, 3), (46, 80, 2.4), (64, 84, 2.8), (84, 80, 2.2)]
        return '<rect width="100" height="100" fill="#F1C7A8"/>' + "".join(f'<circle cx="{x}" cy="{y}" r="{r + 1.6}" fill="#E5484D" opacity=".16"/><circle cx="{x}" cy="{y}" r="{r}" fill="#D8525A" opacity=".8"/>' for x, y, r in dots)
    if kind == "Radiografía":  # edad ósea: mano y muñeca, con los cartílagos de crecimiento abiertos
        bones = [("M40 68L35 50", 4.4), ("M46 66L44.5 44", 4.6), ("M52 66L53 43", 4.6), ("M58 67L62 47", 4.2), ("M35 73L26 62", 4.6),
                 ("M33.6 45L31 32", 3.6), ("M30.2 28L29 21", 3.2), ("M44.2 40L43.6 25", 3.8), ("M43.4 21L43 13", 3.2), ("M53.3 39L54 25", 3.8), ("M54.2 21L54.6 14", 3.2),
                 ("M63 43L65.4 33", 3.4), ("M66.2 29L67.4 23", 3), ("M24 59L18 50", 3.8), ("M16.2 47L12.6 41", 3.2), ("M44 85L42.5 100", 7.5), ("M57 85L59 100", 5.5)]
        carp = [(41, 77), (48, 75), (55, 76), (44, 71.5), (52, 71)]
        return ('<rect width="100" height="100" fill="#0B0F1E"/><path d="M28 100c-4-18-14-24-18-40 6-4 12 2 14 6l-2-34c8-4 12 2 12 2l2-24c8-2 12 2 12 2l10 2 10 8 6 12-4 34 2 32z" fill="#A9B4D6" opacity=".14"/>'
                + "".join(f'<path d="{d}" stroke="#D5DCEF" stroke-width="{w}" stroke-linecap="round" fill="none"/>' for d, w in bones)
                + "".join(f'<circle cx="{x}" cy="{y}" r="2.7" fill="#D5DCEF"/>' for x, y in carp))
    if kind in ("Antes", "Antes del tratamiento"):  # la curva hasta la revisión de los 2 años
        return growth_thumb(upto=5, col="#3F5BF0")
    return growth_thumb(upto=6, col="#2E8B57")  # hoy


def growth(dark):
    """Curva de talla con la trayectoria del niño, las tres medidas de hoy con su percentil y lo que toca."""
    ink = "#FFFFFF" if dark else "#121833"
    sub = "#C3C7DA" if dark else "#545B78"
    fill = "#232B52" if dark else "#FFFFFF"
    line = "#3A4685" if dark else "#C9D2FF"
    soft = "#2B3566" if dark else "#E3E8FD"
    blue = "#7D91FF" if dark else "#3F5BF0"
    x0, x1, y0, y1 = 20, 190, 8, 70
    band, mid, lo, p50, hi = _gband(x0, x1, y0, y1)
    kid = _gpts(G_NINO, x0, x1, y0, y1)
    lx, ly = kid[-1]
    font = 'font-family="Poppins, Inter, sans-serif"'
    ticks = "".join(f'<text x="{x0 + a / 4 * (x1 - x0):.1f}" y="82" text-anchor="middle" font-size="6.5" font-weight="600" fill="{sub}" {font}>{t}</text>' for a, t in ((0, "0"), (1, "1"), (2, "2"), (3, "3"), (4, "4 años")))
    tags = "".join(f'<text x="{x1 + 4}" y="{pts[-1][1] + 2.2:.1f}" font-size="6" font-weight="700" fill="{sub}" {font}>{t}</text>' for t, pts in (("P97", hi), ("P50", p50), ("P3", lo)))
    chart = (f'<svg viewBox="0 0 220 88" style="width: 100%; max-width: 420px; display: block; margin: 0 auto" aria-hidden="true">'
             f'<path d="M{x0} 4v{y1 - 4}h{x1 - x0 + 4}" fill="none" stroke="{line}" stroke-width="1"/><path d="{band}" fill="{soft}"/><path d="{mid}" fill="none" stroke="{line}" stroke-width="1" stroke-dasharray="3 3"/>'
             f'<path d="{_smooth(kid)}" fill="none" stroke="{blue}" stroke-width="2" stroke-linecap="round"/>'
             + "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.2" fill="{blue}"/>' for x, y in kid[:-1])
             + f'<circle cx="{lx:.1f}" cy="{ly:.1f}" r="6" fill="{blue}" opacity=".2"/><circle cx="{lx:.1f}" cy="{ly:.1f}" r="3.2" fill="{blue}" stroke="{fill}" stroke-width="1.2"/>'
             f'<text x="{lx + 5:.1f}" y="{ly + 13:.1f}" font-size="7.5" font-weight="800" fill="{ink}" {font}>96 cm</text>'
             f'<text x="24" y="13" font-size="6" font-weight="700" letter-spacing=".8" fill="{sub}" {font}>TALLA · CM</text>{ticks}{tags}</svg>')
    def row(label, hoy, pct):
        return (f'<div style="display: flex; align-items: center; gap: 6px; padding: 7px 10px; border-radius: 10px; background: {fill}; border: 1px solid {line}">'
                f'<p style="margin: 0; flex: 1; min-width: 0; font-size: 12px; font-weight: 800; color: {ink}; white-space: nowrap; overflow: hidden; text-overflow: ellipsis">{label}</p>'
                f'<p style="margin: 0; font-size: 12.5px; font-weight: 700; color: {ink}; white-space: nowrap; font-variant-numeric: tabular-nums">{hoy}</p>'
                f'<p style="margin: 0; flex: none; min-width: 30px; text-align: center; font-size: 11px; font-weight: 700; padding: 2px 6px; border-radius: 6px; background: {soft}; color: {blue}; font-variant-numeric: tabular-nums">{pct}</p></div>')
    def chip(t, hot=False):
        return f'<span style="font-size: 11px; font-weight: 700; padding: 4px 9px; border-radius: 99px; background: {"#E5484D" if hot else fill}; border: 1px solid {"#E5484D" if hot else line}; color: {"#FFFFFF" if hot else ink}">{t}</span>'
    return (f'<div style="background: {fill}; border: 1px solid {line}; border-radius: 10px; padding: 6px 6px 2px">{chart}</div>'
            + row("Peso", "14,2 kg", "P48") + row("Talla", "96 cm", "P50") + row("P. cefálico", "49,5 cm", "P50")
            + f'<div style="display: flex; gap: 8px; flex-wrap: wrap">{chip("Desarrollo · acorde a la edad")}{chip("Vacunas · tocan 2 dosis", True)}</div>')


def tile(bg, icon, label, value, delta=""):
    d = f' <span style="font-size: 11px; font-weight: 600; color: #6FD39C">{delta}</span>' if delta else ' <span style="font-size: 11px; font-weight: 600; color: #6FD39C"></span>'
    return f'<div style="flex: 1; min-width: 0; background: #141A33; border-radius: 14px; padding: 12px 14px; display: flex; gap: 10px; align-items: center"><div style="width: 34px; height: 34px; flex: none; border-radius: 10px; background: {bg}; display: flex; align-items: center; justify-content: center"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{icon}</svg></div><div style="min-width: 0"><p style="margin: 0; font-size: 11px; color: #C3C7DA">{label}</p><p style="margin: 0; font-size: 20px; font-weight: 800; color: #FFFFFF; line-height: 1.1">{value}{d}</p></div></div>'


ICON_DICT = '<path d="M12 3l2 6 6 2-6 2-2 6-2-6-6-2 6-2z"/>'


def slide2(sp, inner):
    return (f'<div class="cl-slide" data-slide="2" hidden><div class="dcfade" style="display: flex; flex-direction: column; gap: 12px"><div style="display: flex; align-items: center; gap: 10px"><div style="width: 32px; height: 32px; flex: none; border-radius: 16px; background: #7B5CF0; color: #FFFFFF; font-size: 12px; font-weight: 700; display: flex; align-items: center; justify-content: center">PS</div><div><p style="margin: 0; font-size: 14px; font-weight: 700; color: #FFFFFF">Pablo S. · {sp["widget"]}</p><p style="margin: 0; font-size: 11px; color: #C3C7DA">Comparado con junio</p></div></div>'
            f'<div style="background: #141A33; border-radius: 14px; padding: 14px; display: flex; flex-direction: column; gap: 10px">{inner}</div>'
            f'<div style="display: flex; gap: 10px">{tile("#E5484D", sp["icon"], sp["kpi"][0], sp["kpi"][1], sp["kpi"][2])}{tile("#3F5BF0", ICON_DICT, "Dictado por voz", "<span class=\"cnt\">32</span> s")}</div></div></div>')


def widget_card(sp, inner):
    s = sp["stats"]
    return (f'<div style="background: #FFFFFF; border: 1px solid #E6E7EE; border-radius: 22px; padding: 24px; display: flex; flex-direction: column; gap: 16px; box-shadow: 0 18px 50px rgba(30,40,90,.07); "><p style="margin: 0; font-size: 12px; font-weight: 700; letter-spacing: 2px; color: #3F5BF0">{sp["widget"].upper()} · PABLO S.</p>'
            f'<div style="background: #EEF0FA; border-radius: 16px; padding: 14px 12px; display: flex; flex-direction: column; gap: 10px">{inner}</div>'
            f'<div style="display: flex; justify-content: space-between; gap: 10px; flex-wrap: wrap"><p style="margin: 0; font-size: 13px; color: #545B78"><span style="color: #E5484D; font-weight: 700">●</span> {sp["legend"][0]}</p><p style="margin: 0; font-size: 13px; font-weight: 700; color: #2E8B57">{sp["legend"][1]}</p></div>'
            f'<div style="display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 10px">'
            f'<div style="background: #EEF0FA; border-radius: 14px; padding: 12px 14px"><p style="margin: 0; font-size: 12px; color: #545B78">{s[0][0]}</p><p style="margin: 2px 0 0; font-size: 22px; font-weight: 800; color: #121833">{s[0][1]}</p></div>'
            f'<div style="background: #EEF0FA; border-radius: 14px; padding: 12px 14px"><p style="margin: 0; font-size: 12px; color: #545B78">{s[1][0]}</p><p style="margin: 2px 0 0; font-size: 22px; font-weight: 800; color: #E5484D">{s[1][1]}</p></div>'
            f'<div style="background: #EEF0FA; border-radius: 14px; padding: 12px 14px"><p style="margin: 0; font-size: 12px; color: #545B78">{s[2][0]}</p><p style="margin: 2px 0 0; font-size: 22px; font-weight: 800; color: #121833">{s[2][1]}</p></div></div>'
            f'<div style="display: flex; align-items: center; gap: 10px; padding: 12px 14px; border-radius: 14px; border: 1px dashed #C9D2FF"><svg width="26" height="26" viewBox="0 0 48 48" aria-hidden="true"><rect x="17" y="5" width="14" height="24" rx="7" fill="#C9D2FF" stroke="#3F5BF0" stroke-width="2.4"/><path d="M10 23a14 14 0 0 0 28 0M24 37v7M17 44h14" fill="none" stroke="#3F5BF0" stroke-width="2.4" stroke-linecap="round"/></svg><p style="margin: 0; font-size: 14px; line-height: 1.4; color: #121833">{sp["dict"][0]} <b style="color: #3F5BF0">{sp["dict"][1]}</b></p></div></div>')


def body_map(dark):
    ink = "#C3C7DA" if dark else "#545B78"
    fill = "#232B52" if dark else "#FFFFFF"
    line = "#3A4685" if dark else "#C9D2FF"
    body = '<path d="M30 6a7 7 0 1 1 0 14 7 7 0 0 1 0-14zM22 22h16l8 6 4 26-6 1-3-18v26l4 42h-8l-5-34-5 34h-8l4-42V37l-3 18-6-1 4-26z"/>'
    def fig(x, label, dots):
        d = "".join(f'<circle cx="{cx}" cy="{cy}" r="3.2" fill="{c}"/>' + (f'<circle cx="{cx}" cy="{cy}" r="6" fill="none" stroke="{c}" stroke-width="1" opacity=".55"/>' if c == "#E5484D" else "") for cx, cy, c in dots)
        return f'<g transform="translate({x} 0)"><g fill="{fill}" stroke="{line}" stroke-width="1.5">{body}</g>{d}<text x="30" y="120" text-anchor="middle" font-size="7" font-weight="700" fill="{ink}" font-family="Poppins, Inter, sans-serif">{label}</text></g>'
    svg = ('<svg viewBox="0 0 252 124" style="width: 100%; max-width: 460px; display: block; margin: 0 auto" aria-hidden="true">'
           + fig(20, "FRENTE", [(22, 40, "#7B5CF0"), (41, 46, "#7B5CF0"), (33, 78, "#7B5CF0")])
           + fig(90, "ESPALDA", [(30, 32, "#E5484D"), (22, 50, "#7B5CF0"), (38, 58, "#7B5CF0"), (28, 72, "#7B5CF0")])
           + '<g transform="translate(160 14)">'
           + "".join(f'<g transform="translate(0 {i*24})"><rect width="88" height="18" rx="6" fill="{fill}" stroke="{line}" stroke-width="1"/><circle cx="9" cy="9" r="3" fill="{c}"/><text x="16" y="12" font-size="6.5" font-weight="700" fill="{ink}" font-family="Poppins, Inter, sans-serif">{t}</text></g>' for i, (t, c) in enumerate([("Espalda alta · 6 mm", "#E5484D"), ("Hombro · 3 mm", "#7B5CF0"), ("Brazo · 2 mm", "#7B5CF0"), ("Lumbar · 4 mm", "#7B5CF0")]))
           + "</g></svg>")
    return svg


def face_plan(dark):
    ink = "#FFFFFF" if dark else "#121833"
    sub = "#C3C7DA" if dark else "#545B78"
    fill = "#232B52" if dark else "#FFFFFF"
    line = "#3A4685" if dark else "#C9D2FF"
    face = '<svg viewBox="0 0 100 100" style="width: 104px; flex: none" aria-hidden="true">' + face_svg("Frontal").replace('<rect width="100" height="100" fill="#F2E3D6"/>', "") + "</svg>"
    rows = [("Entrecejo", "20 U", "#E5484D"), ("Frente", "12 U", "#7B5CF0"), ("Patas de gallo", "2 × 8 U", "#7B5CF0"), ("Labios", "0,5 ml", "#7B5CF0")]
    lst = "".join(f'<div style="display: flex; align-items: center; gap: 8px; padding: 7px 10px; border-radius: 10px; background: {fill}; border: 1px solid {line}"><span style="width: 8px; height: 8px; border-radius: 4px; background: {c}; flex: none"></span><p style="margin: 0; flex: 1; min-width: 0; font-size: 12px; font-weight: 600; color: {ink}; white-space: nowrap; overflow: hidden; text-overflow: ellipsis">{z}</p><p style="margin: 0; flex: none; font-size: 12px; font-weight: 800; color: {ink}; white-space: nowrap">{u}</p></div>' for z, u, c in rows)
    return f'<div style="display: flex; flex-wrap: wrap; justify-content: center; gap: 10px 14px; align-items: center">{face}<div style="flex: 1 1 170px; min-width: 0; display: flex; flex-direction: column; gap: 6px">{lst}<p style="margin: 2px 0 0; font-size: 11px; color: {sub}">Sesión 2 · 48 U en total · revisión a 15 días</p></div></div>'


def refraction(dark):
    ink = "#FFFFFF" if dark else "#121833"
    sub = "#C3C7DA" if dark else "#545B78"
    fill = "#232B52" if dark else "#FFFFFF"
    line = "#3A4685" if dark else "#C9D2FF"
    head = "".join(f'<p style="margin: 0; font-size: 10px; font-weight: 700; letter-spacing: 1px; color: {sub}; text-align: center">{h}</p>' for h in ["", "ESFERA", "CIL.", "EJE", "AV"])
    def row(eye, vals, hot):
        cells = f'<p style="margin: 0; font-size: 12px; font-weight: 800; color: {ink}">{eye}</p>'
        for i, v in enumerate(vals):
            c = "#E5484D" if i == hot else ink
            cells += f'<p style="margin: 0; font-size: 13px; font-weight: 700; color: {c}; text-align: center; font-variant-numeric: tabular-nums">{v}</p>'
        return f'<div style="display: grid; grid-template-columns: 30px minmax(0, 1.2fr) minmax(0, 1.2fr) minmax(0, 1fr) minmax(0, .8fr); align-items: center; gap: 4px; padding: 6px 8px; border-radius: 9px; line-height: 1.4; background: {fill}; border: 1px solid {line}">{cells}</div>'
    return (f'<div style="display: grid; grid-template-columns: 30px minmax(0, 1.2fr) minmax(0, 1.2fr) minmax(0, 1fr) minmax(0, .8fr); gap: 4px; padding: 0 9px">{head}</div>'
            + row("OD", ["−3,25", "−0,75", "180°", "1,0"], 0) + row("OS", ["−2,75", "−0,50", "175°", "1,0"], -1)
            + f'<div style="display: flex; gap: 6px; flex-wrap: wrap"><span style="font-size: 11px; font-weight: 700; padding: 4px 9px; border-radius: 99px; white-space: nowrap; border: 1px solid {line}; background: {fill}; color: {ink}">PIO 14 / 15 mmHg</span><span style="font-size: 11px; font-weight: 700; padding: 4px 9px; border-radius: 99px; white-space: nowrap; border: 1px solid {line}; background: {fill}; color: {ink}">OCT mácula · normal</span><span style="font-size: 11px; font-weight: 700; padding: 4px 9px; border-radius: 99px; white-space: nowrap; border: 1px solid #E5484D; background: #E5484D; color: #FFFFFF">OD −0,50 D desde junio</span></div>')


def vitals(dark):
    ink = "#FFFFFF" if dark else "#121833"
    sub = "#C3C7DA" if dark else "#545B78"
    fill = "#232B52" if dark else "#FFFFFF"
    line = "#3A4685" if dark else "#C9D2FF"
    head = "".join(f'<p style="margin: 0; font-size: 10px; font-weight: 700; letter-spacing: 1px; color: {sub}; text-align: center">{h}</p>' for h in ["", "HOY", "JUNIO", "Δ"])
    def row(label, hoy, junio, delta, hot=False):
        c = "#E5484D" if hot else ink
        cells = f'<p style="margin: 0; font-size: 12px; font-weight: 800; color: {ink}">{label}</p>'
        cells += f'<p style="margin: 0; font-size: 13px; font-weight: 700; color: {c}; text-align: center; font-variant-numeric: tabular-nums">{hoy}</p>'
        cells += f'<p style="margin: 0; font-size: 13px; font-weight: 600; color: {sub}; text-align: center; font-variant-numeric: tabular-nums">{junio}</p>'
        cells += f'<p style="margin: 0; font-size: 12px; font-weight: 700; color: {"#E5484D" if hot else "#2E8B57"}; text-align: center">{delta}</p>'
        return f'<div style="display: grid; grid-template-columns: 64px minmax(0, 1.25fr) minmax(0, 1.25fr) minmax(0, .8fr); align-items: center; gap: 4px; padding: 5px 8px; border-radius: 9px; line-height: 1.4; background: {fill}; border: 1px solid {line}">{cells}</div>'
    def chip(t, hot=False):
        return f'<span style="font-size: 11px; font-weight: 700; padding: 4px 9px; border-radius: 99px; white-space: nowrap; border: 1px solid {"#E5484D" if hot else line}; background: {"#E5484D" if hot else fill}; color: {"#FFFFFF" if hot else ink}">{t}</span>'
    return (f'<div style="display: grid; grid-template-columns: 64px minmax(0, 1.25fr) minmax(0, 1.25fr) minmax(0, .8fr); gap: 4px; padding: 0 9px">{head}</div>'
            + row("TA", "128/82", "142/90", "↓14") + row("FC", "72", "78", "↓6") + row("Glucosa", "98", "104", "↓6") + row("LDL", "138", "141", "↓3", hot=True)
            + f'<div style="display: flex; gap: 6px; flex-wrap: wrap">{chip("ECG · ritmo sinusal")}{chip("Analítica · 1 fuera de rango")}{chip("LDL 138 mg/dl", True)}</div>')


# ----------------------------------------------------------------------------- especificaciones
ICON_PULSE = '<path d="M3 12h4l2-5 3 10 2-7 1.5 2H21"/>'
ICON_BODY = '<path d="M12 3a2 2 0 1 0 0 4 2 2 0 0 0 0-4zM9 8h6l2 1 1 6h-2l-1-4v10h-2v-6h-2v6H9V11l-1 4H6l1-6z"/>'
ICON_SPARK = '<path d="M12 3l1.8 4.7L18.5 9.5l-4.7 1.8L12 16l-1.8-4.7L5.5 9.5l4.7-1.8z M5 17l.8 2 2 .8-2 .8L5 22.5l-.8-1.9-2-.8 2-.8z M19 15l.6 1.5 1.5.6-1.5.6-.6 1.5-.6-1.5-1.5-.6 1.5-.6z"/>'
ICON_EYE = '<path d="M2 12s3.5-6 10-6 10 6 10 6-3.5 6-10 6S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>'
ICON_GROW = '<path d="M4 4v16h16"/><path d="M7 16c5-1 8-4 11-10"/><circle cx="18" cy="6" r="1.4"/>'
ICON_DOC = '<path d="M7 3h7l4 4v14H7z"/><path d="M14 3v4h4M10 12h5M10 16h5"/>'
ICON_PHONE = '<path d="M5 4h4l2 5-3 2a11 11 0 0 0 5 5l2-3 5 2v4a2 2 0 0 1-2 2A17 17 0 0 1 3 6a2 2 0 0 1 2-2z"/>'
ICON_CARD = '<rect x="3" y="6" width="18" height="13" rx="3"/><path d="M3 10h18M7 15h4"/>'
ICON_MIC = '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3M9 21h6"/>'
ICON_CHECK = '<path d="M5 12l4 4 10-10"/>'
ICON_ARROW = '<path d="M5 12h14M13 6l6 6-6 6"/>'
BADGE = {  # 120×120, misma paleta que los de la dental
    "clinic": {
        "general": '<path d="M38 14v34a22 22 0 0 0 44 0V14" fill="none" stroke="#C9D2FF" stroke-width="10" stroke-linecap="round"/><path d="M60 70v14a16 16 0 0 0 32 0V72" fill="none" stroke="#7D91FF" stroke-width="9" stroke-linecap="round"/><circle cx="92" cy="60" r="13" fill="#FFFFFF" stroke="#3F5BF0" stroke-width="7"/><path d="M30 14h16M74 14h16" stroke="#C9D2FF" stroke-width="10" stroke-linecap="round"/>',
        "dermatologia": '<circle cx="52" cy="52" r="34" fill="#FFFFFF" stroke="#C9D2FF" stroke-width="12"/><path d="M78 78l26 26" stroke="#7D91FF" stroke-width="14" stroke-linecap="round"/><path d="M40 48c6-10 24-9 26 3 1 11-12 18-22 11-6-4-7-10-4-14z" fill="#3F5BF0"/><circle cx="66" cy="36" r="4" fill="#7D91FF"/>',
        "estetica": '<ellipse cx="60" cy="64" rx="30" ry="36" fill="#FFFFFF" stroke="#C9D2FF" stroke-width="10"/><path d="M47 60h3M70 60h3" stroke="#3F5BF0" stroke-width="6" stroke-linecap="round"/><path d="M50 78q10 8 20 0" stroke="#3F5BF0" stroke-width="5" fill="none" stroke-linecap="round"/><path d="M96 14l4 10 10 4-10 4-4 10-4-10-10-4 10-4z" fill="#7D91FF"/><path d="M18 90l2.5 6 6 2.5-6 2.5-2.5 6-2.5-6-6-2.5 6-2.5z" fill="#7D91FF"/>',
        "oftalmologia": '<path d="M12 60C28 32 92 32 108 60 92 88 28 88 12 60z" fill="#FFFFFF" stroke="#C9D2FF" stroke-width="10" stroke-linejoin="round"/><circle cx="60" cy="60" r="17" fill="#3F5BF0"/><circle cx="60" cy="60" r="7" fill="#121833"/><circle cx="54" cy="53" r="4" fill="#FFFFFF"/>',
        "pediatria": '<path d="M22 16v82h84" fill="none" stroke="#C9D2FF" stroke-width="10" stroke-linecap="round" stroke-linejoin="round"/><path d="M38 84c20-4 34-17 42-32s12-22 22-28" fill="none" stroke="#7D91FF" stroke-width="9" stroke-linecap="round"/><circle cx="80" cy="52" r="12" fill="#FFFFFF" stroke="#3F5BF0" stroke-width="7"/>',
    },
    "patient": {
        "general": '<rect x="34" y="10" width="52" height="100" rx="12" fill="#FFFFFF" stroke="#C9D2FF" stroke-width="8"/><path d="M42 60h8l4-10 6 22 5-16 3 4h10" fill="none" stroke="#3F5BF0" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/><path d="M48 86h24" stroke="#7D91FF" stroke-width="6" stroke-linecap="round"/>',
        "dermatologia": '<rect x="34" y="10" width="52" height="100" rx="12" fill="#FFFFFF" stroke="#C9D2FF" stroke-width="8"/><rect x="42" y="26" width="36" height="36" rx="8" fill="#E9EDFE"/><path d="M52 44c3-5 12-4 12 2 0 5-6 8-10 5-3-2-3-5-2-7z" fill="#3F5BF0"/><path d="M48 80l8 8 16-16" stroke="#7D91FF" stroke-width="7" fill="none" stroke-linecap="round" stroke-linejoin="round"/>',
        "estetica": '<ellipse cx="60" cy="50" rx="30" ry="36" fill="#FFFFFF" stroke="#C9D2FF" stroke-width="10"/><path d="M60 86v20M44 108h32" stroke="#7D91FF" stroke-width="8" stroke-linecap="round"/><path d="M46 34q-8 12-2 26" stroke="#C9D2FF" stroke-width="5" fill="none" stroke-linecap="round"/><path d="M92 12l3 8 8 3-8 3-3 8-3-8-8-3 8-3z" fill="#7D91FF"/>',
        "oftalmologia": '<circle cx="36" cy="64" r="20" fill="#FFFFFF" stroke="#C9D2FF" stroke-width="10"/><circle cx="84" cy="64" r="20" fill="#FFFFFF" stroke="#C9D2FF" stroke-width="10"/><path d="M56 62q4-6 8 0" stroke="#7D91FF" stroke-width="7" fill="none" stroke-linecap="round"/><path d="M16 56l-8-14M104 56l8-14" stroke="#7D91FF" stroke-width="7" stroke-linecap="round"/><circle cx="36" cy="64" r="7" fill="#3F5BF0"/><circle cx="84" cy="64" r="7" fill="#3F5BF0"/>',
        "pediatria": '<rect x="34" y="10" width="52" height="100" rx="12" fill="#FFFFFF" stroke="#C9D2FF" stroke-width="8"/><path d="M45 70c8-2 13-8 17-16s7-11 13-13" fill="none" stroke="#3F5BF0" stroke-width="5" stroke-linecap="round"/><circle cx="75" cy="41" r="5" fill="#3F5BF0"/><path d="M48 88h24" stroke="#7D91FF" stroke-width="6" stroke-linecap="round"/>',
    },
}
ARCH_D0 = '<path d="M8 100 C8 40 30 14 60 14 C90 14 112 40 112 100"'
CHAIR_D0 = '<path d="M30 30 C30 14 46 8 58 12"'


def swap_badge(h, d0, inner, n=2):
    """Replace the whole 88px badge svg whose first path starts with d0 (n times)."""
    out, c = [], 0
    while True:
        i = h.find(d0)
        if i < 0:
            break
        a = h.rfind("<svg", 0, i)
        b = h.index("</svg>", i) + 6
        head = h[a:h.index(">", a) + 1]
        out.append(h[:a] + head + inner + "</svg>")
        h = h[b:]
        c += 1
    if c != n:
        raise SystemExit(f"badge {d0[:30]}: esperaba {n}, cambiados {c}")
    return "".join(out) + h


ICON_TOOTH = '<path d="M7 4c-2 0-3 2-3 4 0 3 1 5 2 8s1 5 2 5 1-3 2-5h4c1 2 1 5 2 5s1-2 2-5 2-5 2-8c0-2-1-4-3-4-2 0-3 1-5 1S9 4 7 4z"/>'

SPECS = {
    "dental": dict(
        scene=dict(
            patient=("Pablo S.", "Brackets · revisión 6", ["Alergia: látex", "Ortodoncia"]),
            dictado="«16 vestibular, cuatro milímetros, sangra. Encía inflamada en el 4.2. Cambio de arco…»",
            entendido=[("16 V", "bolsa 4 mm, sangra"), ("4.2", "encía inflamada"), ("Plan", "arco 0.016 NiTi")],
            informe=["Bolsa de 4 mm en 16 V con sangrado al sondaje.", "Gingivitis localizada en 4.2; refuerzo de higiene.", "Cambio de arco 0.016 NiTi. Revisión en 6 semanas."],
            presupuesto="3.200", fotos="3 fotos · por zona", widget="Periodontograma",
            agents=[("Llamadas", "Llamando a Hugo M.…", "Cita de mañana confirmada", "#7B5CF0", ICON_PHONE), ("Caso clínico", "Redactando el informe…", "Informe listo para firmar", "#3F5BF0", ICON_DOC), ("Cobros", "Cobrando 150 €…", "150 € cobrados · VeriFactu", "#2E8B57", ICON_CARD)],
        ),
        name="Clínica dental", short="Dental", adj="dental", acc="#0EA5A4", soft="#E6F7F7",
        kicker="COOK A ROBOT PARA CLÍNICAS DENTALES",
        card_p="Agenda, periodontograma, casos clínicos por voz y foto y un portal para cada paciente, conectados por agentes de IA.",
        card_metrics=[("3", "portales: clínica, casos y paciente"), ("32 s", "caso clínico dictado por voz"), ("7", "agentes de IA adicionales")],
        ws=("Clínica Dental Vera", "3 sedes · 14 boxes · agentes activos"),
        hub_p="Periodontograma dictado diente a diente, fotos intraorales clasificadas solas y el plan de ortodoncia en el portal del paciente.",
    ),
    "dermatologia": dict(
        scene=dict(
            patient=("Pablo S.", "Nevus atípico · espalda alta", ["Alergia: níquel", "Fototipo II"]),
            dictado="«Espalda alta, seis milímetros, bordes irregulares. Dermatoscopia con retículo atípico. Biopsia…»",
            entendido=[("Nevus", "6 mm, bordes irregulares"), ("Dermatoscopia", "retículo atípico"), ("Plan", "biopsia por punch")],
            informe=["Nevus de 6 mm en espalda alta, asimétrico.", "Dermatoscopia: retículo pigmentado atípico.", "Biopsia por punch. Control en 3 meses."],
            presupuesto="480", fotos="3 fotos · por zona", widget="Mapa corporal",
            agents=[("Llamadas", "Llamando a Hugo M.…", "Cita de mañana confirmada", "#7B5CF0", ICON_PHONE), ("Caso clínico", "Redactando el informe…", "Informe listo para firmar", "#3F5BF0", ICON_DOC), ("Cobros", "Cobrando 180 €…", "180 € cobrados · VeriFactu", "#2E8B57", ICON_CARD)],
        ),
        name="Clínica dermatológica", short="Dermatología", adj="dermatológica", acc="#E11D48", soft="#FFE4E6",
        kicker="COOK A ROBOT PARA CLÍNICAS DERMATOLÓGICAS",
        card_p="Mapa corporal, dermatoscopias clasificadas solas, casos clínicos por voz y un portal para cada paciente, conectados por agentes de IA.",
        card_metrics=[("1", "mapa corporal por paciente, al día"), ("32 s", "caso clínico dictado por voz"), ("7", "agentes de IA adicionales")],
        ws=("Dermatología Ríos", "2 sedes · 9 consultas · agentes activos"),
        hub_p="Cada lesión en su sitio del mapa corporal, dermatoscopias unidas al caso y el seguimiento de cada lunar en el portal del paciente.",
        doc="la dermatóloga", widget="Mapa corporal", tab="Mapa corp.", icon=ICON_BODY,
        feature=("Mapa corporal", "Cada lesión en su sitio, comparada con la revisión anterior."),
        kpi=("Lesiones en seguimiento", "2", "↓1"),
        stats=[("Lesiones mapeadas", "14"), ("En seguimiento", "2"), ("Nuevas", "0")],
        legend=("Lesión en seguimiento", "↓ 1 lesión menos que en junio"),
        dict=("Dictado lesión a lesión:", "«Espalda alta, 6 milímetros, bordes irregulares»"),
        widget_light=body_map(False), widget_dark=body_map(True), photo=derma_photo,
        labels={"Frontal": "Espalda", "Oclusal": "Dermatoscopia", "Lateral": "Brazo", "Foto frontal del caso": "Espalda alta", "Oclusal superior": "Dermatoscopia", "Lateral derecha": "Brazo derecho", "Foto frontal": "Espalda alta", "Oclusal inferior": "Dermatoscopia · detalle", "Lateral izquierda": "Brazo izquierdo", "Radiografía": "Dermatoscopia polarizada", "Antes del tratamiento": "Antes del tratamiento", "Después del tratamiento": "Después del tratamiento", "Antes": "Antes", "Después": "Después"},
        portrait="kid", cobrado="21.360 €",
        T=[
            ("Ortodoncia infantil", "Revisión de lunares"), ("Brackets · revisión 6", "Acné · sesión 3"), ("Sellados", "Láser vascular"),
            ("Apiñamiento anterior", "Nevus atípico en espalda alta"), ("Brackets 18 meses", "Dermatoscopia + extirpación"), ("Presupuesto 3.200 €", "Presupuesto 480 €"),
            ("Cuota ortodoncia · datáfono", "Sesión láser · datáfono"), ("150 €", "180 €", 2), ("Limpieza · link de pago", "Revisión lunares · link de pago"), ("60 €", "90 €", 2),
            ("Cuota ortodoncia", "Sesión láser"), ("Limpieza", "Revisión lunares"), ("Fase 2 · ortodoncia", "Fase 2 · láser"),
            ("Lo que firma el dentista en la clínica llega solo al portal del paciente. Sin volver a teclear nada.", "Lo que firma la dermatóloga en la clínica llega solo al portal del paciente. Sin volver a teclear nada."),
            ("El dentista habla y hace fotos. La IA prepara el informe y el presupuesto.", "La dermatóloga habla y hace fotos. La IA prepara el informe y el presupuesto."),
            ("Ficha, alertas médicas, fotos y radiografías en una sola vista.", "Ficha, alertas, fotos y dermatoscopias en una sola vista."),
            ("Ortodoncia infantil · revisión 6 de 18", "Dermatitis atópica · control 2 de 4"), ("Brackets", "Atópica"),
            ("Cambio de arco. Encía algo inflamada en el 4.2.", "Brote en flexuras. Corticoide tópico 5 días y emoliente."), ("6 fotos intraorales, clasificadas por zona.", "6 fotos clínicas, clasificadas por zona del cuerpo."),
            ("Colocación", "Primera visita"), ("Brackets superiores e inferiores.", "Diagnóstico y plan de cuidados de la piel."),
            ("El dentista habla y hace fotos durante la consulta. La IA ordena el expediente y prepara el caso. Nada sale sin su firma.", "La dermatóloga habla y hace fotos durante la consulta. La IA ordena el expediente y prepara el caso. Nada sale sin su firma."),
            ("Hoy · Gabinete 1", "Hoy · Consulta 1"), ("09:30 · Ortodoncia infantil", "09:30 · Revisión de lunares"), ("10:15 · Brackets", "10:15 · Acné · sesión 3"), ("12:00 · Sellados", "12:00 · Láser vascular"),
            ("Pablo S. · Brackets", "Pablo S. · Acné", 2),
            ("«…cambio de arco, ", "«…nevus en espalda alta, "), ("encía inflamada en el 4.2", "bordes irregulares, seis milímetros"), (", reforzar higiene…»", ", dermatoscopia y control…»"),
            ("Encía inflamada en el 4.2", "Bordes irregulares, 6 mm"), ("→ Periodontograma", "→ Mapa corporal"), ("Cambio de arco 0.016 NiTi", "Dermatoscopia + biopsia por punch"), ("Reforzar higiene en casa", "Fotoprotección diaria SPF 50"), ("Próxima revisión en 6 semanas", "Próxima revisión en 3 meses"),
            ("Revisión 6 de 18", "Revisión 2 de 4"),
            ("De fotos, radiografías y dictado salen el informe, el plan y el presupuesto.", "De fotos, dermatoscopias y dictado salen el informe, el plan y el presupuesto."),
            ("Prepara borradores. La decisión y la firma son del dentista.", "Prepara borradores. La decisión y la firma son de la dermatóloga."),
        ],
    ),
    "estetica": dict(
        scene=dict(
            patient=("Pablo S.", "Toxina · sesión 2 de 3", ["Sin alergias", "Consentimiento ✓"]),
            dictado="«Entrecejo, veinte unidades, cinco puntos. Frente, retoque de cuatro unidades. Revisión en quince días…»",
            entendido=[("Entrecejo", "20 U · 5 puntos"), ("Frente", "4 U · retoque"), ("Revisión", "en 15 días")],
            informe=["Entrecejo 20 U en 5 puntos; frente 4 U.", "Buen resultado frente a la sesión 1.", "Sin ejercicio intenso 24 h. Revisión en 15 días."],
            presupuesto="390", fotos="3 fotos · reposo y gesto", widget="Plan facial",
            agents=[("Llamadas", "Llamando a Hugo M.…", "Cita de mañana confirmada", "#7B5CF0", ICON_PHONE), ("Caso clínico", "Redactando el informe…", "Informe listo para firmar", "#3F5BF0", ICON_DOC), ("Cobros", "Cobrando 290 €…", "290 € cobrados · VeriFactu", "#2E8B57", ICON_CARD)],
        ),
        name="Clínica de medicina estética", short="Estética", adj="estética", acc="#A21CAF", soft="#FAE8FF",
        kicker="COOK A ROBOT PARA CLÍNICAS DE MEDICINA ESTÉTICA",
        card_p="Plan facial por zonas y unidades, fotos antes y después, presupuestos al momento y un portal para cada paciente, conectados por agentes de IA.",
        card_metrics=[("4", "zonas en un plan facial dictado"), ("32 s", "caso clínico dictado por voz"), ("7", "agentes de IA adicionales")],
        ws=("Estética Lumen", "1 sede · 6 cabinas · agentes activos"),
        hub_p="Plan facial zona a zona con sus unidades, fotos en reposo y gesto por ángulo, y el presupuesto aceptado desde el móvil.",
        doc="el médico", widget="Plan facial", tab="Plan facial", icon=ICON_SPARK,
        feature=("Plan facial", "Zonas y unidades de cada sesión, comparadas con la anterior."),
        kpi=("Unidades esta sesión", "48", "↓4"),
        stats=[("Unidades", "48"), ("Zonas", "4"), ("Revisión", "15 d")],
        legend=("Zona tratada hoy", "↓ 4 U menos que en la sesión 1"),
        dict=("Dictado zona a zona:", "«Entrecejo, veinte unidades, cinco puntos»"),
        widget_light=face_plan(False), widget_dark=face_plan(True), photo=face_svg,
        labels={"Frontal": "Frontal", "Oclusal": "Perfil derecho", "Lateral": "Perfil izquierdo", "Foto frontal del caso": "Frontal · reposo", "Oclusal superior": "Frontal · gesto", "Lateral derecha": "Perfil derecho", "Foto frontal": "Frontal · reposo", "Oclusal inferior": "Frontal · gesto", "Lateral izquierda": "Perfil izquierdo", "Radiografía": "Análisis facial", "Antes del tratamiento": "Antes del tratamiento", "Después del tratamiento": "Después del tratamiento", "Antes": "Antes", "Después": "Después"},
        portrait="adult", cobrado="24.780 €",
        T=[
            ("Ortodoncia infantil", "Toxina · entrecejo"), ("Brackets · revisión 6", "Relleno labios · revisión"), ("Sellados", "Peeling químico"),
            ("Apiñamiento anterior", "Arrugas dinámicas en tercio superior"), ("Brackets 18 meses", "Toxina en 3 zonas + revisión a 15 días"), ("Presupuesto 3.200 €", "Presupuesto 390 €"),
            ("Cuota ortodoncia · datáfono", "Sesión toxina · datáfono"), ("150 €", "290 €", 2), ("Limpieza · link de pago", "Bono 3 peelings · link de pago"), ("60 €", "540 €", 2),
            ("Cuota ortodoncia", "Sesión toxina"), ("Limpieza", "Bono 3 peelings"), ("Fase 2 · ortodoncia", "Fase 2 · relleno"),
            ("Lo que firma el dentista en la clínica llega solo al portal del paciente. Sin volver a teclear nada.", "Lo que firma el médico en la clínica llega solo al portal del paciente. Sin volver a teclear nada."),
            ("El dentista habla y hace fotos. La IA prepara el informe y el presupuesto.", "El médico habla y hace fotos. La IA prepara el informe y el presupuesto."),
            ("Ficha, alertas médicas, fotos y radiografías en una sola vista.", "Ficha, alertas, fotos y consentimientos en una sola vista."),
            ("Martina R. · 9 años", "Martina R. · 38 años"), ("Ortodoncia infantil · revisión 6 de 18", "Toxina botulínica · sesión 2 de 3"), ("Brackets", "Toxina"),
            ("Cambio de arco. Encía algo inflamada en el 4.2.", "Buen resultado en entrecejo. Retoque de 4 U en frente."), ("6 fotos intraorales, clasificadas por zona.", "6 fotos faciales, en reposo y gesto, por ángulo."),
            ("Colocación", "Primera sesión"), ("Brackets superiores e inferiores.", "Entrecejo, frente y patas de gallo. 48 U."),
            ("El dentista habla y hace fotos durante la consulta. La IA ordena el expediente y prepara el caso. Nada sale sin su firma.", "El médico habla y hace fotos durante la consulta. La IA ordena el expediente y prepara el caso. Nada sale sin su firma."),
            ("Hoy · Gabinete 1", "Hoy · Cabina 1"), ("09:30 · Ortodoncia infantil", "09:30 · Toxina · entrecejo"), ("10:15 · Brackets", "10:15 · Relleno labios"), ("12:00 · Sellados", "12:00 · Peeling químico"),
            ("Pablo S. · Brackets", "Pablo S. · Relleno labios", 2),
            ("«…cambio de arco, ", "«…retoque en frente, "), ("encía inflamada en el 4.2", "cuatro unidades en dos puntos"), (", reforzar higiene…»", ", revisión en quince días…»"),
            ("Encía inflamada en el 4.2", "Retoque en frente, 4 U"), ("→ Periodontograma", "→ Plan facial"), ("Cambio de arco 0.016 NiTi", "Toxina 4 U en 2 puntos"), ("Reforzar higiene en casa", "Sin ejercicio intenso 24 h"), ("Próxima revisión en 6 semanas", "Próxima revisión en 15 días"),
            ("Revisión 6 de 18", "Sesión 2 de 3"),
            ("De fotos, radiografías y dictado salen el informe, el plan y el presupuesto.", "De fotos, análisis facial y dictado salen el informe, el plan y el presupuesto."),
            ("Prepara borradores. La decisión y la firma son del dentista.", "Prepara borradores. La decisión y la firma son del médico."),
        ],
    ),
    "general": dict(
        scene=dict(
            patient=("Pablo S.", "Chequeo anual", ["Alergia: penicilina", "HTA"]),
            dictado="«Tensión ciento veintiocho ochenta y dos, frecuencia setenta y dos, auscultación limpia. Analítica y electro…»",
            entendido=[("TA", "128/82 · en rango"), ("Auscultación", "limpia"), ("Plan", "analítica + ECG")],
            informe=["TA 128/82, FC 72, auscultación limpia.", "LDL 138 mg/dl; se repite con perfil lipídico.", "ECG de control. Revisión en 3 meses."],
            presupuesto="210", fotos="3 pruebas · del caso", widget="Constantes",
            agents=[("Llamadas", "Llamando a Hugo M.…", "Cita de mañana confirmada", "#7B5CF0", ICON_PHONE), ("Caso clínico", "Redactando el informe…", "Informe listo para firmar", "#3F5BF0", ICON_DOC), ("Cobros", "Cobrando 95 €…", "95 € cobrados · VeriFactu", "#2E8B57", ICON_CARD)],
        ),
        name="Clínica de medicina general", short="Medicina general", adj="general", acc="#16A34A", soft="#DCFCE7",
        kicker="COOK A ROBOT PARA CLÍNICAS DE MEDICINA GENERAL",
        card_p="Constantes y analíticas en la ficha, casos clínicos por voz, pruebas unidas al caso y un portal para cada paciente, conectados por agentes de IA.",
        card_metrics=[("4", "constantes comparadas con la visita anterior"), ("32 s", "caso clínico dictado por voz"), ("7", "agentes de IA adicionales")],
        ws=("Policlínica Arce", "1 sede · 7 consultas · agentes activos"),
        hub_p="Constantes dictadas en la consulta, ECG y analíticas unidas al caso y el seguimiento de la tensión explicado en el portal del paciente.",
        doc="la doctora", widget="Constantes", tab="Constantes", icon=ICON_PULSE,
        feature=("Constantes y pruebas", "TA, FC, glucosa y analítica, comparadas con la visita anterior."),
        kpi=("Tensión arterial", "128/82", "↓14"),
        stats=[("TA", "128/82"), ("LDL", "138"), ("Glucosa", "98")],
        legend=("Constante fuera de rango", "↓ 14 mmHg menos que en junio"),
        dict=("Dictado constante a constante:", "«Tensión ciento veintiocho ochenta y dos, frecuencia setenta y dos»"),
        widget_light=vitals(False), widget_dark=vitals(True), photo=general_svg,
        labels={"Frontal": "ECG", "Oclusal": "Analítica", "Lateral": "Rx tórax", "Foto frontal del caso": "ECG 12 derivaciones", "Oclusal superior": "Analítica completa", "Lateral derecha": "Rx tórax PA", "Foto frontal": "ECG", "Oclusal inferior": "Analítica · lípidos", "Lateral izquierda": "Rx tórax lateral", "Radiografía": "Espirometría", "Antes del tratamiento": "Tensión en junio", "Después del tratamiento": "Tensión hoy", "Antes": "Tensión en junio", "Después": "Tensión hoy"},
        portrait="adult", cobrado="19.640 €",
        T=[
            ("Ortodoncia infantil", "Control de hipertensión"), ("Brackets · revisión 6", "Chequeo anual"), ("Sellados", "Vacunación"),
            ("Apiñamiento anterior", "Hipertensión de reciente diagnóstico"), ("Brackets 18 meses", "Analítica + ECG + control a 3 meses"), ("Presupuesto 3.200 €", "Presupuesto 210 €"),
            ("Cuota ortodoncia · datáfono", "Chequeo anual · datáfono"), ("150 €", "95 €", 2), ("Limpieza · link de pago", "Analítica · link de pago"), ("60 €", "45 €", 2),
            ("Cuota ortodoncia", "Chequeo anual"), ("Limpieza", "Analítica"), ("Fase 2 · ortodoncia", "Fase 2 · seguimiento"),
            ("Lo que firma el dentista en la clínica llega solo al portal del paciente. Sin volver a teclear nada.", "Lo que firma la doctora en la clínica llega solo al portal del paciente. Sin volver a teclear nada."),
            ("El dentista habla y hace fotos. La IA prepara el informe y el presupuesto.", "La doctora habla y adjunta las pruebas. La IA prepara el informe y el plan."),
            ("Ficha, alertas médicas, fotos y radiografías en una sola vista.", "Ficha, alertas, constantes y analíticas en una sola vista."),
            ("Martina R. · 9 años", "Martina R. · 62 años"), ("Ortodoncia infantil · revisión 6 de 18", "Hipertensión · control 3 de 4"), ("Brackets", "HTA"),
            ("Cambio de arco. Encía algo inflamada en el 4.2.", "TA 128/82. Buen control con la nueva pauta."), ("Fotos", "Pruebas"), ("6 fotos intraorales, clasificadas por zona.", "ECG y analítica completa. LDL algo alto."),
            ("Colocación", "Primera visita"), ("Brackets superiores e inferiores.", "Diagnóstico de hipertensión. Pauta y plan de seguimiento."),
            ("El dentista habla y hace fotos durante la consulta. La IA ordena el expediente y prepara el caso. Nada sale sin su firma.", "La doctora habla y adjunta las pruebas durante la consulta. La IA ordena el expediente y prepara el caso. Nada sale sin su firma."),
            ("Hoy · Gabinete 1", "Hoy · Consulta 1"), ("09:30 · Ortodoncia infantil", "09:30 · Control de hipertensión"), ("10:15 · Brackets", "10:15 · Chequeo anual"), ("12:00 · Sellados", "12:00 · Vacunación"),
            ("Pablo S. · Brackets", "Pablo S. · Chequeo anual", 2),
            ("«…cambio de arco, ", "«…tensión ciento veintiocho ochenta y dos, "), ("encía inflamada en el 4.2", "auscultación limpia, glucosa noventa y ocho"), (", reforzar higiene…»", ", control en tres meses…»"),
            ("6 fotos · 1 dictado", "4 pruebas · 1 dictado"), ("Fotos clasificadas por zona", "Pruebas unidas al caso"), ("3 · Fotos", "3 · Pruebas"),
            ("CASO CLÍNICO · FOTOS", "CASO CLÍNICO · PRUEBAS"), (" Clasificadas por zona y unidas al caso", " Clasificadas por tipo y unidas al caso"),
            ("Encía inflamada en el 4.2", "TA 128/82 · FC 72"), ("→ Periodontograma", "→ Constantes"), ("Cambio de arco 0.016 NiTi", "Analítica completa + ECG"), ("Reforzar higiene en casa", "Caminar 30 minutos al día"), ("Próxima revisión en 6 semanas", "Próxima revisión en 3 meses"),
            ("Revisión 6 de 18", "Control 3 de 4"),
            ("De fotos, radiografías y dictado salen el informe, el plan y el presupuesto.", "De constantes, pruebas y dictado salen el informe, el plan y el presupuesto."),
            ("Prepara borradores. La decisión y la firma son del dentista.", "Prepara borradores. La decisión y la firma son de la doctora."),
        ],
    ),
    "oftalmologia": dict(
        scene=dict(
            patient=("Pablo S.", "Cataratas · preoperatorio", ["Sin alergias", "Miopía −3,25"]),
            dictado="«Ojo derecho, menos tres veinticinco, cilindro menos cero setenta y cinco a ciento ochenta. Presión catorce…»",
            entendido=[("OD", "−3,25 −0,75 × 180"), ("PIO", "14 / 15 mmHg"), ("Plan", "OCT + preoperatorio")],
            informe=["OD −3,25 −0,75 × 180 · OS −2,75 −0,50 × 175.", "PIO 14 / 15 mmHg. OCT macular normal.", "Preoperatorio de cataratas OD. Biometría."],
            presupuesto="720", fotos="3 pruebas · por ojo", widget="Refracción",
            agents=[("Llamadas", "Llamando a Hugo M.…", "Cita de mañana confirmada", "#7B5CF0", ICON_PHONE), ("Caso clínico", "Redactando el informe…", "Informe listo para firmar", "#3F5BF0", ICON_DOC), ("Cobros", "Cobrando 120 €…", "120 € cobrados · VeriFactu", "#2E8B57", ICON_CARD)],
        ),
        name="Clínica oftalmológica", short="Oftalmología", adj="oftalmológica", acc="#2563EB", soft="#DBEAFE",
        kicker="COOK A ROBOT PARA CLÍNICAS OFTALMOLÓGICAS",
        card_p="Refracción, OCT y fondo de ojo en la ficha, casos clínicos por voz y un portal para cada paciente, conectados por agentes de IA.",
        card_metrics=[("OD / OS", "refracción comparada con la anterior"), ("32 s", "caso clínico dictado por voz"), ("7", "agentes de IA adicionales")],
        ws=("Oftalmología Ocular", "2 sedes · 8 consultas · agentes activos"),
        hub_p="Refracción dictada ojo a ojo, OCT y retinografías unidas al caso y el control de miopía explicado en el portal del paciente.",
        doc="la oftalmóloga", widget="Refracción", tab="Refracción", icon=ICON_EYE,
        feature=("Refracción y pruebas", "OD y OS, OCT y fondo de ojo, comparados con la revisión anterior."),
        kpi=("Progresión OD", "−0,50 D", "frenada"),
        stats=[("PIO", "14 mmHg"), ("Progresión OD", "−0,50 D"), ("AV corregida", "1,0")],
        legend=("Progresión > 0,5 D en un año", "↓ 0,25 D menos que el ritmo de junio"),
        dict=("Dictado ojo a ojo:", "«Ojo derecho, menos tres veinticinco, cilindro menos cero setenta y cinco a ciento ochenta»"),
        widget_light=refraction(False), widget_dark=refraction(True), photo=eye_svg,
        labels={"Frontal": "Ojo derecho", "Oclusal": "Retinografía OD", "Lateral": "Ojo izquierdo", "Foto frontal del caso": "Ojo derecho", "Oclusal superior": "Retinografía OD", "Lateral derecha": "OCT mácula OD", "Foto frontal": "Ojo derecho", "Oclusal inferior": "OCT mácula OD", "Lateral izquierda": "Ojo izquierdo", "Radiografía": "Topografía corneal", "Antes del tratamiento": "Antes del tratamiento", "Después del tratamiento": "Después del tratamiento", "Antes": "Antes", "Después": "Después"},
        portrait="kid", cobrado="32.150 €",
        T=[
            ("Ortodoncia infantil", "Control de miopía"), ("Brackets · revisión 6", "Cataratas · preoperatorio"), ("Sellados", "Fondo de ojo"),
            ("Apiñamiento anterior", "Miopía progresiva OD −3,25"), ("Brackets 18 meses", "Lentes orto-k + control a 6 meses"), ("Presupuesto 3.200 €", "Presupuesto 720 €"),
            ("Cuota ortodoncia · datáfono", "Consulta + OCT · datáfono"), ("150 €", "120 €", 2), ("Limpieza · link de pago", "Lentes orto-k · link de pago"), ("60 €", "690 €", 2),
            ("Cuota ortodoncia", "Consulta + OCT"), ("Limpieza", "Lentes orto-k"), ("Fase 2 · ortodoncia", "Fase 2 · cirugía"),
            ("Lo que firma el dentista en la clínica llega solo al portal del paciente. Sin volver a teclear nada.", "Lo que firma la oftalmóloga en la clínica llega solo al portal del paciente. Sin volver a teclear nada."),
            ("El dentista habla y hace fotos. La IA prepara el informe y el presupuesto.", "La oftalmóloga habla y adjunta las pruebas. La IA prepara el informe y el presupuesto."),
            ("Ficha, alertas médicas, fotos y radiografías en una sola vista.", "Ficha, alertas, OCT y retinografías en una sola vista."),
            ("Ortodoncia infantil · revisión 6 de 18", "Control de miopía · revisión 3 de 6"), ("Brackets", "Orto-k"),
            ("Cambio de arco. Encía algo inflamada en el 4.2.", "OD −3,25 · OS −2,75. Progresión frenada desde junio."), ("Fotos", "Pruebas"), ("6 fotos intraorales, clasificadas por zona.", "OCT macular y retinografía de ambos ojos."),
            ("Colocación", "Adaptación"), ("Brackets superiores e inferiores.", "Lentes orto-k. Primera noche sin incidencias."),
            ("El dentista habla y hace fotos durante la consulta. La IA ordena el expediente y prepara el caso. Nada sale sin su firma.", "La oftalmóloga habla y adjunta las pruebas durante la consulta. La IA ordena el expediente y prepara el caso. Nada sale sin su firma."),
            ("Hoy · Gabinete 1", "Hoy · Consulta 1"), ("09:30 · Ortodoncia infantil", "09:30 · Control de miopía"), ("10:15 · Brackets", "10:15 · Cataratas"), ("12:00 · Sellados", "12:00 · Fondo de ojo"),
            ("Pablo S. · Brackets", "Pablo S. · Cataratas", 2),
            ("«…cambio de arco, ", "«…ojo derecho menos tres veinticinco, "), ("encía inflamada en el 4.2", "cilindro menos cero setenta y cinco a ciento ochenta"), (", reforzar higiene…»", ", agudeza uno…»"),
            ("6 fotos · 1 dictado", "4 pruebas · 1 dictado"), ("Fotos clasificadas por zona", "Pruebas clasificadas por ojo"), ("3 · Fotos", "3 · Pruebas"),
            ("CASO CLÍNICO · FOTOS", "CASO CLÍNICO · PRUEBAS"), (" Clasificadas por zona y unidas al caso", " Clasificadas por ojo y unidas al caso"),
            ("Encía inflamada en el 4.2", "OD −3,25 −0,75 × 180"), ("→ Periodontograma", "→ Refracción"), ("Cambio de arco 0.016 NiTi", "Renovar lentes orto-k OD"), ("Reforzar higiene en casa", "Dos horas al aire libre al día"), ("Próxima revisión en 6 semanas", "Próxima revisión en 6 meses"),
            ("Revisión 6 de 18", "Revisión 3 de 6"),
            ("De fotos, radiografías y dictado salen el informe, el plan y el presupuesto.", "De OCT, retinografías y dictado salen el informe, el plan y el presupuesto."),
            ("Prepara borradores. La decisión y la firma son del dentista.", "Prepara borradores. La decisión y la firma son de la oftalmóloga."),
        ],
    ),
    "pediatria": dict(
        scene=dict(
            patient=("Pablo S.", "Revisión de los 3 años", ["Sin alergias", "3 años"]),
            dictado="«Peso catorce kilos doscientos, talla noventa y seis. Otoscopia normal. Tocan triple vírica y varicela…»",
            entendido=[("Crecimiento", "en su percentil"), ("Otoscopia", "normal"), ("Plan", "2 vacunas hoy")],
            informe=["Peso 14,2 kg (P48) y talla 96 cm (P50).", "Otoscopia y auscultación normales.", "Triple vírica y varicela, 2.ª dosis. Revisión a los 4 años."],
            presupuesto="170", fotos="3 pruebas · del caso", widget="Curvas de crecimiento",
            agents=[("Llamadas", "Llamando a la madre de Hugo…", "Vacuna de mañana confirmada", "#7B5CF0", ICON_PHONE), ("Caso clínico", "Redactando el informe…", "Informe listo para firmar", "#3F5BF0", ICON_DOC), ("Cobros", "Cobrando 70 €…", "70 € cobrados · VeriFactu", "#2E8B57", ICON_CARD)],
        ),
        name="Clínica pediátrica", short="Pediatría", adj="pediátrica", acc="#EA580C", soft="#FFEDD5",
        kicker="COOK A ROBOT PARA CLÍNICAS PEDIÁTRICAS",
        card_p="Curvas de crecimiento y calendario vacunal en la ficha, casos clínicos por voz y un portal para cada familia, conectados por agentes de IA.",
        card_metrics=[("P3–P97", "percentil calculado al dictar la medida"), ("32 s", "caso clínico dictado por voz"), ("7", "agentes de IA adicionales")],
        ws=("Pediatría Olmo", "1 sede · 5 consultas · agentes activos"),
        hub_p="Peso y talla dictados y colocados en su percentil, el calendario vacunal al día y el crecimiento de cada niño explicado en el portal de la familia.",
        doc="la pediatra", widget="Curvas de crecimiento", tab="Crecimiento", icon=ICON_GROW,
        feature=("Curvas de crecimiento", "Peso, talla y perímetro cefálico en su percentil, y las vacunas que tocan."),
        kpi=("Talla", "96 cm", "P50"),
        stats=[("Peso", "P48"), ("Vacunas que tocan", "2"), ("Talla", "P50")],
        legend=("Vacuna que toca en esta revisión", "↑ 9 cm desde la revisión de los 2 años"),
        dict=("Dictado medida a medida:", "«Peso catorce kilos doscientos, talla noventa y seis»"),
        widget_light=growth(False), widget_dark=growth(True), photo=pedia_svg,
        labels={"Frontal": "Curva de crecimiento", "Oclusal": "Otoscopia", "Lateral": "Garganta", "Foto frontal del caso": "Curva de talla", "Oclusal superior": "Otoscopia", "Lateral derecha": "Garganta", "Foto frontal": "Curva de crecimiento", "Oclusal inferior": "Calendario vacunal", "Lateral izquierda": "Piel · exantema", "Radiografía": "Edad ósea", "Antes del tratamiento": "Curva a los 2 años", "Después del tratamiento": "Curva hoy", "Antes": "Curva a los 2 años", "Después": "Curva hoy"},
        portrait="kid", cobrado="16.870 €", strict=True,
        # en pediatría el portal lo usa la familia, no el paciente: la barra de progreso cuenta revisiones del niño sano
        raw=[('<div style="width: 33%; height: 10px; border-radius: 5px; background: #3F5BF0"></div>', '<div style="width: 75%; height: 10px; border-radius: 5px; background: #3F5BF0"></div>')],
        T=[
            ("Un portal para la clínica, casos clínicos que se hacen solos con voz y foto, y un portal para cada paciente. Conectados y trabajando con agentes de IA.", "Un portal para la clínica, casos clínicos que se hacen solos con voz y foto, y un portal para cada familia. Conectados y trabajando con agentes de IA."),
            ("150 €", "70 €"), ("60 €", "55 €"),
            ("Cuota ortodoncia", "Revisión 3 años"), ("Limpieza", "Vacuna varicela"), ("Fase 2 · ortodoncia", "Plan de salud infantil"),
            ("Lo que firma el dentista en la clínica llega solo al portal del paciente. Sin volver a teclear nada.", "Lo que firma la pediatra en la clínica llega solo al portal de la familia. Sin volver a teclear nada."),
            ("El dentista habla y hace fotos. La IA prepara el informe y el presupuesto.", "La pediatra habla y adjunta las pruebas. La IA prepara el informe y el plan."),
            ("Portal del paciente", "Portal de la familia", 3), ("03 · PACIENTE", "03 · FAMILIA", 2),
            ("Citas, su estudio, presupuesto, pagos y mensajes, desde el móvil.", "Citas, vacunas, curvas de crecimiento, pagos y mensajes, desde el móvil."),
            ("Ficha, alertas médicas, fotos y radiografías en una sola vista.", "Ficha, alergias, curvas de crecimiento y vacunas en una sola vista."),
            ("Ortodoncia infantil · revisión 6 de 18", "Asma infantil · control 2 de 4"), ("Brackets", "Asma"),
            ("Cambio de arco. Encía algo inflamada en el 4.2.", "Sin crisis desde septiembre. Mantiene el inhalador."), ("Fotos", "Pruebas"), ("6 fotos intraorales, clasificadas por zona.", "Espirometría y pruebas de alergia. Ácaros, positivo."),
            ("Colocación", "Primera visita"), ("Brackets superiores e inferiores.", "Diagnóstico de asma. Pauta y plan para casa y el colegio."),
            ("El dentista habla y hace fotos durante la consulta. La IA ordena el expediente y prepara el caso. Nada sale sin su firma.", "La pediatra habla y adjunta las pruebas durante la consulta. La IA ordena el expediente y prepara el caso. Nada sale sin su firma."),
            ("Hoy · Gabinete 1", "Hoy · Consulta 1"), ("09:30 · Ortodoncia infantil", "09:30 · Control de asma"), ("10:15 · Brackets", "10:15 · Revisión 3 años"), ("12:00 · Sellados", "12:00 · Vacunación"),
            ("Pablo S. · Brackets", "Pablo S. · Revisión 3 años", 2),
            ("«…cambio de arco, ", "«…peso catorce kilos doscientos, "), ("encía inflamada en el 4.2", "talla noventa y seis centímetros"), (", reforzar higiene…»", ", otoscopia normal…»"),
            ("6 fotos · 1 dictado", "6 pruebas · 1 dictado"), ("Fotos clasificadas por zona", "Pruebas unidas al caso"), ("3 · Fotos", "3 · Pruebas"),
            ("CASO CLÍNICO · FOTOS", "CASO CLÍNICO · PRUEBAS"), (" Clasificadas por zona y unidas al caso", " Clasificadas por tipo y unidas al caso"),
            ("Encía inflamada en el 4.2", "Peso 14,2 kg · talla 96 cm"), ("→ Periodontograma", "→ Crecimiento"), ("Cambio de arco 0.016 NiTi", "Triple vírica y varicela, 2.ª dosis"), ("Reforzar higiene en casa", "Menos de una hora de pantallas al día"), ("Próxima revisión en 6 semanas", "Próxima revisión a los 4 años"),
            ("La clínica en su bolsillo. Un paciente que entiende su tratamiento lo acepta antes y vuelve.", "La clínica en el bolsillo de la familia. Unos padres que ven cómo crece su hijo no se saltan una revisión."),
            ("Entiende su caso", "Sigue cómo crece"), ("Su estudio con fotos, un vídeo de la doctora y las fases.", "Sus curvas de crecimiento, sus vacunas y un vídeo de la pediatra."),
            ("Hola, Pablo", "Hola, Laura"), ("Tu tratamiento", "Pablo · 3 años"), ("Antes", "A los 2 años"), ("Objetivo", "Hoy"),
            ("Revisión 6 de 18", "Revisión 9 de 12"),
            ("De fotos, radiografías y dictado salen el informe, el plan y el presupuesto.", "De medidas, pruebas y dictado salen el informe, el plan y las vacunas que tocan."),
            ("Llama para confirmar citas, recordar revisiones y llenar los huecos con la lista de espera.", "Llama para confirmar citas, recordar vacunas y revisiones, y llenar los huecos con la lista de espera."),
            ("Prepara borradores. La decisión y la firma son del dentista.", "Prepara borradores. La decisión y la firma son de la pediatra."),
        ],
    ),
}


# ----------------------------------------------------------------------------- hero claro
def hero_claro(h):
    """El hero pasa del azul marino al fondo claro de la web: la app oscura queda recortada."""
    h = raw(h, '<section style="background: #121833; position: relative; overflow: hidden">', '<section style="background: #F7F8FC; position: relative; overflow: hidden; border-bottom: 1px solid #E6E7EE">')
    h = raw(h, '<circle cx="450" cy="450" r="440" fill="#18204A"/><circle cx="450" cy="450" r="290" fill="#1E2A6B"/><circle cx="450" cy="450" r="160" fill="#3F5BF0" opacity=".55"/><circle cx="400" cy="390" r="52" fill="#B8C0FF" opacity=".7"/>',
            '<circle cx="450" cy="450" r="440" fill="#EEF0FA"/><circle cx="450" cy="450" r="290" fill="#E3E7FB"/><circle cx="450" cy="450" r="160" fill="#C9D2FF" opacity=".8"/><circle cx="400" cy="390" r="52" fill="#3F5BF0" opacity=".35"/>')
    h = raw(h, 'color: #FFFFFF; background: #1E2650; padding: 9px 16px; border-radius: 99px">', 'color: #FFFFFF; background: #121833; padding: 9px 16px; border-radius: 99px">')
    h = raw(h, 'letter-spacing: -2.5px; color: #FFFFFF">', 'letter-spacing: -2.5px; color: #121833">')
    h = raw(h, 'line-height: 1.6; color: #C3C7DA; max-width: 560px">', 'line-height: 1.6; color: #545B78; max-width: 560px">')
    h = raw(h, 'style="background: #1E2650; color: #FFFFFF; text-decoration: none', 'style="background: #FFFFFF; color: #121833; box-shadow: inset 0 0 0 1px #D9DCEA; text-decoration: none')
    h = raw(h, 'box-shadow: 0 40px 100px rgba(10,14,40,.55)', 'box-shadow: 0 40px 90px rgba(18,24,51,.28)')  # el mock del hero
    return h


# ----------------------------------------------------------------------------- app clara
DARK2LIGHT = [
    ("#141A33", "#FFFFFF"), ("#1B2450", "#F7F8FC"), ("#232B52", "#EEF0FA"), ("#262D4A", "#E6E7EE"),
    ("#2A3570", "#E6E7EE"), ("#2B3566", "#E6E7EE"), ("#3A4685", "#C9D2FF"), ("#C3C7DA", "#545B78"), ("#7D91FF", "#3F5BF0"),
]


def _light(t):
    for a, b in DARK2LIGHT:
        t = t.replace(a, b)
    t = t.replace("color: #FFFFFF", "color: #121833")
    # lo que va sobre un fondo de color (chips, avatares) sigue en blanco
    t = re.sub(r"background: #(?!FFFFFF|F7F8FC|EEF0FA|E6E7EE)([0-9A-Fa-f]{6}); color: #121833", r"background: #\1; color: #FFFFFF", t)
    t = t.replace("background: #FFFFFF; border-radius: 14px", "background: #FFFFFF; border: 1px solid #E6E7EE; border-radius: 14px")
    t = t.replace("background: #FFFFFF; border-radius: 12px", "background: #FFFFFF; border: 1px solid #E6E7EE; border-radius: 12px")
    t = t.replace("border-radius: 99px; background: #FFFFFF", "border-radius: 99px; background: #FFFFFF; box-shadow: inset 0 0 0 1px #E6E7EE")
    return t


def app_clara(h):
    """La app del hero en tema claro: todo menos el rail (que sigue oscuro) y el script de pestañas."""
    sec_end = h.index("</section>")
    fs = h.rfind("<div", 0, h.index("border-radius: 26px; overflow: hidden; background: #1B2450; border: 1px solid #2B3566"))
    r0 = h.rfind("<div", 0, h.index('class="cl-rail"'))
    r1 = h.index("</button></div>", h.rfind('class="cl-rail"', 0, sec_end)) + len("</button></div>")
    h = h[:fs] + _light(h[fs:r0]) + h[r0:r1] + _light(h[r1:sec_end]) + h[sec_end:]
    h = raw(h, "p.style.color=k===n?'#FFFFFF':'#8F96B8'", "p.style.color=k===n?'#121833':'#8F96B8'")
    return h



# ----------------------------------------------------------------------------- escena «consulta en directo»
PERIO = io.open(os.path.join(HERE, "perio.html"), encoding="utf-8").read()
FOTOS = io.open(os.path.join(HERE, "fotos.html"), encoding="utf-8").read().split("\n")
TIMES = [0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4, 4.5, 5, 5.5, 6, 7, 8, 8.5, 9, 10, 11]
LOOP = 14.0


def tcls(t):
    return "t" + str(t).replace(".", "")


def ico(paths, color="#FFFFFF", size=14):
    return f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths}</svg>'


def scene_css():
    out = []
    for t in TIMES:
        a = round(t / LOOP * 100, 2)
        k = tcls(t)
        out.append(f'@keyframes sck{k}{{0%,{a}%{{opacity:0;transform:translateY(10px)}}{a + 4}%{{opacity:1;transform:none}}93%{{opacity:1;transform:none}}100%{{opacity:0}}}}')
        out.append(f'.lv .k.{k}{{animation:sck{k} {LOOP}s cubic-bezier(.2,.7,.2,1) infinite}}')
        out.append(f'@keyframes ska{k}{{0%,{a}%{{opacity:1}}{a + 2}%{{opacity:0}}100%{{opacity:0}}}}')
        out.append(f'.lv .sa.{k}{{animation:ska{k} {LOOP}s linear infinite}}')
        out.append(f'@keyframes skb{k}{{0%,{a}%{{opacity:0}}{a + 3}%{{opacity:1}}93%{{opacity:1}}100%{{opacity:0}}}}')
        out.append(f'.lv .sb.{k}{{animation:skb{k} {LOOP}s linear infinite}}')
    return "\n".join(out)


def swap(a, b, t, style=""):
    """Un texto que cambia en el segundo t: a desaparece, b aparece en su sitio.

    Los dos ocupan la misma celda de una rejilla, así el hueco mide lo que el más largo y el
    que aparece nunca pisa lo que tiene debajo (antes b iba en absoluto y, si ocupaba una línea
    más que a, se montaba sobre el agente siguiente).
    """
    return (f'<span style="display: grid; justify-items: start; {style}"><span class="sa {tcls(t)}" style="grid-area: 1 / 1; min-width: 0">{a}</span>'
            f'<span class="sb {tcls(t)}" style="grid-area: 1 / 1; min-width: 0; opacity: 0">{b}</span></span>')


def scene_main(sp, slug):
    """La consulta en directo, de arriba abajo: paciente → dictado y lo que la IA entiende →
    el widget de la especialidad a todo el ancho → pruebas, presupuesto e informe.

    El widget va en su propia fila: en media columna (unos 180 px) las tablas de constantes y
    de refracción no cabían y las cifras se montaban unas sobre otras. Las filas de dos
    columnas son flex con salto de línea (`.sc-row` / `.sc-col`), así en móvil se apilan solas.
    """
    sc = sp["scene"]
    name, psub, tags = sc["patient"]
    tags_html = "".join(f'<span style="font-size: 9.5px; font-weight: 700; padding: 3px 6px; border-radius: 6px; background: #EEF0FA; color: #3F5BF0; white-space: nowrap">{t}</span>' for t in tags)
    wave = "".join(f'<i style="--d: {i * 0.07:.2f}s; --h: {h}px"></i>' for i, h in enumerate([8, 14, 20, 12, 22, 16, 9, 18, 24, 13, 19, 10, 15, 21, 11, 17, 9, 14]))
    fotos = "".join(f'<div class="k {tcls(t)}" style="flex: 1; min-width: 0; aspect-ratio: 1; border-radius: 10px; overflow: hidden; border: 1px solid #E6E7EE">{f.replace(chr(10), "")}</div>' for f, t in zip(FOTOS, [2, 2.5, 3]))
    ent = "".join(f'<div class="k {tcls(t)}" style="display: flex; align-items: flex-start; gap: 7px; padding: 6px 8px; border-radius: 9px; background: #EEF0FA"><span style="width: 16px; height: 16px; flex: none; border-radius: 8px; background: #3F5BF0; display: flex; align-items: center; justify-content: center">{ico(ICON_CHECK, size=10)}</span><p style="margin: 0; min-width: 0; font-size: 11px; line-height: 1.45; color: #121833"><b>{a}</b> · {b}</p></div>' for (a, b), t in zip(sc["entendido"], [3.5, 4.5, 5.5]))
    lines = "".join(f'<p class="k {tcls(t)}" style="margin: 0; font-size: 11px; line-height: 1.45; color: #545B78">{l}</p>' for l, t in zip(sc["informe"], [6, 7, 8]))
    widget = _light(PERIO).replace("#EEF0FA", "#FFFFFF") if slug == "dental" else sp["widget_light"]
    wtitle = sc.get("wtitle") or f'{sc["widget"].upper()} · {name.upper()}'
    btn_a = f'<span style="display: flex; align-items: center; justify-content: center; gap: 6px; padding: 8px 10px; border-radius: 9px; background: #3F5BF0; color: #FFFFFF; font-size: 11px; font-weight: 700; white-space: nowrap">Enviar al portal {ico(ICON_ARROW, size=12)}</span>'
    btn_b = f'<span style="display: flex; align-items: center; justify-content: center; gap: 6px; padding: 8px 10px; border-radius: 9px; background: #2E8B57; color: #FFFFFF; font-size: 11px; font-weight: 700; white-space: nowrap">{ico(ICON_CHECK, size=12)} Enviado · lo ha visto</span>'
    card = "background: #FFFFFF; border: 1px solid #E6E7EE; border-radius: 14px; padding: 12px; display: flex; flex-direction: column; gap: 9px"
    label = "margin: 0; min-width: 0; font-size: 10px; font-weight: 700; letter-spacing: 1.2px; line-height: 1.35; color: #3F5BF0"
    head = "display: flex; align-items: center; gap: 8px; min-width: 0"

    def badge(icon, bg):
        return f'<span style="width: 22px; height: 22px; flex: none; border-radius: 7px; background: {bg}; display: flex; align-items: center; justify-content: center">{ico(icon, size=12)}</span>'

    dictado = f'style="margin: 0; grid-area: 1 / 1; font-size: 11.5px; line-height: 1.5; color: #121833"'
    return (
        '<div class="lv" style="display: flex; flex-direction: column; gap: 10px; flex: 1; min-width: 0">'
        # cabecera
        '<div style="display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap">'
        '<p style="margin: 0; font-size: 17px; font-weight: 700; color: #121833; white-space: nowrap">Consulta en directo</p>'
        '<p style="margin: 0; display: flex; align-items: center; font-size: 11px; font-weight: 700; padding: 5px 10px; border-radius: 99px; background: #FDECEC; color: #E5484D; white-space: nowrap"><i class="rec"></i>Grabando <span class="tick" style="margin-left: 4px; font-variant-numeric: tabular-nums">02:17</span></p></div>'
        # paciente
        f'<div class="k t05" style="{card}; flex-direction: row; flex-wrap: wrap; align-items: center; gap: 8px 10px; padding: 9px 12px"><div style="width: 32px; height: 32px; flex: none; border-radius: 16px; background: #7B5CF0; color: #FFFFFF; font-size: 11px; font-weight: 700; display: flex; align-items: center; justify-content: center">PS</div><div style="min-width: 0; flex: 1 1 90px"><p style="margin: 0; font-size: 13px; font-weight: 700; color: #121833; white-space: nowrap; overflow: hidden; text-overflow: ellipsis">{name}</p><p style="margin: 0; font-size: 11px; color: #545B78; white-space: nowrap; overflow: hidden; text-overflow: ellipsis">{psub}</p></div><div style="display: flex; gap: 4px; flex-wrap: wrap; min-width: 0">{tags_html}</div></div>'
        # 1 · dictado → lo que la IA entiende
        '<div class="sc-row">'
        f'<div class="sc-col k t1" style="flex-grow: 1; background: #EEF0FA; border: 1px solid #C9D2FF; border-radius: 14px; padding: 12px; display: flex; flex-direction: column; gap: 9px"><div style="{head}">{badge(ICON_MIC, "#3F5BF0")}<p style="{label}">DICTADO POR VOZ</p></div><div class="wv" style="display: flex; align-items: center; gap: 3px; height: 22px; overflow: hidden">{wave}</div>'
        # el texto entero, invisible, reserva el alto: el dictado se escribe encima sin mover lo de abajo
        f'<div style="display: grid"><p class="typer-g" aria-hidden="true" {dictado[:-1]}; visibility: hidden">{sc["dictado"]}</p><p class="typer" {dictado}>{sc["dictado"]}</p></div></div>'
        f'<div class="sc-col k t2" style="flex-grow: 1.25; {card}"><div style="{head}">{badge(ICON_SPARK, "#7B5CF0")}<p style="{label}">LA IA ENTIENDE</p></div><div style="display: flex; flex-direction: column; gap: 6px">{ent}</div></div>'
        '</div>'
        # 2 · el widget de la especialidad, a todo el ancho
        f'<div class="k t4" style="{card}"><div style="{head}">{badge(sp.get("icon", ICON_TOOTH), "#3F5BF0")}<p style="{label}">{wtitle}</p></div><div class="sc-w" style="background: #EEF0FA; border-radius: 10px; padding: 10px; display: flex; flex-direction: column; gap: 6px; min-width: 0">{widget}</div></div>'
        # 3 · informe a todo el ancho
        f'<div class="k t55" style="{card}"><div style="{head}">{badge(ICON_SPARK, "#121833")}<p style="{label}">INFORME · BORRADOR IA</p></div><div style="display: flex; flex-direction: column; gap: 4px">{lines}</div></div>'
        # 4 · pruebas | presupuesto y envío al portal
        '<div class="sc-row">'
        f'<div class="sc-col k t15" style="flex-grow: 1.25; {card}"><p style="{label}">{sc["fotos"].upper()}</p><div style="display: flex; gap: 6px">{fotos}</div></div>'
        f'<div class="sc-col k t9" style="{card}; justify-content: space-between"><div style="min-width: 0"><p style="margin: 0 0 2px; font-size: 11px; line-height: 1.3; color: #545B78; white-space: nowrap; overflow: hidden; text-overflow: ellipsis">Presupuesto</p><b style="display: block; font-size: 22px; line-height: 1.15; color: #121833; font-variant-numeric: tabular-nums; white-space: nowrap"><span class="cnt" data-v="{sc["presupuesto"]}">{sc["presupuesto"]}</span> €</b></div>'
        f'<div class="k t10">{swap(btn_a, btn_b, 11, "justify-items: stretch")}</div></div>'
        '</div></div>'
    )


def scene_agents(sp):
    """Los agentes trabajando: columna a la derecha en escritorio, franja debajo en móvil (`.cl-ag`)."""
    rows = []
    for (label, working, done, color, icon), t in zip(sp["scene"]["agents"], [5, 8.5, 10]):
        rows.append(
            f'<div style="display: flex; gap: 8px; align-items: flex-start; min-width: 0; padding-top: 12px; border-top: 1px solid #EEF0F6"><span style="position: relative; width: 24px; height: 24px; flex: none; margin: 3px 2px 0 4px"><span class="sa {tcls(t)} spin" style="position: absolute; inset: -4px; border-radius: 50%; border: 2px dashed {color}; opacity: .85"></span><span style="position: absolute; inset: 0; border-radius: 50%; background: {color}; display: flex; align-items: center; justify-content: center">{ico(icon, size=12)}</span></span>'
            f'<div style="min-width: 0; flex: 1"><p style="margin: 0; font-size: 10px; font-weight: 700; letter-spacing: 1px; color: #3F5BF0; white-space: nowrap; overflow: hidden; text-overflow: ellipsis">{label.upper()}</p>'
            + swap(f'<span style="font-size: 11px; line-height: 1.4; color: #545B78">{working}</span>', f'<span style="font-size: 11px; line-height: 1.4; color: #121833; font-weight: 600">{done}</span>', t, "margin-top: 2px")
            + '</div></div>')
    return ('<div class="cl-ag" style="flex: 0 0 168px; min-width: 0; box-sizing: border-box; background: #FFFFFF; border-left: 1px solid #E6E7EE; padding: 20px 10px; display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 150px), 1fr)); gap: 12px 16px; align-content: start">'
            f'<div style="grid-column: 1 / -1; display: flex; align-items: center; gap: 10px; padding-left: 4px"><span style="width: 24px; height: 24px; flex: none; border-radius: 12px; background: #3F5BF0; box-shadow: 0 0 0 4px rgba(63,91,240,.18); display: flex; align-items: center; justify-content: center">{ico(ICON_SPARK, size=13)}</span><div style="min-width: 0"><p style="margin: 0; font-size: 13px; font-weight: 700; line-height: 1.25; color: #121833">Agentes</p><p style="margin: 0; display: flex; align-items: center; font-size: 10px; font-weight: 700; line-height: 1.25; color: #2E8B57; white-space: nowrap"><i class="rec" style="background: #2E8B57; width: 6px; height: 6px; margin-right: 5px"></i>activos</p></div></div>'
            + "".join(rows) + '</div>')


# ----------------------------------------------------------------------------- una landing
def build(slug, base):
    sp = SPECS[slug]
    h = base.replace("{SLUG}", slug)
    h = h.replace("{SCENE_MAIN}", scene_main(sp, slug)).replace("{SCENE_AGENTS}", scene_agents(sp))
    if HERO_CLARO:
        h = hero_claro(h)
    h = raw(h, 'Tu clínica,<br><span style="color: #7D91FF">con agentes</span>', f'Tu clínica<br>{sp["adj"]},<br><span style="color: {ACC_H1}">con agentes de IA</span>')
    if slug != "dental":  # «dermatológica,» no cabe a 88px en la columna de 500px
        h = raw(h, f'<h1 style="margin: 0 0 24px; font-size: clamp(46px, 6.2vw, 88px); line-height: 1; letter-spacing: -2.5px; color: {INK_H1}">', f'<h1 style="margin: 0 0 24px; font-size: clamp(40px, 4.7vw, 66px); line-height: 1.02; letter-spacing: -2px; color: {INK_H1}">')
    h = rep(h, "COOK A ROBOT PARA CLÍNICAS DENTALES", sp["kicker"])
    h = raw(h, '<a class="back" href="/#casos">← Volver a Cook a Robot</a>', '<a class="back" href="/clinicas">← Todas las clínicas</a>')
    # microinteracciones: marcas en la plantilla (valen para todas)
    h = raw(h, ">Grabando<", '><i class="rec"></i>Grabando<')
    h = raw(h, ">03:42<", '><span class="tick">03:42</span><')
    h = raw(h, ">12 %<", '><span class="cnt">12</span> %<')
    i = h.index(">«…cambio de arco, <")
    j = h.rfind("<p ", 0, i)
    h = h[:j] + '<p class="typer" ' + h[j + 3:]
    if slug == "dental":
        h = raw(h, ">18.420 €<", '><span class="cnt">18.420</span> €<')
        return app_clara(h) if APP_CLARA else h
    # --- textos
    for item in sp["T"]:
        old, new = item[0], item[1]
        n = item[2] if len(item) > 2 else 1
        c = h.count(">" + old + "<")
        if c == 0:
            if sp.get("strict"):  # las fichas nuevas no arrastran textos del mock antiguo: si falta uno, es un error
                raise SystemExit(f"{slug}: el texto {old!r} no está en la plantilla")
            continue  # vivía en el mock antiguo del hero
        h = rep(h, old, new, min(n, c))
    for old, new in sp.get("raw", []):
        h = raw(h, old, new)
    h = raw(h, ">18.420 €<", f'><span class="cnt">{sp["cobrado"].replace(" €", "")}</span> €<')
    # --- widget propio: tarjeta grande + diapositiva 2 + pestaña + icono del rail + bullet
    a = h.index('<div style="background: #FFFFFF; border: 1px solid #E6E7EE; border-radius: 22px; padding: 24px; display: flex; flex-direction: column; gap: 16px; box-shadow: 0 18px 50px rgba(30,40,90,.07); "><p style="margin: 0; font-size: 12px; font-weight: 700; letter-spacing: 2px; color: #3F5BF0">PERIODONTOGRAMA · PABLO S.</p>')
    b = h.index('<div style="background: #FFFFFF; border: 1px solid #E6E7EE; border-radius: 22px', a + 10)
    h = h[:a] + widget_card(sp, sp["widget_light"]) + "\n" + h[b:]
    h = rep(h, "Periodontograma", sp["feature"][0])
    h = rep(h, "Las dos arcadas, comparadas con la revisión anterior.", sp["feature"][1])
    h = raw(h, 'aria-label="Periodontograma" class="cl-rail"', f'aria-label="{sp["feature"][0]}" class="cl-rail"')
    h = raw(h, ICON_TOOTH, sp["icon"])  # the rail icon (slide 2 already replaced)
    h = swap_badge(h, ARCH_D0, BADGE["clinic"][slug])
    h = swap_badge(h, CHAIR_D0, BADGE["patient"][slug])
    # --- fotos simuladas
    done = []
    def photo(m):
        style, label = m.group(1), m.group(2)
        if label not in sp["labels"]:
            return m.group(0)  # el retrato del historial se trata aparte
        done.append(label)
        return svg_tag(sp["labels"][label], style) + sp["photo"](label) + "</svg>"
    h = re.sub(r'<svg viewBox="0 0 100 100" style="([^"]+)" role="img" aria-label="([^"]+)">.*?</svg>', photo, h, flags=re.S)
    if len(done) != 16:
        raise SystemExit(f"{slug}: esperaba 16 fotos, sustituidas {len(done)}: {done}")
    # --- retrato del historial: sin brackets; adulta para estética
    a = h.index('aria-label="Martina, niña castaña sonriendo con brackets"')
    b = h.index("</svg>", a)
    por = h[a:b]
    por = re.sub(r'<rect x="(37\.6|43\.6|49\.4|55\.2|61\.2)" y="66\.2"[^>]*/>', "", por)
    por = por.replace('<path d="M37.4 67.7 Q50 68.8 62.6 67.7" stroke="#6B7386" stroke-width="0.9" fill="none"/>', "")
    if sp["portrait"] == "adult":
        por = re.sub(r'<circle cx="(22|78)" cy="54" r="11" fill="#7A4A2B"/>', "", por)
        por = re.sub(r'<circle cx="(22|78)" cy="44" r="3\.5" fill="#7B5CF0"/>', "", por)
        por = por.replace("Martina, niña castaña sonriendo con brackets", "Martina, mujer castaña sonriendo")
    else:
        por = por.replace("Martina, niña castaña sonriendo con brackets", "Martina, niña castaña sonriendo")
    h = h[:a] + por + h[b:]
    return app_clara(h) if APP_CLARA else h


# ----------------------------------------------------------------------------- tarjetas y hub
def card(slug, tpl):
    sp = SPECS[slug]
    c = tpl.replace('href="/clinicas"', f'href="/clinicas/{slug}" data-cat="salud"')
    c = raw(c, "--acc:#0EA5A4;--acc-soft:#E6F7F7", f'--acc:{sp["acc"]};--acc-soft:{sp["soft"]}')
    c = raw(c, "<b>Clínica Dental Vera</b><span>3 sedes · 14 boxes · agentes activos</span>", f'<b>{sp["ws"][0]}</b><span>{sp["ws"][1]}</span>')
    c = raw(c, '<div class="kicker"><i></i>Clínicas</div>', f'<div class="kicker"><i></i>Clínicas · {sp["short"]}</div>')
    c = raw(c, "<h3>Clínicas</h3>", f'<h3>{sp["name"]}</h3>')
    c = re.sub(r"<p>Un portal para la clínica.*?</p>", "<p>" + sp["card_p"] + "</p>", c, count=1, flags=re.S)
    m = "".join(f"<div><b>{b}</b><span>{s}</span></div>" for b, s in sp["card_metrics"])
    c = re.sub(r'<div class="smetrics">.*?</div>\n', f'<div class="smetrics">{m}</div>\n', c, count=1, flags=re.S)
    return c


SHOTS = [  # pantallazos de producto (img/clinicrobot, los mismos de la landing de ClinicRobot)
    ("ficha", 1260, "Ficha del paciente", "Historiales inteligentes",
     "Ficha de una paciente con sus avisos médicos, su próxima cita, su saldo y todo lo suyo en orden"),
    ("agenda-ia", 1190, "Agenda del día", "Agenda y lista de espera",
     "Agenda del día con un hueco propuesto y el agente ofreciéndolo a la lista de espera"),
    ("entendido", 1056, "Caso clínico", "Lo que entiende el agente",
     "Lista de lo que sale de una visita: nota, tratamiento, fotos, próxima cita y presupuesto, para firmar de una vez"),
    ("cobros-online", 1109, "Cobros", "Presupuestos y cobros",
     "Pantalla de cobros con lo cobrado del mes, lo que falta por cobrar y a quién hay que reclamar"),
]


def shots():
    """Banda de pantallazos reales bajo las tarjetas del hub. Son de una dental:
    cada especialidad enseña las suyas, dibujadas, en su propia landing."""
    figs = "".join(
        f'<figure><div class="shotwrap"><div class="shot"><div class="bar"><i></i><i></i><i></i>'
        f'<span>{bar}</span></div><img src="/img/clinicrobot/{f}.webp" width="1400" height="{h}" '
        f'loading="lazy" decoding="async" alt="{alt}"></div></div><figcaption>{pie}</figcaption></figure>'
        for f, h, bar, pie, alt in SHOTS)
    return ('<style>\n'
            '#l-clinicas .cshots{display:grid;grid-template-columns:1fr 1fr;gap:26px 22px;margin:0}\n'
            '#l-clinicas .cshots figure{margin:0;min-width:0}\n'
            '#l-clinicas .cshots .shotwrap{padding:16px}\n'
            '#l-clinicas .cshots figcaption{margin-top:10px;font-size:.82rem;font-weight:600;color:var(--muted)}\n'
            '@media (max-width:880px){#l-clinicas .cshots{grid-template-columns:1fr}}\n'
            '</style>\n'
            '    <section class="lf">\n'
            '      <h2>Así se ve por dentro</h2>\n'
            '      <p class="sub">Pantallas reales del producto, aquí en una clínica dental. Cada especialidad '
            'enseña las suyas —periodontograma, mapa corporal, refracción, percentiles— en su propia página.</p>\n'
            f'      <div class="cshots">{figs}</div>\n'
            '    </section>\n')


def hub(tpl):
    cards = "\n".join(card(s, tpl) for s in ORDER)
    return ('<div class="landing" id="l-clinicas" hidden>\n  <div class="wrap">\n    <a class="back" href="/#casos">← Volver</a>\n    <header class="ahero">\n      <div class="kicker"><i></i>Clínicas</div>\n      <h1>Tu clínica, con agentes de IA.</h1>\n'
            '      <p class="lead">Un portal para la clínica, casos clínicos que se hacen solos con voz y foto, y un portal para cada paciente. Cada especialidad tiene su landing con las pantallas de esa consulta: entra en la tuya.</p>\n'
            '      <div class="atags"><b>Dental</b><b>Dermatología</b><b>Medicina estética</b><b>Oftalmología</b><b>Medicina general</b><b>Pediatría</b></div>\n    </header>\n    <div class="sectors">\n' + cards + "\n    </div>\n" + shots() + "  </div>\n</div>\n")


# ----------------------------------------------------------------------------- microinteracciones (una vez)
MI_RAW = r"""<style>
/* ===== Clínicas · microinteracciones (tools/clinicas/gen.py) ===== */
[id^="l-clinicas-"] .rv{opacity:0;transform:translateY(22px);transition:opacity .7s cubic-bezier(.2,.7,.2,1),transform .7s cubic-bezier(.2,.7,.2,1);transition-delay:var(--d,0s)}
[id^="l-clinicas-"] .rv.in{opacity:1;transform:none}
[id^="l-clinicas-"] .rv.now{transition:none}
[id^="l-clinicas-"] .mi-card.rd{transition:transform .25s ease,box-shadow .25s ease}
[id^="l-clinicas-"] .mi-card.rd:hover{transform:translateY(-5px);box-shadow:0 28px 60px rgba(30,40,90,.16)}
[id^="l-clinicas-"] a[style*="background: #3F5BF0"],[id^="l-clinicas-"] a[style*="background: #1E2650"]{transition:transform .18s ease,box-shadow .25s ease,filter .2s ease}
[id^="l-clinicas-"] a[style*="background: #3F5BF0"]:hover{transform:translateY(-2px);box-shadow:0 12px 28px rgba(63,91,240,.38);filter:brightness(1.06);opacity:1}
[id^="l-clinicas-"] a[style*="background: #1E2650"]:hover{transform:translateY(-2px);filter:brightness(1.18);opacity:1}
[id^="l-clinicas-"] a[style*="background: #3F5BF0"]:active{transform:scale(.98)}
[id^="l-clinicas-"] a[style*="background: #FFFFFF; color: #121833"]{transition:transform .18s ease,box-shadow .25s ease}
[id^="l-clinicas-"] a[style*="background: #FFFFFF; color: #121833"]:hover{transform:translateY(-2px);box-shadow:inset 0 0 0 1px #C9D2FF,0 10px 24px rgba(18,24,51,.10);opacity:1}
[id^="l-clinicas-"] .grow{animation:clgrow 3.2s ease-in-out infinite alternate}
@keyframes clgrow{from{width:34%}to{width:88%}}
[id^="l-clinicas-"] .cl-rail{transition:transform .15s ease,background .35s ease}
[id^="l-clinicas-"] .cl-rail:hover{transform:scale(1.1)}
[id^="l-clinicas-"] .cl-tab p{transition:color .3s}
[id^="l-clinicas-"] .rec{display:inline-block;width:8px;height:8px;border-radius:50%;background:#E5484D;margin-right:6px;vertical-align:middle;animation:clrec 1.1s ease-in-out infinite}
@keyframes clrec{0%,100%{transform:scale(1);opacity:1}50%{transform:scale(.55);opacity:.45}}
[id^="l-clinicas-"] .typer::after{content:"";display:inline-block;width:2px;height:1em;background:#7D91FF;margin-left:2px;vertical-align:-2px;animation:clcaret .9s steps(2) infinite}
@keyframes clcaret{to{opacity:0}}
[id^="l-clinicas-"] .float{animation:clfloat 9s ease-in-out infinite}
@keyframes clfloat{0%,100%{transform:translateY(0)}50%{transform:translateY(-14px)}}
[id^="l-clinicas-"] .lv .k{opacity:0}
[id^="l-clinicas-"] .lv .wv i{display:inline-block;width:3px;height:var(--h,16px);border-radius:2px;background:#3F5BF0;transform-origin:center;animation:clwv 1.1s ease-in-out infinite;animation-delay:var(--d,0s)}
@keyframes clwv{0%,100%{transform:scaleY(.3);opacity:.55}50%{transform:scaleY(1);opacity:1}}
[id^="l-clinicas-"] .spin{animation:clspin 2.6s linear infinite}
@keyframes clspin{to{transform:rotate(360deg)}}
/*SCENE_CSS*/
[id^="l-clinicas-"] .sc-row{display:flex;flex-wrap:wrap;gap:10px;align-items:stretch}
[id^="l-clinicas-"] .sc-col{flex:1 1 150px;min-width:0;box-sizing:border-box}
[id^="l-clinicas-"] .sc-w p,[id^="l-clinicas-"] .sc-w span{min-width:0}
[id^="l-clinicas-"] .sc-w>svg{max-width:310px!important}
[id^="l-clinicas-"] .typer-g::after{content:"";display:inline-block;width:2px;margin-left:2px}
@media (max-width:720px){
[id^="l-clinicas-"] .cl-side{display:none!important}
[id^="l-clinicas-"] .cl-main{flex-basis:100%!important;padding:16px 14px!important}
[id^="l-clinicas-"] .cl-ag{flex:1 1 100%!important;border-left:0!important;border-top:1px solid #E6E7EE;padding:14px 14px 18px!important}
[id^="l-clinicas-"] .sc-col{flex-basis:170px}
}
@media (prefers-reduced-motion:reduce){[id^="l-clinicas-"] .rv{opacity:1;transform:none;transition:none}[id^="l-clinicas-"] .float,[id^="l-clinicas-"] .rec,[id^="l-clinicas-"] .grow,[id^="l-clinicas-"] .typer::after,[id^="l-clinicas-"] .wv i,[id^="l-clinicas-"] .spin{animation:none}[id^="l-clinicas-"] .lv .k{animation:none!important;opacity:1!important;transform:none!important}[id^="l-clinicas-"] .lv .sa{display:none!important}[id^="l-clinicas-"] .lv .sb{animation:none!important;opacity:1!important}}
</style>
<script>
(function(){
  var reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
  var io=('IntersectionObserver' in window)?new IntersectionObserver(function(es){es.forEach(function(e){if(!e.isIntersecting)return;var el=e.target;el.classList.add('in');io.unobserve(el);setTimeout(function(){el.classList.add('rd');},900);countUp(el);});},{threshold:.12,rootMargin:'0px 0px -6% 0px'}):null;
  function countUp(host){host.querySelectorAll('.cnt').forEach(function(s){if(s.getAttribute('data-done'))return;s.setAttribute('data-done','1');var rw=s.textContent.trim();var dec=rw.indexOf(',')>-1,num=parseFloat(rw.replace(/\./g,'').replace(',','.'));if(isNaN(num)||reduce)return;var t0=performance.now(),dur=1100;function fmt(v){var str=dec?v.toFixed(rw.split(',')[1].length).replace('.',','):Math.round(v).toString();if(!dec&&rw.indexOf('.')>-1)str=str.replace(/\B(?=(\d{3})+(?!\d))/g,'.');return str;}(function step(now){var p=Math.min(1,(now-t0)/dur);p=1-Math.pow(1-p,3);s.textContent=p<1?fmt(num*p):rw;if(p<1)requestAnimationFrame(step);})(t0);});}
  function typer(p,root){if(reduce)return;var nodes=[];(function walk(n){Array.prototype.forEach.call(n.childNodes,function(c){if(c.nodeType===3)nodes.push({n:c,t:c.nodeValue});else walk(c);});})(p);var total=nodes.reduce(function(a,b){return a+b.t.length;},0);function paint(k){var left=k;nodes.forEach(function(o){var take=Math.max(0,Math.min(o.t.length,left));o.n.nodeValue=o.t.slice(0,take);left-=take;});}var k=0;paint(0);(function loop(){if(root.hidden){setTimeout(loop,800);return;}k++;paint(k);if(k>=total){setTimeout(function(){k=0;paint(0);setTimeout(loop,500);},2800);}else setTimeout(loop,36);})();}
  function setup(root){
    if(root.getAttribute('data-mi'))return;root.setAttribute('data-mi','1');
    root.querySelectorAll('section').forEach(function(sec){Array.prototype.forEach.call(sec.querySelectorAll(':scope > div > *'),function(k,n){k.classList.add('rv');k.style.setProperty('--d',(Math.min(n,6)*.08)+'s');});});
    root.querySelectorAll('[style*="box-shadow: 0 18px 50px"],[style*="background: #1B2450; border-radius: 26px"],[style*="background: #FFFFFF; border-radius: 22px"]').forEach(function(c){c.classList.add('mi-card');});
    root.querySelectorAll('.rv').forEach(function(el){var r=el.getBoundingClientRect();if(!io||r.top<innerHeight*.9){el.classList.add('now','in','rd');countUp(el);}else io.observe(el);});
    root.querySelectorAll('.typer').forEach(function(p){typer(p,root);});
    root.querySelectorAll('.tick').forEach(function(t){var parts=t.textContent.split(':'),s=(+parts[0])*60+(+parts[1]);setInterval(function(){if(root.hidden||reduce)return;s++;t.textContent=('0'+Math.floor(s/60)).slice(-2)+':'+('0'+s%60).slice(-2);},1000);});
    var blob=root.querySelector('section > svg[style*="position: absolute"]');if(blob)blob.classList.add('float');
    root.querySelectorAll('.lv').forEach(function(sc){function go(){var els=sc.querySelectorAll('.k,.sa,.sb');els.forEach(function(e){e.style.animation='none';});void sc.offsetWidth;els.forEach(function(e){e.style.animation='';});clearTimeout(sc._c);sc._c=setTimeout(function(){sc.querySelectorAll('.cnt[data-v]').forEach(function(s){s.removeAttribute('data-done');s.textContent=s.getAttribute('data-v');});countUp(sc);},9000);clearTimeout(sc._l);sc._l=setTimeout(go,14000);}go();});
  }
  var pend=false;function sweep(){pend=false;document.querySelectorAll('[id^="l-clinicas-"] .rv:not(.in)').forEach(function(el){if(el.closest('[id^="l-clinicas-"]').hidden)return;if(el.getBoundingClientRect().top<innerHeight*.94){el.classList.add('in');countUp(el);setTimeout(function(){el.classList.add('rd');},900);}});}
  window.addEventListener('scroll',function(){if(!pend){pend=true;requestAnimationFrame(sweep);}},{passive:true});
  function run(){document.querySelectorAll('[id^="l-clinicas-"]').forEach(function(r){if(!r.hidden)setup(r);});}
  window.addEventListener('cr:route',run);run();
})();
</script>
"""
MI = MI_RAW.replace("/*SCENE_CSS*/", scene_css())


# ----------------------------------------------------------------------------- escribir
def splice(doc, start, end, body, fallback):
    """Replace between markers; the first time, replace the `fallback` (a, b) span instead."""
    if start in doc:
        a = doc.index(start)
        b = doc.index(end) + len(end)
    else:
        a, b = fallback(doc)
    return doc[:a] + start + "\n" + body + end + doc[b:]


def main():
    base = io.open(os.path.join(HERE, "base.html"), encoding="utf-8").read()
    tpl = io.open(os.path.join(HERE, "card.html"), encoding="utf-8").read()
    doc = io.open(INDEX, encoding="utf-8").read()

    landings = "".join(build(s, base) for s in ORDER)
    body = hub(tpl) + landings + MI

    def first_landing(d):
        a = d.index('<div class="landing l-ext" id="l-clinicas"')
        b = d.index('<div class="landing', a + 10)
        return a, b
    doc = splice(doc, "<!-- clinicas:start -->", "<!-- clinicas:end -->", body, first_landing)

    cards = "\n".join(card(s, tpl) for s in ORDER) + "\n"
    for _ in range(2):  # home + /sectores
        if doc.count("<!-- clinicas-cards:start -->") >= 2:
            break
        a = doc.index('<a class="sector" href="/clinicas"')
        b = doc.index("</a>", a) + 4
        doc = doc[:a] + "<!-- clinicas-cards:start -->\n" + cards + "<!-- clinicas-cards:end -->" + doc[b:]
    parts = doc.split("<!-- clinicas-cards:start -->")
    out = parts[0]
    for p in parts[1:]:
        tail = p[p.index("<!-- clinicas-cards:end -->"):]
        out += "<!-- clinicas-cards:start -->\n" + cards + tail
    doc = out

    io.open(INDEX, "w", encoding="utf-8", newline="\n").write(doc)
    for s in ORDER:
        print(f"  /clinicas/{s:<14} l-clinicas-{s}")
    print(f"index.html: hub + {len(ORDER)} landings, {doc.count('<!-- clinicas-cards:start -->')} grupos de tarjetas, {len(doc)/1e6:.2f} MB")


if __name__ == "__main__":
    main()
