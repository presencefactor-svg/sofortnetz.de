// Newsletter sign-up from the popup (newsletter.js).
// Sends the visitor Brevo's double opt-in e-mail; after the visitor clicks the link Brevo puts the
// contact on the "Subscribers" list and sends them back to the homepage with ?newsletter=ok,
// where newsletter.js shows the 10 % code. Brevo's automation then sends the welcome e-mail.
// Needs the Pages environment variable BREVO_API_KEY (secret). Optional: BREVO_LIST_ID,
// BREVO_DOI_TEMPLATES as JSON {"de":1,"en":2,"fr":3}.
const SITE = 'sofortnetz.de';           // host of this site, e.g. sofortnetz.de
const LIST_ID = 14;                // Brevo list "Subscribers"
const DOI_TEMPLATES = {"de": 13, "en": 14}; // Brevo double opt-in template id per mail language
const MAIL_LANG = {"de": "de", "en": "en", "tr": "en", "sr": "en", "mk": "en", "pl": "en"};      // page language -> mail language (welcome automation branches on it)
const HOME = {"de": "/", "en": "/en/", "tr": "/tr/", "sr": "/sr/", "mk": "/mk/", "pl": "/pl/"};             // homepage per language

const json = (body, status = 200) => new Response(JSON.stringify(body), {
  status, headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' }
});

export async function onRequestPost({ request, env }) {
  const origin = request.headers.get('Origin');
  let host = '';
  try { host = origin ? new URL(origin).hostname : ''; } catch { /* invalid origin */ }
  if (origin && host !== SITE && host !== 'www.' + SITE && !host.endsWith('.pages.dev')) {
    return json({ ok: false, error: 'origin' }, 403);
  }
  if (!env.BREVO_API_KEY) return json({ ok: false, error: 'not_configured' }, 503);

  let data;
  try { data = await request.json(); } catch { return json({ ok: false, error: 'bad_request' }, 400); }
  if (data.website) return json({ ok: true }); // honeypot field: bots fill it, people never see it

  const email = String(data.email || '').trim().toLowerCase();
  if (email.length > 254 || !/^[^\s@]+@[^\s@]+\.[a-z]{2,}$/i.test(email)) return json({ ok: false, error: 'email' }, 400);
  if (data.consent !== true) return json({ ok: false, error: 'consent' }, 400);

  let templates = DOI_TEMPLATES;
  try { if (env.BREVO_DOI_TEMPLATES) templates = JSON.parse(env.BREVO_DOI_TEMPLATES); } catch { /* keep defaults */ }
  const page = HOME[data.lang] ? data.lang : Object.keys(HOME)[0];
  const lang = MAIL_LANG[page] || Object.keys(templates)[0];

  const res = await fetch('https://api.brevo.com/v3/contacts/doubleOptinConfirmation', {
    method: 'POST',
    headers: { 'api-key': env.BREVO_API_KEY, 'Content-Type': 'application/json', Accept: 'application/json' },
    body: JSON.stringify({
      email,
      includeListIds: [Number(env.BREVO_LIST_ID || LIST_ID)],
      templateId: Number(templates[lang]),
      redirectionUrl: 'https://' + SITE + HOME[page] + '?newsletter=ok',
      // The welcome automation in Brevo picks the e-mail by this exact value, e.g. "sofortnetz.de/de".
      attributes: { OPT_IN_SOURCE: SITE + '/' + lang, WEBSITE: SITE }
    })
  });
  if (res.ok || res.status === 204) return json({ ok: true });
  const detail = await res.text().catch(() => '');
  console.log('brevo doi failed', res.status, detail.slice(0, 300));
  return json({ ok: false, error: 'brevo' }, 502);
}

// The popup asks first, so it never shows while the API key is missing.
export const onRequestGet = ({ env }) => json({ ok: !!env.BREVO_API_KEY });

export const onRequest = () => json({ ok: false, error: 'method' }, 405);
