#!/usr/bin/env python3
"""Page for the eSIM plans with a phone number (UK and USA, supplier eSIMHub, catalog region NUM-4).

Builds esim-mit-nummer/index.html (de) and the pages in en, tr, sr, mk, pl from the texts below.
Prices are not written here: app.js loads them from the API, like everywhere else on the site.
Header and footer come from the homepage of each language, so run tools/i18n_home.py first.
Run: python3 tools/nummer.py
"""
import html, json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
PATHS = {"de": "/esim-mit-nummer/", "en": "/en/esim-with-number/", "tr": "/tr/numarali-esim/",
         "sr": "/sr/esim-sa-brojem/", "mk": "/mk/esim-so-broj/", "pl": "/pl/esim-z-numerem/"}
LANG_NAMES = {"de": "Deutsch", "en": "English", "tr": "Türkçe", "sr": "Srpski", "mk": "Македонски", "pl": "Polski"}
HOMES = {"de": "index.html", "en": "en/index.html", "tr": "tr/index.html", "sr": "sr/index.html", "mk": "mk/index.html", "pl": "pl/index.html"}

# slug, flag, plan name, minutes (None = unlimited), extra data in GB, days
PLANS = {
    "uk": [("NUM-4_UK_100", "UK + Europe Essential", 100, 20, 30), ("NUM-4_UK_300", "UK + Europe Explorer", 300, 30, 30)],
    "us": [("NUM-4_US_10", "USA Getaway", None, 25, 10), ("NUM-4_US_15", "USA Adventure", None, 25, 15)],
}

CSS = """
.num-hero{display:grid;grid-template-columns:1.1fr .9fr;gap:48px;align-items:center}
.num-hero .page-intro{padding-bottom:20px}
.num-facts{background:linear-gradient(160deg,#10263A,#0D1A2C);border:1px solid rgba(52,211,153,.45);border-radius:20px;padding:28px;display:grid;gap:14px}
.num-facts div{display:flex;gap:14px;align-items:flex-start;color:#DCE6F2;font-size:15px;line-height:1.55}
.num-facts i{flex:none;width:34px;height:34px;border-radius:10px;display:grid;place-items:center;background:rgba(52,211,153,.14);color:#6EE7B7;font-style:normal;font-weight:700}
.num-facts b{display:block;color:#F8FAFC}
.num-group{margin-top:10px}
.num-group .section-heading{justify-content:center;text-align:center}
.num-group h2{display:flex;align-items:center;justify-content:center;gap:12px}
.num-group h2 img{width:34px;height:25px;border-radius:4px;box-shadow:0 0 0 1px rgba(255,255,255,.2)}
.plan-head .with-flag{display:inline-flex;align-items:center;gap:7px;min-width:0}
.plan-head .with-flag img{display:block;width:20px;height:15px;border-radius:3px;object-fit:cover;box-shadow:0 0 0 1px rgba(255,255,255,.2);flex:none}
.num-uses{display:grid;grid-template-columns:repeat(4,1fr);gap:16px}
.num-uses div{border-top:1px solid #365173;padding-top:20px}
.num-uses h3{font-size:18px;margin:0 0 10px;letter-spacing:-.02em}
.num-uses p{font-size:13.5px;line-height:1.7;margin:0}
.num-notes{list-style:none;margin:0;padding:0;display:grid;gap:10px;max-width:900px}
.num-notes li{position:relative;padding-left:28px;font-size:14.5px;line-height:1.65;color:#DCE6F2}
.num-notes li::before{content:"!";position:absolute;left:0;top:2px;width:20px;height:20px;border-radius:50%;background:rgba(252,211,77,.16);color:#FCD34D;font-size:12px;font-weight:700;display:grid;place-items:center}
.num-notes a{color:#7DD3FC;text-decoration:underline}
.start-date{display:flex;flex-direction:column;gap:6px;margin:16px 0 4px;font-size:13px;font-weight:600}
.start-date input{padding:11px 12px;border-radius:10px;border:1px solid #365173;background:#111C33;color:#F8FAFC;font:inherit;color-scheme:dark;max-width:230px}
@media(max-width:900px){.num-hero{grid-template-columns:1fr;gap:24px}.num-uses{grid-template-columns:1fr 1fr}}
@media(max-width:640px){.num-uses{grid-template-columns:1fr}}
"""

T = {
 "de": dict(
  title="eSIM mit Telefonnummer für UK und USA | SofortNetz",
  desc="eSIM mit eigener britischer oder US-Telefonnummer: Anrufe, unbegrenztes Datenvolumen und sofortige Lieferung per QR-Code. Für London, Großbritannien und die USA.",
  eyebrow="ESIM MIT TELEFONNUMMER", h1="eSIM mit eigener Nummer<br>für UK und USA.",
  intro="Eine lokale Telefonnummer und ein Datenpaket in einer eSIM. Du bist für Hotel, Restaurant, Taxi und Uber erreichbar, ohne Roaming auf deiner deutschen Nummer. Deine eigene SIM bleibt im Handy.",
  cta="Tarife ansehen",
  facts=[("☎", "Lokale Nummer", "Britische (+44) oder amerikanische (+1) Telefonnummer."),
         ("∞", "Unbegrenzte Daten", "In Großbritannien bzw. in den USA und Mexiko, gemäß Fair Use."),
         ("↗", "Sofort per E-Mail", "QR-Code und Installationslink kurz nach der Zahlung.")],
  uk_h="Großbritannien + Europa", us_h="USA, Mexiko und Kanada",
  days="{n} Tage Laufzeit", min="{n} Min. Anrufe mit UK-Nummer", unl_calls="Unbegrenzt telefonieren und SMS in USA, Mexiko und Kanada",
  uk_data="Unbegrenztes Datenvolumen in Großbritannien (EE 5G)", uk_roam="{n} GB in über 40 weiteren Ländern Europas",
  us_num="Eigene US-Telefonnummer", us_data="Unbegrenztes Datenvolumen in USA und Mexiko (AT&T 5G)", us_ca="{n} GB in Kanada",
  us_start="Startdatum frei wählbar", hotspot="Hotspot erlaubt",
  uk_hint="Nur Anrufe, kein SMS-Empfang.", us_hint="Startdatum frühestens 2 Tage nach Kauf.",
  loading="Preis wird geladen …", once="einmalig", view="Paket ansehen",
  uses_eyebrow="WOFÜR EINE EIGENE NUMMER?", uses_h2="Erreichbar sein, wo du gerade bist.",
  uses=[("Hotel und Restaurant", "Reservierungen und Rückrufe laufen über eine lokale Nummer, die man vor Ort gern anruft."),
        ("Taxi, Uber und Lieferung", "Fahrer und Kuriere erreichen dich unter einer Nummer aus dem Land."),
        ("Dienstreise", "Kunden und Kollegen vor Ort rufen dich zum Inlandstarif an."),
        ("Längerer Aufenthalt", "Sprachkurs, Praktikum oder Familienbesuch: eine Nummer für die ganze Zeit.")],
  notes_eyebrow="GUT ZU WISSEN", notes_h2="Bevor du buchst.",
  notes=["Die UK-Pakete haben nur Anrufe, keinen SMS-Empfang. SMS-Codes, zum Beispiel von Apps, kommen auf dieser Nummer nicht an.",
         "Die USA-Pakete starten an einem Datum, das du beim Kauf wählst, frühestens 2 Tage nach dem Kauf.",
         "Die Pakete sind nicht nachladbar. Unbegrenztes Datenvolumen gilt gemäß Fair-Use-Richtlinie des Netzbetreibers.",
         "Im UK-Paket nicht enthalten: Bosnien und Herzegowina, Serbien, Montenegro, Albanien, Nordmazedonien und Kosovo.",
         "Dein Handy muss eSIM unterstützen und darf keine Netzsperre haben. <a href=\"/kompatibilitaet/\">Gerät prüfen</a>."],
  faq_eyebrow="FAQ", faq_h2="Häufige Fragen zur eSIM mit Nummer.",
  faq=[("Behalte ich meine eigene Nummer?", "Ja. Deine normale SIM bleibt im Handy und ist weiter erreichbar. Die eSIM mit Nummer läuft als zweite Leitung daneben."),
       ("Wann bekomme ich die Telefonnummer?", "Die Nummer steht auf deiner persönlichen Bestellseite, die du per E-Mail bekommst, zusammen mit dem QR-Code."),
       ("Kann ich mit der UK-Nummer SMS empfangen?", "Nein. Die UK-Pakete enthalten nur Anrufe. Die USA-Pakete enthalten unbegrenzt SMS in den USA, in Mexiko und in Kanada."),
       ("Wann beginnt die Laufzeit?", "Bei den USA-Paketen am Startdatum, das du beim Kauf wählst. Bei den UK-Paketen gelten die Aktivierungshinweise auf der Bestellseite."),
       ("Kann ich das Paket verlängern?", "Nein, diese Pakete sind nicht nachladbar. Für mehr Zeit kaufst du ein neues Paket.")],
 ),
 "en": dict(
  title="eSIM with a phone number for the UK and USA | SofortNetz",
  desc="eSIM with your own UK or US phone number: calls, unlimited data and instant delivery by QR code. For London, the UK and the USA.",
  eyebrow="ESIM WITH A PHONE NUMBER", h1="eSIM with your own number<br>for the UK and USA.",
  intro="A local phone number and a data plan in one eSIM. Your hotel, restaurants, taxis and Uber can reach you, without roaming on your number from home. Your own SIM stays in your phone.",
  cta="See the plans",
  facts=[("☎", "Local number", "A UK (+44) or US (+1) phone number."),
         ("∞", "Unlimited data", "In the UK, or in the USA and Mexico, subject to fair use."),
         ("↗", "Instantly by email", "QR code and installation link shortly after payment.")],
  uk_h="UK + Europe", us_h="USA, Mexico and Canada",
  days="{n} days validity", min="{n} min of calls with a UK number", unl_calls="Unlimited calls and texts in the USA, Mexico and Canada",
  uk_data="Unlimited data in the UK (EE 5G)", uk_roam="{n} GB in more than 40 other European countries",
  us_num="Your own US phone number", us_data="Unlimited data in the USA and Mexico (AT&T 5G)", us_ca="{n} GB in Canada",
  us_start="Choose your start date", hotspot="Hotspot allowed",
  uk_hint="Calls only, no incoming texts.", us_hint="Start date at the earliest 2 days after purchase.",
  loading="Loading price …", once="one-time", view="View plan",
  uses_eyebrow="WHY A LOCAL NUMBER?", uses_h2="Be reachable where you are.",
  uses=[("Hotels and restaurants", "Bookings and call-backs go through a local number that places are happy to call."),
        ("Taxi, Uber and deliveries", "Drivers and couriers reach you on a number from the country."),
        ("Business trips", "Clients and colleagues call you at domestic rates."),
        ("Longer stays", "Language course, internship or a family visit: one number for the whole stay.")],
  notes_eyebrow="GOOD TO KNOW", notes_h2="Before you book.",
  notes=["The UK plans include calls only, no incoming texts. Text codes, for example from apps, do not arrive on this number.",
         "The USA plans start on a date you choose at checkout, at the earliest 2 days after purchase.",
         "The plans cannot be topped up. Unlimited data is subject to the network operator's fair use policy.",
         "Not included in the UK plan: Bosnia and Herzegovina, Serbia, Montenegro, Albania, North Macedonia and Kosovo.",
         "Your phone must support eSIM and must not be network-locked. <a href=\"/kompatibilitaet/\">Check your device</a>."],
  faq_eyebrow="FAQ", faq_h2="Questions about the eSIM with a number.",
  faq=[("Do I keep my own number?", "Yes. Your normal SIM stays in the phone and remains reachable. The eSIM with a number runs next to it as a second line."),
       ("When do I get the phone number?", "The number is on your personal order page, which you get by email together with the QR code."),
       ("Can I receive texts on the UK number?", "No. The UK plans include calls only. The USA plans include unlimited texts in the USA, Mexico and Canada."),
       ("When does the validity start?", "For the USA plans, on the start date you choose at checkout. For the UK plans, the activation notes on the order page apply."),
       ("Can I extend the plan?", "No, these plans cannot be topped up. For more time, buy a new plan.")],
 ),
 "tr": dict(
  title="İngiltere ve ABD için telefon numaralı eSIM | SofortNetz",
  desc="Kendi İngiltere veya ABD telefon numaranızla eSIM: aramalar, sınırsız veri ve QR koduyla anında teslimat. Londra, İngiltere ve ABD için.",
  eyebrow="TELEFON NUMARALI ESIM", h1="Kendi numaranızla eSIM<br>İngiltere ve ABD için.",
  intro="Tek eSIM’de yerel telefon numarası ve veri paketi. Otel, restoran, taksi ve Uber size ulaşabilir, kendi numaranızda roaming olmadan. Kendi SIM kartınız telefonunuzda kalır.",
  cta="Tarifeleri gör",
  facts=[("☎", "Yerel numara", "İngiltere (+44) veya ABD (+1) telefon numarası."),
         ("∞", "Sınırsız veri", "İngiltere’de veya ABD ve Meksika’da, adil kullanıma tabi."),
         ("↗", "E-postayla anında", "Ödemeden kısa süre sonra QR kodu ve kurulum bağlantısı.")],
  uk_h="İngiltere + Avrupa", us_h="ABD, Meksika ve Kanada",
  days="{n} gün geçerli", min="İngiltere numarasıyla {n} dk arama", unl_calls="ABD, Meksika ve Kanada’da sınırsız arama ve SMS",
  uk_data="İngiltere’de sınırsız veri (EE 5G)", uk_roam="40’tan fazla Avrupa ülkesinde {n} GB",
  us_num="Kendi ABD numaranız", us_data="ABD ve Meksika’da sınırsız veri (AT&T 5G)", us_ca="Kanada’da {n} GB",
  us_start="Başlangıç tarihini siz seçin", hotspot="Hotspot kullanılabilir",
  uk_hint="Yalnızca arama, SMS alınamaz.", us_hint="Başlangıç tarihi en erken satın almadan 2 gün sonra.",
  loading="Fiyat yükleniyor …", once="tek seferlik", view="Paketi gör",
  uses_eyebrow="NEDEN YEREL NUMARA?", uses_h2="Bulunduğunuz yerde ulaşılabilir olun.",
  uses=[("Otel ve restoran", "Rezervasyonlar ve geri aramalar, yerel olarak kolayca aranan bir numara üzerinden yapılır."),
        ("Taksi, Uber ve teslimat", "Sürücüler ve kuryeler size o ülkeden bir numarayla ulaşır."),
        ("İş seyahati", "Oradaki müşteriler ve meslektaşlar sizi yurt içi ücretle arar."),
        ("Uzun konaklama", "Dil kursu, staj veya aile ziyareti: tüm süre için tek numara.")],
  notes_eyebrow="BİLMENİZDE FAYDA VAR", notes_h2="Satın almadan önce.",
  notes=["İngiltere paketlerinde yalnızca arama vardır, SMS alınamaz. Örneğin uygulamalardan gelen SMS kodları bu numaraya ulaşmaz.",
         "ABD paketleri satın alırken seçtiğiniz tarihte, en erken satın almadan 2 gün sonra başlar.",
         "Paketler yüklenemez. Sınırsız veri, operatörün adil kullanım politikasına tabidir.",
         "İngiltere paketine dahil değil: Bosna-Hersek, Sırbistan, Karadağ, Arnavutluk, Kuzey Makedonya ve Kosova.",
         "Telefonunuz eSIM desteklemeli ve operatör kilitli olmamalıdır. <a href=\"/kompatibilitaet/\">Cihazı kontrol et</a>."],
  faq_eyebrow="SSS", faq_h2="Numaralı eSIM hakkında sorular.",
  faq=[("Kendi numaramı koruyor muyum?", "Evet. Normal SIM kartınız telefonda kalır ve ulaşılabilir olmaya devam eder. Numaralı eSIM ikinci hat olarak yanında çalışır."),
       ("Telefon numarasını ne zaman alırım?", "Numara, QR koduyla birlikte e-postayla gelen kişisel sipariş sayfanızda yer alır."),
       ("İngiltere numarasıyla SMS alabilir miyim?", "Hayır. İngiltere paketleri yalnızca arama içerir. ABD paketleri ABD, Meksika ve Kanada’da sınırsız SMS içerir."),
       ("Geçerlilik ne zaman başlar?", "ABD paketlerinde satın alırken seçtiğiniz başlangıç tarihinde. İngiltere paketlerinde sipariş sayfasındaki etkinleştirme notları geçerlidir."),
       ("Paketi uzatabilir miyim?", "Hayır, bu paketler yüklenemez. Daha uzun süre için yeni bir paket satın alın.")],
 ),
 "sr": dict(
  title="eSIM sa brojem telefona za UK i SAD | SofortNetz",
  desc="eSIM sa sopstvenim britanskim ili američkim brojem: pozivi, neograničen internet i isporuka odmah putem QR koda. Za London, Veliku Britaniju i SAD.",
  eyebrow="ESIM SA BROJEM TELEFONA", h1="eSIM sa sopstvenim brojem<br>za UK i SAD.",
  intro="Lokalni broj telefona i paket podataka u jednom eSIM-u. Hotel, restoran, taksi i Uber mogu da te dobiju, bez rominga na tvom domaćem broju. Tvoja SIM kartica ostaje u telefonu.",
  cta="Pogledaj pakete",
  facts=[("☎", "Lokalni broj", "Britanski (+44) ili američki (+1) broj telefona."),
         ("∞", "Neograničen internet", "U Velikoj Britaniji, odnosno u SAD i Meksiku, prema pravilima fer korišćenja."),
         ("↗", "Odmah e-poštom", "QR kod i link za instalaciju ubrzo nakon plaćanja.")],
  uk_h="Velika Britanija + Evropa", us_h="SAD, Meksiko i Kanada",
  days="Važi {n} dana", min="{n} min poziva sa britanskim brojem", unl_calls="Neograničeni pozivi i SMS u SAD, Meksiku i Kanadi",
  uk_data="Neograničen internet u Velikoj Britaniji (EE 5G)", uk_roam="{n} GB u više od 40 drugih evropskih zemalja",
  us_num="Sopstveni američki broj", us_data="Neograničen internet u SAD i Meksiku (AT&T 5G)", us_ca="{n} GB u Kanadi",
  us_start="Datum početka biraš sam", hotspot="Hotspot je dozvoljen",
  uk_hint="Samo pozivi, bez prijema SMS poruka.", us_hint="Datum početka najranije 2 dana nakon kupovine.",
  loading="Cena se učitava …", once="jednokratno", view="Pogledaj paket",
  uses_eyebrow="ZAŠTO SOPSTVENI BROJ?", uses_h2="Budi dostupan tamo gde jesi.",
  uses=[("Hotel i restoran", "Rezervacije i povratni pozivi idu preko lokalnog broja koji tamo rado zovu."),
        ("Taksi, Uber i dostava", "Vozači i kuriri te dobijaju na broju iz te zemlje."),
        ("Poslovni put", "Klijenti i kolege na licu mesta zovu te po domaćoj tarifi."),
        ("Duži boravak", "Kurs jezika, praksa ili poseta porodici: jedan broj za ceo boravak.")],
  notes_eyebrow="DOBRO JE ZNATI", notes_h2="Pre kupovine.",
  notes=["UK paketi imaju samo pozive, bez prijema SMS poruka. SMS kodovi, na primer iz aplikacija, ne stižu na ovaj broj.",
         "Paketi za SAD počinju datuma koji izabereš pri kupovini, najranije 2 dana nakon kupovine.",
         "Paketi se ne mogu dopuniti. Neograničen internet važi prema pravilima fer korišćenja mrežnog operatera.",
         "Nije uključeno u UK paket: Bosna i Hercegovina, Srbija, Crna Gora, Albanija, Severna Makedonija i Kosovo.",
         "Telefon mora da podržava eSIM i ne sme biti zaključan na mrežu. <a href=\"/kompatibilitaet/\">Proveri uređaj</a>."],
  faq_eyebrow="ČESTA PITANJA", faq_h2="Pitanja o eSIM-u sa brojem.",
  faq=[("Da li zadržavam svoj broj?", "Da. Tvoja obična SIM kartica ostaje u telefonu i i dalje si dostupan na njoj. eSIM sa brojem radi pored nje kao druga linija."),
       ("Kada dobijam broj telefona?", "Broj je na tvojoj ličnoj stranici porudžbine, koju dobijaš e-poštom zajedno sa QR kodom."),
       ("Mogu li da primam SMS na britanski broj?", "Ne. UK paketi sadrže samo pozive. Paketi za SAD sadrže neograničen SMS u SAD, Meksiku i Kanadi."),
       ("Kada počinje važenje?", "Kod paketa za SAD na datum početka koji izabereš pri kupovini. Kod UK paketa važe uputstva za aktivaciju na stranici porudžbine."),
       ("Mogu li da produžim paket?", "Ne, ovi paketi se ne mogu dopuniti. Za duži period kupi novi paket.")],
 ),
 "mk": dict(
  title="eSIM со телефонски број за UK и САД | SofortNetz",
  desc="eSIM со сопствен британски или американски број: повици, неограничени податоци и веднаш испорака преку QR-код. За Лондон, Велика Британија и САД.",
  eyebrow="ESIM СО ТЕЛЕФОНСКИ БРОЈ", h1="eSIM со сопствен број<br>за UK и САД.",
  intro="Локален телефонски број и пакет податоци во еден eSIM. Хотелот, ресторанот, таксито и Uber можат да те добијат, без роаминг на твојот домашен број. Твојата SIM-картичка останува во телефонот.",
  cta="Види ги пакетите",
  facts=[("☎", "Локален број", "Британски (+44) или американски (+1) телефонски број."),
         ("∞", "Неограничени податоци", "Во Велика Британија, односно во САД и Мексико, според фер користење."),
         ("↗", "Веднаш по е-пошта", "QR-код и линк за инсталација набргу по плаќањето.")],
  uk_h="Велика Британија + Европа", us_h="САД, Мексико и Канада",
  days="Важи {n} дена", min="{n} мин. повици со британски број", unl_calls="Неограничени повици и SMS во САД, Мексико и Канада",
  uk_data="Неограничени податоци во Велика Британија (EE 5G)", uk_roam="{n} GB во повеќе од 40 други европски земји",
  us_num="Сопствен американски број", us_data="Неограничени податоци во САД и Мексико (AT&T 5G)", us_ca="{n} GB во Канада",
  us_start="Датумот на почеток го избираш сам", hotspot="Хотспот е дозволен",
  uk_hint="Само повици, без примање SMS.", us_hint="Датумот на почеток најрано 2 дена по купувањето.",
  loading="Цената се вчитува …", once="еднократно", view="Види пакет",
  uses_eyebrow="ЗОШТО СОПСТВЕН БРОЈ?", uses_h2="Биди достапен таму каде што си.",
  uses=[("Хотел и ресторан", "Резервациите и повратните повици одат преку локален број што таму радо го повикуваат."),
        ("Такси, Uber и достава", "Возачите и куририте те добиваат на број од таа земја."),
        ("Службен пат", "Клиентите и колегите на лице место те повикуваат по домашна тарифа."),
        ("Подолг престој", "Курс по јазик, пракса или посета на семејство: еден број за целиот престој.")],
  notes_eyebrow="ДОБРО Е ДА ЗНАЕШ", notes_h2="Пред купување.",
  notes=["UK-пакетите имаат само повици, без примање SMS. SMS-кодовите, на пример од апликации, не стигнуваат на овој број.",
         "Пакетите за САД започнуваат на датум што го избираш при купувањето, најрано 2 дена по купувањето.",
         "Пакетите не можат да се дополнат. Неограничените податоци важат според правилата за фер користење на операторот.",
         "Не е вклучено во UK-пакетот: Босна и Херцеговина, Србија, Црна Гора, Албанија, Северна Македонија и Косово.",
         "Телефонот мора да поддржува eSIM и да не е заклучен на мрежа. <a href=\"/kompatibilitaet/\">Провери уред</a>."],
  faq_eyebrow="ЧПП", faq_h2="Прашања за eSIM со број.",
  faq=[("Дали го задржувам својот број?", "Да. Твојата обична SIM останува во телефонот и си достапен на неа. eSIM со број работи покрај неа како втора линија."),
       ("Кога го добивам телефонскиот број?", "Бројот е на твојата лична страница за нарачката, која ја добиваш по е-пошта заедно со QR-кодот."),
       ("Можам ли да примам SMS на британскиот број?", "Не. UK-пакетите содржат само повици. Пакетите за САД содржат неограничени SMS во САД, Мексико и Канада."),
       ("Кога започнува важењето?", "Кај пакетите за САД на датумот на почеток што го избираш при купувањето. Кај UK-пакетите важат упатствата за активација на страницата за нарачката."),
       ("Можам ли да го продолжам пакетот?", "Не, овие пакети не можат да се дополнат. За подолг период купи нов пакет.")],
 ),
 "pl": dict(
  title="eSIM z numerem telefonu na UK i USA | SofortNetz",
  desc="eSIM z własnym numerem brytyjskim lub amerykańskim: połączenia, dane bez limitu i natychmiastowa dostawa kodem QR. Na Londyn, Wielką Brytanię i USA.",
  eyebrow="ESIM Z NUMEREM TELEFONU", h1="eSIM z własnym numerem<br>na UK i USA.",
  intro="Lokalny numer telefonu i pakiet danych w jednej eSIM. Hotel, restauracja, taksówka i Uber mogą się do Ciebie dodzwonić, bez roamingu na Twoim numerze z kraju. Twoja karta SIM zostaje w telefonie.",
  cta="Zobacz pakiety",
  facts=[("☎", "Lokalny numer", "Brytyjski (+44) lub amerykański (+1) numer telefonu."),
         ("∞", "Dane bez limitu", "W Wielkiej Brytanii albo w USA i Meksyku, zgodnie z zasadami uczciwego korzystania."),
         ("↗", "Od razu e-mailem", "Kod QR i link instalacyjny krótko po płatności.")],
  uk_h="Wielka Brytania + Europa", us_h="USA, Meksyk i Kanada",
  days="Ważność {n} dni", min="{n} min połączeń z brytyjskim numerem", unl_calls="Bez limitu połączeń i SMS w USA, Meksyku i Kanadzie",
  uk_data="Dane bez limitu w Wielkiej Brytanii (EE 5G)", uk_roam="{n} GB w ponad 40 innych krajach Europy",
  us_num="Własny numer w USA", us_data="Dane bez limitu w USA i Meksyku (AT&T 5G)", us_ca="{n} GB w Kanadzie",
  us_start="Wybierasz datę rozpoczęcia", hotspot="Hotspot dozwolony",
  uk_hint="Tylko połączenia, bez odbioru SMS.", us_hint="Data rozpoczęcia najwcześniej 2 dni po zakupie.",
  loading="Wczytywanie ceny …", once="jednorazowo", view="Zobacz pakiet",
  uses_eyebrow="PO CO WŁASNY NUMER?", uses_h2="Bądź osiągalny tam, gdzie jesteś.",
  uses=[("Hotel i restauracja", "Rezerwacje i oddzwanianie przez lokalny numer, pod który na miejscu chętnie się dzwoni."),
        ("Taksówka, Uber i dostawy", "Kierowcy i kurierzy dodzwonią się na numer z tego kraju."),
        ("Podróż służbowa", "Klienci i współpracownicy na miejscu dzwonią do Ciebie po stawce krajowej."),
        ("Dłuższy pobyt", "Kurs językowy, staż albo wizyta u rodziny: jeden numer na cały pobyt.")],
  notes_eyebrow="WARTO WIEDZIEĆ", notes_h2="Zanim kupisz.",
  notes=["Pakiety UK obejmują tylko połączenia, bez odbioru SMS. Kody SMS, na przykład z aplikacji, nie dotrą na ten numer.",
         "Pakiety USA startują w dniu wybranym przy zakupie, najwcześniej 2 dni po zakupie.",
         "Pakietów nie można doładować. Dane bez limitu obowiązują zgodnie z zasadami uczciwego korzystania operatora.",
         "Pakiet UK nie obejmuje: Bośni i Hercegowiny, Serbii, Czarnogóry, Albanii, Macedonii Północnej i Kosowa.",
         "Telefon musi obsługiwać eSIM i nie może mieć blokady operatora. <a href=\"/kompatibilitaet/\">Sprawdź urządzenie</a>."],
  faq_eyebrow="FAQ", faq_h2="Pytania o eSIM z numerem.",
  faq=[("Czy zachowuję swój numer?", "Tak. Twoja zwykła karta SIM zostaje w telefonie i nadal jesteś pod nią osiągalny. eSIM z numerem działa obok jako druga linia."),
       ("Kiedy dostanę numer telefonu?", "Numer jest na Twojej osobistej stronie zamówienia, którą dostajesz e-mailem razem z kodem QR."),
       ("Czy mogę odbierać SMS na brytyjski numer?", "Nie. Pakiety UK obejmują tylko połączenia. Pakiety USA obejmują SMS bez limitu w USA, Meksyku i Kanadzie."),
       ("Kiedy zaczyna się ważność?", "W pakietach USA w dniu rozpoczęcia wybranym przy zakupie. W pakietach UK obowiązują wskazówki dotyczące aktywacji na stronie zamówienia."),
       ("Czy mogę przedłużyć pakiet?", "Nie, tych pakietów nie można doładować. Na dłuższy czas kup nowy pakiet.")],
 ),
}


def chrome(lang):
    src = (ROOT / HOMES[lang]).read_text(encoding="utf-8")
    a = src.index('<a class="skip"'); b = src.index("</header>") + len("</header>")
    c = src.index("<footer>"); d = src.index("</footer>") + len("</footer>")
    header, footer = src[a:b], src[c:d]
    links = "".join(
        f'<a href="{PATHS[l]}" aria-current="page">{n}</a>' if l == lang else
        f'<a href="{PATHS[l]}" hreflang="{l}" lang="{l}">{n}</a>' for l, n in LANG_NAMES.items())
    header = re.sub(r'(<details class="languages"><summary>[^<]*</summary><div>).*?(</div></details>)',
                    lambda m: m.group(1) + links + m.group(2), header, flags=re.S)
    return header, footer


PHONE_SVG = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M6.6 10.8a15.2 15.2 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1L6.6 10.8z"/></svg>'


def numx_card(region, flag, dial, groups, title, duration, items, hint, slug, btn, loading, once, view, price_from=False):
    """One card of a plan with a phone number. Used here and for the homepage section (tools/nummer.py --home)."""
    e = html.escape
    dots = "".join(f"<span>{'•' * n}</span>" for n in groups)
    lis = "".join(f"<li>{e(i)}</li>" for i in items)
    return (f'<article class="plan numx"><img class="numx-bgflag" src="/images/flags/{flag}.svg" alt="" width="300" height="225" loading="lazy" decoding="async">'
            f'<div class="numx-top"><div class="numx-flag"><img src="/images/flags/{flag}.svg" alt="" width="88" height="66" loading="lazy" decoding="async"></div>'
            f'<div class="numx-dial"><span class="numx-region">{e(region)}</span><span class="numx-number"><i>{dial}</i>{dots}</span></div><span class="numx-ring">{PHONE_SVG}</span></div>'
            f'<h3>{e(title)}</h3><p class="duration">{e(duration)}</p><hr><ul>{lis}</ul><p class="numx-hint">{e(hint)}</p>'
            f'<div class="price"{" data-from" if price_from else ""}>{loading} <small>{once}</small></div><button class="button {btn}" data-buy="{slug}">{view} <span>↗</span></button></article>')


BARS = '<span class="datax-bars" aria-hidden="true"><i></i><i></i><i></i><i></i></span>'


def datax_card(theme, flag, region, gb, duration, items, slug, featured_badge, loading, once, view, extra=""):
    """Card of a data plan (Germany, Europe) in the same style as the number plans."""
    e = html.escape
    lis = "".join(f"<li>{e(i)}</li>" for i in items)
    badge = f'<span class="datax-badge">{e(featured_badge)}</span>' if featured_badge else ""
    return (f'<article class="plan numx datax t-{theme}{" featured" if featured_badge else ""}">{badge}<img class="numx-bgflag" src="/images/flags/{flag}.svg" alt="" width="220" height="165" loading="lazy" decoding="async">'
            f'<div class="numx-top"><div class="numx-flag"><img src="/images/flags/{flag}.svg" alt="" width="62" height="46" loading="lazy" decoding="async"></div>'
            f'<div class="numx-dial"><span class="numx-region">{e(region)}</span>{BARS}</div></div>{extra}'
            f'<h3>{gb} <span>GB</span></h3><p class="duration">{e(duration)}</p><hr><ul>{lis}</ul>'
            f'<div class="price">{loading} <small>{once}</small></div><button class="button {"green" if featured_badge else "outline"}" data-buy="{slug}">{view} <span>↗</span></button></article>')


def card(t, slug, name, minutes, gb, days, uk, featured):
    if uk:
        items = [t["min"].format(n=minutes), t["uk_data"], t["uk_roam"].format(n=gb), t["hotspot"]]
        flag, dial, groups, hint = "gb", "+44", (4, 6), t["uk_hint"]
    else:
        items = [t["us_num"], t["unl_calls"], t["us_data"], t["us_ca"].format(n=gb), t["us_start"] + " · " + t["hotspot"]]
        flag, dial, groups, hint = "us", "+1", (3, 3, 4), t["us_hint"]
    title = name.replace("Europe", "Europa") if t is T["de"] else name
    return numx_card(t["uk_h"] if uk else t["us_h"], flag, dial, groups, title, t["days"].format(n=days), items, hint, slug,
                     "green" if featured else "outline", t["loading"], t["once"], t["view"])


def page(lang):
    t = T[lang]; e = html.escape
    url = "https://sofortnetz.de" + PATHS[lang]
    header, footer = chrome(lang)
    facts = "".join(f"<div><i>{i}</i><span><b>{h}</b>{p}</span></div>" for i, h, p in t["facts"])
    uk = "".join(card(t, s, n, m, g, d, True, i == 0) for i, (s, n, m, g, d) in enumerate(PLANS["uk"]))
    us = "".join(card(t, s, n, m, g, d, False, i == 0) for i, (s, n, m, g, d) in enumerate(PLANS["us"]))
    uses = "".join(f"<div><h3>{h}</h3><p>{p}</p></div>" for h, p in t["uses"])
    notes = "".join(f"<li>{n}</li>" for n in t["notes"])
    faq = "".join(f"<details><summary>{q}<span>+</span></summary><p>{a}</p></details>" for q, a in t["faq"])
    alternates = "".join(f'<link rel="alternate" hreflang="{l}" href="https://sofortnetz.de{p}">' for l, p in PATHS.items()) + '<link rel="alternate" hreflang="x-default" href="https://sofortnetz.de/en/esim-with-number/">'
    ld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}} for q, a in t["faq"]]}, ensure_ascii=False)
    return f"""<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{t['title']}</title><meta name="description" content="{e(t['desc'])}"><meta name="robots" content="index,follow"><meta name="theme-color" content="#0A1020"><meta property="og:title" content="{e(t['title'])}"><meta property="og:description" content="{e(t['desc'])}"><meta property="og:type" content="website"><meta property="og:url" content="{url}"><link rel="canonical" href="{url}">{alternates}<link rel="icon" href="/favicon.svg?v=20261109c" type="image/svg+xml"><link rel="stylesheet" href="/style.css?v=20261221-promo"><link rel="stylesheet" href="/theme-dark.css?v=20261109c"><link rel="stylesheet" href="/numx.css?v=20261216i"><script src="/api-config.js?v=20261017" defer></script><script src="/app.js?v=20261221-promo" defer></script><script src="/checkout.js?v=20261221-promo" defer></script><script type="application/ld+json">{ld}</script><style>{CSS}</style></head><body>{header}<main id="main">
<section class="wrap num-hero"><div class="page-intro"><p class="eyebrow">{t['eyebrow']}</p><h1>{t['h1']}</h1><p>{t['intro']}</p><div class="b2b-actions" style="margin-top:26px"><a class="button green" href="#uk">{t['cta']} <span>↗</span></a></div></div><aside class="num-facts">{facts}</aside></section>
<section class="section wrap num-group" id="uk"><div class="section-heading"><div><h2><img src="/images/flags/gb.svg" alt="" width="34" height="25">{t['uk_h']}</h2></div></div><div class="numx-grid">{uk}</div></section>
<section class="section wrap num-group" id="usa"><div class="section-heading"><div><h2><img src="/images/flags/us.svg" alt="" width="34" height="25">{t['us_h']}</h2></div></div><div class="numx-grid">{us}</div></section>
<section class="section wrap"><div class="section-heading"><div><p class="eyebrow">{t['uses_eyebrow']}</p><h2>{t['uses_h2']}</h2></div></div><div class="num-uses">{uses}</div></section>
<section class="section wrap"><div class="section-heading"><div><p class="eyebrow">{t['notes_eyebrow']}</p><h2>{t['notes_h2']}</h2></div></div><ul class="num-notes">{notes}</ul></section>
<section class="section wrap faq-section"><div><p class="eyebrow">{t['faq_eyebrow']}</p><h2>{t['faq_h2']}</h2></div><div class="faq-list">{faq}</div></section>
</main>{footer}<dialog id="purchase"><button class="close" aria-label="×">×</button><div id="purchase-content"></div></dialog></body></html>
"""


HOME_CARDS = re.compile(r'<div class="(?:nummer-grid|numx-grid)">.*?</article></div>', re.S)


def home():
    """Rebuild the two cards of the German homepage section #nummer (texts stay as approved; i18n_home.py translates)."""
    p = ROOT / "index.html"; src = p.read_text(encoding="utf-8")
    uk = numx_card("UK + Europa", "gb", "+44", (4, 6), "UK-Nummer", "30 Tage Laufzeit",
                   ["Eigene UK-Telefonnummer für Anrufe (100 oder 300 Min.)", "Unbegrenztes Datenvolumen in Großbritannien (EE 5G)",
                    "20–30 GB in über 40 weiteren Ländern Europas", "Hotspot erlaubt", "Sofort per QR-Code – keine Plastik-SIM"],
                   "Hinweis: Nur Anrufe, kein SMS-Empfang.", "NUM-4_UK_100", "green", "Preis wird geladen …", "einmalig", "Paket ansehen", True)
    us = numx_card("USA · Mexiko · Kanada", "us", "+1", (3, 3, 4), "US-Nummer", "10 oder 15 Tage Laufzeit",
                   ["Eigene US-Telefonnummer", "Unbegrenzt telefonieren und SMS in USA, Mexiko und Kanada",
                    "Unbegrenztes Datenvolumen in USA und Mexiko (AT&T 5G)", "25 GB in Kanada", "Startdatum frei wählbar · Hotspot erlaubt"],
                   "Hinweis: Startdatum frühestens 2 Tage nach Kauf.", "NUM-4_US_10", "green", "Preis wird geladen …", "einmalig", "Paket ansehen", True)
    de = "".join(datax_card("de", "de", "Deutschland", gb, "30 Tage Laufzeit", ["Digitales Datenpaket", "Ohne monatliches Abo", "Installationslink per E-Mail"],
                            f"DE_{gb}_30", "UNSER TIPP FÜR DEUTSCHLAND" if gb == 20 else "", "Preis wird geladen …", "einmalig", "Paket ansehen") for gb in (5, 10, 20, 50))
    eu = "".join(datax_card("eu", "eu", "Europa (33 Gebiete)", gb, "30 Tage Laufzeit", ["Gilt in 33 Ländern und Gebieten", "Ohne monatliches Abo", "Installationslink per E-Mail"],
                            f"EU-33_{gb}_30", "", "Preis wird geladen …", "einmalig", "Paket ansehen") for gb in (3, 5, 10, 20))
    also = ('<div class="datax-also"><span class="datax-also-flags">' + "".join(
        f'<img src="/images/flags/{c}.svg" alt="" width="24" height="17" loading="lazy" decoding="async">' for c in ("al", "gr", "bg", "ro", "tr"))
        + '</span><span>Gilt auch in Albanien, Griechenland, Bulgarien, Rumänien und der Türkei</span></div>')
    balk = "".join(datax_card("yu", "yu", "Balkan (11 Länder)", gb, "30 Tage Laufzeit", ["Gilt in allen 11 Ländern", "Ohne monatliches Abo", "Installationslink per E-Mail"],
                              f"BALK-11_{gb}_30", "", "Preis wird geladen …", "einmalig", "Paket ansehen", also) for gb in (3, 5, 10, 20))
    for sec, cards in (("deutschland", de), ("europa", eu), ("balkan", balk)):
        src, k = re.subn(r'(id="' + sec + r'".*?)<div class="(?:plans-grid|datax-grid)">.*?</article></div>',
                         lambda m: m.group(1) + f'<div class="datax-grid">{cards}</div>', src, count=1, flags=re.S)
        if k != 1:
            raise SystemExit(sec + " cards not found")
    src, n = HOME_CARDS.subn(lambda m: f'<div class="numx-grid">{uk}{us}</div>', src, count=1)
    if n != 1:
        raise SystemExit("homepage cards not found")
    if "/numx.css" not in src:
        src = src.replace('<link rel="stylesheet" href="/theme-dark.css', '<link rel="stylesheet" href="/numx.css?v=20261216i"><link rel="stylesheet" href="/theme-dark.css', 1)
    p.write_text(src, encoding="utf-8")
    print("updated index.html (#nummer cards)")


if __name__ == "__main__":
    import sys
    if "--home" in sys.argv:
        home()
    else:
        for lang, path in PATHS.items():
            out = ROOT / path.strip("/") / "index.html"
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(page(lang), encoding="utf-8")
            print("wrote", out.relative_to(ROOT))
