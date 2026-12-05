#!/usr/bin/env python3
"""Build AhuraPahlavi-Regular.ttf from scratch (FontBuilder + fontTools).

v0.2: imported Mehraban outlines (import_glyphs.py) + contextual shaping
(calt: medial -> initial -> final) compiled from .fea with feaLib.

Regenerate, never hand-edit:  python3 build_font.py
"""
import os

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString

from import_glyphs import JOINING, SIGNS, empty_glyph, load_imported_glyphs

UPM = 1000
KAPPA = 0.5522847498


def new_pen():
    base = TTGlyphPen(None)
    return Cu2QuPen(base, max_err=1.0), base


def box_glyph(x0, y0, x1, y1):
    pen, base = new_pen()
    pen.moveTo((x0, y0))
    pen.lineTo((x1, y0))
    pen.lineTo((x1, y1))
    pen.lineTo((x0, y1))
    pen.closePath()
    return base.glyph()


def circle(pen, cx, cy, r):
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


def i_glyph():
    """The word ī: two dots stacked vertically (the mark the Pārsīg Text
    writes as ':' in Ham-dibirih). Drawn from scratch — NOT the divider
    (three-dot triangle) and not a colon from another font."""
    pen, base = new_pen()
    circle(pen, 500, 650, 110)
    circle(pen, 500, 250, 110)
    return base.glyph()


def tcheh_dot_glyph(mehr_path):
    """c with a dot below the bowl (the print has it; Mehraban's tcheh
    U+0686 does not). sadhe outline + a dot circle below its lowest point."""
    from fontTools.ttLib import TTFont
    f = TTFont(mehr_path)
    gset = f.getGlyphSet()
    glyf = f["glyf"]
    g = glyf["u0686"]
    g.recalcBounds(glyf)
    x_mid = (g.xMin + g.xMax) // 2
    y_dot = g.yMin - 110
    pen, base = new_pen()
    gset["u0686"].draw(pen)
    circle(pen, x_mid, y_dot, 55)
    return base.glyph(), (x_mid, y_dot)


def build_fea(existing):
    """Contextual shaping for our PUA codepoints.

    KEY FINDING (verified by experiment, HarfBuzz 15.0.0): for RTL text
    whose script is NOT arab, HarfBuzz evaluates GSUB chaining rules in
    VISUAL order (a ligature rule `sub a b by X` fires in LTR but NOT in
    RTL under script DFLT/latn; under script=arab it fires in logical
    order). Our PUA codepoints have no Unicode script, so browsers assign
    no arab script — the rules below are therefore written for VISUAL
    order: in the visual buffer [R, G, L] (R = logical-next, L =
    logical-prev), G connects to R iff G is dual and R joins backward,
    and G connects to L iff L is dual and G joins backward.

    @B = glyphs that join BACKWARD (dual + right signs, in any form that
    still connects backward: base, .medi, .fina — NOT .init).
    @F = glyphs that join FORWARD (dual signs only, in any form that still
    connects forward: base, .medi, .init — NOT .fina).
    The classes are form-aware so a neighbour already substituted by an
    earlier lookup still matches. Ligature glyphs (lig.x1/x2) are
    standalone units: excluded from joining entirely.

    Caveat: engines that evaluate chaining in LOGICAL order (DirectWrite,
    CoreText) will mirror init/fina. There is no order-independent way to
    express init vs fina with chaining rules; the arabic-shaper path
    (init/medi/fina features) needs Unicode joining properties, which PUA
    codepoints do not have. Documented here so the limitation is explicit.
    """
    duals = [n for n, j in JOINING.items()
             if j == "dual" and not n.startswith("lig.")]
    rights = [n for n, j in JOINING.items()
              if j == "right" and not n.startswith("lig.")]
    B, F = [], []
    for n in duals:
        B += [n, f"{n}.medi", f"{n}.fina"]
        F += [n, f"{n}.medi", f"{n}.init"]
    for n in rights:
        B += [n, f"{n}.fina"]
    B = [g for g in sorted(set(B)) if g in existing]
    F = [g for g in sorted(set(F)) if g in existing]
    lines = ["languagesystem DFLT dflt;", "",
             f"@B = [{' '.join(B)}];",
             f"@F = [{' '.join(F)}];", "",
             "feature calt {"]
    lines.append("  lookup MEDIAL {")
    for n in duals:
        if f"{n}.medi" in existing:
            lines.append(f"    sub @B {n}' @F by {n}.medi;")
    lines.append("  } MEDIAL;")
    lines.append("  lookup INITIAL {")
    for n in duals:
        if f"{n}.init" in existing:
            lines.append(f"    sub @B {n}' by {n}.init;")
    lines.append("  } INITIAL;")
    lines.append("  lookup FINAL {")
    for n in duals + rights:
        if f"{n}.fina" in existing:
            lines.append(f"    sub {n}' @F by {n}.fina;")
    lines.append("  } FINAL;")
    lines.append("} calt;")
    return "\n".join(lines)


def main():
    imported, metrics, provenance, missing = load_imported_glyphs()
    if missing:
        print(f"WARNING: missing imports (placeholders used): {missing}")

    glyph_order = [".notdef", "space", "zwnj"]
    glyph_order += list(SIGNS)  # base glyphs (cmap targets)
    # positional variants, in import order
    for name in imported:
        if name not in glyph_order:
            glyph_order.append(name)
    # ensure every imported glyph is in the order
    for name in imported:
        if name not in glyph_order:
            glyph_order.append(name)

    glyphs = {n: empty_glyph() for n in glyph_order}
    glyphs[".notdef"] = box_glyph(100, 0, 900, 700)
    glyphs["divider"] = divider_glyph()
    glyphs["i"] = i_glyph()
    for n, g in imported.items():
        glyphs[n] = g
    # tcheh.dot: sadhe + dot (only if Mehraban is available)
    mehr_path = os.environ.get(
        "MEHRABAN_PATH",
        "/home/hatch/workspace/Sasanian_Middle_Persian_Corpus/18_Raw_Pahlavi_Script/converter/font/MehrabanBookPahlavi-Rg.ttf",
    )
    if os.path.exists(mehr_path):
        glyphs["tcheh.dot"], (x_mid, y_dot) = tcheh_dot_glyph(mehr_path)
        print(f"tcheh.dot: dot at ({x_mid}, {y_dot})")
        metrics["tcheh.dot"] = metrics.get("sadhe", (800, 0))
    metrics.setdefault("divider", (1000, 0))
    metrics.setdefault("i", (1000, 0))
    metrics.setdefault("section.end", (1000, 0))
    metrics.setdefault("topic.end", (1000, 0))

    fb = FontBuilder(UPM)
    fb.setupGlyphOrder(glyph_order)
    cmap = {0x0020: "space", 0x200C: "zwnj"}
    for name, cps in SIGNS.items():
        for cp in cps:
            cmap[cp] = name
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    hmtx = {}
    for n in glyph_order:
        hmtx[n] = metrics.get(n, (800, 0))
    hmtx["space"] = (500, 0)
    hmtx["zwnj"] = (0, 0)
    fb.setupHorizontalMetrics(hmtx)
    # Descent -550: the tcheh dot sits below the sadhe outline (down to -504).
    fb.setupHorizontalHeader(ascent=850, descent=-550)
    fb.setupNameTable({
        "familyName": "Ahura Pahlavi",
        "styleName": "Regular",
        "uniqueFontIdentifier": "AhuraPahlavi-Regular-0.2",
        "fullName": "Ahura Pahlavi Regular",
        "version": "Version 0.2",
        "psName": "AhuraPahlavi-Regular",
        "copyright": "Built from scratch for the Sasanian Middle Persian corpus project. v1 outlines: Mehraban Book Pahlavi (see data/provenance.json).",
    })
    fb.setupOS2()
    fb.setupPost()
    fb.setupMaxp()
    font = fb.font
    fea = build_fea(set(glyph_order))
    addOpenTypeFeaturesFromString(font, fea)
    out = "/home/hatch/workspace/pahlavi-font/AhuraPahlavi-Regular.ttf"
    font.save(out)
    print(f"wrote {out} ({len(glyph_order)} glyphs)")

    import json
    json.dump(provenance,
              open("/home/hatch/workspace/pahlavi-font/data/provenance.json", "w"),
              ensure_ascii=False, indent=1)
    print(f"wrote data/provenance.json ({len(provenance)} entries)")


if __name__ == "__main__":
    main()
