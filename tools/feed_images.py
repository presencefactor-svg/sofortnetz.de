#!/usr/bin/env python3
"""Product images for the Google feed and the purchase dialog: images/esim/<slug>.jpg, 1000x1000.
Reads the plan list from functions/api/google-feed.xml.js. Needs Playwright (Chromium). Run from the repo root.
No prices, discounts or slogans on the images: Google rejects promotional text."""
import re, base64, pathlib
from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'images/esim'
src = (ROOT / 'functions/api/google-feed.xml.js').read_text()
slugs = re.findall(r"'([A-Z0-9-]+_\d+_\d+)'", src.split('PLANS = [')[1].split('];')[0])
def b64(path, mime): return f'data:{mime};base64,' + base64.b64encode((ROOT / path).read_bytes()).decode()
def flag(c):
    f = next((ROOT / 'images/flags').glob(c + '.*'))
    return b64(f.relative_to(ROOT), 'image/svg+xml' if f.suffix == '.svg' else 'image/png')
REGION = {'DE': ('Deutschland', ['de']), 'EU-33': ('Europa', ['eu']),
          'BALK-11': ('Balkan', ['si', 'hr', 'ba', 'rs', 'me', 'mk', 'al', 'gr', 'bg', 'ro', 'tr'])}
font, logo = b64('fonts/figtree-latin.woff2', 'font/woff2'), b64('brand/sofortnetz-logo-dark.svg', 'image/svg+xml')
def html(slug):
    code, gb, days = slug.split('_'); name, flags = REGION[code]
    fl = ''.join(f'<img src="{flag(f)}">' for f in flags)
    return f'''<style>@font-face{{font-family:F;src:url({font});font-weight:300 900}}
*{{box-sizing:border-box;margin:0}}body{{width:1000px;height:1000px;background:linear-gradient(160deg,#F4F8FD,#DCE8F7);font-family:F;display:grid;place-items:center}}
.c{{position:relative;width:600px;height:860px;border-radius:46px;color:#fff;padding:52px;background:linear-gradient(155deg,#17306F,#0A1020 75%);clip-path:polygon(0 0,calc(100% - 120px) 0,100% 120px,100% 100%,0 100%)}}
.w{{filter:drop-shadow(0 28px 34px rgba(16,36,84,.32))}}.logo{{width:300px;display:block}}
.chip{{width:128px;height:98px;margin-top:62px;border-radius:20px;background:linear-gradient(135deg,#F2D68A,#C99A3B);position:relative}}
.chip:before{{content:"";position:absolute;inset:0;background:linear-gradient(#8a6720,#8a6720) 42px 0/3px 100% no-repeat,linear-gradient(#8a6720,#8a6720) 83px 0/3px 100% no-repeat,linear-gradient(#8a6720,#8a6720) 0 48px/100% 3px no-repeat;opacity:.6}}
.e{{position:absolute;left:206px;top:214px;font-size:58px;font-weight:700;color:#38BDF8}}
.g{{font-size:176px;font-weight:800;letter-spacing:-.045em;line-height:1;margin-top:66px;white-space:nowrap}}.g span{{font-size:84px;letter-spacing:0;margin-left:16px}}
.d{{font-size:54px;font-weight:600;color:#BFD6F5;margin-top:8px}}
.f{{position:absolute;left:52px;right:52px;bottom:52px}}.n{{font-size:62px;font-weight:700;margin-bottom:22px}}
.fl{{display:flex;gap:7px;height:{76 if len(flags) == 1 else 28}px}}.fl img{{height:100%;width:{'auto' if len(flags) == 1 else '38px'};border-radius:{10 if len(flags) == 1 else 4}px;object-fit:cover}}</style>
<div class="w"><div class="c"><img class="logo" src="{logo}"><div class="chip"></div><div class="e">eSIM</div>
<div class="g">{gb}<span>GB</span></div><div class="d">{days} Tage</div><div class="f"><div class="n">{name}</div><div class="fl">{fl}</div></div></div></div>'''
OUT.mkdir(parents=True, exist_ok=True)
with sync_playwright() as p:
    b = p.chromium.launch(); page = b.new_page(viewport={'width': 1000, 'height': 1000})
    for s in slugs:
        page.set_content(html(s)); page.evaluate('document.fonts.ready')
        page.wait_for_timeout(80)
        page.screenshot(path=str(OUT / (s.lower() + '.jpg')), type='jpeg', quality=88)
    b.close()
print(len(slugs), 'images')
