#!/usr/bin/env python3
"""
Turns the font into glyphs.json: outlines, widths and kerning that build.py can
draw with. GitHub won't load web fonts inside an SVG, so text is drawn as
shapes. Only needed again to change the font or add characters.

    pip install fonttools uharfbuzz
    python3 make_glyphs.py BricolageGrotesque.ttf

The variable font comes from https://github.com/google/fonts
(ofl/bricolagegrotesque). Licence: see OFL.txt beside this file.
"""
import io
import json
import sys
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

CHARS = "".join(map(chr, range(32, 127))) + "–—‘’“”…·×éèêëáàäöüçñ"
STYLES = {"display": (88, 500), "title": (32, 500), "text": (18, 400)}  # optical size, weight


def outline(glyphs, name, k):
    pen = SVGPathPen(glyphs, ntos=lambda v: str(round(v)))
    glyphs[name].draw(TransformPen(pen, (k, 0, 0, -k, 0, 0)))  # SVG's y points down
    return pen.getCommands()


def style(path, opsz, wght):
    font = instantiateVariableFont(TTFont(path), {"opsz": opsz, "wdth": 100, "wght": wght})
    k = 1000 / font["head"].unitsPerEm
    cmap, glyphs = font.getBestCmap(), font.getGlyphSet()
    chars = [c for c in CHARS if ord(c) in cmap]
    buf = io.BytesIO()
    font.save(buf)
    shaper = hb.Font(hb.Face(buf.getvalue()))

    def width(s):
        b = hb.Buffer()
        b.add_str(s)
        b.guess_segment_properties()
        hb.shape(shaper, b, {"kern": True, "liga": False, "clig": False, "calt": False})
        return sum(p.x_advance for p in b.glyph_positions)

    adv = {c: width(c) for c in chars}
    kern = {a + b: round((width(a + b) - adv[a] - adv[b]) * k) for a in chars for b in chars}
    return {
        "adv": {c: round(w * k) for c, w in adv.items()},
        "kern": {p: v for p, v in kern.items() if v},
        "d": {c: outline(glyphs, cmap[ord(c)], k) for c in chars if c != " "},
    }


out = {name: style(sys.argv[1], *axes) for name, axes in STYLES.items()}
text = json.dumps(out, ensure_ascii=False, indent=0, separators=(",", ":"))
Path(__file__).with_name("glyphs.json").write_text(text + "\n", encoding="utf-8")
