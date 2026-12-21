"""مرتب‌سازی محله‌ها پیش از ارزش‌گذاری.

۱. مقدارهای بی‌معنا («سراسر استان …»، «سراسر ایران»، نام خود شهر) محله حساب نمی‌شوند.
۲. شکل‌های مختلف نام یک محله («بلوار منفرد»، «خیابان منفرد»، «منفرد») در هر شهر یکی می‌شوند.
۳. آگهی بدون محله، اگر در عنوان یا متنش نام یکی از محله‌های شناخته‌شدهٔ همان شهر آمده باشد، به آن محله نسبت داده می‌شود
   (اول عنوان، بعد متن؛ نام بلندتر برنده است). در غیر این صورت بدون محله می‌ماند و چیزی حدس زده نمی‌شود.
"""
from __future__ import annotations

import re

from catalog import norm

PREFIX = re.compile(r"^(?:بلوار|خیابان|خ|میدان|کوچه|شهرک|محله|محلهٔ|جاده|کمربندی|بزرگراه|انتهای|ابتدای|اول|منطقه)\s+")
JUNK = re.compile(r"^(?:سراسر|همه|کل|تمام|کلیه)\b|^(?:مرکز استان|حومه|اطراف|نامشخص|سایر|غیره)$")
GENERIC = {"مرکز", "مرکزشهر", "شهر", "شهرک", "حومه", "جنوب", "شمال", "شرق", "غرب", "بالا", "پایین", "ساحلی", "جنگلی"}
FA = "؀-ۿ"


def core(name: str | None) -> str:
    """کلید مقایسه: بدون پیشوند (بلوار، خیابان، …)، بدون فاصله و نیم‌فاصله."""
    s = norm(name).replace("ـ", "")
    s = re.sub(r"\s+", " ", s).strip()
    for _ in range(2):
        s = PREFIX.sub("", s)
    return s.replace(" ", "")


def tokens(name: str | None) -> list:
    s = norm(name)
    for _ in range(2):
        s = PREFIX.sub("", s.strip())
    return [t for t in re.split(r"[\s،,\-/]+", s) if t]


def is_junk(name: str | None, city_name: str | None = None, province_name: str | None = None) -> bool:
    s = norm(name).strip()
    if not s:
        return True
    if JUNK.search(s):
        return True
    # نام خود شهر یا استانِ همان شهر («گیلان» در صومعه‌سرا) محله نیست
    # برای استان فقط برابری کامل نام (بدون حذف پیشوند): «بلوار گیلان» محلهٔ واقعی است، «گیلان» نیست
    flat = lambda t: norm(t).replace(" ", "").replace("\u200c", "")
    return (bool(city_name) and core(s) == core(city_name)) or (bool(province_name) and flat(s) == flat(province_name))


def matches(want: str, district: str | None) -> bool:
    """فیلتر محله: همهٔ واژه‌های نام خواسته‌شده در نام محله باشد («منفرد» ← «بلوار منفرد»، «منفرد نیاکی»)."""
    if not district:
        return False
    w, d = tokens(want), tokens(district)
    if not w:
        return False
    if core(want) == core(district):
        return True
    return all(t in d for t in w)


def _pattern(name: str):
    ts = tokens(name)
    if not ts or len("".join(ts)) < 3:
        return None
    body = r"[\s‌]*".join(re.escape(t) for t in ts)
    return re.compile(rf"(?<![{FA}\w]){body}(?![{FA}\w])")


def cur(x):
    return x["_new"] if "_new" in x else x["district"]


def fix_districts(store) -> dict:
    # بدون عنوان و متن: آن‌ها فقط برای آگهی‌های بی‌محله لازم‌اند و بسته‌بسته خوانده می‌شوند (گام ۳).
    # پیش‌تر متن همهٔ ~۵۰۰ هزار آگهی دو بار (ردیف خام + کپی) در حافظه بود و فرایند بازمحاسبه از ۱ گیگابایت می‌گذشت.
    by_city: dict = {}
    for r in store.q("SELECT id, city_key, city_name, district FROM listings WHERE vertical='estate'"):
        by_city.setdefault(r["city_key"], []).append(dict(r))
    updates, stats = [], {"junk": 0, "merged": 0, "inferred": 0}
    for city, items in by_city.items():
        cname = next((x["city_name"] for x in items if x.get("city_name")), None)
        import catalog as _cat
        pname = (_cat.PROVINCES.get((_cat.CITY_BY_KEY.get(city) or {}).get("province")) or {}).get("name")
        # ۱. حذف مقدارهای بی‌معنا
        for x in items:
            if x["district"] and is_junk(x["district"], cname, pname):
                x["_new"] = None
                stats["junk"] += 1
        # ۲. یکی کردن شکل‌های یک نام: پرتکرارترین شکل
        variants: dict = {}
        for x in items:
            d = cur(x)
            if d:
                variants.setdefault(core(d), {}).setdefault(d, 0)
                variants[core(d)][d] += 1
        canon = {k: max(v.items(), key=lambda kv: (kv[1], -len(kv[0])))[0] for k, v in variants.items()}
        for x in items:
            d = cur(x)
            if d and canon.get(core(d)) and canon[core(d)] != d:
                x["_new"] = canon[core(d)]
                stats["merged"] += 1
        # ۳. نسبت دادن آگهی بی‌محله از روی عنوان و متن
        counts = {k: sum(v.values()) for k, v in variants.items()}
        gaz = []
        for k, name in canon.items():
            if counts[k] < 2 or k in GENERIC or len(k) < 3 or (cname and k == core(cname)):
                continue
            p = _pattern(name)
            if p:
                gaz.append((len(k), name, p))
        gaz.sort(key=lambda g: -g[0])
        if gaz:
            todo = [x for x in items if not cur(x)]
            for i in range(0, len(todo), 500):
                chunk = todo[i:i + 500]
                texts = {r["id"]: r for r in store.q(
                    f"SELECT id, title, description FROM listings WHERE id IN ({','.join('?' * len(chunk))})",
                    tuple(x["id"] for x in chunk))}
                for x in chunk:
                    t = texts.get(x["id"])
                    if t is None:
                        continue
                    hit = None
                    for field in ("title", "description"):
                        text = norm(t[field])
                        if not text:
                            continue
                        found = [(-ln, m.start(), name) for ln, name, p in gaz for m in [p.search(text)] if m]
                        if found:
                            hit = min(found)[2]   # نام بلندتر، سپس زودتر در متن
                            break
                    if hit:
                        x["_new"] = hit
                        stats["inferred"] += 1
        updates += [(x["_new"], x["id"]) for x in items if "_new" in x and x["_new"] != x["district"]]
    if updates:
        store.batch("UPDATE listings SET district=? WHERE id=?", updates)
    stats["updated"] = len(updates)
    return stats


# ---------------------------------------------------------------- مختصات محله‌ها
def _med(v):
    v = sorted(v)
    return v[len(v) // 2] if v else None


def _offset(key: str, spread=0.0028):
    import hashlib
    h = hashlib.sha1(key.encode()).digest()
    return (h[0] / 255 - 0.5) * 2 * spread, (h[1] / 255 - 0.5) * 2 * spread * 1.25


def place_listings(store) -> dict:
    """مرکز هر محله: میانهٔ مختصات دقیق آگهی‌هایش، وگرنه مختصاتی که از نام محله یافته شده (geo_cache).
    آگهی‌های بدون مختصات دقیق دور مرکز محلهٔ خودشان (حدود ۳۰۰ متر) قرار می‌گیرند، نه پراکنده در کل شهر."""
    import catalog
    rows = store.q("""SELECT id, city_key, district, lat, lng, COALESCE(latlng_exact,0) ex, COALESCE(settlement,'urban') st FROM listings
                      WHERE vertical='estate' AND district IS NOT NULL AND district != ''""")
    rural = rural_districts(store)
    geo = store.get_setting("geo_cache") or {}
    exact: dict = {}
    for r in rows:
        if r["ex"] and r["lat"] and r["lng"]:
            exact.setdefault(f'{r["city_key"]}|{r["district"]}', []).append((r["lat"], r["lng"]))
    centers = {}
    for r in rows:
        k = f'{r["city_key"]}|{r["district"]}'
        if k in centers:
            continue
        c = catalog.CITY_BY_KEY.get(r["city_key"])
        pts = exact.get(k)
        if pts:
            centers[k] = [round(_med([p[0] for p in pts]), 5), round(_med([p[1] for p in pts]), 5), "exact"]
        elif isinstance(geo.get(k), dict) and geo[k].get("ll") and geo[k].get("v") == GEO_V:
            centers[k] = [*geo[k]["ll"], "geo"]
        # مرکز دورتر از حدود ۱۳ کیلومتر از مرکز شهر، خطاست
        # محلهٔ شهری: نزدیک مرکز شهر؛ روستا و نواحی حاشیه‌ای شهرستان: تا حدود ۳۵ کیلومتر، در جای واقعی خودش
        lim = (0.32, 0.38) if k in rural else (0.12, 0.14) if k in centers and centers[k][2] == "exact" else (0.065, 0.08)
        if k in centers and c and (abs(centers[k][0] - c["lat"]) > lim[0] or abs(centers[k][1] - c["lng"]) > lim[1]):
            centers.pop(k)
    upd = []
    for r in rows:
        k = f'{r["city_key"]}|{r["district"]}'
        if r["ex"]:
            continue
        if k not in centers:
            # روستا یا ناحیهٔ حاشیه‌ای بی‌مکان: روی نقشه داخل شهر گذاشته نمی‌شود
            if k in rural and r["lat"] is not None:
                upd.append((None, None, r["id"]))
            continue
        dy, dx = _offset(r["id"])
        lat, lng = round(centers[k][0] + dy, 5), round(centers[k][1] + dx, 5)
        if r["lat"] is None or abs((r["lat"] or 0) - lat) > 1e-5 or abs((r["lng"] or 0) - lng) > 1e-5:
            upd.append((lat, lng, r["id"]))
    if upd:
        store.batch("UPDATE listings SET lat=?, lng=? WHERE id=?", upd)
    store.set_setting("district_centers", centers)
    return {"centers": len(centers), "placed": len(upd)}


import threading as _th
GEO_PRIORITY: set = set()     # شهرهایی که کسی همین حالا نقشه‌شان را دیده؛ مکان‌یابی محله‌هایشان جلو می‌افتد
GEO_WAKE = _th.Event()
GEO_V = 2   # نسخهٔ قاعدهٔ مکان‌یابی؛ با تغییرش جست‌وجوهای قبلی دوباره انجام می‌شود


def rural_districts(store) -> set:
    """محله‌هایی که بیشتر آگهی‌هایشان روستایی یا خارج از محدودهٔ شهرند (روستاهای شهرستان، نه محلهٔ شهر)."""
    out = set()
    for r in store.q("""SELECT city_key, district, COUNT(*) n, SUM(COALESCE(settlement,'urban')='rural') rr FROM listings
                        WHERE vertical='estate' AND district IS NOT NULL AND district != '' GROUP BY city_key, district"""):
        if r["rr"] * 2 > r["n"]:
            out.add(f'{r["city_key"]}|{r["district"]}')
    return out


def missing_geo(store, limit=40):
    """محله‌هایی که نه آگهی با مختصات دقیق دارند و نه در ۳۰ روز گذشته جست‌وجوی مکانی شده‌اند."""
    import time
    centers = store.get_setting("district_centers") or {}
    geo = store.get_setting("geo_cache") or {}
    now = time.time()
    out = []
    rows = store.q("""SELECT city_key, district, COUNT(*) n FROM listings WHERE vertical='estate' AND status='active'
                        AND district IS NOT NULL AND district != '' GROUP BY city_key, district ORDER BY n DESC""")
    rows = sorted(rows, key=lambda r: r["city_key"] not in GEO_PRIORITY)
    for r in rows:
        k = f'{r["city_key"]}|{r["district"]}'
        if k in centers or (k in geo and geo[k].get("v") == GEO_V and now - geo[k].get("at", 0) < 30 * 86400):
            continue
        out.append((r["city_key"], r["district"]))
        if len(out) >= limit:
            break
    return out


def geocode_once(store, limit=40, pause=1.2) -> int:
    """نام محله را با Nominatim (OpenStreetMap) به مختصات تبدیل می‌کند؛ فقط درون محدودهٔ شهر. نتیجه (حتی ناموفق) کش می‌شود."""
    import json
    import time
    import urllib.parse
    import urllib.request
    import catalog
    from divar_client import NET, _opener
    todo = missing_geo(store, limit)
    if not todo:
        return 0
    geo = store.get_setting("geo_cache") or {}
    rural = rural_districts(store)
    found = 0
    stats = {**{"found": 0, "notfound": 0, "errors": 0, "last_error": ""}, **(store.get_setting("geo_stats") or {})}
    for city, district in todo:
        c = catalog.CITY_BY_KEY.get(city)
        k = f"{city}|{district}"
        geo[k] = {"at": int(time.time()), "ll": None, "v": GEO_V}
        if not c:
            continue
        r_ = 0.32 if k in rural else 0.065   # روستا: کل شهرستان؛ محلهٔ شهری: فقط محدودهٔ شهر
        vb = f'{c["lng"] - r_ * 1.2},{c["lat"] + r_},{c["lng"] + r_ * 1.2},{c["lat"] - r_}'
        box = (c["lng"] - r_ * 1.2, c["lat"] - r_, c["lng"] + r_ * 1.2, c["lat"] + r_)
        ll, neterr = None, True
        for name in dict.fromkeys([norm(district), " ".join(tokens(district))]):
            ll, err = _nominatim(name, c["name"], vb)
            neterr = neterr and err
            if not ll and err:   # Nominatim در دسترس نیست: Photon (همان دادهٔ OpenStreetMap)
                ll, err2 = _photon(f'{name} {c["name"]}', box)
                neterr = err and err2
            if ll:
                break
        if ll:
            geo[k]["ll"] = ll
            found += 1
            stats["found"] += 1
        elif neterr:
            # خطای شبکه با «پیدا نشد» فرق دارد: فردا دوباره امتحان شود، نه ۳۰ روز بعد
            geo[k]["at"] = int(time.time()) - 29 * 86400
            stats["errors"] += 1
        else:
            stats["notfound"] += 1
        time.sleep(pause)
    stats["at"] = int(time.time())
    if _LAST_ERR["msg"]:
        stats["last_error"] = _LAST_ERR["msg"]
    store.set_setting("geo_stats", stats)
    store.set_setting("geo_cache", geo)
    return found


_LAST_ERR = {"msg": ""}


def _get_json(url, timeout=10):
    import json
    import urllib.request
    from divar_client import NET, _opener
    req = urllib.request.Request(url, headers={"user-agent": "forsatmelk.ir district geocoder (+https://forsatmelk.ir)", "accept-language": "fa"})
    with _opener(NET["proxy"]).open(req, timeout=timeout) as resp:
        return json.loads(resp.read(300_000) or b"null")


def _nominatim(name, city_name, vb):
    """(مختصات یا None، خطای شبکه؟)؛ اول نام محله به‌تنهایی درون کادر شهر، بعد همراه نام شهر."""
    import urllib.parse
    err = True
    for q in (name, f"{name}, {city_name}"):
        url = "https://nominatim.openstreetmap.org/search?" + urllib.parse.urlencode(
            {"q": q, "format": "json", "limit": 1, "countrycodes": "ir", "viewbox": vb, "bounded": 1, "accept-language": "fa"})
        try:
            res = _get_json(url) or []
            err = False
        except Exception as e:  # noqa: BLE001
            _LAST_ERR["msg"] = f"Nominatim: {str(e)[:120]}"
            return None, True
        if res:
            return [round(float(res[0]["lat"]), 5), round(float(res[0]["lon"]), 5)], False
    return None, err


def _photon(q, box):
    import urllib.parse
    url = "https://photon.komoot.io/api/?" + urllib.parse.urlencode({"q": q, "limit": 1, "bbox": ",".join(f"{v:.4f}" for v in box)})
    try:
        res = _get_json(url) or {}
    except Exception as e:  # noqa: BLE001
        _LAST_ERR["msg"] += f" | Photon: {str(e)[:120]}"
        return None, True
    f = (res.get("features") or [])
    if f:
        lng, lat = f[0]["geometry"]["coordinates"][:2]
        return [round(float(lat), 5), round(float(lng), 5)], False
    return None, False
