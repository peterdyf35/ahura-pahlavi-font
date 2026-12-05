#!/usr/bin/env python3
"""Render the line-0 comparison card: Pārsīg reference (Ham-dibirih) on top,
our Ahura Pahlavi render (from the v5-hybrid spellings) below, numbered 1-37.
Also renders a glyph showcase (all base signs + marks) for visual checking.
Usage: python3 tools/render_line0.py  ->  tools/line0-ourfont.png/.html"""
import base64
import json
import subprocess

ROOT = "/home/hatch/workspace/pahlavi-font"


def b64(path):
    return base64.b64encode(open(path, "rb").read()).decode()


def word_row(words, cls, start=1):
    cells = []
    for i, w in enumerate(words, start):
        cells.append(f'<span class="w"><span class="n">{i}</span><span class="{cls}">{w}</span></span>')
    return " ".join(cells)


def main():
    pua = json.load(open(f"{ROOT}/tools/line0_pua.json"))
    ref = json.load(open(f"{ROOT}/tools/line0_ref.json"))
    assert len(pua) == len(ref) == 37
    our_b64 = b64(f"{ROOT}/AhuraPahlavi-Regular.ttf")
    ham_b64 = b64("/home/hatch/workspace/Sasanian_Middle_Persian_Corpus/18_Raw_Pahlavi_Script/grading/mxk0/Ham-dib2.ttf")
    rows = [(0, 10), (10, 20), (20, 30), (30, 37)]
    blocks = []
    for a, b in rows:
        blocks.append(f"""
<div class="row">
  <div class="lab">مرجع (پارسیگ)</div>
  <div class="line" dir="rtl">{word_row(ref[a:b], "ham", a + 1)}</div>
  <div class="lab">فونت ما (اهورا پهلوی)</div>
  <div class="line" dir="rtl">{word_row(pua[a:b], "our", a + 1)}</div>
</div>""")
    # showcase: every base sign + marks, isolated + in a word
    showcase = [
        ("tooth", "\U00010bb0"), ("ī", "\U00010bb1"), ("aleph", "\U00010bb2"),
        ("belly", "\U00010bb3"), ("pe", "\U00010bb4"), ("samekh", "\U00010bb5"),
        ("beth", "\U00010bb6"), ("tcheh.dot", "\U00010bb7"), ("waw", "\U00010bb8"),
        ("zayin", "\U00010bbb"), ("kaph", "\U00010bbe"), ("oldkaph", "\U00010bbf"),
        ("lamedh", "\U00010bc0"), ("mem", "\U00010bcb"), ("sadhe", "\U00010bcf"),
        ("taw", "\U00010bd0"), ("lig.x1", "\U00010bd1"), ("lig.x2", "\U00010bd2"),
        ("divider", "\U00010bdd"), ("section.end", "\U00010bde"), ("topic.end", "\U00010bdf"),
    ]
    show_cells = "".join(
        f'<span class="sc"><span class="sg our">{ch}</span><span class="sl">{name}</span></span>'
        for name, ch in showcase
    )
    html = f"""<!DOCTYPE html><html lang="fa"><head><meta charset="utf-8"><style>
@font-face {{ font-family: 'Ahura'; src: url(data:font/ttf;base64,{our_b64}) format('truetype'); }}
@font-face {{ font-family: 'Ham'; src: url(data:font/ttf;base64,{ham_b64}) format('truetype'); }}
body {{ margin: 0; background: #fdf6ec; color: #222; font-family: sans-serif; }}
h1 {{ font-size: 20px; margin: 14px 20px 4px; }}
.sub {{ font-size: 13px; color: #666; margin: 0 20px 14px; }}
.row {{ margin: 0 20px 18px; padding: 12px 14px; background: #fff; border: 1px solid #e5dcc8; border-radius: 8px; }}
.lab {{ font-size: 12px; color: #888; margin: 2px 0 4px; }}
.line {{ font-size: 36px; line-height: 1.5; }}
.w {{ display: inline-block; text-align: center; margin: 0 6px; vertical-align: top; }}
.n {{ display: block; font-size: 11px; color: #b00; }}
.ham {{ font-family: 'Ham'; }}
.our {{ font-family: 'Ahura'; color: #1a4d8f; }}
.show {{ margin: 0 20px 18px; padding: 12px 14px; background: #fff; border: 1px solid #e5dcc8; border-radius: 8px; }}
.sc {{ display: inline-block; text-align: center; margin: 4px 10px; vertical-align: top; }}
.sg {{ font-size: 40px; display: block; }}
.sl {{ font-size: 11px; color: #666; display: block; }}
</style></head><body>
<h1>مینوی خرد، مقدمه، سطر ۰ — فونت اهورا پهلوی v0.2</h1>
<p class="sub">بالا: مرجع پارسیگ (Ham-dibirih). پایین: رندر ما از املاهای هیبرید v5 (۲۴/۳۷ در مدل معکوس). شماره‌ها ۱ تا ۳۷.</p>
{''.join(blocks)}
<div class="show"><div class="lab">نشانه‌های پایه (ایزوله) + نشانه‌ها</div>{show_cells}</div>
</body></html>"""
    open(f"{ROOT}/tools/line0-ourfont.html", "w").write(html)
    subprocess.run([
        "/home/hatch/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome",
        "--headless", "--disable-gpu", "--no-sandbox",
        "--screenshot=" + f"{ROOT}/tools/line0-ourfont.png",
        "--window-size=1400,1750",
        "file://" + f"{ROOT}/tools/line0-ourfont.html",
    ], check=True)
    print("wrote tools/line0-ourfont.png")


if __name__ == "__main__":
    main()
