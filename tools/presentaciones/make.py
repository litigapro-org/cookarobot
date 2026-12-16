#!/usr/bin/env python3
"""Monta /presentaciones/<slug>/: las presentaciones comerciales por especialidad de clínica.

Cada carpeta tools/presentaciones/<slug>/ es un deck tal como lo escribió Claude Slides
(deck.json, deck.css y slides/<id>.html) y sale como presentaciones/<slug>/index.html con
el mismo visor que /clinicalorien (tools/clinicalorien/make.py). Las imágenes del deck van
en presentaciones/<slug>/img/<id>.png, con el id que llevan en src="/_blob/<id>".

Se enlazan desde las pastillas «Presentaciones de clínicas» del escaparate de sectores
(index.html, .spres). Deck nuevo o actualizado: releer los archivos del artefacto, dejarlos
en su carpeta y volver a lanzar este script; después, python build.py.

La copia «general» NO es idéntica al artefacto (decisión del usuario, 2026-12-16): en la web va sin
las fotos del equipo (slides/equipo.html, y sus dos imágenes fuera de img/) y dice «Plantillas de la
clínica» donde el deck decía el nombre de un cliente (slides/i-aprende.html). Al releer el deck, repetirlo.

Uso:  python tools/presentaciones/make.py
"""
import importlib.util
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))

_spec = importlib.util.spec_from_file_location("visor", os.path.join(ROOT, "tools", "clinicalorien", "make.py"))
visor = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(visor)


def main():
    decks = sorted(d for d in os.listdir(HERE) if os.path.isfile(os.path.join(HERE, d, "deck.json")))
    if not decks:
        raise SystemExit("no hay ningún deck en tools/presentaciones/")
    for slug in decks:
        visor.build(os.path.join(HERE, slug), os.path.join(ROOT, "presentaciones", slug), "presentaciones/" + slug)


if __name__ == "__main__":
    main()
