#!/usr/bin/env python3
"""Build AhuraPahlavi-Regular.ttf from scratch (FontBuilder + fontTools).

v0 skeleton: real tables, real cmap (Pandey-block PUA codepoints, see
FONT-DESIGN.md), one hand-drawn glyph (the three-dot triangle divider),
empty placeholder glyphs for the signs (outlines land in step 2).
Regenerate, never hand-edit:  python3 build_font.py
"""
import math
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen

UPM = 1000
KAPPA = 0.5522847498  # circle -> cubic Bezier approximation


def new_pen():
    """TTGlyphPen wrapped in a cubic->quadratic converter (TrueType glyf
    outlines must be quadratic). Returns (draw_pen, base_pen)."""
    base = TTGlyphPen(None)
    return Cu2QuPen(base, max_err=1.0), base

# glyph name -> codepoint(s). PUA = Pandey block U+10BB0-10BDF (provisional
# assignments documented in FONT-DESIGN.md). Divider also on U+003A so
# existing converter output renders.
SIGNS = {
    "tooth":      [0x10BB0],
    "aleph":      [0x10BB2],
    "pe":         [0x10BB4],
    "samekh":     [0x10BB5],
    "beth":       [0x10BB6],
    "tcheh.dot":  [0x10BB7],   # sadhe + dot below bowl (c)
    "waw":        [0x10BB8],
    "zayin":      [0x10BBB],
    "kaph":       [0x10BBE],
    "oldkaph":    [0x10BBF],
    "lamedh":     [0x10BC0],
    "mem":        [0x10BCB],
    "sadhe":      [0x10BCF],
    "taw":        [0x10BD0],
    "lig.x1":     [0x10BD1],
    "lig.x2":     [0x10BD2],
    "divider":    [0x10BDD, 0x003A],
    "section.end": [0x10BDE],
    "topic.end":  [0x10BDF],
}
GLYPH_ORDER = [".notdef", "space", "zwnj"] + list(SIGNS)


def empty_glyph():
    return TTGlyphPen(None).glyph()


def box_glyph(x0, y0, x1, y1):
    pen, base = new_pen()
    pen.moveTo((x0, y0))
    pen.lineTo((x1, y0))
    pen.lineTo((x1, y1))
    pen.lineTo((x0, y1))
    pen.closePath()
    return base.glyph()


def circle(pen, cx, cy, r):
    """Append a circle contour (4 cubic segments) to the pen."""
    k = KAPPA * r
    pen.moveTo((cx + r, cy))
    pen.curveTo((cx + r, cy + k), (cx + k, cy + r), (cx, cy + r))
    pen.curveTo((cx - k, cy + r), (cx - r, cy + k), (cx - r, cy))
    pen.curveTo((cx - r, cy - k), (cx - k, cy - r), (cx, cy - r))
    pen.curveTo((cx + k, cy - r), (cx + r, cy - k), (cx + r, cy))
    pen.closePath()


def divider_glyph():
    """Three-dot triangle: two dots above, one below (the real sentence-end
    mark of Zoroastrian Book Pahlavi, verified by 6x zoom of Madan 1911).
    Drawn from scratch — no source outline."""
    pen, base = new_pen()
    circle(pen, 300, 660, 110)
    circle(pen, 700, 660, 110)
    circle(pen, 500, 300, 110)
    return base.glyph()


def main():
    fb = FontBuilder(UPM)
    fb.setupGlyphOrder(GLYPH_ORDER)
    cmap = {0x0020: "space", 0x200C: "zwnj"}
    for name, cps in SIGNS.items():
        for cp in cps:
            cmap[cp] = name
    fb.setupCharacterMap(cmap)
    glyphs = {name: empty_glyph() for name in GLYPH_ORDER}
    glyphs[".notdef"] = box_glyph(100, 0, 900, 700)
    glyphs["divider"] = divider_glyph()
    fb.setupGlyf(glyphs)
    metrics = {name: (1000 if name != "space" else 500, 0) for name in GLYPH_ORDER}
    metrics["zwnj"] = (0, 0)
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=850, descent=-250)
    fb.setupNameTable({
        "familyName": "Ahura Pahlavi",
        "styleName": "Regular",
        "uniqueFontIdentifier": "AhuraPahlavi-Regular-0.1",
        "fullName": "Ahura Pahlavi Regular",
        "version": "Version 0.1",
        "psName": "AhuraPahlavi-Regular",
        "copyright": "Built from scratch for the Sasanian Middle Persian corpus project.",
    })
    fb.setupOS2()
    fb.setupPost()
    fb.setupMaxp()
    out = "/home/hatch/workspace/pahlavi-font/AhuraPahlavi-Regular.ttf"
    fb.save(out)
    print("wrote", out)


if __name__ == "__main__":
    main()
