#!/usr/bin/env python3
"""Agency guide (PDF, several pages) and traveller flyer (PDF, one page) in en, sr, mk.

    python3 tools/agency_guide.py          -> downloads/*.pdf

Texts: tools/agency_guide_texts.py. Layout: HTML + CSS below, printed to PDF with headless Chromium
(Playwright). Font: Fira Sans (installed on the build machine; it covers Latin and Cyrillic).
"""
import html, pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from agency_guide_texts import COUNTRIES_BALKAN, FLYER, GUIDE  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "downloads"
PARTNER_MAIL = "partners@sofortnetz.de"


def svg(name):
    s = (ROOT / "brand" / name).read_text(encoding="utf-8")
    return re.sub(r'\s(width|height)="\d+"', "", s, count=2)


CSS = """
@page { size: A4; margin: 0; }
* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; }
body { font-family: 'Fira Sans', 'DejaVu Sans', sans-serif; color: #0A1020; font-size: 10.8pt; line-height: 1.5;
       -webkit-print-color-adjust: exact; print-color-adjust: exact; }
.page { width: 210mm; height: 297mm; position: relative; overflow: hidden; page-break-after: always; }
.page:last-child { page-break-after: auto; }
.cover { background: radial-gradient(120% 80% at 85% 10%, #1E3A8A 0%, #0B1630 55%, #070D1C 100%); color: #F8FAFC; padding: 22mm 20mm; }
.cover .logo { width: 58mm; }
.cover .kicker { margin-top: 62mm; color: #7DD3FC; letter-spacing: .14em; text-transform: uppercase; font-size: 9.5pt; font-weight: 600; }
.cover h1 { font-size: 40pt; line-height: 1.05; letter-spacing: -.02em; margin: 6mm 0 7mm; font-weight: 700; }
.cover h1 em { font-style: normal; color: #38BDF8; }
.cover .sub { font-size: 14pt; line-height: 1.45; color: #C9D6EA; max-width: 140mm; }
.cover .pills { margin-top: 14mm; display: flex; gap: 3mm; flex-wrap: wrap; }
.cover .pills span { border: 1px solid #38BDF8; border-radius: 99px; padding: 2mm 4.5mm; font-size: 9.5pt; color: #E0F2FE; }
.cover .date { position: absolute; left: 20mm; bottom: 18mm; color: #8FA3BF; font-size: 9pt; }
.cover .orb { position: absolute; right: -40mm; bottom: -40mm; width: 150mm; height: 150mm; border-radius: 50%;
              border: 1.5px solid rgba(56,189,248,.35); }
.cover .orb.b { right: -20mm; bottom: -20mm; width: 110mm; height: 110mm; border-color: rgba(56,189,248,.22); }
.inner { padding: 16mm 18mm 14mm; font-size: 11pt; }
.inner .sec { margin-bottom: 8mm; }
.inner li { margin-bottom: 1.2mm; }
.head { display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #D5DEEA; padding-bottom: 3.5mm; margin-bottom: 6mm; }
.head .logo { width: 34mm; }
.head span { font-size: 8.5pt; color: #55657A; }
h2 { font-size: 15pt; margin: 0 0 2.5mm; letter-spacing: -.01em; color: #0A1020; }
body { counter-reset: sec; }
h2 b { color: #1D4ED8; font-weight: 700; margin-right: 2mm; }
h2 b::before { counter-increment: sec; content: counter(sec, decimal-leading-zero); }
.sec { margin-bottom: 7mm; break-inside: avoid; }
.sec p { margin: 0 0 2mm; }
ul { margin: 0; padding: 0; list-style: none; }
li { position: relative; padding-left: 6mm; margin: 0 0 1.6mm; }
li::before { content: ""; position: absolute; left: 0; top: 2.1mm; width: 2.2mm; height: 2.2mm; border-radius: 50%; background: #38BDF8; }
ol { margin: 0; padding: 0; list-style: none; counter-reset: s; }
ol li { counter-increment: s; padding-left: 9mm; margin-bottom: 2.4mm; }
ol li::before { content: counter(s); background: #1D4ED8; color: #fff; width: 6mm; height: 6mm; top: .2mm; font-size: 8.5pt;
                font-weight: 700; display: flex; align-items: center; justify-content: center; }
.note { font-size: 9pt; color: #55657A; margin-top: 2mm; }
.example { background: #EEF4FF; border: 1px solid #C7D7F5; border-radius: 4mm; padding: 6mm 7mm; }
.example table { width: 100%; border-collapse: collapse; margin-top: 3mm; }
.example td { padding: 2.2mm 0; border-bottom: 1px solid #D5E1F7; }
.example td:last-child { text-align: right; font-weight: 700; white-space: nowrap; padding-left: 4mm; }
.example tr:last-child td { border-bottom: 0; color: #047857; font-size: 12pt; }
.cols { display: grid; grid-template-columns: 1fr 1fr; gap: 9mm; }
.cols .sec { margin-bottom: 6mm; }
.faq .q { font-weight: 700; margin-top: 2mm; }
.faq .a { margin: .6mm 0 0; color: #26354A; }
.offer { background: linear-gradient(150deg, #13254D, #0A1020); color: #F8FAFC; border-radius: 5mm; padding: 6.5mm 8mm; break-inside: avoid; }
.bonus { border: 1.5px dashed #38BDF8; border-radius: 4mm; padding: 5mm 7mm; background: #F3F9FF; }
.bonus h2 { color: #1D4ED8; }
.offer h2 { color: #F8FAFC; }
.offer li { color: #DCE6F2; }
.offer .cta { margin-top: 5mm; padding-top: 4.5mm; border-top: 1px solid rgba(255,255,255,.15); display: flex; gap: 6mm; align-items: baseline; flex-wrap: wrap; }
.offer .cta span { color: #9FB5D1; }
.offer .cta a { color: #7DD3FC; text-decoration: none; font-weight: 700; font-size: 12pt; }
.legal { font-size: 8pt; color: #8A97A8; margin-top: 5mm; }
/* flyer */
.flyer { padding: 18mm 18mm 14mm; }
.flyer .top { display: flex; justify-content: space-between; align-items: center; }
.flyer .top .logo { width: 40mm; }
.flyer h1 { font-size: 30pt; line-height: 1.1; margin: 14mm 0 3mm; letter-spacing: -.02em; }
.flyer h1 em { font-style: normal; color: #1D4ED8; }
.flyer .intro { font-size: 13pt; color: #26354A; margin: 0 0 8mm; }
.flyer .agency { display: grid; grid-template-columns: 1fr 1fr; gap: 8mm; border: 1.5px dashed #9FB5D1; border-radius: 4mm; padding: 6mm 7mm; margin-bottom: 9mm; }
.flyer .agency div { font-size: 9pt; color: #55657A; }
.flyer .agency div i { display: block; border-bottom: 1px solid #9FB5D1; height: 9mm; }
.step { display: grid; grid-template-columns: 14mm 1fr; gap: 5mm; margin-bottom: 7mm; break-inside: avoid; }
.step .n { width: 14mm; height: 14mm; border-radius: 4mm; background: linear-gradient(135deg, #3B82F6, #1D4ED8); color: #fff;
           font-size: 18pt; font-weight: 700; display: flex; align-items: center; justify-content: center; }
.step h3 { margin: 1mm 0 2mm; font-size: 14pt; }
.step li { font-size: 11pt; }
.flyer .support { position: absolute; left: 18mm; right: 18mm; bottom: 14mm; border-top: 1px solid #D5DEEA; padding-top: 4mm;
                  display: flex; justify-content: space-between; font-size: 9.5pt; color: #55657A; }
"""


def e(s):
    return html.escape(s, quote=False)


def bullets(items, ordered=False):
    tag = "ol" if ordered else "ul"
    return f"<{tag}>" + "".join(f"<li>{e(i)}</li>" for i in items) + f"</{tag}>"


def guide_html(lang, t):
    logo_dark_bg, logo_light_bg = svg("sofortnetz-logo-dark.svg"), svg("sofortnetz-logo.svg")
    title = e(t["title"]).replace("eSIM", "<em>eSIM</em>", 1)
    pills = "".join(f"<span>{e(x)}</span>" for x in t["offer"][:3])
    head = f'<div class="head"><div class="logo">{logo_light_bg}</div><span>{e(t["doc_title"])}</span></div>'
    n = 0

    def sec(h, p, items, note=None, ordered=False):
        nonlocal n
        n += 1
        body = (f"<p>{e(p)}</p>" if p else "") + bullets(items, ordered) + (f'<p class="note">{e(note)}</p>' if note else "")
        return f'<div class="sec"><h2><b></b>{e(h)}</h2>{body}</div>'

    s1 = [sec(h, p, it) for h, p, it in t["sections"]]
    rows = "".join(f"<tr><td>{e(a)}</td><td>{e(b)}</td></tr>" for a, b in t["example_rows"])
    n += 1
    example = (f'<div class="sec example"><h2><b></b>{e(t["example_title"])}</h2>'
               f'<p>{e(t["example_intro"].format(countries=COUNTRIES_BALKAN[lang]))}</p><table>{rows}</table>'
               f'<p class="note">{e(t["example_note"])}</p></div>')
    s2 = [sec(h, p, it, note, ordered=(i == 1)) for i, (h, p, it, note) in enumerate(t["sections2"])]
    s2a, s2b = "".join(s2[:2]), "".join(s2[2:])
    n += 1
    faq = (f'<div class="sec faq"><h2><b></b>{e(t["faq_title"])}</h2>'
           + "".join(f'<p class="q">{e(q)}</p><p class="a">{e(a)}</p>' for q, a in t["faq"]) + "</div>")
    bonus = f'<div class="sec bonus"><h2>{e(t["bonus_title"])}</h2><p>{e(t["bonus_text"])}</p></div>'
    offer = (f'<div class="offer"><h2>{e(t["offer_title"])}</h2>{bullets(t["offer"])}'
             f'<div class="cta"><span>{e(t["cta"])}</span><a href="mailto:{PARTNER_MAIL}">{PARTNER_MAIL}</a>'
             f'<a href="https://{t["contact_url"]}/">{e(t["contact_url"])}</a></div></div>'
             f'<p class="legal">SofortNetz · Factory Direct LTD · 124 City Road, London EC1V 2NX, UK · Company no. 11974972</p>')
    return f"""<!doctype html><html lang="{'sr-Latn' if lang == 'sr' else lang}"><head><meta charset="utf-8"><title>{e(t['doc_title'])}</title><style>{CSS}</style></head><body>
<section class="page cover"><div class="orb"></div><div class="orb b"></div><div class="logo">{logo_dark_bg}</div>
<div class="kicker">{e(t['kicker'])}</div><h1>{title}</h1><div class="sub">{e(t['subtitle'])}</div><div class="pills">{pills}</div>
<div class="date">{e(t['date'])}</div></section>
<section class="page inner">{head}{s1[0]}{s1[1]}{example}</section>
<section class="page inner">{head}{s1[2]}{s2a}{s2b}</section>
<section class="page inner">{head}{faq}{bonus}{offer}</section>
</body></html>"""


def flyer_html(lang, t):
    logo = svg("sofortnetz-logo.svg")
    title = e(t["title"]).replace("eSIM", "<em>eSIM</em>", 1)
    steps = "".join(f'<div class="step"><div class="n">{i}</div><div><h3>{e(h)}</h3>{bullets(items)}</div></div>'
                    for i, (h, items) in enumerate(t["steps"], 1))
    return f"""<!doctype html><html lang="{'sr-Latn' if lang == 'sr' else lang}"><head><meta charset="utf-8"><title>{e(t['title'])}</title><style>{CSS}</style></head><body>
<section class="page flyer"><div class="top"><div class="logo">{logo}</div></div>
<h1>{title}</h1><p class="intro">{e(t['intro'])}</p>
<div class="agency"><div>{e(t['agency'])}<i></i></div><div>{e(t['contact'])}<i></i></div></div>
{steps}
<div class="support"><span>{e(t['support'])}</span><span>sofortnetz.de</span></div></section>
</body></html>"""


def main():
    from playwright.sync_api import sync_playwright
    OUT.mkdir(exist_ok=True)
    jobs = [(GUIDE[l]["file"], guide_html(l, GUIDE[l])) for l in GUIDE] + [(FLYER[l]["file"], flyer_html(l, FLYER[l])) for l in FLYER]
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page()
        for name, doc in jobs:
            pg.set_content(doc, wait_until="load")
            pg.pdf(path=str(OUT / name), format="A4", print_background=True, margin={"top": "0", "bottom": "0", "left": "0", "right": "0"})
            print("wrote downloads/" + name)
        b.close()


if __name__ == "__main__":
    main()
