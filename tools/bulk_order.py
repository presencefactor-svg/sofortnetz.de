#!/usr/bin/env python3
"""Group (bulk) eSIM orders for travel agencies: hand-over files.

The bought eSIMs go in a CSV (one row per traveller), then:

    python3 tools/bulk_order.py order.csv --order SN-G-0001 --agency "Agency Ltd" --lang en --out out/

writes into out/:
  <order>_overview.xlsx   who gets which eSIM (ICCID, SM-DP+ address, activation code, hand-over ticks)
  <order>_esims.pdf       cover page with the list + one page per traveller (QR code, manual codes, steps)

    python3 tools/bulk_order.py --guides --out out/     installation guide PDF, every language
    python3 tools/bulk_order.py --templates --out out/  empty order list (XLSX) to send to the agency, every language

CSV columns (header names are not case-sensitive): name, plan, iccid, optional link (one-click install link;
without it the Apple universal link is built from the LPA), and either lpa
(LPA:1$smdp.address$ACTIVATIONCODE, as in the supplier's export) or smdp + code.
Customer data never goes into this repository: keep CSVs and output outside it.
"""
import argparse, csv, datetime, pathlib, sys, urllib.parse

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from reportlab.graphics import renderPDF
from reportlab.graphics.barcode import qr
from reportlab.graphics.shapes import Drawing
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader, simpleSplit
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

ROOT = pathlib.Path(__file__).resolve().parent.parent
LOGO = ROOT / "brand" / "sofortnetz-logo.png"
FONT_DIR = pathlib.Path("/usr/share/fonts/truetype/dejavu")
pdfmetrics.registerFont(TTFont("Sans", str(FONT_DIR / "DejaVuSans.ttf")))
pdfmetrics.registerFont(TTFont("Sans-Bold", str(FONT_DIR / "DejaVuSans-Bold.ttf")))
pdfmetrics.registerFont(TTFont("Mono", str(FONT_DIR / "DejaVuSansMono.ttf")))

INK, MUTED, BLUE, LINE, SOFT = HexColor("#0A1020"), HexColor("#55657A"), HexColor("#1D4ED8"), HexColor("#D5DEEA"), HexColor("#EEF3FA")
SUPPORT = "support@sofortnetz.de"

L = {
 "en": dict(oneclick="One-click installation on iPhone (iOS 17.4 or newer): tap the link on your phone.", oneclick_link="Install eSIM now",
   cover="eSIM group order", order="Order", agency="Agency", date="Date", count="eSIMs",
   th=["No.", "Traveller", "Plan", "ICCID"], your="Your eSIM",
   scan="Scan this QR code with the phone you will travel with. Install the eSIM before departure, on Wi-Fi.",
   manual="Manual installation (if scanning is not possible)", smdp="SM-DP+ address", code="Activation code",
   ios=["Settings → Mobile Data (Cellular) → Add eSIM", "Choose “Use QR Code” and scan the code", "Name the new line, e.g. “Travel”, and choose it for mobile data", "On arrival: turn on Data Roaming for this line"],
   android=["Settings → Connections / Network & internet → SIM manager", "Add eSIM → scan the QR code", "Choose the new eSIM for mobile data", "On arrival: turn on Roaming for this eSIM"],
   tips_t="Good to know",
   tips=["Each QR code can be installed only once – do not delete the eSIM after installing it.", "The plan is mobile data only. Your number stays on your own SIM; calls and messages work through apps such as WhatsApp."],
   support="Questions: " + SUPPORT, guide_title="Installing your eSIM",
   guide_intro="Your travel company has given you a personal eSIM with a QR code. Install it before departure while you are connected to Wi-Fi.",
   sheet=["No.", "Traveller", "Plan", "ICCID", "SM-DP+ address", "Activation code", "Install link", "Handed over", "Installed", "Notes"],
   orderlist=["No.", "Traveller name", "Destination / plan", "Travel date", "Phone model (optional)", "Email (optional)"],
   orderlist_title="eSIM group order – order list", orderlist_note="One row per traveller. Send the completed list to " + SUPPORT + "."),
 "de": dict(oneclick="Ein-Klick-Installation auf dem iPhone (iOS 17.4 oder neuer): Link auf dem Handy antippen.", oneclick_link="eSIM jetzt installieren",
   cover="eSIM-Gruppenbestellung", order="Bestellung", agency="Reisebüro", date="Datum", count="eSIMs",
   th=["Nr.", "Reisende/r", "Paket", "ICCID"], your="Deine eSIM",
   scan="Scanne diesen QR-Code mit dem Handy, mit dem du reist. Installiere die eSIM vor der Abreise im WLAN.",
   manual="Manuelle Installation (falls Scannen nicht möglich ist)", smdp="SM-DP+-Adresse", code="Aktivierungscode",
   ios=["Einstellungen → Mobilfunk → eSIM hinzufügen", "„QR-Code verwenden“ wählen und den Code scannen", "Die neue Leitung benennen, z. B. „Reise“, und für mobile Daten wählen", "Bei Ankunft: Datenroaming für diese Leitung einschalten"],
   android=["Einstellungen → Verbindungen / Netzwerk & Internet → SIM-Manager", "eSIM hinzufügen → QR-Code scannen", "Die neue eSIM für mobile Daten wählen", "Bei Ankunft: Roaming für diese eSIM einschalten"],
   tips_t="Gut zu wissen",
   tips=["Jeder QR-Code lässt sich nur einmal installieren – die eSIM nach der Installation nicht löschen.", "Das Paket enthält nur mobile Daten. Deine Nummer bleibt auf deiner eigenen SIM; Anrufe und Nachrichten laufen über Apps wie WhatsApp."],
   support="Fragen: " + SUPPORT, guide_title="So installierst du deine eSIM",
   guide_intro="Dein Reiseveranstalter hat dir eine persönliche eSIM mit QR-Code gegeben. Installiere sie vor der Abreise, während du mit dem WLAN verbunden bist.",
   sheet=["Nr.", "Reisende/r", "Paket", "ICCID", "SM-DP+-Adresse", "Aktivierungscode", "Installationslink", "Übergeben", "Installiert", "Notizen"],
   orderlist=["Nr.", "Name", "Reiseziel / Paket", "Reisedatum", "Handymodell (optional)", "E-Mail (optional)"],
   orderlist_title="eSIM-Gruppenbestellung – Bestellliste", orderlist_note="Eine Zeile pro reisende Person. Die ausgefüllte Liste an " + SUPPORT + " senden."),
 "sr": dict(oneclick="Instalacija jednim klikom na iPhoneu (iOS 17.4 ili noviji): dodirnite link na telefonu.", oneclick_link="Instalirajte eSIM",
   cover="Grupna eSIM narudžba", order="Narudžba", agency="Agencija", date="Datum", count="eSIM-ova",
   th=["Br.", "Putnik", "Paket", "ICCID"], your="Vaš eSIM",
   scan="Skenirajte ovaj QR kod telefonom s kojim putujete. Instalirajte eSIM pre polaska, preko Wi-Fi mreže.",
   manual="Ručna instalacija (ako skeniranje nije moguće)", smdp="SM-DP+ adresa", code="Aktivacioni kod",
   ios=["Podešavanja → Mobilni podaci → Dodaj eSIM", "Izaberite „Koristi QR kod“ i skenirajte kod", "Nazovite novu liniju, npr. „Putovanje“, i izaberite je za mobilne podatke", "Po dolasku: uključite roming podataka za ovu liniju"],
   android=["Podešavanja → Veze / Mreža i internet → Upravljanje SIM karticama", "Dodaj eSIM → skenirajte QR kod", "Izaberite novi eSIM za mobilne podatke", "Po dolasku: uključite roming za ovaj eSIM"],
   tips_t="Dobro je znati",
   tips=["Svaki QR kod može se instalirati samo jednom – ne brišite eSIM posle instalacije.", "Paket sadrži samo mobilne podatke. Vaš broj ostaje na vašoj SIM kartici; pozivi i poruke idu preko aplikacija kao što je WhatsApp."],
   support="Pitanja: " + SUPPORT, guide_title="Kako da instalirate eSIM",
   guide_intro="Vaša turistička agencija vam je dala lični eSIM s QR kodom. Instalirajte ga pre polaska, dok ste povezani na Wi-Fi.",
   sheet=["Br.", "Putnik", "Paket", "ICCID", "SM-DP+ adresa", "Aktivacioni kod", "Link za instalaciju", "Predato", "Instalirano", "Napomena"],
   orderlist=["Br.", "Ime i prezime", "Destinacija / paket", "Datum putovanja", "Model telefona (opciono)", "E-mail (opciono)"],
   orderlist_title="Grupna eSIM narudžba – lista", orderlist_note="Jedan red po putniku. Popunjenu listu pošaljite na " + SUPPORT + "."),
 "tr": dict(oneclick="iPhone'da tek tıkla kurulum (iOS 17.4 veya üstü): bağlantıya telefonunuzda dokunun.", oneclick_link="eSIM'i şimdi kurun",
   cover="Grup eSIM siparişi", order="Sipariş", agency="Acente", date="Tarih", count="eSIM",
   th=["No", "Yolcu", "Paket", "ICCID"], your="eSIM'iniz",
   scan="Bu QR kodunu seyahat edeceğiniz telefonla tarayın. eSIM'i yola çıkmadan önce Wi-Fi'ye bağlıyken kurun.",
   manual="Manuel kurulum (tarama mümkün değilse)", smdp="SM-DP+ adresi", code="Etkinleştirme kodu",
   ios=["Ayarlar → Hücresel → eSIM Ekle", "“QR Kodu Kullan”ı seçin ve kodu tarayın", "Yeni hatta bir ad verin, ör. “Seyahat”, ve mobil veri için seçin", "Varışta: bu hat için Veri Dolaşımı'nı açın"],
   android=["Ayarlar → Bağlantılar / Ağ ve internet → SIM yöneticisi", "eSIM ekle → QR kodunu tarayın", "Yeni eSIM'i mobil veri için seçin", "Varışta: bu eSIM için dolaşımı açın"],
   tips_t="Bilmeniz gerekenler",
   tips=["Her QR kodu yalnızca bir kez kurulabilir – kurulumdan sonra eSIM'i silmeyin.", "Paket yalnızca mobil veri içerir. Numaranız kendi SIM kartınızda kalır; aramalar ve mesajlar WhatsApp gibi uygulamalarla yapılır."],
   support="Sorular: " + SUPPORT, guide_title="eSIM'inizi nasıl kurarsınız",
   guide_intro="Seyahat acenteniz size QR kodlu kişisel bir eSIM verdi. Yola çıkmadan önce, Wi-Fi'ye bağlıyken kurun.",
   sheet=["No", "Yolcu", "Paket", "ICCID", "SM-DP+ adresi", "Etkinleştirme kodu", "Kurulum bağlantısı", "Teslim edildi", "Kuruldu", "Notlar"],
   orderlist=["No", "Ad soyad", "Destinasyon / paket", "Seyahat tarihi", "Telefon modeli (isteğe bağlı)", "E-posta (isteğe bağlı)"],
   orderlist_title="Grup eSIM siparişi – sipariş listesi", orderlist_note="Her yolcu için bir satır. Doldurulan listeyi " + SUPPORT + " adresine gönderin."),
 "mk": dict(oneclick="Инсталација со еден клик на iPhone (iOS 17.4 или понов): допрете го линкот на телефонот.", oneclick_link="Инсталирајте го eSIM",
   cover="Групна eSIM нарачка", order="Нарачка", agency="Агенција", date="Датум", count="eSIM",
   th=["Бр.", "Патник", "Пакет", "ICCID"], your="Вашиот eSIM",
   scan="Скенирајте го овој QR-код со телефонот со кој патувате. Инсталирајте го eSIM пред поаѓање, преку Wi-Fi.",
   manual="Рачна инсталација (ако скенирањето не е можно)", smdp="SM-DP+ адреса", code="Код за активација",
   ios=["Поставки → Мобилни податоци → Додај eSIM", "Изберете „Користи QR-код“ и скенирајте го кодот", "Именувајте ја новата линија, на пр. „Патување“, и изберете ја за мобилни податоци", "По пристигнувањето: вклучете роаминг на податоци за оваа линија"],
   android=["Поставки → Врски / Мрежа и интернет → Управувач со SIM", "Додај eSIM → скенирајте го QR-кодот", "Изберете го новиот eSIM за мобилни податоци", "По пристигнувањето: вклучете роаминг за овој eSIM"],
   tips_t="Добро е да знаете",
   tips=["Секој QR-код може да се инсталира само еднаш – не го бришете eSIM по инсталацијата.", "Пакетот содржи само мобилни податоци. Вашиот број останува на вашата SIM-картичка; повиците и пораките одат преку апликации како WhatsApp."],
   support="Прашања: " + SUPPORT, guide_title="Како да го инсталирате eSIM",
   guide_intro="Вашата туристичка агенција ви даде личен eSIM со QR-код. Инсталирајте го пред поаѓање, додека сте поврзани на Wi-Fi.",
   sheet=["Бр.", "Патник", "Пакет", "ICCID", "SM-DP+ адреса", "Код за активација", "Линк за инсталација", "Предадено", "Инсталирано", "Забелешки"],
   orderlist=["Бр.", "Име и презиме", "Дестинација / пакет", "Датум на патување", "Модел на телефон (по избор)", "Е-пошта (по избор)"],
   orderlist_title="Групна eSIM нарачка – листа", orderlist_note="Еден ред по патник. Пополнетата листа испратете ја на " + SUPPORT + "."),
 "pl": dict(oneclick="Instalacja jednym kliknięciem na iPhonie (iOS 17.4 lub nowszy): dotknij linku w telefonie.", oneclick_link="Zainstaluj eSIM",
   cover="Grupowe zamówienie eSIM", order="Zamówienie", agency="Biuro podróży", date="Data", count="eSIM",
   th=["Nr", "Podróżny", "Pakiet", "ICCID"], your="Twoja eSIM",
   scan="Zeskanuj ten kod QR telefonem, z którym podróżujesz. Zainstaluj eSIM przed wyjazdem, przez Wi-Fi.",
   manual="Instalacja ręczna (jeśli skanowanie nie jest możliwe)", smdp="Adres SM-DP+", code="Kod aktywacyjny",
   ios=["Ustawienia → Sieć komórkowa → Dodaj eSIM", "Wybierz „Użyj kodu QR” i zeskanuj kod", "Nazwij nową linię, np. „Podróż”, i wybierz ją do transmisji danych", "Po przyjeździe: włącz roaming danych dla tej linii"],
   android=["Ustawienia → Połączenia / Sieć i internet → Menedżer kart SIM", "Dodaj eSIM → zeskanuj kod QR", "Wybierz nową eSIM do transmisji danych", "Po przyjeździe: włącz roaming dla tej eSIM"],
   tips_t="Warto wiedzieć",
   tips=["Każdy kod QR można zainstalować tylko raz – nie usuwaj eSIM po instalacji.", "Pakiet obejmuje tylko transmisję danych. Twój numer zostaje na Twojej karcie SIM; połączenia i wiadomości działają przez aplikacje takie jak WhatsApp."],
   support="Pytania: " + SUPPORT, guide_title="Jak zainstalować eSIM",
   guide_intro="Twoje biuro podróży przekazało Ci osobistą eSIM z kodem QR. Zainstaluj ją przed wyjazdem, będąc połączonym z Wi-Fi.",
   sheet=["Nr", "Podróżny", "Pakiet", "ICCID", "Adres SM-DP+", "Kod aktywacyjny", "Link do instalacji", "Przekazano", "Zainstalowano", "Uwagi"],
   orderlist=["Nr", "Imię i nazwisko", "Kierunek / pakiet", "Data podróży", "Model telefonu (opcjonalnie)", "E-mail (opcjonalnie)"],
   orderlist_title="Grupowe zamówienie eSIM – lista", orderlist_note="Jeden wiersz na podróżnego. Wypełnioną listę wyślij na " + SUPPORT + "."),
}
W, H = A4
M = 18 * mm


def read_rows(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = []
        for raw in csv.DictReader(f):
            r = {k.strip().lower(): (v or "").strip() for k, v in raw.items() if k}
            lpa = r.get("lpa") or r.get("activation code") or r.get("ac") or ""
            smdp, code = r.get("smdp", ""), r.get("code", "")
            if lpa.upper().startswith("LPA:"):
                parts = lpa.split("$")
                if len(parts) >= 3:
                    smdp, code = smdp or parts[1], code or parts[2]
            if not lpa and smdp and code:
                lpa = f"LPA:1${smdp}${code}"
            if not lpa:
                sys.exit(f"row without lpa or smdp+code: {r}")
            link = r.get("link") or ("https://esimsetup.apple.com/esim_qrcode_provisioning?carddata="
                                     + urllib.parse.quote(lpa, safe=":$"))
            rows.append(dict(name=r.get("name") or r.get("traveller") or "", plan=r.get("plan", ""),
                             iccid=r.get("iccid", ""), lpa=lpa, smdp=smdp, code=code, link=link))
    return rows


def logo(c, x, y, h=9 * mm):
    img = ImageReader(str(LOGO)); iw, ih = img.getSize()
    c.drawImage(img, x, y, width=h * iw / ih, height=h, mask="auto")


def text(c, x, y, s, size=10, font="Sans", color=INK, width=None, leading=None):
    """Draws wrapped text; returns the y below it."""
    c.setFont(font, size); c.setFillColor(color)
    lines = simpleSplit(s, font, size, width) if width else [s]
    lead = leading or size * 1.35
    for line in lines:
        c.drawString(x, y, line); y -= lead
    return y


def steps(c, x, y, title, items, width, lang_tips=False):
    y = text(c, x, y, title, 11, "Sans-Bold") - 2
    for i, s in enumerate(items, 1):
        c.setFillColor(BLUE); c.setFont("Sans-Bold", 9)
        c.drawString(x, y, "•" if lang_tips else f"{i}.")
        y = text(c, x + 6 * mm, y, s, 9.5, width=width - 6 * mm, leading=13) - 3
    return y


def draw_qr(c, data, x, y, size):
    w = qr.QrCodeWidget(data, barLevel="M"); b = w.getBounds()
    d = Drawing(size, size, transform=[size / (b[2] - b[0]), 0, 0, size / (b[3] - b[1]), 0, 0]); d.add(w)
    renderPDF.draw(d, c, x, y)


def footer(c, t, right=""):
    c.setStrokeColor(LINE); c.line(M, 14 * mm, W - M, 14 * mm)
    text(c, M, 9 * mm, "SofortNetz · Factory Direct LTD · sofortnetz.de · " + t["support"], 8, color=MUTED)
    if right:
        c.setFont("Sans", 8); c.drawRightString(W - M, 9 * mm, right)


def instructions(c, t, y):
    col = (W - 2 * M - 8 * mm) / 2
    y1 = steps(c, M, y, "iPhone", t["ios"], col)
    y2 = steps(c, M + col + 8 * mm, y, "Android", t["android"], col)
    y = min(y1, y2) - 4
    return steps(c, M, y, t["tips_t"], t["tips"], W - 2 * M, lang_tips=True)


def order_pdf(rows, a, t, out):
    c = canvas.Canvas(str(out), pagesize=A4)
    c.setTitle(f"{t['cover']} {a.order}"); c.setAuthor("SofortNetz")
    # cover + list
    logo(c, M, H - M - 9 * mm)
    y = text(c, M, H - M - 25 * mm, t["cover"], 22, "Sans-Bold")
    meta = [(t["order"], a.order), (t["agency"], a.agency), (t["date"], a.date), (t["count"], str(len(rows)))]
    y -= 4
    for k, v in meta:
        text(c, M, y, k, 9.5, color=MUTED); text(c, M + 38 * mm, y, v, 9.5, "Sans-Bold"); y -= 14
    y -= 8
    cols = [M, M + 12 * mm, M + 72 * mm, M + 132 * mm]

    def head(y):
        c.setFillColor(SOFT); c.rect(M, y - 4, W - 2 * M, 16, stroke=0, fill=1)
        for x, h in zip(cols, t["th"]):
            text(c, x + 2, y, h, 9, "Sans-Bold")
        return y - 18
    y = head(y)
    for i, r in enumerate(rows, 1):
        if y < 24 * mm:
            footer(c, t, a.order); c.showPage(); y = head(H - M - 10 * mm)
        for x, v, f in zip(cols, [str(i), r["name"], r["plan"], r["iccid"]], ["Sans", "Sans-Bold", "Sans", "Mono"]):
            c.setFont(f, 9); c.setFillColor(INK)
            c.drawString(x + 2, y, simpleSplit(v, f, 9, 58 * mm)[0] if v else "–")
        c.setStrokeColor(LINE); c.line(M, y - 5, W - M, y - 5); y -= 16
    footer(c, t, a.order); c.showPage()
    # one page per traveller
    for i, r in enumerate(rows, 1):
        logo(c, M, H - M - 8 * mm, 8 * mm)
        c.setFont("Sans", 9); c.setFillColor(MUTED)
        c.drawRightString(W - M, H - M - 5 * mm, f"{a.order} · {i}/{len(rows)}")
        y = text(c, M, H - M - 22 * mm, t["your"], 11, color=BLUE)
        y = text(c, M, y - 10, r["name"] or "—", 22, "Sans-Bold") - 2
        y = text(c, M, y, r["plan"], 12, color=MUTED) - 6
        q = 62 * mm
        c.setStrokeColor(LINE); c.roundRect(M, y - q - 8 * mm, q + 8 * mm, q + 8 * mm, 4 * mm, stroke=1, fill=0)
        draw_qr(c, r["lpa"], M + 4 * mm, y - q - 4 * mm, q)
        x2, wtxt = M + q + 16 * mm, W - 2 * M - q - 16 * mm
        yy = text(c, x2, y - 4, t["scan"], 10.5, width=wtxt, leading=15) - 6
        yy = text(c, x2, yy, t["oneclick"], 9, color=MUTED, width=wtxt, leading=12) - 4
        bw, bh = min(wtxt, 62 * mm), 9 * mm
        c.setFillColor(BLUE); c.roundRect(x2, yy - bh + 3 * mm, bw, bh, 2 * mm, stroke=0, fill=1)
        c.setFillColor(HexColor("#FFFFFF")); c.setFont("Sans-Bold", 10.5)
        c.drawCentredString(x2 + bw / 2, yy - bh / 2 + 1.2 * mm, t["oneclick_link"] + "  ↗")
        c.linkURL(r["link"], (x2, yy - bh + 3 * mm, x2 + bw, yy + 3 * mm), relative=0)
        yy -= bh + 8
        yy = text(c, x2, yy, t["manual"], 9, "Sans-Bold", MUTED, width=wtxt) - 2
        for label, val in ((t["smdp"], r["smdp"]), (t["code"], r["code"]), ("ICCID", r["iccid"])):
            yy = text(c, x2, yy, label, 8.5, color=MUTED)
            yy = text(c, x2, yy, val or "–", 9.5, "Mono", width=wtxt, leading=12) - 4
        y = min(y - q - 8 * mm, yy) - 10 * mm
        instructions(c, t, y)
        footer(c, t)
        c.showPage()
    c.save()


def guide_pdf(t, out):
    c = canvas.Canvas(str(out), pagesize=A4); c.setTitle(t["guide_title"]); c.setAuthor("SofortNetz")
    logo(c, M, H - M - 9 * mm)
    y = text(c, M, H - M - 26 * mm, t["guide_title"], 24, "Sans-Bold") - 4
    y = text(c, M, y, t["guide_intro"], 11, width=W - 2 * M, leading=16) - 12
    instructions(c, t, y)
    footer(c, t); c.save()


def style_sheet(ws, headers, widths):
    thin = Side(style="thin", color="D5DEEA")
    for i, (h, w) in enumerate(zip(headers, widths), 1):
        cell = ws.cell(row=ws.max_row, column=i, value=h)
        cell.font = Font(bold=True, color="FFFFFF"); cell.fill = PatternFill("solid", fgColor="1D4ED8")
        cell.alignment = Alignment(vertical="center"); cell.border = Border(bottom=thin)
        ws.column_dimensions[cell.column_letter].width = w
    ws.freeze_panes = ws.cell(row=ws.max_row + 1, column=1)


def overview_xlsx(rows, a, t, out):
    wb = Workbook(); ws = wb.active; ws.title = t["order"]
    ws.append([t["cover"]]); ws["A1"].font = Font(bold=True, size=14)
    for k, v in ((t["order"], a.order), (t["agency"], a.agency), (t["date"], a.date), (t["count"], len(rows))):
        ws.append([k, v]); ws.cell(row=ws.max_row, column=1).font = Font(color="55657A")
    ws.append([])
    ws.append([]); style_sheet(ws, t["sheet"], [6, 28, 26, 24, 30, 34, 22, 13, 12, 30])
    for i, r in enumerate(rows, 1):
        ws.append([i, r["name"], r["plan"], r["iccid"], r["smdp"], r["code"], t["oneclick_link"], "", "", ""])
        cell = ws.cell(row=ws.max_row, column=7); cell.hyperlink = r["link"]; cell.font = Font(color="1D4ED8", underline="single")
    wb.save(out)


def orderlist_xlsx(t, out):
    wb = Workbook(); ws = wb.active; ws.title = "eSIM"
    ws.append([t["orderlist_title"]]); ws["A1"].font = Font(bold=True, size=14)
    ws.append([t["orderlist_note"]]); ws["A2"].font = Font(color="55657A")
    ws.append([t["agency"], ""]); ws.append([t["date"], ""]); ws.append([])
    ws.append([]); style_sheet(ws, t["orderlist"], [6, 30, 28, 16, 26, 30])
    for i in range(1, 101):
        ws.append([i])
    wb.save(out)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("csv", nargs="?"); p.add_argument("--order"); p.add_argument("--agency", default="")
    p.add_argument("--lang", default="en", choices=sorted(L)); p.add_argument("--date", default=datetime.date.today().strftime("%d.%m.%Y"))
    p.add_argument("--out", default="."); p.add_argument("--guides", action="store_true"); p.add_argument("--templates", action="store_true")
    a = p.parse_args(); out = pathlib.Path(a.out); out.mkdir(parents=True, exist_ok=True)
    if a.guides:
        for lang, t in L.items():
            guide_pdf(t, out / f"esim-installation-guide-{lang}.pdf")
    if a.templates:
        for lang, t in L.items():
            orderlist_xlsx(t, out / f"esim-group-order-list-{lang}.xlsx")
    if a.csv:
        if not a.order:
            p.error("--order is required with a CSV")
        rows, t = read_rows(a.csv), L[a.lang]
        overview_xlsx(rows, a, t, out / f"{a.order}_overview.xlsx")
        order_pdf(rows, a, t, out / f"{a.order}_esims.pdf")
    if not (a.csv or a.guides or a.templates):
        p.print_help()
    for f in sorted(out.iterdir()):
        print(f)


if __name__ == "__main__":
    main()
