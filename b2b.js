// Partner request form on /reisebueros/ and /en/travel-agencies/ -> POST /api/b2b
(function () {
  var form = document.getElementById('b2b-form');
  if (!form) return;
  var msgs = JSON.parse(form.getAttribute('data-msgs') || '{}');
  var status = form.querySelector('.b2b-status');
  var button = form.querySelector('button[type=submit]');

  // "Test-eSIM anfordern" etc. tick the matching interest box before scrolling to the form.
  document.querySelectorAll('[data-interest]').forEach(function (link) {
    link.addEventListener('click', function () {
      var box = form.querySelector('input[name=interest][value="' + link.getAttribute('data-interest') + '"]');
      if (box) box.checked = true;
    });
  });

  function show(text, kind) { status.textContent = text; status.className = 'b2b-status ' + (kind || ''); }

  form.addEventListener('submit', function (ev) {
    ev.preventDefault();
    var f = form.elements;
    var required = ['company', 'name', 'email', 'country', 'type'];
    var missing = required.some(function (n) { return !String(f[n].value).trim(); });
    if (missing || !f.consent.checked || !/^[^\s@]+@[^\s@]+\.[a-z]{2,}$/i.test(f.email.value.trim())) {
      show(msgs.err_fields, 'err'); return;
    }
    var data = {
      lang: document.documentElement.lang,
      company: f.company.value, name: f.name.value, email: f.email.value, country: f.country.value,
      type: f.type.value, groups: f.groups.value, currency: f.currency.value, destinations: f.destinations.value, phone: f.phone.value,
      interest: Array.prototype.filter.call(form.querySelectorAll('input[name=interest]'), function (b) { return b.checked; }).map(function (b) { return b.value; }),
      message: f.message.value, consent: f.consent.checked, news: f.news.checked, website: f.website.value
    };
    button.disabled = true; show(msgs.sending);
    fetch('/api/b2b', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data) })
      .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { return r.ok && j.ok; }); })
      .then(function (ok) {
        if (ok) { form.reset(); show(msgs.ok, 'ok'); } else { show(msgs.err, 'err'); }
      })
      .catch(function () { show(msgs.err, 'err'); })
      .then(function () { button.disabled = false; });
  });
})();
