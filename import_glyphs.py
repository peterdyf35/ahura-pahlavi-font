#!/usr/bin/env python3
"""Import glyph outlines from Mehraban Book Pahlavi into our glyph scheme.

Mehraban is the outline source for v1 (see FONT-DESIGN.md §5). The font FILE
is never committed to this repo (its license is disputed: repo LICENSE says
GPL-3.0, the font name table says CC BY-ND 4.0). This script reads a LOCAL
Mehraban copy (default: the corpus converter's copy, override with
MEHRABAN_PATH) and copies outlines + advance widths into our names.

Provenance of every imported glyph is written to data/provenance.json.
If Mehraban is missing, the build continues with empty placeholders.
"""
import copy
import json
import os

MEHRABAN_PATH = os.environ.get(
    "MEHRABAN_PATH",
    "/home/hatch/workspace/Sasanian_Middle_Persian_Corpus/18_Raw_Pahlavi_Script/converter/font/MehrabanBookPahlavi-Rg.ttf",
)

# glyph name -> codepoint(s). PUA = Pandey block U+10BB0-10BDF (provisional
# assignments documented in FONT-DESIGN.md). Divider also on U+003A so
# existing converter output renders.
SIGNS = {
    "tooth":      [0x10BB0],
    "i":          [0x10BB1],   # ī — two-dot mark (the word ī); drawn from scratch
    "aleph":      [0x10BB2],
    "belly":      [0x10BB3],   # first element of š (shin = belly + tooth + tooth)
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

# (Mehraban glyph, our glyph). Positional forms come from Mehraban's own
# init/medi/fina variants (Arabic presentation forms + .init/.medi glyphs).
# waw is right-joining only: isol + fina.
IMPORT = [
    # aleph
    ("u0627", "aleph"), ("uFE8E", "aleph.fina"),
    ("u0627.medi", "aleph.medi"), ("u0627.init", "aleph.init"),
    # beth
    ("u0628", "beth"), ("uFE90", "beth.fina"),
    ("uFE92", "beth.medi"), ("uFE91", "beth.init"),
    # tooth (d/g/y)
    ("u0639", "tooth"), ("uFECA", "tooth.fina"),
    ("uFECC", "tooth.medi"), ("uFECB", "tooth.init"),
    # waw (right-joining only)
    ("u0631", "waw"), ("uFEAE", "waw.fina"),
    # zayin
    ("u0636", "zayin"), ("uFEBE", "zayin.fina"),
    ("uFEC0", "zayin.medi"), ("uFEBF", "zayin.init"),
    # kaph
    ("u06A9", "kaph"), ("uFB8F", "kaph.fina"),
    ("uFB91", "kaph.medi"), ("uFB90", "kaph.init"),
    # old kaph
    ("u0643", "oldkaph"), ("uFEDA", "oldkaph.fina"),
    ("uFEDC", "oldkaph.medi"), ("uFEDB", "oldkaph.init"),
    # lamedh
    ("u0644", "lamedh"), ("uFEDE", "lamedh.fina"),
    ("uFEE0", "lamedh.medi"), ("uFEDF", "lamedh.init"),
    # mem
    ("u0645", "mem"), ("uFEE2", "mem.fina"),
    ("uFEE4", "mem.medi"), ("uFEE3", "mem.init"),
    # pe
    ("u067E", "pe"), ("uFB57", "pe.fina"),
    ("uFB59", "pe.medi"), ("uFB58", "pe.init"),
    # sadhe
    ("u0686", "sadhe"), ("uFB7B", "sadhe.fina"),
    ("uFB7D", "sadhe.medi"), ("uFB7C", "sadhe.init"),
    # samekh
    ("u062B", "samekh"), ("uFE9A", "samekh.fina"),
    ("uFE9C", "samekh.medi"), ("uFE9B", "samekh.init"),
    # taw
    ("u062A", "taw"), ("uFE96", "taw.fina"),
    ("uFE98", "taw.medi"), ("uFE97", "taw.init"),
    # belly (shin = belly + tooth + tooth)
    ("u0633", "belly"), ("uFEB2", "belly.fina"),
    ("uFEB4", "belly.medi"), ("uFEB3", "belly.init"),
    # ligature x1 (U+F0000 in Mehraban) / x2 (U+F0001). The glyph names are
    # just "u" / "u.4" in Mehraban — verified by outline: u is 111 coords
    # with a descender (not the Latin u0075), u.4 is 230 coords, 2785 wide.
    ("u", "lig.x1"),
    ("u.4", "lig.x2"),
]

# Our base glyphs (cmap targets) and their joining behaviour.
# "dual" = joins both sides; "right" = joins to the previous letter only.
JOINING = {
    "aleph": "dual", "beth": "dual", "tooth": "dual", "waw": "right",
    "zayin": "dual", "kaph": "dual", "oldkaph": "dual", "lamedh": "dual",
    "mem": "dual", "pe": "dual", "sadhe": "dual", "samekh": "dual",
    "taw": "dual", "belly": "dual", "lig.x1": "dual",
}


def load_imported_glyphs():
    """Returns (glyphs, metrics, provenance, missing).
    glyphs: our_name -> glyf glyph object (deep-copied from Mehraban).
    metrics: our_name -> (advance, lsb)."""
    from fontTools.ttLib import TTFont
    from fontTools.pens.ttGlyphPen import TTGlyphPen

    glyphs, metrics, provenance, missing = {}, {}, [], []
    if not os.path.exists(MEHRABAN_PATH):
        print(f"WARNING: Mehraban not found at {MEHRABAN_PATH}; "
              "building with empty placeholders.")
        return glyphs, metrics, provenance, [
            (src, dst) for src, dst in IMPORT
        ]
    f = TTFont(MEHRABAN_PATH)
    glyf = f["glyf"]
    hmtx = f["hmtx"]
    order = set(f.getGlyphOrder())
    rev = {s: d for s, d in IMPORT}
    for src, dst in IMPORT:
        if src not in order:
            missing.append((src, dst))
            continue
        g = copy.deepcopy(glyf[src])
        if g.isComposite():
            # Composite glyphs reference Mehraban glyph names (e.g. uFE90).
            # Rename the references to our names via the import table —
            # every referenced glyph is itself imported (verified).
            for comp in g.components:
                if comp.glyphName not in rev:
                    raise ValueError(
                        f"{src} -> {dst} references {comp.glyphName}, "
                        "which is not imported; add it to IMPORT first.")
                comp.glyphName = rev[comp.glyphName]
        glyphs[dst] = g
        metrics[dst] = hmtx[src]
        provenance.append({
            "glyph": dst,
            "source_font": "MehrabanBookPahlavi-Rg",
            "source_glyph": src,
            "source_path": MEHRABAN_PATH,
        })
    return glyphs, metrics, provenance, missing


def empty_glyph():
    from fontTools.pens.ttGlyphPen import TTGlyphPen
    return TTGlyphPen(None).glyph()


if __name__ == "__main__":
    g, m, p, missing = load_imported_glyphs()
    print(f"imported {len(g)} glyphs, missing {len(missing)}: {missing}")
    json.dump(p, open("data/provenance.json", "w"), ensure_ascii=False, indent=1)
    print("wrote data/provenance.json")
