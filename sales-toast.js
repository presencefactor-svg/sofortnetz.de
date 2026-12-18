/* Sales notice, bottom left (18.12.2026): "Customer · Country – bought eSIM X for Y".
   Data: GET /api/recent-sales on the API Worker = the last paid Stripe checkouts (country, plan, amount;
   no names, e-mails or times). Shows nothing if the API has no sales or cannot be reached.
   Waits until the cookie notice is answered and no dialog or newsletter popup is open. */
(function () {
  'use strict';
  if (window.__snSales) return;
  window.__snSales = true;

  var API = (window.SOFORTNETZ_API || 'https://sofortnetz-api-staging.interartmarketing.workers.dev') + '/api/recent-sales';
  var SKIP = /^\/(bestellung|meine-esims|en\/my-esims|checkout|impressum|datenschutz|rueckerstattung|refund)/;
  var FIRST = 9000, SHOW = 6500, GAP = 16000, MAX = 6, HIDE_KEY = 'sn_sales_off';

  var lang = (document.documentElement.lang || 'de').slice(0, 2);
  var T = {
    de: { who: 'Kunde', line: function (p, a) { return 'kaufte ' + p + ' für ' + a; }, paid: 'Bezahlt über Stripe', close: 'Schließen', eu: 'Europa', balkan: 'Balkan', uk: 'UK-Nummer', us: 'US-Nummer' },
    en: { who: 'Customer', line: function (p, a) { return 'bought ' + p + ' for ' + a; }, paid: 'Paid via Stripe', close: 'Close', eu: 'Europe', balkan: 'Balkans', uk: 'UK number', us: 'US number' },
    tr: { who: 'Müşteri', line: function (p, a) { return p + ' paketini ' + a + ' karşılığında satın aldı'; }, paid: 'Stripe ile ödendi', close: 'Kapat', eu: 'Avrupa', balkan: 'Balkanlar', uk: 'İngiltere numarası', us: 'ABD numarası' },
    sr: { who: 'Kupac', line: function (p, a) { return 'kupio je ' + p + ' za ' + a; }, paid: 'Plaćeno preko Stripe-a', close: 'Zatvori', eu: 'Evropa', balkan: 'Balkan', uk: 'britanski broj', us: 'američki broj' },
    mk: { who: 'Купувач', line: function (p, a) { return 'купи ' + p + ' за ' + a; }, paid: 'Платено преку Stripe', close: 'Затвори', eu: 'Европа', balkan: 'Балкан', uk: 'британски број', us: 'американски број' },
    pl: { who: 'Klient', line: function (p, a) { return 'kupił ' + p + ' za ' + a; }, paid: 'Opłacono przez Stripe', close: 'Zamknij', eu: 'Europa', balkan: 'Bałkany', uk: 'numer z Wielkiej Brytanii', us: 'numer z USA' }
  };
  var L = T[lang] || T.de;
  var LOC = lang === 'sr' ? 'sr-Latn' : lang; /* Serbian page is in Latin script */
  var FLAGS = 'al at au ba be bg ch cy cz de dk ee eu fi fr gb gi gr hu ie is it jp li lt lu lv mk mt nl no pl pt ro se si sk tr us'.split(' ');
  var PNG = { es: 1, hr: 1, me: 1, rs: 1 };

  function regionName(cc) {
    try { return new Intl.DisplayNames([LOC], { type: 'region' }).of(cc) || cc; } catch (e) { return cc; }
  }
  function flagSrc(cc) {
    var c = cc.toLowerCase();
    if (PNG[c]) return '/images/flags/' + c + '.png';
    if (FLAGS.indexOf(c) >= 0) return '/images/flags/' + c + '.svg';
    return '';
  }
  function product(s) {
    var slug = s.slug || '', m;
    if ((m = /^NUM-4_(UK|US)_/.exec(slug))) return 'eSIM + ' + (m[1] === 'UK' ? L.uk : L.us);
    if ((m = /^([A-Z]{2}|EU-\d+|BALK-\d+)_(\d+)_\d+$/.exec(slug))) {
      var r = m[1].indexOf('EU-') === 0 ? L.eu : m[1].indexOf('BALK-') === 0 ? L.balkan : regionName(m[1]);
      return 'eSIM ' + r + ' ' + m[2] + ' GB';
    }
    var n = String(s.name || '').replace(/\s*\d+\s*Days?\b/i, '').replace(/(\d)GB/i, '$1 GB').trim();
    if (/^Germany\b/i.test(n)) n = n.replace(/^Germany/i, regionName('DE'));
    else if (/^Europe\b/i.test(n)) n = n.replace(/^Europe(\s*\([^)]*\))?/i, L.eu);
    else if (/^Balkan/i.test(n)) n = n.replace(/^Balkans?(\s*\([^)]*\))?/i, L.balkan);
    return n ? 'eSIM ' + n.replace(/^eSIM\s+/i, '') : 'eSIM';
  }
  function price(s) {
    try { return new Intl.NumberFormat(LOC, { style: 'currency', currency: String(s.currency || 'eur').toUpperCase() }).format(s.amount / 100); }
    catch (e) { return (s.amount / 100).toFixed(2) + ' €'; }
  }

  function css() {
    if (document.getElementById('sn-sales-css')) return;
    var st = document.createElement('style'); st.id = 'sn-sales-css';
    st.textContent =
      '.sn-sale{position:fixed;left:18px;bottom:18px;z-index:2147482990;display:flex;align-items:center;gap:12px;width:min(340px,calc(100vw - 112px));padding:12px 34px 12px 12px;border-radius:16px;' +
      'background:linear-gradient(160deg,rgba(15,23,42,.97),rgba(12,24,48,.97));border:1px solid rgba(125,211,252,.28);box-shadow:0 18px 40px rgba(2,8,23,.55),0 0 0 1px rgba(255,255,255,.03) inset;' +
      'color:#F8FAFC;font:13px/1.35 "DM Sans",Arial,sans-serif;opacity:0;transform:translateY(16px);transition:opacity .35s ease,transform .35s ease;pointer-events:none}' +
      '.sn-sale.in{opacity:1;transform:none;pointer-events:auto}' +
      '.sn-sale-flag{flex:0 0 auto;width:44px;height:44px;border-radius:12px;display:grid;place-items:center;background:rgba(56,189,248,.12);box-shadow:inset 0 0 0 1px rgba(125,211,252,.25)}' +
      '.sn-sale-flag img{width:28px;height:21px;border-radius:4px;object-fit:cover;box-shadow:0 0 0 1px rgba(255,255,255,.25)}' +
      '.sn-sale-flag b{font:800 13px/1 Manrope,Arial,sans-serif;color:#7DD3FC;letter-spacing:.04em}' +
      '.sn-sale-txt{min-width:0}' +
      '.sn-sale-who{display:block;font-size:11.5px;color:#AFC1D9}' +
      '.sn-sale-what{display:block;margin-top:2px;font-weight:700;color:#F8FAFC}' +
      '.sn-sale-paid{display:inline-flex;align-items:center;gap:5px;margin-top:4px;font-size:10.5px;color:#6EE7B7}' +
      '.sn-sale-paid i{width:6px;height:6px;border-radius:50%;background:#34D399;box-shadow:0 0 0 3px rgba(52,211,153,.18)}' +
      '.sn-sale-x{position:absolute;top:6px;right:6px;width:24px;height:24px;border:0;border-radius:50%;background:transparent;color:#AFC1D9;font-size:16px;line-height:1;cursor:pointer}' +
      '.sn-sale-x:hover{background:rgba(255,255,255,.08);color:#fff}' +
      '@media(max-width:600px){.sn-sale{left:10px;bottom:14px;gap:10px;padding:9px 30px 9px 9px;font-size:12px}.sn-sale-flag{width:36px;height:36px;border-radius:10px}.sn-sale-flag img{width:24px;height:18px}.sn-sale-paid{display:none}}' +
      '@media(prefers-reduced-motion:reduce){.sn-sale{transition:opacity .2s;transform:none}}';
    document.head.appendChild(st);
  }

  var box, shown = 0, queue = [];
  /* The notice must not cover the price or buy button of the quick-buy box: it waits while that box reaches into
     the bottom-left corner where the notice sits (on phones: while the box is on screen at all). */
  function coversBuy() {
    var q = document.querySelector('.qb');
    if (!q) return false;
    var r = q.getBoundingClientRect();
    if (innerWidth <= 600) return r.bottom > 0 && r.top < innerHeight;
    return r.left < 380 && r.bottom > innerHeight - 130 && r.top < innerHeight;
  }
  function blocked() {
    return coversBuy() || !!document.querySelector('.sn-consent, .eb-consent, .nl-overlay, dialog[open], .order-modal[open]');
  }
  function build() {
    css();
    box = document.createElement('div');
    box.className = 'sn-sale';
    box.setAttribute('role', 'status');
    box.setAttribute('aria-live', 'polite');
    var x = document.createElement('button');
    x.type = 'button'; x.className = 'sn-sale-x'; x.setAttribute('aria-label', L.close); x.textContent = '×';
    x.addEventListener('click', function () {
      try { sessionStorage.setItem(HIDE_KEY, '1'); } catch (e) { /* private mode */ }
      box.classList.remove('in'); queue = [];
    });
    box.appendChild(x);
    document.body.appendChild(box);
  }
  function fill(s) {
    while (box.childNodes.length > 1) box.removeChild(box.lastChild);
    var f = document.createElement('span'); f.className = 'sn-sale-flag';
    var src = flagSrc(s.country);
    if (src) { var img = document.createElement('img'); img.src = src; img.alt = ''; img.width = 28; img.height = 21; f.appendChild(img); }
    else { var b = document.createElement('b'); b.textContent = s.country; f.appendChild(b); }
    var t = document.createElement('span'); t.className = 'sn-sale-txt';
    var who = document.createElement('span'); who.className = 'sn-sale-who'; who.textContent = L.who + ' · ' + regionName(s.country);
    var what = document.createElement('span'); what.className = 'sn-sale-what'; what.textContent = L.line(product(s), price(s));
    var paid = document.createElement('span'); paid.className = 'sn-sale-paid'; paid.appendChild(document.createElement('i')); paid.appendChild(document.createTextNode(L.paid));
    t.appendChild(who); t.appendChild(what); t.appendChild(paid);
    box.appendChild(f); box.appendChild(t);
  }
  function next() {
    if (!queue.length || shown >= MAX) return;
    if (blocked()) { setTimeout(next, 2000); return; }
    if (!box) build();
    fill(queue.shift()); shown++;
    requestAnimationFrame(function () { box.classList.add('in'); });
    setTimeout(function () {
      box.classList.remove('in');
      setTimeout(next, GAP);
    }, SHOW);
  }
  function shuffle(a) {
    for (var i = a.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)); var t = a[i]; a[i] = a[j]; a[j] = t; }
    return a;
  }
  function run(sales) {
    queue = shuffle((sales || []).filter(function (s) { return s && /^[A-Z]{2}$/.test(s.country) && s.amount > 0 && (s.slug || /\d\s*GB\b/i.test(s.name || '')); }));
    if (queue.length) setTimeout(next, FIRST);
  }

  function start() {
    if (SKIP.test(location.pathname) || new URLSearchParams(location.search).has('plan')) return;
    try { if (sessionStorage.getItem(HIDE_KEY)) return; } catch (e) { /* ignore */ }
    /* Test data only on Cloudflare preview hosts, where the API does not answer (?sales-test). */
    if (/\.pages\.dev$/.test(location.hostname) && /[?&]sales-test/.test(location.search)) {
      FIRST = 1500;
      run([{ country: 'DE', slug: 'DE_10_30', amount: 865, currency: 'eur' }, { country: 'BA', slug: 'BALK-11_1_7', amount: 381, currency: 'eur' },
           { country: 'AT', slug: 'EU-33_10_30', amount: 1155, currency: 'eur' }, { country: 'US', slug: 'DE_1_7', amount: 125, currency: 'usd' }]);
      return;
    }
    fetch(API, { headers: { Accept: 'application/json' } })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (x) { if (x && x.sales) run(x.sales); })
      .catch(function () { /* no notice */ });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();
