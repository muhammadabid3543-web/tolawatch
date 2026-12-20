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
    # slug, English, Urdu, note (English), note (Urdu). Leave a note "" if unsure.
    ("karachi", "Karachi", "کراچی",
     "The daily benchmark that other cities follow is usually quoted from the Karachi Sarafa Association, so Karachi's rate is the one most shops refer to.",
     "دوسرے شہروں میں چلنے والا روزانہ کا بینچ مارک عموماً کراچی کی سرافہ ایسوسی ایشن سے جاری ہوتا ہے، اس لیے زیادہ تر دکانیں کراچی کے ریٹ کو ہی حوالہ بناتی ہیں۔"),
    ("lahore", "Lahore", "لاہور",
     "Lahore's jewellery trade is centred on the Sarafa Bazaar in the old city, and many shops across the city follow the same benchmark.",
     "لاہور میں سونے کا کاروبار زیادہ تر اندرون شہر کے سرافہ بازار کے گرد ہے، اور شہر بھر کی بہت سی دکانیں یہی بینچ مارک اپناتی ہیں۔"),
    ("islamabad", "Islamabad", "اسلام آباد", "", ""),
    ("rawalpindi", "Rawalpindi", "راولپنڈی",
     "Raja Bazaar is one of the best-known places to buy gold in Rawalpindi.",
     "راولپنڈی میں راجہ بازار سونا خریدنے کی مشہور جگہوں میں سے ایک ہے۔"),
    ("peshawar", "Peshawar", "پشاور", "", ""),
    ("quetta", "Quetta", "کوئٹہ", "", ""),
    ("faisalabad", "Faisalabad", "فیصل آباد", "", ""),
    ("multan", "Multan", "ملتان", "", ""),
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


def date_label():
    if LANG == "ur":
        try:
            d = datetime.strptime(CFG["date_iso"], "%Y-%m-%d")
            return f"{d.day} {MONTHS_UR[d.month - 1]} {d.year}"
        except Exception:
            pass
    return CFG["date_label"]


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
def page_path(key, lang):
    if lang == "en":
        return "" if key == "home" else f"gold-rate-{key}.html"
    return "ur/" if key == "home" else f"ur/sone-ka-rate-{key}.html"


def url_of(key, lang=None):
    return "/" + page_path(key, lang or LANG)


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
    canon = f"{URL}/{page_path(key, LANG)}"
    alts = "".join(f'<link rel="alternate" hreflang="{l}" href="{URL}/{page_path(key, l)}">' for l in ("en", "ur"))
    alts += f'<link rel="alternate" hreflang="x-default" href="{URL}/{page_path(key, "en")}">'
    ld = f'<script type="application/ld+json">{json.dumps(jsonld, ensure_ascii=False)}</script>' if jsonld else ""
    d = ' dir="rtl"' if LANG == "ur" else ""
    return f"""<!doctype html>
<html lang="{LANG}"{d}>
<head>
<meta charset="utf-8"><meta name="google-site-verification" content="us3ZVh2wpsgg7wSjWsv6lqMSGFXQXHYgoQlYcRmcPEk" />
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canon}">
{alts}
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{canon}">
<meta property="og:locale" content="{t('en_US', 'ur_PK')}">
<meta name="theme-color" content="#15130E">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Noto+Naskh+Arabic:wght@400;500;600;700&family=Space+Grotesk:wght@500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/styles.css">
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
<div class="links"><a href="{home}#rates">{t('Rates', 'ریٹ')}</a><a href="{home}#calculator">{t('Calculator', 'کیلکولیٹر')}</a><a href="{home}#cities">{t('Cities', 'شہر')}</a><a href="{home}#faq">{t('FAQ', 'سوالات')}</a><a class="lang" href="{url_of(key, other)}" hreflang="{other}" lang="{other}">{switch}</a></div>
</nav>"""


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
<div class="pill"><i></i>{e(pill)} · {e(date_label())}</div>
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


def rates_table(place_en, place_ur):
    rows = []
    for k, tag in KARATS:
        tt = R[k]
        top = ' class="top"' if k == 24 else ""
        tagtxt = t("pure", "خالص") if tag else ""
        small = f" <small>· {tagtxt}</small>" if tag else ""
        rows.append(f'<tr{top}><th scope="row">{kname(k)}{small}</th><td>Rs {fmt(tt["tola"])}</td><td>Rs {fmt(tt["g10"])}</td><td>Rs {fmt(tt["g1"])}</td></tr>')
    h2 = t(f"Gold price in {place_en} by karat", f"{place_ur} میں قیراط کے مطابق سونے کی قیمت")
    sub = t("All prices in Pakistani rupees. Lower karats are worked out pro rata from the 24K benchmark, so jeweller quotes can differ slightly.",
            "تمام قیمتیں پاکستانی روپوں میں ہیں۔ کم قیراط کی قیمتیں 24 قیراط کے ریٹ سے تناسب کے حساب سے نکالی گئی ہیں، اس لیے جیولر کے ریٹ میں معمولی فرق ہو سکتا ہے۔")
    note = t(f"1 tola = 11.664 g. Source: {source_text()}. Indicative only.",
             f"1 تولہ = 11.664 گرام۔ ماخذ: {source_text()}۔ صرف رہنمائی کے لیے۔")
    return f"""<section id="rates"><div class="wrap">
<div class="eyebrow">{t("Today's rates", 'آج کے ریٹ')}</div>
<h2>{e(h2)}</h2>
<p class="sub">{e(sub)}</p>
<div class="tablebox"><table>
<thead><tr><th scope="col">{t('Karat', 'قیراط')}</th><th scope="col">{t('Per tola', 'فی تولہ')}</th><th scope="col">{t('Per 10 g', 'فی 10 گرام')}</th><th scope="col">{t('Per gram', 'فی گرام')}</th></tr></thead>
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
<h2>{t('Gold rate questions, answered', 'سونے کے ریٹ کے بارے میں سوالات')}</h2>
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
    return f"""<footer><div class="wrap">
<div class="top">
<div><div style="display:flex;align-items:center;gap:12px"><span class="coin" style="width:36px;height:36px;font-size:14px">Au</span><b style="font-family:'Space Grotesk',sans-serif;font-size:20px;color:#F3EDDD">{e(NAME)}</b></div>
<p style="margin:16px 0 0;font-size:15px;line-height:1.7;max-width:46ch">{t('Daily gold reference rates for Pakistan, in tola, 10 grams and grams.', 'پاکستان میں سونے کے روزانہ ریفرنس ریٹ، تولہ، 10 گرام اور گرام میں۔')}</p></div>
<div class="links"><a href="{home}#rates">{t('Rates', 'ریٹ')}</a><a href="{home}#calculator">{t('Calculator', 'کیلکولیٹر')}</a><a href="{home}#cities">{t('Cities', 'شہر')}</a><a href="{home}#faq">{t('FAQ', 'سوالات')}</a></div>
</div>
<p class="legal">{e(legal)}{e(src)}{attrib}</p>
</div></footer>
</body>
</html>
"""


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
        (t("How often is this page updated?", "یہ صفحہ کتنی بار اپ ڈیٹ ہوتا ہے؟"),
         t("Rates are refreshed automatically every day. The date at the top of the page always shows the last update.",
           "ریٹ ہر روز خودکار طور پر اپ ڈیٹ ہوتا ہے۔ صفحے کے اوپر لکھی تاریخ آخری اپ ڈیٹ بتاتی ہے۔")),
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
            + "<main>" + rates_table("Pakistan", "پاکستان") + calculator() + cities_section() + factors() + adslot() + faq(faqs) + "</main>" + footer())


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
write("app.js", JS.strip() + "\n")

for LANG in ("en", "ur"):
    write(page_path("home", LANG) + "index.html", home())
    for slug, en, ur, ne, nu in CITIES:
        write(page_path(slug, LANG), city_page(slug, en, ur, ne, nu))

keys = ["home"] + [c[0] for c in CITIES]
sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
for lang in ("en", "ur"):
    for k in keys:
        pr = "1.0" if (k == "home" and lang == "en") else ("0.9" if k == "home" else "0.8")
        alts = "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{URL}/{page_path(k, l)}"/>' for l in ("en", "ur"))
        sm.append(f"<url><loc>{URL}/{page_path(k, lang)}</loc>{alts}<lastmod>{CFG['date_iso']}</lastmod><changefreq>daily</changefreq><priority>{pr}</priority></url>")
sm.append("</urlset>")
write("sitemap.xml", "\n".join(sm) + "\n")
write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {URL}/sitemap.xml\n")
print(f"Built {2 * len(keys)} pages ({len(keys)} English + {len(keys)} Urdu) into {OUT}")
