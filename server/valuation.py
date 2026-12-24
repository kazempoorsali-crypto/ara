"""موتور ارزش‌گذاری فرصت ملک.

مراحل (روی همه آگهی‌های فعال، هر بار از نو):
  ۱. پاک‌سازی: قیمت نمادین، بازارهای جدا (پیش‌فروش، مشارکت، معاوضه، دانگی، هم‌خانه)، آگهی تکراری
  ۲. قیمت محله: میانهٔ لگاریتم «قیمت هر متر» آگهی‌های معتبر هم‌نوع همان محله (دست‌کم ۵ آگهی)؛
     میانهٔ شهر هرگز مبنای فرصت نیست و محلهٔ کم‌آگهی «در انتظار داده» می‌ماند
  ۳. پرت‌یابی مقاوم: فاصله از خط پایه با معیار MAD؛ تشخیص جداگانه اشتباه صفر (۱۰ یا ۱۰۰ برابر)
  ۴. مدل هدونیک با اثر محله (برازش متناوب): قیمت محله میانهٔ «قیمت تعدیل‌شده برای ویژگی‌ها» است، نه میانهٔ خام؛
     پس محله‌ای که آگهی‌هایش بیشتر نوساز یا بزرگ‌اند، خط پایهٔ بادکرده نمی‌گیرد. رگرسیون ریج مقاوم (هوبر) روی
     سن، متراژ (غیرخطی)، طبقه و طبقهٔ بالا بدون آسانسور، پارکینگ، انباری، سند و ...
  ۵. بدون خوداثری: قیمت محلهٔ هر آگهی بدون خود آن آگهی حساب می‌شود (leave-one-out)
  ۶. تأیید دوگانه: برآورد هدونیک با «نزدیک‌ترین آگهی‌های مشابه همان محله» مقایسه می‌شود؛ فرصت فقط وقتی که هر دو روش
     فاصلهٔ کافی نشان دهند و فاصله بیرون از عدم‌قطعیت برآورد (پراکندگی محله + خطای خط پایه) باشد
  ۷. مقاوم در برابر قیمت‌سازی: در ساختن قیمت محله، افزایش قیمتِ بعد از درج آگهی نادیده گرفته می‌شود (قیمت اولیه)
  ۷٫۵. مقاوم در برابر تبانی: آگهی‌های یک فروشنده (همان شماره یا همان متن الگو با اعداد متفاوت) در هر محله روی هم یک رأی
     دارند (وزن ۱/n)؛ پس چند دلال با ده‌ها آگهی گران قیمت محله را بالا نمی‌برند. قیمت محله دست‌کم از ۳ فروشندهٔ مستقل
     ساخته می‌شود و تعداد مؤثر نمونه (برای عدم‌قطعیت) هم از همین وزن‌ها می‌آید
  ۷٫۵٫۱. سازگاری مکانی: قیمت محله با محله‌های مجاور (فاصلهٔ جغرافیایی تا ۴ کیلومتر) و سطح شهر سنجیده می‌شود. فاصلهٔ بیش از
     حد مجاز (پیش‌فرض ۲۵٪ لگاریتمی) فقط به اندازهٔ پشتوانه‌اش پذیرفته می‌شود: هرچه فروشندهٔ مستقل کمتری آن را بسازند،
     مازاد بیشتری به سمت مجاورها برمی‌گردد (اعتبار n²/(n²+K²)). محلهٔ گران واقعی با فروشندگان مستقل زیاد تقریباً دست نمی‌خورد،
     ولی محله‌ای که چند فروشندهٔ هماهنگ قیمتش را بالا برده‌اند، به قیمت مجاورها نزدیک می‌شود و در پنل گزارش می‌شود
  ۷٫۶. پیش‌فروش، بازار جدا با فرمول خودش: مرجع = قیمت منصفانهٔ «همین واحد اگر نوساز و آماده بود» در همان محله (مدل هدونیک
     با سن صفر + مقایسه با نوسازهای مشابه)؛ نسبت قیمت پیش‌فروش به آماده از خود آگهی‌های پیش‌فروش برآورد می‌شود
     (ln نسبت = a + b × ماه‌های باقی‌مانده تا تحویل؛ ماه‌ها از تاریخ تحویل یا درصد پیشرفت متن). اگر محله دست‌کم ۵ پیش‌فروش
     از ۳ فروشنده داشته باشد، a از همان محله می‌آید. عدم‌قطعیت بیشتر و آستانهٔ فرصت ۵ واحد درصد سخت‌تر است
  ۸. سنجش دقت: خطای برآورد هر آگهی بدون خودش (MdAPE) برای هر گروه گزارش می‌شود
  ۹. قیمت منصفانه، بازهٔ آن، درصد زیر/بالای قیمت، اطمینان، امتیاز ۰ تا ۱۰۰ و توضیح اثر هر ویژگی
فقط کتابخانه استاندارد پایتون؛ برای ده‌ها هزار آگهی چند ثانیه طول می‌کشد.
"""
from __future__ import annotations

import bisect
import heapq
import json
import sys
import math
import re
import statistics
import time
import zlib

from catalog import norm
from store import RENT_RATE
from features import LABELS, SIGNAL_TEXT, kind_group, settlement

MIN_DISTRICT = 5       # کمترین آگهی معتبر هم‌نوع در محله تا قیمت محله ساخته و آگهی سنجیده شود
MAD_Z = 3.5            # آستانه پرت مقاوم
MIN_MODEL = 60         # کمترین نمونه برای مدل هدونیک
RIDGE = 2.0
MIN_SELLERS = 3        # کمترین فروشندهٔ مستقل در محله برای ساختن قیمت محله
FP_MIN_LEN = 40        # کمترین طول متن (بدون عدد و فاصله) برای شناسایی متن الگوی تکراری
COMPS_K, COMPS_MIN = 8, 5
SPATIAL_KM, SPATIAL_NB, SPATIAL_K, SPATIAL_SUSPECT = 4.0, 6, 8, 10   # شعاع و تعداد محلهٔ مجاور، و ثابت اعتبار (فروشندهٔ مستقل)
PS_KINDS = ("apartment", "villa", "commercial")  # پیش‌فروش این گروه‌ها با فرمول خودش سنجیده می‌شود
PS_MIN_N, PS_MIN_SLOPE_N = 8, 12   # کمترین آگهی پیش‌فروش برای برآورد نسبت، و برای برآورد شیب زمانی از داده
PS_RATIO_CLIP, PS_SLOPE_CLIP = (-0.45, 0.10), (-0.03, 0.0)   # نزدیک‌ترین آگهی‌های مشابه همان محله برای تأیید برآورد
LN10 = math.log(10)

# آستانه‌ها (قابل تنظیم در پنل): فرصت، فرصت طلایی، مشکوک، و ضریب پراکندگی محله
DEFAULT_THRESHOLDS = {"opp": 0.14, "gold": 0.20, "sus": 0.33, "sus_flagged": 0.22, "disp_k": 1.0,
                      # زمان: آگهی قدیمی‌تر از max_age_days کنار می‌رود؛ وزن هر آگهی با نیمه‌عمر half_life_days کم می‌شود؛
                      # روند ماهانهٔ قیمت از خود داده برآورد می‌شود (trend_fixed خالی) یا مدیر عدد ثابت می‌دهد
                      "max_age_days": 90, "half_life_days": 45, "trend_fixed": None,
                      # پیش‌فروش: تخفیف ماهانهٔ پیش‌فرض تا تحویل وقتی دادهٔ کافی برای برآورد شیب نیست، ماه‌های فرضی وقتی متن چیزی نگفته،
                      # و سخت‌گیری اضافه در آستانهٔ فرصت
                      "spatial_tol": 0.25, "over": 0.30, "presale_monthly": 0.01, "presale_default_months": 18, "presale_extra": 0.05}
MIN_TREND_N = 80          # کمترین آگهی پاک برای برآورد روند قیمت از داده
TREND_CLIP = (-0.03, 0.08)  # بازهٔ مجاز روند ماهانهٔ لگاریتمی
SUS_FLAGS = {"outlier_low", "too_cheap", "cheap_flagged", "scam_text", "ppm_as_total", "zero_typo_low"}
GOLD_MIN_SCORE = 80   # «فرصت طلایی» فقط با امتیاز ۸۰ و بالاتر

FEATURE_SETS = {
    "apartment": ["age", "age2", "floor", "ground", "top", "floor_noelev", "log_area", "log_area2", "rooms_density", "elevator", "parking", "warehouse",
                  "balcony", "deed_single", "renovated", "lobby", "complex", "north", "seaview", "furnished", "units", "agency"],
    "villa": ["age", "age2", "log_area", "log_land", "seaview", "sea_close", "pool", "gated", "duplex", "forest", "deed_single", "furnished", "agency"],
    "land": ["log_area", "deed_single", "residential_use", "frontage", "seaview", "sea_close", "in_city", "agency"],
    "commercial": ["age", "log_area", "ground", "deed_single", "agency"],
}
FLAG_TEXT = {
    "placeholder": "قیمت نمادین یا توافقی", "presale": "پیش‌فروش (بازار جدا)", "partnership": "مشارکت در ساخت",
    "exchange": "معاوضه", "partial": "فروش دانگی", "shared": "اتاق یا هم‌خانه", "duplicate": "آگهی تکراری",
    "outlier_high": "قیمت به‌طور غیرعادی بالا", "outlier_low": "قیمت به‌طور غیرعادی پایین",
    "zero_typo": "احتمال اشتباه در تعداد صفرهای قیمت", "ppm_as_total": "احتمالاً قیمت هر متر به جای قیمت کل درج شده",
    "no_area": "متراژ نامشخص", "stale": "آگهی قدیمی است؛ قیمتش احتمالاً به‌روز نیست", "zero_typo_low": "احتمال جاافتادن صفر در قیمت",
    "too_cheap": "بیش از حد ارزان‌تر از قیمت محله؛ باورپذیر نیست",
    "cheap_flagged": "خیلی ارزان، همراه با نشانهٔ مشکوک در متن آگهی",
    "scam_text": "ارزان، همراه با متن مشکوک",
}


def value_of(l: dict):
    """مقدار قابل‌مقایسه: فروش ← قیمت هر متر؛ رهن و اجاره ← ودیعه معادل هر متر؛ روزانه ← اجاره هر شب."""
    if l["deal"] == "daily":
        return l.get("price") or None
    if not l.get("area") or l["area"] < 15:
        return None
    pp = l.get("pp")
    return pp / l["area"] if pp else None


def design_row(f: dict, kg: str) -> dict:
    """تبدیل ویژگی‌های خام به متغیرهای مدل (None یعنی ناموجود)."""
    age = f.get("age")
    area = f.get("area")
    fl, tot = f.get("floor"), f.get("floors_total")
    sd = f.get("sea_dist")
    x = {
        "age": age, "age2": (age * age / 40) if age is not None else None,
        "floor": min(fl, 15) if fl is not None else None,
        "ground": (1 if fl == 0 else 0) if fl is not None else None,
        "top": (1 if fl and tot and fl == tot and tot > 1 else 0) if fl is not None and tot else None,
        "log_area": math.log(area) if area else None,
        "log_area2": (math.log(area) - math.log(100)) ** 2 if area else None,
        "floor_noelev": (min(fl, 10) if f.get("elevator") == 0 else 0) if fl is not None and f.get("elevator") is not None else None,
        "rooms_density": (f["rooms"] / area * 100) if f.get("rooms") is not None and area else None,
        "log_land": math.log(f["land_area"]) if f.get("land_area") else None,
        "sea_close": (1 if sd <= 500 else 0) if sd is not None else None,
        "parking": min(f["parking"], 2) if f.get("parking") is not None else None,
        "units": min(f["units_per_floor"], 8) if f.get("units_per_floor") else None,
    }
    for k in ("elevator", "warehouse", "balcony", "deed_single", "renovated", "lobby", "complex", "north", "seaview",
              "furnished", "pool", "gated", "duplex", "forest", "residential_use", "frontage", "in_city", "agency"):
        if k not in x:
            x[k] = f.get(k)
    return {k: x.get(k) for k in FEATURE_SETS[kg]}


def ridge(X, y, lam, w=None):
    """حل (XᵀWX + λI)β = XᵀWy با حذف گاوسی (W وزن هر آگهی؛ برای رگرسیون مقاوم)."""
    p = len(X[0])
    A = [[0.0] * p for _ in range(p)]
    b = [0.0] * p
    for n_, (row, yi) in enumerate(zip(X, y)):
        wi = w[n_] if w else 1.0
        for i in range(p):
            ri = row[i] * wi
            if ri == 0:
                continue
            b[i] += ri * yi
            Ai = A[i]
            for j in range(p):
                Ai[j] += ri * row[j]
    for i in range(p):
        A[i][i] += lam
    for c in range(p):
        piv = max(range(c, p), key=lambda r: abs(A[r][c]))
        A[c], A[piv] = A[piv], A[c]
        b[c], b[piv] = b[piv], b[c]
        if abs(A[c][c]) < 1e-12:
            continue
        for r in range(c + 1, p):
            fct = A[r][c] / A[c][c]
            if fct:
                for k in range(c, p):
                    A[r][k] -= fct * A[c][k]
                b[r] -= fct * b[c]
    beta = [0.0] * p
    for i in range(p - 1, -1, -1):
        s = b[i] - sum(A[i][k] * beta[k] for k in range(i + 1, p))
        beta[i] = s / A[i][i] if abs(A[i][i]) > 1e-12 else 0.0
    return beta


def fit_model(rows, kg):
    """rows: [(xdict, residual)] ← مدل استانداردشده با متغیرهای دارای پوشش کافی."""
    feats = [k for k in FEATURE_SETS[kg] if sum(1 for x, _ in rows if x.get(k) is not None) >= max(15, len(rows) * 0.15)]
    if not feats:
        return None
    stats_ = {}
    for k in feats:
        vals = [x[k] for x, _ in rows if x.get(k) is not None]
        mu = statistics.fmean(vals)
        sd = statistics.pstdev(vals) or 1.0
        stats_[k] = (mu, sd)
    X = [[((x[k] if x.get(k) is not None else stats_[k][0]) - stats_[k][0]) / stats_[k][1] for k in feats] for x, _ in rows]
    y = [r for _, r in rows]
    # ریج مقاوم: چند دور بازوزن‌دهی هوبر تا آگهی‌های غیرعادی ضریب‌ها را منحرف نکنند
    w = None
    for _ in range(3):
        beta = ridge(X, y, RIDGE * len(feats), w)
        pred = [sum(b * v for b, v in zip(beta, row)) for row in X]
        res = [a - b for a, b in zip(y, pred)]
        sc = 1.4826 * (_mad(res, _median(res)) or 0.1)
        w = [min(1.0, 1.345 * sc / abs(r)) if r else 1.0 for r in res]
    ss_tot = sum(v * v for v in y) or 1e-9
    ss_res = sum((a - b) ** 2 for a, b in zip(y, pred))
    return {"feats": feats, "stats": stats_, "beta": beta, "r2": max(0.0, 1 - ss_res / ss_tot), "n": len(rows),
            "sd": math.sqrt(ss_res / max(1, len(rows) - len(feats)))}


def apply_model(m, x):
    contrib = {}
    total = 0.0
    for k, b in zip(m["feats"], m["beta"]):
        if x.get(k) is None:
            continue
        mu, sd = m["stats"][k]
        c = b * (x[k] - mu) / sd
        total += c
        contrib[k] = c
    return total, contrib


def _rule_age(a):
    """ضریب عرف بازار برای سن بنا (همان ابزار «تخمین ارزش»): نوساز +۶٪، سپس هر سال حدود ۱٫۲٪ کمتر، حداکثر ۳۵٪."""
    return 0.06 if a <= 2 else max(-0.35, -0.012 * (a - 2))


def guard_effects(model, feat: dict, kg: str, contrib: dict):
    """اثرهای مدل با منطق بازار سازگار می‌شوند (و همین در خود قیمت اعمال می‌شود، نه فقط در نمایش):
    بنای مسن‌تر از میانگین دست‌کم به اندازهٔ عرف بازار ارزان‌تر است؛ طبقهٔ بالا بدون آسانسور جریمه دارد؛
    نداشتن آسانسور، پارکینگ یا سند تک‌برگ هرگز قیمت را بالا نمی‌برد. ← (مجموع اثر، اثرها)"""
    c = dict(contrib)
    age = feat.get("age")
    if age is not None and model and "age" in model["stats"]:
        mu = model["stats"]["age"][0]
        if age > mu:
            floor = math.log(1 + _rule_age(age)) - math.log(1 + _rule_age(max(0.0, mu)))
            if c.get("age", 0) + c.get("age2", 0) > floor:
                c["age"], c["age2"] = floor, 0.0
    fl, el = feat.get("floor"), feat.get("elevator")
    if el == 0:
        if c.get("elevator", 0) > 0:
            c["elevator"] = 0.0
        if kg == "apartment" and fl is not None and fl >= 3:
            rule = math.log(1 - 0.04 * min(8, fl - 2))
            if c.get("elevator", 0) + c.get("floor_noelev", 0) > rule:
                c["elevator"], c["floor_noelev"] = rule, 0.0
    for k in ("parking", "deed_single", "warehouse"):
        if feat.get(k) == 0 and c.get(k, 0) > 0:
            c[k] = 0.0
    return sum(c.values()), c


def _median(vals):
    return statistics.median(vals) if vals else None


def _wmedian(pairs):
    """میانهٔ وزنی: آگهی‌های تازه‌تر وزن بیشتری دارند."""
    if not pairs:
        return None
    pairs = sorted(pairs)
    half, acc = sum(w for _, w in pairs) / 2, 0.0
    for v, w in pairs:
        acc += w
        if acc >= half:
            return v
    return pairs[-1][0]


def _trend(rows):
    """روند ماهانهٔ قیمت: شیب باقی‌ماندهٔ لگاریتمی (نسبت به قیمت محله) بر حسب عمر آگهی.
    آگهی‌ای که m ماه پیش درج شده با قیمت آن روز است؛ اگر بازار ماهانه b رشد کند، باقی‌مانده‌اش حدود −b·m است."""
    pts = [(l["_m"], l["_v"] - l["_base"]) for l in rows if l.get("_base") is not None]
    if len(pts) < MIN_TREND_N:
        return None, len(pts)
    mm = sum(m for m, _ in pts) / len(pts)
    var = sum((m - mm) ** 2 for m, _ in pts) / len(pts)
    if var < 0.25:  # عمر آگهی‌ها پراکندگی کافی ندارد (مثلاً همه تازه‌اند)
        return None, len(pts)
    rm = sum(r for _, r in pts) / len(pts)
    slope = sum((m - mm) * (r - rm) for m, r in pts) / len(pts) / var
    return max(TREND_CLIP[0], min(TREND_CLIP[1], -slope)), len(pts)


def _dist(a, b):
    """فاصلهٔ شباهت دو آگهی هم‌محله (کوچک‌تر = شبیه‌تر)؛ ویژگی ناموجود جریمهٔ ثابت دارد."""
    fa_, fb = a.get("feat") or {}, b.get("feat") or {}
    d = 0.0
    for k, scale in (("area", None), ("age", 8.0), ("floor", 3.0), ("rooms", 1.0)):
        x, y = (a.get("area"), b.get("area")) if k == "area" else (fa_.get(k), fb.get(k))
        if x is None or y is None:
            d += 0.5
        elif k == "area":
            d += abs(math.log(max(x, 1) / max(y, 1))) / 0.25 if x and y else 0.5
        else:
            d += abs(x - y) / scale
    for k in ("elevator", "parking"):
        x, y = fa_.get(k), fb.get(k)
        d += 0.25 if x is None or y is None else (0.6 if bool(x) != bool(y) else 0.0)
    return d


_FP_STRIP = re.compile(r"[\s\d۰-۹٠-٩\W_]+")


def seller_key(l: dict) -> str:
    """شناسهٔ فروشنده برای کشف آگهی‌های هم‌منشأ: شمارهٔ تماس، وگرنه متن آگهی بدون عدد و نشانه (متن الگوی دلال)."""
    ph = re.sub(r"\D", "", str(l.get("phone") or ""))[-10:]
    if len(ph) >= 8:
        return "p:" + ph
    t = _FP_STRIP.sub("", norm(l.get("description") or ""))
    if len(t) >= FP_MIN_LEN:
        return "t:" + t[:90]
    return "i:" + str(l.get("id"))


def _seller_weights(items):
    """وزن ۱/n برای n آگهی یک فروشنده در یک محله؛ مجموع وزن هر فروشنده = ۱."""
    cnt = {}
    for l in items:
        l["_sk"] = l.get("_sk0") or seller_key(l)
        k = (l["city_key"], l["_district"], l["_sk"])
        cnt[k] = cnt.get(k, 0) + 1
    for l in items:
        l["_cf"] = 1.0 / cnt[(l["city_key"], l["_district"], l["_sk"])]
        l["_wb"] = l["_w"] * l["_cf"]


def _mad(vals, med):
    return statistics.median([abs(v - med) for v in vals]) if vals else 0


def _km(a, b):
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2 - la1) / 2) ** 2 + math.cos(la1) * math.cos(la2) * math.sin((lo2 - lo1) / 2) ** 2
    return 12742 * math.asin(math.sqrt(min(1.0, h)))


def _spatial(members, dbase, tol):
    """تعدیل مکانی قیمت محله: مازاد فاصله با مجاورها (بیش از tol) به نسبت کم‌پشتوانه بودن به سمت مجاورها برمی‌گردد.
    خروجی: {کلید محله: (جابه‌جایی لگاریتمی، مرجع مجاور، تعداد فروشندهٔ مستقل، فاصلهٔ خام)}"""
    info = {}
    for k, ls in members.items():
        pts = [(l["lat"], l["lng"]) for l in ls if l.get("lat") and l.get("lng")]
        sellers = len({l["_sk"] for l in ls})
        info[k] = {"c": (statistics.median(p[0] for p in pts), statistics.median(p[1] for p in pts)) if len(pts) >= 3 else None, "n": sellers}
    city_ref = {}
    for (ck, _), v in dbase.items():
        city_ref.setdefault(ck, []).append(v)
    out = {}
    for k, base in dbase.items():
        me = info[k]
        if base is None:
            continue
        nb = []
        if me["c"]:
            for k2, b2 in dbase.items():
                if k2 == k or b2 is None or not info[k2]["c"]:
                    continue
                d = _km(me["c"], info[k2]["c"])
                if d <= SPATIAL_KM:
                    nb.append((d, b2, info[k2]["n"]))
            nb = sorted(nb)[:SPATIAL_NB]
        if len(nb) >= 2:
            ref = _wmedian([(b2, n2 / (1 + d)) for d, b2, n2 in nb])
        else:  # مختصات کافی نیست: مقایسه با میانهٔ محله‌های همان شهر (اگر دست‌کم ۳ محلهٔ دیگر باشد)
            others = [v for (ck, d2), v in dbase.items() if ck == k[0] and (ck, d2) != k and v is not None]
            if len(others) < 3:
                continue
            ref = statistics.median(others)
            tol_k = tol * 2  # سطح شهر ناهمگن‌تر از مجاورهاست؛ حد مجاز دو برابر
        gap = base - ref
        t = tol if len(nb) >= 2 else tol_k
        excess = gap - max(-t, min(t, gap))
        if excess:
            cred = me["n"] ** 2 / (me["n"] ** 2 + SPATIAL_K ** 2)  # کم‌فروشنده: پشتوانهٔ کم؛ پرفروشنده: تقریباً کامل
            out[k] = (-(1 - cred) * excess, ref, me["n"], gap)
    return out


def _theil_sen(pts):
    sl = sorted((r2 - r1) / (t2 - t1) for i, (t1, r1) in enumerate(pts) for t2, r2 in pts[i + 1:i + 60] if abs(t2 - t1) >= 3)
    return sl[len(sl) // 2] if sl else None


def _presale_fair(items, deal, th):
    """قیمت منصفانهٔ پیش‌فروش = مرجع نوساز و آماده × نسبت پیش‌فروش (برآورد از داده) با تخفیف زمان تا تحویل."""
    ps = [l for l in items if l["_presale"] and l.get("_fair_v") and l["_v"] is not None]
    if not ps:
        return
    dm = float(th.get("presale_default_months") or 18)
    for l in ps:
        f = l.get("feat") or {}
        t = f.get("ps_months")
        if t is None and f.get("ps_progress") is not None:
            t = round((1 - f["ps_progress"]) * 24)  # ساخت عادی حدود دو سال؛ از پیشرفت باقی‌مانده
        l["_ps_assumed"] = t is None
        l["_T"] = float(dm if t is None else t)
        l["_ref"] = math.log(l["_fair_v"])  # قیمت هر متر همین واحد اگر نوساز و آماده بود
        l["_rps"] = l["_v"] - l["_ref"]     # ln نسبت پیش‌فروش به آماده (با قیمت روز)
    clean = [l for l in ps if not l["_flags"]]
    pts = sorted((l["_T"], l["_rps"]) for l in clean if not l["_ps_assumed"])
    b, src = None, "پیش‌فرض پنل"
    if len(pts) >= PS_MIN_SLOPE_N and statistics.pvariance([t for t, _ in pts]) >= 16:
        est = _theil_sen(pts)
        if est is not None:
            b, src = max(PS_SLOPE_CLIP[0], min(PS_SLOPE_CLIP[1], est)), "برآورد از داده"
    if b is None:
        b = -float(th.get("presale_monthly") or 0.0)
    a_all = _wmedian([(l["_rps"] - b * l["_T"], l["_wb"]) for l in clean]) if len(clean) >= PS_MIN_N else None
    a_all = max(PS_RATIO_CLIP[0], min(PS_RATIO_CLIP[1], a_all)) if a_all is not None else 0.0
    res = [l["_rps"] - b * l["_T"] - a_all for l in clean]
    sig = max(0.08, 1.4826 * _mad(res, _median(res))) if len(res) >= PS_MIN_N else 0.18
    by_d = {}
    for l in clean:
        by_d.setdefault((l["city_key"], l["_district"]), []).append(l)
    for l in ps:
        others = [m for m in by_d.get((l["city_key"], l["_district"]), []) if m is not l and m["_sk"] != l["_sk"]]
        scope = "محله"
        if len(others) >= MIN_DISTRICT - 1 and len({m["_sk"] for m in others}) >= MIN_SELLERS:
            a = _wmedian([(m["_rps"] - b * m["_T"], m["_wb"]) for m in others])
            a = max(PS_RATIO_CLIP[0], min(PS_RATIO_CLIP[1], a))
            n_ps = len(others)
        else:
            a, n_ps, scope = a_all, len(clean), "استان" if len(clean) >= PS_MIN_N else "بدون دادهٔ کافی؛ فقط تخفیف زمان"
        ratio = a + b * l["_T"]
        fair_log = l["_ref"] + ratio
        l["_fair_v"] = math.exp(fair_log)
        l["_fair"] = l["_fair_v"] if deal == "daily" else l["_fair_v"] * l["area"]
        l["_r"] = l["_vraw"] - fair_log
        se_ref = 1.2533 * 0.12 / math.sqrt(max(1.0, l.get("_neff") or 1.0))
        se_ps = 1.2533 * sig / math.sqrt(max(1.0, n_ps))
        l["_sigma"] = sig
        l["_unc"] = math.sqrt(sig * sig + se_ref * se_ref + se_ps * se_ps)
        l["_disc_comp"] = None  # آگهی‌های آمادهٔ همسایه برای پیش‌فروش مقایسهٔ مستقیم نیستند
        l["_comp_v"] = None
        f = l.get("feat") or {}
        l["_ps"] = {"new_ppm": round(math.exp(l["_ref"])), "ratio": round(math.exp(ratio) - 1, 3), "months": round(l["_T"]),
                    "months_assumed": l["_ps_assumed"], "progress": f.get("ps_progress"), "installments": bool(f.get("ps_installments")),
                    "n": n_ps, "scope": scope, "slope": round(b, 4), "slope_source": src}


class _Rec:
    """یک آگهی در بازمحاسبه با همان رابط دیکشنری (l["x"]، l.get، l["x"] = …، {**l}) ولی با __slots__:
    حدود یک‌چهارم حافظهٔ یک dict با ده‌ها کلید. برای ~۵۰۰ هزار آگهی چند صد مگابایت کمتر.
    کلیدی که در فهرست نیست در __dict__ اختیاری می‌نشیند، پس هیچ کلید تازه‌ای خطا نمی‌دهد."""
    __slots__ = ("_T", "_adj", "_age", "_b", "_base", "_cf", "_cmed", "_cn", "_comp_n", "_comp_v", "_contrib", "_deed_weak", "_disagree", "_disc", "_disc_comp", "_disc_nb", "_district", "_dn", "_fair", "_fair_v", "_flags", "_kg", "_label", "_m", "_model", "_nbref", "_near_sus", "_neff", "_presale", "_ps", "_ps_assumed", "_r", "_rank", "_rank_n", "_ref", "_rps", "_sellers", "_settle", "_sigma", "_sk", "_sk0", "_spatial", "_unc", "_unknown", "_v", "_vb", "_vraw", "_w", "_wb", "_wide", "_x", "area", "city_key", "deal", "district", "feat", "first_seen", "id", "kind", "label", "lat", "lng", "n_images", "negotiable", "posted_at", "pp", "price", "province", "user_review", "val_sig", "__dict__")

    def __getitem__(self, k):
        try:
            return getattr(self, k)
        except AttributeError:
            raise KeyError(k) from None

    def __setitem__(self, k, v):
        setattr(self, k, v)

    def __delitem__(self, k):
        try:
            delattr(self, k)
        except AttributeError:
            raise KeyError(k) from None

    def __contains__(self, k):
        return hasattr(self, k)

    def get(self, k, default=None):
        return getattr(self, k, default)

    def keys(self):
        ks = [k for k in _Rec.__slots__ if k != "__dict__" and hasattr(self, k)]
        return ks + list(self.__dict__)


_INTERN = ("deal", "kind", "province", "city_key", "district", "label")


def _mem_log(stage, n):
    """گزارش اوج حافظهٔ فرایند بازمحاسبه در لاگ سرویس (برای پایش مصرف روی سرور)."""
    try:
        import resource
        print(f"[valuation] {stage}: rows={n} peak_rss={resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024}MB", flush=True)
    except Exception:  # noqa: BLE001
        pass


VAL_COLS = ", ".join((
    "id", "deal", "kind", "province", "city_key", "district", "price", "pp", "area", "negotiable",
    "phone", "title", "description", "lat", "lng", "feat", "posted_at", "first_seen", "user_review", "label", "val_sig",
))

FEAT_VERSION = 2  # با هر بهبود استخراج ویژگی (سن از متن، سند براتی، …) یک واحد بالا می‌رود تا آگهی‌های موجود هم بازخوانی شوند


def refresh_features(store):
    """بازخوانی یک‌بارهٔ ویژگی‌های آگهی‌های موجود با قاعده‌های تازهٔ استخراج (در فرایند بازمحاسبه، نه سرور وب)."""
    import features
    if (store.get_setting("feat_version") or 0) >= FEAT_VERSION:
        return
    rows = store.q("SELECT * FROM listings WHERE status='active'")
    ups = []
    for r in rows:
        d = store.row_to_dict(r)
        old = d.get("feat") or {}
        try:
            new = features.extract(d)
        except Exception:  # noqa: BLE001
            continue
        ups.append((json.dumps({**old, **{k: v for k, v in new.items() if v is not None or k not in old}}, ensure_ascii=False), d["id"]))
    store.batch("UPDATE listings SET feat=? WHERE id=?", ups)   # ۱۰۰ ردیف در هر تراکنش با مکث کوتاه
    store.set_setting("feat_version", FEAT_VERSION)


def recompute(store, thresholds: dict | None = None) -> dict:
    t0 = time.time()
    try:
        refresh_features(store)
    except Exception:  # noqa: BLE001
        import traceback; traceback.print_exc()
    th = {**DEFAULT_THRESHOLDS, **(thresholds or {})}
    try:  # محله‌ها پیش از هر چیز مرتب می‌شوند: بی‌معناها حذف، شکل‌های یک نام یکی، بی‌محله‌ها از روی متن
        from districts import fix_districts, place_listings
        fix_districts(store)
        place_listings(store)
    except Exception:  # noqa: BLE001
        import traceback; traceback.print_exc()
    # فقط ستون‌هایی که این محاسبه لازم دارد؛ SELECT * با explain/attributes/images پارس‌شده برای ~۵۰۰ هزار آگهی
    # بیش از ۲ گیگابایت حافظه می‌گرفت و کل سرویس را زیر سقف cgroup قفل می‌کرد. از تصاویر فقط تعدادشان لازم است.
    rows = []
    for r in store.q(f"SELECT {VAL_COLS}, CASE WHEN json_valid(images) THEN json_array_length(images) ELSE 0 END AS n_images "
                     "FROM listings WHERE status='active' AND vertical='estate'"):
        try:
            feat = json.loads(r["feat"]) if r["feat"] else {}
        except (TypeError, json.JSONDecodeError):
            feat = {}
        d = _Rec()
        for k in r.keys():
            if k in ("title", "description", "phone", "feat"):
                continue
            v = r[k]
            d[k] = sys.intern(v) if k in _INTERN and isinstance(v, str) else v
        d["feat"] = feat
        # متن‌ها فقط برای برچسب سکونتگاه و شناسهٔ فروشنده لازم‌اند: همین‌جا حساب می‌شوند و در رکورد نمی‌مانند
        st = settlement(r["title"], r["description"], r["district"], feat)
        d["_settle"] = sys.intern(st) if isinstance(st, str) else st
        d["_sk0"] = seller_key({"phone": r["phone"], "description": r["description"], "id": r["id"]})
        rows.append(d)
    _mem_log("loaded", len(rows))
    now = time.time()
    disp: dict = {}
    for l in rows:
        l["_kg"] = kind_group(l.get("kind"))
        l["_flags"] = list((l.get("feat") or {}).get("market_flags", []))
        l["_presale"] = "presale" in l["_flags"] and l["_kg"] in PS_KINDS and l["deal"] == "sale"
        if l["_presale"]:
            l["_flags"].remove("presale")
        l["_district"] = norm(l.get("district") or "").replace(" ", "") or None
        if l["_district"]:
            disp.setdefault(l["_district"], {}).setdefault(l["district"], 0)
            disp[l["_district"]][l["district"]] += 1
        v = value_of(l)
        l["_v"] = math.log(v) if v and v > 0 else None
        l["_vraw"] = l["_v"]
        # عمر آگهی از زمان درج در منبع (یا اولین باری که دیده شد)
        l["_age"] = max(0.0, (now - (l.get("posted_at") or l.get("first_seen") or now)) / 86400)
        l["_m"] = l["_age"] / 30
        l["_w"] = 0.5 ** (l["_age"] / max(1.0, float(th["half_life_days"] or 45)))
        if th.get("max_age_days") and l["_age"] > float(th["max_age_days"]):
            l["_flags"].append("stale")
        if l.get("negotiable") or (l.get("pp") or 0) < (5e4 if l["deal"] == "daily" else 1e6):
            l["_flags"].append("placeholder")
        elif l["deal"] != "daily" and not l.get("area"):
            l["_flags"].append("no_area")
        if l["deal"] == "sale" and l.get("pp") and l.get("area") and l["_kg"] in ("apartment", "villa"):
            ppm_raw = l["pp"] / max(1, l["area"])
            if l["pp"] < 8e8 or ppm_raw < 1.2e7 or (l["area"] >= 150 and l["pp"] < 2.2e9):
                l["_flags"].append("ppm_as_total")  # کل قیمت کمتر از ۲۰۰ میلیون برای خانه = احتمالاً قیمت هر متر

    # آگهی تکراری: همان شهر، نوع، معامله، متراژ و قیمت
    seen = {}
    for l in sorted(rows, key=lambda l: (-(l.get("n_images") or 0), l.get("first_seen") or 0)):
        if l["_v"] is None:
            continue
        key = (l["city_key"], l["_kg"], l["deal"], l.get("area"), round((l.get("pp") or 0) / 1e6))
        if key in seen:
            l["_flags"].append("duplicate")
        else:
            seen[key] = l["id"]

    overrides = set(store.get_setting("overrides") or [])  # آگهی‌هایی که مدیر دستی تأیید کرده
    for l in rows:
        if l["id"] in overrides:
            l["_flags"] = []
    usable = lambda l: l["_v"] is not None and not l["_flags"] and not l["_presale"]
    groups: dict = {}
    for l in rows:
        groups.setdefault((l["province"], l["_kg"], l["deal"]), []).append(l)

    market = []
    models_info = []
    estimator = {}   # ضریب‌های مدل و قیمت پایهٔ محله‌ها برای ابزار «تخمین ارزش» (فروش)
    trends = []
    accuracy = []
    anomalies = []  # محله‌هایی که قیمتشان با مجاورها نمی‌خواند (احتمال تبانی یا دادهٔ کم)
    # قیمت اولیهٔ هر آگهی (نخستین ردیف تاریخچه) برای خنثی کردن افزایش قیمت پس از درج
    first_pp = {}
    deal_of = {l["id"]: l["deal"] for l in rows}
    for r in store.q("SELECT listing_id, price, deposit, rent, MIN(at) FROM price_history GROUP BY listing_id"):
        dl = deal_of.get(r["listing_id"])
        if not dl:
            continue
        v = ((r["deposit"] or 0) + (r["rent"] or 0) / RENT_RATE) if dl == "rent" and (r["deposit"] is not None or r["rent"] is not None) else r["price"]
        if v:
            first_pp[r["listing_id"]] = v
    for (prov, kg, deal), items in groups.items():
        _seller_weights(items)
        # دو دور: خط پایه ← پرت‌یابی ← خط پایه دوباره بدون پرت‌ها
        for _round in range(2):
            clean = [l for l in items if usable(l)]
            prov_med = _median([l["_v"] for l in clean])
            if prov_med is None:
                break
            city_vals, dist_vals = {}, {}
            for l in clean:
                city_vals.setdefault(l["city_key"], []).append(l["_v"])
                if l["_district"]:
                    dist_vals.setdefault((l["city_key"], l["_district"]), []).append((l["_v"], l["_wb"], l["_sk"]))
            city_med = {ck: _median(v) for ck, v in city_vals.items()}
            for l in items:
                # قیمت محله فقط از آگهی‌های همان محله؛ هیچ انقباضی به سمت میانهٔ شهر نیست
                dv = dist_vals.get((l["city_key"], l["_district"])) if l["_district"] else None
                dn = len(dv) if dv else 0
                ns = len({t[2] for t in dv}) if dv else 0
                l["_base"] = _wmedian([(v, w) for v, w, _ in dv]) if dn >= MIN_DISTRICT and ns >= MIN_SELLERS else None
                l["_dn"], l["_cn"] = dn, len(city_vals.get(l["city_key"], []))
                l["_cmed"] = city_med.get(l["city_key"], prov_med)
            if _round == 0:
                res = [l["_v"] - l["_base"] for l in clean if l["_base"] is not None]
                med = _median(res) or 0
                mad = _mad(res, med) or 0.15
                for l in items:
                    if l["_v"] is None or "placeholder" in l["_flags"] or l["id"] in overrides or l["_presale"]:
                        continue
                    if l["_base"] is not None:
                        r = l["_v"] - l["_base"]
                        z = 0.6745 * (r - med) / mad
                        typo = min(abs(r - LN10), abs(r + LN10), abs(r - 2 * LN10), abs(r + 2 * LN10)) < 0.55 or r < -1.1
                        if abs(z) > MAD_Z:
                            if typo:
                                l["_flags"].append("zero_typo" if r > 0 else "zero_typo_low")
                            elif z > 0 or l["_v"] - l["_cmed"] < -0.10:
                                # پرت پایین فقط اگر از سطح شهر هم پایین‌تر باشد؛ آگهی هم‌قیمت شهر در محله‌ای که قیمتش (شاید با تبانی)
                                # بالا رفته، «مشکوک» نمی‌شود و با قاعدهٔ سازگاری مکانی سنجیده می‌شود
                                l["_flags"].append("outlier_high" if z > 0 else "outlier_low")
                    else:
                        # محلهٔ کم‌آگهی: فقط خطای آشکار ورود داده (۱۰ یا ۱۰۰ برابر) پاک‌سازی می‌شود، بدون سنجش فرصت
                        r = l["_v"] - l["_cmed"]
                        if abs(r) > 1.6 and min(abs(r - LN10), abs(r + LN10), abs(r - 2 * LN10), abs(r + 2 * LN10)) < 0.35:
                            l["_flags"].append("zero_typo" if r > 0 else "zero_typo_low")
                # روند قیمت: همهٔ قیمت‌ها به «قیمت امروز» برده می‌شوند تا آگهی دو ماه پیش میانهٔ محله را پایین نکشد
                est, tn = _trend([l for l in items if usable(l)])
                b = est if th.get("trend_fixed") in (None, "") else float(th["trend_fixed"])
                b = b or 0.0
                trends.append({"scope": prov, "kind": kg, "deal": deal, "monthly": round(b, 4), "n": tn,
                               "source": "ثابت (پنل)" if th.get("trend_fixed") not in (None, "") else "برآورد از داده" if est is not None else "دادهٔ کافی نیست؛ صفر"})
                for l in items:
                    if l["_vraw"] is not None:
                        l["_v"] = l["_vraw"] + b * l["_m"]
                    l["_b"] = b

        # ---- مدل هدونیک با اثر محله (برازش متناوب) ----
        # مقدار مبنا برای ساختن قیمت محله: افزایش قیمتِ پس از درج آگهی نادیده گرفته می‌شود (ضد قیمت‌سازی)
        for l in items:
            l["_vb"] = None
            if l["_v"] is not None:
                fp = first_pp.get(l["id"])
                up = math.log(l["pp"] / fp) if fp and l.get("pp") and l["pp"] > fp else 0.0
                l["_vb"] = l["_v"] - up
                # پیش‌فروش: مرجعش همین واحد در حالت نوساز و آماده است
                l["_x"] = design_row({**(l.get("feat") or {}), "age": 0} if l["_presale"] else (l.get("feat") or {}), kg)
        members = {}
        for l in items:
            # آگهی‌ای که کاربران گزارش کرده‌اند و در حال بررسی است، در ساختن قیمت محله برای دیگران شرکت نمی‌کند
            if usable(l) and l.get("_base") is not None and not l.get("user_review"):
                members.setdefault((l["city_key"], l["_district"]), []).append(l)
        clean = [l for ls in members.values() for l in ls]
        for l in items:
            l["_adj"] = 0.0
        prov_model, city_models = None, {}
        for _it in range(3):
            # قیمت محله = میانهٔ وزنی «قیمت تعدیل‌شده برای ویژگی‌ها» (نه میانهٔ خام)
            dbase = {k: _wmedian([(l["_vb"] - l["_adj"], l["_wb"]) for l in ls]) for k, ls in members.items()}
            rows_fit = [(l["_x"], l["_vb"] - dbase[(l["city_key"], l["_district"])]) for l in clean]
            prov_model = fit_model(rows_fit, kg) if len(clean) >= MIN_MODEL else None
            by_city = {}
            for l in clean:
                by_city.setdefault(l["city_key"], []).append(l)
            city_models = {ck: fit_model([(l["_x"], l["_vb"] - dbase[(l["city_key"], l["_district"])]) for l in ls], kg)
                           for ck, ls in by_city.items() if len(ls) >= MIN_MODEL}
            for l in items:
                if l["_v"] is None:
                    continue
                model = city_models.get(l["city_key"]) or prov_model
                l["_adj"] = max(-0.6, min(0.6, guard_effects(model, l.get("feat") or {}, kg, apply_model(model, l["_x"])[1])[0])) if model else 0.0
        dbase = {k: _wmedian([(l["_vb"] - l["_adj"], l["_wb"]) for l in ls]) for k, ls in members.items()}
        spatial = _spatial(members, dbase, float(th.get("spatial_tol") or 0.25))
        if deal == "sale":
            comp = lambda m: {"feats": m["feats"], "beta": [round(b, 5) for b in m["beta"]], "stats": {k: [round(v[0], 4), round(v[1], 4)] for k, v in m["stats"].items()},
                              "n": m["n"], "r2": round(m["r2"], 3)}
            e = estimator.setdefault(kg, {"models": {}, "base": {}})
            if prov_model:
                e["models"]["p:" + prov] = comp(prov_model)
            for ck, m in city_models.items():
                if m:
                    e["models"]["c:" + ck] = comp(m)
            for (ck, dk), v in dbase.items():
                off = (spatial.get((ck, dk)) or (0,))[0]
                e["base"][f"{ck}|{dk}"] = [round(v + off, 5), len(members[(ck, dk)])]
        for (ck, dk), (off, ref, ns, gap) in spatial.items():
            if abs(off) >= 0.03:
                anomalies.append({"city": ck, "district": next(iter(disp.get(dk, {dk: 0}))), "kind": kg, "deal": deal, "gap": round(math.exp(gap) - 1, 3),
                                  "shift": round(math.exp(off) - 1, 3), "sellers": ns})
        if prov_model:
            models_info.append({"scope": prov, "kind": kg, "deal": deal, "n": prov_model["n"], "r2": round(prov_model["r2"], 3),
                                "effects": {LABELS.get(k, k): round(b, 4) for k, b in zip(prov_model["feats"], prov_model["beta"])}})
        for ck, m in city_models.items():
            if m:
                models_info.append({"scope": ck, "kind": kg, "deal": deal, "n": m["n"], "r2": round(m["r2"], 3),
                                    "effects": {LABELS.get(k, k): round(b, 4) for k, b in zip(m["feats"], m["beta"])}})

        acc = []
        mem_ids = {id(l) for l in clean}
        by_area = {k: sorted(ls, key=lambda m: m.get("area") or 0) for k, ls in members.items()}
        for l in items:
            l["_fair"] = None
            key = (l["city_key"], l["_district"])
            ls = members.get(key)
            if not ls or l["_v"] is None:
                l["_base"] = None
                continue
            # بدون خوداثری: قیمت محلهٔ هر آگهی بدون خود آن آگهی
            others = [m for m in ls if m is not l]
            sellers = {m["_sk"] for m in others}
            l["_sellers"] = len(sellers)
            if len(others) < MIN_DISTRICT - 1 or len(sellers - {l["_sk"]}) < MIN_SELLERS:
                l["_base"] = None
                continue
            # آگهی‌های هم‌فروشندهٔ خود این آگهی هم در قیمت محله‌اش نمی‌آیند (فروشنده قیمت خودش را تأیید نکند)
            pairs = [(m["_vb"] - m["_adj"], m["_wb"]) for m in others if m["_sk"] != l["_sk"]]
            is_mem = id(l) in mem_ids
            base = _wmedian(pairs) if is_mem else dbase[key]
            sp = spatial.get(key)
            if sp:  # تعدیل مکانی: محلهٔ ناسازگار با مجاورها و کم‌پشتوانه
                base += sp[0]
                l["_spatial"] = (round(math.exp(sp[0]) - 1, 3), round(math.exp(sp[3]) - 1, 3))
                l["_nbref"] = sp[1] if sp[2] < SPATIAL_SUSPECT else None
            l["_base"] = base
            sw, sw2 = sum(w for _, w in pairs), sum(w * w for _, w in pairs)
            l["_neff"] = (sw * sw / sw2) if sw2 else len(pairs)
            model = city_models.get(l["city_key"]) or prov_model
            adj, contrib = (guard_effects(model, l.get("feat") or {}, kg, apply_model(model, l["_x"])[1]) if model else (0.0, {}))
            adj = max(-0.6, min(0.6, adj))
            hed = base + adj
            # تأیید با نزدیک‌ترین آگهی‌های مشابه همان محله (متراژ، سن، طبقه، خواب، آسانسور)
            pool = others
            if len(others) > 300:  # محلهٔ بزرگ: فقط ۳۰۰ آگهی نزدیک از نظر متراژ نامزد مقایسه‌اند
                arr = by_area[key]
                i = bisect.bisect_left([m.get("area") or 0 for m in arr], l.get("area") or 0)
                pool = [m for m in arr[max(0, i - 150): i + 150] if m is not l]
            comps = heapq.nsmallest(COMPS_K, [m for m in pool if m["_sk"] != l["_sk"]],
                                    key=(lambda m: _dist({**l, "feat": {**(l.get("feat") or {}), "age": 0}}, m)) if l["_presale"] else (lambda m: _dist(l, m)))
            comp = _wmedian([(m["_vb"] - m["_adj"] + adj, m["_cf"] / (1 + _dist(l, m))) for m in comps]) if len(comps) >= COMPS_MIN else None
            # مقایسه با نزدیک‌ترین آگهی‌های واقعاً مشابه (سن، طبقه، آسانسور، متراژ) وزن بیشتری می‌گیرد وقتی ارزان‌تر از مدل است:
            # خانهٔ قدیمی را با میانهٔ محله‌ای که نوسازها بالا برده‌اند گران برآورد نکنیم
            fair_log = hed if comp is None else (0.4 * hed + 0.6 * comp if comp < hed else 0.6 * hed + 0.4 * comp)
            if l.get("_nbref") is not None:  # محلهٔ مشکوک: فرصت باید در برابر قیمت مجاورها هم برقرار باشد
                l["_disc_nb"] = 1 - math.exp(l["_vraw"] - (l["_nbref"] + adj))
            l["_comp_v"] = math.exp(comp) if comp is not None else None
            l["_comp_n"] = len(comps) if comp is not None else 0
            fair_v = math.exp(fair_log)
            l["_fair_v"] = fair_v
            l["_fair"] = fair_v if deal == "daily" else fair_v * l["area"]
            if is_mem:  # خطای برآورد بیرون از نمونه (آگهی در قیمت محلهٔ خودش نیست)
                acc.append(abs(math.exp(l["_v"] - fair_log) - 1))
            merged = {}
            for k, c in contrib.items():  # سن و مجذور سن (و متراژ و مجذورش) یک برچسب دارند
                merged[LABELS.get(k, k)] = merged.get(LABELS.get(k, k), 0) + c
            raw_contrib = sorted(((lab, round(math.exp(c) - 1, 3)) for lab, c in merged.items() if abs(c) >= 0.01),
                                 key=lambda t: -abs(t[1]))[:6]
            l["_contrib"] = raw_contrib   # علامت اثرها در guard_effects درست شده و همان در قیمت آمده است
            l["_model"] = {"n": model["n"], "r2": round(model["r2"], 2)} if model else None
        _presale_fair(items, deal, th)
        if acc:
            acc.sort()
            accuracy.append({"scope": prov, "kind": kg, "deal": deal, "n": len(acc), "mdape": round(acc[len(acc) // 2], 4),
                             "within10": round(sum(1 for e in acc if e <= 0.10) / len(acc), 3),
                             "within20": round(sum(1 for e in acc if e <= 0.20) / len(acc), 3)})

        # پراکندگی عادی قیمت در هر محله پس از تعدیل ویژگی‌ها، و عدم‌قطعیت خط پایه
        res_cell = {}
        for l in items:
            if l.get("_fair_v") and l["_v"] is not None:
                # فاصلهٔ آگهی: قیمت درخواستی خودش در برابر قیمت امروزِ محله برای همین خانه
                l["_r"] = l["_vraw"] - math.log(l["_fair_v"])
                if usable(l):
                    res_cell.setdefault((l["city_key"], l["_district"] or ""), []).append(l["_v"] - math.log(l["_fair_v"]))
        for l in items:
            if l.get("_r") is None or l["_presale"]:
                continue
            rv = res_cell.get((l["city_key"], l["_district"] or ""), [])
            sig = max(0.06, 1.4826 * _mad(rv, _median(rv))) if len(rv) >= 3 else 0.15
            se = 1.2533 * sig / math.sqrt(max(1.0, l.get("_neff") or 1.0))
            l["_sigma"] = sig
            l["_unc"] = math.sqrt(sig * sig + se * se)
            if l.get("_comp_v"):  # فاصلهٔ آگهی از برآورد مقایسه‌ای همسایه‌ها
                cv = l["_comp_v"] if deal == "daily" else l["_comp_v"] * l["area"]
                ask = l.get("price") if deal == "daily" else l.get("pp")
                l["_disc_comp"] = (cv - ask) / cv if cv and ask else None
        # جدول بازار هر محله
        cells = {}
        for l in items:
            if usable(l):
                cells.setdefault((l["city_key"], l["_district"] or ""), []).append(math.exp(l["_v"]))
        for (ck, dist), vals in cells.items():
            vals.sort()
            n = len(vals)
            dname = max(disp[dist].items(), key=lambda t: t[1])[0] if dist else ""
            market.append((ck, dname, kg, deal, n, statistics.median(vals), vals[int(n * 0.25)], vals[min(n - 1, int(n * 0.75))]))

    # برچسب، قاعده‌های مشکوک و امتیاز
    dist_raw = {}
    for l in rows:
        if usable(l) and l.get("_base") is not None:
            dist_raw.setdefault((l["city_key"], l["_district"] or "", l["_kg"], l["deal"]), []).append(math.exp(l["_v"]))
    for l in rows:
        flags = l["_flags"]
        fair = l.get("_fair")
        ask = l.get("price") if l["deal"] == "daily" else l.get("pp")
        l["_disc"] = (fair - ask) / fair if fair and ask else None
        d = l["_disc"]
        sig = (l.get("feat") or {}).get("sus") or []
        if not flags and d is not None and l.get("_base") is not None and l["id"] not in overrides:
            if d >= th["sus"]:
                flags.append("too_cheap")
            elif d >= th["sus_flagged"] and set(sig) & {"fake_photos", "multi_price"}:
                flags.append("cheap_flagged")
            elif d >= th["opp"] and "scam" in sig:
                flags.append("scam_text")
        if flags:
            l["_label"] = "sus" if set(flags) & SUS_FLAGS else "excluded"
        elif d is None or l.get("_base") is None:
            l["_label"] = "pending"
        else:
            # فرصت فقط وقتی: فاصله بیرون از عدم‌قطعیت برآورد (پراکندگی محله + خطای خط پایه) باشد
            # و برآورد مقایسه‌ای نزدیک‌ترین آگهی‌های مشابه هم دست‌کم نیمی از آستانهٔ فرصت را تأیید کند
            outside = -(l.get("_r") or 0) >= th["disp_k"] * (l.get("_unc") or l.get("_sigma") or 0.15)
            dc = l.get("_disc_comp")
            agree = (dc is None or dc >= th["opp"] * 0.75) and (l.get("_disc_nb") is None or l["_disc_nb"] >= th["opp"] * 0.5)
            ok = outside and agree and (not l["_presale"] or d >= th["opp"] + float(th.get("presale_extra") or 0))
            ft = l.get("feat") or {}
            # سند براتی/قول‌نامه‌ای/وکالتی: با آگهی‌های سند‌دار قابل مقایسه نیست؛ «فرصت» اعلام نمی‌شود
            l["_deed_weak"] = ft.get("deed_single") == 0 or "deed_weak" in (ft.get("caution") or [])
            # مشخصات کلیدی ناپیدا (سن بنا، یا آسانسور برای طبقهٔ دوم به بالا): فرصت فقط با فاصلهٔ بیشتر، و هرگز طلایی
            l["_unknown"] = [n for n, miss in (("سن بنا", l["_kg"] == "apartment" and ft.get("age") is None),
                                                ("آسانسور", l["_kg"] == "apartment" and (ft.get("floor") or 0) >= 2 and ft.get("elevator") is None)) if miss]
            if l["_deed_weak"]:
                ok = False
            elif l["_unknown"]:
                ok = ok and d >= th["opp"] + 0.06
            l["_label"] = ("gold" if d >= th["gold"] and ok and not l["_unknown"] else "good" if d >= th["opp"] and ok
                           else "over" if d <= -float(th.get("over") or 0.30) else "high" if d <= -th["opp"] else "fair")
            l["_wide"] = d >= th["opp"] and not ok
            l["_disagree"] = d >= th["opp"] and outside and not agree
    opp_cells = {}
    for l in rows:
        if l["_label"] in ("gold", "good"):
            opp_cells.setdefault((l["city_key"], l["_district"] or "", l["_kg"], l["deal"], l["_presale"]), []).append(l)
    for ls in opp_cells.values():
        ls.sort(key=lambda l: -l["_disc"])
        for i, l in enumerate(ls):
            l["_rank"], l["_rank_n"] = i + 1, len(ls)

    # نتیجه‌ها بسته‌بسته نوشته می‌شوند (نه یک فهرست ۵۰۰ هزارتایی از JSON در حافظه)؛ شمارش‌ها جدا نگه داشته می‌شود
    UPD_SQL = """UPDATE listings SET fair_ppm=?, fair_price=?, discount=?, score=?, confidence=?, explain=?,
                   excluded=?, flags=?, label=?, settlement=?, val_sig=? WHERE id=?"""
    updates = []
    skipped = 0
    cnt = {"excluded": 0, "ranked": 0, "labels": {}}
    for l in rows:
        flags, label, d = l["_flags"], l["_label"], l["_disc"]
        excluded = 1 if flags else 0
        fair = l.get("_fair")
        cn, dn = l.get("_cn", 0), l.get("_dn", 0)
        feat = l.get("feat") or {}
        filled = sum(1 for k in FEATURE_SETS[l["_kg"]] if design_row(feat, l["_kg"]).get(k) is not None) / len(FEATURE_SETS[l["_kg"]])
        ask = l.get("price") if l["deal"] == "daily" else l.get("pp")   # قیمت درخواستی همین آگهی
        sig = feat.get("sus") or []
        conf, score = None, None
        if label in ("gold", "good", "fair", "high", "over"):
            conf = "high" if dn >= 15 and filled >= 0.5 else "medium" if dn >= 8 else "low"
            if l["_age"] > 30:  # قیمت آگهی قدیمی‌تر ممکن است دیگر معتبر نباشد
                conf = {"high": "medium", "medium": "low", "low": "low"}[conf]
            # نوع سند در آگهی گفته نشده: امتیاز کم نمی‌شود، فقط اطمینان یک پله پایین می‌آید
            if label in ("gold", "good") and feat.get("deed_single") is None and conf == "high":
                conf = "medium"
            if label == "gold" and conf == "low":  # فرصت طلایی با اطمینان کم اعلام نمی‌شود
                label = l["_label"] = "good"
            # فاصلهٔ خیلی نزدیک به مرز «مشکوک» باورپذیر نیست: طلایی اعلام نمی‌شود و استعلام لازم است
            l["_near_sus"] = label in ("gold", "good") and d is not None and d >= th["sus"] - 0.05
            if label == "gold" and (l["_near_sus"] or (l.get("n_images") or 0) < 2 or "scam" in sig or "multi_price" in sig):
                label = l["_label"] = "good"
            if label in ("gold", "good"):
                p_rank = (l["_rank_n"] - l["_rank"] + 1) / l["_rank_n"]
                # عمق فاصله تا ۳۰٪ امتیاز می‌گیرد؛ نزدیک آستانهٔ «مشکوک» دوباره کم می‌شود (ارزانیِ بیش از حد باورپذیر نیست)
                peak = min(0.30, th["sus"] - 0.02)
                depth = max(0.0, min(1.0, (d - th["opp"]) / max(0.01, peak - th["opp"])))
                if d > peak:
                    depth *= max(0.4, 1 - (d - peak) / max(0.01, th["sus"] - peak) * 0.6)
                depth *= {"high": 1.0, "medium": 0.9, "low": 0.75}[conf]
                score = round(65 + 35 * (0.5 * p_rank + 0.5 * depth), 1)
            else:
                score = round(max(0.0, min(64.0, 50 + d / th["opp"] * 14)), 1)

            # هماهنگ‌سازی قطعی امتیاز با برچسب (رفع باگ امتیاز ۹۸ با برچسب مناسب)
            if label == "good" and score is not None and score >= 85:
                score = 84.9

            # اثر پارکینگ، آسانسور و سند پیش‌تر در برآورد قیمت منصفانه حساب شده؛ سقف جداگانه‌ای روی امتیاز نیست.
            # برچسب با امتیاز هماهنگ است: «فرصت طلایی» فقط با امتیاز بالا
            if label == "gold" and score < GOLD_MIN_SCORE:
                label = l["_label"] = "good"
        # سود تخمینی خرید به تومان و شاخص اعتبار (فاز ۱ و ۲)
        # محافظه‌کارانه: کران پایین قیمت منصفانه منهای قیمت درخواستی، فقط برای فرصت‌ها
        fair_lo = fair * math.exp(-(l.get("_unc") or 0.15)) if fair else None
        profit = max(0, round(fair_lo - ask)) if label in ("gold", "good") and fair_lo and ask and fair_lo > ask else 0
        t_score = 85
        if "cheap_flagged" in flags or "too_cheap" in flags:
            t_score -= 25
        if not l.get("n_images"):
            t_score -= 15
        if set(sig) & {"fake_photos", "multi_price", "scam"}:
            t_score -= 20
        if feat.get("deed_single") == 1:
            t_score += 10
        if feat.get("renovated") == 1:
            t_score += 4
        trust_score = max(15, min(98, t_score))

        raw = dist_raw.get((l["city_key"], l["_district"] or "", l["_kg"], l["deal"])) or []
        explain = {"estimated_profit": profit, "trust_score": trust_score, "base_ppm": round(math.exp(l["_base"])) if l.get("_base") is not None else None,
                   "district_n": dn, "city_n": cn, "effects": l.get("_contrib", []), "model": l.get("_model"),
                   "flags": [FLAG_TEXT.get(f, f) for f in flags], "filled": round(filled, 2), "label": label,
                   "district_median": round(statistics.median(raw)) if len(raw) >= 3 else None, "district_raw_n": len(raw),
                   "adj": round(l["_fair_v"] / math.exp(l["_base"]) - 1, 3) if l.get("_fair_v") and l.get("_base") is not None else None,
                   "sigma": round(l["_sigma"], 3) if l.get("_sigma") else None, "wide": bool(l.get("_wide")),
                   "unc": round(l["_unc"], 3) if l.get("_unc") else None, "disagree": bool(l.get("_disagree")),
                   "fair_low": round(fair * math.exp(-l["_unc"])) if fair and l.get("_unc") else None,
                   "fair_high": round(fair * math.exp(l["_unc"])) if fair and l.get("_unc") else None,
                   "comp_n": l.get("_comp_n") or 0, "comp_disc": round(l["_disc_comp"], 3) if l.get("_disc_comp") is not None else None,
                   "raised": bool(first_pp.get(l["id"]) and l.get("pp") and l["pp"] > first_pp[l["id"]] * 1.001),
                   "sellers": l.get("_sellers"), "spatial": l.get("_spatial"),
                   "nb_disc": round(l["_disc_nb"], 3) if l.get("_disc_nb") is not None else None, "presale": l.get("_ps"), "rank": l.get("_rank"), "rank_n": l.get("_rank_n"),
                   "age_days": round(l["_age"]), "trend": round(l.get("_b") or 0, 4),
                   "ctx": [SIGNAL_TEXT[k] for k in feat.get("ctx", []) if k in SIGNAL_TEXT],
                   "caution": [SIGNAL_TEXT[k] for k in feat.get("caution", []) if k in SIGNAL_TEXT]
                              + (["چند کاربر این آگهی را گزارش کرده‌اند؛ در حال بررسی"] if l.get("user_review") else [])
                              + (["فاصله با برآورد بازار خیلی زیاد و نزدیک مرز قیمت‌های مشکوک است؛ پیش از هر اقدامی قیمت، سند و واقعی بودن آگهی را استعلام کن"] if l.get("_near_sus") else [])
                              + (["پیش‌فروش: قرارداد رسمی پیش‌فروش ساختمان، پروانهٔ ساخت، بیمهٔ تکمیل پروژه و سابقهٔ سازنده را استعلام کن"] if l["_presale"] else []),
                   "sus": [SIGNAL_TEXT[k] for k in feat.get("sus", []) if k in SIGNAL_TEXT],
                   "deed_weak": bool(l.get("_deed_weak")), "unknown": l.get("_unknown") or [],
                   "comp_v": round(l["_comp_v"]) if l.get("_comp_v") else None}
        cnt["excluded"] += 1 if excluded else 0
        cnt["ranked"] += 1 if score is not None else 0
        cnt["labels"][label] = cnt["labels"].get(label, 0) + 1
        # ردیفی که نتیجه‌اش عملاً همان قبلی است بازنویسی نمی‌شود (هر دور صدها هزار ردیف × چند شاخص، دیسک سرور را
        # دقیقه‌ها اشغال می‌کرد و سایت کند می‌شد). فرصت‌ها با دقت کامل سنجیده می‌شوند، بقیه با گام ۱٪؛ سن آگهی هفتگی.
        opp = label in ("gold", "good")
        sig_v = zlib.crc32(repr((label, conf, excluded, flags, l["_settle"], round(l["_age"] / 7),
                                 round(math.log(l["_fair_v"]), 3 if opp else 2) if l.get("_fair_v") else None,
                                 round(d, 3 if opp else 2) if d is not None else None,
                                 (score, l.get("_rank"), l.get("_rank_n"), profit) if opp else round(score) if score is not None else None,
                                 explain["ctx"], explain["caution"], explain["sus"], explain["deed_weak"], explain["unknown"], explain["raised"])).encode())
        if l.get("val_sig") == sig_v:
            skipped += 1
            continue
        updates.append((round(l["_fair_v"]) if l.get("_fair_v") else None, round(fair) if fair else None,
                        round(d, 4) if d is not None else None, score, conf,
                        json.dumps(explain, ensure_ascii=False), excluded, json.dumps(flags), label,
                        l["_settle"], sig_v, l["id"]))
        if len(updates) >= 5000:
            # نوشتن در بسته‌های کوچک: قفل نوشتن پایگاه داده هر بار فقط کسری از ثانیه گرفته می‌شود و سایت منتظر نمی‌ماند
            store.batch(UPD_SQL, updates)
            updates = []
    store.batch(UPD_SQL, updates)
    _mem_log("written", len(rows) - skipped)
    with store.lock:
        store.db.execute("DELETE FROM market")
        store.db.executemany("INSERT INTO market VALUES(?,?,?,?,?,?,?,?)", market)
        store.db.commit()
    info = {"at": int(time.time()), "listings": len(rows), "excluded": cnt["excluded"],
            "ranked": cnt["ranked"],
            "labels": {k: cnt["labels"].get(k, 0) for k in ("gold", "good", "fair", "high", "over", "pending", "sus", "excluded")},
            "thresholds": th, "trends": trends, "spatial": sorted(anomalies, key=lambda a: -abs(a["shift"]))[:100], "models": models_info, "accuracy": accuracy,
            # پایش اثر سایت بر قیمت‌ها: آگهی‌هایی که پس از درج قیمتشان را بالا برده‌اند
            "raised": {"all": sum(1 for l in rows if first_pp.get(l["id"]) and l.get("pp") and l["pp"] > first_pp[l["id"]] * 1.001),
                       "was_opp": sum(1 for l in rows if l.get("label") in ("gold", "good") and first_pp.get(l["id"]) and l.get("pp")
                                      and l["pp"] > first_pp[l["id"]] * 1.001)},
            "written": len(rows) - skipped, "seconds": round(time.time() - t0, 2)}
    store.set_setting("valuation_info", info)
    store.set_setting("estimator", estimator)
    return info


def evaluate_deal(ad_data, neighborhood_benchmark):
    """
    محاسبه قیمت منصفانه هدونیک، درصد اختلاف، نمره فرصت و سپر ضدطعمه
    """
    area = max(1, ad_data.get('area', 1))
    total_price = ad_data.get('total_price_billion', 0)
    base_price = neighborhood_benchmark.get('base_price_sqm', 150) # میلیون تومان بر متر

    # ۱. قیمت هر متر اعلامی
    listed_sqm = (total_price * 1000) / area

    # ۲. استهلاک سن بنا (میانگین ۲.۱٪ سالانه تا سقف ۴۰٪)
    age = min(30, max(0, ad_data.get('age', 0)))
    depreciation = (age * 2.1) / 100
    fair_sqm = base_price * (1 - min(0.40, depreciation))

    # ۳. ضرایب امکانات کلیدی
    if ad_data.get('has_parking'):
        fair_sqm *= 1.07
    else:
        fair_sqm *= 0.92 # کسری پارکینگ در تهران افت شدید ارزش ایجاد می‌کند

    if ad_data.get('has_elevator'):
        fair_sqm *= 1.05
    if ad_data.get('has_storage'):
        fair_sqm *= 1.02

    fair_sqm = round(fair_sqm, 1)
    fair_total = round((fair_sqm * area) / 1000, 2)

    # ۴. درصد تخفیف نسبت به ارزش کارشناسی
    discount_pct = round(((fair_sqm - listed_sqm) / fair_sqm) * 100, 1) if fair_sqm > 0 else 0

    # ۵. راستی‌آزمایی و ارزیابی ریسک (Anti-Fraud Shield)
    risk_score = 10
    flags = []

    if discount_pct > 42:
        risk_score += 65
        flags.append("هشدار: تخفیف غیرعادی بالای ۴۰٪ (احتمال ۹۰٪ طعمه صوری دلال یا بیعانه جعلی)")
    elif discount_pct > 28:
        risk_score += 25
        flags.append("نیاز به تایید و استعلام سند رسمی تک‌برگ در سامانه کاتب")

    if not ad_data.get('has_document', True):
        risk_score += 35
        flags.append("کسری سند رسمی تک‌برگ (قولنامه‌ای یا وکالتی)")

    # ۶. صدور حکم فرصت (Deal Verdict)
    if discount_pct > 40 and risk_score >= 70:
        verdict = "مشکوک به آگهی صوری/طعمه"
        deal_score = 30
        verdict_color = "red"
    elif discount_pct >= 14 and risk_score < 45:
        verdict = "اکازیون استثنایی"
        deal_score = min(98, int(50 + discount_pct * 1.5))
        verdict_color = "emerald"
    elif discount_pct >= 6:
        verdict = "فرصت خوب سرمایه‌گذاری"
        deal_score = min(80, int(50 + discount_pct * 1.2))
        verdict_color = "teal"
    elif discount_pct < -8:
        verdict = "گران‌تر از ارزش واقعی"
        deal_score = max(5, int(50 + discount_pct))
        verdict_color = "amber"
    else:
        verdict = "قیمت منصفانه عرف بازار"
        deal_score = 50
        verdict_color = "sky"

    profit_billion = max(0, round(fair_total - total_price, 2))

    return {
        "listed_sqm": round(listed_sqm, 1),
        "fair_sqm": fair_sqm,
        "fair_total_billion": fair_total,
        "discount_pct": discount_pct,
        "verdict": verdict,
        "verdict_color": verdict_color,
        "deal_score": deal_score,
        "risk_score": min(100, risk_score),
        "potential_profit_billion": profit_billion,
        "flags": flags
    }


def get_feature_impacts(ad, base_sqm):
    """
    محاسبه صحیح اثرات (رفع باگ نشان دادن +۱۱٪ سبز برای بی‌پارکینگ)
    """
    impacts = []

    # ۱. اثر پارکینگ
    if not ad.get('has_parking', False):
        impacts.append({
            'key': 'parking',
            'title': 'کسری پارکینگ اختصاصی',
            'pct': -11.0,
            'color': 'red',
            'is_positive': False,
            'text': '۱۱٪- کاهش ارزش نسبت به عرف محله'
        })
    else:
        impacts.append({
            'key': 'parking',
            'title': 'دارای پارکینگ اختصاصی',
            'pct': +8.0,
            'color': 'green',
            'is_positive': True,
            'text': '۸٪+ ارزش‌افزوده پارکینگ'
        })

    # ۲. اثر طبقه و آسانسور
    floor = int(ad.get('floor', 1) or 1)
    has_elevator = bool(ad.get('has_elevator', False))
    if not has_elevator and floor >= 2:
        penalty = -6.0 if floor == 2 else -12.0
        impacts.append({
            'key': 'elevator',
            'title': f'طبقه {floor} بدون آسانسور',
            'pct': penalty,
            'color': 'red',
            'is_positive': False,
            'text': f'{abs(penalty)}٪- جریمه تردد طبقه بالا'
        })
    elif has_elevator:
        impacts.append({
            'key': 'elevator',
            'title': 'دارای آسانسور',
            'pct': +4.0,
            'color': 'green',
            'is_positive': True,
            'text': '۴٪+ رفاه آسانسور'
        })

    # ۳. اثر متراژ
    area = float(ad.get('area', 100) or 100)
    if 85 <= area <= 115:
        impacts.append({
            'key': 'area',
            'title': 'خوش‌متراژ (تقاضای بالا)',
            'pct': +2.0,
            'color': 'green',
            'is_positive': True,
            'text': '۲٪+ نقدشوندگی مطلوب'
        })

    return impacts


def evaluate_property_deal(ad, neighborhood_stats):
    """
    محاسبه نمره فرصت و سقف امتیاز (Cap) برای املاک بدون پارکینگ و آسانسور
    """
    area = max(1, float(ad.get('area', 100) or 100))
    price_per_sqm = float(ad.get('price_per_sqm', 0) or 0)
    if price_per_sqm == 0 and ad.get('price'):
        price_per_sqm = (float(ad['price']) * 1000) / area if float(ad['price']) < 1000 else float(ad['price']) / area

    median_sqm = float(neighborhood_stats.get('median_sqm', 68.6) or 68.6)
    min_sqm = float(neighborhood_stats.get('min_sqm', median_sqm * 0.65))
    max_sqm = float(neighborhood_stats.get('max_sqm', median_sqm * 1.35))

    # ۱. محاسبه ارزش عادلانه اختصاصی همین خانه (با کسر امکانات)
    fair_sqm = median_sqm
    if not ad.get('has_parking', False):
        fair_sqm *= 0.89  # ۱۱٪ افت به دلیل نبود پارکینگ
    if not ad.get('has_elevator', False) and int(ad.get('floor', 1) or 1) >= 2:
        fair_sqm *= 0.94  # ۶٪ افت برای طبقه ۲ بدون آسانسور
    if ad.get('document_type') == 'نامشخص' or not ad.get('has_document', True):
        fair_sqm *= 0.92  # ۸٪ افت ریسک سند

    fair_sqm = round(fair_sqm, 1)

    # ۲. درصد فاصله با ارزش کارشناسی واقعی همین ملک
    discount_pct = round(((fair_sqm - price_per_sqm) / fair_sqm) * 100, 1) if fair_sqm > 0 else 0

    # ۳. محاسبه نمره خام
    raw_score = 50 + (discount_pct * 1.3)

    # ۴. قانون قطعی سقف نمره (Score Cap):
    # ملکی که پارکینگ یا آسانسور یا سند رسمی ندارد، هرگز نباید امتیاز بالای ۷۲ بگیرد!
    has_defects = (not ad.get('has_parking', False)) or \
                  (not ad.get('has_elevator', False) and int(ad.get('floor', 1) or 1) >= 2) or \
                  (ad.get('document_type') == 'نامشخص')

    max_allowed = 70 if has_defects else 98
    deal_score = max(10, min(max_allowed, int(raw_score)))

    # ۵. تعیین وضعیت و برچسب
    if discount_pct >= 12 and not has_defects:
        verdict = "فرصت طلایی (اکازیون کامل)"
        state = "opportunity"
        color = "emerald"
    elif discount_pct >= 5 and has_defects:
        verdict = "قیمت مناسب با کسر امکانات"
        state = "opportunity_defective"
        color = "sky"
    elif -6 <= discount_pct < 5:
        verdict = "قیمت منصفانه عرف بازار"
        state = "balanced"
        color = "blue"
    elif discount_pct < -6:
        verdict = "گران‌تر از ارزش واقعی (حباب)"
        state = "overpriced"
        color = "red"
    else:
        verdict = "فرصت خوب سرمایه‌گذاری"
        state = "opportunity"
        color = "teal"

    impacts = get_feature_impacts(ad, median_sqm)

    return {
        'deal_score': deal_score,
        'verdict': verdict,
        'state': state,
        'color': color,
        'price_per_sqm': round(price_per_sqm, 1),
        'fair_sqm': fair_sqm,
        'median_sqm': round(median_sqm, 1),
        'min_sqm': round(min_sqm, 1),
        'max_sqm': round(max_sqm, 1),
        'discount_pct': discount_pct,
        'impacts': impacts
    }
