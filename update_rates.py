#!/usr/bin/env python3
"""Daily rate updater. Writes the new rate into rates.json.

How the rate is worked out:
  international gold price (USD per ounce)  x  USD/PKR  ->  price of one tola (11.664 g) in rupees
  then a local premium (premium_pct in rates.json) is added so the figure matches the Pakistani market.

Usage:
  python3 update_rates.py                      normal daily run
  python3 update_rates.py --calibrate-to 390000   set the premium so that today's result equals the
                                                  local 24K tola rate you give (use the Sarafa rate)
Needs only Python 3.9+. No packages, no API keys.
"""
import json, os, sys, urllib.request
from datetime import datetime, timezone, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
PATH = os.path.join(HERE, "rates.json")

GOLD_URL = "https://xaus.com/api/v1/spot"            # free, no key; asks for a link back to xaus.com
FX_URL = "https://open.er-api.com/v6/latest/USD"       # free, no key; requires attribution
OZ_G = 31.1034768
TOLA_G = 11.664
MAX_JUMP_PCT = 6.0   # refuse to publish if the rate moves more than this in one day (probably bad data)


def get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "gold-rate-site-bot/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


FX_CODES = ["PKR", "GBP", "EUR", "INR", "AED", "SAR", "CAD", "AUD", "BDT", "CNY", "QAR", "KWD"]


def fetch_raw_tola():
    gold = get_json(GOLD_URL)
    oz = gold.get("spot_usd_oz")
    if oz is None:
        oz = gold["xau"]["price"]          # defaults to USD per troy ounce
    oz = float(oz)
    silver = gold.get("silver_usd_oz")     # same xaus.com payload carries silver spot
    silver = float(silver) if silver else None
    if silver is not None and not (1 < silver < 500):
        silver = None
    fx = get_json(FX_URL)
    rates = fx["rates"]
    pkr = float(rates["PKR"])
    if not (500 < oz < 20000) or not (50 < pkr < 1000):
        raise ValueError(f"implausible inputs: gold {oz} USD/oz, USD/PKR {pkr}")
    fx_subset = {c: float(rates[c]) for c in FX_CODES if c in rates}
    fx_subset["USD"] = 1.0
    return oz / OZ_G * TOLA_G * pkr, oz, pkr, silver, fx_subset


def main(argv):
    cfg = json.load(open(PATH, encoding="utf-8"))
    raw, oz, pkr, silver, fx_subset = fetch_raw_tola()

    calibrate_to = None
    if "--calibrate-to" in argv:
        calibrate_to = float(argv[argv.index("--calibrate-to") + 1].replace(",", ""))
    elif cfg.get("premium_pct") is None:
        calibrate_to = float(cfg["tola_24k"])
        print("premium_pct is empty: calibrating to the rate currently in rates.json")

    if calibrate_to:
        cfg["premium_pct"] = round((calibrate_to / raw - 1) * 100, 3)
        print(f"premium_pct set to {cfg['premium_pct']}%")

    new = int(round(raw * (1 + cfg["premium_pct"] / 100) / 100.0)) * 100   # quoted in hundreds of rupees
    old = int(cfg["tola_24k"])
    jump = abs(new / old - 1) * 100
    if not calibrate_to and jump > MAX_JUMP_PCT:
        sys.exit(f"STOP: new rate {new} is {jump:.1f}% away from {old}. Not published. Check the data sources.")

    pkt = datetime.now(timezone(timedelta(hours=5)))          # Pakistan time, no daylight saving
    iso = pkt.strftime("%Y-%m-%d")
    if cfg.get("date_iso") != iso:                             # a new day: yesterday's rate becomes the comparison
        try:
            d = datetime.strptime(cfg["date_iso"], "%Y-%m-%d")
            cfg["prev_label"] = f"{d.day} {d.strftime('%b')}"
        except Exception:
            cfg["prev_label"] = "yesterday"
        cfg["prev_tola_24k"] = old

    cfg["updated_time_label"] = pkt.strftime("%I:%M %p PKT").lstrip("0")
    hist = [h for h in cfg.get("history", []) if h.get("date_iso") != iso]
    hist.append({"date_iso": iso, "tola_24k": new})
    cfg["history"] = sorted(hist, key=lambda h: h["date_iso"])[-60:]
    cfg["tola_24k"] = new
    cfg["date_iso"] = iso
    cfg["date_label"] = f"{pkt.day} {pkt.strftime('%b %Y')}"
    cfg["rate_label"] = "Estimated rate"
    cfg["source"] = "international gold price and USD/PKR rate, adjusted to the local market"
    cfg["source_ur"] = "عالمی سونے کی قیمت اور ڈالر/روپے کے ریٹ سے مقامی مارکیٹ کے مطابق ایڈجسٹ شدہ تخمینہ"
    cfg["source_links"] = [["xaus.com", "https://xaus.com"], ["ExchangeRate-API", "https://www.exchangerate-api.com"]]
    cfg["spot_usd_oz"] = round(oz, 2)
    if silver:
        cfg["silver_usd_oz"] = round(silver, 3)
    cfg["fx"] = fx_subset
    # petrol/diesel in cfg["petrol"] are manually maintained (no free API); left untouched here

    with open(PATH, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2, ensure_ascii=False)
        f.write("\n")
    print(f"gold {oz:.2f} USD/oz, USD/PKR {pkr:.2f}  ->  24K tola Rs {new:,} ({cfg['date_label']})")


if __name__ == "__main__":
    main(sys.argv[1:])
