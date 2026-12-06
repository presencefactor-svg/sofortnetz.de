#!/usr/bin/env python3
"""Turn articles/<slug>.md into blog/<slug>.html and list it on the blog index and in the sitemap.

Usage:
    python3 tools/article.py articles/esim-japan-unbegrenzt.md [more.md ...]
    python3 tools/article.py --all        # rebuild every article in articles/ (e.g. after a header change)

Front matter (YAML between --- lines):
    title:        full <title>, e.g. "eSIM Japan unbegrenzt 2026 – ... | SofortNetz"
    h1:           headline on the page (default: title without " | SofortNetz")
    description:  meta description, 120–160 characters
    teaser:       one line for the blog index (default: description)
    lang:         de | en | sr | tr | mk
    date:         first publication, YYYY-MM-DD
    updated:      last real change, YYYY-MM-DD (default: date)
    image:        absolute URL of the share image (default: blog hero)
    alternates:   other language versions, e.g. {en: esim-japan-unlimited}

The page shell (header, footer, styles) comes from tools/templates/article.html, so a change there
reaches every generated article with --all.
"""
import datetime, html, json, math, pathlib, re, sys

import markdown, yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
PUBLIC = ROOT
SITE = "https://sofortnetz.de"
TEMPLATE = (ROOT / "tools/templates/article.html").read_text(encoding="utf-8")
MONTHS = {
    "de": ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"],
    "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
}
META_LINE = {
    "de": "Zuletzt aktualisiert: {d} · Lesezeit: {m} Min.",
    "en": "Last updated: {d} · Reading time: {m} min",
}


def nice_date(iso, lang):
    d = datetime.date.fromisoformat(str(iso))
    names = MONTHS.get(lang, MONTHS["en"])
    return f"{d.day}. {names[d.month - 1]} {d.year}" if lang == "de" else f"{d.day} {names[d.month - 1]} {d.year}"


def load(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m:
        sys.exit(f"{path}: missing front matter")
    meta, body = yaml.safe_load(m.group(1)), m.group(2)
    for key in ("title", "description", "lang", "date"):
        if not meta.get(key):
            sys.exit(f"{path}: front matter needs '{key}'")
    meta["slug"] = path.stem
    return meta, body


def render(meta, body):
    slug, lang = meta["slug"], meta["lang"]
    url = f"{SITE}/blog/{slug}"
    h1 = meta.get("h1") or re.sub(r"\s*\|\s*SofortNetz\s*$", "", meta["title"])
    updated = meta.get("updated") or meta["date"]
    words = len(re.findall(r"\w+", body))
    content = markdown.markdown(body, extensions=["extra", "sane_lists"])
    line = META_LINE.get(lang, META_LINE["en"]).format(d=nice_date(updated, lang), m=max(1, math.ceil(words / 200)))
    alts = dict(meta.get("alternates") or {})
    alts[lang] = slug
    hreflang = "".join(f'<link rel="alternate" hreflang="{l}" href="{SITE}/blog/{s}">' for l, s in sorted(alts.items()))
    if len(alts) > 1:
        default = alts.get("de", slug)
        hreflang += f'<link rel="alternate" hreflang="x-default" href="{SITE}/blog/{default}">'
    jsonld = json.dumps({
        "@context": "https://schema.org", "@type": "Article", "headline": h1, "url": url, "inLanguage": lang,
        "author": {"@type": "Organization", "name": "SofortNetz"},
        "publisher": {"@type": "Organization", "name": "SofortNetz", "url": SITE},
        "datePublished": str(meta["date"]), "dateModified": str(updated),
    }, ensure_ascii=False)
    e = lambda s: html.escape(str(s), quote=True)
    page = TEMPLATE
    for key, val in {
        "lang": lang, "title": e(meta["title"]), "description": e(meta["description"]), "url": url,
        "image": e(meta.get("image") or f"{SITE}/images/blog-hero.png"), "hreflang": hreflang, "jsonld": jsonld,
        "body": f"<h1>{e(h1)}</h1>\n<p>{e(line)}</p>\n{content}",
    }.items():
        page = page.replace("{{" + key + "}}", val)
    return page, h1


def list_on_index(meta, h1):
    path = PUBLIC / "blog/index.html"
    s = path.read_text(encoding="utf-8")
    slug = meta["slug"]
    card = (f'<a href="/blog/{slug}">\n      <div>{meta["lang"].upper()}</div>\n      <h2>{html.escape(h1)}</h2>\n'
            f'      <p>{html.escape(meta.get("teaser") or meta["description"])}</p>\n    </a>\n    ')
    existing = re.search(rf'<a href="/blog/{re.escape(slug)}(?:\.html)?">.*?</a>\n    ', s, re.S)
    if existing:
        s = s[:existing.start()] + card + s[existing.end():]
    else:
        # The first article card; the nav also links to /blog/, so match the card layout, not just the href.
        first = re.search(r'<a href="/blog/[^"]+">\n      <div>', s).start()
        s = s[:first] + card + s[first:]
    path.write_text(s, encoding="utf-8")


def add_to_sitemap(meta):
    path = PUBLIC / "sitemap.xml"
    s = path.read_text(encoding="utf-8")
    loc = f"{SITE}/blog/{meta['slug']}"
    updated = meta.get("updated") or meta["date"]
    entry = f"<url><loc>{loc}</loc><lastmod>{updated}</lastmod></url>"
    s = re.sub(rf"<url><loc>{re.escape(loc)}</loc>(?:<lastmod>[^<]*</lastmod>)?</url>", "", s)
    s = s.replace("</urlset>", entry + "</urlset>")
    path.write_text(s, encoding="utf-8")


def build(path):
    meta, body = load(path)
    page, h1 = render(meta, body)
    (PUBLIC / "blog" / f"{meta['slug']}.html").write_text(page, encoding="utf-8")
    list_on_index(meta, h1)
    add_to_sitemap(meta)
    print("built", f"blog/{meta['slug']}.html")


if __name__ == "__main__":
    args = sys.argv[1:]
    files = sorted((ROOT / "articles").glob("*.md")) if args == ["--all"] else [pathlib.Path(a) for a in args]
    if not files:
        sys.exit(__doc__)
    for f in files:
        build(f)
