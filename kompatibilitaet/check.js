/* eSIM-Kompatibilitätsprüfung für sofortnetz.de.
   Gerätedaten: NXTL eSIM, MIT-Lizenz (https://github.com/nxtlsim/esim-compatibility-check).
   Copyright (c) 2026 NXTL eSIM. */
(function () {
  "use strict";
  var form = document.getElementById("device-check");
  if (!form) return;
  var input = document.getElementById("device-input");
  var list = document.getElementById("device-list");
  var result = document.getElementById("device-result");
  var count = document.getElementById("device-count");
  var data = null, rows = [], active = -1, shown = [], picked = null;

  function norm(s) {
    return s.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "");
  }
  function squash(s) {
    return norm(s).replace(/[^a-z0-9]+/g, "");
  }
  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  function build() {
    rows = data.d.map(function (d, i) {
      var name = d.b + " " + d.m;
      var extra = (d.a || []).concat(d.k || []).join(" ");
      return { i: i, d: d, name: name, n: norm(name), q: squash(name + " " + extra), codes: (d.k || []).map(squash) };
    });
    if (count) count.textContent = String(rows.length);
  }

  function search(term) {
    var n = norm(term).trim(), q = squash(term);
    if (!n) return [];
    var hits = [];
    for (var i = 0; i < rows.length; i++) {
      var r = rows[i], rank = -1;
      if (r.codes.indexOf(q) > -1) rank = 0;
      else if (r.n.indexOf(n) === 0) rank = 1;
      else if (r.n.indexOf(" " + n) > -1) rank = 2;
      else if (r.q.indexOf(q) > -1) rank = 3;
      if (rank > -1) hits.push({ r: r, rank: rank });
    }
    hits.sort(function (a, b) {
      return a.rank - b.rank || a.r.name.length - b.r.name.length || a.r.name.localeCompare(b.r.name, "de");
    });
    return hits.slice(0, 8).map(function (h) { return h.r; });
  }

  function closeList() {
    list.hidden = true; list.innerHTML = ""; active = -1; shown = [];
    input.setAttribute("aria-expanded", "false");
    input.removeAttribute("aria-activedescendant");
  }

  function renderList(term) {
    shown = search(term);
    if (!shown.length) { closeList(); return; }
    list.innerHTML = shown.map(function (r, i) {
      var m = norm(r.name).indexOf(norm(term));
      var label = m > -1
        ? esc(r.name.slice(0, m)) + "<b>" + esc(r.name.slice(m, m + term.length)) + "</b>" + esc(r.name.slice(m + term.length))
        : esc(r.name);
      return '<li role="option" id="device-opt-' + i + '" data-i="' + i + '" aria-selected="false">' +
        label + '<span>' + esc(data.category[r.d.c] || "") + '</span></li>';
    }).join("");
    list.hidden = false;
    input.setAttribute("aria-expanded", "true");
    active = -1;
  }

  function move(step) {
    if (list.hidden || !shown.length) return;
    var items = list.children;
    if (active > -1) items[active].setAttribute("aria-selected", "false");
    active = (active + step + shown.length + 1) % (shown.length + 1) - 1;
    if (active > -1) {
      items[active].setAttribute("aria-selected", "true");
      input.setAttribute("aria-activedescendant", items[active].id);
      items[active].scrollIntoView({ block: "nearest" });
    } else {
      input.removeAttribute("aria-activedescendant");
    }
  }

  function chips(d) {
    if (!d.k || !d.k.length) return "";
    var used = {};
    var html = d.k.map(function (code) {
      var bad = d.x && d.x[code] !== undefined;
      if (bad) used[d.x[code]] = true;
      var region = d.r && d.r[code] ? ' · ' + esc(d.r[code]) : "";
      return '<li class="' + (bad ? "code bad" : "code") + '">' + (bad ? "✕ " : "") + esc(code) + region + "</li>";
    }).join("");
    var warn = Object.keys(used).map(function (t) {
      return "<li>" + esc(data.t[t]) + "</li>";
    }).join("");
    return '<div class="codes"><h3>Modellnummern</h3><ul class="code-list">' + html + "</ul>" +
      (warn ? '<ul class="code-warn">' + warn + "</ul>" : "") +
      '<p class="hint">Die Modellnummer steht beim iPhone unter Einstellungen → Allgemein → Info und bei Android unter Einstellungen → Über das Telefon.</p></div>';
  }

  function sources(d) {
    var hosts = d.src.map(function (u) {
      return u.replace(/^https?:\/\//, "").split("/")[0].replace(/^www\./, "");
    });
    return '<p class="sources">Herstellerangaben: ' + d.src.map(function (u, i) {
      var label = hosts[i];
      // Two links on the same host would read the same, so show the page too.
      if (hosts.indexOf(label) !== hosts.lastIndexOf(label)) {
        var parts = u.split("?")[0].split("#")[0].split("/").filter(Boolean);
        if (parts.length > 2) label += "/" + parts[parts.length - 1];
      }
      return '<a href="' + esc(u) + '" target="_blank" rel="noopener nofollow">' + esc(label) + " ↗</a>";
    }).join(" · ") + "</p>";
  }

  function render(r) {
    picked = r;
    var d = r.d;
    var cta = d.s === "no"
      ? '<a class="button outline" href="/so-funktionierts/">So funktioniert eine eSIM ↗</a>'
      : '<a class="button green" href="/tarife/">Passende Tarife ansehen <span>↗</span></a>';
    result.innerHTML =
      '<article class="device-card ' + d.s + '">' +
        '<div class="device-top"><span class="badge">' + esc(data.status[d.s]) + "</span>" +
        '<span class="kind">' + esc(data.category[d.c] || "") + "</span></div>" +
        "<h2>" + esc(d.b + " " + d.m) + "</h2>" +
        "<p class=\"device-note\">" + esc(data.t[d.n]) + "</p>" +
        chips(d) + sources(d) +
        '<div class="device-cta">' + cta + "</div>" +
      "</article>";
    result.hidden = false;
  }

  function miss(term) {
    picked = null;
    result.innerHTML =
      '<article class="device-card unknown"><div class="device-top"><span class="badge">Nicht in der Liste</span></div>' +
      "<h2>" + esc(term) + "</h2>" +
      "<p class=\"device-note\">Dieses Gerät steht nicht in unserer Liste. Das heißt nicht, dass es kein eSIM kann – die Liste deckt die verbreiteten Modelle ab. Prüfe am Gerät: iPhone unter Einstellungen → Mobilfunk, Android unter Einstellungen → Verbindungen → SIM-Manager. Wenn dort „eSIM hinzufügen“ steht, funktioniert unsere eSIM.</p>" +
      '<div class="device-cta"><a class="button outline" href="mailto:support@sofortnetz.de">Support fragen ↗</a></div></article>';
    result.hidden = false;
  }

  function choose(i) {
    var r = shown[i];
    if (!r) return;
    input.value = r.name;
    closeList();
    render(r);
    result.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }

  function load() {
    if (data) return Promise.resolve();
    return fetch("/kompatibilitaet/devices.json?v=20261214")
      .then(function (r) { if (!r.ok) throw new Error("http " + r.status); return r.json(); })
      .then(function (j) { data = j; build(); });
  }

  var pending = null;
  function ready() {
    if (!pending) pending = load().catch(function () {
      pending = null;
      result.innerHTML = '<article class="device-card unknown"><p class="device-note">Die Geräteliste konnte nicht geladen werden. Lade die Seite neu oder prüfe direkt am Gerät, ob sich eine eSIM hinzufügen lässt.</p></article>';
      result.hidden = false;
      throw new Error("load failed");
    });
    return pending;
  }

  input.addEventListener("focus", function () { ready().catch(function () {}); }, { once: true });
  input.addEventListener("input", function () {
    var term = input.value.trim();
    if (term.length < 2) { closeList(); return; }
    ready().then(function () {
      if (input.value.trim().length >= 2) renderList(input.value.trim());
    }).catch(function () {});
  });
  input.addEventListener("keydown", function (e) {
    if (e.key === "ArrowDown") { e.preventDefault(); move(1); }
    else if (e.key === "ArrowUp") { e.preventDefault(); move(-1); }
    else if (e.key === "Escape") { closeList(); }
    else if (e.key === "Enter") {
      e.preventDefault();
      if (!list.hidden && shown.length) choose(active > -1 ? active : 0);
      else form.dispatchEvent(new Event("submit", { cancelable: true }));
    }
  });
  list.addEventListener("mousedown", function (e) {
    var li = e.target.closest("li[data-i]");
    if (li) { e.preventDefault(); choose(Number(li.dataset.i)); }
  });
  document.addEventListener("click", function (e) {
    if (!form.contains(e.target)) closeList();
  });
  form.addEventListener("submit", function (e) {
    e.preventDefault();
    var term = input.value.trim();
    if (!term) return;
    ready().then(function () {
      var hits = search(term);
      closeList();
      if (hits.length) render(hits[0]); else miss(term);
      result.scrollIntoView({ behavior: "smooth", block: "nearest" });
    }).catch(function () {});
  });
  document.querySelectorAll("[data-device]").forEach(function (b) {
    b.addEventListener("click", function () {
      input.value = b.dataset.device;
      ready().then(function () {
        var hits = search(b.dataset.device);
        if (hits.length) { input.value = hits[0].name; render(hits[0]); }
        else miss(b.dataset.device);
        result.scrollIntoView({ behavior: "smooth", block: "nearest" });
      }).catch(function () {});
    });
  });
})();
