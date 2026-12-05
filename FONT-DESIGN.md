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
| ī (two-dot word) | U+10BB1 | provisional (hand-drawn, NOT the divider) |
| aleph-heth | U+10BB2 | provisional |
| belly (first of š) | U+10BB3 | provisional |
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

Positional forms are done with explicit `calt` chaining rules (three
lookups: MEDIAL → INITIAL → FINAL), NOT with the standard
`isol`/`init`/`medi`/`fina` features. Reason (verified by experiment,
HarfBuzz 15.0.0, 5 Dec 2026): the standard features are applied by
HarfBuzz's Arabic shaper, which needs Unicode Joining_Type — PUA
codepoints have none, so the features would never fire. And chaining rules
are evaluated by HarfBuzz in **VISUAL order** for RTL text whose script is
not `arab` (proved: a ligature rule `sub a b by X` fires in LTR but NOT in
RTL under script DFLT/latn; under script=arab it fires in logical order).
Our PUA codepoints have no Unicode script, so browsers assign no `arab`
script — the calt rules are therefore written for visual order: in the
visual buffer [R, G, L] (R = logical-next, L = logical-prev), G connects
to R iff G is dual-joining and R joins backward, and G connects to L iff L
is dual-joining and G joins backward. The context classes @B (joins
backward) and @F (joins forward) are form-aware, so a neighbour already
substituted by an earlier lookup still matches.

- `liga`: ligatures for the most frequent joins (see §4) — built in v0.3
  for the top-10 real joins (init+fina forms only, so they fire in 2-letter
  words and at word edges; middle pairs stay .medi and do not ligate yet).
  Composed from the .init/.fina outlines (B.fina at natural position,
  A.init shifted right by adv(B.fina)); rules written in visual order,
  after calt — verified with HarfBuzz (dd, aw, dw, at, ta, st all collapse
  to one glyph; ud → tooth + lig_aleph_waw).
- `rlig`: required ligatures — not yet built.
- ZWNJ (U+200C): mapped to an EMPTY glyph (advance 0, no outline) — the
  phantom-stroke bug of Ham-dibirih must not exist in our font. ZWNJ breaks
  joins exactly like the Pārsīg reference data does.

**Caveat (honest):** engines that evaluate chaining in LOGICAL order
(DirectWrite on Windows, CoreText on Mac) will mirror init/fina. There is
no order-independent way to express init vs fina with chaining rules; the
arabic-shaper path needs Unicode joining properties, which PUA codepoints
do not have. If this ever matters, the fallback is a separate codepoint
per positional form (pre-shaped, like Arabic Presentation Forms) — which
works identically in every engine but makes text form-dependent.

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

- **v1 (now): outlines cleaned and normalised from Mehraban** (56 glyphs:
  14 signs × forms + belly + lig.x1/x2), with full provenance recorded per
  glyph in `data/provenance.json` (source font + source glyph name). The
  font FILE, cmap, GSUB and metrics are new; only the raw outlines are
  sourced. **License note:** Mehraban's license is disputed (repo LICENSE
  says GPL-3.0, the font name table says CC BY-ND 4.0) — the Mehraban font
  FILE is never committed to this repo; the build reads a local copy
  (`MEHRABAN_PATH`). Ham-dibirih was not used (license unknown). The
  built TTF contains Mehraban-derived outlines, so the license question
  still applies to it until v2 replaces the outlines.
- **v2 (started in v0.4): shapes traced from the Madan 1911 print** — the
  real historical letterforms. Tooling: `tools/trace_print.py` (marching
  squares + Douglas-Peucker + quadratic smoothing, numpy+PIL only — no
  cv2/potrace on this machine). First traced letter: the **tooth (d/g/y)**,
  from Book VI p.7 line 1 word 7 — a clean isolated U-bowl. Measured:
  print bowl aspect **1.30** (wide shallow U) vs Mehraban's hook **0.78**
  (tall narrow) — the shape difference is real, not a rendering artifact.
  The traced outline (18 quadratic segments, `tools/traced_tooth.json`)
  replaces all 4 tooth forms (isolated/init/medi/fina, with thin
  baseline tails drawn as rectangles); HarfBuzz shaping still 8/8 and
  the tooth ligatures re-compose from the traced forms. Blocked on the
  same thing as OCR for the rest: tracing needs a clean isolated
  occurrence of each letter, which needs either labels or a segmentation
  pass that isolates single letters.

A genuinely hand-drawn-from-nothing glyph set (type-design work) is weeks of
work and is NOT the plan; the plan is data-driven shapes, first from the
fonts, then from the print.

## 6. Hand-drawn glyphs (done)

- The three-dot triangle divider: three circles (two above, one below),
  drawn from scratch with fontTools pens — no source outline. Proof that the
  drawing path works.
- The word ī: two dots stacked vertically (the mark the Pārsīg Text writes
  as ':' in Ham-dibirih) — drawn from scratch, NOT the divider.
- The dotted tcheh: Mehraban sadhe outline + a dot circle below the bowl
  (dot centre computed from the sadhe bounds) — the print has the dot,
  Mehraban's tcheh U+0686 does not.

## 7. Milestones

1. ✅ Inventory + frequencies + design (this file) + skeleton font that loads
2. ✅ Glyph set v1: all signs × forms, outlines sourced + normalised, metrics set
   (56 Mehraban glyphs, 74 glyphs total in v0.3 incl. 10 ligatures)
3. ✅ GSUB: positional features via calt (feaLib) + top-10 ligatures (v0.3)
4. ✅ Marks: divider (done), dotted tcheh (done), ī (done), section/topic-end
   marks (placeholders with codepoints, shapes TBD)
5. ✅ Test: render Mēnōg ī Xrad line 0 with our font, compare vs reference
   (`tools/line0-ourfont.png` — words join correctly; HarfBuzz test 8/8;
   v0.3: outlines scaled 1.4x + ligatures, card re-rendered;
   v0.4: tooth traced from the Madan print, card re-rendered)
6. v2: print-traced outlines (started in v0.4 with the tooth; waw, aleph,
   mem next — each needs a clean isolated occurrence in the print)

## 8. Time estimate

Skeleton + design: done in this session. Full v1 (steps 2–5): roughly 6–10
hours spread over sessions (VM replacements kill long runs; work in small
committable steps). v2 print tracing: separate time-box, after the labeling
decision.

## 9. Shape work — v0.3 (5 Dec 2026, after the user's "the shape isn't right")

Diagnosis (measured, not guessed): Mehraban's outlines fill only ~42% of
the em (body height 416/1000), so at the same font-size our letters render
small and thin next to the Pārsīg reference — whose Ham-dibirih glyphs are
drawn ~1.5x oversize (reh spans 2376/2048 units). The medial forms are NOT
collapsed in height (tooth.medi is 416 high, same as isolated) — the
"weak when joined" look is the run of narrow medial hooks, not a height
problem.

Fixes in v0.3:
1. **Global scale 1.4x** on every outline + advance (about the origin, so
   the baseline stays fixed); ascent 1190, descent −770. Strokes get
   thicker in absolute pixels at the same font-size.
2. **Top-10 bigram ligatures** (from the 4,415 v5-hybrid spellings; only
   pairs where the first sign is dual-joining count — waw-first pairs are
   NOT joins since waw is right-joining only). Verified with HarfBuzz.

Still open: ligatures for middle pairs (.medi/.medi — they don't fire yet);
the real letterforms (v2 print tracing from Madan 1911) — the only fix for
the Mehraban-vs-print shape difference (print tooth is a U bowl, Mehraban's
is a hook); section.end/topic.end glyph shapes (still empty placeholders).

## 10. Shape work — v0.4 (5 Dec 2026, after the user's "the letters still don't look similar")

The v0.3 fixes (scale + ligatures) were not enough — the letters still
don't look like the print. Measured proof: the print's tooth is a wide
shallow U-bowl (aspect 1.30); Mehraban's tooth is a tall narrow hook
(aspect 0.78). No scale or ligature can fix a different letterform — only
tracing the print can.

v0.4 traces the tooth from the Madan 1911 print (Book VI, p.7, first
Pahlavi line, word 7 — a clean isolated U-bowl, rendered at 600 DPI).
Pipeline: `tools/trace_print.py` — threshold → marching-squares contour
→ Douglas-Peucker → quadratic Béziers (18 segments, saved in
`tools/traced_tooth.json`). All 4 tooth forms rebuilt from the traced bowl
(+ thin baseline tails for the joining forms); shaping tests still 8/8;
tooth ligatures re-compose from the traced forms.

Honest state: only the tooth is traced so far. The other letters (aleph,
waw, mem, pe, …) are still Mehraban, so words now mix a bold print tooth
with thin Mehraban strokes. Next: trace waw, aleph and mem the same way —
each needs a clean isolated occurrence in the print.

## 11. Files

- `FONT-DESIGN.md` — this file
- `frequencies.json` — unigram/bigram counts from 36,835 Pārsīg words
- `build_font.py` — builds `AhuraPahlavi-Regular.ttf` from scratch (FontBuilder)
- `import_glyphs.py` — imports Mehraban outlines + joining table (SIGNS/JOINING)
- `data/signs.json` — sign inventory + codepoints (regenerate: `data/build_signs.py`)
- `data/provenance.json` — per-glyph outline source (regenerated by the build)
- `tools/render_line0.py` — line-0 comparison card (reference vs our font)
- `tools/trace_print.py` — traces letter outlines from the Madan print
  (marching squares + Douglas-Peucker + quadratics)
- `tools/traced_tooth.json` — the traced tooth outline (18 segments, font coords)
- `AhuraPahlavi-Regular.ttf` — the font (regenerated, never hand-edited)
