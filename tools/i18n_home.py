#!/usr/bin/env python3
"""Build the language homepages (en/, tr/, sr/, mk/, pl/) from the German homepage index.html.

Usage:
    python3 tools/i18n_home.py            build all languages
    python3 tools/i18n_home.py --strings  print every text of index.html that needs a translation

The German index.html is the master: structure, sections, prices and links are copied 1:1.
Texts come from tools/i18n/<lang>.json, a map "German text" -> "translation" (exact text, with
whitespace collapsed). A text that is missing from a language file stops the build and is listed,
so a new German section is never published half-translated. Texts that stay the same in every
language (brand names, codes, numbers) are listed in tools/i18n/keep.json.

After this, run python3 tools/article.py: it fills the "Neu im Ratgeber" widget of every homepage
with the articles in that page's language.
"""
import html, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
LANGS = ["en", "tr", "sr", "mk", "pl"]
NAMES = {"de": "Deutsch", "en": "English", "tr": "Türkçe", "sr": "Srpski", "mk": "Македонски", "pl": "Polski"}
HOME = {"de": "/", "en": "/en/", "tr": "/tr/", "sr": "/sr/", "mk": "/mk/", "pl": "/pl/"}
DE_GUIDE = {"en": "/blog/best-esim-germany-2026", "tr": "/blog/almanya-en-iyi-esim-2026", "sr": "/blog/najbolja-esim-nemacka-2026",
            "mk": "/blog/najdobra-esim-germaniija-2026", "pl": "/blog/najlepsza-esim-niemcy-2026"}
ATTRS = ("alt", "title", "aria-label", "placeholder")
WIDGET = re.compile(r"(<!--blog-widget:start-->).*?(<!--blog-widget:end-->)", re.S)
LETTER = re.compile(r"[A-Za-zÄÖÜäöüß]")

def norm(s):
    return " ".join(s.split())

def split_tokens(src):
    """Tags, comments, script/style blocks and text, in order."""
    return re.findall(r"<script\b.*?</script>|<style\b.*?</style>|<!--.*?-->|<[^>]+>|[^<]+", src, re.S)

def texts(src):
    out = []
    for tok in split_tokens(WIDGET.sub(r"\1\2", src)):
        if tok.startswith("<script") or tok.startswith("<style") or tok.startswith("<!--"):
            continue
        if tok.startswith("<"):
            for name, val in re.findall(r'\s([a-z-]+)="([^"]*)"', tok):
                v = norm(html.unescape(val))
                if (name in ATTRS or (name == "content" and re.search(r'name="description"|property="og:(title|description)"', tok))) and LETTER.search(v):
                    out.append(v)
        else:
            v = norm(html.unescape(tok))
            if LETTER.search(v):
                out.append(v)
    seen, uniq = set(), []
    for v in out:
        if v not in seen:
            seen.add(v); uniq.append(v)
    return uniq

def translate(src, lang, table, keep):
    missing = []
    def tr(v):
        if v in table: return table[v]
        if v in keep: return v
        missing.append(v); return v
    out = []
    for tok in split_tokens(WIDGET.sub(r"\1\2", src)):
        if tok.startswith("<script") or tok.startswith("<style") or tok.startswith("<!--"):
            out.append(tok); continue
        if tok.startswith("<"):
            def attr(m):
                name, val = m.group(1), m.group(2)
                v = norm(html.unescape(val))
                is_meta = name == "content" and re.search(r'name="description"|property="og:(title|description)"', tok)
                if (name in ATTRS or is_meta) and LETTER.search(v):
                    return f' {name}="{html.escape(tr(v), quote=True)}"'
                return m.group(0)
            out.append(re.sub(r'\s([a-z-]+)="([^"]*)"', attr, tok))
        else:
            v = norm(html.unescape(tok))
            if not LETTER.search(v):
                out.append(tok); continue
            lead = tok[:len(tok) - len(tok.lstrip())]; trail = tok[len(tok.rstrip()):]
            out.append(lead + html.escape(tr(v), quote=False) + trail)
    page = "".join(out)
    # page language, own address, own home links
    page = page.replace('<html lang="de">', f'<html lang="{lang}">', 1)
    page = page.replace('<link rel="canonical" href="https://sofortnetz.de/">', f'<link rel="canonical" href="https://sofortnetz.de{HOME[lang]}">', 1)
    page = page.replace('<meta property="og:url" content="https://sofortnetz.de/">', f'<meta property="og:url" content="https://sofortnetz.de{HOME[lang]}">', 1)
    page = page.replace('<a class="logo" href="/"', f'<a class="logo" href="{HOME[lang]}"')
    # footer link to the B2B page of this language (built by tools/b2b.py)
    page = page.replace('<a href="/reisebueros/">', f'<a href="{B2B[lang]}">')
    # links to the page with the number plans (built by tools/nummer.py)
    page = page.replace('href="/esim-mit-nummer/"', f'href="{NUM[lang]}"')
    # "best eSIM for Germany" comparison in this page's language (story beste-esim-deutschland)
    page = page.replace('href="/blog/beste-esim-deutschland-2026"', f'href="{DE_GUIDE[lang]}"')
    # language menu: current language plain, the others as links
    menu = "".join(f'<a href="https://sofortnetz.de{HOME[l]}" hreflang="{l}" lang="{l}">{NAMES[l]} ↗</a>' if l != lang else f'<a href="{HOME[l]}" aria-current="page">{NAMES[l]}</a>' for l in ["de"] + LANGS)
    page, n = re.subn(r'<details class="languages"><summary>[^<]*</summary><div>.*?</div></details>',
                      f'<details class="languages"><summary>{lang.upper()} ⌄</summary><div>{menu}</div></details>', page, count=1, flags=re.S)
    if n != 1:
        sys.exit("language menu not found in index.html")
    return page, sorted(set(missing))

NUM = {"en": "/en/esim-with-number/", "tr": "/tr/numarali-esim/", "sr": "/sr/esim-sa-brojem/",
       "mk": "/mk/esim-so-broj/", "pl": "/pl/esim-z-numerem/"}

B2B = {"en": "/en/travel-agencies/", "tr": "/tr/seyahat-acenteleri/", "sr": "/sr/turisticke-agencije/",
       "mk": "/mk/turisticki-agencii/", "pl": "/pl/biura-podrozy/"}

def main():
    src = (ROOT / "index.html").read_text(encoding="utf-8")
    if "--strings" in sys.argv:
        print(json.dumps(texts(src), ensure_ascii=False, indent=1)); return
    keep = set(json.loads((ROOT / "tools/i18n/keep.json").read_text(encoding="utf-8")))
    failed = False
    for lang in LANGS:
        table = json.loads((ROOT / f"tools/i18n/{lang}.json").read_text(encoding="utf-8"))
        page, missing = translate(src, lang, table, keep)
        if missing:
            failed = True
            print(f"{lang}: {len(missing)} text(s) without translation:")
            for m in missing: print("   ", m)
            continue
        (ROOT / lang).mkdir(exist_ok=True)
        (ROOT / lang / "index.html").write_text(page, encoding="utf-8")
        print(f"{lang}/index.html written")
    if failed:
        sys.exit(1)

if __name__ == "__main__":
    main()
