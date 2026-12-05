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


SCALE = 1.4  # outlines are scaled up 1.4x: Mehraban's letters fill only ~42%
# of the em (body height 416/1000) and render small and thin next to the
# Pārsīg reference, whose Ham-dibirih glyphs are drawn ~1.5x oversize.
# Scaling about the origin keeps the baseline fixed; advances scale too,
# so words stay proportional and strokes get thicker in absolute pixels.


def scale_glyph(glyph, s=SCALE):
    """Scale a TTGlyph's outlines by s about the origin (baseline fixed).
    Composites: only the component offsets scale (the referenced glyphs are
    scaled separately when their turn comes)."""
    from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
    if glyph.isComposite():
        for comp in glyph.components:
            comp.x = round(comp.x * s)
            comp.y = round(comp.y * s)
    else:
        glyph.coordinates = GlyphCoordinates(
            [(round(x * s), round(y * s))
             for (x, y) in glyph.coordinates])
    return glyph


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


# Top-10 real joins (adjacent sign pairs where the FIRST sign is dual-joining,
# counted over the 4,415 v5-hybrid spellings; waw-first pairs are NOT joins —
# waw is right-joining only, so it never connects to the following letter).
# Logical order (A = first letter, rightmost in display).
LIGATURE_PAIRS = [
    ("tooth", "tooth"),
    ("aleph", "waw"),
    ("tooth", "waw"),
    ("aleph", "tooth"),
    ("tooth", "aleph"),
    ("samekh", "taw"),
    ("pe", "waw"),
    ("mem", "tooth"),
    ("tooth", "samekh"),
    ("taw", "waw"),
]


class _GlyphSet:
    """Minimal glyphSet over a dict of TTGlyph objects (for composing
    ligatures from already-imported, already-scaled glyphs)."""
    def __init__(self, glyphs):
        self.glyphs = glyphs

    def __contains__(self, name):
        return name in self.glyphs

    def __getitem__(self, name):
        return _Glyph(self.glyphs[name], self)


class _Glyph:
    def __init__(self, glyph, glyphset):
        self.glyph = glyph
        self.glyphset = glyphset

    def draw(self, pen):
        self.glyph.draw(pen, self.glyphset)


def ligature_glyph(glyphs, metrics, a_init, b_fina):
    """Compose a 2-letter ligature from the INIT form of the first letter
    and the FINA form of the second (both already scaled, from our glyphs).
    In the glyph's coordinate space (x grows right), the second letter
    sits on the LEFT and the first on the RIGHT (RTL): B.fina drawn at its
    natural position, A.init shifted right by adv(B.fina). The two joining
    tails meet at the boundary. Returns (glyph, advance, lsb)."""
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    from fontTools.pens.transformPen import TransformPen
    gs = _GlyphSet(glyphs)
    pen = TTGlyphPen(gs)
    gs[b_fina].draw(pen)
    adv_b, lsb_b = metrics[b_fina]
    adv_a, _ = metrics[a_init]
    tpen = TransformPen(pen, (1, 0, 0, 1, adv_b, 0))
    gs[a_init].draw(tpen)
    return pen.glyph(), adv_a + adv_b, lsb_b


def glyph_from_segments(fsegs):
    """Build a TTGlyph from traced quadratic segments
    [(p0, ctrl, p1), ...] in font coords (y up). Closed contour."""
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    pen = TTGlyphPen(None)
    p0 = fsegs[0][0]
    pen.moveTo((round(p0[0]), round(p0[1])))
    for _, ctrl, p1 in fsegs:
        pen.qCurveTo((round(ctrl[0]), round(ctrl[1])),
                     (round(p1[0]), round(p1[1])))
    pen.closePath()
    return pen.glyph()


def rect_contour(pen, x0, y0, x1, y1):
    pen.moveTo((round(x0), round(y0)))
    pen.lineTo((round(x1), round(y0)))
    pen.lineTo((round(x1), round(y1)))
    pen.lineTo((round(x0), round(y1)))
    pen.closePath()


def traced_tooth_forms():
    """The tooth (d/g/y) traced from the Madan 1911 print (Book VI, p.7,
    first line, word 7 — a clean isolated U-bowl). Returns
    {glyph_name: (glyph, advance, lsb)} for the 4 positional forms.
    The bowl is a wide shallow U (aspect 1.30); Mehraban's tooth is a tall
    narrow hook (aspect 0.78) — the print shape is genuinely different.
    Connecting tails are thin rectangles at the baseline (y 0..70)."""
    import json
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    data = json.load(open(os.path.join(os.path.dirname(__file__),
                                       "tools", "traced_tooth.json")))
    fsegs = data["fsegs"]
    W = data["width"]          # 758
    TAIL = 120                 # connecting-stroke length
    SB = 30                    # side bearing for isolated/fina
    TAIL_H = 70                # connecting-stroke thickness

    def bowl_pen():
        pen = TTGlyphPen(None)
        p0 = fsegs[0][0]
        pen.moveTo((round(p0[0]), round(p0[1])))
        for _, ctrl, p1 in fsegs:
            pen.qCurveTo((round(ctrl[0]), round(ctrl[1])),
                         (round(p1[0]), round(p1[1])))
        pen.closePath()
        return pen

    def shifted_bowl(dx):
        """Bowl outline shifted right by dx (returns contour point list)."""
        pen = TTGlyphPen(None)
        p0 = fsegs[0][0]
        pen.moveTo((round(p0[0] + dx), round(p0[1])))
        for _, ctrl, p1 in fsegs:
            pen.qCurveTo((round(ctrl[0] + dx), round(ctrl[1])),
                         (round(p1[0] + dx), round(p1[1])))
        pen.closePath()
        return pen

    out = {}
    # isolated: bowl only
    pen = bowl_pen()
    out["tooth"] = (pen.glyph(), round(W + 2 * SB), SB)
    # init: left tail (x 0..TAIL) + bowl at TAIL..TAIL+W
    pen = shifted_bowl(TAIL)
    rect_contour(pen, 0, 0, TAIL + 40, TAIL_H)
    out["tooth.init"] = (pen.glyph(), round(TAIL + W + SB), 0)
    # fina: bowl at SB..SB+W + right tail
    pen = shifted_bowl(SB)
    rect_contour(pen, SB + W - 40, 0, SB + W + TAIL, TAIL_H)
    out["tooth.fina"] = (pen.glyph(), round(SB + W + TAIL), SB)
    # medi: tails both sides
    pen = shifted_bowl(TAIL)
    rect_contour(pen, 0, 0, TAIL + 40, TAIL_H)
    rect_contour(pen, TAIL + W - 40, 0, TAIL + W + TAIL, TAIL_H)
    out["tooth.medi"] = (pen.glyph(), round(TAIL + W + TAIL), 0)
    return out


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
    # liga: top-10 joins, written in VISUAL order (same trick as calt —
    # the buffer is visual, so the second logical letter comes first).
    # Applies after calt, matching the substituted .fina/.init forms.
    lines.append("")
    lines.append("feature liga {")
    for a, b in LIGATURE_PAIRS:
        lig = f"lig_{a}_{b}"
        if f"{b}.fina" in existing and f"{a}.init" in existing and lig in existing:
            lines.append(f"    sub {b}.fina {a}.init by {lig};")
    lines.append("} liga;")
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
    glyphs[".notdef"] = scale_glyph(box_glyph(100, 0, 900, 700))
    glyphs["divider"] = scale_glyph(divider_glyph())
    glyphs["i"] = scale_glyph(i_glyph())
    for n, g in imported.items():
        glyphs[n] = scale_glyph(g)
    # advances + side bearings scale with the outlines
    metrics = {n: (round(a * SCALE), round(l * SCALE))
               for n, (a, l) in metrics.items()}
    # v0.4: the tooth (d/g/y) is traced from the Madan 1911 print, replacing
    # Mehraban's hook with the print's wide U-bowl. The traced forms are
    # already in final (1.4x) coordinates — do NOT scale them again.
    # (Kept in data/provenance.json as Mehraban-sourced; the override is
    # recorded here and in FONT-DESIGN.md §9.)
    for _name, (_g, _adv, _lsb) in traced_tooth_forms().items():
        glyphs[_name] = _g
        metrics[_name] = (_adv, _lsb)
        print(f"traced tooth: {_name} (adv {_adv})")
    # tcheh.dot: sadhe + dot (only if Mehraban is available)
    mehr_path = os.environ.get(
        "MEHRABAN_PATH",
        "/home/hatch/workspace/Sasanian_Middle_Persian_Corpus/18_Raw_Pahlavi_Script/converter/font/MehrabanBookPahlavi-Rg.ttf",
    )
    if os.path.exists(mehr_path):
        glyphs["tcheh.dot"], (x_mid, y_dot) = tcheh_dot_glyph(mehr_path)
        glyphs["tcheh.dot"] = scale_glyph(glyphs["tcheh.dot"])
        print(f"tcheh.dot: dot at ({round(x_mid * SCALE)}, {round(y_dot * SCALE)}) (scaled)")
        metrics["tcheh.dot"] = metrics.get("sadhe", (800, 0))
    # ligatures: compose from our (already scaled) .init/.fina glyphs
    for a, b in LIGATURE_PAIRS:
        a_init, b_fina = f"{a}.init", f"{b}.fina"
        if a_init not in glyphs or b_fina not in glyphs:
            print(f"liga: skip {a}+{b} (missing form)")
            continue
        lig_name = f"lig_{a}_{b}"
        g, adv, lsb = ligature_glyph(glyphs, metrics, a_init, b_fina)
        glyphs[lig_name] = g
        glyph_order.append(lig_name)
        metrics[lig_name] = (adv, lsb)
        print(f"liga: {lig_name} (adv {adv})")
    metrics.setdefault("divider", (1400, 0))
    metrics.setdefault("i", (1400, 0))
    metrics.setdefault("section.end", (1400, 0))
    metrics.setdefault("topic.end", (1400, 0))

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
    # Scaled metrics: tallest glyph lamedh.init 818*1.4 = 1145 < ascent;
    # tcheh dot bottom -504*1.4 = -706 > descent.
    fb.setupHorizontalHeader(ascent=1190, descent=-770)
    fb.setupNameTable({
        "familyName": "Ahura Pahlavi",
        "styleName": "Regular",
        "uniqueFontIdentifier": "AhuraPahlavi-Regular-0.4",
        "fullName": "Ahura Pahlavi Regular",
        "version": "Version 0.4",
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
