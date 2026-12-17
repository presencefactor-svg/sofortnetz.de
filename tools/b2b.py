#!/usr/bin/env python3
"""B2B landing page for travel agencies and tour operators.

Builds reisebueros/index.html (de) and en/travel-agencies/index.html (en) from the texts below.
The form posts to functions/api/b2b.js (Brevo). Run: python3 tools/b2b.py
"""
import html, json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from b2b_i18n import T_MORE, VALIDITY

ROOT = pathlib.Path(__file__).resolve().parent.parent
PATHS = {"de": "/reisebueros/", "en": "/en/travel-agencies/", "tr": "/tr/seyahat-acenteleri/",
         "sr": "/sr/turisticke-agencije/", "mk": "/mk/turisticki-agencii/", "pl": "/pl/biura-podrozy/"}
LANG_NAMES = {"de": "Deutsch", "en": "English", "tr": "Türkçe", "sr": "Srpski", "mk": "Македонски", "pl": "Polski"}
HOMES = {"de": "index.html", "en": "en/index.html", "tr": "tr/index.html", "sr": "sr/index.html", "mk": "mk/index.html", "pl": "pl/index.html"}
CSS = """
.b2b-hero{display:grid;grid-template-columns:1.15fr .85fr;gap:48px;align-items:center}
.b2b-hero .page-intro{padding-bottom:30px}
.b2b-actions{display:flex;flex-wrap:wrap;gap:14px;margin-top:28px}
.b2b-guide{margin:18px 0 0;font-size:14.5px}
.b2b-guide a{color:#7DD3FC;text-decoration:underline;text-underline-offset:3px}
.b2b-card{background:linear-gradient(160deg,#162A52,#111C33);border:1px solid #38BDF8;border-radius:20px;padding:30px;box-shadow:0 30px 70px rgba(2,8,23,.5)}
.b2b-card .eyebrow{margin-bottom:14px}
.b2b-card ul{list-style:none;margin:0;padding:0;display:grid;gap:14px}
.b2b-card li{display:flex;gap:14px;align-items:flex-start;color:#DCE6F2;font-size:15px;line-height:1.55}
.b2b-card li b{display:block;color:#F8FAFC}
.b2b-card li i{flex:none;width:34px;height:34px;border-radius:10px;display:grid;place-items:center;background:rgba(56,189,248,.14);color:#7DD3FC;font-style:normal;font-weight:700}
.b2b-offers{display:grid;grid-template-columns:repeat(3,1fr);gap:22px}
.b2b-offers article{background:#111C33;border:1px solid #2A3E5E;border-radius:16px;padding:28px;display:flex;flex-direction:column}
.b2b-offers article>span{color:#38BDF8;font-size:12px;letter-spacing:.1em;font-weight:700}
.b2b-offers h3{font-size:23px;margin:18px 0 12px}
.b2b-offers p{font-size:14px;line-height:1.75;margin:0 0 18px}
.b2b-offers .text-link{margin-top:auto}
.b2b-group{display:grid;grid-template-columns:.9fr 1.1fr;gap:48px;align-items:start}
.b2b-tiers{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin:26px 0 14px}
.b2b-tiers div{background:linear-gradient(160deg,#162A52,#111C33);border:1px solid #38BDF8;border-radius:16px;padding:22px}
.b2b-tiers span{display:block;font-size:13px;color:#9FB5D1;margin-bottom:6px}
.b2b-tiers b{font-family:Manrope,Arial,sans-serif;font-size:44px;letter-spacing:-.04em;color:#F8FAFC;line-height:1.1}
.b2b-note{font-size:13px;line-height:1.7;margin:0}
.b2b-note.small{font-size:12px;color:#8FA3BF;margin-top:10px}
.b2b-tiers b{white-space:nowrap}.b2b-tiers .deal{grid-column:1/-1}.b2b-tiers .deal b{font-size:22px;line-height:1.3;display:block;padding-top:4px}
.b2b-valid{list-style:none;margin:20px 0 0;padding:0;display:grid;gap:10px}
.b2b-valid li{position:relative;padding-left:28px;font-size:14.5px;line-height:1.6;color:#DCE6F2}
.b2b-valid li::before{content:"✓";position:absolute;left:0;top:0;width:20px;height:20px;border-radius:50%;background:rgba(52,211,153,.16);color:#6EE7B7;font-size:12px;display:grid;place-items:center}
.b2b-steps{list-style:none;margin:0;padding:0;display:grid;gap:12px;counter-reset:st}
.b2b-steps li{counter-increment:st;display:flex;gap:16px;background:#111C33;border:1px solid #2A3E5E;border-radius:14px;padding:18px 20px}
.b2b-steps li::before{content:counter(st);flex:none;width:32px;height:32px;border-radius:50%;display:grid;place-items:center;background:rgba(56,189,248,.14);color:#7DD3FC;font-weight:700}
.b2b-steps b{display:block;color:#F8FAFC;margin-bottom:3px}
.b2b-steps p{margin:0;font-size:14px;line-height:1.65}
.b2b-uses{display:grid;grid-template-columns:repeat(4,1fr);gap:16px}
.b2b-uses div{border-top:1px solid #365173;padding-top:20px}
.b2b-uses h3{font-size:18px;margin:0 0 10px;letter-spacing:-.02em}
.b2b-uses p{font-size:13.5px;line-height:1.7;margin:0}
.b2b-uses a{color:#7DD3FC;text-decoration:underline;text-underline-offset:3px}
.b2b-form-wrap{display:grid;grid-template-columns:.8fr 1.2fr;gap:56px;align-items:start}
.b2b-form{background:#0D172B;border:1px solid #2A3E5E;border-radius:20px;padding:30px;display:grid;grid-template-columns:1fr 1fr;gap:16px}
.b2b-form label{display:flex;flex-direction:column;gap:7px;font-size:12px;font-weight:600;color:#9FB5D1}
.b2b-form .full{grid-column:1/-1}
.b2b-form input,.b2b-form select,.b2b-form textarea{padding:13px 14px;border-radius:10px;border:1px solid #365173;background:#111C33;color:#F8FAFC;font:inherit;font-size:15px;font-weight:400}
.b2b-form textarea{min-height:110px;resize:vertical}
.b2b-form input:focus,.b2b-form select:focus,.b2b-form textarea:focus{outline:none;border-color:#38BDF8;box-shadow:0 0 0 3px rgba(56,189,248,.2)}
.b2b-form fieldset{border:0;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:10px}
.b2b-form legend{font-size:12px;font-weight:600;color:#9FB5D1;margin-bottom:9px;padding:0}
.b2b-form .chip{flex-direction:row;align-items:center;gap:8px;padding:9px 13px;border:1px solid #365173;border-radius:999px;font-weight:500;color:#DCE6F2;cursor:pointer;font-size:13px}
.b2b-form .chip:has(input:checked){border-color:#38BDF8;background:rgba(56,189,248,.12)}
.b2b-form .chip input,.b2b-form .check input{flex:none;margin:2px 0 0;accent-color:#38BDF8;padding:0;width:16px;height:16px}
.b2b-form .check{flex-direction:row;align-items:flex-start;gap:10px;font-weight:400;font-size:12.5px;line-height:1.6;color:#AFC1D9}
.b2b-form .check a{color:#7DD3FC;text-decoration:underline}
.b2b-form .hp{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}
.b2b-form button{justify-self:start}
.b2b-status{grid-column:1/-1;margin:0;font-size:14px}
.b2b-status.ok{color:#6EE7B7}.b2b-status.err{color:#FCA5A5}
.b2b-contact{margin-top:26px;font-size:14px;line-height:1.8}
.b2b-contact a{color:#7DD3FC;text-decoration:underline}
@media(max-width:900px){.b2b-hero,.b2b-form-wrap,.b2b-group{grid-template-columns:1fr;gap:24px}.b2b-offers{grid-template-columns:1fr}.b2b-uses{grid-template-columns:1fr 1fr}}
@media(max-width:600px){.b2b-form{grid-template-columns:1fr;padding:22px 16px}.b2b-uses{grid-template-columns:1fr}.b2b-card{padding:22px}}
"""

T = {
 "de": dict(
  title="eSIM für Reisebüros & Reiseveranstalter | SofortNetz",
  desc="eSIM-Datenpakete für Reisegruppen: kostenlose Test-eSIM, eigener Rabattcode und Provision für Reisebüros, Gruppenanfragen für Busreisen und Rundreisen.",
  skip="Zum Inhalt",
  eyebrow="FÜR REISEBÜROS, REISEVERANSTALTER &amp; BUSREISEN",
  h1="Mobiles Internet für eure Gruppen.<br><em>Ab der ersten Minute.</em>",
  intro="Eure Reisenden installieren die eSIM vor der Abfahrt und sind bei der Ankunft online – ohne SIM-Kauf vor Ort und ohne Roaming-Überraschung. Ihr bekommt dafür eine Test-eSIM, einen eigenen Rabattcode und ab 20 eSIMs bis zu 30 % Mengenrabatt.",
  cta1="Partneranfrage senden", cta2="Test-eSIM anfordern",
  card_eyebrow="WAS IHR BEKOMMT",
  card=[("1","Kostenlose Test-eSIM","Zum Ausprobieren im Team, bevor ihr sie empfehlt."),
        ("%","Eigener Rabattcode","Für eure Kundinnen und Kunden, dazu Provision auf jede Buchung über euren Link."),
        ("↗","Mengenrabatt","20–50 eSIMs: 25 % Rabatt. 51–100 eSIMs: 30 % Rabatt auf die Preise im Shop.")],
  offers_eyebrow="DREI WEGE ZUR ZUSAMMENARBEIT", offers_h2="Fangt klein an. <em>Oder gleich mit der ganzen Gruppe.</em>",
  offers=[("01","Test-eSIM","Wir schicken euch eine kostenlose eSIM für ein Reiseziel eurer Wahl. So seht ihr selbst, wie Kauf, QR-Code und Installation ablaufen.","Test-eSIM anfordern ↗","test"),
          ("02","Rabattcode &amp; Provision","Ihr bekommt einen eigenen Code für eure Reisenden und einen Partnerlink. Für jede Buchung über euren Link erhaltet ihr eine Provision. Konditionen stimmen wir mit euch ab.","Code anfragen ↗","code"),
          ("03","Gruppenbestellung","Ab 20 eSIMs bestellt ihr gesammelt mit Mengenrabatt: eine Rechnung, eine Zahlung, alle eSIMs mit Übersicht und Anleitung.","Gruppe bestellen ↗","group")],
  grp_eyebrow="GRUPPENBESTELLUNG", grp_h2="Ab 20 eSIMs <em>mit Mengenrabatt.</em>",
  grp_note="Rabatt auf die Preise, die im Shop für das jeweilige Paket angezeigt werden. Rechnung in EUR oder GBP (GBP zum Tageskurs am Rechnungstag). Über 100 eSIMs: Preis auf Anfrage.",
  tiers=[("20–50 eSIMs","−25 %"),("51–100 eSIMs","−30 %")],
  steps=[("Bestellliste","Ihr nennt Reiseziel, Paket, Anzahl und Reisetermin – gern mit Namen der Teilnehmenden."),
         ("Rechnung","Wir schicken euch die Rechnung mit dem Mengenrabatt."),
         ("eSIMs für alle","Nach Zahlungseingang bekommt ihr für jede Person einen Link zur Ein-Klick-Installation und den QR-Code, dazu eine Übersicht, wer welche eSIM hat, und eine Installationsanleitung.")],
  uses_eyebrow="TYPISCHE EINSÄTZE", uses_h2="Wo eine eSIM der Gruppe am meisten hilft.",
  uses=[("Balkan-Rundreisen","Eine eSIM für 11 Länder der Region, statt an jeder Grenze neu zu suchen. 3 GB ab 10 €.","/tarife/?land=BALK-11","Balkan-Paket ansehen"),
        ("Fernreisen","Pakete für einzelne Länder wie USA, Japan, Thailand oder Türkei – für Gruppen- und Studienreisen.","/tarife/","Reiseziele ansehen"),
        ("Europa-Rundreisen","Ein Paket für mehrere EU-Länder – praktisch bei Bus- und Städtereisen.","/esim/europa/","eSIM Europa"),
        ("Klassen- &amp; Vereinsfahrten","Kein Vertrag und kein Abo: Jede Person bekommt nur das Paket für die Reise.","/kompatibilitaet/","Geräte prüfen")],
  form_eyebrow="PARTNERANFRAGE", form_h2="Erzählt uns kurz von euren Reisen.",
  form_intro="Wir melden uns innerhalb eines Werktags per E-Mail mit einem Vorschlag. Die Anfrage ist unverbindlich.",
  contact='Lieber direkt? Schreibt an <a href="mailto:support@sofortnetz.de?subject=Partneranfrage%20Reiseb%C3%BCro">support@sofortnetz.de</a>. Wir antworten auf Deutsch, Englisch und Bosnisch/Kroatisch/Serbisch.',
  f_company="Firma *", f_name="Ansprechperson *", f_email="E-Mail *", f_country="Land *",
  f_type="Art des Unternehmens *",
  types=["Reisebüro","Reiseveranstalter","Busreiseunternehmen","Incoming-Agentur","Schule / Verein","Sonstiges"],
  f_groups="eSIMs pro Reise (ca.)",
  groups=["unter 20","20–50","51–100","über 100"],
  f_currency="Rechnungswährung",
  f_dest="Hauptreiseziele", f_dest_ph="z. B. Kroatien, Montenegro, Deutschland",
  f_phone="Telefon / WhatsApp", f_phone_ph="mit Ländervorwahl, optional",
  f_interest="Interesse an",
  interest=[("test","Test-eSIM"),("code","Rabattcode &amp; Provision"),("group","Gruppenbestellung (ab 20 eSIMs)")],
  f_msg="Nachricht", f_msg_ph="Reiseziel, Termin, Anzahl eSIMs, gewünschtes Paket …",
  f_consent='Ich bin einverstanden, dass SofortNetz meine Angaben zur Bearbeitung dieser Anfrage speichert und mich dazu kontaktiert. Mehr in der <a href="/datenschutz">Datenschutzerklärung</a>. *',
  f_news="Ich möchte gelegentlich Partner-Infos und Angebote per E-Mail erhalten (jederzeit abbestellbar).",
  submit="Anfrage senden", choose="Bitte wählen",
  sending="Wird gesendet …",
  ok="Danke! Eure Anfrage ist angekommen. Wir melden uns innerhalb eines Werktags.",
  err="Das hat leider nicht geklappt. Bitte schreibt uns direkt an support@sofortnetz.de.",
  err_fields="Bitte füllt alle Pflichtfelder aus und bestätigt die Einwilligung.",
  faq_eyebrow="HÄUFIGE FRAGEN", faq_h2="Was Reisebüros meistens wissen wollen.",
  faq=[("Was kostet die Zusammenarbeit?","Nichts. Es gibt keine Grundgebühr und keine Mindestabnahme. Eure Reisenden zahlen nur das Paket, das sie buchen."),
       ("Wie wird eine Gruppenbestellung bezahlt?","Per Rechnung in EUR oder GBP, die wir nach eurer Bestellliste erstellen. Nach Zahlungseingang bekommt ihr die eSIMs."),
       ("Wie verteilen wir die eSIMs an die Gruppe?","Ihr bekommt für jede Person einen Link zur Ein-Klick-Installation und den QR-Code, eine Übersicht, welche eSIM zu welcher Person gehört, und eine Installationsanleitung zum Weiterleiten. So gebt ihr jeder Person genau ihre eSIM."),
       ("Welche Handys funktionieren?","Das Gerät muss eSIM unterstützen und darf keine Netzsperre haben. Mit unserem <a href=\"/kompatibilitaet/\">Geräte-Check</a> prüft ihr über 400 Modelle."),
       ("Wie bekommen die Reisenden ihre eSIM?","Nach der Zahlung kommt der QR-Code mit Installationsanleitung per E-Mail, meist innerhalb weniger Minuten. Ein Versand ist nicht nötig."),
       ("Ist eine Telefonnummer dabei?","Die meisten Pakete sind reine Datentarife: Anrufe und Nachrichten laufen über Apps wie WhatsApp, die eigene Nummer bleibt auf der normalen SIM erreichbar. Für Großbritannien und die USA gibt es auch <a href=\"/esim-mit-nummer/\">eSIMs mit eigener Telefonnummer</a>."),
       ("Für welche Länder gibt es Pakete?","Für Deutschland, Europa, den Balkan und viele weitere Reiseziele. Die aktuelle Liste mit Preisen findet ihr unter <a href=\"/tarife/\">Reiseziele</a>.")],
 ),
 "en": dict(
  title="eSIM for travel agencies & tour operators | SofortNetz",
  desc="eSIM data plans for travel groups: a free test eSIM, your own discount code and commission for travel agencies, and group quotes for coach tours and round trips.",
  skip="Skip to content",
  eyebrow="FOR TRAVEL AGENCIES, TOUR OPERATORS &amp; COACH TOURS",
  h1="Mobile data for your groups.<br><em>From the first minute.</em>",
  intro="Your travellers install the eSIM before departure and are online when they land – no SIM shopping on arrival and no roaming surprises. You get a test eSIM, your own discount code and up to 30 % volume discount from 20 eSIMs.",
  cta1="Send a partner request", cta2="Request a test eSIM",
  card_eyebrow="WHAT YOU GET",
  card=[("1","Free test eSIM","Try it in your team before you recommend it."),
        ("%","Your own discount code","For your customers, plus commission on every booking through your link."),
        ("↗","Volume discount","20–50 eSIMs: 25 % off. 51–100 eSIMs: 30 % off the prices in our shop.")],
  offers_eyebrow="THREE WAYS TO WORK TOGETHER", offers_h2="Start small. <em>Or with the whole group.</em>",
  offers=[("01","Test eSIM","We send you a free eSIM for a destination of your choice, so you can see for yourself how buying, the QR code and installation work.","Request a test eSIM ↗","test"),
          ("02","Discount code &amp; commission","You get your own code for your travellers and a partner link. Every booking through your link earns you a commission. We agree the terms with you.","Ask for a code ↗","code"),
          ("03","Group order","From 20 eSIMs you order in one go with a volume discount: one invoice, one payment, every eSIM with an overview and instructions.","Place a group order ↗","group")],
  grp_eyebrow="GROUP ORDERS", grp_h2="From 20 eSIMs <em>with a volume discount.</em>",
  grp_note="Discount on the price shown in our shop for each plan. Invoice in EUR or GBP (GBP at the exchange rate on the invoice date). Over 100 eSIMs: price on request.",
  tiers=[("20–50 eSIMs","−25 %"),("51–100 eSIMs","−30 %")],
  steps=[("Order list","Tell us destination, plan, quantity and travel dates – with participants' names if you like."),
         ("Invoice","We send you the invoice with the volume discount."),
         ("eSIMs for everyone","Once the payment has arrived, you get a one-click installation link and a QR code for each person, plus an overview of who has which eSIM and installation instructions.")],
  uses_eyebrow="TYPICAL USES", uses_h2="Where an eSIM helps a group most.",
  uses=[("Balkan round trips","One eSIM for 11 countries in the region instead of a new SIM at every border. 3 GB from €10.","/tarife/?land=BALK-11","See the Balkan plan"),
        ("Long-haul trips","Single-country plans such as the USA, Japan, Thailand or Turkey – for group and study tours.","/tarife/","See destinations"),
        ("Europe tours","One plan for several EU countries – handy for coach and city tours.","/esim/europa/","eSIM Europe"),
        ("School &amp; club trips","No contract, no subscription: each person only gets the plan for the trip.","/kompatibilitaet/","Check devices")],
  form_eyebrow="PARTNER REQUEST", form_h2="Tell us briefly about your trips.",
  form_intro="We reply within one working day by email with a proposal. The request is not binding.",
  contact='Prefer email? Write to <a href="mailto:support@sofortnetz.de?subject=Partner%20request%20travel%20agency">support@sofortnetz.de</a>. We reply in English, German and Bosnian/Croatian/Serbian.',
  f_company="Company *", f_name="Contact person *", f_email="Email *", f_country="Country *",
  f_type="Type of business *",
  types=["Travel agency","Tour operator","Coach tour company","Incoming agency","School / club","Other"],
  f_groups="eSIMs per trip (approx.)",
  groups=["under 20","20–50","51–100","over 100"],
  f_currency="Invoice currency",
  f_dest="Main destinations", f_dest_ph="e.g. Croatia, Montenegro, Germany",
  f_phone="Phone / WhatsApp", f_phone_ph="with country code, optional",
  f_interest="Interested in",
  interest=[("test","Test eSIM"),("code","Discount code &amp; commission"),("group","Group order (20+ eSIMs)")],
  f_msg="Message", f_msg_ph="Destination, dates, number of eSIMs, preferred plan …",
  f_consent='I agree that SofortNetz stores my details to handle this request and contacts me about it. More in the <a href="/datenschutz">privacy policy</a>. *',
  f_news="I would like to receive occasional partner news and offers by email (unsubscribe at any time).",
  submit="Send request", choose="Please choose",
  sending="Sending …",
  ok="Thank you! Your request has arrived. We will get back to you within one working day.",
  err="Sorry, that did not work. Please write to us directly at support@sofortnetz.de.",
  err_fields="Please fill in all required fields and confirm your consent.",
  faq_eyebrow="FAQ", faq_h2="What travel agencies usually ask.",
  faq=[("What does working with you cost?","Nothing. There is no fee and no minimum volume. Your travellers only pay for the plan they book."),
       ("How is a group order paid?","By invoice in EUR or GBP, which we prepare from your order list. You get the eSIMs once the payment has arrived."),
       ("How do we hand the eSIMs out to the group?","You get a one-click installation link and a QR code for each person, an overview of which eSIM belongs to which person, and installation instructions to pass on. That way each person gets exactly their eSIM."),
       ("Which phones work?","The device must support eSIM and must not be network-locked. Our <a href=\"/kompatibilitaet/\">device check</a> covers more than 400 models."),
       ("How do travellers get their eSIM?","After payment the QR code with installation instructions arrives by email, usually within a few minutes. Nothing is shipped."),
       ("Is a phone number included?","Most plans are data only: calls and messages work through apps such as WhatsApp, and the traveller's own number stays reachable on their normal SIM. For the UK and the USA there are also <a href=\"/en/esim-with-number/\">eSIMs with a local phone number</a>."),
       ("Which countries are covered?","Germany, Europe, the Balkans and many other destinations. The current list with prices is under <a href=\"/tarife/\">Destinations</a>.")],
 ),
}
T.update(T_MORE)
for _l, _v in VALIDITY.items():
    _t = T[_l]
    _t["valid"], _t["valid_x"] = _v["valid"], _v["valid_x"]
    _t["tiers"] = _t["tiers"] + [_v["tier3"]]
    _t["card"] = _t["card"][:2] + [(_t["card"][2][0], _t["card"][2][1], _v["card"])]
    _t["grp_note"] = re.sub(r"\s*[^.]*100[^.]*\.$", "", _t["grp_note"])  # drop the old "over 100: on request" sentence
    _t["faq"] = _t["faq"][:3] + [_v["faq"]] + _t["faq"][3:]

def chrome(lang):
    src = (ROOT / HOMES[lang]).read_text()
    a = src.index('<a class="skip"'); b = src.index("</header>") + len("</header>")
    c = src.index("<footer>"); d = src.index("</footer>") + len("</footer>")
    header, footer = src[a:b], src[c:d]
    # language switcher: every language points at its twin B2B page
    links = "".join(
        f'<a href="{PATHS[l]}" aria-current="page">{n}</a>' if l == lang else
        f'<a href="{PATHS[l]}" hreflang="{l}" lang="{l}">{n}</a>' for l, n in LANG_NAMES.items())
    header = re.sub(r'(<details class="languages"><summary>[^<]*</summary><div>).*?(</div></details>)',
                    lambda m: m.group(1) + links + m.group(2), header, flags=re.S)
    return header, footer

def page(lang):
    t = T[lang]; e = html.escape
    url = "https://sofortnetz.de" + PATHS[lang]
    header, footer = chrome(lang)
    card = "".join(f"<li><i>{i}</i><span><b>{h}</b>{p}</span></li>" for i, h, p in t["card"])
    offers = "".join(f'<article><span>{n}</span><h3>{h}</h3><p>{p}</p><a class="text-link" href="#anfrage" data-interest="{k}">{l}</a></article>' for n, h, p, l, k in t["offers"])
    uses = "".join(f'<div><h3>{h}</h3><p>{p} <a href="{href}">{l} ↗</a></p></div>' for h, p, href, l in t["uses"])
    types = "".join(f"<option>{x}</option>" for x in t["types"])
    groups = "".join(f"<option>{x}</option>" for x in t["groups"])
    interest = "".join(f'<label class="chip"><input type="checkbox" name="interest" value="{k}">{l}</label>' for k, l in t["interest"])
    tiers = "".join(f"<div{' class=\"deal\"' if i == 2 else ''}><span>{a}</span><b>{b}</b></div>" for i, (a, b) in enumerate(t["tiers"]))
    valid = "".join(f"<li>{v}</li>" for v in t["valid"])
    steps = "".join(f"<li><span><b>{h}</b><p>{p}</p></span></li>" for h, p in t["steps"])
    faq = "".join(f"<details><summary>{q}<span>+</span></summary><p>{a}</p></details>" for q, a in t["faq"])
    alternates = "".join(f'<link rel="alternate" hreflang="{l}" href="https://sofortnetz.de{p}">' for l, p in PATHS.items()) + '<link rel="alternate" hreflang="x-default" href="https://sofortnetz.de/en/travel-agencies/">'
    msgs = {k: t[k] for k in ("sending", "ok", "err", "err_fields")}
    ld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in t["faq"]]}, ensure_ascii=False)
    return f"""<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{t['title']}</title><meta name="description" content="{e(t['desc'])}"><meta name="robots" content="index,follow"><meta name="theme-color" content="#0A1020"><meta property="og:title" content="{t['title']}"><meta property="og:description" content="{e(t['desc'])}"><meta property="og:type" content="website"><meta property="og:url" content="{url}"><link rel="canonical" href="{url}">{alternates}<link rel="icon" href="/favicon.svg?v=20261109c" type="image/svg+xml"><link rel="stylesheet" href="/style.css?v=20261207-flags"><link rel="stylesheet" href="/theme-dark.css?v=20261109c"><script src="/api-config.js?v=20261017" defer></script><script src="/app.js?v=20261213-i18n" defer></script><script src="/b2b.js?v=20261214" defer></script><script type="application/ld+json">{ld}</script><style>{CSS}</style></head><body>{header}<main id="main">
<section class="wrap b2b-hero"><div class="page-intro"><p class="eyebrow">{t['eyebrow']}</p><h1>{t['h1']}</h1><p>{t['intro']}</p><div class="b2b-actions"><a class="button green" href="#anfrage">{t['cta1']} <span>↗</span></a><a class="button outline" href="#anfrage" data-interest="test">{t['cta2']}</a></div><p class="b2b-guide"><a href="{GUIDE_LINK[lang][0]}">{GUIDE_LINK[lang][1]}</a></p></div><aside class="b2b-card"><p class="eyebrow">{t['card_eyebrow']}</p><ul>{card}</ul></aside></section>
<section class="section wrap"><div class="section-heading"><div><p class="eyebrow">{t['offers_eyebrow']}</p><h2>{t['offers_h2']}</h2></div></div><div class="b2b-offers">{offers}</div></section>
<section class="section wrap b2b-group" id="gruppen"><div><p class="eyebrow">{t['grp_eyebrow']}</p><h2>{t['grp_h2']}</h2><div class="b2b-tiers">{tiers}</div><p class="b2b-note">{t['grp_note']}</p><ul class="b2b-valid">{valid}</ul><p class="b2b-note small">{t['valid_x']}</p></div><ol class="b2b-steps">{steps}</ol></section>
<section class="section wrap"><div class="section-heading"><div><p class="eyebrow">{t['uses_eyebrow']}</p><h2>{t['uses_h2']}</h2></div></div><div class="b2b-uses">{uses}</div></section>
<section class="section wrap b2b-form-wrap" id="anfrage"><div><p class="eyebrow">{t['form_eyebrow']}</p><h2>{t['form_h2']}</h2><p>{t['form_intro']}</p><p class="b2b-contact">{t['contact']}</p></div>
<form class="b2b-form" id="b2b-form" novalidate data-msgs='{e(json.dumps(msgs, ensure_ascii=False))}'>
<label>{t['f_company']}<input name="company" required maxlength="120" autocomplete="organization"></label>
<label>{t['f_name']}<input name="name" required maxlength="100" autocomplete="name"></label>
<label>{t['f_email']}<input name="email" type="email" required maxlength="254" autocomplete="email"></label>
<label>{t['f_country']}<input name="country" required maxlength="60" autocomplete="country-name"></label>
<label>{t['f_type']}<select name="type" required><option value="">{t['choose']}</option>{types}</select></label>
<label>{t['f_groups']}<select name="groups"><option value="">{t['choose']}</option>{groups}</select></label>
<label>{t['f_currency']}<select name="currency"><option>EUR</option><option>GBP</option></select></label>
<label>{t['f_phone']}<input name="phone" type="tel" maxlength="30" placeholder="{t['f_phone_ph']}" autocomplete="tel"></label>
<label class="full">{t['f_dest']}<input name="destinations" maxlength="200" placeholder="{t['f_dest_ph']}"></label>
<fieldset class="full"><legend>{t['f_interest']}</legend>{interest}</fieldset>
<label class="full">{t['f_msg']}<textarea name="message" maxlength="2000" placeholder="{t['f_msg_ph']}"></textarea></label>
<label class="hp" aria-hidden="true">Website<input name="website" tabindex="-1" autocomplete="off"></label>
<label class="check full"><input type="checkbox" name="consent" required><span>{t['f_consent']}</span></label>
<label class="check full"><input type="checkbox" name="news"><span>{t['f_news']}</span></label>
<button class="button green" type="submit">{t['submit']} <span>↗</span></button>
<p class="b2b-status" role="status" aria-live="polite"></p>
</form></section>
<section class="section wrap faq-section"><div><p class="eyebrow">{t['faq_eyebrow']}</p><h2>{t['faq_h2']}</h2></div><div class="faq-list">{faq}</div></section>
</main>{footer}<dialog id="purchase"><button class="close" aria-label="×">×</button><div id="purchase-content"></div></dialog></body></html>
"""


# ---------------------------------------------------------------------------
# Free agency guide: download pages (en, sr, mk) -> functions/api/guide.js
# PDFs are built by tools/agency_guide.py into downloads/.
GUIDE_PATHS = {"en": "/en/agency-guide/", "sr": "/sr/vodic-za-agencije/", "mk": "/mk/vodic-za-agencii/"}
GUIDE_FILES = {
    "en": ("sofortnetz-agency-guide-en.pdf", "sofortnetz-esim-traveller-flyer-en.pdf"),
    "sr": ("sofortnetz-vodic-za-agencije-sr.pdf", "sofortnetz-esim-letak-za-putnike-sr.pdf"),
    "mk": ("sofortnetz-vodic-za-agencii-mk.pdf", "sofortnetz-esim-letok-za-patnici-mk.pdf"),
}
# link from every B2B page to the guide in its language (de/tr/pl -> English guide)
GUIDE_LINK = {
    "de": ("/en/agency-guide/", "Kostenloser Leitfaden für Reisebüros (PDF, Englisch) ↗"),
    "en": ("/en/agency-guide/", "Free guide for travel agencies (PDF) ↗"),
    "tr": ("/en/agency-guide/", "Acenteler için ücretsiz rehber (PDF, İngilizce) ↗"),
    "sr": ("/sr/vodic-za-agencije/", "Besplatan vodič za agencije (PDF) ↗"),
    "mk": ("/mk/vodic-za-agencii/", "Бесплатен водич за агенции (PDF) ↗"),
    "pl": ("/en/agency-guide/", "Bezpłatny poradnik dla biur podróży (PDF, po angielsku) ↗"),
}
GT = {
 "en": dict(
  title="Free guide: eSIM for travel agencies (PDF) | SofortNetz",
  desc="Free PDF guide for travel agencies and tour operators: what an eSIM is, which phones work, how group orders work and how your agency earns from it. With a leaflet for travellers.",
  eyebrow="FREE GUIDE FOR TRAVEL AGENCIES",
  h1="eSIM for your travellers.<br><em>The guide for agencies.</em>",
  intro="Four pages that explain what an eSIM is, how to offer it to groups and how your agency earns from it – plus a one-page leaflet you can hand to your travellers.",
  inside_title="What's inside",
  inside=["What an eSIM is – explained so you can explain it to travellers",
          "Example: a group of 30 in the Balkans, with prices and your margin",
          "Which phones work",
          "How a group order works, step by step",
          "Timeline for the trip and the questions travellers ask",
          "Bonus: a leaflet for travellers with space for your agency's name"],
  form_title="Get the guide", form_intro="Enter your details and download the guide straight away. We'll also email you the links.",
  f_company="Company *", f_name="Name *", f_email="Email *", f_country="Country *", f_type="Type of business",
  consent='I agree that SofortNetz stores my details to send me the guide. More in the <a href="/datenschutz">privacy policy</a>. *',
  news="Send me occasional partner news and offers by email (unsubscribe at any time).",
  submit="Download the guide",
  ok_title="Your guide is ready", ok_text="Download it below. We have also emailed you the links.",
  dl_guide="Guide (PDF)", dl_flyer="Leaflet for travellers (PDF)",
  more="Want a free test eSIM or group prices? See our offer for travel agencies →",
 ),
 "sr": dict(
  title="Besplatan vodič: eSIM za turističke agencije (PDF) | SofortNetz",
  desc="Besplatan PDF vodič za turističke agencije i organizatore putovanja: šta je eSIM, koji telefoni rade, kako izgleda grupna narudžba i kako agencija zarađuje. Uz letak za putnike.",
  eyebrow="BESPLATAN VODIČ ZA TURISTIČKE AGENCIJE",
  h1="eSIM za vaše putnike.<br><em>Vodič za agencije.</em>",
  intro="Četiri strane koje objašnjavaju šta je eSIM, kako da ga ponudite grupama i kako vaša agencija na njemu zarađuje – uz letak na jednoj strani koji dajete putnicima.",
  inside_title="Šta je unutra",
  inside=["Šta je eSIM – objašnjeno tako da ga lako objasnite putnicima",
          "Primer: grupa od 30 putnika na Balkanu, s cenama i vašom zaradom",
          "Koji telefoni rade",
          "Kako izgleda grupna narudžba, korak po korak",
          "Vremenski plan za putovanje i pitanja koja putnici postavljaju",
          "Bonus: letak za putnike s mestom za naziv vaše agencije"],
  form_title="Preuzmite vodič", form_intro="Unesite podatke i odmah preuzmite vodič. Linkove vam šaljemo i mejlom.",
  f_company="Firma *", f_name="Ime i prezime *", f_email="E-mail *", f_country="Zemlja *", f_type="Vrsta firme",
  consent='Saglasan/na sam da SofortNetz čuva moje podatke radi slanja vodiča. Više u <a href="/datenschutz">politici privatnosti</a>. *',
  news="Želim povremeno da primam partnerske novosti i ponude mejlom (odjava u bilo kom trenutku).",
  submit="Preuzmite vodič",
  ok_title="Vaš vodič je spreman", ok_text="Preuzmite ga ispod. Linkove smo vam poslali i mejlom.",
  dl_guide="Vodič (PDF)", dl_flyer="Letak za putnike (PDF)",
  more="Želite besplatan probni eSIM ili grupne cene? Pogledajte ponudu za agencije →",
 ),
 "mk": dict(
  title="Бесплатен водич: eSIM за туристички агенции (PDF) | SofortNetz",
  desc="Бесплатен PDF водич за туристички агенции и организатори на патувања: што е eSIM, кои телефони работат, како изгледа групна нарачка и како агенцијата заработува. Со леток за патниците.",
  eyebrow="БЕСПЛАТЕН ВОДИЧ ЗА ТУРИСТИЧКИ АГЕНЦИИ",
  h1="eSIM за вашите патници.<br><em>Водич за агенции.</em>",
  intro="Четири страници што објаснуваат што е eSIM, како да им го понудите на групите и како вашата агенција заработува од него – со леток на една страница што им го давате на патниците.",
  inside_title="Што има внатре",
  inside=["Што е eSIM – објаснето така што лесно ќе им го објасните на патниците",
          "Пример: група од 30 патници на Балканот, со цени и вашата заработка",
          "Кои телефони работат",
          "Како изгледа групна нарачка, чекор по чекор",
          "Временски план за патувањето и прашања што ги поставуваат патниците",
          "Бонус: леток за патниците со место за името на вашата агенција"],
  form_title="Преземете го водичот", form_intro="Внесете ги податоците и веднаш преземете го водичот. Линковите ви ги праќаме и по е-пошта.",
  f_company="Фирма *", f_name="Име и презиме *", f_email="Е-пошта *", f_country="Земја *", f_type="Вид на фирма",
  consent='Се согласувам SofortNetz да ги чува моите податоци за да ми го испрати водичот. Повеќе во <a href="/datenschutz">политиката за приватност</a>. *',
  news="Сакам повремено да добивам партнерски новости и понуди по е-пошта (одјава во секое време).",
  submit="Преземете го водичот",
  ok_title="Вашиот водич е подготвен", ok_text="Преземете го подолу. Линковите ви ги испративме и по е-пошта.",
  dl_guide="Водич (PDF)", dl_flyer="Леток за патниците (PDF)",
  more="Сакате бесплатен пробен eSIM или групни цени? Погледнете ја понудата за агенции →",
 ),
}
GUIDE_CSS = """
.g-hero{display:grid;grid-template-columns:1.05fr .95fr;gap:56px;align-items:center;padding-top:56px;padding-bottom:40px}
.g-cover{position:relative;justify-self:center;width:min(330px,100%);isolation:isolate}
.g-cover img{position:relative;z-index:2;width:100%;height:auto;display:block;border-radius:10px;box-shadow:0 40px 80px rgba(2,8,23,.6);transform:rotate(-3deg)}
.g-cover img.back{position:absolute;inset:0;z-index:1;transform:rotate(6deg) translate(70px,18px);opacity:.9}
.g-inside{list-style:none;margin:22px 0 0;padding:0;display:grid;gap:10px}
.g-inside li{position:relative;padding-left:30px;color:#DCE6F2;font-size:15px;line-height:1.55}
.g-inside li::before{content:"✓";position:absolute;left:0;top:1px;width:20px;height:20px;border-radius:50%;background:rgba(52,211,153,.16);color:#6EE7B7;font-size:12px;display:grid;place-items:center}
.g-done{display:none;grid-column:1/-1;background:linear-gradient(160deg,#123524,#0D172B);border:1px solid #34D399;border-radius:16px;padding:24px}
.g-done h3{margin:0 0 6px;font-size:22px}.g-done p{margin:0 0 16px}
.g-done .b2b-actions{margin-top:0}
.g-more{margin-top:22px;font-size:14px}.g-more a{color:#7DD3FC;text-decoration:underline;text-underline-offset:3px}
@media(max-width:900px){.g-hero{grid-template-columns:1fr;gap:30px;padding-top:24px;overflow:hidden}.g-cover{width:min(260px,70%);margin-bottom:20px}.g-cover img.back{transform:rotate(6deg) translate(34px,12px)}}
"""


def guide_page(lang):
    t, b = GT[lang], T[lang]; e = html.escape
    url = "https://sofortnetz.de" + GUIDE_PATHS[lang]
    header, footer = chrome(lang)
    for l, p in GUIDE_PATHS.items():  # language menu: guide pages where they exist
        header = header.replace(f'href="{PATHS[l]}"', f'href="{p}"')
    gfile, ffile = GUIDE_FILES[lang]
    inside = "".join(f"<li>{x}</li>" for x in t["inside"])
    types = "".join(f"<option>{x}</option>" for x in b["types"])
    msgs = {"sending": b["sending"], "err": b["err"], "err_fields": b["err_fields"]}
    alternates = "".join(f'<link rel="alternate" hreflang="{l}" href="https://sofortnetz.de{p}">' for l, p in GUIDE_PATHS.items()) + '<link rel="alternate" hreflang="x-default" href="https://sofortnetz.de/en/agency-guide/">'
    return f"""<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{t['title']}</title><meta name="description" content="{e(t['desc'])}"><meta name="robots" content="index,follow"><meta name="theme-color" content="#0A1020"><meta property="og:title" content="{t['title']}"><meta property="og:description" content="{e(t['desc'])}"><meta property="og:type" content="website"><meta property="og:url" content="{url}"><meta property="og:image" content="https://sofortnetz.de/images/guide/cover-{lang}.png"><link rel="canonical" href="{url}">{alternates}<link rel="icon" href="/favicon.svg?v=20261109c" type="image/svg+xml"><link rel="stylesheet" href="/style.css?v=20261207-flags"><link rel="stylesheet" href="/theme-dark.css?v=20261109c"><script src="/api-config.js?v=20261017" defer></script><script src="/app.js?v=20261213-i18n" defer></script><script src="/guide.js?v=20261217" defer></script><style>{CSS}{GUIDE_CSS}</style></head><body>{header}<main id="main">
<section class="wrap g-hero"><div class="page-intro"><p class="eyebrow">{t['eyebrow']}</p><h1>{t['h1']}</h1><p>{t['intro']}</p><div class="b2b-actions"><a class="button green" href="#preuzmi">{t['submit']} <span>↓</span></a></div></div>
<div class="g-cover"><img class="back" src="/images/guide/flyer-{lang}.png" alt="" width="595" height="842"><img src="/images/guide/cover-{lang}.png" alt="{e(t['title'].split(' | ')[0])}" width="595" height="842"></div></section>
<section class="section wrap b2b-form-wrap" id="preuzmi"><div><p class="eyebrow">PDF</p><h2>{t['inside_title']}</h2><ul class="g-inside">{inside}</ul><p class="g-more"><a href="{PATHS[lang]}">{t['more']}</a></p></div>
<form class="b2b-form" id="guide-form" novalidate data-msgs='{e(json.dumps(msgs, ensure_ascii=False))}' data-lang="{lang}">
<p class="full" style="margin:0"><b style="font-size:20px">{t['form_title']}</b><br><span style="font-size:14px;color:#9FB5D1">{t['form_intro']}</span></p>
<label>{t['f_company']}<input name="company" required maxlength="120" autocomplete="organization"></label>
<label>{t['f_name']}<input name="name" required maxlength="100" autocomplete="name"></label>
<label>{t['f_email']}<input name="email" type="email" required maxlength="254" autocomplete="email"></label>
<label>{t['f_country']}<input name="country" required maxlength="60" autocomplete="country-name"></label>
<label class="full">{t['f_type']}<select name="type"><option value="">{b['choose']}</option>{types}</select></label>
<label class="hp" aria-hidden="true">Website<input name="website" tabindex="-1" autocomplete="off"></label>
<label class="check full"><input type="checkbox" name="consent" required><span>{t['consent']}</span></label>
<label class="check full"><input type="checkbox" name="news"><span>{t['news']}</span></label>
<button class="button green" type="submit">{t['submit']} <span>↓</span></button>
<p class="b2b-status" role="status" aria-live="polite"></p>
<div class="g-done" id="guide-done"><h3>{t['ok_title']}</h3><p>{t['ok_text']}</p><div class="b2b-actions"><a class="button green" href="/downloads/{gfile}" download>{t['dl_guide']} <span>↓</span></a><a class="button outline" href="/downloads/{ffile}" download>{t['dl_flyer']}</a></div></div>
</form></section>
</main>{footer}<dialog id="purchase"><button class="close" aria-label="×">×</button><div id="purchase-content"></div></dialog></body></html>
"""


for lang, path in GUIDE_PATHS.items():
    out = ROOT / path.strip("/") / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(guide_page(lang))
    print("wrote", out.relative_to(ROOT))


for lang, path in PATHS.items():
    out = ROOT / path.strip("/") / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page(lang))
    print("wrote", out.relative_to(ROOT))
