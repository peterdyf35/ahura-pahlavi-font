# فونت اهورا پهلوی — Ahura Pahlavi | Book Pahlavi Font

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Status: v0.4](https://img.shields.io/badge/Status-v0.4-green.svg)](#)
[![Script: Book Pahlavi](https://img.shields.io/badge/Script-Book_Pahlavi-blue.svg)](#)

فونت خط پهلوی کتابی (Book Pahlavi) که از صفر ساخته می‌شود — با داده‌هایی که
داریم، نه با وصله‌زدن به فونت‌های موجود. فایل فونت، کدپوینت‌ها، قانون‌های
شکل‌گیری (shaping) و گلیف‌ها مال خود پروژه‌اند.

A Book Pahlavi font built from scratch, from the data we already have — not a
patch of an existing font. The font file, the codepoints, the shaping rules
and the glyphs belong to this project.

> **Keywords:** Book Pahlavi font, Pahlavi font, Middle Persian font, Parsig font, Pārsīg font, Sasanian script, فونت پهلوی, فونت فارسی میانه, خط پهلوی کتابی, Ahura Pahlavi, Pandey block, U+10BB0, Pahlavi Unicode.

## فهرست — Contents

- [وضعیت — Status](#وضعیت--status)
- [چرا از صفر؟ — Why from scratch?](#چرا-از-صفر--why-from-scratch)
- [داده‌ها — Data](#دادهها--data)
- [ساخت — Build](#ساخت--build)
- [فایل‌ها — Files](#فایلها--files)
- [نقشهٔ راه — Roadmap](#نقشهٔ-راه--roadmap)
- [پروژه‌های مرتبط — Related projects](#پروژههای-مرتبط--related-projects)
- [مجوّز — License](#مجوّز--license)

## وضعیت — Status

**v0.4 (۵ دسامبر ۲۰۲۶):** اولین حرف از روی چاپ مدن ردگیری شد — دندان
(d/g/y) حالا کاسهٔ U پهن و گرد چاپ است، نه قلاب نازک Mehraban (نسبت
۱٫۳۰ در برابر ۰٫۷۸). ابزار ردگیری `tools/trace_print.py` ساخته شد
(marching squares + Douglas-Peucker + منحنی‌های درجه ۲). تست شکل‌دهی
۸/۸ هنوز درسته و رندر خط صفر: `tools/line0-ourfont.png`. فعلاً فقط دندان
ردگیری شده — بقیهٔ حروف هنوز Mehraban‌اند.

**v0.4 (5 Dec 2026):** first letter traced from the Madan print — the
tooth (d/g/y) is now the print's wide round U-bowl, not Mehraban's thin
hook (aspect 1.30 vs 0.78). Tracing tool `tools/trace_print.py` built
(marching squares + Douglas-Peucker + quadratics). Shaping test 8/8,
line-0 render: `tools/line0-ourfont.png`. Only the tooth is traced so
far — the rest is still Mehraban.

**یافتهٔ مهم:** برای متن راست‌به‌چپ با اسکریپت غیرعربی، HarfBuzz قانون‌های
GSUB را به ترتیب بصری ارزیابی می‌کند — قانون‌های ما برای همین ترتیب نوشته
شده‌اند (جزئیات در `FONT-DESIGN.md` §۳). موتورهای DirectWrite/CoreText
ممکن است init/fina را برعکس بگیرند — محدودیت ثبت‌شده است.

## چرا از صفر؟ — Why from scratch?

فونت‌های موجود خط پهلوی را روی کدپوینت‌های عربی سوار کرده‌اند — و همان تقلب
باعث بدترین سردرگمی ما شد: Mehraban و Ham-dibirih به یک کدپوینت، نشانه‌های
متفاوت می‌دهند؛ مقایسهٔ رندرها نامعتبر شد؛ نیم‌فاصله در یک فونت خط اضافه
می‌کشد. این فونت از بلوک پیشنهادی Pandey ‏(U+10BB0–U+10BDF) استفاده می‌کند —
هنوز در یونیکد ثبت نشده، پس تداخلی ندارد.

Existing fonts map Book Pahlavi onto Arabic codepoints — the exact cheat that
caused our worst confusion (Mehraban vs Ham-dibirih assign different signs to
the same codepoint; comparison cards became invalid; ZWNJ draws a phantom
stroke in one font). This font uses the proposed Pandey block U+10BB0–10BDF,
unassigned in Unicode, so there is no collision.

## داده‌ها — Data

- `data/signs.json` — موجودی ۱۶ نشانهٔ متمایز (از `mapping.json` مبدل،
  مکنزی/Pandey) + کدپوینت‌های provisional ما + نشانه‌های چندحرفی (h ،š) +
  اولویت لیگاچر.
- `frequencies.json` — بسامد تک‌حرفی و دوحرفی از ۳۶٬۸۳۵ واژهٔ پایگاه پارسیگ
  (پرتکرارترین اتصال: 0642–062B با ۱۰٬۵۶۷ بار، ابتدای nām).
- `FONT-DESIGN.md` — سند طراحی کامل: موجودی، رمزگذاری، قانون‌های GSUB،
  اولویت لیگاچر، منبع شکل‌ها، مرحله‌ها، تخمین زمانی.

## ساخت — Build

```sh
pip install fontTools
python3 build_font.py   # -> AhuraPahlavi-Regular.ttf (regenerated, never hand-edited)
```

## فایل‌ها — Files

| file | what |
|------|------|
| `build_font.py` | سازندهٔ فونت (FontBuilder + fontTools) |
| `AhuraPahlavi-Regular.ttf` | فونت ساخته‌شده |
| `FONT-DESIGN.md` | سند طراحی |
| `data/signs.json` | موجودی نشانه‌ها + کدپوینت‌ها |
| `frequencies.json` | بسامدهای پارسیگ |
| `divider-proof.svg` / `.png` | اثبات تصویری اولین گلیف دست‌ساز |
| `tools/trace_print.py` | ردگیری حروف از چاپ مدن ۱۹۱۱ |
| `tools/render_line0.py` | رندر خط صفر مینوی خرد با فونت خودمان |

## نقشهٔ راه — Roadmap

1. ✅ موجودی + بسامد + طراحی + اسکلت فونت
2. گلیف‌های v1: همهٔ نشانه‌ها × فرم‌های موضعی (خطوط تمیز‌شده از فونت‌های
   موجود، با ثبت منبع هر گلیف)
3. قانون‌های GSUB: فرم‌های موضعی + ۱۰ لیگاچر پرتکرار (feaLib)
4. نشانه‌ها: جداکننده (انجام شد)، tcheh نقطه‌دار، پایان بخش/موضوع
5. تست: رندر خط صفر مینوی خرد با فونت خودمان، مقایسه با مرجع
6. v2: خطوط ردگیری‌شده از چاپ مدن ۱۹۱۱ (نیازمند برچسب‌گذاری)

تخمین نسخهٔ اول کامل: حدود ۶ تا ۱۰ ساعت، در چند جلسه.

## پروژه‌های مرتبط — Related projects

- **Sasanian Middle Persian Corpus** — پیکرهٔ دیجیتال فارسی میانهٔ ساسانی (داده و مبدل این فونت از آن می‌آید): https://github.com/peterdyf35/sasanian-middle-persian-corpus
- **Pahlavi Reverse Decoder** — مدل seq2seq از املا به کدپوینت‌های Ham-dibirih: https://github.com/peterdyf35/pahlavi-reverse-decoder

## مجوّز — License

MIT — see `LICENSE`.
