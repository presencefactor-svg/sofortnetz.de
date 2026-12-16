window.SOFORTNETZ_API = 'https://sofortnetz-api-staging.interartmarketing.workers.dev';
window.SOFORTNETZ_TEST_MODE = false;
/* One shared catalogue cache per page (16.12.2026): app.js and hero-widget.js asked for the same
   regions twice, and a burst of parallel requests sometimes got 502 from the API. Each region is now
   fetched once; a 5xx or network error is retried once after a short pause. Resolves to the plans array. */
window.SN_CATALOG = (() => {
  const cache = new Map();
  const get = (region, retry) => fetch(window.SOFORTNETZ_API + '/api/catalog?country=' + encodeURIComponent(region))
    .then(r => {
      if (r.status >= 500 && retry) return new Promise(ok => setTimeout(ok, 700)).then(() => get(region, false));
      if (!r.ok) throw Error('catalog');
      return r.json().then(d => d.plans);
    }, e => { if (retry) return new Promise(ok => setTimeout(ok, 700)).then(() => get(region, false)); throw e; });
  return region => {
    if (!cache.has(region)) {
      const p = get(region, true);
      p.catch(() => cache.delete(region));
      cache.set(region, p);
    }
    return cache.get(region);
  };
})();
