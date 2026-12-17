// Agency guide download form (/en/agency-guide/, /sr/vodic-za-agencije/, /mk/vodic-za-agencii/) -> POST /api/guide
(function () {
  var form = document.getElementById('guide-form');
  if (!form) return;
  var msgs = JSON.parse(form.getAttribute('data-msgs') || '{}');
  var status = form.querySelector('.b2b-status');
  var button = form.querySelector('button[type=submit]');
  var done = document.getElementById('guide-done');
  function show(text, kind) { status.textContent = text || ''; status.className = 'b2b-status ' + (kind || ''); }
  form.addEventListener('submit', function (ev) {
    ev.preventDefault();
    var f = form.elements;
    var missing = ['company', 'name', 'email', 'country'].some(function (n) { return !String(f[n].value).trim(); });
    if (missing || !f.consent.checked || !/^[^\s@]+@[^\s@]+\.[a-z]{2,}$/i.test(f.email.value.trim())) { show(msgs.err_fields, 'err'); return; }
    var data = { lang: form.getAttribute('data-lang'), company: f.company.value, name: f.name.value, email: f.email.value,
                 country: f.country.value, type: f.type.value, consent: f.consent.checked, news: f.news.checked, website: f.website.value };
    button.disabled = true; show(msgs.sending);
    fetch('/api/guide', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data) })
      .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { return r.ok && j.ok; }); })
      .then(function (ok) {
        if (!ok) { show(msgs.err, 'err'); button.disabled = false; return; }
        show('');
        Array.prototype.forEach.call(form.querySelectorAll('label, button[type=submit]'), function (el) { el.style.display = 'none'; });
        done.style.display = 'block';
        done.scrollIntoView({ behavior: 'smooth', block: 'center' });
        if (window.gtag) { try { window.gtag('event', 'generate_lead', { form: 'agency_guide', language: data.lang }); } catch (e) {} }
      })
      .catch(function () { show(msgs.err, 'err'); button.disabled = false; });
  });
})();
