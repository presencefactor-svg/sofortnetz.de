'use strict';
/* Homepage title: one line in capitals, sized to run from the left edge of the quick-buy box to the right edge of the video. */
(() => {
  const h = document.querySelector('.hero-title');
  if (!h) return;
  const fit = () => {
    if (innerWidth < 700) { h.style.removeProperty('font-size'); h.style.whiteSpace = 'normal'; return; }
    if (CSS.supports('font-size', '1cqw')) return; /* hero.css sizes the title, no JS resize (layout shift) */
    h.style.whiteSpace = 'nowrap';
    const w = h.clientWidth;
    let size = 100;
    h.style.setProperty('font-size', size + 'px', 'important');
    const span = document.createElement('span');
    span.style.cssText = 'display:inline-block;white-space:nowrap';
    while (h.firstChild) span.appendChild(h.firstChild);
    h.appendChild(span);
    size = Math.floor(size * w / span.getBoundingClientRect().width * 1000) / 1000;
    h.style.setProperty('font-size', size + 'px', 'important');
    while (span.firstChild) h.insertBefore(span.firstChild, span);
    span.remove();
  };
  fit();
  (document.fonts ? document.fonts.ready : Promise.resolve()).then(fit);
  let t; addEventListener('resize', () => { clearTimeout(t); t = setTimeout(fit, 100); });
})();
/* Quick-buy widget in the homepage hero (16.12.2026): destination tabs, plan options, live price.
   The button carries data-buy, so checkout.js opens the normal checkout for the chosen plan. */
(() => {
  const box = document.querySelector('.qb');
  if (!box) return;
  const lang = (document.documentElement.lang || 'de').slice(0, 2);
  const locale = { de: 'de-DE', en: 'en-IE', tr: 'tr-TR', sr: 'sr-Latn-RS', mk: 'mk-MK', pl: 'pl-PL' }[lang] || 'de-DE';
  const money = n => new Intl.NumberFormat(locale, { style: 'currency', currency: 'EUR' }).format(n);
  const amount = box.querySelector('.qb-amount'), cta = box.querySelector('.qb-cta');
  const cache = new Map();
  const catalog = region => {
    if (!window.SOFORTNETZ_API) return Promise.reject(Error('no api'));
    if (window.SN_CATALOG) return window.SN_CATALOG(region);
    if (!cache.has(region)) cache.set(region, fetch(window.SOFORTNETZ_API + '/api/catalog?country=' + encodeURIComponent(region))
      .then(r => { if (!r.ok) throw Error('catalog'); return r.json(); }).then(d => d.plans));
    return cache.get(region);
  };
  let ticket = 0;
  function select(slug) {
    cta.dataset.buy = slug;
    box.querySelectorAll('.qb-opt').forEach(b => b.classList.toggle('on', b.dataset.slug === slug));
    const mine = ++ticket;
    amount.classList.add('loading');
    catalog(slug.split('_')[0]).then(list => {
      if (mine !== ticket) return;
      const p = list.find(x => x.slug === slug);
      amount.textContent = p && p.purchasable && Number.isFinite(p.eur) ? money(p.eur) : '—';
      cta.disabled = !(p && p.purchasable);
    }).catch(() => { if (mine === ticket) { amount.textContent = '—'; cta.disabled = false; } })
      .finally(() => { if (mine === ticket) { amount.classList.remove('loading'); amount.classList.remove('pop'); void amount.offsetWidth; amount.classList.add('pop'); } });
  }
  box.addEventListener('click', e => {
    const tab = e.target.closest('.qb-tab');
    if (tab) {
      box.querySelectorAll('.qb-tab').forEach(b => { const on = b === tab; b.classList.toggle('on', on); b.setAttribute('aria-selected', String(on)); });
      box.querySelectorAll('.qb-panel').forEach(p => { p.hidden = p.dataset.panel !== tab.dataset.tab; });
      const panel = box.querySelector(`.qb-panel[data-panel="${tab.dataset.tab}"]`);
      select((panel.querySelector('.qb-opt.on') || panel.querySelector('.qb-opt')).dataset.slug);
      return;
    }
    const opt = e.target.closest('.qb-opt');
    if (opt) select(opt.dataset.slug);
  });
  select(cta.dataset.buy);
  /* warm the other catalogues so switching tabs is instant */
  setTimeout(() => ['EU-33', 'BALK-11', 'NUM-4'].forEach(r => catalog(r).catch(() => {})), 1500);
})();

/* Price comparison: bar chart of all six prices, our own row on top, savings badge. */
(() => {
  const sec = document.querySelector('#preisvergleich');
  if (!sec) return;
  const lang = (document.documentElement.lang || 'de').slice(0, 2);
  const locale = { de: 'de-DE', en: 'en-IE', tr: 'tr-TR', sr: 'sr-Latn-RS', mk: 'mk-MK', pl: 'pl-PL' }[lang] || 'de-DE';
  const SAVE = { de: 'Bis zu {x} günstiger', en: 'Up to {x} cheaper', tr: '{x} daha ucuz', sr: 'Do {x} jeftinije', mk: 'До {x} поевтино', pl: 'Do {x} taniej' };
  const money = n => new Intl.NumberFormat(locale, { style: 'currency', currency: 'EUR' }).format(n);
  const num = t => { const m = String(t).replace(/\s/g, '').match(/(\d+)[.,](\d{2})/); return m ? Number(m[1] + '.' + m[2]) : NaN; };
  const list = sec.querySelector('.cmp-list'), offer = sec.querySelector('.our-offer');
  if (!list || !offer) return;
  const rows = [...list.querySelectorAll('.comparison-card')];
  rows.forEach(r => { const b = document.createElement('span'); b.className = 'cmp-bar'; b.innerHTML = '<i></i>'; r.querySelector('h3').after(b); });
  const own = document.createElement('div');
  own.className = 'cmp-row'; own.setAttribute('aria-hidden', 'true');
  own.innerHTML = '<b>SofortNetz</b><span class="cmp-bar"><i></i></span><span class="cmp-price">…</span>';
  list.prepend(own);
  const save = document.createElement('p'); save.className = 'cmp-save'; save.hidden = true;
  offer.querySelector('.price').after(save);
  let shown = false;
  const draw = () => {
    const pe = offer.querySelector('.price'), ours = num(pe.textContent);
    pe.classList.toggle('na', !Number.isFinite(ours) && !/…/.test(pe.textContent));
    const others = rows.map(r => num(r.querySelector('.price').textContent));
    const all = [ours, ...others].filter(Number.isFinite);
    if (!all.length) return;
    const max = Math.max(...all) * 1.08;
    const op = own.querySelector('.cmp-price'), ot = Number.isFinite(ours) ? money(ours) : '…'; if (op.textContent !== ot) op.textContent = ot;
    const set = (el, v) => { el.querySelector('.cmp-bar i').style.width = shown && Number.isFinite(v) ? (v / max * 100).toFixed(1) + '%' : '0'; };
    set(own, ours); rows.forEach((r, i) => set(r, others[i]));
    const top = Math.max(...others.filter(Number.isFinite));
    if (Number.isFinite(ours) && Number.isFinite(top) && top > ours) { const st = '✓ ' + (SAVE[lang] || SAVE.de).replace('{x}', money(top - ours)); if (save.textContent !== st) save.textContent = st; save.hidden = false; }
  };
  new MutationObserver(draw).observe(sec, { subtree: true, childList: true, characterData: true });
  new IntersectionObserver((es, o) => { if (es.some(e => e.isIntersecting)) { shown = true; draw(); o.disconnect(); } }, { threshold: .25 }).observe(list);
  draw();
})();
