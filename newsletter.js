/* SofortNetz: newsletter popup ("10 % off your first eSIM").
   Shows once, a few seconds after the first page view and only after the cookie notice has been answered,
   so the two never sit on top of each other. Sign-up goes to /api/newsletter (Pages Function) which
   starts Brevo's double opt-in; after the confirmation link Brevo sends the visitor back with
   ?newsletter=ok and this script shows the code. Loaded by consent.js. */
(function () {
  'use strict';
  if (window.__nlPopup) return;
  window.__nlPopup = true;

  var KEY = 'sn_newsletter';
  var CODE = 'WELCOME10';
  var DELAY = 6000;
  var SNOOZE_DAYS = 30;
  var SKIP = /^\/(bestellung|meine-esims|en\/my-esims|checkout|impressum|datenschutz|rueckerstattung|refund|reisebueros|en\/travel-agencies|tr\/seyahat-acenteleri|sr\/turisticke-agencije|mk\/turisticki-agencii|pl\/biura-podrozy|en\/agency-guide|sr\/vodic-za-agencije|mk\/vodic-za-agencii)/;
  var PRIVACY = '/datenschutz#newsletter';

  var TEXT = {
 "de": {
  "badge": "10 % Rabatt",
  "title": "Deine erste eSIM 10 % günstiger",
  "lead": "Melde dich für den SofortNetz-Newsletter an: Reisetipps, neue Länder und exklusive Angebote, höchstens zweimal im Monat. Als Dankeschön bekommst du einen 10-%-Code.",
  "placeholder": "Deine E-Mail-Adresse",
  "button": "Code sichern",
  "sending": "Wird gesendet…",
  "consent": "Ich möchte den Newsletter per E-Mail erhalten. Abmeldung jederzeit mit einem Klick. Details in der",
  "privacy": "Datenschutzerklärung",
  "later": "Nein danke",
  "close": "Schließen",
  "errEmail": "Bitte gib eine gültige E-Mail-Adresse ein.",
  "errConsent": "Bitte bestätige, dass du den Newsletter erhalten möchtest.",
  "errServer": "Das hat leider nicht geklappt. Bitte versuch es später noch einmal.",
  "checkTitle": "Fast geschafft!",
  "checkBody": "Wir haben dir eine E-Mail an {email} geschickt. Klicke auf den Bestätigungslink darin, dann zeigen wir dir deinen 10-%-Code. Keine Mail da? Schau im Spam-Ordner nach.",
  "ok": "Alles klar",
  "doneTitle": "Danke, du bist dabei!",
  "doneBody": "Hier ist dein Code für 10 % Rabatt. Gib ihn beim Bezahlen auf der Stripe-Seite unter „Gutscheincode hinzufügen“ ein.",
  "copy": "Kopieren",
  "copied": "Kopiert ✓",
  "doneHint": "Wir schicken dir den Code auch per E-Mail. Nicht mit anderen Gutscheinen kombinierbar.",
  "shop": "Tarife ansehen"
 },
 "en": {
  "badge": "10 % off",
  "title": "Get 10 % off your first eSIM",
  "lead": "Join the newsletter: travel tips, new destinations and exclusive deals, at most twice a month. As a thank-you you get a 10 % code.",
  "placeholder": "Your e-mail address",
  "button": "Get my code",
  "sending": "Sending…",
  "consent": "I want to receive the newsletter by e-mail. Unsubscribe any time with one click. Details in the",
  "privacy": "privacy policy",
  "later": "No thanks",
  "close": "Close",
  "errEmail": "Please enter a valid e-mail address.",
  "errConsent": "Please confirm that you want to receive the newsletter.",
  "errServer": "Sorry, that did not work. Please try again later.",
  "checkTitle": "Almost there!",
  "checkBody": "We sent an e-mail to {email}. Click the confirmation link in it and we will show you your 10 % code. Nothing arrived? Check your spam folder.",
  "ok": "Got it",
  "doneTitle": "Thanks, you're in!",
  "doneBody": "Here is your 10 % code. Enter it at checkout on the Stripe page under “Add promotion code”.",
  "copy": "Copy",
  "copied": "Copied ✓",
  "doneHint": "We also send you the code by e-mail. Cannot be combined with other codes.",
  "shop": "See plans"
 },
 "fr": {
  "badge": "-10 %",
  "title": "-10 % sur votre première eSIM",
  "lead": "Inscrivez-vous à la newsletter : conseils de voyage, nouvelles destinations et offres exclusives, deux fois par mois au maximum. En remerciement, vous recevez un code de 10 %.",
  "placeholder": "Votre adresse e-mail",
  "button": "Recevoir mon code",
  "sending": "Envoi…",
  "consent": "Je souhaite recevoir la newsletter par e-mail. Désinscription à tout moment en un clic. Détails dans la",
  "privacy": "politique de confidentialité",
  "later": "Non merci",
  "close": "Fermer",
  "errEmail": "Veuillez saisir une adresse e-mail valide.",
  "errConsent": "Veuillez confirmer que vous souhaitez recevoir la newsletter.",
  "errServer": "Désolé, cela n’a pas fonctionné. Veuillez réessayer plus tard.",
  "checkTitle": "Presque terminé !",
  "checkBody": "Nous avons envoyé un e-mail à {email}. Cliquez sur le lien de confirmation et nous vous afficherons votre code de 10 %. Rien reçu ? Vérifiez vos spams.",
  "ok": "Compris",
  "doneTitle": "Merci, vous êtes inscrit !",
  "doneBody": "Voici votre code de 10 %. Saisissez-le lors du paiement sur la page Stripe, sous « Ajouter un code promotionnel ».",
  "copy": "Copier",
  "copied": "Copié ✓",
  "doneHint": "Nous vous envoyons aussi le code par e-mail. Non cumulable avec d’autres codes.",
  "shop": "Voir les forfaits"
 },
 "tr": {
  "badge": "%10 indirim",
  "title": "İlk eSIM’inde %10 indirim",
  "lead": "Bültene kaydol: seyahat ipuçları, yeni ülkeler ve özel fırsatlar, ayda en fazla iki kez. Teşekkür olarak %10 indirim kodu alırsın.",
  "placeholder": "E-posta adresin",
  "button": "Kodu al",
  "sending": "Gönderiliyor…",
  "consent": "Bülteni e-posta ile almak istiyorum. Tek tıkla istediğim zaman ayrılabilirim. Ayrıntılar:",
  "privacy": "Gizlilik politikası",
  "later": "Hayır, teşekkürler",
  "close": "Kapat",
  "errEmail": "Lütfen geçerli bir e-posta adresi gir.",
  "errConsent": "Lütfen bülteni almak istediğini onayla.",
  "errServer": "Maalesef olmadı. Lütfen daha sonra tekrar dene.",
  "checkTitle": "Neredeyse tamam!",
  "checkBody": "{email} adresine bir e-posta gönderdik. İçindeki onay bağlantısına tıkla, %10 kodunu göstereceğiz. Gelmedi mi? Spam klasörüne bak.",
  "ok": "Tamam",
  "doneTitle": "Teşekkürler, kaydoldun!",
  "doneBody": "İşte %10 indirim kodun. Ödeme sırasında Stripe sayfasında “Promosyon kodu ekle” alanına gir.",
  "copy": "Kopyala",
  "copied": "Kopyalandı ✓",
  "doneHint": "Kodu ayrıca e-postayla da gönderiyoruz. Diğer kodlarla birleştirilemez.",
  "shop": "Tarifelere bak"
 },
 "sr": {
  "badge": "10 % popusta",
  "title": "Prvi eSIM 10 % jeftinije",
  "lead": "Prijavi se na newsletter: savjeti za putovanja, nove zemlje i ekskluzivne ponude, najviše dva puta mjesečno. Kao zahvalu dobijaš kod za 10 % popusta.",
  "placeholder": "Tvoja e-mail adresa",
  "button": "Uzmi kod",
  "sending": "Šalje se…",
  "consent": "Želim da primam newsletter e-mailom. Odjava u svakom trenutku jednim klikom. Detalji u",
  "privacy": "izjavi o zaštiti podataka",
  "later": "Ne, hvala",
  "close": "Zatvori",
  "errEmail": "Unesi ispravnu e-mail adresu.",
  "errConsent": "Potvrdi da želiš da primaš newsletter.",
  "errServer": "Nažalost nije uspjelo. Pokušaj ponovo kasnije.",
  "checkTitle": "Još samo jedan korak!",
  "checkBody": "Poslali smo e-mail na {email}. Klikni na link za potvrdu i pokazaćemo ti kod za 10 %. Nema poruke? Provjeri spam.",
  "ok": "U redu",
  "doneTitle": "Hvala, prijavljen si!",
  "doneBody": "Evo tvog koda za 10 % popusta. Unesi ga pri plaćanju na Stripe stranici pod „Dodaj promotivni kod“.",
  "copy": "Kopiraj",
  "copied": "Kopirano ✓",
  "doneHint": "Kod ti šaljemo i e-mailom. Ne može se kombinovati s drugim kodovima.",
  "shop": "Pogledaj tarife"
 },
 "mk": {
  "badge": "10 % попуст",
  "title": "Првата eSIM 10 % поевтино",
  "lead": "Пријави се на билтенот: совети за патување, нови земји и ексклузивни понуди, најмногу двапати месечно. Како благодарност добиваш код за 10 % попуст.",
  "placeholder": "Твојата е-пошта",
  "button": "Земи код",
  "sending": "Се испраќа…",
  "consent": "Сакам да го добивам билтенот по е-пошта. Одјава во секое време со еден клик. Детали во",
  "privacy": "изјавата за приватност",
  "later": "Не, благодарам",
  "close": "Затвори",
  "errEmail": "Внеси валидна е-пошта.",
  "errConsent": "Потврди дека сакаш да го добиваш билтенот.",
  "errServer": "За жал, не успеа. Обиди се повторно подоцна.",
  "checkTitle": "Уште само еден чекор!",
  "checkBody": "Испративме е-порака на {email}. Кликни на линкот за потврда и ќе ти го покажеме кодот за 10 %. Нема порака? Провери во спам.",
  "ok": "Во ред",
  "doneTitle": "Благодариме, пријавен си!",
  "doneBody": "Еве го твојот код за 10 % попуст. Внеси го при плаќање на Stripe страницата под „Додај промотивен код“.",
  "copy": "Копирај",
  "copied": "Копирано ✓",
  "doneHint": "Кодот ти го праќаме и по е-пошта. Не може да се комбинира со други кодови.",
  "shop": "Види тарифи"
 },
 "pl": {
  "badge": "10% rabatu",
  "title": "10% rabatu na pierwszą eSIM",
  "lead": "Zapisz się do newslettera: porady podróżne, nowe kierunki i oferty tylko dla subskrybentów, najwyżej dwa razy w miesiącu. W podziękowaniu dostaniesz kod na 10%.",
  "placeholder": "Twój adres e-mail",
  "button": "Odbierz kod",
  "sending": "Wysyłanie…",
  "consent": "Chcę otrzymywać newsletter e-mailem. Możesz zrezygnować w każdej chwili jednym kliknięciem. Szczegóły w",
  "privacy": "polityce prywatności",
  "later": "Nie, dziękuję",
  "close": "Zamknij",
  "errEmail": "Podaj prawidłowy adres e-mail.",
  "errConsent": "Potwierdź, że chcesz otrzymywać newsletter.",
  "errServer": "Niestety coś poszło nie tak. Spróbuj ponownie później.",
  "checkTitle": "Już prawie!",
  "checkBody": "Wysłaliśmy e-mail na adres {email}. Kliknij w nim link potwierdzający, a pokażemy Ci kod na 10%. Nic nie przyszło? Sprawdź folder ze spamem.",
  "ok": "Rozumiem",
  "doneTitle": "Dziękujemy, jesteś na liście!",
  "doneBody": "Oto Twój kod na 10%. Wpisz go przy płatności na stronie Stripe w polu „Dodaj kod promocyjny”.",
  "copy": "Kopiuj",
  "copied": "Skopiowano ✓",
  "doneHint": "Kod wyślemy Ci też e-mailem. Nie łączy się z innymi kodami.",
  "shop": "Zobacz pakiety"
 }
};
  var lang = (document.documentElement.lang || 'de').slice(0, 2).toLowerCase();
  var t = TEXT[lang] || TEXT.de;

  var CSS = ".nl-overlay{position:fixed;inset:0;z-index:2147483001;display:flex;align-items:center;justify-content:center;padding:16px;background:rgba(5,10,22,.72);backdrop-filter:blur(3px);animation:nl-fade .25s ease}.nl-card{position:relative;width:100%;max-width:440px;box-sizing:border-box;padding:30px 28px 22px;background:linear-gradient(160deg,#13213D 0%,#0B1428 100%);color:#F8FAFC;border:1px solid #2A3E5E;border-radius:20px;box-shadow:0 30px 80px rgba(0,0,0,.6);font:15px/1.55 Figtree,system-ui,-apple-system,\"Segoe UI\",sans-serif;text-align:center;animation:nl-up .3s ease}.nl-badge{display:inline-block;margin-bottom:12px;padding:6px 14px;border-radius:999px;background:#38BDF8;color:#06101F;font-weight:800;font-size:13px;letter-spacing:.02em}.nl-title{margin:0 0 10px;font:800 24px/1.2 Figtree,system-ui,sans-serif;letter-spacing:-.02em;color:#F8FAFC}.nl-lead{margin:0 0 18px;color:#C3D2E6;font-size:14.5px}.nl-row{display:flex;gap:8px}.nl-input{flex:1;min-width:0;padding:13px 14px;border:1px solid #34507A;border-radius:12px;background:#0A1222;color:#F8FAFC;font:15px Figtree,system-ui,sans-serif}.nl-input:focus{outline:2px solid #38BDF8;outline-offset:1px}.nl-btn{display:inline-block;padding:13px 18px;border:0;border-radius:12px;background:#38BDF8;color:#06101F;font:800 15px/1.2 Figtree,system-ui,sans-serif;cursor:pointer;text-decoration:none;white-space:nowrap}.nl-btn:hover{background:#7DD3FC}.nl-btn:disabled{opacity:.6;cursor:wait}.nl-wide{display:block;width:100%;box-sizing:border-box;margin-top:6px}.nl-consent{display:flex;gap:9px;align-items:flex-start;margin:14px 0 0;text-align:left;font-size:12.5px;line-height:1.5;color:#9FB3CE;cursor:pointer}.nl-consent input{margin:2px 0 0;width:16px;height:16px;flex:none;accent-color:#38BDF8}.nl-consent a{color:#38BDF8}.nl-trap{position:absolute;left:-9999px;width:1px;height:1px;opacity:0}.nl-msg{min-height:0;margin:8px 0 0;font-size:13px}.nl-err{color:#FCA5A5}.nl-later{margin-top:10px;padding:6px;border:0;background:none;color:#8DA2BF;font:13px Figtree,system-ui,sans-serif;text-decoration:underline;cursor:pointer}.nl-x{position:absolute;top:10px;right:12px;width:34px;height:34px;border:0;border-radius:50%;background:transparent;color:#8DA2BF;font-size:24px;line-height:1;cursor:pointer}.nl-x:hover{background:#1E2E4C;color:#fff}.nl-icon{width:56px;height:56px;margin:0 auto 12px;border-radius:50%;background:#38BDF8;color:#06101F;font:800 26px/56px system-ui,sans-serif}.nl-code{display:flex;align-items:center;justify-content:space-between;gap:10px;margin:0 0 10px;padding:12px 12px 12px 18px;border:2px dashed #38BDF8;border-radius:14px;background:#0A1222}.nl-code strong{font:800 24px/1 ui-monospace,Menlo,Consolas,monospace;letter-spacing:.08em;color:#F8FAFC}.nl-copy{padding:9px 12px;border:1px solid #38BDF8;border-radius:10px;background:transparent;color:#38BDF8;font:700 13px Figtree,system-ui,sans-serif;cursor:pointer}.nl-small{margin:0 0 14px;font-size:12.5px;color:#9FB3CE}@keyframes nl-fade{from{opacity:0}}@keyframes nl-up{from{opacity:0;transform:translateY(16px) scale(.98)}}@media(max-width:480px){.nl-card{padding:26px 18px 18px}.nl-row{flex-direction:column}.nl-title{font-size:21px}}@media(prefers-reduced-motion:reduce){.nl-overlay,.nl-card{animation:none}}";

  function read() { try { return JSON.parse(localStorage.getItem(KEY) || 'null'); } catch (e) { return null; } }
  function save(state) { try { localStorage.setItem(KEY, JSON.stringify({ s: state, time: Date.now() })); } catch (e) { /* private mode */ } }

  var box = null, lastFocus = null;
  function css() {
    if (document.getElementById('nl-css')) return;
    var st = document.createElement('style'); st.id = 'nl-css'; st.textContent = CSS; document.head.appendChild(st);
  }
  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  function close(state) {
    if (!box) return;
    if (state) save(state);
    box.remove(); box = null;
    document.removeEventListener('keydown', onKey);
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }
  function onKey(ev) { if (ev.key === 'Escape') close(box && box.getAttribute('data-done') ? null : 'dismissed'); }

  function shell(labelText) {
    css();
    lastFocus = document.activeElement;
    box = el('div', 'nl-overlay');
    var card = el('div', 'nl-card');
    card.setAttribute('role', 'dialog'); card.setAttribute('aria-modal', 'true'); card.setAttribute('aria-label', labelText);
    card.lang = TEXT[lang] ? lang : 'de';
    var x = el('button', 'nl-x', '×'); x.type = 'button'; x.setAttribute('aria-label', t.close);
    x.addEventListener('click', function () { close(box.getAttribute('data-done') ? null : 'dismissed'); });
    box.addEventListener('click', function (ev) { if (ev.target === box) close(box.getAttribute('data-done') ? null : 'dismissed'); });
    card.appendChild(x);
    box.appendChild(card);
    document.body.appendChild(box);
    document.addEventListener('keydown', onKey);
    return card;
  }

  function openForm() {
    if (box) return;
    var card = shell(t.title);
    card.appendChild(el('div', 'nl-badge', t.badge));
    card.appendChild(el('h2', 'nl-title', t.title));
    card.appendChild(el('p', 'nl-lead', t.lead));
    var form = el('form', 'nl-form'); form.noValidate = true;
    var input = el('input', 'nl-input'); input.type = 'email'; input.name = 'email'; input.required = true;
    input.autocomplete = 'email'; input.placeholder = t.placeholder; input.setAttribute('aria-label', t.placeholder);
    var trap = el('input', 'nl-trap'); trap.name = 'website'; trap.tabIndex = -1; trap.autocomplete = 'off'; trap.setAttribute('aria-hidden', 'true');
    var btn = el('button', 'nl-btn', t.button); btn.type = 'submit';
    var row = el('div', 'nl-row'); row.appendChild(input); row.appendChild(btn);
    var lab = el('label', 'nl-consent');
    var cb = el('input'); cb.type = 'checkbox'; cb.required = true;
    var span = el('span', null, t.consent + ' ');
    var a = el('a', null, t.privacy); a.href = PRIVACY; a.target = '_blank'; a.rel = 'noopener';
    span.appendChild(a); lab.appendChild(cb); lab.appendChild(span);
    var msg = el('p', 'nl-msg'); msg.setAttribute('role', 'status');
    form.appendChild(row); form.appendChild(trap); form.appendChild(lab); form.appendChild(msg);
    card.appendChild(form);
    var later = el('button', 'nl-later', t.later); later.type = 'button';
    later.addEventListener('click', function () { close('dismissed'); });
    card.appendChild(later);
    setTimeout(function () { try { input.focus({ preventScroll: true }); } catch (e) { input.focus(); } }, 50);

    form.addEventListener('submit', function (ev) {
      ev.preventDefault();
      msg.className = 'nl-msg';
      var email = input.value.trim();
      if (!/^[^\s@]+@[^\s@]+\.[a-z]{2,}$/i.test(email)) { msg.textContent = t.errEmail; msg.className = 'nl-msg nl-err'; input.focus(); return; }
      if (!cb.checked) { msg.textContent = t.errConsent; msg.className = 'nl-msg nl-err'; cb.focus(); return; }
      btn.disabled = true; btn.textContent = t.sending;
      fetch('/api/newsletter', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ email: email, consent: true, lang: lang, website: trap.value })
      }).then(function (r) { return r.json().catch(function () { return { ok: false }; }); })
        .then(function (res) {
          if (!res.ok) throw new Error(res.error || 'error');
          save('pending');
          box.setAttribute('data-done', '1');
          while (card.childNodes.length > 1) card.removeChild(card.lastChild);
          card.appendChild(el('div', 'nl-icon', '✉'));
          card.appendChild(el('h2', 'nl-title', t.checkTitle));
          card.appendChild(el('p', 'nl-lead', t.checkBody.replace('{email}', email)));
          var ok = el('button', 'nl-btn nl-wide', t.ok); ok.type = 'button';
          ok.addEventListener('click', function () { close(null); });
          card.appendChild(ok); ok.focus();
        })
        .catch(function () {
          btn.disabled = false; btn.textContent = t.button;
          msg.textContent = t.errServer; msg.className = 'nl-msg nl-err';
        });
    });
  }

  function openCode() {
    var card = shell(t.doneTitle);
    box.setAttribute('data-done', '1');
    card.appendChild(el('div', 'nl-icon', '✓'));
    card.appendChild(el('h2', 'nl-title', t.doneTitle));
    card.appendChild(el('p', 'nl-lead', t.doneBody));
    var code = el('div', 'nl-code');
    var c = el('strong', null, CODE);
    var copy = el('button', 'nl-copy', t.copy); copy.type = 'button';
    copy.addEventListener('click', function () {
      var done = function () { copy.textContent = t.copied; };
      if (navigator.clipboard) navigator.clipboard.writeText(CODE).then(done, done); else done();
    });
    code.appendChild(c); code.appendChild(copy);
    card.appendChild(code);
    card.appendChild(el('p', 'nl-small', t.doneHint));
    var go = el('a', 'nl-btn nl-wide', t.shop); go.href = '/tarife/';
    go.addEventListener('click', function () { close(null); });
    card.appendChild(go);
  }

  function consentOpen() { return !!document.querySelector('.sn-consent, .eb-consent'); }

  function start() {
    var params = new URLSearchParams(location.search);
    if (params.get('newsletter') === 'ok') {
      save('subscribed');
      params.delete('newsletter');
      var q = params.toString();
      try { history.replaceState(null, '', location.pathname + (q ? '?' + q : '') + location.hash); } catch (e) { /* ignore */ }
      openCode();
      return;
    }
    if (SKIP.test(location.pathname) || params.has('plan')) return;
    var st = read();
    if (st && (st.s === 'subscribed' || st.s === 'pending')) return;
    if (st && st.s === 'dismissed' && Date.now() - st.time < SNOOZE_DAYS * 864e5) return;
    var waited = 0;
    (function wait() {
      if (box) return;
      if (consentOpen() || document.querySelector('.order-modal[open], dialog[open]')) { setTimeout(wait, 1500); return; }
      if (waited < DELAY) { waited += 1000; setTimeout(wait, 1000); return; }
      fetch('/api/newsletter', { headers: { Accept: 'application/json' } })
        .then(function (r) { return r.json(); })
        .then(function (res) { if (res && res.ok) openForm(); })
        .catch(function () { /* sign-up not available: stay quiet */ });
    })();
  }

  document.addEventListener('click', function (ev) {
    var t2 = ev.target.closest && ev.target.closest('[data-newsletter]');
    if (!t2) return;
    ev.preventDefault();
    openForm();
  });

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start);
  else start();
})();
