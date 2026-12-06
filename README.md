# sofortnetz.de

Statički sajt SofortNetz (Factory Direct LTD). Datoteke sajta su u korijenu repozitorija;
`tools/` i `articles/` služe za pisanje članaka.

## Objava

Cloudflare Pages projekat `sofortnetz` objavljuje ovaj repozitorij (grana `main`, bez build
komande, izlaz = korijen). Push na `main` je nova produkcijska verzija; ostale grane dobiju
preview adresu `<grana>.sofortnetz.pages.dev`.

Vraćanje na raniju verziju: Cloudflare → Workers & Pages → sofortnetz → Deployments →
željena verzija → „Rollback to this deployment".

## Novi članak

1. Napiši `articles/<slug>.md` (opis polja je na vrhu `tools/article.py`).
2. `python3 tools/article.py articles/<slug>.md` napravi `blog/<slug>.html`, doda karticu na
   `blog/index.html` i URL u `sitemap.xml`.
3. Commit i push na `main`.

Zaglavlje i footer članaka su u `tools/templates/article.html`; nakon izmjene tamo
`python3 tools/article.py --all` osvježi sve generisane članke.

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
