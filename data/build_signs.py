#!/usr/bin/env python3
"""Regenerate data/signs.json from converter/mapping.json + import_glyphs.SIGNS.
Run from the project root:  python3 data/build_signs.py"""
import json
import sys
from collections import defaultdict

sys.path.insert(0, "/home/hatch/workspace/pahlavi-font")
from import_glyphs import SIGNS

MAPPING = "/home/hatch/workspace/Sasanian_Middle_Persian_Corpus/18_Raw_Pahlavi_Script/converter/mapping.json"
NAME_MAP = {
    'aleph-heth': 'aleph',
    'beth': 'beth',
    'tooth (daleth-gimel-yodh)': 'tooth',
    'tooth (gimel variant)': 'tooth',
    'waw-nun-ayin-resh': 'waw',
    'zayin': 'zayin',
    'kaph': 'kaph',
    'old kaph': 'oldkaph',
    'lamedh': 'lamedh',
    'mem-qoph': 'mem',
    'pe': 'pe',
    'sadhe': 'sadhe',
    'samekh (two curled teeth, precomposed)': 'samekh',
    'taw': 'taw',
    'ligature x1': 'lig.x1',
}
mapping = json.load(open(MAPPING))
groups = defaultdict(list)
for letter, info in mapping['consonants'].items():
    groups[info['sign']].append(letter)
cp_of = {name: cps for name, cps in SIGNS.items()}
out = {"note": "Sign inventory derived from converter/mapping.json (MacKenzie/Pandey). Codepoints are OUR provisional assignments in the Pandey block U+10BB0-10BDF (see FONT-DESIGN.md).",
       "signs": []}
for sign, letters in sorted(groups.items()):
    gname = NAME_MAP.get(sign)
    entry = {"sign": sign, "transliteration": sorted(letters)}
    if gname and gname in cp_of:
        entry["glyph"] = gname
        entry["codepoints"] = [f"U+{c:04X}" for c in cp_of[gname]]
    elif sign.startswith('he '):
        entry["glyph"] = None; entry["sequence"] = ["mem", "waw"]
        entry["note"] = "multi-sign sequence, no single codepoint"
    elif sign.startswith('shin '):
        entry["glyph"] = None; entry["sequence"] = ["belly", "tooth", "tooth"]
        entry["note"] = "multi-sign sequence; 'belly' has its own codepoint U+10BB3 (provisional)"
    else:
        entry["glyph"] = gname; entry["note"] = "no codepoint assigned yet"
    out["signs"].append(entry)
out["marks"] = [
    {"glyph": "i", "codepoints": ["U+10BB1"], "note": "the word ī — two dots stacked (provisional codepoint); NOT the divider"},
    {"glyph": "divider", "codepoints": ["U+10BDD", "U+003A"], "note": "three-dot triangle sentence-end mark (verified in Madan 1911 print); U+003A kept for converter compatibility"},
    {"glyph": "section.end", "codepoints": ["U+10BDE"], "note": "three dots + line, larger section end"},
    {"glyph": "topic.end", "codepoints": ["U+10BDF"], "note": "cluster of small circles, topic/Q-A end"},
    {"glyph": "tcheh.dot", "codepoints": ["U+10BB7"], "note": "c with a dot below the bowl (print has it, Mehraban tcheh U+0686 does not)"},
]
out["ligature_priority"] = json.load(open('frequencies.json'))['bigrams']
json.dump(out, open('data/signs.json', 'w'), ensure_ascii=False, indent=1)
print('signs:', len(out['signs']), 'marks:', len(out['marks']))
