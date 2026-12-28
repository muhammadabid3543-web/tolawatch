#!/usr/bin/env python3
"""Static site generator for the gold rate site (English + Urdu).

Usage:  python3 build.py
Reads rates.json, writes the finished site into the ./site folder:
  English pages in the root, Urdu pages (right-to-left) in /ur/.
"""
import json, os, html, shutil
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "site")
CFG = json.load(open(os.path.join(HERE, "rates.json"), encoding="utf-8"))

TOLA_G = 11.664
NAME = CFG["site_name"]
URL = CFG["site_url"].rstrip("/")
e = html.escape

CITIES = [
    # slug, English, Urdu, note (English), note (Urdu)
    ("karachi", "Karachi", "کراچی",
     "The daily benchmark that other cities follow is usually quoted from the Karachi Sarafa Association, so Karachi's rate is the one most shops refer to. Saddar and Tariq Road hold many of the city's best-known jewellery shops.",
     "دوسرے شہروں میں چلنے والا روزانہ کا بینچ مارک عموماً کراچی کی سرافہ ایسوسی ایشن سے جاری ہوتا ہے، اس لیے زیادہ تر دکانیں کراچی کے ریٹ کو ہی حوالہ بناتی ہیں۔ صدر اور طارق روڈ پر شہر کی مشہور زیورات کی دکانیں ہیں۔"),
    ("lahore", "Lahore", "لاہور",
     "Lahore's jewellery trade is centred on the Sarafa Bazaar in the old city, and many shops across the city follow the same benchmark. Liberty Market in Gulberg is another popular place to compare quotes.",
     "لاہور میں سونے کا کاروبار زیادہ تر اندرون شہر کے سرافہ بازار کے گرد ہے، اور شہر بھر کی بہت سی دکانیں یہی بینچ مارک اپناتی ہیں۔ گلبرگ کی لبرٹی مارکیٹ بھی قیمتوں کا موازنہ کرنے کی مشہور جگہ ہے۔"),
    ("islamabad", "Islamabad", "اسلام آباد",
     "In Islamabad most gold shops are in the markets of the older sectors and in Blue Area, and quotes usually track the national benchmark closely.",
     "اسلام آباد میں سونے کی زیادہ تر دکانیں پرانے سیکٹرز کی مارکیٹوں اور بلیو ایریا میں ہیں، اور قیمتیں عموماً قومی بینچ مارک کے قریب رہتی ہیں۔"),
    ("rawalpindi", "Rawalpindi", "راولپنڈی",
     "Raja Bazaar is one of the best-known places to buy gold in Rawalpindi, and its sarafa market serves buyers from across the Potohar region.",
     "راولپنڈی میں راجہ بازار سونا خریدنے کی مشہور جگہوں میں سے ایک ہے، اور اس کا سرافہ بازار پورے پوٹھوہار کے خریداروں کی خدمت کرتا ہے۔"),
    ("peshawar", "Peshawar", "پشاور",
     "Peshawar's old-city bazaars, especially around Chowk Yadgar, are the heart of its gold trade, with strong demand for traditional bridal sets.",
     "پشاور کے اندرون شہر کے بازار، خاص طور پر چوک یادگار کے آس پاس، سونے کے کاروبار کا مرکز ہیں، جہاں روایتی دلہن کے سیٹوں کی مانگ زیادہ ہے۔"),
    ("quetta", "Quetta", "کوئٹہ",
     "Quetta is Balochistan's main gold market; buyers from smaller towns in the province often travel here for wedding jewellery.",
     "کوئٹہ بلوچستان کی سب سے بڑی سونے کی مارکیٹ ہے؛ صوبے کے چھوٹے شہروں کے خریدار اکثر شادی کے زیورات کے لیے یہاں آتے ہیں۔"),
    ("faisalabad", "Faisalabad", "فیصل آباد",
     "Faisalabad's eight bazaars around the Clock Tower include a busy sarafa market serving the whole textile belt.",
     "فیصل آباد کے گھنٹہ گھر کے گرد آٹھ بازاروں میں ایک مصروف سرافہ بازار بھی ہے جو پورے ٹیکسٹائل علاقے کی خدمت کرتا ہے۔"),
    ("multan", "Multan", "ملتان",
     "Multan's Hussain Agahi bazaar is the centre of gold buying in south Punjab, drawing customers from surrounding districts.",
     "ملتان کا حسین آگاہی بازار جنوبی پنجاب میں سونا خریدنے کا مرکز ہے، جہاں اردگرد کے اضلاع سے گاہک آتے ہیں۔"),
    ("hyderabad", "Hyderabad", "حیدرآباد",
     "Hyderabad is Sindh's second city and its Shahi Bazaar is a long-standing centre for gold and silver jewellery in the region.",
     "حیدرآباد سندھ کا دوسرا بڑا شہر ہے اور اس کا شاہی بازار علاقے میں سونے چاندی کے زیورات کا پرانا مرکز ہے۔"),
    ("gujranwala", "Gujranwala", "گوجرانوالہ",
     "Gujranwala's industrial families are big gold buyers, and the city's sarafa market near the old GT Road stays busy through the wedding season.",
     "گوجرانوالہ کے صنعتی خاندان سونے کے بڑے خریدار ہیں، اور پرانی جی ٹی روڈ کے قریب شہر کا سرافہ بازار شادیوں کے موسم میں مصروف رہتا ہے۔"),
    ("sialkot", "Sialkot", "سیالکوٹ",
     "Sialkot's export earnings support a strong local gold market, with many shops concentrated around the old city and Paris Road.",
     "سیالکوٹ کی برآمدی آمدنی مقامی سونے کی مارکیٹ کو مضبوط رکھتی ہے، اور بہت سی دکانیں اندرون شہر اور پیرس روڈ کے آس پاس ہیں۔"),
    ("bahawalpur", "Bahawalpur", "بہاولپور",
     "Bahawalpur serves the Cholistan region, and its bazaars see seasonal demand from farming families after harvests.",
     "بہاولپور چولستان کے علاقے کا مرکز ہے، اور اس کے بازاروں میں فصل کے بعد کاشتکار خاندانوں کی موسمی مانگ نظر آتی ہے۔"),
    ("sargodha", "Sargodha", "سرگودھا",
     "Sargodha is the citrus capital of Pakistan, and gold buying here often follows the kinnow harvest income cycle.",
     "سرگودھا پاکستان کا ترشاوہ پھلوں کا دارالحکومت ہے، اور یہاں سونے کی خریداری اکثر کنو کی فصل کی آمدنی کے چکر کے ساتھ چلتی ہے۔"),
    ("sukkur", "Sukkur", "سکھر",
     "Sukkur sits on the Indus and is the trading hub of upper Sindh, so its sarafa shops serve a wide rural catchment.",
     "سکھر دریائے سندھ کے کنارے واقع ہے اور بالائی سندھ کا تجارتی مرکز ہے، اس لیے اس کی سرافہ دکانیں وسیع دیہی علاقے کی خدمت کرتی ہیں۔"),
    ("larkana", "Larkana", "لاڑکانہ",
     "Larkana is a key market town for north-west Sindh, and wedding-season gold demand here is closely tied to the rice harvest.",
     "لاڑکانہ شمال مغربی سندھ کا اہم تجارتی شہر ہے، اور یہاں شادیوں کے موسم میں سونے کی مانگ چاول کی فصل سے جڑی ہوتی ہے۔"),
    ("sheikhupura", "Sheikhupura", "شیخوپورہ",
     "Sheikhupura's growing industrial estates have expanded its gold market, with most jewellers in the old city bazaars.",
     "شیخوپورہ کی بڑھتی صنعتی بستیوں نے اس کی سونے کی مارکیٹ کو وسعت دی ہے، اور زیادہ تر جیولر اندرون شہر کے بازاروں میں ہیں۔"),
    ("rahim-yar-khan", "Rahim Yar Khan", "رحیم یار خان",
     "Rahim Yar Khan anchors the cotton belt of south Punjab, and its gold shops see strong demand after the cotton season.",
     "رحیم یار خان جنوبی پنجاب کی کپاس کی پٹی کا مرکز ہے، اور اس کی سونے کی دکانوں پر کپاس کے موسم کے بعد مانگ بڑھ جاتی ہے۔"),
    ("jhang", "Jhang", "جھنگ",
     "Jhang is an old market town between the Chenab and Jhelum rivers, serving farming families across the district.",
     "جھنگ دریائے چناب اور جہلم کے درمیان واقع پرانا تجارتی شہر ہے جو پورے ضلع کے کاشتکار خاندانوں کی خدمت کرتا ہے۔"),
    ("gujrat", "Gujrat", "گجرات",
     "Gujrat is famous for fans and pottery, and remittances from its large overseas community also feed local gold buying.",
     "گجرات پنکھوں اور مٹی کے برتنوں کے لیے مشہور ہے، اور اس کی بڑی بیرون ملک برادری کی ترسیلات بھی مقامی سونے کی خریداری کو سہارا دیتی ہیں۔"),
    ("kasur", "Kasur", "قصور",
     "Kasur, near the Indian border, has a traditional bazaar economy where gold is still a preferred form of family savings.",
     "بھارتی سرحد کے قریب قصور کی معیشت روایتی بازاروں پر مبنی ہے جہاں سونا اب بھی خاندانی بچت کی پسندیدہ شکل ہے۔"),
    ("mardan", "Mardan", "مردان",
     "Mardan is Khyber Pakhtunkhwa's second city, and its gold market serves the fertile Peshawar valley towns around it.",
     "مردان خیبر پختونخوا کا دوسرا بڑا شہر ہے، اور اس کی سونے کی مارکیٹ وادی پشاور کے اردگرد کے قصبوں کی خدمت کرتی ہے۔"),
    ("abbottabad", "Abbottabad", "ایبٹ آباد",
     "Abbottabad is the gateway to the northern areas, and its jewellers serve both the city and the Hazara region.",
     "ایبٹ آباد شمالی علاقوں کا دروازہ ہے، اور اس کے جیولر شہر کے ساتھ پورے ہزارہ خطے کی خدمت کرتے ہیں۔"),
    ("mirpur", "Mirpur", "میرپور",
     "Mirpur in Azad Kashmir receives heavy remittances from Britain, which makes its gold market one of the strongest in the region.",
     "آزاد کشمیر کے میرپور میں برطانیہ سے بھاری ترسیلات آتی ہیں، جس سے اس کی سونے کی مارکیٹ خطے کی مضبوط ترین مارکیٹوں میں سے ایک ہے۔"),
    ("muzaffarabad", "Muzaffarabad", "مظفرآباد",
     "Muzaffarabad is the capital of Azad Kashmir, and its bazaars supply gold jewellery to the surrounding mountain valleys.",
     "مظفرآباد آزاد کشمیر کا دارالحکومت ہے، اور اس کے بازار اردگرد کی پہاڑی وادیوں کو سونے کے زیورات فراہم کرتے ہیں۔"),
    ("gilgit", "Gilgit", "گلگت",
     "Gilgit is the main trading town of Gilgit-Baltistan; gold arrives here from down-country markets, so making charges can run higher.",
     "گلگت گلگت بلتستان کا مرکزی تجارتی شہر ہے؛ سونا یہاں نیچے کے شہروں کی مارکیٹوں سے آتا ہے، اس لیے میکنگ چارجز زیادہ ہو سکتے ہیں۔"),
    ("sahiwal", "Sahiwal", "ساہیوال",
     "Sahiwal is a major agricultural market in central Punjab, and gold demand here rises after wheat and maize harvests.",
     "ساہیوال وسطی پنجاب کی بڑی زرعی منڈی ہے، اور یہاں سونے کی مانگ گندم اور مکئی کی فصل کے بعد بڑھتی ہے۔"),
]

MONTHS_UR = ["جنوری", "فروری", "مارچ", "اپریل", "مئی", "جون", "جولائی", "اگست", "ستمبر", "اکتوبر", "نومبر", "دسمبر"]
MON3 = {m: i for i, m in enumerate(["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"])}

LANG = "en"
LRI, PDI = "\u2066", "\u2069"      # keep numbers and "Rs" in one piece inside Urdu sentences


def t(en, ur):
    return ur if LANG == "ur" else en


def r(x):
    return int(x + 0.5)


def fmt(n):
    return f"{r(n):,}"


def money(n):
    s = f"Rs {fmt(n)}"
    return LRI + s + PDI if LANG == "ur" else s


# ---------- numbers ----------
B = CFG["tola_24k"]
G24 = B / TOLA_G
KARATS = [(24, "pure"), (22, ""), (21, ""), (20, ""), (18, "")]


def rate(k):
    f = k / 24
    return {"tola": B * f, "g10": G24 * 10 * f, "g1": G24 * f}


R = {k: rate(k) for k, _ in KARATS}
CHG = B - CFG["prev_tola_24k"]
PCT = abs(CHG) / CFG["prev_tola_24k"] * 100

# ---------- extended data (silver, petrol, FX, countries) ----------
OZ_G = 31.1034768
FX = CFG.get("fx", {})            # units of currency per 1 USD
SPOT = CFG.get("spot_usd_oz")     # gold USD per troy ounce
SILVER_OZ = CFG.get("silver_usd_oz")
PETROL = CFG.get("petrol", {})

COUNTRIES = [
    # slug, English, Urdu, ur-slug, currency code, symbol, note en, note ur
    ("usa", "USA", "امریکہ", "america", "USD", "$",
     "In the United States gold is quoted per troy ounce, and most buyers pay a premium over spot for coins and bars.",
     "امریکہ میں سونا فی ٹرائے اونس کے حساب سے کوٹ ہوتا ہے، اور زیادہ تر خریدار سکوں اور بسکٹوں پر اسپاٹ سے اوپر پریمیم دیتے ہیں۔"),
    ("uk", "United Kingdom", "برطانیہ", "bartania", "GBP", "£",
     "In the UK gold is quoted per troy ounce in pounds; investment gold bars and coins are VAT-free, unlike jewellery.",
     "برطانیہ میں سونا پاؤنڈ میں فی ٹرائے اونس کوٹ ہوتا ہے؛ سرمایہ کاری والے بسکٹ اور سکے زیورات کے برعکس وی اے ٹی سے مستثنیٰ ہیں۔"),
    ("india", "India", "انڈیا", "india", "INR", "₹",
     "India is one of the world's biggest gold consumers; rates are usually quoted per 10 grams and include import duty and GST.",
     "انڈیا دنیا کے سب سے بڑے سونے کے صارفین میں سے ہے؛ ریٹ عموماً فی 10 گرام کوٹ ہوتا ہے اور اس میں درآمدی ڈیوٹی اور جی ایس ٹی شامل ہوتا ہے۔"),
    ("uae", "UAE", "متحدہ عرب امارات", "uae", "AED", "AED ",
     "Dubai is a global gold hub and UAE rates are quoted per gram with low making charges, which attracts many Pakistani buyers.",
     "دبئی عالمی سونے کا مرکز ہے اور امارات میں ریٹ فی گرام کم میکنگ چارجز کے ساتھ ملتا ہے، جو بہت سے پاکستانی خریداروں کو کھینچتا ہے۔"),
    ("saudi-arabia", "Saudi Arabia", "سعودی عرب", "saudi-arab", "SAR", "SAR ",
     "In Saudi Arabia gold is quoted per gram in riyals, and 21K and 22K jewellery is the most common.",
     "سعودی عرب میں سونا ریال میں فی گرام کوٹ ہوتا ہے، اور 21 اور 22 قیراط کے زیورات سب سے عام ہیں۔"),
    ("canada", "Canada", "کینیڈا", "canada", "CAD", "C$",
     "Canada is a major gold-mining country and prices are quoted per troy ounce in Canadian dollars.",
     "کینیڈا سونے کی کان کنی کا بڑا ملک ہے اور قیمتیں کینیڈین ڈالر میں فی ٹرائے اونس کوٹ ہوتی ہیں۔"),
    ("australia", "Australia", "آسٹریلیا", "australia", "AUD", "A$",
     "Australia is among the top gold producers; local prices are quoted per troy ounce in Australian dollars.",
     "آسٹریلیا سونے کے بڑے پیدا کنندگان میں شامل ہے؛ مقامی قیمتیں آسٹریلین ڈالر میں فی ٹرائے اونس کوٹ ہوتی ہیں۔"),
    ("bangladesh", "Bangladesh", "بنگلہ دیش", "bangladesh", "BDT", "৳",
     "In Bangladesh gold is traditionally weighed in bhori (about 11.664 g, like the tola) and quoted in taka.",
     "بنگلہ دیش میں سونا روایتی طور پر بھوری (تقریباً 11.664 گرام، تولے کی طرح) میں تولا جاتا ہے اور ٹکا میں کوٹ ہوتا ہے۔"),
]

CURRENCIES = [
    # code, English, Urdu, ur-slug
    ("USD", "US Dollar", "امریکی ڈالر", "dollar"),
    ("GBP", "British Pound", "برطانوی پاؤنڈ", "pound"),
    ("EUR", "Euro", "یورو", "euro"),
    ("AED", "UAE Dirham", "اماراتی درہم", "dirham"),
    ("SAR", "Saudi Riyal", "سعودی ریال", "riyal"),
    ("INR", "Indian Rupee", "بھارتی روپیہ", "indian-rupee"),
    ("CAD", "Canadian Dollar", "کینیڈین ڈالر", "canadian-dollar"),
    ("AUD", "Australian Dollar", "آسٹریلین ڈالر", "australian-dollar"),
    ("CNY", "Chinese Yuan", "چینی یوان", "yuan"),
    ("QAR", "Qatari Riyal", "قطری ریال", "qatari-riyal"),
    ("KWD", "Kuwaiti Dinar", "کویتی دینار", "kuwaiti-dinar"),
    ("BDT", "Bangladeshi Taka", "بنگلہ دیشی ٹکا", "taka"),
]


def fx_pkr(code):
    """PKR per 1 unit of code, from USD-based FX table."""
    if code == "PKR":
        return 1.0
    if FX.get("PKR") and FX.get(code):
        return FX["PKR"] / FX[code]
    return None


def gold_local(code):
    """24K gold price per gram in the given currency, from spot."""
    if SPOT and FX.get(code):
        return SPOT / OZ_G * FX[code]
    return None



def date_label():
    if LANG == "ur":
        try:
            d = datetime.strptime(CFG["date_iso"], "%Y-%m-%d")
            return f"{d.day} {MONTHS_UR[d.month - 1]} {d.year}"
        except Exception:
            pass
    return CFG["date_label"]


def updated_label():
    tm = CFG.get("updated_time_label", "")
    return f"{date_label()} · {tm}" if tm else date_label()


def prev_label():
    lab = CFG["prev_label"]
    if LANG == "ur":
        try:
            day, mon = lab.split()
            return f"{int(day)} {MONTHS_UR[MON3[mon[:3]]]}"
        except Exception:
            return "کل" if lab == "yesterday" else lab
    return lab


def source_text():
    if LANG == "ur":
        return CFG.get("source_ur") or CFG["source"]
    return CFG["source"]


# ---------- paths ----------
TRUST_PAGES = {
    # key: (english path, urdu path)
    "about": ("about.html", "ur/hamare-bare-mein.html"),
    "contact": ("contact.html", "ur/rabta.html"),
    "privacy": ("privacy-policy.html", "ur/privacy-policy.html"),
    "disclaimer": ("disclaimer.html", "ur/disclaimer.html"),
}
CONTACT_EMAIL = CFG.get("contact_email", "muhammadabid3543@gmail.com")
SOCIAL_LABELS = [("facebook", "Facebook"), ("youtube", "YouTube"), ("instagram", "Instagram"),
                 ("tiktok", "TikTok"), ("pinterest", "Pinterest")]


def social_links():
    """(label, url) pairs from rates.json 'social' dict; empty values are skipped."""
    social = CFG.get("social") or {}
    return [(label, social[key].strip()) for key, label in SOCIAL_LABELS
            if isinstance(social.get(key), str) and social[key].strip()]


def page_path(key, lang):
    if key == "home":
        return "" if lang == "en" else "ur/"
    if key == "silver":
        return "silver-rate-in-pakistan.html" if lang == "en" else "ur/chandi-ka-rate.html"
    if key == "petrol":
        return "petrol-price-in-pakistan.html" if lang == "en" else "ur/petrol-ki-qeemat.html"
    if key == "currency":
        return "currency-rates-in-pakistan.html" if lang == "en" else "ur/currency-rate.html"
    if key in TRUST_PAGES:
        return TRUST_PAGES[key][0] if lang == "en" else TRUST_PAGES[key][1]
    if key.startswith("cur:"):
        code = key[4:]
        if lang == "en":
            return f"{code.lower()}-to-pkr.html"
        ur = next(c[3] for c in CURRENCIES if c[0] == code)
        return f"ur/{ur}-ka-rate.html"
    if key.startswith("country:"):
        slug = key[8:]
        if lang == "en":
            return f"gold-rate-in-{slug}.html"
        ur = next(c[3] for c in COUNTRIES if c[0] == slug)
        return f"ur/{ur}-mein-sone-ka-rate.html"
    return f"gold-rate-{key}.html" if lang == "en" else f"ur/sone-ka-rate-{key}.html"


def public_path(key, lang):
    """URL path as Cloudflare Pages serves it: .html files redirect (308)
    to the extensionless path, so canonicals, hreflang, sitemap and
    internal links must use the extensionless form."""
    path = page_path(key, lang)
    return path[:-5] if path.endswith(".html") else path


def url_of(key, lang=None):
    return "/" + public_path(key, lang or LANG)


# ---------- assets ----------
CSS = """
*{box-sizing:border-box}
body{margin:0;background:#FAF7F0;color:#15130E;font-family:'Inter',system-ui,sans-serif;line-height:1.5}
h1,h2,h3{font-family:'Space Grotesk','Inter',sans-serif;margin:0;letter-spacing:-0.02em}
a{color:#7A5A06}a:hover{color:#4F3A02}
a:focus-visible,button:focus-visible,input:focus-visible,select:focus-visible,summary:focus-visible{outline:3px solid #7A5A06;outline-offset:2px}
.dk a:focus-visible{outline-color:#E8B93C}
.wrap{max-width:1160px;margin:0 auto}
.hero{background:#15130E;color:#F3EDDD;padding:0 20px 72px}
.nav{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:16px;padding:20px 0;border-bottom:1px solid #3A3526}
.brand{display:flex;align-items:center;gap:12px;text-decoration:none;color:#F3EDDD;min-height:44px}
.coin{display:inline-flex;align-items:center;justify-content:center;width:40px;height:40px;border-radius:50%;background:#E8B93C;color:#15130E;font-family:'Space Grotesk',sans-serif;font-weight:700;font-size:15px}
.brand b{font-family:'Space Grotesk',sans-serif;font-size:22px}
.nav .links{display:flex;flex-wrap:wrap;align-items:center;gap:4px 8px}
.nav .links a{color:#F3EDDD;text-decoration:none;padding:10px 12px;font-size:15px;font-weight:500}
.nav .links a.lang{border:1px solid #6E6650;border-radius:999px;padding:8px 16px;margin-inline-start:8px}
.crumbs{padding:18px 0 0;font-size:14px;color:#C9C0A8}
.crumbs a{color:#E8DFC6}
.herogrid{display:flex;flex-wrap:wrap;gap:48px 56px;align-items:center;padding-top:48px}
.col{flex:1 1 440px;min-width:0}
.pill{display:inline-flex;align-items:center;gap:10px;padding:8px 14px;border:1px solid #5A5340;border-radius:999px;font-size:14px;font-weight:500;color:#E8DFC6}
.pill i{width:8px;height:8px;border-radius:50%;background:#E8B93C}
.hero h1{margin-top:24px;font-weight:700;font-size:clamp(36px,6vw,62px);line-height:1.05;color:#fff}
.ur{margin:16px 0 0;font-family:'Noto Naskh Arabic',serif;font-weight:600;font-size:26px;line-height:1.6;color:#E8B93C}
.lead{margin:16px 0 0;font-size:18px;line-height:1.6;color:#C9C0A8;max-width:52ch}
.btns{display:flex;flex-wrap:wrap;gap:12px;margin-top:32px}
.btn{display:inline-flex;align-items:center;justify-content:center;min-height:52px;padding:0 28px;border-radius:12px;font-weight:600;font-size:16px;text-decoration:none}
.btn.gold{background:#E8B93C;color:#15130E}.btn.gold:hover{color:#15130E;background:#F0C85A}
.btn.line{border:1px solid #6E6650;color:#F3EDDD}.btn.line:hover{color:#fff}
.card{flex:1 1 400px;min-width:0;background:#201D15;border:1px solid #3A3526;border-radius:24px;padding:32px}
.card .lab{font-size:14px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:#C9C0A8}
.card .big{margin-top:12px;font-family:'Space Grotesk',sans-serif;font-weight:700;font-size:clamp(40px,6vw,60px);line-height:1;letter-spacing:-.03em;color:#E8B93C}
.chg{margin-top:20px;display:inline-flex;align-items:center;gap:8px;padding:8px 12px;border-radius:999px;font-size:14px;font-weight:600}
.chg.down{background:#3A2018;color:#F4A28B}.chg.up{background:#14301F;color:#7FD99A}.chg.flat{background:#2B2820;color:#E8DFC6}
.mini{display:flex;flex-wrap:wrap;margin-top:28px;border-top:1px solid #3A3526}
.mini div{flex:1 1 33%;min-width:120px;padding:20px 0 0;padding-inline-end:12px}
.mini small{display:block;font-size:13px;color:#C9C0A8}
.mini strong{display:block;margin-top:6px;font-family:'Space Grotesk',sans-serif;font-size:22px;color:#fff}
section{padding:72px 20px}
.eyebrow{font-size:14px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:#7A5A06}
h2{margin-top:12px;font-weight:700;font-size:clamp(28px,4vw,40px);line-height:1.1}
.sub{margin:12px 0 0;font-size:17px;line-height:1.6;color:#4A4536;max-width:62ch}
.tablebox{margin-top:32px;background:#fff;border:1px solid #E6DFCE;border-radius:16px;overflow-x:auto}
table{border-collapse:separate;border-spacing:0;width:100%;min-width:560px}
th,td{padding:20px 24px;font-size:17px;text-align:end;border-bottom:1px solid #E6DFCE;font-variant-numeric:tabular-nums}
th:first-child,td:first-child{text-align:start}
thead th{padding:18px 24px;font-size:13px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;color:#4A4536;background:#F3EDDD}
tbody tr:last-child th,tbody tr:last-child td{border-bottom:0}
tbody tr.top th,tbody tr.top td{background:#FFF8E1;font-weight:700}
tbody th{font-weight:600}
tbody th small{font-weight:500;font-size:13px;color:#7A5A06}
.note{margin:16px 0 0;font-size:14px;line-height:1.6;color:#5C5543}
.calcbox{background:#fff;border:1px solid #E6DFCE;border-radius:24px;padding:clamp(24px,4vw,48px)}
.calcgrid{display:flex;flex-wrap:wrap;gap:32px;margin-top:32px}
.form{flex:1 1 340px;min-width:0;display:flex;flex-direction:column;gap:20px}
.field{display:flex;flex-direction:column;gap:8px}
.row2{display:flex;flex-wrap:wrap;gap:20px}.row2 .field{flex:1 1 150px}
label{font-size:15px;font-weight:600}
input,select{height:52px;padding:0 14px;font-size:18px;font-family:inherit;color:#15130E;background:#fff;border:1px solid #8C8369;border-radius:10px;width:100%}
input[type=number]{direction:ltr;text-align:start}
.result{flex:1 1 320px;min-width:0;background:#15130E;border-radius:18px;padding:32px;display:flex;flex-direction:column;justify-content:center;color:#E8DFC6}
.result .lab{font-size:14px;font-weight:600;letter-spacing:.08em;text-transform:uppercase;color:#C9C0A8}
.result .val{margin-top:12px;font-family:'Space Grotesk',sans-serif;font-weight:700;font-size:clamp(32px,5vw,50px);line-height:1.05;color:#E8B93C;overflow-wrap:anywhere}
.result .meta{margin-top:20px;padding-top:20px;border-top:1px solid #3A3526;display:flex;flex-direction:column;gap:8px;font-size:15px}
.result strong{color:#fff}
.result p{margin:20px 0 0;font-size:13px;color:#B9B09B}
.chips{display:flex;flex-wrap:wrap;gap:12px;margin-top:28px}
.chip{display:inline-flex;align-items:center;min-height:48px;padding:0 22px;border-radius:999px;background:#fff;border:1px solid #CFC6AE;color:#15130E;font-weight:600;font-size:16px;text-decoration:none}
.chip:hover{background:#FFF8E1;color:#15130E}
.chip[aria-current=page]{background:#15130E;color:#fff;border-color:#15130E}
.tint{background:#F3EDDD}
.cards{display:flex;flex-wrap:wrap;gap:20px;margin-top:36px}
.cards>div{flex:1 1 280px;min-width:0;background:#fff;border:1px solid #E6DFCE;border-radius:18px;padding:28px}
.cards b{font-family:'Space Grotesk',sans-serif;font-size:15px;color:#7A5A06}
.cards h3{margin-top:12px;font-size:22px}
.cards p{margin:10px 0 0;font-size:16px;line-height:1.65;color:#4A4536}
.prose{max-width:70ch;font-size:17px;line-height:1.7;color:#4A4536}
.prose p{margin:16px 0 0}
.prose ul{margin:16px 0 0;padding-inline-start:22px}.prose li{margin-top:8px}
.adslot{display:flex;align-items:center;justify-content:center;min-height:110px;border:2px dashed #B7AE96;border-radius:14px;color:#5C5543;font-size:14px;text-align:center;padding:16px;margin:0 auto;max-width:1160px}
.faq{max-width:860px;margin:0 auto}
.faq .items{margin-top:28px;border-top:1px solid #E6DFCE}
details{border-bottom:1px solid #E6DFCE}
summary{list-style:none;cursor:pointer;display:flex;justify-content:space-between;align-items:center;gap:16px;padding:20px 0;min-height:44px;font-size:18px;font-weight:600}
summary::-webkit-details-marker{display:none}
summary svg{flex:none;transition:transform .2s}
details[open] summary svg{transform:rotate(45deg)}
details p{margin:0 0 20px;font-size:16px;line-height:1.7;color:#4A4536;max-width:68ch}
footer{background:#15130E;color:#C9C0A8;padding:56px 20px 40px}
footer .top{display:flex;flex-wrap:wrap;gap:32px;justify-content:space-between}
footer .links{display:flex;flex-wrap:wrap;gap:4px 24px;align-items:flex-start}
footer .links a{color:#E8DFC6;text-decoration:none;padding:10px 0;font-size:15px}
footer .legal{margin:36px 0 0;padding-top:24px;border-top:1px solid #3A3526;font-size:13px;line-height:1.7;color:#B9B09B;max-width:90ch}
html[lang=ur] body{font-family:'Noto Naskh Arabic','Inter',serif;line-height:1.9}
html[lang=ur] h1,html[lang=ur] h2,html[lang=ur] h3,html[lang=ur] summary{font-family:'Noto Naskh Arabic','Space Grotesk',serif}
html[lang=ur] *{letter-spacing:0!important;text-transform:none!important}
html[lang=ur] .hero h1{line-height:1.4}
html[lang=ur] h2{line-height:1.45}
html[lang=ur] .lab,html[lang=ur] .eyebrow,html[lang=ur] thead th{font-size:15px}
@media (prefers-reduced-motion:reduce){summary svg{transition:none}}
.ticker{background:#0B0E11;color:#EAECEF;overflow:hidden;white-space:nowrap;border-bottom:1px solid #1E2329;font-size:13px}
.ticker .track{display:inline-block;padding:8px 0;animation:tick 40s linear infinite}
.ticker:hover .track{animation-play-state:paused}
@keyframes tick{from{transform:translateX(0)}to{transform:translateX(-50%)}}
.ticker b{color:#F0B90B;margin:0 6px 0 18px}
.ticker .up{color:#0ECB81}.ticker .down{color:#F6465D}
@media (prefers-reduced-motion:reduce){.ticker .track{animation:none}}

"""

JS = """
(function(){
  var box=document.getElementById('calc'); if(!box) return;
  var TOLA=11.664, base=parseFloat(box.getAttribute('data-tola24'));
  var tEmpty=box.getAttribute('data-empty'), tRate=box.getAttribute('data-rate'), tG=box.getAttribute('data-gunit');
  var per={tola:TOLA,masha:TOLA/12,ratti:TOLA/96,gram:1};
  var w=document.getElementById('weight'),u=document.getElementById('unit'),k=document.getElementById('karat');
  var out=document.getElementById('cv'),gm=document.getElementById('cg'),rt=document.getElementById('cr');
  function f(n){return Math.round(n).toLocaleString('en-US');}
  function rateText(g24,kk){return tRate.replace('{r}',f(g24*kk/24)).replace('{k}',kk);}
  function run(){
    var x=parseFloat(w.value), kk=parseFloat(k.value), g24=base/TOLA;
    if(!isFinite(x)||x<=0){out.textContent=tEmpty;gm.textContent='—';rt.textContent=rateText(g24,kk);return;}
    var grams=x*per[u.value];
    out.textContent='Rs '+f(grams*g24*kk/24);
    gm.textContent=grams.toFixed(3)+tG;
    rt.textContent=rateText(g24,kk);
  }
  ['input','change'].forEach(function(ev){w.addEventListener(ev,run);u.addEventListener(ev,run);k.addEventListener(ev,run);});
  run();
})();
"""

PLUS = '<svg aria-hidden="true" width="20" height="20" viewBox="0 0 20 20"><path d="M10 3v14M3 10h14" stroke="#7A5A06" stroke-width="2" stroke-linecap="round" fill="none"/></svg>'


# ---------- components ----------
def kname(k):
    return t(f"{k}K", f"{k} قیراط")


def head(title, desc, key, jsonld=None):
    canon = f"{URL}/{public_path(key, LANG)}"
    alts = "".join(f'<link rel="alternate" hreflang="{l}" href="{URL}/{public_path(key, l)}">' for l in ("en", "ur"))
    alts += f'<link rel="alternate" hreflang="x-default" href="{URL}/{public_path(key, "en")}">'
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>' if jsonld else ""
    d = ' dir="rtl"' if LANG == "ur" else ""
    return f"""<!doctype html>
<html lang="{LANG}"{d}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<script>window.dataLayer=window.dataLayer||[];function gtag(){{dataLayer.push(arguments)}}gtag('js',new Date());gtag('config','G-0W5J77BTYJ');(function(){{var l=function(){{var s=document.createElement('script');s.async=true;s.src='https://www.googletagmanager.com/gtag/js?id=G-0W5J77BTYJ';document.head.appendChild(s)}};if('requestIdleCallback' in window){{requestIdleCallback(l,{{timeout:3000}})}}else{{setTimeout(l,2000)}}}})();</script>
<meta name="google-site-verification" content="us3ZVh2wpsgg7wSjWsv6lqMSGFXQXHYgoQlYcRmcPEk">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canon}">
{alts}
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{canon}">
<meta property="og:locale" content="{t('en_US', 'ur_PK')}">
<meta property="og:image" content="{URL}/og.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:image" content="{URL}/og.png">
<link rel="icon" type="image/png" href="/favicon.png">
<link rel="apple-touch-icon" href="/favicon.png">
<meta name="theme-color" content="#15130E">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="preload" as="style" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Noto+Naskh+Arabic:wght@400;500;600;700&family=Space+Grotesk:wght@500;700&display=swap" onload="this.onload=null;this.rel='stylesheet'">
<noscript><link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Noto+Naskh+Arabic:wght@400;500;600;700&family=Space+Grotesk:wght@500;700&display=swap" rel="stylesheet"></noscript>
<style>{CSS}</style>
{ld}
</head>
<body>
"""


def nav(key):
    other = "ur" if LANG == "en" else "en"
    switch = "اردو" if LANG == "en" else "English"
    home = url_of("home")
    return f"""<nav class="nav" aria-label="{t('Main', 'مینو')}">
<a class="brand" href="{home}"><span class="coin">Au</span><b>{e(NAME)}</b></a>
<div class="links"><a href="{home}#rates">{t('Rates', 'ریٹ')}</a><a href="{home}#calculator">{t('Calculator', 'کیلکولیٹر')}</a><a href="{home}#cities">{t('Cities', 'شہر')}</a><a href="{url_of('silver')}">{t('Silver', 'چاندی')}</a><a href="{url_of('petrol')}">{t('Petrol', 'پیٹرول')}</a><a href="{url_of('currency')}">{t('Currency', 'کرنسی')}</a><a href="{home}#faq">{t('FAQ', 'سوالات')}</a><a class="lang" href="{url_of(key, other)}" hreflang="{other}" lang="{other}">{switch}</a></div>
</nav>
<div class="ticker" aria-label="Live rates"><div class="track" id="ticker-track">Live rates loading…</div></div>"""


def change_pill():
    amt = money(abs(CHG))
    pct = f"{PCT:.2f}%"
    pv = e(prev_label())
    if CHG < 0:
        cls = "down"
        arrow = '<svg aria-hidden="true" width="12" height="12" viewBox="0 0 12 12"><path d="M6 10 1 3h10z" fill="currentColor"/></svg>'
        text = t(f"{amt} ({pct}) since {pv}", f"{pv} سے {amt} ({pct}) کمی")
    elif CHG > 0:
        cls = "up"
        arrow = '<svg aria-hidden="true" width="12" height="12" viewBox="0 0 12 12"><path d="M6 2 1 9h10z" fill="currentColor"/></svg>'
        text = t(f"{amt} ({pct}) since {pv}", f"{pv} سے {amt} ({pct}) اضافہ")
    else:
        return f'<div class="chg flat">{t("No change since " + pv, pv + " سے کوئی تبدیلی نہیں")}</div>'
    return f'<div class="chg {cls}">{arrow} {text}</div>'


def hero(key, h1, urdu_line, lead, crumbs_html=""):
    est = CFG.get("rate_label", "Benchmark rate") == "Estimated rate"
    pill = t(CFG.get("rate_label", "Benchmark rate"), "اندازاً ریٹ" if est else "بینچ مارک ریٹ")
    ur_p = f'<p class="ur" lang="ur" dir="rtl" style="text-align:left">{urdu_line}</p>' if urdu_line else ""
    return f"""<header class="hero dk"><div class="wrap">
{nav(key)}
{crumbs_html}
<div class="herogrid">
<div class="col">
<div class="pill"><i></i>{e(pill)} · {e(updated_label())}</div>
<h1>{e(h1)}</h1>
{ur_p}
<p class="lead">{e(lead)}</p>
<div class="btns"><a class="btn gold" href="#calculator">{t('Calculate your gold value', 'اپنے سونے کی قیمت نکالیں')}</a><a class="btn line" href="#rates">{t('See all karats', 'تمام قیراط دیکھیں')}</a></div>
</div>
<div class="card">
<div class="lab">{t('24K gold · per tola', '24 قیراط سونا · فی تولہ')}</div>
<div class="big">Rs {fmt(R[24]["tola"])}</div>
{change_pill()}
<div class="mini">
<div><small>{t('24K · 10 g', '24 قیراط · 10 گرام')}</small><strong>Rs {fmt(R[24]["g10"])}</strong></div>
<div><small>{t('24K · 1 gram', '24 قیراط · 1 گرام')}</small><strong>Rs {fmt(R[24]["g1"])}</strong></div>
<div><small>{t('22K · per tola', '22 قیراط · فی تولہ')}</small><strong>Rs {fmt(R[22]["tola"])}</strong></div>
</div>
</div>
</div>
</div></header>"""


def page_image(name, alt_en, alt_ur):
    return (f'<section style="padding-top:0"><div class="wrap">'
            f'<img src="/img/{name}.png" alt="{e(t(alt_en, alt_ur))}" width="1200" height="630" loading="lazy" '
            f'style="width:100%;height:auto;border-radius:16px;display:block"></div></section>')

def guide_section(title_en, title_ur, paras):
    ps = "".join(f"<p>{e(t(en, ur))}</p>" for en, ur in paras)
    return (f'<section><div class="wrap"><div class="eyebrow">{t("Guide", "رہنمائی")}</div>'
            f'<h2>{e(t(title_en, title_ur))}</h2><div class="prose">{ps}</div></div></section>')


def rates_table(place_en, place_ur):
    rows = []
    for k, tag in KARATS:
        tt = R[k]
        top = ' class="top"' if k == 24 else ""
        tagtxt = t("pure", "خالص") if tag else ""
        small = f" <small>· {tagtxt}</small>" if tag else ""
        buy = tt["tola"] - 1000 * k / 24
        rows.append(f'<tr{top}><th scope="row">{kname(k)}{small}</th><td>Rs {fmt(tt["tola"])}</td><td>Rs {fmt(buy)}</td><td>Rs {fmt(tt["g10"])}</td><td>Rs {fmt(tt["g1"])}</td></tr>')
    h2 = t(f"Gold price in {place_en} by karat", f"{place_ur} میں قیراط کے مطابق سونے کی قیمت")
    sub = t("All prices in Pakistani rupees. Lower karats are worked out pro rata from the 24K benchmark, so jeweller quotes can differ slightly.",
            "تمام قیمتیں پاکستانی روپوں میں ہیں۔ کم قیراط کی قیمتیں 24 قیراط کے ریٹ سے تناسب کے حساب سے نکالی گئی ہیں، اس لیے جیولر کے ریٹ میں معمولی فرق ہو سکتا ہے۔")
    note = t(f"1 tola = 11.664 g. Selling price is what you pay the dealer; buying price is what the dealer pays you for pure gold, about Rs 1,000 per tola less, before any deduction for jewellery. Source: {source_text()}. Indicative only.",
             f"1 تولہ = 11.664 گرام۔ قیمت فروخت وہ ہے جو آپ ڈیلر کو دیں گے، قیمت خرید وہ ہے جو ڈیلر خالص سونے کے بدلے آپ کو دے گا، تقریباً 1,000 روپے فی تولہ کم، زیورات کی کٹوتی کے بغیر۔ ماخذ: {source_text()}۔ صرف رہنمائی کے لیے۔")
    return f"""<section id="rates"><div class="wrap">
<div class="eyebrow">{t("Today's rates", 'آج کے ریٹ')}</div>
<h2>{e(h2)}</h2>
<p class="sub">{e(sub)}</p>
<div class="tablebox"><table>
<thead><tr><th scope="col">{t('Karat', 'قیراط')}</th><th scope="col">{t('Selling price / tola', 'قیمت فروخت فی تولہ')}</th><th scope="col">{t('Buying price / tola', 'قیمت خرید فی تولہ')}</th><th scope="col">{t('Per 10 g', 'فی 10 گرام')}</th><th scope="col">{t('Per gram', 'فی گرام')}</th></tr></thead>
<tbody>
{chr(10).join(rows)}
</tbody></table></div>
<p class="note">{e(note)}</p>
</div></section>"""


def calculator():
    rate_tpl = t("Rs {r} per gram ({k}K)", "Rs {r} فی گرام ({k} قیراط)")
    opts_k = "".join(f'<option value="{k}"{" selected" if k == 22 else ""}>{kname(k)}</option>' for k, _ in KARATS)
    return f"""<section id="calculator" style="padding-top:0"><div class="wrap"><div class="calcbox">
<div class="eyebrow">{t('Free tool', 'مفت ٹول')}</div>
<h2>{t('Gold price calculator', 'سونے کی قیمت کا کیلکولیٹر')}</h2>
<p class="sub">{t("Enter a weight in tola, masha, ratti or grams and pick the karat to see what it is worth at today's benchmark.",
                  'تولہ، ماشہ، رتی یا گرام میں وزن لکھیں اور قیراط چنیں، آج کے ریٹ پر قیمت فوراً سامنے آ جائے گی۔')}</p>
<div class="calcgrid" id="calc" data-tola24="{B}" data-empty="{t('Enter a weight', 'وزن درج کریں')}" data-rate="{e(rate_tpl)}" data-gunit="{t(' g', ' گرام')}">
<div class="form">
<div class="field"><label for="weight">{t('Weight', 'وزن')}</label><input id="weight" type="number" inputmode="decimal" min="0" step="any" value="1"></div>
<div class="row2">
<div class="field"><label for="unit">{t('Unit', 'اکائی')}</label><select id="unit"><option value="tola">{t('Tola', 'تولہ')}</option><option value="masha">{t('Masha', 'ماشہ')}</option><option value="ratti">{t('Ratti', 'رتی')}</option><option value="gram">{t('Gram', 'گرام')}</option></select></div>
<div class="field"><label for="karat">{t('Karat', 'قیراط')}</label><select id="karat">{opts_k}</select></div>
</div>
<p class="note" style="margin:0">{t('1 tola = 11.664 g · 1 masha = 0.972 g · 1 ratti = 0.1215 g', '1 تولہ = 11.664 گرام · 1 ماشہ = 0.972 گرام · 1 رتی = 0.1215 گرام')}</p>
</div>
<div class="result">
<div class="lab">{t('Estimated value', 'اندازاً قیمت')}</div>
<div class="val" id="cv" aria-live="polite">—</div>
<div class="meta"><div>{t('Weight in grams', 'گرام میں وزن')}: <strong id="cg">—</strong></div><div>{t('Rate used', 'استعمال شدہ ریٹ')}: <strong id="cr">—</strong></div></div>
<p>{t('Excludes making charges, wastage and taxes.', 'اس میں میکنگ چارجز، ضیاع (ویسٹیج) اور ٹیکس شامل نہیں۔')}</p>
</div>
</div>
</div></div></section>
<script src="/app.js" defer></script>"""


def city_chips(current=None):
    out = []
    for slug, en, ur, *_ in CITIES:
        cur = ' aria-current="page"' if slug == current else ""
        out.append(f'<a class="chip" href="{url_of(slug)}"{cur}>{t(en, ur)}</a>')
    return "".join(out)


def cities_section():
    return f"""<section id="cities" style="padding-top:0"><div class="wrap">
<div class="eyebrow">{t('By city', 'شہر کے مطابق')}</div>
<h2>{t('Gold rate in your city', 'آپ کے شہر میں سونے کا ریٹ')}</h2>
<p class="sub">{t('The benchmark rate is usually the same across major cities. Jewellers then add making charges and their own margin, so the price at the counter can be higher.',
                  'بینچ مارک ریٹ عموماً بڑے شہروں میں ایک جیسا ہوتا ہے۔ جیولر اس پر میکنگ چارجز اور اپنا منافع لگاتے ہیں، اس لیے دکان پر قیمت زیادہ ہو سکتی ہے۔')}</p>
<div class="chips">{city_chips()}</div>
</div></section>"""


def factors():
    return f"""<section class="tint"><div class="wrap">
<div class="eyebrow">{t('Understand the rate', 'ریٹ کو سمجھیں')}</div>
<h2>{t('What moves gold prices in Pakistan', 'پاکستان میں سونے کی قیمت کیا چیزیں بدلتی ہیں')}</h2>
<div class="cards">
<div><b>01</b><h3>{t('International gold price', 'عالمی قیمت')}</h3><p>{t('Local rates follow the global price per ounce, so a jump or drop abroad usually shows up at home within hours.',
    'مقامی ریٹ عالمی مارکیٹ میں فی اونس قیمت کے ساتھ چلتا ہے، اس لیے وہاں کمی بیشی کا اثر کچھ ہی گھنٹوں میں یہاں نظر آ جاتا ہے۔')}</p></div>
<div><b>02</b><h3>{t('Dollar to rupee rate', 'ڈالر اور روپے کا ریٹ')}</h3><p>{t('Gold is priced in dollars, so a weaker rupee pushes the price per tola up even when the global price stays flat.',
    'سونے کی قیمت ڈالر میں طے ہوتی ہے، اس لیے روپیہ کمزور ہو تو عالمی قیمت وہی رہنے پر بھی فی تولہ قیمت بڑھ جاتی ہے۔')}</p></div>
<div><b>03</b><h3>{t('Two daily rates', 'روزانہ دو ریٹ')}</h3><p>{t("The Sarafa board price changes through the day, while the association's official rate is announced once a day.",
    'سرافہ بورڈ کا ریٹ دن بھر بدلتا رہتا ہے، جبکہ ایسوسی ایشن کا سرکاری ریٹ دن میں ایک بار جاری ہوتا ہے۔')}</p></div>
</div></div></section>"""


def adslot():
    return f'<div style="padding:40px 20px 0"><div class="adslot">{t("Advertisement · responsive banner slot", "اشتہار · بینر کی جگہ")}</div></div>'


def faq(items):
    det = "".join(f'<details><summary><span>{e(q)}</span>{PLUS}</summary><p>{e(a)}</p></details>' for q, a in items)
    return f"""<section id="faq"><div class="faq">
<div class="eyebrow">{t('FAQ', 'سوالات')}</div>
<h2>{t('Questions, answered', 'سوالات کے جوابات')}</h2>
<div class="items">{det}</div>
</div></section>"""


def faq_ld(items):
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]}


def footer():
    links = CFG.get("source_links", [])
    lead = t(" Data from ", " ڈیٹا کا ذریعہ: ")
    attrib = (lead + ", ".join(f'<a href="{e(u)}" rel="noopener" style="color:#E8DFC6">{e(n)}</a>' for n, u in links) + t(".", "۔")) if links else ""
    home = url_of("home")
    legal = t("Rates are indicative benchmarks, not an offer to buy or sell, and not financial advice. Confirm the final price with your jeweller before you buy or sell.",
              "یہ ریٹ صرف رہنمائی کے لیے ہیں، خرید و فروخت کی پیشکش یا مالی مشورہ نہیں۔ خریدنے یا بیچنے سے پہلے حتمی قیمت اپنے جیولر سے تصدیق کر لیں۔")
    src = t(f" Source: {source_text()}.", f" ماخذ: {source_text()}۔")
    social_footer = "".join(
        f'<a href="{e(u)}" rel="noopener" target="_blank">{e(label)}</a>' for label, u in social_links())
    return f"""<footer><div class="wrap">
<div class="top">
<div><div style="display:flex;align-items:center;gap:12px"><span class="coin" style="width:36px;height:36px;font-size:14px">Au</span><b style="font-family:'Space Grotesk',sans-serif;font-size:20px;color:#F3EDDD">{e(NAME)}</b></div>
<p style="margin:16px 0 0;font-size:15px;line-height:1.7;max-width:46ch">{t('Daily gold reference rates for Pakistan, in tola, 10 grams and grams.', 'پاکستان میں سونے کے روزانہ ریفرنس ریٹ، تولہ، 10 گرام اور گرام میں۔')}</p></div>
<div class="links"><a href="{home}#rates">{t('Rates', 'ریٹ')}</a><a href="{home}#calculator">{t('Calculator', 'کیلکولیٹر')}</a><a href="{home}#cities">{t('Cities', 'شہر')}</a><a href="{url_of('silver')}">{t('Silver', 'چاندی')}</a><a href="{url_of('petrol')}">{t('Petrol', 'پیٹرول')}</a><a href="{url_of('currency')}">{t('Currency', 'کرنسی')}</a><a href="{home}#faq">{t('FAQ', 'سوالات')}</a></div>
</div>
<div class="links" style="margin-top:20px"><a href="{url_of('about')}">{t('About', 'ہمارے بارے میں')}</a><a href="{url_of('contact')}">{t('Contact', 'رابطہ')}</a><a href="{url_of('privacy')}">{t('Privacy Policy', 'پرائیویسی پالیسی')}</a><a href="{url_of('disclaimer')}">{t('Disclaimer', 'ڈس کلیمر')}</a>{social_footer}</div>
<p class="legal">{e(legal)}{e(src)}{attrib}</p>
</div></footer>
<script>
(function(){{var el=document.getElementById('ticker-track');if(!el)return;
var TOLA=11.664,OZ=31.1035;
function rs(n){{return 'Rs '+Math.round(n).toLocaleString('en-US')}}
function usd(n){{return '$'+n.toLocaleString('en-US',{{maximumFractionDigits:n<10?4:2}})}}
function load(){{Promise.all([
fetch('https://open.er-api.com/v6/latest/USD').then(function(r){{return r.json()}}),
fetch('https://api.gold-api.com/price/XAU').then(function(r){{return r.json()}}),
fetch('https://api.gold-api.com/price/XAG').then(function(r){{return r.json()}}),
fetch('https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&ids=bitcoin,ethereum,binancecoin,solana,ripple,dogecoin,cardano,tron').then(function(r){{return r.json()}})
]).then(function(a){{var pkr=a[0].rates.PKR;
var items='<b>GOLD 24K</b>'+rs(a[1].price/OZ*TOLA*pkr)+' /tola'
+'<b>SILVER</b>'+rs(a[2].price/OZ*TOLA*pkr)+' /tola'
+'<b>USD</b>'+rs(pkr);
a[3].forEach(function(c){{var ch=c.price_change_percentage_24h||0;
items+='<b>'+c.symbol.toUpperCase()+'</b>'+usd(c.current_price)+' <span class="'+(ch>=0?'up':'down')+'">'+(ch>=0?'+':'')+ch.toFixed(2)+'%</span>'}});
el.innerHTML=items+items;
}}).catch(function(){{}});}}
function start(){{load();setInterval(load,30000);}}
if('requestIdleCallback' in window){{requestIdleCallback(start,{{timeout:3000}})}}else{{setTimeout(start,1500)}}
}})();
</script>
<script type='module' src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{{"token": "11bc40203dd04deda429deef3e9ec238"}}'></script>
</body>
</html>
"""



def history_section():
    hist = CFG.get("history") or []
    rows_data = []
    seen = set()
    for h in hist:
        if h.get("date_iso") and h.get("tola_24k") and h["date_iso"] not in seen:
            seen.add(h["date_iso"]); rows_data.append(h)
    if CFG.get("date_iso") not in seen:
        rows_data.append({"date_iso": CFG["date_iso"], "tola_24k": CFG["tola_24k"]})
    rows_data = sorted(rows_data, key=lambda x: x["date_iso"])[-30:]
    if len(rows_data) < 2:
        return ""
    rows = ""
    prev = None
    for h in reversed(rows_data):
        idx = rows_data.index(h)
        before = rows_data[idx-1]["tola_24k"] if idx > 0 else None
        if before:
            d = h["tola_24k"] - before
            chg = (f"+Rs {fmt(d)}" if d > 0 else (f"-Rs {fmt(-d)}" if d < 0 else "Rs 0"))
        else:
            chg = "—"
        try:
            dt = datetime.strptime(h["date_iso"], "%Y-%m-%d")
            lab = f"{dt.day} {MONTHS_UR[dt.month-1]} {dt.year}" if LANG == "ur" else f"{dt.day} {dt.strftime('%b %Y')}"
        except Exception:
            lab = h["date_iso"]
        rows += f"<tr><td>{e(lab)}</td><td>Rs {fmt(h['tola_24k'])}</td><td>{chg}</td></tr>"
    return f"""<section id="history"><div class="wrap">
<div class="eyebrow">{t('Price history', 'قیمت کا ریکارڈ')}</div>
<h2>{t('Gold rate history in Pakistan (24K per tola)', 'پاکستان میں سونے کے ریٹ کا ریکارڈ (24 قیراط فی تولہ)')}</h2>
<p class="sub">{t('Daily reference rate recorded by Marketnest. The table grows every day.', 'مارکیٹ نیسٹ کا ریکارڈ کردہ روزانہ ریفرنس ریٹ۔ یہ جدول ہر روز بڑھتا ہے۔')}</p>
<div class="tblwrap"><table><thead><tr><th>{t('Date', 'تاریخ')}</th><th>{t('24K per tola', '24 قیراط فی تولہ')}</th><th>{t('Change', 'تبدیلی')}</th></tr></thead><tbody>{rows}</tbody></table></div>
</div></section>"""


def service_detail():
    cards = [
        (t("Gold rates", "سونے کے ریٹ"), t("24K, 22K, 21K, 20K and 18K prices per tola, 10 grams and gram, with buying and selling rates, city pages, a weight calculator and daily history. Useful before buying wedding jewellery, selling old gold, or checking the value of what you already own.", "24، 22، 21، 20 اور 18 قیراط کی قیمتیں فی تولہ، 10 گرام اور گرام، خرید و فروخت کے ریٹ، شہروں کے صفحے، وزن کیلکولیٹر اور روزانہ ریکارڈ کے ساتھ۔ شادی کے زیورات خریدنے، پرانا سونا بیچنے یا اپنی ملکیت کی قیمت جاننے سے پہلے مفید ہے۔"), "#rates", t("See gold rates", "سونے کے ریٹ دیکھیں")),
        (t("Silver rates", "چاندی کے ریٹ"), t("Chandi ka rate per tola, 10 grams, gram and kilogram, estimated from the international silver price. A clear starting point for silver jewellery, utensils, coins and bars before you ask a dealer for the final quote.", "چاندی کا ریٹ فی تولہ، 10 گرام، گرام اور کلوگرام، عالمی چاندی کی قیمت سے اندازاً۔ چاندی کے زیورات، برتن، سکوں اور سلاخوں کے لیے ڈیلر سے حتمی قیمت پوچھنے سے پہلے واضح آغاز ہے۔"), url_of("silver"), t("See silver rate", "چاندی کا ریٹ دیکھیں")),
        (t("Currency rates", "کرنسی کے ریٹ"), t("Dollar, pound, euro, dirham, riyal and other currencies in Pakistani rupees, with a separate page for each currency. Handy for families receiving remittances, travellers, students abroad and anyone comparing a bank or money-changer quote.", "ڈالر، پاؤنڈ، یورو، درہم، ریال اور دیگر کرنسیاں پاکستانی روپوں میں، ہر کرنسی کے الگ صفحے کے ساتھ۔ ترسیلات پانے والے خاندانوں، مسافروں، بیرون ملک طلبہ اور بینک یا منی چینجر کا ریٹ ملانے والوں کے لیے مفید ہے۔"), url_of("currency"), t("See currency rates", "کرنسی ریٹ دیکھیں")),
    ]
    card_html = "".join(f"<div><h3>{e(h)}</h3><p>{e(p)}</p><p><a href='{e(u)}'>{e(a)}</a></p></div>" for h, p, u, a in cards)
    return f"""<section id='services'><div class='wrap'>
<div class='eyebrow'>{t('What Marketnest does', 'مارکیٹ نیسٹ کیا کرتا ہے')}</div>
<h2>{t('Gold, silver and currency rates for Pakistan, explained simply', 'پاکستان کے لیے سونے، چاندی اور کرنسی کے ریٹ، آسان الفاظ میں')}</h2>
<div class='prose'><p>{e(t('Marketnest is a free daily reference for people in Pakistan who want to know the rate before they go to the bazaar. Whether you are in Karachi, Lahore, Islamabad or a smaller town, you can check the price per tola and per gram, compare karats, and work out the value of your own weight in tola, masha, ratti or grams.', 'مارکیٹ نیسٹ پاکستان کے لوگوں کے لیے مفت روزانہ ریفرنس ہے جو بازار جانے سے پہلے ریٹ جاننا چاہتے ہیں۔ آپ کراچی، لاہور، اسلام آباد یا کسی چھوٹے شہر میں ہوں، فی تولہ اور فی گرام قیمت دیکھ سکتے ہیں، قیراط کا موازنہ کر سکتے ہیں اور تولہ، ماشہ، رتی یا گرام میں اپنے وزن کی قیمت نکال سکتے ہیں۔'))}</p>
<p>{e(t('These are reference estimates, not a shop bill. A jeweller adds making charges and wastage, and a bank or money changer adds its own margin, so the final price can differ. Use Marketnest to ask better questions, compare two or three quotes, and avoid accepting the first price without checking.', 'یہ ریفرنس تخمینے ہیں، دکان کا بل نہیں۔ جیولر میکنگ چارجز اور ضیاع لگاتا ہے اور بینک یا منی چینجر اپنا مارجن شامل کرتا ہے، اس لیے حتمی قیمت مختلف ہو سکتی ہے۔ مارکیٹ نیسٹ سے بہتر سوال پوچھیں، دو تین قیمتیں ملائیں اور پہلی قیمت بغیر جانچے قبول نہ کریں۔'))}</p></div>
<div class='cards'>{card_html}</div>
</div></section>"""
def trust_section():
    cards = [
        (t("Sources are named", "ذرائع واضح ہیں"), t("Gold and silver are worked out from international prices and the dollar-rupee rate; currency pages use international exchange data, and petrol prices follow the notified OGRA figures. Source links are shown in the footer.", "سونا اور چاندی عالمی قیمتوں اور ڈالر روپے کے ریٹ سے نکالے جاتے ہیں؛ کرنسی کے صفحے عالمی شرح مبادلہ استعمال کرتے ہیں اور پیٹرول کی قیمتیں اوگرا کی سرکاری قیمتوں کے مطابق ہیں۔ ذرائع کے لنک فوٹر میں دیے گئے ہیں۔")),
        (t("Date and time are shown", "تاریخ اور وقت درج ہے"), t("Every page shows when the rate was updated, and the homepage keeps a daily history table. If a figure looks old, you can see that at a glance instead of guessing.", "ہر صفحے پر اپ ڈیٹ کا وقت درج ہے اور ہوم پیج پر روزانہ ریکارڈ کا جدول بھی ہے۔ اگر کوئی عدد پرانا لگے تو اندازے کے بجائے فوراً معلوم ہو جاتا ہے۔")),
        (t("Honest about limits", "حدود کے بارے میں واضح"), t("Marketnest does not buy or sell gold, silver or currency and does not give financial advice. Rates are estimates for guidance; always confirm purity, weight, making charges and the final price with the shop before you deal.", "مارکیٹ نیسٹ سونا، چاندی یا کرنسی خریدتا بیچتا نہیں اور مالی مشورہ نہیں دیتا۔ ریٹ رہنمائی کے لیے تخمینے ہیں؛ معاملے سے پہلے خالص پن، وزن، میکنگ چارجز اور حتمی قیمت دکان سے ضرور تصدیق کریں۔")),
    ]
    card_html = "".join(f"<div><h3>{e(h)}</h3><p>{e(p)}</p></div>" for h, p in cards)
    return f"""<section id='why-marketnest' class='tint'><div class='wrap'>
<div class='eyebrow'>{t('Why people can check us', 'آپ ہماری جانچ کیسے کر سکتے ہیں')}</div>
<h2>{t('Built to be checked, not just believed', 'صرف ماننے کے لیے نہیں، جانچنے کے لیے بنایا گیا')}</h2>
<p class='sub'>{e(t('No account is needed and the rates are free to read in English and Urdu. Read how the site works, or write to us if you spot a wrong figure.', 'اکاؤنٹ کی ضرورت نہیں اور ریٹ انگریزی اور اردو میں مفت پڑھے جا سکتے ہیں۔ سائٹ کے طریقہ کار کے بارے میں پڑھیں، یا غلط عدد نظر آئے تو ہمیں لکھیں۔'))}</p>
<div class='cards'>{card_html}</div>
<div class='chips'><a class='chip' href='{url_of('about')}'>{t('About Marketnest', 'مارکیٹ نیسٹ کے بارے میں')}</a><a class='chip' href='{url_of('disclaimer')}'>{t('Disclaimer', 'ڈس کلیمر')}</a><a class='chip' href='{url_of('contact')}'>{t('Contact us', 'رابطہ کریں')}</a></div>
</div></section>"""
def video_section():
    yt = dict(social_links()).get('YouTube', 'https://www.youtube.com/@marketnestpk')
    return f"""<section id='videos'><div class='wrap'>
<div class='eyebrow'>{t('Watch', 'دیکھیں')}</div>
<h2>{t('Marketnest on YouTube', 'یوٹیوب پر مارکیٹ نیسٹ')}</h2>
<p class='sub'>{e(t('Short daily rate updates and simple explainers on gold, silver and currency are shared on the Marketnest YouTube channel. New videos will be linked here as they are published; until then, follow the channel so you do not miss an update.', 'سونے، چاندی اور کرنسی پر مختصر روزانہ اپ ڈیٹ اور آسان وضاحتیں مارکیٹ نیسٹ کے یوٹیوب چینل پر شیئر ہوتی ہیں۔ نئی ویڈیوز شائع ہونے پر یہاں لنک کی جائیں گی؛ تب تک چینل فالو کریں تاکہ کوئی اپ ڈیٹ نہ چھوٹے۔'))}</p>
<div class='btns'><a class='btn gold' href='{e(yt)}' rel='noopener' target='_blank'>{t('Watch on YouTube', 'یوٹیوب پر دیکھیں')}</a></div>
</div></section>"""
# ---------- pages ----------
def home():
    t24, t22, g10 = money(R[24]["tola"]), money(R[22]["tola"]), money(R[24]["g10"])
    dl = date_label()
    faqs = [
        (t("What is the gold rate in Pakistan today?", "آج پاکستان میں سونے کا ریٹ کیا ہے؟"),
         t(f"On {dl} the reference rate for 24K gold is {t24} per tola and {g10} per 10 grams. 22K gold is {t22} per tola.",
           f"{dl} کو 24 قیراط سونے کا ریفرنس ریٹ {t24} فی تولہ اور {g10} فی 10 گرام ہے۔ 22 قیراط سونا {t22} فی تولہ ہے۔")),
        (t("How many grams are in one tola?", "ایک تولے میں کتنے گرام ہوتے ہیں؟"),
         t("One tola is 11.664 grams. It divides into 12 masha, and each masha into 8 ratti.",
           "ایک تولہ 11.664 گرام کا ہوتا ہے۔ ایک تولے میں 12 ماشے اور ایک ماشے میں 8 رتی ہوتی ہیں۔")),
        (t("What is the difference between 24K and 22K gold?", "24 قیراط اور 22 قیراط سونے میں کیا فرق ہے؟"),
         t("24K is pure gold and is soft, so it is mostly used for bars and coins. 22K is about 91.7% gold mixed with other metals, which makes it hard enough for jewellery.",
           "24 قیراط خالص سونا ہے اور نرم ہوتا ہے، اس لیے زیادہ تر بسکٹ اور سکوں میں استعمال ہوتا ہے۔ 22 قیراط میں تقریباً 91.7 فیصد سونا ہوتا ہے اور باقی دوسری دھاتیں، جس سے زیور بنانے کے لیے مناسب سختی آ جاتی ہے۔")),
        (t("Why does my jeweller quote a higher price?", "میرا جیولر زیادہ قیمت کیوں بتاتا ہے؟"),
         t("The benchmark covers the metal only. Shops add making charges, wastage and their margin, and these vary from one jeweller to another. Ask for an itemised bill.",
           "بینچ مارک ریٹ صرف سونے کا ہوتا ہے۔ دکاندار اس پر میکنگ چارجز، ضیاع (ویسٹیج) اور اپنا منافع لگاتے ہیں، جو ہر جیولر کے ہاں مختلف ہوتے ہیں۔ تفصیلی بل ضرور مانگیں۔")),
        (t("Where can I check silver and currency rates?", "چاندی اور کرنسی کے ریٹ کہاں دیکھ سکتا ہوں؟"),
         t("Marketnest also publishes the silver rate per tola, 10 grams and gram, and currency rates such as the dollar, pound, euro, dirham and riyal in Pakistani rupees. Use the Silver and Currency links at the top of this page.", "مارکیٹ نیسٹ چاندی کا ریٹ فی تولہ، 10 گرام اور گرام بھی شائع کرتا ہے، اور ڈالر، پاؤنڈ، یورو، درہم اور ریال جیسی کرنسیوں کے ریٹ پاکستانی روپوں میں بھی۔ اس صفحے کے اوپر چاندی اور کرنسی کے لنک استعمال کریں۔")),
        (t("Is the rate on this page the final shop price?", "کیا اس صفحے کا ریٹ دکان کی حتمی قیمت ہے؟"),
         t("No. It is a reference estimate for the metal or currency itself. Jewellers add making charges and wastage, and banks and money changers add their margin, so always confirm the final price before you buy or sell.", "نہیں۔ یہ دھات یا کرنسی کا ریفرنس تخمینہ ہے۔ جیولر میکنگ چارجز اور ضیاع لگاتے ہیں اور بینک و منی چینجر اپنا مارجن شامل کرتے ہیں، اس لیے خرید و فروخت سے پہلے حتمی قیمت ضرور تصدیق کریں۔")),
        (t("How often is this page updated?", "یہ صفحہ کتنی بار اپ ڈیٹ ہوتا ہے؟"),
         t("Rates are refreshed automatically several times a day. The date and time at the top of the page always show the last update.",
           "ریٹ دن میں کئی بار خودکار طور پر اپ ڈیٹ ہوتا ہے۔ صفحے کے اوپر لکھی تاریخ اور وقت آخری اپ ڈیٹ بتاتے ہیں۔")),
    ]
    p24, p22 = f"Rs {fmt(R[24]['tola'])}", f"Rs {fmt(R[22]['tola'])}"
    title = t(f"Gold Rate in Pakistan Today ({dl}) – 24K & 22K per Tola | {NAME}",
              f"آج سونے کا ریٹ پاکستان میں ({dl}) – 24 اور 22 قیراط فی تولہ | {NAME}")
    desc = t(f"Gold rate in Pakistan today: 24K {p24} per tola, 22K {p22} per tola. Prices per 10 gram and gram, city rates and a free gold calculator.",
             f"سونے کا ریٹ آج پاکستان میں: 24 قیراط {p24} فی تولہ، 22 قیراط {p22} فی تولہ۔ فی 10 گرام اور فی گرام قیمتیں، شہروں کے ریٹ اور مفت کیلکولیٹر۔ Sone ka rate today in Pakistan.")
    return (head(title, desc, "home", faq_ld(faqs))
            + hero("home", t("Gold Rate in Pakistan Today", "پاکستان میں آج سونے کا ریٹ"), "آج کا سونے کا ریٹ — فی تولہ" if LANG == "en" else "",
                   t("Daily reference prices for 24K, 22K, 21K, 20K and 18K gold per tola, 10 grams and gram, plus a free calculator for your own weight.",
                     "24، 22، 21، 20 اور 18 قیراط سونے کی فی تولہ، فی 10 گرام اور فی گرام روزانہ قیمتیں، اور اپنے وزن کا حساب لگانے کے لیے مفت کیلکولیٹر۔"))
            + "<main>" + rates_table("Pakistan", "پاکستان") + page_image("gold", "Gold rate in Pakistan today per tola 24K and 22K", "پاکستان میں آج سونے کا ریٹ فی تولہ 24 اور 22 قیراط") + calculator() + cities_section() + more_rates_section() + history_section() + service_detail() + trust_section() + factors() + video_section() + adslot() + faq(faqs) + "</main>" + footer())


def city_page(slug, en, ur, note_en, note_ur):
    name = t(en, ur)
    dl = date_label()
    t24, t22, g10 = money(R[24]["tola"]), money(R[22]["tola"]), money(R[24]["g10"])
    faqs = [
        (t(f"What is the gold rate in {en} today?", f"{ur} میں آج سونے کا ریٹ کیا ہے؟"),
         t(f"On {dl} the reference rate for 24K gold in {en} is {t24} per tola and {g10} per 10 grams. 22K gold is {t22} per tola.",
           f"{dl} کو {ur} میں 24 قیراط سونے کا ریفرنس ریٹ {t24} فی تولہ اور {g10} فی 10 گرام ہے۔ 22 قیراط {t22} فی تولہ ہے۔")),
        (t(f"How much is 1 tola of 22K gold in {en}?", f"{ur} میں 22 قیراط کا ایک تولہ کتنے کا ہے؟"),
         t(f"At today's reference rate, 1 tola of 22K gold is about {t22}, before making charges and wastage.",
           f"آج کے ریفرنس ریٹ پر 22 قیراط سونے کا ایک تولہ تقریباً {t22} کا ہے، جس میں میکنگ چارجز اور ضیاع شامل نہیں۔")),
        (t(f"Is the gold rate in {en} different from other cities?", f"کیا {ur} میں سونے کا ریٹ دوسرے شہروں سے مختلف ہے؟"),
         t(f"The benchmark is usually the same across major cities. The price you pay in {en} can still differ from shop to shop because jewellers add making charges and their own margin.",
           f"بینچ مارک ریٹ عموماً بڑے شہروں میں ایک جیسا ہوتا ہے۔ البتہ {ur} میں دکان کے حساب سے قیمت مختلف ہو سکتی ہے کیونکہ جیولر میکنگ چارجز اور اپنا منافع لگاتے ہیں۔")),
        (t("How many grams are in one tola?", "ایک تولے میں کتنے گرام ہوتے ہیں؟"),
         t("One tola is 11.664 grams. It divides into 12 masha, and each masha into 8 ratti.",
           "ایک تولہ 11.664 گرام کا ہوتا ہے۔ ایک تولے میں 12 ماشے اور ایک ماشے میں 8 رتی ہوتی ہیں۔")),
    ]
    p24, p22 = f"Rs {fmt(R[24]['tola'])}", f"Rs {fmt(R[22]['tola'])}"
    title = t(f"Gold Rate in {en} Today ({dl}) – 24K & 22K per Tola | {NAME}",
              f"{ur} میں سونے کا ریٹ آج ({dl}) – 24 اور 22 قیراط فی تولہ | {NAME}")
    desc = t(f"Gold rate in {en} today: 24K {p24} per tola, 22K {p22} per tola. Prices per 10 gram and gram, plus a free gold calculator.",
             f"{ur} میں آج سونے کا ریٹ: 24 قیراط {p24} فی تولہ، 22 قیراط {p22} فی تولہ۔ فی 10 گرام اور فی گرام قیمتیں اور مفت کیلکولیٹر۔ Sone ka rate in {en} today.")
    home = url_of("home")
    crumbs = (f'<div class="crumbs"><a href="{home}">Home</a> › <a href="{home}#cities">Cities</a> › {e(en)}</div>' if LANG == "en"
              else f'<div class="crumbs"><a href="{home}">ہوم</a> › <a href="{home}#cities">شہر</a> › {e(ur)}</div>')
    note = note_ur if LANG == "ur" else note_en
    local = f"<p>{e(note)}</p>" if note else ""
    about = f"""<section style="padding-top:0"><div class="wrap">
<div class="eyebrow">{t(f'Buying gold in {en}', f'{ur} میں سونا خریدنا')}</div>
<h2>{t(f'About the gold rate in {en}', f'{ur} میں سونے کے ریٹ کے بارے میں')}</h2>
<div class="prose">
<p>{e(t(f"The rate on this page is the national reference rate for {dl}. It is the starting point for gold prices in {en}: your jeweller's quote adds making charges, wastage and margin on top.",
        f"اس صفحے پر دیا گیا ریٹ {dl} کا قومی ریفرنس ریٹ ہے۔ {ur} میں سونے کی قیمتوں کا یہی نقطہ آغاز ہے: آپ کے جیولر کی قیمت میں میکنگ چارجز، ضیاع اور منافع اوپر سے شامل ہوتا ہے۔"))}</p>
{local}
<ul>
<li>{t('Ask for an itemised bill that shows the metal rate, weight, making charges and wastage separately.', 'ایسا تفصیلی بل مانگیں جس میں سونے کا ریٹ، وزن، میکنگ چارجز اور ضیاع الگ الگ لکھے ہوں۔')}</li>
<li>{t('Compare quotes from two or three shops before you buy.', 'خریدنے سے پہلے دو تین دکانوں سے قیمت کا موازنہ کر لیں۔')}</li>
<li>{t('Check the karat of the piece and keep the receipt for resale.', 'زیور کا قیراط چیک کریں اور دوبارہ بیچنے کے لیے رسید سنبھال کر رکھیں۔')}</li>
</ul>
</div></div></section>"""
    other = f"""<section id="cities" style="padding-top:0"><div class="wrap">
<div class="eyebrow">{t('Other cities', 'دوسرے شہر')}</div>
<h2>{t('Gold rate in other cities', 'دوسرے شہروں میں سونے کا ریٹ')}</h2>
<div class="chips">{city_chips(slug)}</div>
</div></section>"""
    return (head(title, desc, slug, faq_ld(faqs))
            + hero(slug, t(f"Gold Rate in {en} Today", f"{ur} میں آج سونے کا ریٹ"),
                   f"{ur} میں آج سونے کا ریٹ" if LANG == "en" else "",
                   t(f"Today's 24K, 22K, 21K, 20K and 18K gold prices for {en}, per tola, 10 grams and gram, with a free calculator.",
                     f"{ur} کے لیے 24، 22، 21، 20 اور 18 قیراط سونے کی آج کی قیمتیں، فی تولہ، 10 گرام اور گرام، مفت کیلکولیٹر کے ساتھ۔"),
                   crumbs)
            + "<main>" + rates_table(en, ur) + calculator() + about + adslot() + faq(faqs) + other + "</main>" + footer())



# ---------- extended pages ----------
def hero_simple(key, h1, lead, card_lab, card_big, card_sub, crumbs_html=""):
    return f"""<header class="hero dk"><div class="wrap">
{nav(key)}
{crumbs_html}
<div class="herogrid">
<div class="col">
<div class="pill"><i></i>{e(t('Updated', 'اپ ڈیٹ'))} · {e(date_label())}</div>
<h1>{e(h1)}</h1>
<p class="lead">{e(lead)}</p>
<div class="btns"><a class="btn gold" href="{url_of('home')}">{t('Gold rate in Pakistan', 'پاکستان میں سونے کا ریٹ')}</a><a class="btn line" href="{url_of('currency')}">{t('Currency rates', 'کرنسی ریٹ')}</a></div>
</div>
<div class="card">
<div class="lab">{e(card_lab)}</div>
<div class="big">{e(card_big)}</div>
<div class="mini"><div><small>{e(card_sub)}</small></div></div>
</div>
</div>
</div></header>"""


def crumbs(items):
    parts = " › ".join(f'<a href="{u}">{e(n)}</a>' if u else e(n) for n, u in items)
    return f'<div class="crumbs">{parts}</div>'


def country_chips(current=None):
    out = []
    for slug, en, ur, *_ in COUNTRIES:
        cur = ' aria-current="page"' if slug == current else ""
        out.append(f'<a class="chip" href="{url_of("country:" + slug)}"{cur}>{t(en, ur)}</a>')
    return "".join(out)


def more_rates_section():
    cards = [
        ("silver", t("Silver rate in Pakistan", "پاکستان میں چاندی کا ریٹ"),
         t("Chandi ka rate per tola, 10 grams and gram, updated daily.", "چاندی کا ریٹ فی تولہ، 10 گرام اور گرام، روزانہ اپ ڈیٹ۔")),
        ("petrol", t("Petrol price in Pakistan", "پاکستان میں پیٹرول کی قیمت"),
         t("Latest notified petrol and diesel price per litre.", "پیٹرول اور ڈیزل کی تازہ ترین سرکاری قیمت فی لیٹر۔")),
        ("currency", t("Currency rates in Pakistan", "پاکستان میں کرنسی ریٹ"),
         t("Dollar, pound, euro, dirham, riyal and more in Pakistani rupees.", "ڈالر، پاؤنڈ، یورو، درہم، ریال اور دیگر کرنسیاں پاکستانی روپوں میں۔")),
    ]
    card_html = "".join(
        f'<div><b>{i+1:02d}</b><h3><a href="{url_of(k)}" style="color:inherit;text-decoration:none">{e(h)}</a></h3><p>{e(p)}</p></div>'
        for i, (k, h, p) in enumerate(cards))
    return f"""<section id="more" style="padding-top:0"><div class="wrap">
<div class="eyebrow">{t('More rates', 'مزید ریٹ')}</div>
<h2>{t('Silver, petrol and currency rates', 'چاندی، پیٹرول اور کرنسی کے ریٹ')}</h2>
<div class="cards">{card_html}</div>
<h2 style="margin-top:48px">{t('Gold rate by country', 'ملک کے مطابق سونے کا ریٹ')}</h2>
<p class="sub">{t('Gold prices in the USA, UK, India, UAE, Saudi Arabia and more, in local currency.',
                  'امریکہ، برطانیہ، انڈیا، امارات، سعودی عرب اور دیگر ممالک میں سونے کی قیمتیں مقامی کرنسی میں۔')}</p>
<div class="chips">{country_chips()}</div>
</div></section>"""


def fmt2(n):
    return f"{n:,.2f}"


def country_page(c):
    slug, en, ur, _urs, code, sym, note_en, note_ur = c
    name = t(en, ur)
    dl = date_label()
    g = gold_local(code) or 0
    rows = []
    for k, _tag in KARATS:
        f = k / 24
        rows.append(f'<tr{" class=top" if k == 24 else ""}><th scope="row">{kname(k)}</th>'
                    f'<td>{sym}{fmt2(g * TOLA_G * f)}</td><td>{sym}{fmt2(g * 10 * f)}</td>'
                    f'<td>{sym}{fmt2(g * f)}</td><td>{sym}{fmt2(g * OZ_G * f)}</td></tr>')
    faqs = [
        (t(f"What is the gold rate in {en} today?", f"{ur} میں آج سونے کا ریٹ کیا ہے؟"),
         t(f"On {dl} 24K gold in {en} is about {sym}{fmt2(g)} per gram, {sym}{fmt2(g*10)} per 10 grams and {sym}{fmt2(g*OZ_G)} per troy ounce, based on the international spot price.",
           f"{dl} کو {ur} میں 24 قیراط سونا تقریباً {sym}{fmt2(g)} فی گرام، {sym}{fmt2(g*10)} فی 10 گرام اور {sym}{fmt2(g*OZ_G)} فی ٹرائے اونس ہے، عالمی اسپاٹ قیمت کی بنیاد پر۔")),
        (t(f"How much is 1 tola of gold in {en}?", f"{ur} میں ایک تولہ سونا کتنے کا ہے؟"),
         t(f"One tola (11.664 g) of 24K gold is about {sym}{fmt2(g*TOLA_G)} in {en} today, before any dealer premium or making charges.",
           f"آج {ur} میں 24 قیراط سونے کا ایک تولہ (11.664 گرام) تقریباً {sym}{fmt2(g*TOLA_G)} کا ہے، ڈیلر پریمیم یا میکنگ چارجز کے بغیر۔")),
        (t("Why can shop prices differ from this rate?", "دکان کی قیمت اس ریٹ سے مختلف کیوں ہو سکتی ہے؟"),
         t("This page converts the international spot price into local currency. Jewellers add making charges, wastage, taxes where they apply, and their own margin.",
           "یہ صفحہ عالمی اسپاٹ قیمت کو مقامی کرنسی میں بدلتا ہے۔ جیولر اس پر میکنگ چارجز، ضیاع، جہاں لاگو ہو ٹیکس، اور اپنا منافع لگاتے ہیں۔")),
    ]
    title = t(f"Gold Rate in {en} Today ({dl}) – Per Gram & Tola | {NAME}",
              f"{ur} میں سونے کا ریٹ آج ({dl}) – فی گرام اور تولہ | {NAME}")
    desc = t(f"Gold rate in {en} today: 24K {sym}{fmt2(g)} per gram, {sym}{fmt2(g*TOLA_G)} per tola. 22K, 21K, 20K and 18K prices in {code}.",
             f"{ur} میں آج سونے کا ریٹ: 24 قیراط {sym}{fmt2(g)} فی گرام، {sym}{fmt2(g*TOLA_G)} فی تولہ۔ 22، 21، 20 اور 18 قیراط کی قیمتیں۔")
    key = "country:" + slug
    body = f"""<main>
<section id="rates"><div class="wrap">
<div class="eyebrow">{t("Today's rates", 'آج کے ریٹ')}</div>
<h2>{e(t(f'Gold price in {en} by karat', f'{ur} میں قیراط کے مطابق سونے کی قیمت'))}</h2>
<p class="sub">{e(t(f'All prices in {code}, converted from the international spot price. Dealer premiums, making charges and taxes are not included.',
                     f'تمام قیمتیں {code} میں ہیں، عالمی اسپاٹ قیمت سے تبدیل شدہ۔ ڈیلر پریمیم، میکنگ چارجز اور ٹیکس شامل نہیں۔'))}</p>
<div class="tablebox"><table>
<thead><tr><th scope="col">{t('Karat', 'قیراط')}</th><th scope="col">{t('Per tola', 'فی تولہ')}</th><th scope="col">{t('Per 10 g', 'فی 10 گرام')}</th><th scope="col">{t('Per gram', 'فی گرام')}</th><th scope="col">{t('Per ounce', 'فی اونس')}</th></tr></thead>
<tbody>{chr(10).join(rows)}</tbody></table></div>
<p class="note">{e(t(note_en, note_ur))}</p>
</div></section>
{adslot()}
{faq(faqs)}
<section id="countries" style="padding-top:0"><div class="wrap">
<div class="eyebrow">{t('Other countries', 'دوسرے ممالک')}</div>
<h2>{t('Gold rate in other countries', 'دوسرے ممالک میں سونے کا ریٹ')}</h2>
<div class="chips">{country_chips(slug)}</div>
</div></section>
</main>"""
    return (head(title, desc, key, faq_ld(faqs))
            + hero_simple(key, t(f"Gold Rate in {en} Today", f"{ur} میں آج سونے کا ریٹ"),
                          t(f"Today's 24K, 22K, 21K, 20K and 18K gold prices for {en} in {code}, per gram, 10 grams, tola and ounce.",
                            f"{ur} کے لیے 24، 22، 21، 20 اور 18 قیراط سونے کی آج کی قیمتیں {code} میں، فی گرام، 10 گرام، تولہ اور اونس۔"),
                          t(f"24K gold · per gram ({code})", f"24 قیراط سونا · فی گرام ({code})"),
                          f"{sym}{fmt2(g)}",
                          t(f"Per tola {sym}{fmt2(g*TOLA_G)} · Per ounce {sym}{fmt2(g*OZ_G)}",
                            f"فی تولہ {sym}{fmt2(g*TOLA_G)} · فی اونس {sym}{fmt2(g*OZ_G)}"),
                          crumbs([(t("Home", "ہوم"), url_of("home")), (name, None)]))
            + body + footer())


def silver_page():
    dl = date_label()
    pkr = FX.get("PKR")
    per_g = (SILVER_OZ / OZ_G * pkr) if (SILVER_OZ and pkr) else 0
    tola, g10 = per_g * TOLA_G, per_g * 10
    faqs = [
        (t("What is the silver rate in Pakistan today?", "آج پاکستان میں چاندی کا ریٹ کیا ہے؟"),
         t(f"On {dl} the estimated silver rate is {money(tola)} per tola, {money(g10)} per 10 grams and {money(per_g)} per gram, based on the international silver price.",
           f"{dl} کو چاندی کا اندازاً ریٹ {money(tola)} فی تولہ، {money(g10)} فی 10 گرام اور {money(per_g)} فی گرام ہے، عالمی چاندی کی قیمت کی بنیاد پر۔")),
        (t("How much is 1 tola of silver?", "ایک تولہ چاندی کتنے کی ہے؟"),
         t(f"One tola (11.664 g) of silver is about {money(tola)} today before making charges.",
           f"آج ایک تولہ (11.664 گرام) چاندی تقریباً {money(tola)} کی ہے، میکنگ چارجز کے بغیر۔")),
        (t("Is silver a good investment in Pakistan?", "کیا پاکستان میں چاندی اچھی سرمایہ کاری ہے؟"),
         t("Silver is far cheaper per tola than gold and its price moves more sharply, both up and down. This page only reports the rate; it is not investment advice.",
           "چاندی فی تولہ سونے سے کہیں سستی ہے اور اس کی قیمت زیادہ تیزی سے اوپر نیچے ہوتی ہے۔ یہ صفحہ صرف ریٹ بتاتا ہے، سرمایہ کاری کا مشورہ نہیں۔")),
    ]
    title = t(f"Silver Rate in Pakistan Today ({dl}) – Per Tola & Gram | {NAME}",
              f"پاکستان میں چاندی کا ریٹ آج ({dl}) – فی تولہ اور گرام | {NAME}")
    desc = t(f"Silver rate in Pakistan today: Rs {fmt(tola)} per tola, Rs {fmt(g10)} per 10 grams, Rs {fmt(per_g)} per gram. Chandi ka rate updated daily.",
             f"پاکستان میں آج چاندی کا ریٹ: Rs {fmt(tola)} فی تولہ، Rs {fmt(g10)} فی 10 گرام، Rs {fmt(per_g)} فی گرام۔")
    rows = "".join(
        f'<tr{" class=top" if i == 0 else ""}><th scope="row">{e(lab)}</th><td>Rs {fmt(v)}</td><td>Rs {fmt(v - 100 * g / TOLA_G)}</td></tr>'
        for i, (lab, v, g) in enumerate([
            (t("Per tola (11.664 g)", "فی تولہ (11.664 گرام)"), tola, TOLA_G),
            (t("Per 10 grams", "فی 10 گرام"), g10, 10),
            (t("Per gram", "فی گرام"), per_g, 1),
            (t("Per kilogram", "فی کلوگرام"), per_g * 1000, 1000),
        ]))
    body = f"""<main>
<section id="rates"><div class="wrap">
<div class="eyebrow">{t("Today's rate", 'آج کا ریٹ')}</div>
<h2>{t('Silver price in Pakistan', 'پاکستان میں چاندی کی قیمت')}</h2>
<p class="sub">{e(t('Estimated from the international silver price and the dollar-rupee rate, so jeweller quotes can differ. Making charges are not included.',
                     'عالمی چاندی کی قیمت اور ڈالر روپے کے ریٹ سے اندازاً حساب، اس لیے جیولر کے ریٹ میں فرق ہو سکتا ہے۔ میکنگ چارجز شامل نہیں۔'))}</p>
<div class="tablebox"><table>
<thead><tr><th scope="col">{t('Unit', 'اکائی')}</th><th scope="col">{t('Selling price', 'قیمت فروخت')}</th><th scope="col">{t('Buying price', 'قیمت خرید')}</th></tr></thead>
<tbody>{rows}</tbody></table></div>
<p class="note">{e(t(f"International silver: ${SILVER_OZ:,.2f} per troy ounce. Indicative only.", f"عالمی چاندی: ${SILVER_OZ:,.2f} فی ٹرائے اونس۔ صرف رہنمائی کے لیے۔")) if SILVER_OZ else ""}</p>
</div></section>
{page_image("silver", "Silver rate in Pakistan today per tola", "پاکستان میں آج چاندی کا ریٹ فی تولہ")}
{guide_section("Buying and selling silver in Pakistan", "پاکستان میں چاندی کی خرید و فروخت", [
    ("Silver is quoted per tola in the sarafa bazaar, just like gold. The selling price is what you pay the dealer; the buying price, about Rs 100 per tola lower, is what the dealer pays you back for pure silver. Jewellery and utensils also carry making charges, which you do not get back when you sell.",
     "صرافہ بازار میں چاندی بھی سونے کی طرح فی تولہ بکتی ہے۔ قیمت فروخت وہ ہے جو آپ ڈیلر کو دیتے ہیں، قیمت خرید تقریباً 100 روپے فی تولہ کم وہ ہے جو ڈیلر خالص چاندی کے بدلے آپ کو واپس دیتا ہے۔ زیورات اور برتنوں پر بنوائی بھی لگتی ہے جو بیچتے وقت واپس نہیں ملتی۔"),
    ("Before you buy, decide whether you want silver to wear, to gift, or to hold as savings. Jewellery carries making charges that you may not recover on resale, while plain bars and coins stay closer to the metal rate. Ask for the weight, purity and buying-back price in writing on the bill.", "خریدنے سے پہلے طے کریں کہ چاندی پہننے، تحفے یا بچت کے لیے چاہیے۔ زیورات پر میکنگ چارجز لگتے ہیں جو دوبارہ بیچنے پر شاید واپس نہ ملیں، جبکہ سادہ سلاخیں اور سکے دھات کے ریٹ کے قریب رہتے ہیں۔ وزن، خالص پن اور واپس خریدنے کی قیمت بل پر لکھوا لیں۔"),
        ("For investment, pure silver bars and coins keep the gap between buying and selling smallest. Always check the weight on a digital scale, ask the purity, and take a written receipt showing weight, rate and making charges before you pay.",
     "سرمایہ کاری کے لیے خالص چاندی کی سلاخیں اور سکے بہتر ہیں کیونکہ خرید و فروخت کا فرق کم رہتا ہے۔ وزن ڈیجیٹل ترازو پر دیکھیں، خالص پن پوچھیں اور ادائیگی سے پہلے وزن، ریٹ اور بنوائی لکھی ہوئی رسید ضرور لیں۔"),
])}
{adslot()}
{faq(faqs)}
</main>"""
    return (head(title, desc, "silver", faq_ld(faqs))
            + hero_simple("silver", t("Silver Rate in Pakistan Today", "پاکستان میں آج چاندی کا ریٹ"),
                          t("Daily chandi ka rate per tola, 10 grams, gram and kilogram, estimated from the international silver price.",
                            "چاندی کا روزانہ ریٹ فی تولہ، 10 گرام، گرام اور کلوگرام، عالمی قیمت سے اندازاً۔"),
                          t("Silver · per tola", "چاندی · فی تولہ"), f"Rs {fmt(tola)}",
                          t(f"Per 10 g Rs {fmt(g10)} · Per gram Rs {fmt(per_g)}", f"فی 10 گرام Rs {fmt(g10)} · فی گرام Rs {fmt(per_g)}"),
                          crumbs([(t("Home", "ہوم"), url_of("home")), (t("Silver", "چاندی"), None)]))
            + body + footer())


def petrol_page():
    petrol = PETROL.get("petrol")
    diesel = PETROL.get("diesel")
    eff = PETROL.get("effective_label", date_label())
    faqs = [
        (t("What is the petrol price in Pakistan today?", "آج پاکستان میں پیٹرول کی قیمت کیا ہے؟"),
         t(f"The latest notified petrol price is Rs {petrol:,.2f} per litre, effective {eff}.",
           f"پیٹرول کی تازہ ترین سرکاری قیمت Rs {petrol:,.2f} فی لیٹر ہے، {eff} سے نافذ۔")),
        (t("What is the diesel price in Pakistan?", "پاکستان میں ڈیزل کی قیمت کیا ہے؟"),
         t(f"High-speed diesel is Rs {diesel:,.2f} per litre, effective {eff}.",
           f"ہائی اسپیڈ ڈیزل Rs {diesel:,.2f} فی لیٹر ہے، {eff} سے نافذ۔")),
        (t("Is the petrol price the same in every city?", "کیا ہر شہر میں پیٹرول کی قیمت ایک جیسی ہے؟"),
         t("Petrol and diesel carry one national notified ceiling price, so the rate is the same in Karachi, Lahore, Islamabad and other cities, apart from any local freight adjustment.",
           "پیٹرول اور ڈیزل کی ایک قومی سرکاری زیادہ سے زیادہ قیمت ہوتی ہے، اس لیے کراچی، لاہور، اسلام آباد اور دیگر شہروں میں ریٹ ایک جیسا ہے، مقامی کرایہ ایڈجسٹمنٹ کے سوا۔")),
        (t("How often do petrol prices change?", "پیٹرول کی قیمتیں کتنی بار بدلتی ہیں؟"),
         t("Prices are revised by the government on OGRA's recommendation, usually every fortnight, though they can change more often when international oil prices move sharply.",
           "قیمتیں حکومت اوگرا کی سفارش پر بدلتی ہے، عموماً ہر پندرہ دن بعد، البتہ عالمی تیل کی قیمت میں بڑی تبدیلی پر اس سے جلد بھی بدل سکتی ہیں۔")),
    ]
    title = t(f"Petrol Price in Pakistan Today – Rs {petrol:,.0f} per Litre | {NAME}",
              f"پاکستان میں پیٹرول کی قیمت آج – Rs {petrol:,.0f} فی لیٹر | {NAME}")
    desc = t(f"Petrol price in Pakistan today is Rs {petrol:,.2f} per litre and diesel Rs {diesel:,.2f} per litre, effective {eff}.",
             f"پاکستان میں آج پیٹرول Rs {petrol:,.2f} فی لیٹر اور ڈیزل Rs {diesel:,.2f} فی لیٹر ہے، {eff} سے نافذ۔")
    rows = "".join(
        f'<tr{" class=top" if i == 0 else ""}><th scope="row">{e(lab)}</th><td>Rs {v:,.2f}</td></tr>'
        for i, (lab, v) in enumerate([
            (t("Petrol (motor spirit)", "پیٹرول"), petrol),
            (t("High-speed diesel", "ہائی اسپیڈ ڈیزل"), diesel),
        ]))
    body = f"""<main>
<section id="rates"><div class="wrap">
<div class="eyebrow">{t("Latest notified prices", 'تازہ ترین سرکاری قیمتیں')}</div>
<h2>{t('Fuel prices in Pakistan', 'پاکستان میں ایندھن کی قیمتیں')}</h2>
<p class="sub">{e(t(f"These are the latest government-notified prices, effective {eff}. They stay in force until the next revision is announced.",
                     f"یہ حکومت کی تازہ ترین سرکاری قیمتیں ہیں، {eff} سے نافذ۔ اگلی تبدیلی کے اعلان تک یہی لاگو رہیں گی۔"))}</p>
<div class="tablebox"><table>
<thead><tr><th scope="col">{t('Fuel', 'ایندھن')}</th><th scope="col">{t('Price per litre', 'قیمت فی لیٹر')}</th></tr></thead>
<tbody>{rows}</tbody></table></div>
<p class="note">{e(t(f"Effective: {eff}. Source: {PETROL.get('source', 'OGRA notification')}.", f"نافذ: {eff}۔ ماخذ: {PETROL.get('source_ur', PETROL.get('source', 'اوگرا نوٹیفکیشن'))}۔"))}</p>
</div></section>
{page_image("petrol", "Petrol price in Pakistan today per litre", "پاکستان میں آج پیٹرول کی قیمت فی لیٹر")}
{guide_section("How petrol and diesel prices are set in Pakistan", "پاکستان میں پیٹرول اور ڈیزل کی قیمت کیسے طے ہوتی ہے", [
    ("OGRA works out the price from international oil prices, the dollar-rupee rate, import costs, dealer and oil-company margins, and government taxes and levies. The government then notifies one national ceiling price, usually revised every fortnight.",
     "اوگرا قیمت کا حساب عالمی تیل کی قیمت، ڈالر روپے کے ریٹ، درآمدی لاگت، ڈیلر اور آئل کمپنی کے منافع اور حکومتی ٹیکس و لیوی سے لگاتا ہے۔ پھر حکومت ایک قومی زیادہ سے زیادہ قیمت کا اعلان کرتی ہے، عموماً ہر پندرہ دن بعد تبدیلی ہوتی ہے۔"),
    ("Because the notified price is a ceiling, a pump may charge slightly less but never more, apart from small freight adjustments in far-off areas. If a pump charges above the notified rate, you can complain to OGRA or the district administration with the receipt.",
     "سرکاری قیمت زیادہ سے زیادہ حد ہے، اس لیے پمپ اس سے کم لے سکتا ہے مگر زیادہ نہیں، دور دراز علاقوں میں معمولی کرایہ ایڈجسٹمنٹ کے سوا۔ اگر کوئی پمپ سرکاری ریٹ سے زیادہ لے تو رسید کے ساتھ اوگرا یا ضلعی انتظامیہ کو شکایت کر سکتے ہیں۔"),
])}
{adslot()}
{faq(faqs)}
</main>"""
    return (head(title, desc, "petrol", faq_ld(faqs))
            + hero_simple("petrol", t("Petrol Price in Pakistan Today", "پاکستان میں آج پیٹرول کی قیمت"),
                          t(f"Latest notified petrol and diesel prices per litre, effective {eff}.",
                            f"پیٹرول اور ڈیزل کی تازہ ترین سرکاری قیمتیں فی لیٹر، {eff} سے نافذ۔"),
                          t("Petrol · per litre", "پیٹرول · فی لیٹر"), f"Rs {petrol:,.2f}",
                          t(f"Diesel Rs {diesel:,.2f} per litre · Effective {eff}", f"ڈیزل Rs {diesel:,.2f} فی لیٹر · نافذ {eff}"),
                          crumbs([(t("Home", "ہوم"), url_of("home")), (t("Petrol", "پیٹرول"), None)]))
            + body + footer())


def currency_page():
    dl = date_label()
    rows = []
    for code, en, ur, _s in CURRENCIES:
        v = fx_pkr(code)
        if v is None:
            continue
        rows.append(f'<tr><th scope="row"><a href="{url_of("cur:" + code)}">{code} · {t(en, ur)}</a></th>'
                    f'<td>Rs {v*0.995:,.2f}</td><td>Rs {v*1.005:,.2f}</td><td>Rs {v:,.2f}</td></tr>')
    usd = fx_pkr("USD") or 0
    faqs = [
        (t("What is the dollar rate in Pakistan today?", "آج پاکستان میں ڈالر کا ریٹ کیا ہے؟"),
         t(f"On {dl} one US dollar is about Rs {usd:,.2f} at the interbank-based reference rate. Open-market and money-changer rates can differ.",
           f"{dl} کو ایک امریکی ڈالر تقریباً Rs {usd:,.2f} کا ہے، انٹر بینک بنیاد ریفرنس ریٹ پر۔ اوپن مارکیٹ اور منی چینجر کے ریٹ مختلف ہو سکتے ہیں۔")),
        (t("Are these open-market rates?", "کیا یہ اوپن مارکیٹ کے ریٹ ہیں؟"),
         t("No. These are reference rates worked out from international exchange rates. The rate you get from a bank or money changer includes their spread.",
           "نہیں۔ یہ عالمی شرح مبادلہ سے نکالے گئے ریفرنس ریٹ ہیں۔ بینک یا منی چینجر سے ملنے والے ریٹ میں ان کا مارجن شامل ہوتا ہے۔")),
    ]
    title = t(f"Currency Rates in Pakistan Today ({dl}) – Dollar, Pound, Euro | {NAME}",
              f"پاکستان میں کرنسی ریٹ آج ({dl}) – ڈالر، پاؤنڈ، یورو | {NAME}")
    desc = t(f"Currency rates in Pakistan today: 1 USD = Rs {usd:,.2f}. Pound, euro, dirham, riyal and more in Pakistani rupees.",
             f"پاکستان میں آج کرنسی ریٹ: 1 ڈالر = Rs {usd:,.2f}۔ پاؤنڈ، یورو، درہم، ریال اور دیگر کرنسیاں پاکستانی روپوں میں۔")
    body = f"""<main>
<section id="rates"><div class="wrap">
<div class="eyebrow">{t("Today's rates", 'آج کے ریٹ')}</div>
<h2>{t('Foreign currency in Pakistani rupees', 'پاکستانی روپوں میں غیر ملکی کرنسی')}</h2>
<p class="sub">{e(t('Reference rates from international exchange data, updated daily. Bank and money-changer rates include a spread and can differ.',
                     'عالمی شرح مبادلہ سے ریفرنس ریٹ، روزانہ اپ ڈیٹ۔ بینک اور منی چینجر کے ریٹ میں مارجن شامل ہوتا ہے اور مختلف ہو سکتے ہیں۔'))}</p>
<div class="tablebox"><table>
<thead><tr><th scope="col">{t('Currency', 'کرنسی')}</th><th scope="col">{t('Buying price', 'قیمت خرید')}</th><th scope="col">{t('Selling price', 'قیمت فروخت')}</th><th scope="col">{t('Reference rate', 'ریفرنس ریٹ')}</th></tr></thead>
<tbody>{chr(10).join(rows)}</tbody></table></div>
</div></section>
{page_image("currency", "Currency rates in Pakistan today dollar pound euro", "پاکستان میں آج کرنسی ریٹ ڈالر پاؤنڈ یورو")}
{guide_section("Buying and selling foreign currency in Pakistan", "پاکستان میں غیر ملکی کرنسی کی خرید و فروخت", [
    ("The buying price is what a money changer pays you for your dollars, pounds or dirhams; the selling price is what you pay to buy them. The gap between the two is the changer's margin, so the reference rate on this page always sits between them.",
     "قیمت خرید وہ ہے جو منی چینجر آپ کے ڈالر، پاؤنڈ یا درہم کے بدلے آپ کو دیتا ہے، قیمت فروخت وہ ہے جو آپ خریدتے وقت دیتے ہیں۔ دونوں کا فرق منی چینجر کا منافع ہے، اس لیے اس صفحے کا ریفرنس ریٹ ہمیشہ ان کے درمیان ہوتا ہے۔"),
    ("If family abroad sends money home, the amount you receive depends on both the exchange rate and any transfer fee, so compare the total rupees received, not the headline rate alone. For travel or study abroad, keep some margin for the difference between the reference rate here and the rate your bank finally applies.", "اگر بیرون ملک سے گھر پیسے آتے ہیں تو ملنے والی رقم شرح مبادلہ اور منتقلی فیس دونوں پر منحصر ہے، اس لیے صرف اشتہاری ریٹ کے بجائے کل ملنے والے روپے ملائیں۔ سفر یا بیرون ملک تعلیم کے لیے یہاں کے ریفرنس ریٹ اور بینک کے حتمی ریٹ کے فرق کا کچھ مارجن رکھیں۔"),
        ("Compare two or three licensed money changers before a large exchange, count the notes at the counter, and keep the receipt. Rates move during the day with the interbank market, so a morning quote may not hold by evening.",
     "بڑی تبدیلی سے پہلے دو تین لائسنس یافتہ منی چینجروں کا ریٹ ملائیں، نوٹ کاؤنٹر پر گنیں اور رسید سنبھالیں۔ ریٹ دن بھر انٹر بینک مارکیٹ کے ساتھ بدلتا ہے، اس لیے صبح کا ریٹ شام تک برقرار نہیں رہ سکتا۔"),
])}
{adslot()}
{faq(faqs)}
</main>"""
    return (head(title, desc, "currency", faq_ld(faqs))
            + hero_simple("currency", t("Currency Rates in Pakistan Today", "پاکستان میں آج کرنسی ریٹ"),
                          t("Dollar, pound, euro, dirham, riyal and other currencies in Pakistani rupees, updated daily.",
                            "ڈالر، پاؤنڈ، یورو، درہم، ریال اور دیگر کرنسیاں پاکستانی روپوں میں، روزانہ اپ ڈیٹ۔"),
                          t("1 US dollar", "1 امریکی ڈالر"), f"Rs {usd:,.2f}",
                          t(f"Reference rate · {dl}", f"ریفرنس ریٹ · {dl}"),
                          crumbs([(t("Home", "ہوم"), url_of("home")), (t("Currency", "کرنسی"), None)]))
            + body + footer())


def currency_detail(cur):
    code, en, ur, _s = cur
    name = t(en, ur)
    dl = date_label()
    v = fx_pkr(code) or 0
    rows = "".join(
        f'<tr{" class=top" if n == 1 else ""}><th scope="row">{n:,} {code}</th><td>Rs {v*n:,.2f}</td></tr>'
        for n in (1, 10, 50, 100, 500, 1000))
    faqs = [
        (t(f"What is the {en} rate in Pakistan today?", f"آج پاکستان میں {ur} کا ریٹ کیا ہے؟"),
         t(f"On {dl} one {en} ({code}) is about Rs {v:,.2f} at the reference rate.",
           f"{dl} کو ایک {ur} ({code}) تقریباً Rs {v:,.2f} کا ہے، ریفرنس ریٹ پر۔")),
        (t(f"How much is 100 {code} in Pakistani rupees?", f"100 {code} پاکستانی روپوں میں کتنے ہیں؟"),
         t(f"100 {code} is about Rs {v*100:,.0f} today at the reference rate, before any bank or money-changer spread.",
           f"آج 100 {code} تقریباً Rs {v*100:,.0f} کے ہیں، ریفرنس ریٹ پر، بینک یا منی چینجر کے مارجن کے بغیر۔")),
        (t(f"How many {code} is 100,000 rupees?", f"ایک لاکھ روپے میں کتنے {code} ہیں؟"),
         t(f"Rs 100,000 is about {100000/v:,.2f} {code} at today's reference rate." if v else "",
           f"آج کے ریفرنس ریٹ پر ایک لاکھ روپے تقریباً {100000/v:,.2f} {code} کے برابر ہیں۔" if v else "")),
    ]
    title = t(f"{code} to PKR Today ({dl}) – {en} Rate in Pakistan | {NAME}",
              f"{ur} کا ریٹ آج ({dl}) – {code} سے پاکستانی روپیہ | {NAME}")
    desc = t(f"1 {code} = Rs {v:,.2f} today in Pakistan. {en} to Pakistani rupee conversion table, updated daily.",
             f"آج پاکستان میں 1 {code} = Rs {v:,.2f}۔ {ur} سے پاکستانی روپے کی تبدیلی کا جدول، روزانہ اپ ڈیٹ۔")
    chips = "".join(f'<a class="chip" href="{url_of("cur:" + c[0])}"{" aria-current=page" if c[0] == code else ""}>{c[0]}</a>' for c in CURRENCIES)
    body = f"""<main>
<section id="rates"><div class="wrap">
<div class="eyebrow">{t("Conversion table", 'تبدیلی کا جدول')}</div>
<h2>{e(t(f'{en} ({code}) to Pakistani rupees', f'{ur} ({code}) سے پاکستانی روپیہ'))}</h2>
<p class="sub">{e(t('Reference rate from international exchange data. Bank and money-changer rates include a spread and can differ.',
                     'عالمی شرح مبادلہ سے ریفرنس ریٹ۔ بینک اور منی چینجر کے ریٹ میں مارجن شامل ہوتا ہے اور مختلف ہو سکتے ہیں۔'))}</p>
<div class="tablebox"><table>
<thead><tr><th scope="col">{code}</th><th scope="col">{t('Pakistani rupees', 'پاکستانی روپے')}</th></tr></thead>
<tbody>{rows}</tbody></table></div>
<p class="note">{e(t(f"Inverse: 1 PKR = {1/v:.4f} {code}." if v else "", f"الٹا حساب: 1 روپیہ = {1/v:.4f} {code}۔" if v else ""))}</p>
</div></section>
{adslot()}
{faq(faqs)}
<section style="padding-top:0"><div class="wrap">
<div class="eyebrow">{t('Other currencies', 'دوسری کرنسیاں')}</div>
<h2>{t('More currency rates', 'مزید کرنسی ریٹ')}</h2>
<div class="chips">{chips}</div>
</div></section>
</main>"""
    key = "cur:" + code
    return (head(title, desc, key, faq_ld(faqs))
            + hero_simple(key, t(f"{en} Rate in Pakistan Today", f"پاکستان میں آج {ur} کا ریٹ"),
                          t(f"Today's {code} to PKR reference rate with a full conversion table.",
                            f"آج کا {code} سے پاکستانی روپے کا ریفرنس ریٹ مکمل تبدیلی جدول کے ساتھ۔"),
                          t(f"1 {code}", f"1 {code}"), f"Rs {v:,.2f}",
                          t(f"100 {code} = Rs {v*100:,.0f} · {dl}", f"100 {code} = Rs {v*100:,.0f} · {dl}"),
                          crumbs([(t("Home", "ہوم"), url_of("home")), (t("Currency", "کرنسی"), url_of("currency")), (code, None)]))
            + body + footer())


# ---------- trust pages (about / contact / privacy / disclaimer) ----------
def trust_page(key):
    email_link = f'<a href="mailto:{e(CONTACT_EMAIL)}">{e(CONTACT_EMAIL)}</a>'
    social = social_links()
    if social:
        chips = "".join(f'<a class="chip" href="{e(u)}" rel="noopener" target="_blank">{e(label)}</a>'
                        for label, u in social)
        social_html = f'<div class="chips">{chips}</div>'
    else:
        social_html = ""
    pages = {
        "about": (
            t(f"About {NAME}", f"{NAME} کے بارے میں"),
            t(f"{NAME} brings Pakistan's daily gold, silver, petrol and currency rates together in one place, in English and Urdu.",
              f"{NAME} پاکستان میں سونے، چاندی، پیٹرول اور کرنسی کے روزانہ ریٹ ایک ہی جگہ انگریزی اور اردو میں فراہم کرتا ہے۔"),
            t("Daily rates", "روزانہ ریٹ"),
            [
                (t("What Marketnest is", "مارکیٹ نیسٹ کیا ہے"),
                 [t("Marketnest is a free rates website for Pakistan. Every day it publishes the gold rate per tola, 10 grams and gram for 24K, 22K, 21K, 20K and 18K gold, city by city, along with the silver rate, petrol and diesel prices, and currency rates against the Pakistani rupee. Gold rates for major countries such as the USA, UK, India, UAE and Saudi Arabia are also included.",
                    "مارکیٹ نیسٹ پاکستان کے لیے ایک مفت ریٹ ویب سائٹ ہے۔ یہ روزانہ 24، 22، 21، 20 اور 18 قیراط سونے کا ریٹ فی تولہ، 10 گرام اور گرام شہر بہ شہر شائع کرتی ہے، اس کے ساتھ چاندی کا ریٹ، پیٹرول و ڈیزل کی قیمتیں اور پاکستانی روپے کے مقابلے میں کرنسی ریٹ بھی دیتی ہے۔ امریکہ، برطانیہ، انڈیا، امارات اور سعودی عرب جیسے بڑے ممالک کے سونے کے ریٹ بھی شامل ہیں۔")]),
                (t("Where the numbers come from", "اعداد کہاں سے آتے ہیں"),
                 [t('Gold and silver prices are worked out from the international spot price published by <a href="https://xaus.com" rel="noopener">xaus.com</a>, converted with the exchange rates from <a href="https://www.exchangerate-api.com" rel="noopener">ExchangeRate-API</a> and adjusted with a small local premium so the figure stays close to the Pakistani market. Petrol and diesel prices are the officially notified (OGRA) prices as reported in the press.',
                    'سونے اور چاندی کی قیمتیں <a href="https://xaus.com" rel="noopener">xaus.com</a> کی شائع کردہ عالمی اسپاٹ قیمت سے نکالی جاتی ہیں، <a href="https://www.exchangerate-api.com" rel="noopener">ExchangeRate-API</a> کے کرنسی ریٹ سے تبدیل کر کے مقامی مارکیٹ کے مطابق معمولی پریمیم کے ساتھ ایڈجسٹ کی جاتی ہیں۔ پیٹرول اور ڈیزل کی قیمتیں سرکاری (اوگرا) نوٹیفائیڈ قیمتیں ہیں جیسا کہ اخبارات میں رپورٹ ہوتی ہیں۔'),
                  t("Rates are updated automatically every morning, Pakistan time. Because they are calculated estimates, they can differ slightly from the rate at your local jeweller or bank.",
                    "ریٹ ہر صبح پاکستانی وقت کے مطابق خودکار اپ ڈیٹ ہوتے ہیں۔ چونکہ یہ حسابی تخمینے ہیں، اس لیے آپ کے مقامی جیولر یا بینک کے ریٹ سے معمولی فرق ہو سکتا ہے۔")]),
                (t("Get in touch", "رابطہ کریں"),
                 [t(f"Questions, corrections or suggestions are welcome at {email_link}.",
                    f"سوالات، تصحیح یا تجاویز کے لیے {email_link} پر رابطہ کریں۔")]),
            ]),
        "contact": (
            t(f"Contact {NAME}", f"{NAME} سے رابطہ"),
            t("Questions about a rate, a correction, or a suggestion for a new page? Write to us.",
              "کسی ریٹ کے بارے میں سوال، تصحیح، یا نئے صفحے کی تجویز ہو تو ہمیں لکھیں۔"),
            t("Say hello", "رابطہ کریں"),
            [
                (t("Email us", "ای میل کریں"),
                 [t(f"The fastest way to reach us is email: {email_link}. We read every message and usually reply within a few days.",
                    f"ہم تک پہنچنے کا تیز ترین طریقہ ای میل ہے: {email_link}۔ ہم ہر پیغام پڑھتے ہیں اور عموماً چند دنوں میں جواب دیتے ہیں۔"),
                  t("Please note that the rates on this site are estimates worked out from international prices. We cannot confirm the exact price a jeweller, bank or money changer will offer you, and we do not buy or sell gold, currency or fuel.",
                    "نوٹ فرمائیں کہ اس سائٹ کے ریٹ عالمی قیمتوں سے نکالے گئے تخمینے ہیں۔ ہم کسی جیولر، بینک یا منی چینجر کی حتمی قیمت کی تصدیق نہیں کر سکتے، اور ہم سونا، کرنسی یا ایندھن خریدتے بیچتے نہیں ہیں۔")]),
            ] + ([(t("Follow Marketnest", "مارکیٹ نیسٹ کو فالو کریں"),
                   [t("Daily rate updates and new pages are shared on our social accounts:",
                       "روزانہ ریٹ اپ ڈیٹ اور نئے صفحے ہمارے سوشل اکاؤنٹس پر شیئر ہوتے ہیں:") + social_html])]
                 if social else [])),
        "privacy": (
            t("Privacy Policy", "پرائیویسی پالیسی"),
            t(f"How {NAME} handles your information when you visit this website.",
              f"جب آپ اس ویب سائٹ پر آتے ہیں تو {NAME} آپ کی معلومات کو کیسے سنبھالتا ہے۔"),
            t("Your data", "آپ کا ڈیٹا"),
            [
                (t("What we collect", "ہم کیا جمع کرتے ہیں"),
                 [t("Marketnest does not ask you to create an account and does not collect your name, phone number or payment details. If you email us, we keep your email address and message only so we can reply.",
                    "مارکیٹ نیسٹ آپ سے اکاؤنٹ بنانے کو نہیں کہتا اور آپ کا نام، فون نمبر یا ادائیگی کی تفصیلات جمع نہیں کرتا۔ اگر آپ ہمیں ای میل کریں تو ہم آپ کا ای میل ایڈریس اور پیغام صرف جواب دینے کے لیے رکھتے ہیں۔")]),
                (t("Cookies, analytics and advertising", "کوکیز، اینالیٹکس اور اشتہارات"),
                 [t("This site may use cookies and similar technologies for basic analytics (for example, counting visits and seeing which pages are popular) and, in future, to show advertising through services such as Google AdSense. Advertising partners may use cookies to show ads based on your visits to this and other websites. You can block or delete cookies in your browser settings; the rates pages will still work.",
                    "یہ سائٹ بنیادی اینالیٹکس (مثلاً وزٹ گننا اور مقبول صفحے دیکھنا) کے لیے اور مستقبل میں Google AdSense جیسی سروسز کے ذریعے اشتہارات دکھانے کے لیے کوکیز اور اسی طرح کی ٹیکنالوجی استعمال کر سکتی ہے۔ اشتہاری شراکت دار اس اور دیگر ویب سائٹس پر آپ کے وزٹ کی بنیاد پر اشتہار دکھانے کے لیے کوکیز استعمال کر سکتے ہیں۔ آپ براؤزر کی سیٹنگز میں کوکیز بلاک یا حذف کر سکتے ہیں؛ ریٹ کے صفحے پھر بھی کام کریں گے۔"),
                  t("Fonts are loaded from Google Fonts, which means your browser contacts Google's servers when a page opens.",
                    "فونٹ Google Fonts سے لوڈ ہوتے ہیں، یعنی صفحہ کھلنے پر آپ کا براؤزر گوگل کے سرورز سے رابطہ کرتا ہے۔")]),
                (t("Links to other sites", "دیگر سائٹس کے لنک"),
                 [t("Pages link to data sources and social accounts outside Marketnest. Their privacy practices are their own; please read their policies.",
                    "صفحات میں مارکیٹ نیسٹ سے باہر ڈیٹا ذرائع اور سوشل اکاؤنٹس کے لنک ہیں۔ ان کی پرائیویسی پالیسیاں ان کی اپنی ہیں؛ براہ کرم وہ پڑھ لیں۔")]),
                (t("Contact", "رابطہ"),
                 [t(f"Questions about this policy: {email_link}.",
                    f"اس پالیسی کے بارے میں سوالات: {email_link}۔")]),
            ]),
        "disclaimer": (
            t("Disclaimer & Terms of Use", "ڈس کلیمر اور شرائط استعمال"),
            t("Please read this before using the rates on this website.",
              "اس ویب سائٹ کے ریٹ استعمال کرنے سے پہلے یہ ضرور پڑھیں۔"),
            t("Please note", "نوٹ فرمائیں"),
            [
                (t("Rates are estimates", "ریٹ تخمینے ہیں"),
                 [t("Gold, silver and currency rates on Marketnest are estimates calculated from international spot prices and reference exchange rates, adjusted for the local market. Petrol and diesel prices are the notified prices as reported. All figures can change during the day and may differ from the price offered by a jeweller, bank, money changer or petrol pump.",
                    "مارکیٹ نیسٹ پر سونے، چاندی اور کرنسی کے ریٹ عالمی اسپاٹ قیمتوں اور ریفرنس کرنسی ریٹ سے نکالے گئے تخمینے ہیں، مقامی مارکیٹ کے مطابق ایڈجسٹ شدہ۔ پیٹرول اور ڈیزل کی قیمتیں رپورٹ شدہ سرکاری قیمتیں ہیں۔ تمام اعداد دن کے دوران بدل سکتے ہیں اور جیولر، بینک، منی چینجر یا پیٹرول پمپ کی قیمت سے مختلف ہو سکتے ہیں۔")]),
                (t("Not financial advice", "مالی مشورہ نہیں"),
                 [t("Nothing on this website is financial, investment or trading advice, and nothing here is an offer to buy or sell gold, silver, currency or fuel. Decisions to buy, sell or invest are yours alone; consider speaking to a qualified adviser first.",
                    "اس ویب سائٹ پر کچھ بھی مالی، سرمایہ کاری یا تجارتی مشورہ نہیں، اور نہ ہی یہاں سونا، چاندی، کرنسی یا ایندھن خریدنے بیچنے کی کوئی پیشکش ہے۔ خریدنے، بیچنے یا سرمایہ کاری کے فیصلے آپ کے اپنے ہیں؛ پہلے کسی مستند مشیر سے بات کرنے پر غور کریں۔")]),
                (t("Check before you deal", "معاملے سے پہلے تصدیق کریں"),
                 [t("Always confirm the final price, making charges, taxes and purity with your jeweller before buying or selling gold or silver, and confirm exchange rates with your bank or money changer before converting currency.",
                    "سونا یا چاندی خریدنے بیچنے سے پہلے حتمی قیمت، میکنگ چارجز، ٹیکس اور خالص پن اپنے جیولر سے ضرور تصدیق کریں، اور کرنسی تبدیل کرنے سے پہلے بینک یا منی چینجر سے ریٹ کنفرم کریں۔"),
                  t("We work to keep the numbers accurate and current, but we cannot guarantee they are free of errors or delays, and we are not responsible for any loss arising from using them.",
                    "ہم اعداد کو درست اور تازہ رکھنے کی کوشش کرتے ہیں، مگر غلطی یا تاخیر سے پاک ہونے کی ضمانت نہیں دے سکتے، اور ان کے استعمال سے ہونے والے کسی نقصان کے ذمہ دار نہیں ہیں۔")]),
                (t("Contact", "رابطہ"),
                 [t(f"If you spot a wrong figure, please tell us at {email_link} so we can fix it.",
                    f"اگر کوئی غلط عدد نظر آئے تو {email_link} پر بتائیں تاکہ ہم اسے درست کر سکیں۔")]),
            ]),
    }
    title, lead, card_big, sections = pages[key]
    desc = lead
    body_sections = "".join(
        f'<h2 style="margin-top:40px">{e(h2)}</h2>' + "".join(f'<p class="sub">{p}</p>' for p in paras)
        for h2, paras in sections)
    body = f"""<main><section><div class="wrap" style="max-width:860px">
<div class="eyebrow">{e(NAME)}</div>
{body_sections}
</div></section>
{adslot()}
</main>"""
    return (head(f"{title} | {NAME}", desc, key)
            + hero_simple(key, title, lead, NAME, card_big,
                          t(f"Updated {date_label()}", f"اپ ڈیٹ {date_label()}"),
                          crumbs([(t("Home", "ہوم"), url_of("home")), (title, None)]))
            + body + footer())


# ---------- write ----------
def write(path, text):
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(text)


if os.path.isdir(OUT):
    shutil.rmtree(OUT)
os.makedirs(OUT)
write("styles.css", CSS.strip() + "\n")
for _src, _dst in (("og.png", "og.png"), ("profile.png", "favicon.png"), ("img/gold.png", "img/gold.png"), ("img/silver.png", "img/silver.png"), ("img/petrol.png", "img/petrol.png"), ("img/currency.png", "img/currency.png")):
    _p = os.path.join(HERE, _src)
    if os.path.exists(_p):
        os.makedirs(os.path.dirname(os.path.join(OUT, _dst)) or OUT, exist_ok=True)
        shutil.copyfile(_p, os.path.join(OUT, _dst))
write("app.js", JS.strip() + "\n")

for LANG in ("en", "ur"):
    write(page_path("home", LANG) + "index.html", home())
    for slug, en, ur, ne, nu in CITIES:
        write(page_path(slug, LANG), city_page(slug, en, ur, ne, nu))
    for c in COUNTRIES:
        write(page_path("country:" + c[0], LANG), country_page(c))
    write(page_path("silver", LANG), silver_page())
    write(page_path("petrol", LANG), petrol_page())
    write(page_path("currency", LANG), currency_page())
    for cur in CURRENCIES:
        write(page_path("cur:" + cur[0], LANG), currency_detail(cur))
    for key in TRUST_PAGES:
        write(page_path(key, LANG), trust_page(key))

keys = (["home"] + [c[0] for c in CITIES] + ["country:" + c[0] for c in COUNTRIES]
        + ["silver", "petrol", "currency"] + ["cur:" + c[0] for c in CURRENCIES]
        + list(TRUST_PAGES))
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
for lang in ("en", "ur"):
    for k in keys:
        pr = "1.0" if (k == "home" and lang == "en") else ("0.9" if k == "home" else ("0.5" if k in TRUST_PAGES else "0.8"))
        alts = "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{URL}/{public_path(k, l)}"/>' for l in ("en", "ur"))
        sm.append(f"<url><loc>{URL}/{public_path(k, lang)}</loc>{alts}<lastmod>{CFG['date_iso']}</lastmod><changefreq>daily</changefreq><priority>{pr}</priority></url>")
sm.append("</urlset>")
write("sitemap.xml", "\n".join(sm) + "\n")
write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {URL}/sitemap.xml\n")
write("404.html", """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Page not found — Marketnest</title><meta name="robots" content="noindex"><link rel="icon" href="/favicon.png"><link rel="stylesheet" href="/styles.css"></head><body><main style="max-width:640px;margin:60px auto;padding:24px;text-align:center"><h1>404 — Page not found</h1><p>This page does not exist. Check today's gold, silver, petrol and currency rates on the homepage.</p><p><a href="/">Go to Marketnest homepage</a></p></main></body></html>\n""")
print(f"Built {2 * len(keys)} pages ({len(keys)} English + {len(keys)} Urdu) into {OUT}")

write("90db84fadf3745cbbf7f6a968c86f331.txt", "90db84fadf3745cbbf7f6a968c86f331\n")

write("llms.txt", "\n".join([f"# {NAME}", "", f"> {NAME} publishes daily gold, silver and petrol prices and currency exchange rates for Pakistan, in English and Urdu, updated {CFG['date_iso']}.", "", "## Main pages", f"- [Home]({URL}/): today's gold, silver, petrol and currency rates in Pakistan", f"- [Gold rate in Karachi]({URL}/gold-rate-karachi): gold price per tola and per gram in Karachi", f"- [Gold rate in Lahore]({URL}/gold-rate-lahore): gold price per tola and per gram in Lahore", f"- [Gold rate in Islamabad]({URL}/gold-rate-islamabad): gold price per tola and per gram in Islamabad", f"- [Silver rate in Pakistan]({URL}/silver-rate-in-pakistan): silver price per tola and per gram", f"- [Petrol price in Pakistan]({URL}/petrol-price-in-pakistan): petrol and diesel prices per litre", f"- [Currency rates in Pakistan]({URL}/currency-rates-in-pakistan): foreign currency exchange rates in PKR", f"- [USD to PKR]({URL}/usd-to-pkr): US dollar to Pakistani rupee rate", f"- [GBP to PKR]({URL}/gbp-to-pkr): British pound to Pakistani rupee rate", f"- [EUR to PKR]({URL}/eur-to-pkr): euro to Pakistani rupee rate", f"- [AED to PKR]({URL}/aed-to-pkr): UAE dirham to Pakistani rupee rate", f"- [SAR to PKR]({URL}/sar-to-pkr): Saudi riyal to Pakistani rupee rate", f"- [Urdu home]({URL}/ur/): Urdu version of the site", "", "## About", f"- [About]({URL}/about)", f"- [Contact]({URL}/contact)", f"- [Privacy policy]({URL}/privacy-policy)", f"- [Disclaimer]({URL}/disclaimer)", f"- [Sitemap]({URL}/sitemap.xml): all pages in English and Urdu"]) + "\n")

