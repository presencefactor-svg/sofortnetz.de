# sofortnetz.de

Statički sajt SofortNetz (Factory Direct LTD). Datoteke sajta su u korijenu repozitorija;
`tools/` i `articles/` služe za pisanje članaka.

## Objava

Cloudflare Pages projekat `sofortnetz` objavljuje ovaj repozitorij (grana `main`, bez build
komande, izlaz = korijen). Push na `main` je nova produkcijska verzija; ostale grane dobiju
preview adresu `<grana>.sofortnetz.pages.dev`.

Vraćanje na raniju verziju: Cloudflare → Workers & Pages → sofortnetz → Deployments →
željena verzija → „Rollback to this deployment".

## Blog (Ratgeber)

Izvori članaka su u `articles/`: `<slug>.md` (Markdown) ili `<slug>.html` (gotov HTML tijela), oba sa
zaglavljem između `---` linija. Opis svih polja je na vrhu `tools/article.py`.

Novi članak:

1. Napiši `articles/<slug>.md`.
2. Naslovna slika (nije obavezna): `images/blog/<cover>.jpg` 1200×675 i `<cover>-640.jpg` 640×360.
   Bez slike članak dobije `images/blog/placeholder.jpg`.
3. `python3 tools/article.py` – uvijek gradi sve: članke, naslovnu bloga (`blog/index.html`, dalje
   `blog/seite/<n>/`), RSS (`blog/feed.xml`, `blog/feed-en.xml`), blog unose u `sitemap.xml` i widget
   „Neu im Ratgeber" na naslovnoj sajta (između oznaka `blog-widget` u `index.html`).
4. Commit i push na `main`.

Jezičke verzije istog članka imaju isto polje `story`; dijele jednu karticu na naslovnoj bloga i
međusobno su povezane (hreflang). Članak s `draft: true` nema tekst: stranica dobije `noindex` i
kratku obavijest i ne pojavljuje se na naslovnoj, u RSS-u ni u sitemapu.

Zaglavlje i footer blog stranica su u `tools/templates/page.html`, izgled u `blog.css`. Nakon izmjene
`blog.css` povećaj `CSS_VERSION` u `tools/article.py` i pokreni skriptu.

## Šta nije u ovom repozitoriju

Ispred sajta stoji Cloudflare Worker `sofortnetz-site-edge` (ruta `sofortnetz.de/*`). On servira
`/partner.js`, `/account.js`, `/impressum/`, `/meine-esims/` i `/en/my-esims/`, ubacuje
`partner.js` u svaku stranicu i link na Impressum u footer, i prosljeđuje `/api/feed*` i
`/api/esimkart/*` na API. Narudžbe, plaćanje, isporuka eSIM-a i dopune rade u Workeru
`sofortnetz-api-staging`. Oba Workera su van repozitorija jer je repozitorij javan.

Na adresi `*.pages.dev` Worker se ne izvršava, pa tamo nema `partner.js` ni Impressuma.

## Historija

- Oznaka `juni-2026`: verzija iz juna 2026, prije relansiranja.
- Od juna do 6.12.2026. sajt je objavljivan direktnim uploadom; commit
  „Mirror live production deployment e80eccdd" vraća repozitorij na stanje produkcije od
  15.11.2026.

## Jezičke početne stranice (en/tr/sr/mk)

`en/`, `tr/`, `sr/` i `mk/index.html` se generišu iz njemačkog `index.html`, nemoj ih uređivati ručno.

1. Promijeni `index.html` (njemački).
2. `python3 tools/i18n_home.py` — prevodi tekst preko `tools/i18n/<jezik>.json` (njemački tekst → prijevod; `keep.json` = ostaje isto). Ako nekog prijevoda nema, skripta stane i ispiše koje tekstove treba dodati (`--strings` ispisuje sve).
3. `python3 tools/article.py` — popunjava blok "Neu im Ratgeber" na svim početnim stranicama (članak na tom jeziku ako postoji, inače glavna verzija).

Tekstovi koje ubacuju `app.js` i `checkout.js` (cijene, kartice, kupovina) prevode se u tim fajlovima prema `<html lang>`.

## B2B: stranice za agencije i grupne narudžbe

- Stranice `/reisebueros/`, `/en/travel-agencies/`, `/tr/seyahat-acenteleri/`, `/sr/turisticke-agencije/`,
  `/mk/turisticki-agencii/`, `/pl/biura-podrozy/` se grade iz `tools/b2b.py` (de/en tekstovi) i
  `tools/b2b_i18n.py` (tr/sr/mk/pl): `python3 tools/b2b.py`. Ne uređuj generisani HTML ručno.
- Forma šalje na `functions/api/b2b.js`: mail na support@ (reply-to = agencija), potvrda agenciji na
  njenom jeziku, Brevo lista Partners (#13) samo ako je označena kućica za partnerske vijesti.
- Grupne narudžbe (od 20 eSIM-ova: 25 %, od 51: 30 %) idu ručno: faktura → uplata → kupovina eSIM-ova →
  predaja. Fajlove za predaju pravi `tools/bulk_order.py` iz CSV-a (name, plan, iccid, lpa):
  `python3 tools/bulk_order.py lista.csv --order SN-G-0001 --agency "Ime" --lang sr --out ~/izlaz`
  daje Excel pregled po putniku i PDF (naslovna s listom + stranica po putniku s QR kodom).
  `--guides` pravi PDF uputstvo, `--templates` praznu listu za narudžbu, na šest jezika.
  CSV i izlaz nikad ne idu u ovaj repozitorij (javan je).
- Footer „Entdecken" ima link na B2B stranicu: njemačke stranice i blog šablon (`tools/templates/*.html`) → `/reisebueros/`,
  jezičke početne → B2B stranica tog jezika (mapa `B2B` u `tools/i18n_home.py`, tekst u `tools/i18n/<jezik>.json`).
- Besplatan vodič za agencije: PDF-ovi u `downloads/` (vodič + letak za putnike, en/sr/mk) iz `tools/agency_guide.py`
  (tekstovi `tools/agency_guide_texts.py`, font Fira Sans, Playwright). Slike naslovnica: `images/guide/` (iz PDF-a, pdftoppm).
  Stranice za preuzimanje `/en/agency-guide/`, `/sr/vodic-za-agencije/`, `/mk/vodic-za-agencii/` gradi `tools/b2b.py`
  (zajedno s B2B stranicama); forma → `guide.js` → `functions/api/guide.js` (mail s linkovima, obavijest na support@,
  Brevo lista Partners samo uz kućicu).

## Google feed (Merchant Center)

- `https://sofortnetz.de/api/google-feed.xml` pravi `functions/api/google-feed.xml.js`: izabrani paketi (`PLANS`), njemački, EUR,
  cijene uživo iz partnerskog feeda. Ako katalog nije dostupan, vraća 503 (Google zadrži zadnju dobru verziju).
- Novi paket: dodaj slug u `PLANS` i u `FEED` u `checkout.js`, pa `python3 tools/feed_images.py` (slike `images/esim/<slug>.jpg`).
- Naslov u feedu i u prozoru paketa (`planTitle` u `checkout.js`) mora ostati isti.
