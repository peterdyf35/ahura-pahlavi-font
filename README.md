# فونت اهورا پهلوی — Ahura Pahlavi

فونت خط پهلوی کتابی (Book Pahlavi) که از صفر ساخته می‌شود — با داده‌هایی که
داریم، نه با وصله‌زدن به فونت‌های موجود. فایل فونت، کدپوینت‌ها، قانون‌های
شکل‌گیری (shaping) و گلیف‌ها مال خود پروژه‌اند.

A Book Pahlavi font built from scratch, from the data we already have — not a
patch of an existing font. The font file, the codepoints, the shaping rules
and the glyphs belong to this project.

## وضعیت — Status

**v0.3 (۵ دسامبر ۲۰۲۶):** شکل حروف درست شد — همهٔ خطوط ۱٫۴ برابر بزرگ‌تر
شدند (Mehraban فقط ۴۲٪ em را پر می‌کرد و حروف ریز و نازک رندر می‌شدند)؛
لیگاچرهای ۱۰ اتصال پرتکرار ساخته شدند (HarfBuzz تأیید کرد: dd و aw و dw و
at و ta و st هر کدام یک گلیف می‌شوند). تست شکل‌دهی ۸/۸ و رندر خط صفر
مینوی خرد: `tools/line0-ourfont.png`.

**v0.3 (5 Dec 2026):** shape fixed — all outlines scaled 1.4x (Mehraban
filled only 42% of the em, so letters rendered small and thin); top-10
bigram ligatures built (HarfBuzz verified: dd, aw, dw, at, ta, st each
collapse to one glyph). Shaping test 8/8, line-0 render:
`tools/line0-ourfont.png`.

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

## نقشهٔ راه — Roadmap

1. ✅ موجودی + بسامد + طراحی + اسکلت فونت
2. گلیف‌های v1: همهٔ نشانه‌ها × فرم‌های موضعی (خطوط تمیز‌شده از فونت‌های
   موجود، با ثبت منبع هر گلیف)
3. قانون‌های GSUB: فرم‌های موضعی + ۱۰ لیگاچر پرتکرار (feaLib)
4. نشانه‌ها: جداکننده (انجام شد)، tcheh نقطه‌دار، پایان بخش/موضوع
5. تست: رندر خط صفر مینوی خرد با فونت خودمان، مقایسه با مرجع
6. v2: خطوط ردگیری‌شده از چاپ مدن ۱۹۱۱ (نیازمند برچسب‌گذاری)

تخمین نسخهٔ اول کامل: حدود ۶ تا ۱۰ ساعت، در چند جلسه.

## مجوّز — License

MIT — see `LICENSE`.
