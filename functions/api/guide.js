// Agency guide download (guide.js on /en/agency-guide/, /sr/vodic-za-agencije/, /mk/vodic-za-agencii/).
// 1. Emails the download links to the visitor (in the page language), reply-to partners@.
// 2. Tells support@ that the guide was downloaded (company, country, type).
// 3. Only if the visitor ticked "partner news": adds the contact to the Brevo list "Partners" (#13).
// Needs BREVO_API_KEY (Pages secret, same as the newsletter and /api/b2b).
const SITE = 'sofortnetz.de';
const PARTNER_LIST = 13;
const INBOX = 'support@sofortnetz.de';
const REPLY_TO = { email: 'partners@sofortnetz.de', name: 'SofortNetz' };
const SENDER = { name: 'SofortNetz', email: 'newsletter@sofortnetz.de' };
const BASE = 'https://sofortnetz.de/downloads/';
const FILES = {
  en: ['sofortnetz-agency-guide-en.pdf', 'sofortnetz-esim-traveller-flyer-en.pdf'],
  sr: ['sofortnetz-vodic-za-agencije-sr.pdf', 'sofortnetz-esim-letak-za-putnike-sr.pdf'],
  mk: ['sofortnetz-vodic-za-agencii-mk.pdf', 'sofortnetz-esim-letok-za-patnici-mk.pdf']
};
const MAIL = {
  en: { subject: 'Your guide: eSIM for travel agencies',
        body: (n, g, f) => `<p>Hello ${n},</p><p>thank you for your interest. Here are your files:</p><p>• <a href="${g}">Guide: eSIM for travel agencies (PDF)</a><br>• <a href="${f}">Leaflet for travellers (PDF)</a></p><p>Would a free test eSIM be useful for your team? Just reply to this email with the destination and we'll send one.</p><p>Best regards<br>Neven, SofortNetz<br><a href="https://sofortnetz.de/en/travel-agencies/">sofortnetz.de/en/travel-agencies</a></p>` },
  sr: { subject: 'Vaš vodič: eSIM za turističke agencije',
        body: (n, g, f) => `<p>Poštovani/a ${n},</p><p>hvala na interesovanju. Evo vaših fajlova:</p><p>• <a href="${g}">Vodič: eSIM za turističke agencije (PDF)</a><br>• <a href="${f}">Letak za putnike (PDF)</a></p><p>Da li bi vašem timu bio koristan besplatan probni eSIM? Samo odgovorite na ovaj mejl s destinacijom i poslaćemo vam ga.</p><p>Srdačan pozdrav<br>Neven, SofortNetz<br><a href="https://sofortnetz.de/sr/turisticke-agencije/">sofortnetz.de/sr/turisticke-agencije</a></p>` },
  mk: { subject: 'Вашиот водич: eSIM за туристички агенции',
        body: (n, g, f) => `<p>Почитувани ${n},</p><p>ви благодариме за интересот. Еве ги вашите датотеки:</p><p>• <a href="${g}">Водич: eSIM за туристички агенции (PDF)</a><br>• <a href="${f}">Леток за патниците (PDF)</a></p><p>Дали на вашиот тим би му бил корисен бесплатен пробен eSIM? Само одговорете на оваа порака со дестинацијата и ќе ви го испратиме.</p><p>Со почит<br>Невен, SofortNetz<br><a href="https://sofortnetz.de/mk/turisticki-agencii/">sofortnetz.de/mk/turisticki-agencii</a></p>` }
};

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
  if (!res.ok && res.status !== 204) console.log('brevo ' + path + ' failed', res.status, (await res.text().catch(() => '')).slice(0, 300));
  return res.ok || res.status === 204;
}

export async function onRequestPost({ request, env }) {
  const origin = request.headers.get('Origin');
  let host = '';
  try { host = origin ? new URL(origin).hostname : ''; } catch { /* invalid origin */ }
  if (origin && host !== SITE && host !== 'www.' + SITE && !host.endsWith('.pages.dev')) return json({ ok: false, error: 'origin' }, 403);
  if (!env.BREVO_API_KEY) return json({ ok: false, error: 'not_configured' }, 503);

  let d;
  try { d = await request.json(); } catch { return json({ ok: false, error: 'bad_request' }, 400); }
  if (d.website) return json({ ok: true }); // honeypot

  const r = {
    lang: FILES[d.lang] ? d.lang : 'en',
    company: clip(d.company, 120), name: clip(d.name, 100), email: clip(d.email, 254).toLowerCase(),
    country: clip(d.country, 60), type: clip(d.type, 60), news: d.news === true
  };
  if (!r.company || !r.name || !r.country) return json({ ok: false, error: 'fields' }, 400);
  if (!/^[^\s@]+@[^\s@]+\.[a-z]{2,}$/i.test(r.email)) return json({ ok: false, error: 'email' }, 400);
  if (d.consent !== true) return json({ ok: false, error: 'consent' }, 400);

  const [g, f] = FILES[r.lang].map((x) => BASE + x);
  const m = MAIL[r.lang];
  const sent = await brevo(env, 'smtp/email', {
    sender: SENDER, to: [{ email: r.email, name: r.name }], replyTo: REPLY_TO,
    subject: m.subject, htmlContent: m.body(esc(r.name), g, f)
  });
  if (!sent) return json({ ok: false, error: 'brevo' }, 502);

  const rows = [['Firma', r.company], ['Ime', r.name], ['E-Mail', r.email], ['Zemlja', r.country], ['Vrsta', r.type],
                ['Jezik', r.lang], ['Partnerske vijesti', r.news ? 'da' : 'ne']];
  await brevo(env, 'smtp/email', {
    sender: SENDER, to: [{ email: INBOX }], replyTo: { email: r.email, name: r.name },
    subject: `Vodič preuzet: ${r.company} (${r.country})`,
    htmlContent: '<table style="font:14px Arial,sans-serif">' + rows.map(([k, v]) => `<tr><td style="padding:4px 12px 4px 0;color:#555">${k}</td><td>${esc(v || '–')}</td></tr>`).join('') + '</table>'
  });

  if (r.news) {
    await brevo(env, 'contacts', {
      email: r.email, updateEnabled: true, listIds: [PARTNER_LIST],
      attributes: { FIRSTNAME: r.name, BUSINESS_NAME: r.company, OPT_IN_SOURCE: SITE + '/guide-' + r.lang,
                    WEBSITE: SITE, OPT_IN: true, OPT_IN_DATE: new Date().toISOString().slice(0, 10) }
    });
  }
  return json({ ok: true });
}

export const onRequest = () => json({ ok: false, error: 'method' }, 405);
