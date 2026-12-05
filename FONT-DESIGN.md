# Ahura Pahlavi — font built from scratch (working title, changeable)

Goal: our own Book Pahlavi font, designed from the data we already have — not a
patch of Mehraban or Ham-dibirih. The font file, the codepoints, the shaping
rules and the glyphs are ours. License of the result is ours to choose (MIT).

## 1. Sign inventory (from `converter/mapping.json`, MacKenzie/Pandey)

16 distinct signs. `h` and `š` are multi-sign sequences, not single signs.

| # | sign | transliteration letters | Pandey | note |
|---|------|------------------------|--------|------|
| 1 | aleph-heth | ʾ ḥ | — | two teeth |
| 2 | beth | b | 10BB6 | |
| 3 | tooth (daleth-gimel-yodh) | d g y δ | 10BB0 | the "tooth" |
| 4 | waw-nun-ayin-resh | w r n ʿ v | 10BB8 | right-joining only |
| 5 | zayin | z | 10BBB | S-zigzag |
| 6 | kaph | k | 10BBE | loop+tail |
| 7 | old kaph | γ | 10BBF | |
| 8 | lamedh | l | 10BC0 | |
| 9 | mem-qoph | m q | 10BCB | |
| 10 | pe | p f | — | descending tooth |
| 11 | sadhe | c ṣ j | 10BCF | bowl; č = sadhe + dot below bowl |
| 12 | samekh | s | — | two curled teeth |
| 13 | taw | t ṭ | 10BD0 | loop+tail |
| 14 | he | h | — | sequence mem-qoph + short waw |
| 15 | shin | š | — | sequence belly + tooth + tooth |
| 16 | ligature x1 | x | 10BD1 | x2 (χ) = 10BD2, gap in Mehraban |

Positional forms: every joining sign needs isol / init / medi / fina.
Right-joining-only signs (waw U+0631-style) need isol / fina only.
Estimated v1 glyph count: ~16 signs × ~4 forms ≈ 55 + marks (divider,
dotted tcheh, section-end, topic-end) + top ligatures ≈ **70–80 glyphs**.

## 2. Encoding — RECOMMENDATION: Pandey block, not Arabic codepoints

Book Pahlavi has no assigned Unicode block (proposed U+10BB0–10BDF, not
adopted). The existing fonts cheat by reusing Arabic codepoints — that exact
cheat caused our worst confusion (Mehraban vs Ham-dibirih assign different
signs to the same codepoint; the invalid comparison cards; the phantom ZWNJ).

Our font therefore uses **the proposed block U+10BB0–10BDF as its codepoints**
(unassigned today, so no conflict; aligned with Pandey if it is ever adopted).
Where mapping.json gives a Pandey codepoint we use it; the rest are our
provisional assignments inside the same block (documented, changeable):

| sign | codepoint | status |
|------|-----------|--------|
| tooth | U+10BB0 | Pandey |
| aleph-heth | U+10BB2 | provisional |
| pe | U+10BB4 | provisional |
| samekh | U+10BB5 | provisional |
| beth | U+10BB6 | Pandey |
| č (dotted tcheh) | U+10BB7 | provisional (sadhe + dot below bowl) |
| waw | U+10BB8 | Pandey |
| zayin | U+10BBB | Pandey |
| kaph | U+10BBE | Pandey |
| old kaph | U+10BBF | Pandey |
| lamedh | U+10BC0 | Pandey |
| mem-qoph | U+10BCB | Pandey |
| sadhe | U+10BCF | Pandey |
| taw | U+10BD0 | Pandey |
| ligature x1 | U+10BD1 | Pandey |
| ligature x2 | U+10BD2 | Pandey |
| divider (3-dot triangle) | U+10BDD | provisional |
| section-end (dots + line) | U+10BDE | provisional |
| topic-end (circle cluster) | U+10BDF | provisional |

Compatibility: the font ALSO maps U+003A → divider glyph, so existing
converter output (which emits U+003A) renders correctly. A spelling→PUA
converter is a small change to the reverse-decoder output mapping (it already
maps spelling→codepoints).

## 3. Shaping rules (our GSUB, written in .fea, compiled with feaLib)

- `isol` / `init` / `medi` / `fina`: positional substitution per sign
  (HarfBuzz applies them for RTL text automatically).
- `liga`: ligatures for the most frequent joins (see §4).
- `rlig`: required ligatures (lam-alef style sequences in our inventory).
- ZWNJ (U+200C): mapped to an EMPTY glyph (advance 0, no outline) — the
  phantom-stroke bug of Ham-dibirih must not exist in our font. ZWNJ breaks
  joins exactly like the Pārsīg reference data does.

## 4. Ligature priority — measured from our data (36,835 Pārsīg words)

Top joined bigrams (Ham-dibirih codepoints, from `frequencies.json`):

| bigram | count | note |
|--------|-------|------|
| 0642–062B | 10,567 | inside فقث (nām, šāh family) |
| 062B–0622 | 6,395 | |
| 0641–0642 | 6,245 | |
| 0635–0642 | 6,086 | |
| 0627–0627 | 5,000 | alef–alef |
| 0641–0644 | 4,631 | فلا (pad) |
| 062A–0627 | 4,611 | |
| 063A–0622 | 4,064 | |
| 0622–0627 | 3,997 | |
| 0635–062A | 3,570 | |

Top trigram 0641–0642–062B (4,723) = the opening of nām. Ligature work
starts with the top ~10 bigrams; trigrams only if a bigram ligature is not
enough. Frequency is word-driven (nām/šāh/pad dominate), so the list will be
re-checked after the first render test.

## 5. Glyph shapes — two sources, in order

- **v1 (now): outlines cleaned and normalised from the existing fonts**
  (Mehraban + Ham-dibirih), with full provenance recorded per glyph
  (source font + source glyph name). This gets a working, testable font fast.
  The font FILE, cmap, GSUB and metrics are new; only the raw outlines are
  sourced.
- **v2 (later): shapes retraced from the Madan 1911 print** — the real
  historical letterforms. Blocked on the same thing as OCR: the print word
  crops exist (104,935 in the labeling pack) but are unlabeled; tracing needs
  either labels or a segmentation pass that isolates single letters.

A genuinely hand-drawn-from-nothing glyph set (type-design work) is weeks of
work and is NOT the plan; the plan is data-driven shapes, first from the
fonts, then from the print.

## 6. First hand-drawn glyph (done in the skeleton)

The three-dot triangle divider: three circles (two above, one below),
drawn from scratch with fontTools pens — no source outline. Proof that the
drawing path works.

## 7. Milestones

1. ✅ Inventory + frequencies + design (this file) + skeleton font that loads
2. Glyph set v1: all signs × forms, outlines sourced + normalised, metrics set
3. GSUB: positional features + top-10 ligatures (feaLib)
4. Marks: divider (done), dotted tcheh, section/topic-end marks
5. Test: render Mēnōg ī Xrad line 0 with our font, compare vs reference
6. v2: print-traced outlines (needs labeling decision)

## 8. Time estimate

Skeleton + design: done in this session. Full v1 (steps 2–5): roughly 6–10
hours spread over sessions (VM replacements kill long runs; work in small
committable steps). v2 print tracing: separate time-box, after the labeling
decision.

## 9. Files

- `FONT-DESIGN.md` — this file
- `frequencies.json` — unigram/bigram counts from 36,835 Pārsīg words
- `build_font.py` — builds `AhuraPahlavi-Regular.ttf` from scratch (FontBuilder)
- `AhuraPahlavi-Regular.ttf` — the font (regenerated, never hand-edited)
