/* SofortNetz: cookie consent and Google tag (Analytics).
   Nothing is loaded from Google and no analytics cookie is set until the visitor clicks "Akzeptieren"
   (basic consent mode). The choice is kept in localStorage and can be changed any time through the
   "Cookie-Einstellungen" link this script adds to the footer, or any element with data-cookie-settings.
   Loaded on every page by app.js and order.js. */
(function () {
  'use strict';
  if (window.__snConsent) return;
  window.__snConsent = true;

  var TAG_ID = 'GT-WB5Q4FPF';
  var KEY = 'sn_consent';
  var ASK_AGAIN_DAYS = { granted: 365, denied: 180 };

  var TEXT = {
    de: { title: 'Cookies & Statistik', body: 'Wir möchten Google Analytics nutzen, um zu verstehen, wie unsere Website genutzt wird, und sie zu verbessern. Dafür werden Cookies gesetzt und Daten an Google übertragen, auch in die USA. Das geschieht nur mit deiner Einwilligung. Du kannst sie jederzeit über „Cookie-Einstellungen“ unten auf der Seite widerrufen.', more: 'Datenschutz', no: 'Ablehnen', yes: 'Akzeptieren', link: 'Cookie-Einstellungen' },
    en: { title: 'Cookies & statistics', body: 'We would like to use Google Analytics to understand how our website is used and to improve it. This sets cookies and sends data to Google, including to the USA. It only happens with your consent. You can withdraw it at any time via “Cookie settings” at the bottom of the page.', more: 'Privacy policy', no: 'Decline', yes: 'Accept', link: 'Cookie settings' },
    tr: { title: 'Çerezler ve istatistik', body: 'Web sitemizin nasıl kullanıldığını anlamak ve onu geliştirmek için Google Analytics kullanmak istiyoruz. Bunun için çerezler yerleştirilir ve veriler ABD dahil Google’a aktarılır. Bu yalnızca sizin onayınızla gerçekleşir. Onayınızı sayfanın altındaki “Çerez ayarları” bağlantısından istediğiniz zaman geri alabilirsiniz.', more: 'Gizlilik politikası', no: 'Reddet', yes: 'Kabul et', link: 'Çerez ayarları' },
    sr: { title: 'Kolačići i statistika', body: 'Želimo da koristimo Google Analytics kako bismo razumeli kako se naš sajt koristi i unapredili ga. Pri tome se postavljaju kolačići i podaci se prenose Google-u, uključujući i u SAD. To se dešava samo uz tvoju saglasnost. Možeš je povući u svakom trenutku preko linka „Podešavanja kolačića“ na dnu stranice.', more: 'Zaštita podataka', no: 'Odbij', yes: 'Prihvati', link: 'Podešavanja kolačića' },
    mk: { title: 'Колачиња и статистика', body: 'Сакаме да користиме Google Analytics за да разбереме како се користи нашата веб-страница и да ја подобриме. Притоа се поставуваат колачиња и податоците се пренесуваат до Google, вклучително и во САД. Тоа се случува само со твоја согласност. Можеш да ја повлечеш во секое време преку „Поставки за колачиња“ на дното на страницата.', more: 'Заштита на податоци', no: 'Одбиј', yes: 'Прифати', link: 'Поставки за колачиња' },
    pl: { title: 'Pliki cookie i statystyki', body: 'Chcemy korzystać z Google Analytics, aby rozumieć, jak używana jest nasza strona, i ją ulepszać. W tym celu zapisywane są pliki cookie, a dane trafiają do Google, także do USA. Dzieje się to tylko za Twoją zgodą. Możesz ją w każdej chwili wycofać, klikając „Ustawienia cookie” na dole strony.', more: 'Polityka prywatności', no: 'Odrzuć', yes: 'Akceptuję', link: 'Ustawienia cookie' }
  };
  var lang = (document.documentElement.lang || 'de').slice(0, 2).toLowerCase();
  var t = TEXT[lang] || TEXT.de;

  /* ---- Google tag ---- */
  window.dataLayer = window.dataLayer || [];
  function gtag() { window.dataLayer.push(arguments); }
  window.gtag = gtag;
  gtag('consent', 'default', { ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied', analytics_storage: 'denied' });

  var tagLoaded = false;
  function loadTag() {
    gtag('consent', 'update', { analytics_storage: 'granted' });
    if (tagLoaded) return;
    tagLoaded = true;
    gtag('js', new Date());
    var s = document.createElement('script');
    s.async = true;
    s.src = 'https://www.googletagmanager.com/gtm.js?id=' + TAG_ID;
    document.head.appendChild(s);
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
      return v.choice;
    } catch (e) { return null; }
  }
  function save(choice) {
    try { localStorage.setItem(KEY, JSON.stringify({ choice: choice, time: Date.now() })); } catch (e) { /* private mode: ask again next visit */ }
  }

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

  function closeBanner() {
    if (banner) { banner.remove(); banner = null; }
  }
  function decide(choice) {
    save(choice);
    closeBanner();
    if (choice === 'granted') { loadTag(); return; }
    gtag('consent', 'update', { analytics_storage: 'denied' });
    removeAnalyticsCookies();
    /* The tag keeps running in an open page once loaded; a reload makes the withdrawal take full effect. */
    if (tagLoaded) location.reload();
  }
  function openBanner() {
    if (banner) return;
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
    if (choice === 'granted') loadTag();
    else if (!choice) openBanner();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();

  /* Newsletter popup (10 % code) lives in /newsletter.js; it waits until this notice has been answered. */
  if (!window.__snNewsletterLoader) {
    window.__snNewsletterLoader = true;
    var nl = document.createElement('script'); nl.src = '/newsletter.js?v=20261217'; nl.async = true;
    document.head.appendChild(nl);
  }
  /* "Customer bought …" notice, bottom left (/sales-toast.js); it also waits for this notice. */
  if (!window.__snSalesLoader) {
    window.__snSalesLoader = true;
    var st = document.createElement('script'); st.src = '/sales-toast.js?v=20261218e'; st.async = true;
    document.head.appendChild(st);
  }
})();
