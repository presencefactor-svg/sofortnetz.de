#!/usr/bin/env python3
"""Build the whole blog from the sources in articles/.

Usage:
    python3 tools/article.py

Every run rebuilds everything, because one new article changes several pages:
    blog/<slug>.html          every article
    blog/index.html           the magazine front page (further pages in blog/seite/<n>/)
    blog/feed.xml, feed-en.xml  RSS feeds (German, English)
    sitemap.xml               the /blog/ entries, with lastmod and image
    index.html                the "Neu im Ratgeber" widget between the blog-widget markers

Sources: articles/<slug>.md (Markdown) or articles/<slug>.html (ready HTML body), each starting
with front matter between --- lines:
    title:        full <title>, e.g. "eSIM Japan unbegrenzt 2026 – ... | SofortNetz"
    h1:           headline on the page (default: title without " | SofortNetz")
    description:  meta description, 120–160 characters
    teaser:       one or two sentences for cards and the line under the headline (default: description)
    lang:         de | en | tr | sr | mk | pl
    date:         first publication, YYYY-MM-DD
    updated:      last real change, YYYY-MM-DD (default: date)
    category:     vergleich | reiseziele | staedte | arbeiten | ratgeber (default: ratgeber)
    story:        same value in every language version of one article (default: the slug).
                  Versions of one story share a card on the front page and link to each other (hreflang).
    cover:        name of the cover picture, images/blog/<cover>.jpg (1200×675) and <cover>-640.jpg.
                  Default: the story name. Without a file the article gets images/blog/placeholder.jpg.
    cover_alt:    alt text of the cover (default: the headline)
    cover_caption: optional line under the cover
    draft: true   page is built with noindex and a short notice, and is left out of the front page,
                  feeds and sitemap. For articles that have no text yet.

Pictures inside an article: ![alt text](/images/blog/file.png "optional caption").
The page shell is tools/templates/page.html, the styles are in /blog.css.
"""
import datetime, html, json, math, pathlib, re, sys
from urllib.parse import quote
from zoneinfo import ZoneInfo

import markdown, yaml

try:
    from PIL import Image
except ImportError:  # sizes then fall back to the cover convention
    Image = None

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://sofortnetz.de"
SHELL = (ROOT / "tools/templates/page.html").read_text(encoding="utf-8")
CSS_VERSION = "20261207a"
PER_PAGE = 24          # stories on one front page
WIDGET_STORIES = 6     # stories in the homepage widget
LANG_ORDER = ["de", "en", "tr", "sr", "mk", "pl"]
MAIN_LANGS = ("de", "en")  # a story needs one of these to lead the front page or show on other languages' homepages
LANG_NAME = {"de": "Deutsch", "en": "English", "tr": "Türkçe", "sr": "Srpski", "mk": "Македонски", "pl": "Polski"}
OG_LOCALE = {"de": "de_DE", "en": "en_US", "tr": "tr_TR", "sr": "sr_RS", "mk": "mk_MK", "pl": "pl_PL"}
MONTHS = {
    "de": ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober", "November", "Dezember"],
    "en": ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"],
    "tr": ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"],
    "sr": ["januar", "februar", "mart", "april", "maj", "jun", "jul", "avgust", "septembar", "oktobar", "novembar", "decembar"],
    "mk": ["јануари", "февруари", "март", "април", "мај", "јуни", "јули", "август", "септември", "октомври", "ноември", "декември"],
    "pl": ["stycznia", "lutego", "marca", "kwietnia", "maja", "czerwca", "lipca", "sierpnia", "września", "października", "listopada", "grudnia"],
}
CATEGORY = {
    "vergleich": {"de": "Vergleich", "en": "Comparison", "tr": "Karşılaştırma", "sr": "Poređenje", "mk": "Споредба", "pl": "Porównanie"},
    "reiseziele": {"de": "Reiseziele", "en": "Destinations", "tr": "Destinasyonlar", "sr": "Destinacije", "mk": "Дестинации", "pl": "Kierunki"},
    "staedte": {"de": "Städte", "en": "Cities", "tr": "Şehirler", "sr": "Gradovi", "mk": "Градови", "pl": "Miasta"},
    "arbeiten": {"de": "Arbeiten & Reisen", "en": "Work & Travel", "tr": "Çalışma & Seyahat", "sr": "Posao i putovanja", "mk": "Работа и патување", "pl": "Praca i podróże"},
    "ratgeber": {"de": "Ratgeber", "en": "Guide", "tr": "Rehber", "sr": "Vodič", "mk": "Водич", "pl": "Poradnik"},
}
T = {  # texts around the article, per language
    "de": dict(home="Startseite", blog="Ratgeber", published="Veröffentlicht", updated="Aktualisiert", read="{m} Min. Lesezeit",
               by="Von der SofortNetz Redaktion", toc="Inhalt", also="Diesen Artikel gibt es auch auf", share="Teilen", copy="Link kopieren", copied="Kopiert",
               related="Weiterlesen", cta_h="Schon unterwegs? In 3 Minuten online.", cta_p="eSIM auswählen, bezahlen, QR-Code per E-Mail erhalten. Ohne Vertrag, ohne App.",
               cta_b="eSIM finden", about_h="SofortNetz Redaktion", about_p="Wir verkaufen eSIM-Datenpakete für über 200 Reiseziele und schreiben hier über das, was wir täglich sehen: Tarife, Netze und die Einrichtung. Preise prüfen wir vor jeder Veröffentlichung; wo wir vergleichen, nennen wir die Quelle.",
               draft="Dieser Artikel wird gerade überarbeitet und erscheint in Kürze neu.", draft_b="Zu den Deutschland-Tarifen", all="Alle Artikel"),
    "en": dict(home="Home", blog="Guides", published="Published", updated="Updated", read="{m} min read",
               by="By the SofortNetz editorial team", toc="Contents", also="This article is also available in", share="Share", copy="Copy link", copied="Copied",
               related="Keep reading", cta_h="Already on the move? Online in 3 minutes.", cta_p="Choose an eSIM, pay, get your QR code by email. No contract, no app.",
               cta_b="Find your eSIM", about_h="SofortNetz editorial team", about_p="We sell eSIM data plans for more than 200 destinations and write here about what we see every day: plans, networks and setup. We check prices before publishing; where we compare, we name the source.",
               draft="This article is being revised and will be back shortly.", draft_b="See Germany plans", all="All articles"),
    "tr": dict(home="Ana sayfa", blog="Rehber", published="Yayınlandı", updated="Güncellendi", read="{m} dk okuma",
               by="SofortNetz editör ekibi", toc="İçindekiler", also="Bu yazının diğer dilleri", share="Paylaş", copy="Bağlantıyı kopyala", copied="Kopyalandı",
               related="Okumaya devam et", cta_h="Yolda mısın? 3 dakikada çevrimiçi.", cta_p="eSIM seç, öde, QR kodunu e-postayla al. Sözleşme yok, uygulama yok.",
               cta_b="eSIM bul", about_h="SofortNetz editör ekibi", about_p="200'den fazla destinasyon için eSIM veri paketleri satıyoruz ve burada her gün gördüklerimizi yazıyoruz: tarifeler, şebekeler ve kurulum. Fiyatları yayından önce kontrol ediyoruz; karşılaştırma yaptığımızda kaynağı belirtiyoruz.",
               draft="Bu yazı güncelleniyor ve yakında yeniden yayınlanacak.", draft_b="Almanya tarifeleri", all="Tüm yazılar"),
    "sr": dict(home="Početna", blog="Vodič", published="Objavljeno", updated="Ažurirano", read="{m} min čitanja",
               by="Redakcija SofortNetz", toc="Sadržaj", also="Ovaj članak postoji i na", share="Podeli", copy="Kopiraj link", copied="Kopirano",
               related="Pročitaj još", cta_h="Već si na putu? Online za 3 minuta.", cta_p="Izaberi eSIM, plati i dobij QR kod e-mailom. Bez ugovora, bez aplikacije.",
               cta_b="Pronađi eSIM", about_h="Redakcija SofortNetz", about_p="Prodajemo eSIM pakete podataka za više od 200 destinacija i ovde pišemo o onome što svakodnevno vidimo: paketi, mreže i podešavanje. Cene proveravamo pre objave; kada poredimo, navodimo izvor.",
               draft="Ovaj članak se trenutno prerađuje i uskoro će ponovo biti objavljen.", draft_b="Paketi za Nemačku", all="Svi članci"),
    "mk": dict(home="Почетна", blog="Водич", published="Објавено", updated="Ажурирано", read="{m} мин читање",
               by="Редакција на SofortNetz", toc="Содржина", also="Оваа статија ја има и на", share="Сподели", copy="Копирај линк", copied="Копирано",
               related="Прочитај повеќе", cta_h="Веќе си на пат? Онлајн за 3 минути.", cta_p="Избери eSIM, плати и добиј QR-код по е-пошта. Без договор, без апликација.",
               cta_b="Најди eSIM", about_h="Редакција на SofortNetz", about_p="Продаваме eSIM пакети за повеќе од 200 дестинации и овде пишуваме за она што го гледаме секој ден: тарифи, мрежи и поставување. Цените ги проверуваме пред објава; кога споредуваме, го наведуваме изворот.",
               draft="Оваа статија се преработува и наскоро повторно ќе биде објавена.", draft_b="Тарифи за Германија", all="Сите статии"),
    "pl": dict(home="Strona główna", blog="Poradnik", published="Opublikowano", updated="Zaktualizowano", read="{m} min czytania",
               by="Redakcja SofortNetz", toc="Spis treści", also="Ten artykuł jest też dostępny w wersji", share="Udostępnij", copy="Kopiuj link", copied="Skopiowano",
               related="Czytaj dalej", cta_h="Już w drodze? Online w 3 minuty.", cta_p="Wybierz eSIM, zapłać i odbierz kod QR e-mailem. Bez umowy, bez aplikacji.",
               cta_b="Znajdź eSIM", about_h="Redakcja SofortNetz", about_p="Sprzedajemy pakiety danych eSIM na ponad 200 kierunków i piszemy tu o tym, co widzimy na co dzień: taryfy, sieci i konfiguracja. Ceny sprawdzamy przed publikacją; gdy porównujemy, podajemy źródło.",
               draft="Ten artykuł jest właśnie aktualizowany i wkrótce pojawi się ponownie.", draft_b="Pakiety na Niemcy", all="Wszystkie artykuły"),
}
PLANS_URL = {"de": "/tarife/", "en": "/tarife/", "tr": "/tarife/", "sr": "/tarife/", "mk": "/tarife/", "pl": "/tarife/"}
DESTINATIONS = [("Deutschland", "/esim/deutschland/"), ("Europa", "/esim/europa/"), ("Türkei", "/esim/tuerkei/"), ("USA", "/esim/usa/"),
                ("Schweiz", "/esim/schweiz/"), ("Spanien", "/esim/spanien/"), ("Thailand", "/esim/thailand/"), ("Bosnien & Herzegowina", "/esim/bosnien-herzegowina/")]

e = lambda s: html.escape(str(s), quote=True)


def nice_date(iso, lang):
    d = datetime.date.fromisoformat(str(iso))
    month = MONTHS.get(lang, MONTHS["en"])[d.month - 1]
    return f"{d.day}. {month} {d.year}" if lang in ("de", "sr") else f"{d.day} {month} {d.year}"


def iso_time(iso):
    """Publication dates are days; give them a fixed morning hour in German time for feeds and structured data."""
    d = datetime.date.fromisoformat(str(iso))
    return datetime.datetime(d.year, d.month, d.day, 8, 0, tzinfo=ZoneInfo("Europe/Berlin"))


def image_size(url, default=(1200, 675)):
    path = ROOT / url.lstrip("/")
    if Image and path.exists() and path.suffix != ".svg":
        with Image.open(path) as im:
            return im.size
    return default


# ---------------------------------------------------------------- sources

def load(path):
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    if not m:
        sys.exit(f"{path}: missing front matter")
    a, body = yaml.safe_load(m.group(1)), m.group(2)
    for key in ("title", "description", "lang", "date"):
        if not a.get(key):
            sys.exit(f"{path}: front matter needs '{key}'")
    a["slug"] = path.stem
    a["url"] = f"/blog/{a['slug']}"
    a["date"], a["updated"] = str(a["date"]), str(a.get("updated") or a["date"])
    a["h1"] = a.get("h1") or re.sub(r"\s*\|\s*SofortNetz\s*$", "", a["title"])
    a["teaser"] = a.get("teaser") or a["description"]
    a["story"] = a.get("story") or a["slug"]
    a["category"] = a.get("category") or "ratgeber"
    if a["category"] not in CATEGORY:
        sys.exit(f"{path}: unknown category '{a['category']}'")
    a["draft"] = bool(a.get("draft"))
    content = markdown.markdown(body, extensions=["extra", "sane_lists"]) if path.suffix == ".md" else body
    a["words"] = len(re.findall(r"\w+", re.sub(r"<[^>]+>", " ", content)))
    a["minutes"] = max(1, math.ceil(a["words"] / 200))
    a["content"], a["toc"] = polish(content)
    cover = a.get("cover") or a["story"]
    if not (ROOT / f"images/blog/{cover}.jpg").exists():
        if not a["draft"]:
            print(f"  note: no images/blog/{cover}.jpg – {a['slug']} uses the placeholder")
        cover = "placeholder"
    a["cover"] = f"/images/blog/{cover}.jpg"
    a["cover_small"] = f"/images/blog/{cover}-640.jpg" if (ROOT / f"images/blog/{cover}-640.jpg").exists() else a["cover"]
    a["cover_alt"] = a.get("cover_alt") or a["h1"]
    a["faq"] = faq_pairs(a["content"]) if a.get("faq") else []
    return a


def faq_pairs(content):
    """Question/answer pairs for FAQPage data: every h3 ending in '?' with the paragraphs that follow it."""
    pairs = []
    for q, body in re.findall(r"<h3[^>]*>(.*?\?)</h3>(.*?)(?=<h[23][ >]|$)", content, re.S):
        answer = " ".join(re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", html.unescape(x))).strip() for x in re.findall(r"<p>(.*?)</p>", body, re.S))
        if answer:
            pairs.append((html.unescape(re.sub(r"<[^>]+>", "", q)).strip(), answer))
    return pairs


def polish(content):
    """Anchors on h2 for the table of contents, scrollable tables, figures, a button for a closing link."""
    toc, used = [], set()

    def heading(m):
        text = re.sub(r"<[^>]+>", "", m.group(2)).strip()
        anchor = re.sub(r"[^\w]+", "-", text.lower(), flags=re.U).strip("-") or "abschnitt"
        while anchor in used:
            anchor += "-2"
        used.add(anchor)
        toc.append((anchor, text))
        return f'<h2 id="{anchor}"{m.group(1)}>{m.group(2)}</h2>'

    content = re.sub(r"<h2(?![^>]*\bid=)([^>]*)>(.*?)</h2>", heading, content, flags=re.S)
    content = re.sub(r"<table>", '<div class="table-wrap"><table>', content).replace("</table>", "</table></div>")

    def figure(m):
        attrs = dict(re.findall(r'(\w+)="([^"]*)"', m.group(1)))
        w, h = image_size(attrs.get("src", ""), default=(1200, 675))
        cap = f"<figcaption>{attrs['title']}</figcaption>" if attrs.get("title") else ""
        return (f'<figure class="post-figure"><img src="{attrs.get("src", "")}" alt="{attrs.get("alt", "")}" width="{w}" height="{h}" '
                f'loading="lazy" decoding="async">{cap}</figure>')

    content = re.sub(r"<p>\s*<img ([^>]*?)\s*/?>\s*</p>", figure, content)
    # A last paragraph that is nothing but a link is the article's call to action.
    content = re.sub(r'<p>\s*<a ([^>]*)>([^<]*)</a>\s*</p>\s*$', r'<p class="post-action"><a class="button green" \1>\2</a></p>', content.strip())
    return content, toc


def load_all():
    files = sorted(p for p in (ROOT / "articles").iterdir() if p.suffix in (".md", ".html") and p.name != "README.md")
    articles = [load(p) for p in files]
    stories = {}
    for a in articles:
        if a["lang"] in stories.setdefault(a["story"], {}):
            sys.exit(f"story '{a['story']}' has two '{a['lang']}' versions")
        stories[a["story"]][a["lang"]] = a
    for a in articles:
        a["versions"] = stories[a["story"]]
    return articles, stories


def primary(versions):
    return next(versions[l] for l in LANG_ORDER if l in versions)


def story_list(stories):
    """One entry per story (its main language version), newest first; drafts are left out."""
    live = [primary({l: a for l, a in v.items() if not a["draft"]}) for v in stories.values() if any(not a["draft"] for a in v.values())]
    live.sort(key=lambda a: (a["date"], a["updated"], a["words"], a["slug"]), reverse=True)
    # Stories that exist only in a language other than German or English follow the rest,
    # so the German front page never opens with a headline its readers cannot read.
    return sorted(live, key=lambda a: a["lang"] not in MAIN_LANGS)


# ---------------------------------------------------------------- shared pieces

def shell(lang, head, main, skip="Zum Inhalt"):
    page = SHELL
    for key, val in {"lang": lang, "head": head, "main": main, "skip": skip, "css": CSS_VERSION}.items():
        page = page.replace("{{" + key + "}}", val)
    return page


def head_tags(*, title, description, url, image, og_type, lang, extra=""):
    w, h = image_size(image)
    return (f'<title>{e(title)}</title><meta name="description" content="{e(description)}">'
            f'<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1">'
            f'<link rel="canonical" href="{SITE}{url}">{extra}'
            f'<meta property="og:site_name" content="SofortNetz"><meta property="og:type" content="{og_type}">'
            f'<meta property="og:locale" content="{OG_LOCALE.get(lang, "de_DE")}">'
            f'<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(description)}">'
            f'<meta property="og:url" content="{SITE}{url}"><meta property="og:image" content="{SITE}{image}">'
            f'<meta property="og:image:width" content="{w}"><meta property="og:image:height" content="{h}">'
            f'<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(title)}">'
            f'<meta name="twitter:description" content="{e(description)}"><meta name="twitter:image" content="{SITE}{image}">'
            f'<link rel="alternate" type="application/rss+xml" title="SofortNetz Ratgeber" href="{SITE}/blog/feed.xml">')


def ld(data):
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/") + "</script>"


PUBLISHER = {"@type": "Organization", "@id": f"{SITE}/#organization", "name": "SofortNetz", "url": f"{SITE}/",
             "logo": {"@type": "ImageObject", "url": f"{SITE}/brand/sofortnetz-logo.png", "width": 1036, "height": 224}}


def picture(a, *, sizes, eager=False, cls=""):
    w, h = image_size(a["cover"])
    srcset = f'{a["cover_small"]} 640w, {a["cover"]} {w}w' if a["cover_small"] != a["cover"] else ""
    load_attr = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<img{" class=" + chr(34) + cls + chr(34) if cls else ""} src="{a["cover"]}"'
            + (f' srcset="{srcset}" sizes="{sizes}"' if srcset else "")
            + f' alt="{e(a["cover_alt"])}" width="{w}" height="{h}" {load_attr} decoding="async">')


def lang_pills(a, current=True):
    """Links to the language versions of a story, the given one first."""
    out = []
    for l in LANG_ORDER:
        v = a["versions"].get(l)
        if not v or v["draft"]:
            continue
        if v is a:
            if current:
                out.append(f'<span class="pill-lang is-current" lang="{l}">{l.upper()}</span>')
        else:
            out.append(f'<a class="pill-lang" href="{v["url"]}" hreflang="{l}" lang="{l}" title="{e(v["h1"])}">{l.upper()}</a>')
    return "".join(out)


def card(a, *, level="h3", cls="", sizes="(max-width:700px) 100vw, 400px", eager=False, teaser=True):
    cat = CATEGORY[a["category"]][a["lang"]]
    pills = lang_pills(a)
    return (f'<article class="card {cls}" data-cat="{a["category"]}" lang="{a["lang"]}">'
            f'<div class="card-media">{picture(a, sizes=sizes, eager=eager)}</div>'
            f'<div class="card-body"><p class="card-meta"><span class="card-cat">{e(cat)}</span>'
            f'<time datetime="{a["date"]}">{nice_date(a["date"], a["lang"])}</time></p>'
            f'<{level} class="card-title"><a href="{a["url"]}">{e(a["h1"])}</a></{level}>'
            + (f'<p class="card-teaser">{e(a["teaser"])}</p>' if teaser else "")
            + f'<p class="card-foot"><span>{T[a["lang"]]["read"].format(m=a["minutes"])}</span>'
            + (f'<span class="card-langs">{pills}</span>' if sum(not v["draft"] for v in a["versions"].values()) > 1 else "")
            + '</p></div></article>')


# ---------------------------------------------------------------- article page

def related(a, stories, n=3):
    picks = []
    for s in story_list(stories):
        if s["story"] == a["story"]:
            continue
        live = {l: v for l, v in s["versions"].items() if not v["draft"]}
        picks.append(live.get(a["lang"]) or s)
    picks.sort(key=lambda r: (r["lang"] != a["lang"], r["category"] != a["category"]))
    return picks[:n]


def article_page(a, stories):
    lang, t = a["lang"], T[a["lang"]]
    url, full = a["url"], SITE + a["url"]
    live = {l: v for l, v in a["versions"].items() if not v["draft"]}
    hreflang = ""
    if not a["draft"]:
        hreflang = "".join(f'<link rel="alternate" hreflang="{l}" href="{SITE}{v["url"]}">' for l, v in sorted(live.items()))
        hreflang += f'<link rel="alternate" hreflang="x-default" href="{SITE}{primary(live)["url"]}">'
    cat = CATEGORY[a["category"]][lang]
    published, modified = iso_time(a["date"]).isoformat(), iso_time(a["updated"]).isoformat()
    w, h = image_size(a["cover"])
    head = head_tags(title=a["title"], description=a["description"], url=url, image=a["cover"], og_type="article", lang=lang,
                     extra=hreflang + f'<meta property="article:published_time" content="{published}">'
                           f'<meta property="article:modified_time" content="{modified}"><meta property="article:section" content="{e(cat)}">'
                           f'<meta name="author" content="SofortNetz">')
    if a["draft"]:
        head = head.replace("index,follow,max-image-preview:large", "noindex,follow,max-image-preview:large")
    crumbs = [(t["home"], "/"), (t["blog"], "/blog/"), (a["h1"], url)]
    head += ld({"@context": "https://schema.org", "@graph": [
        {"@type": "BlogPosting", "@id": full + "#article", "mainEntityOfPage": {"@type": "WebPage", "@id": full},
         "headline": a["h1"][:110], "description": a["description"], "inLanguage": lang, "articleSection": cat,
         "image": {"@type": "ImageObject", "url": SITE + a["cover"], "width": w, "height": h},
         "datePublished": published, "dateModified": modified, "wordCount": a["words"],
         "author": {"@type": "Organization", "@id": f"{SITE}/#organization", "name": "SofortNetz", "url": f"{SITE}/"},
         "publisher": PUBLISHER, "isAccessibleForFree": True},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": name, "item": SITE + href} for i, (name, href) in enumerate(crumbs)]},
    ] + ([{"@type": "FAQPage", "@id": full + "#faq", "inLanguage": lang, "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": ans}} for q, ans in a["faq"]]}] if a.get("faq") else [])})

    dates = f'<span>{t["published"]} <time datetime="{a["date"]}">{nice_date(a["date"], lang)}</time></span>'
    if a["updated"] != a["date"]:
        dates += f'<span>{t["updated"]} <time datetime="{a["updated"]}">{nice_date(a["updated"], lang)}</time></span>'
    others = lang_pills(a, current=False)
    toc = "".join(f'<li><a href="#{anchor}">{e(text)}</a></li>' for anchor, text in a["toc"])
    q_url, q_text = quote(full, safe=""), quote(a["h1"], safe="")
    share = (f'<div class="share" aria-label="{t["share"]}"><span>{t["share"]}</span>'
             f'<a href="https://wa.me/?text={q_text}%20{q_url}" target="_blank" rel="noopener nofollow" aria-label="WhatsApp">WhatsApp</a>'
             f'<a href="https://www.facebook.com/sharer/sharer.php?u={q_url}" target="_blank" rel="noopener nofollow" aria-label="Facebook">Facebook</a>'
             f'<a href="https://x.com/intent/post?url={q_url}&amp;text={q_text}" target="_blank" rel="noopener nofollow" aria-label="X">X</a>'
             f'<a href="mailto:?subject={q_text}&amp;body={q_url}" aria-label="E-Mail">E-Mail</a>'
             f'<button type="button" data-copy="{full}" data-done="{t["copied"]}">{t["copy"]}</button></div>')
    cta = (f'<aside class="post-cta"><p class="eyebrow">SOFORTNETZ</p><p class="post-cta-title">{t["cta_h"]}</p><p>{t["cta_p"]}</p>'
           f'<a class="button green" href="{PLANS_URL[lang]}">{t["cta_b"]} <span>↗</span></a></aside>')
    if a["draft"]:
        body = f'<p class="post-draft">{t["draft"]}</p><p class="post-action"><a class="button green" href="/esim/deutschland/">{t["draft_b"]}</a></p>'
    else:
        body = a["content"]
    rel = "" if a["draft"] else "".join(card(r, sizes="(max-width:700px) 100vw, 380px") for r in related(a, stories))
    caption = f'<figcaption>{e(a["cover_caption"])}</figcaption>' if a.get("cover_caption") else ""

    main = (
        f'<article class="post" lang="{lang}">'
        f'<header class="post-head wrap">'
        f'<nav class="crumbs" aria-label="Breadcrumb"><a href="/">{t["home"]}</a><span aria-hidden="true">›</span><a href="/blog/">{t["blog"]}</a>'
        f'<span aria-hidden="true">›</span><span aria-current="page">{e(cat)}</span></nav>'
        f'<p class="eyebrow post-cat">{e(cat).upper()}</p><h1>{e(a["h1"])}</h1>'
        f'<p class="post-lead">{e(a["teaser"])}</p>'
        f'<div class="post-meta"><span class="post-author"><i class="brandmark" aria-hidden="true">↗</i>{t["by"]}</span>{dates}'
        f'<span>{t["read"].format(m=a["minutes"])}</span></div>'
        + (f'<p class="post-langs">{t["also"]}: {others}</p>' if others and not a["draft"] else "")
        + '</header>'
        + ("" if a["draft"] else f'<figure class="post-cover wrap">{picture(a, sizes="(max-width:1256px) 100vw, 1180px", eager=True)}{caption}</figure>')
        + '<div class="post-layout wrap">'
        + (f'<aside class="post-side"><details class="post-toc" open><summary>{t["toc"]}</summary><ol>{toc}</ol></details>{cta}</aside>' if toc and not a["draft"] else '<aside class="post-side">' + cta + '</aside>')
        + f'<div class="post-main"><div class="post-body">\n{body}\n</div>'
        + ("" if a["draft"] else share
           + f'<section class="post-about"><i class="brandmark" aria-hidden="true">↗</i><div><h2>{t["about_h"]}</h2><p>{t["about_p"]} '
             f'<a href="/impressum/">Impressum</a> · <a href="mailto:support@sofortnetz.de">support@sofortnetz.de</a></p></div></section>')
        + '</div></div></article>'
        + (f'<section class="post-related wrap" lang="{lang}"><div class="section-heading"><h2>{t["related"]}</h2>'
           f'<a class="text-link" href="/blog/">{t["all"]} ↗</a></div><div class="card-grid">{rel}</div></section>' if rel else "")
        + COPY_SCRIPT
    )
    return shell(lang, head, main)


COPY_SCRIPT = ('<script>document.querySelectorAll("[data-copy]").forEach(function(b){b.addEventListener("click",function(){'
               'navigator.clipboard&&navigator.clipboard.writeText(b.dataset.copy).then(function(){var t=b.textContent;'
               'b.textContent=b.dataset.done;setTimeout(function(){b.textContent=t},1800)})})});'
               'if(window.matchMedia("(max-width:980px)").matches){var d=document.querySelector(".post-toc");d&&d.removeAttribute("open")}</script>')


# ---------------------------------------------------------------- front page

def index_pages(stories):
    items = story_list(stories)
    pages = [items[i:i + PER_PAGE] for i in range(0, len(items), PER_PAGE)] or [[]]
    out = {}
    for n, chunk in enumerate(pages, 1):
        url = "/blog/" if n == 1 else f"/blog/seite/{n}/"
        out["blog/index.html" if n == 1 else f"blog/seite/{n}/index.html"] = index_page(chunk, n, len(pages), url, items)
    return out


def index_page(chunk, n, total, url, all_items):
    title = "eSIM Ratgeber & News 2026 – Vergleiche, Reiseziele, Tipps | SofortNetz" + (f" – Seite {n}" if n > 1 else "")
    description = ("Der SofortNetz Ratgeber: eSIM-Vergleiche mit echten Preisen, Tipps für Reiseziele wie Japan, die USA und die Türkei "
                   "sowie Anleitungen für Deutschland – auf Deutsch, Englisch und weiteren Sprachen.")
    lead_image = chunk[0]["cover"] if chunk else "/images/blog/placeholder.jpg"
    page_url = lambda k: "/blog/" if k == 1 else f"/blog/seite/{k}/"
    extra = ""
    if n > 1:
        extra += f'<link rel="prev" href="{SITE}{page_url(n - 1)}">'
    if n < total:
        extra += f'<link rel="next" href="{SITE}{page_url(n + 1)}">'
    head = head_tags(title=title, description=description, url=url, image=lead_image, og_type="website", lang="de", extra=extra)
    head += ld({"@context": "https://schema.org", "@graph": [
        {"@type": "Blog", "@id": f"{SITE}/blog/#blog", "url": f"{SITE}/blog/", "name": "SofortNetz Ratgeber", "description": description,
         "inLanguage": "de", "publisher": PUBLISHER,
         "blogPost": [{"@type": "BlogPosting", "@id": SITE + a["url"] + "#article", "headline": a["h1"][:110], "url": SITE + a["url"],
                       "datePublished": iso_time(a["date"]).isoformat(), "dateModified": iso_time(a["updated"]).isoformat(),
                       "image": SITE + a["cover"], "inLanguage": a["lang"],
                       "author": {"@type": "Organization", "name": "SofortNetz", "url": f"{SITE}/"}} for a in chunk]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Startseite", "item": f"{SITE}/"},
            {"@type": "ListItem", "position": 2, "name": "Ratgeber", "item": f"{SITE}/blog/"}]},
    ]})

    ticker_items = "".join(f'<a href="{a["url"]}">{e(a["h1"])}</a>' for a in all_items[:6])
    ticker = (f'<div class="ticker" aria-label="Neueste Artikel"><span class="ticker-label">Neu</span><div class="ticker-window">'
              f'<div class="ticker-track">{ticker_items}<span aria-hidden="true" class="ticker-copy">{re.sub("<a ", "<a tabindex=" + chr(34) + "-1" + chr(34) + " ", ticker_items)}</span></div></div></div>')
    cats = []
    for key in CATEGORY:
        if any(a["category"] == key for a in chunk):
            cats.append(f'<button type="button" class="chip" data-filter="{key}">{CATEGORY[key]["de"]}</button>')
    chips = ('<div class="chips" role="group" aria-label="Themen"><button type="button" class="chip is-active" data-filter="">Alle Themen</button>'
             + "".join(cats) + '</div>') if len(cats) > 1 else ""

    lead = chunk[:3] if n == 1 else []
    rest = chunk[len(lead):]
    lead_html = ""
    if lead:
        lead_html = ('<section class="lead-grid" aria-label="Aktuell">'
                     + card(lead[0], level="h2", cls="card-lead", sizes="(max-width:980px) 100vw, 760px", eager=True)
                     + '<div class="lead-side">' + "".join(card(a, level="h2", cls="card-side", sizes="(max-width:980px) 100vw, 380px", teaser=False) for a in lead[1:]) + '</div></section>')
    promo = ('<aside class="card card-promo"><p class="eyebrow">SOFORTNETZ</p><p class="card-title">eSIM für über 200 Reiseziele.</p>'
             '<p>Auswählen, bezahlen, QR-Code per E-Mail. Ohne Vertrag und ohne App.</p>'
             '<a class="button green" href="/tarife/">eSIM finden <span>↗</span></a></aside>')
    rest_html = ('<section aria-labelledby="mehr"><div class="section-heading"><h2 id="mehr">' + ("Weitere Artikel" if n == 1 else f"Artikel – Seite {n}")
                 + '</h2></div><div class="card-grid" id="stories">' + "".join(card(a, level="h3") for a in rest) + promo + '</div></section>') if rest or n == 1 else ""
    pager = ""
    if total > 1:
        links = "".join(f'<a href="{page_url(k)}"' + (' aria-current="page"' if k == n else "") + f'>{k}</a>' for k in range(1, total + 1))
        pager = f'<nav class="pager" aria-label="Seiten">{links}</nav>'
    dest = "".join(f'<a href="{href}">{name} <span>↗</span></a>' for name, href in DESTINATIONS)
    main = (
        '<div class="mag">'
        f'<section class="mag-head wrap"><p class="eyebrow">RATGEBER · ESIM &amp; REISEN</p>'
        f'<div class="mag-head-row"><h1>eSIM Ratgeber <em>&amp; News</em></h1>'
        f'<p>Vergleiche mit echten Preisen, Reiseziele und Anleitungen – damit du unterwegs sofort online bist.</p></div>{ticker}{chips}</section>'
        f'<div class="wrap">{lead_html}{rest_html}{pager}</div>'
        f'<section class="mag-dest wrap" aria-labelledby="ziele"><div class="section-heading"><div><p class="eyebrow">DIREKT ZUM TARIF</p>'
        f'<h2 id="ziele">Beliebte Reiseziele</h2></div><a class="text-link" href="/tarife/">Alle Reiseziele ↗</a></div><div class="dest-links">{dest}</div></section>'
        '</div>' + FILTER_SCRIPT
    )
    return shell("de", head, main)


FILTER_SCRIPT = ('<script>(function(){var chips=document.querySelectorAll(".chip");chips.forEach(function(c){c.addEventListener("click",function(){'
                 'var f=c.dataset.filter;chips.forEach(function(x){x.classList.toggle("is-active",x===c);x.setAttribute("aria-pressed",x===c)});'
                 'document.querySelectorAll(".mag .card[data-cat]").forEach(function(a){a.hidden=!!f&&a.dataset.cat!==f});'
                 'document.querySelector(".mag").classList.toggle("is-filtered",!!f)})})})();</script>')


# ---------------------------------------------------------------- feeds, sitemap, homepage widget

def feed(articles, lang, name):
    items = sorted((a for a in articles if a["lang"] == lang and not a["draft"]), key=lambda a: (a["date"], a["slug"]), reverse=True)[:50]
    x = lambda s: html.escape(str(s), quote=False)
    rfc = lambda iso: iso_time(iso).strftime("%a, %d %b %Y %H:%M:%S %z")
    body = "".join(
        f'<item><title>{x(a["h1"])}</title><link>{SITE}{a["url"]}</link><guid isPermaLink="true">{SITE}{a["url"]}</guid>'
        f'<pubDate>{rfc(a["date"])}</pubDate><description>{x(a["teaser"])}</description>'
        f'<category>{x(CATEGORY[a["category"]][lang])}</category>'
        f'<enclosure url="{SITE}{a["cover"]}" type="image/jpeg" length="{(ROOT / a["cover"].lstrip("/")).stat().st_size}"/></item>' for a in items)
    title = "SofortNetz Ratgeber" if lang == "de" else "SofortNetz Guides"
    desc = "eSIM-Vergleiche, Reiseziele und Anleitungen von SofortNetz." if lang == "de" else "eSIM comparisons, destinations and how-tos from SofortNetz."
    last = rfc(max((a["updated"] for a in items), default="2026-01-01"))
    return (f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel>'
            f'<title>{title}</title><link>{SITE}/blog/</link><description>{desc}</description><language>{lang}</language>'
            f'<lastBuildDate>{last}</lastBuildDate><atom:link href="{SITE}/blog/{name}" rel="self" type="application/rss+xml"/>'
            f'<image><url>{SITE}/brand/sofortnetz-logo.png</url><title>{title}</title><link>{SITE}/blog/</link></image>{body}</channel></rss>')


def sitemap(articles, index_files):
    path = ROOT / "sitemap.xml"
    s = path.read_text(encoding="utf-8")
    s = re.sub(r"<url><loc>https://sofortnetz\.de/blog/.*?</url>", "", s, flags=re.S)
    if "xmlns:image" not in s:
        s = s.replace('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1"')
    live = [a for a in articles if not a["draft"]]
    newest = max(a["updated"] for a in live)
    entries = "".join(f'<url><loc>{SITE}/{f[:-len("index.html")]}</loc><lastmod>{newest}</lastmod></url>' for f in index_files)
    for a in sorted(live, key=lambda a: (a["date"], a["slug"]), reverse=True):
        entries += (f'<url><loc>{SITE}{a["url"]}</loc><lastmod>{a["updated"]}</lastmod>'
                    f'<image:image><image:loc>{SITE}{a["cover"]}</image:loc></image:image></url>')
    path.write_text(s.replace("</urlset>", entries + "</urlset>"), encoding="utf-8")


WIDGET_START, WIDGET_END = "<!--blog-widget:start-->", "<!--blog-widget:end-->"


WIDGET_TEXT = {
    "de": ("RATGEBER &amp; NEWS", "Neu im Ratgeber.", "Weiterlesen ↗", "Alle Artikel ↗"),
    "en": ("GUIDES &amp; NEWS", "New in our guides.", "Read more ↗", "All articles ↗"),
    "tr": ("REHBER &amp; HABERLER", "Rehberde yeni.", "Devamını oku ↗", "Tüm yazılar ↗"),
    "sr": ("VODIČ I VESTI", "Novo u vodiču.", "Pročitaj više ↗", "Svi članci ↗"),
    "mk": ("ВОДИЧ И ВЕСТИ", "Ново во водичот.", "Прочитај повеќе ↗", "Сите статии ↗"),
    "pl": ("PORADNIK I NOWOŚCI", "Nowe w poradniku.", "Czytaj dalej ↗", "Wszystkie artykuły ↗"),
}


def homepage_widget(stories):
    for lang in LANG_ORDER:
        path = ROOT / "index.html" if lang == "de" else ROOT / lang / "index.html"
        if path.exists():
            _widget_into(path, stories, lang)


def _widget_into(path, stories, lang):
    """Newest stories, each in this page's language when that version is live, else its main version."""
    items = []
    for a in story_list(stories):
        live = {l: v for l, v in stories[a["story"]].items() if not v["draft"]}
        if lang not in live and a["lang"] not in MAIN_LANGS:
            continue  # e.g. a Polish-only story does not go on the German homepage
        items.append(live.get(lang) or a)
    # this page's own language first, then by date as listed
    items = sorted(items, key=lambda a: a["lang"] != lang)[:WIDGET_STORIES] if lang not in MAIN_LANGS else items[:WIDGET_STORIES]
    eyebrow, heading, more, all_link = WIDGET_TEXT[lang]

    def tile(a, hidden=False):
        cat = CATEGORY[a["category"]][a["lang"]]
        return (f'<a class="news-tile" href="{a["url"]}" lang="{a["lang"]}"' + (' aria-hidden="true" tabindex="-1"' if hidden else "") + '>'
                f'{picture(a, sizes="320px")}<span class="news-tile-body"><span class="card-meta"><span class="card-cat">{e(cat)}</span>'
                f'<time datetime="{a["date"]}">{nice_date(a["date"], a["lang"])}</time></span>'
                f'<strong>{e(a["h1"])}</strong><span class="news-more">{more}</span></span></a>')

    track = "".join(tile(a) for a in items) + "".join(tile(a, hidden=True) for a in items)
    block = (f'{WIDGET_START}<section class="section news-widget" aria-labelledby="news-title"><div class="wrap section-heading"><div>'
             f'<p class="eyebrow">{eyebrow}</p><h2 id="news-title">{heading}</h2></div>'
             f'<a class="text-link" href="/blog/">{all_link}</a></div>'
             f'<div class="news-window"><div class="news-track" style="--n:{len(items)}">{track}</div></div></section>{WIDGET_END}')
    s = path.read_text(encoding="utf-8")
    if WIDGET_START in s:
        s = re.sub(re.escape(WIDGET_START) + ".*?" + re.escape(WIDGET_END), lambda m: block, s, flags=re.S)
    else:
        anchor = '<section class="compat-banner wrap">'
        if anchor not in s:
            sys.exit(f"{path}: no place for the blog widget (compat-banner section not found)")
        s = s.replace(anchor, block + anchor, 1)
    link = f'<link rel="stylesheet" href="/blog.css?v={CSS_VERSION}">'
    if "/blog.css" in s:
        s = re.sub(r'<link rel="stylesheet" href="/blog\.css\?v=[^"]*">', link, s)
    else:
        s = s.replace("</head>", link + "</head>", 1)
    path.write_text(s, encoding="utf-8")


# ---------------------------------------------------------------- build

def main():
    articles, stories = load_all()
    for a in articles:
        (ROOT / "blog" / f"{a['slug']}.html").write_text(article_page(a, stories), encoding="utf-8")
    pages = index_pages(stories)
    for name, page in pages.items():
        out = ROOT / name
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(page, encoding="utf-8")
    (ROOT / "blog/feed.xml").write_text(feed(articles, "de", "feed.xml"), encoding="utf-8")
    (ROOT / "blog/feed-en.xml").write_text(feed(articles, "en", "feed-en.xml"), encoding="utf-8")
    sitemap(articles, list(pages))
    homepage_widget(stories)
    drafts = [a["slug"] for a in articles if a["draft"]]
    print(f"built {len(articles)} articles ({len(drafts)} drafts), {len(pages)} index page(s), 2 feeds, sitemap, homepage widget")
    if drafts:
        print("  drafts (noindex, not listed):", ", ".join(drafts))


if __name__ == "__main__":
    main()
