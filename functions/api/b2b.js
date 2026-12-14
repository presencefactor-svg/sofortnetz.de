// Partner request from /reisebueros/ and /en/travel-agencies/ (b2b.js).
// 1. Mails the request to support@sofortnetz.de (reply-to = the agency).
// 2. Sends the agency a short confirmation in its page language.
// 3. Only if the agency ticked "partner news": adds the contact to the Brevo list "Partners".
// Needs the Pages environment variable BREVO_API_KEY (secret), the same one the newsletter uses.
const SITE = 'sofortnetz.de';
const PARTNER_LIST = 13;                          // Brevo list "Partners"
const INBOX = 'support@sofortnetz.de';
const SENDER = { name: 'SofortNetz', email: 'newsletter@sofortnetz.de' };

const CONFIRM = {
  de: { subject: 'Eure Partneranfrage bei SofortNetz',
        body: (n) => `<p>Hallo ${n},</p><p>danke für eure Anfrage. Sie ist bei uns angekommen, wir melden uns innerhalb eines Werktags mit einem Vorschlag.</p><p>Viele Grüße<br>SofortNetz<br><a href="https://sofortnetz.de">sofortnetz.de</a></p>` },
  en: { subject: 'Your partner request at SofortNetz',
        body: (n) => `<p>Hello ${n},</p><p>thank you for your request. It has reached us and we will get back to you within one working day with a proposal.</p><p>Best regards<br>SofortNetz<br><a href="https://sofortnetz.de">sofortnetz.de</a></p>` },
  tr: { subject: 'SofortNetz iş ortaklığı talebiniz',
        body: (n) => `<p>Merhaba ${n},</p><p>talebiniz için teşekkürler. Talebiniz bize ulaştı; bir iş günü içinde bir öneriyle size dönüyoruz.</p><p>Saygılarımızla<br>SofortNetz<br><a href="https://sofortnetz.de">sofortnetz.de</a></p>` },
  sr: { subject: 'Vaš upit za saradnju sa SofortNetzom',
        body: (n) => `<p>Poštovani/a ${n},</p><p>hvala na upitu. Stigao je do nas i javićemo vam se s predlogom u roku od jednog radnog dana.</p><p>Srdačan pozdrav<br>SofortNetz<br><a href="https://sofortnetz.de">sofortnetz.de</a></p>` },
  mk: { subject: 'Вашето барање за соработка со SofortNetz',
        body: (n) => `<p>Почитувани ${n},</p><p>ви благодариме за барањето. Пристигна кај нас и ќе ви одговориме со предлог во рок од еден работен ден.</p><p>Со почит<br>SofortNetz<br><a href="https://sofortnetz.de">sofortnetz.de</a></p>` },
  pl: { subject: 'Wasze zapytanie partnerskie w SofortNetz',
        body: (n) => `<p>Dzień dobry ${n},</p><p>dziękujemy za zapytanie. Dotarło do nas i w ciągu jednego dnia roboczego odpowiemy z propozycją.</p><p>Pozdrawiamy<br>SofortNetz<br><a href="https://sofortnetz.de">sofortnetz.de</a></p>` }
};
const PAGES = { de: '/reisebueros/', en: '/en/travel-agencies/', tr: '/tr/seyahat-acenteleri/', sr: '/sr/turisticke-agencije/', mk: '/mk/turisticki-agencii/', pl: '/pl/biura-podrozy/' };
const INTEREST = { test: 'Test-eSIM', code: 'Rabattcode & Provision', group: 'Gruppenbestellung (ab 20)' };

const json = (body, status = 200) => new Response(JSON.stringify(body), {
  status, headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' }
});
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const clip = (v, n) => String(v == null ? '' : v).trim().slice(0, n);

async function brevo(env, path, payload) {
  const res = await fetch('https://api.brevo.com/v3/' + path, {
    method: 'POST',
    headers: { 'api-key': env.BREVO_API_KEY, 'Content-Type': 'application/json', Accept: 'application/json' },
    body: JSON.stringify(payload)
  });
  if (!res.ok && res.status !== 204) {
    console.log('brevo ' + path + ' failed', res.status, (await res.text().catch(() => '')).slice(0, 300));
  }
  return res.ok || res.status === 204;
}

export async function onRequestPost({ request, env }) {
  const origin = request.headers.get('Origin');
  let host = '';
  try { host = origin ? new URL(origin).hostname : ''; } catch { /* invalid origin */ }
  if (origin && host !== SITE && host !== 'www.' + SITE && !host.endsWith('.pages.dev')) {
    return json({ ok: false, error: 'origin' }, 403);
  }
  if (!env.BREVO_API_KEY) return json({ ok: false, error: 'not_configured' }, 503);

  let d;
  try { d = await request.json(); } catch { return json({ ok: false, error: 'bad_request' }, 400); }
  if (d.website) return json({ ok: true }); // honeypot

  const r = {
    lang: PAGES[d.lang] ? d.lang : 'en', currency: d.currency === 'GBP' ? 'GBP' : 'EUR',
    company: clip(d.company, 120), name: clip(d.name, 100), email: clip(d.email, 254).toLowerCase(),
    country: clip(d.country, 60), type: clip(d.type, 60), groups: clip(d.groups, 30),
    destinations: clip(d.destinations, 200), phone: clip(d.phone, 30), message: clip(d.message, 2000),
    interest: (Array.isArray(d.interest) ? d.interest : []).filter((k) => INTEREST[k]),
    news: d.news === true
  };
  if (!r.company || !r.name || !r.country || !r.type) return json({ ok: false, error: 'fields' }, 400);
  if (!/^[^\s@]+@[^\s@]+\.[a-z]{2,}$/i.test(r.email)) return json({ ok: false, error: 'email' }, 400);
  if (d.consent !== true) return json({ ok: false, error: 'consent' }, 400);

  const rows = [
    ['Firma', r.company], ['Ansprechperson', r.name], ['E-Mail', r.email], ['Land', r.country],
    ['Art', r.type], ['eSIMs pro Reise', r.groups], ['Rechnungswährung', r.currency], ['Reiseziele', r.destinations], ['Telefon/WhatsApp', r.phone],
    ['Interesse', r.interest.map((k) => INTEREST[k]).join(', ')], ['Partner-Infos per E-Mail', r.news ? 'ja' : 'nein'],
    ['Seite', PAGES[r.lang] + ' (' + r.lang + ')'], ['Nachricht', r.message]
  ];
  const table = rows.map(([k, v]) => `<tr><td style="padding:6px 12px 6px 0;color:#555;vertical-align:top">${k}</td><td style="padding:6px 0;white-space:pre-wrap">${esc(v || '–')}</td></tr>`).join('');

  const notified = await brevo(env, 'smtp/email', {
    sender: SENDER, to: [{ email: INBOX }], replyTo: { email: r.email, name: r.name },
    subject: `B2B-Anfrage: ${r.company} (${r.country})`,
    htmlContent: `<p>Neue Partneranfrage über ${SITE}:</p><table style="font:14px Arial,sans-serif">${table}</table>`
  });
  if (!notified) return json({ ok: false, error: 'brevo' }, 502);

  const c = CONFIRM[r.lang];
  await brevo(env, 'smtp/email', {
    sender: SENDER, to: [{ email: r.email, name: r.name }], replyTo: { email: INBOX, name: 'SofortNetz' },
    subject: c.subject, htmlContent: c.body(esc(r.name))
  });

  if (r.news) {
    await brevo(env, 'contacts', {
      email: r.email, updateEnabled: true, listIds: [PARTNER_LIST],
      attributes: { FIRSTNAME: r.name, BUSINESS_NAME: r.company, OPT_IN_SOURCE: SITE + '/b2b-' + r.lang,
                    WEBSITE: SITE, OPT_IN: true, OPT_IN_DATE: new Date().toISOString().slice(0, 10) }
    });
  }
  return json({ ok: true });
}

export const onRequest = () => json({ ok: false, error: 'method' }, 405);
