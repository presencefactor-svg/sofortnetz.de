// Product feed for Google Merchant Center: https://sofortnetz.de/api/google-feed.xml (German, EUR).
// Prices come live from the partner feed, so they always match the shop. Merchant Center fetches this file on its schedule.
// To add a plan: add its slug to PLANS and run tools/feed_images.py (one image per plan in /images/esim/).
// If the catalogue is not available the answer is 503, never an empty feed: Google then keeps the last good version.
const SOURCE = 'https://sofortnetz-api-staging.interartmarketing.workers.dev/api/feed';
const SITE = 'https://sofortnetz.de';
export const PLANS = [
  'DE_1_7', 'DE_2_15', 'DE_3_15', 'DE_3_30', 'DE_5_30', 'DE_10_30', 'DE_20_30', 'DE_50_30', 'DE_50_180',
  'EU-33_1_7', 'EU-33_3_15', 'EU-33_3_30', 'EU-33_5_30', 'EU-33_10_30', 'EU-33_20_30',
  'BALK-11_1_7', 'BALK-11_3_30', 'BALK-11_5_30', 'BALK-11_10_30', 'BALK-11_20_30'
];
// title: same wording as the purchase dialog (checkout.js, planTitle).
const REGION = {
  'DE': { title: 'Deutschland', type: 'Deutschland', where: 'in Deutschland (Netze: O2 und Vodafone)' },
  'EU-33': { title: 'Europa (33 Länder)', type: 'Europa', where: 'in 33 Ländern und Gebieten Europas, darunter Deutschland, Österreich, die Schweiz, Italien, Spanien, Frankreich, Griechenland und Kroatien' },
  'BALK-11': { title: 'Balkan (11 Länder)', type: 'Balkan', where: 'in Slowenien, Kroatien, Bosnien und Herzegowina, Serbien, Montenegro, Nordmazedonien, Albanien, Griechenland, Bulgarien, Rumänien und der Türkei' }
};
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&apos;' }[c]));

export function item(p) {
  const code = p.id.split('_')[0];
  const r = REGION[code];
  const title = `eSIM ${r.title} ${p.data_gb} GB, ${p.validity_days} Tage`;
  const description = [
    `Prepaid-eSIM mit ${p.data_gb} GB mobilen Daten für ${p.validity_days} Tage ${r.where}.`,
    'Digitale Lieferung: Den QR-Code zur Installation bekommst du nach der Zahlung per E-Mail, es wird keine Plastikkarte verschickt.',
    p.activation === 'on_first_connection' ? 'Die Laufzeit beginnt mit der ersten Verbindung zu einem unterstützten Mobilfunknetz.' : '',
    p.activation_deadline_days ? `Vor der Aktivierung maximal ${p.activation_deadline_days} Tage gültig.` : '',
    `Netzstandard: ${p.speed}.`,
    p.top_up ? 'Datenvolumen nachladbar.' : 'Nicht nachladbar.',
    'Einmalzahlung ohne Abo. Reiner Datentarif ohne Telefonnummer, Anrufe und SMS. Voraussetzung ist ein eSIM-fähiges Smartphone ohne SIM-Lock.'
  ].filter(Boolean).join(' ');
  const link = `${SITE}/tarife/?land=${code}&suche=${p.id}&plan=${p.id}&currency=eur`;
  const f = {
    id: p.id, title, description, link, image_link: `${SITE}/images/esim/${p.id.toLowerCase()}.jpg`,
    availability: 'in_stock', price: `${Number(p.price).toFixed(2)} EUR`, condition: 'new', brand: 'SofortNetz',
    identifier_exists: 'no', google_product_category: '6030', product_type: `eSIM > ${r.type}`
  };
  return '<item>' + Object.entries(f).map(([k, v]) => `<g:${k}>${esc(v)}</g:${k}>`).join('') +
    '<g:shipping><g:country>DE</g:country><g:service>E-Mail</g:service><g:price>0.00 EUR</g:price></g:shipping></item>';
}

export function build(plans) {
  const byId = new Map(plans.map((p) => [p.id, p]));
  const found = PLANS.map((id) => byId.get(id)).filter((p) => p && p.currency === 'EUR' && Number(p.price) > 0);
  if (found.length < PLANS.length / 2) throw Error(`only ${found.length} plans`);
  return '<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:g="http://base.google.com/ns/1.0"><channel>' +
    `<title>SofortNetz eSIM</title><link>${SITE}/</link><description>Prepaid-eSIM Datenpakete</description>\n` +
    found.map(item).join('\n') + '\n</channel></rss>\n';
}

export async function onRequestGet() {
  try {
    const r = await fetch(SOURCE, { cf: { cacheTtl: 900 } });
    if (!r.ok) throw Error(`source ${r.status}`);
    return new Response(build((await r.json()).plans), {
      headers: { 'Content-Type': 'application/xml; charset=utf-8', 'Cache-Control': 'public, max-age=900', 'X-Robots-Tag': 'noindex' }
    });
  } catch (e) {
    console.log('google feed failed', String(e));
    return new Response('Feed temporarily unavailable', { status: 503, headers: { 'Retry-After': '900', 'Cache-Control': 'no-store' } });
  }
}
