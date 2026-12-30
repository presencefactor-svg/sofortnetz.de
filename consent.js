/* SofortNetz: cookie consent and Google tag (Analytics + Google Ads conversion measurement, 21.12.2026).
   Nothing is loaded from Google and no analytics cookie is set until the visitor clicks "Akzeptieren"
   (basic consent mode). The choice is kept in localStorage and can be changed any time through the
   "Cookie-Einstellungen" link this script adds to the footer, or any element with data-cookie-settings.
   Loaded on every page by app.js and order.js. */
(function () {
  'use strict';
  if (window.__snConsent) return;
  window.__snConsent = true;

  var TAG_ID = 'GT-WB5Q4FPF';
  /* Google Ads conversion "Kauf" (purchase). Fill in from Google Ads → Goals → Conversions → the action → Tag setup.
     Empty = only the GA4 "purchase" event is sent (it can be imported into Google Ads as a conversion). */
  window.SN_ADS = window.SN_ADS || { id: 'AW-18648079099', purchaseLabel: 'ZYr8CJLWrtEdEPu1jLxF' };
  var KEY = 'sn_consent';
  /* Version 2 (21.12.2026): the notice also asks for Google Ads measurement. A "granted" saved before that covers
     Analytics only, so ads stay denied and the notice is shown again once. */
  var CONSENT_VERSION = 2;
  var ASK_AGAIN_DAYS = { granted: 365, denied: 180 };

  var TEXT = {
    de: { title: 'Cookies, Statistik & Werbemessung', body: 'Wir möchten Google Analytics nutzen, um zu verstehen, wie unsere Website genutzt wird, und mit Google Ads messen, ob unsere Anzeigen zu Bestellungen führen. Dafür werden Cookies gesetzt und Daten an Google übertragen, auch in die USA. Das geschieht nur mit deiner Einwilligung. Du kannst sie jederzeit über „Cookie-Einstellungen“ unten auf der Seite widerrufen.', more: 'Datenschutz', no: 'Ablehnen', yes: 'Akzeptieren', link: 'Cookie-Einstellungen' },
    en: { title: 'Cookies, statistics & ad measurement', body: 'We would like to use Google Analytics to understand how our website is used, and Google Ads to measure whether our ads lead to orders. This sets cookies and sends data to Google, including to the USA. It only happens with your consent. You can withdraw it at any time via “Cookie settings” at the bottom of the page.', more: 'Privacy policy', no: 'Decline', yes: 'Accept', link: 'Cookie settings' },
    tr: { title: 'Çerezler, istatistik ve reklam ölçümü', body: 'Web sitemizin nasıl kullanıldığını anlamak için Google Analytics’i, reklamlarımızın siparişe dönüşüp dönüşmediğini ölçmek için Google Ads’i kullanmak istiyoruz. Bunun için çerezler yerleştirilir ve veriler ABD dahil Google’a aktarılır. Bu yalnızca sizin onayınızla gerçekleşir. Onayınızı sayfanın altındaki “Çerez ayarları” bağlantısından istediğiniz zaman geri alabilirsiniz.', more: 'Gizlilik politikası', no: 'Reddet', yes: 'Kabul et', link: 'Çerez ayarları' },
    sr: { title: 'Kolačići, statistika i merenje oglasa', body: 'Želimo da koristimo Google Analytics kako bismo razumeli kako se naš sajt koristi, i Google Ads da izmerimo da li naši oglasi dovode do porudžbina. Pri tome se postavljaju kolačići i podaci se prenose Google-u, uključujući i u SAD. To se dešava samo uz tvoju saglasnost. Možeš je povući u svakom trenutku preko linka „Podešavanja kolačića“ na dnu stranice.', more: 'Zaštita podataka', no: 'Odbij', yes: 'Prihvati', link: 'Podešavanja kolačića' },
    mk: { title: 'Колачиња, статистика и мерење на огласи', body: 'Сакаме да користиме Google Analytics за да разбереме како се користи нашата веб-страница, и Google Ads за да измериме дали нашите огласи водат до нарачки. Притоа се поставуваат колачиња и податоците се пренесуваат до Google, вклучително и во САД. Тоа се случува само со твоја согласност. Можеш да ја повлечеш во секое време преку „Поставки за колачиња“ на дното на страницата.', more: 'Заштита на податоци', no: 'Одбиј', yes: 'Прифати', link: 'Поставки за колачиња' },
    pl: { title: 'Pliki cookie, statystyki i pomiar reklam', body: 'Chcemy korzystać z Google Analytics, aby rozumieć, jak używana jest nasza strona, oraz z Google Ads, aby mierzyć, czy nasze reklamy prowadzą do zamówień. W tym celu zapisywane są pliki cookie, a dane trafiają do Google, także do USA. Dzieje się to tylko za Twoją zgodą. Możesz ją w każdej chwili wycofać, klikając „Ustawienia cookie” na dole strony.', more: 'Polityka prywatności', no: 'Odrzuć', yes: 'Akceptuję', link: 'Ustawienia cookie' }
  };
  var lang = (document.documentElement.lang || 'de').slice(0, 2).toLowerCase();
  var t = TEXT[lang] || TEXT.de;

  /* ---- Google tag ---- */
  window.dataLayer = window.dataLayer || [];
  function gtag() { window.dataLayer.push(arguments); }
  window.gtag = gtag;
  gtag('consent', 'default', { ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied', analytics_storage: 'denied' });

  var tagLoaded = false;
  function loadTag(ads) {
    /* ad_personalization stays denied: no remarketing, only measuring orders that came from an ad. */
    gtag('consent', 'update', ads ? { analytics_storage: 'granted', ad_storage: 'granted', ad_user_data: 'granted' } : { analytics_storage: 'granted' });
    if (tagLoaded) { if (ads) loadAds(); return; }
    tagLoaded = true;
    gtag('js', new Date());
    var s = document.createElement('script');
    s.async = true;
    s.src = 'https://www.googletagmanager.com/gtm.js?id=' + TAG_ID;
    document.head.appendChild(s);
    if (ads) loadAds();
  }
  /* Google Ads tag (SOFORT NETZ 413-132-7058): only with consent to ad measurement; no personalised ads. */
  var adsLoaded = false;
  function loadAds() {
    var a = window.SN_ADS;
    if (adsLoaded || !a || !a.id) return;
    adsLoaded = true;
    gtag('config', a.id, { allow_ad_personalization_signals: false });
    var s2 = document.createElement('script');
    s2.async = true;
    s2.src = 'https://www.googletagmanager.com/gtag/js?id=' + a.id;
    document.head.appendChild(s2);
  }

  function removeAnalyticsCookies() {
    var host = location.hostname, parts = host.split('.');
    var domains = [host, '.' + host];
    if (parts.length > 2) domains.push('.' + parts.slice(-2).join('.'));
    document.cookie.split(';').forEach(function (c) {
      var name = c.split('=')[0].trim();
      if (!/^(_ga|_gid|_gat|_gcl)/.test(name)) return;
      domains.forEach(function (d) { document.cookie = name + '=; Max-Age=0; path=/; domain=' + d; });
      document.cookie = name + '=; Max-Age=0; path=/';
    });
  }

  /* ---- stored choice ---- */
  function read() {
    try {
      var v = JSON.parse(localStorage.getItem(KEY) || 'null');
      if (!v || !ASK_AGAIN_DAYS[v.choice]) return null;
      if (Date.now() - v.time > ASK_AGAIN_DAYS[v.choice] * 864e5) return null;
      if (v.choice === 'granted' && (v.v || 1) < CONSENT_VERSION) return 'granted-v1';
      return v.choice;
    } catch (e) { return null; }
  }
  function save(choice) {
    try { localStorage.setItem(KEY, JSON.stringify({ choice: choice, time: Date.now(), v: CONSENT_VERSION })); } catch (e) { /* private mode: ask again next visit */ }
  }

  /* ---- Order source (23.12.2026) ----
     The checkout sends this along with an order, so we can see which page, referring site or campaign link a sale
     came from: host name of the referring site (never the full address), UTM parameters, partner link, landing page.
     Without consent only the current page view is used and nothing is stored in the browser. With consent the first
     page view of the visit is kept in sessionStorage (gone when the tab is closed). */
  var SRC_KEY = 'sn_src';
  function pageSource() {
    var q = null, ref = '', utm = '', click = '', via = '';
    try { q = new URLSearchParams(location.search); } catch (e) { q = null; }
    try {
      var h = document.referrer ? new URL(document.referrer).hostname.toLowerCase() : '';
      if (h && h !== location.hostname && !/(^|\.)(sofortnetz\.de|stripe\.com|paypal\.com)$/.test(h)) ref = h.replace(/^www\./, '').slice(0, 80);
    } catch (e) { ref = ''; }
    if (q) {
      var parts = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_content'].map(function (k) { return (q.get(k) || '').replace(/\//g, '-').slice(0, 45); });
      if (parts.join('')) utm = parts.join('/');
      click = (q.get('gclid') || q.get('gbraid') || q.get('wbraid')) ? 'gclid' : q.get('fbclid') ? 'fbclid' : q.get('ttclid') ? 'ttclid' : q.get('msclkid') ? 'msclkid' : '';
      via = (q.get('via') || '').replace(/[^A-Za-z0-9_-]/g, '').slice(0, 40);
    }
    return { ref: ref, utm: utm, click: click, via: via, lp: location.pathname.slice(0, 120) };
  }
  function keepSource() {
    try { if (!sessionStorage.getItem(SRC_KEY)) sessionStorage.setItem(SRC_KEY, JSON.stringify(pageSource())); } catch (e) { /* storage blocked */ }
  }
  function dropSource() {
    try { sessionStorage.removeItem(SRC_KEY); } catch (e) { /* storage blocked */ }
  }
  window.SN_SRC = function () {
    var now = pageSource(), first = null, out = { page: location.pathname.slice(0, 120) };
    try { var c = read(); if (c === 'granted' || c === 'granted-v1') first = JSON.parse(sessionStorage.getItem(SRC_KEY) || 'null'); } catch (e) { first = null; }
    if (!first || typeof first !== 'object') first = null;
    /* A campaign or partner link on this very page is newer than the first page view of the visit. */
    var s = (now.ref || now.utm || now.click || now.via || !first) ? now : first;
    ['ref', 'utm', 'click', 'via'].forEach(function (k) { if (typeof s[k] === 'string' && s[k]) out[k] = s[k]; });
    if (first && typeof first.lp === 'string') out.lp = first.lp.slice(0, 120);
    else if (now.ref || now.utm || now.click || now.via) out.lp = now.lp;
    return out;
  };

  /* ---- banner ---- */
  var CSS = '.sn-consent{position:fixed;left:16px;bottom:16px;z-index:2147483000;width:calc(100% - 32px);max-width:440px;box-sizing:border-box;padding:22px 22px 20px;background:#111C33;color:#F8FAFC;border:1px solid #2A3E5E;border-radius:16px;box-shadow:0 24px 60px rgba(0,0,0,.55);font:15px/1.55 Figtree,system-ui,-apple-system,"Segoe UI",sans-serif}' +
    '.sn-consent h2{margin:0 0 8px;font:800 18px/1.25 Figtree,system-ui,sans-serif;letter-spacing:-.01em;color:#F8FAFC}' +
    '.sn-consent p{margin:0 0 16px;font-size:13.5px;line-height:1.6;color:#C3D2E6}' +
    '.sn-consent a{color:#38BDF8;text-decoration:underline;text-underline-offset:2px}' +
    '.sn-consent-buttons{display:flex;gap:10px}' +
    '.sn-consent button{flex:1;margin:0;padding:12px 14px;font:700 14px/1 Figtree,system-ui,sans-serif;color:#0A1020;background:#F8FAFC;border:1px solid #F8FAFC;border-radius:10px;cursor:pointer}' +
    '.sn-consent button:hover{background:#DCE7F5;border-color:#DCE7F5}' +
    '.sn-consent button:focus-visible{outline:3px solid #38BDF8;outline-offset:2px}' +
    '.sn-consent-link{cursor:pointer}' +
    '@media(max-width:520px){.sn-consent{left:10px;bottom:10px;width:calc(100% - 20px);padding:18px}}';
  var banner = null;

  /* The homepages carry the notice in their HTML (tools/i18n_home.py), so it is part of the first paint on a phone.
     A small script in their <head> sets the class "sn-ask" when it has to be shown; same rule as read() below. */
  function dropStatic() {
    document.documentElement.classList.remove('sn-ask');
    var el = document.querySelector('.sn-consent[data-static]');
    if (el) el.remove();
  }
  function closeBanner() {
    if (banner) { banner.remove(); banner = null; }
    dropStatic();
  }
  function decide(choice) {
    save(choice);
    closeBanner();
    if (choice === 'granted') { keepSource(); loadTag(true); return; }
    dropSource();
    gtag('consent', 'update', { analytics_storage: 'denied', ad_storage: 'denied', ad_user_data: 'denied' });
    removeAnalyticsCookies();
    /* The tag keeps running in an open page once loaded; a reload makes the withdrawal take full effect. */
    if (tagLoaded) location.reload();
  }
  function openBanner() {
    if (banner) return;
    var ready = document.querySelector('.sn-consent[data-static]');
    if (ready && document.documentElement.classList.contains('sn-ask')) {
      banner = ready;
      ready.querySelector('[data-consent="no"]').addEventListener('click', function () { decide('denied'); });
      ready.querySelector('[data-consent="yes"]').addEventListener('click', function () { decide('granted'); });
      return;
    }
    dropStatic();
    if (!document.getElementById('sn-consent-css')) {
      var st = document.createElement('style');
      st.id = 'sn-consent-css';
      st.textContent = CSS;
      document.head.appendChild(st);
    }
    banner = document.createElement('div');
    banner.className = 'sn-consent';
    banner.lang = TEXT[lang] ? lang : 'de';
    banner.setAttribute('role', 'dialog');
    banner.setAttribute('aria-label', t.title);
    var h = document.createElement('h2'); h.textContent = t.title;
    var p = document.createElement('p'); p.textContent = t.body + ' ';
    var a = document.createElement('a'); a.href = '/datenschutz#cookies'; a.textContent = t.more;
    p.appendChild(a);
    var row = document.createElement('div'); row.className = 'sn-consent-buttons';
    var no = document.createElement('button'); no.type = 'button'; no.textContent = t.no;
    var yes = document.createElement('button'); yes.type = 'button'; yes.textContent = t.yes;
    no.addEventListener('click', function () { decide('denied'); });
    yes.addEventListener('click', function () { decide('granted'); });
    row.appendChild(no); row.appendChild(yes);
    banner.appendChild(h); banner.appendChild(p); banner.appendChild(row);
    document.body.appendChild(banner);
  }

  function addSettingsLink() {
    if (document.querySelector('.sn-consent-link')) return;
    var home = document.querySelector('footer .footer-bottom div') || document.querySelector('footer .footer-bottom') || document.querySelector('footer');
    if (!home) return;
    var a = document.createElement('a');
    a.href = '#';
    a.className = 'sn-consent-link';
    a.setAttribute('data-cookie-settings', '');
    a.textContent = t.link;
    home.appendChild(a);
  }

  function start() {
    addSettingsLink();
    document.addEventListener('click', function (ev) {
      var el = ev.target.closest && ev.target.closest('[data-cookie-settings]');
      if (!el) return;
      ev.preventDefault();
      openBanner();
    });
    var choice = read();
    if (choice === 'granted') { keepSource(); loadTag(true); }
    else if (choice === 'granted-v1') { keepSource(); loadTag(false); openBanner(); }
    else if (!choice) openBanner();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();

  /* Extras that wait until this notice has been answered; loaded after the page itself so they do not slow it down.
     /newsletter.js = newsletter popup (10 % code), /sales-toast.js = "Customer bought …" notice, bottom left. */
  function loadExtras() {
    [['__snNewsletterLoader', '/newsletter.js?v=20261217'], ['__snSalesLoader', '/sales-toast.js?v=20261218e']].forEach(function (x) {
      if (window[x[0]]) return;
      window[x[0]] = true;
      var s = document.createElement('script'); s.src = x[1]; s.async = true;
      document.head.appendChild(s);
    });
  }
  if (document.readyState === 'complete') loadExtras();
  else window.addEventListener('load', loadExtras);
})();
