"""تضمین‌های سرعت: شاخص‌ها، عکس روی دیسک، ارزش‌گذاری بدون بازنویسی بیهوده، نسخهٔ محتوایی فایل‌ها و وزن تصویرها."""
import re
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "server"))

import app as A  # noqa: E402
import sitepage  # noqa: E402
import valuation  # noqa: E402
from store import Store  # noqa: E402

ok = 0


def check(name, cond):
    global ok
    assert cond, name
    ok += 1
    print("✓", name)


tmp = Path(tempfile.mkdtemp())
s = Store(tmp / "ara.db")
now = int(time.time())
rows = [{"id": f"dv-t{i}", "source": "divar", "url": f"https://x/{i}", "title": f"آپارتمان {90 + i % 30} متری", "vertical": "estate", "kind": "apartment",
         "deal": "sale", "city_key": "rasht", "city": "رشت", "province": "gilan", "district": "گلسار", "price": (4_000 + i * 7) * 1_000_000,
         "area": 90 + i % 30, "rooms": 2, "year": 1398, "status": "active", "posted_at": now - i * 60} for i in range(120)]
for r in rows:
    s.upsert(r)
s.build_heavy_indexes()
check("ساخت دوبارهٔ شاخص‌ها کاری ندارد", s.build_heavy_indexes() == 0)

seen = []
q0 = s.q
s.q = lambda sql, *a, **k: (seen.append(sql), q0(sql, *a, **k))[1]
n1 = len(s.search({"limit": 24})["items"])
s.q = q0
plan = " ".join(r[3] for r in s.q("EXPLAIN QUERY PLAN " + seen[0], (24, 0)))
check("فهرست صفحهٔ اول از شاخص می‌خواند و کل جدول را مرتب نمی‌کند", n1 == 24 and "ix_l_live_score" in plan and "TEMP B-TREE" not in plan)
plan = " ".join(r[3] for r in s.q("EXPLAIN QUERY PLAN SELECT city_key, COUNT(*) FROM listings WHERE status='active' AND hidden=0 AND vertical='estate' GROUP BY city_key"))
check("شمارش شهرها بدون خواندن جدول", "COVERING INDEX" in plan)

first = valuation.recompute(s)
one = [dict(r) for r in s.q("SELECT id,label,score,discount,val_sig FROM listings ORDER BY id")]
second = valuation.recompute(s)
two = [dict(r) for r in s.q("SELECT id,label,score,discount,val_sig FROM listings ORDER BY id")]
print("  نوشته‌شده:", (s.get_setting("valuation_info") or {}).get("written"), "از", len(rows))
check("نتیجهٔ ارزش‌گذاری دوم عین اولی است", one == two)
check("بار دوم تقریباً چیزی دوباره نوشته نمی‌شود", (s.get_setting("valuation_info") or {})["written"] <= len(rows) * 0.05)
s.upsert({**rows[5], "price": 1_500_000_000})
check("آگهی تغییرکرده نشان ارزش‌گذاری را از دست می‌دهد", s.q("SELECT val_sig FROM listings WHERE id='dv-t5'")[0][0] is None)

snap = tmp / "snapshot.pkl"
sitepage._CACHE.clear()
sitepage.cached("stats", 60, lambda: {"n": 7})
sitepage.cached("home-html", 60, lambda: "x")
sitepage.snapshot_save(snap)
sitepage._CACHE.clear()
check("پس از راه‌اندازی دوباره نتیجه‌ها از دیسک برمی‌گردند (بدون HTML نسخه‌دار)", sitepage.snapshot_load(snap) == 1 and "home-html" not in sitepage._CACHE)
t = time.time()
v = sitepage.cached("stats", 60, lambda: (time.sleep(1), {"n": 8})[1])
check("نخستین بازدیدکننده منتظر محاسبه نمی‌ماند", v == {"n": 7} and time.time() - t < 0.3)
snap.write_bytes(b"broken")
sitepage._CACHE.clear()
check("عکس خراب روی دیسک بی‌خطر است", sitepage.snapshot_load(snap) == 0)

h = A.Handler.versioned(b'<script src="/assets/site/js/app.js?v=1"></script>').decode()
check("نسخهٔ فایل از محتوای خودش است", A.Handler.file_tag("assets/site/js/app.js") in h and "?v=1\"" not in h)
css = (ROOT / "assets/site/css/account.css").read_bytes()
m = A.min_css(css)
check("CSS فشرده سالم است", m.count(b"{") == m.count(b"}") and b"/*" not in m and len(m) < len(css))
for n, cap in (("tehran-day.avif", 100), ("tehran-night.avif", 100), ("tehran-day-m.avif", 60), ("tehran-night-m.avif", 60),
               ("tehran-day.webp", 150), ("tehran-night.webp", 150), ("tehran-day-m.webp", 90), ("tehran-night-m.webp", 90),
               ("maket-rangi-day.webp", 80), ("maket-rangi-night.webp", 80), ("nama-day.webp", 120), ("nama-night.webp", 120)):
    check(f"عکس بخش اول {n} سبک است", (ROOT / f"assets/img/hero/{n}").stat().st_size < cap * 1024)

# عکس‌ها یک سال کش می‌شوند؛ نام داخل CSS باید همان نام app.js باشد و نام ماکت سفید قدیمی برنگردد
hero_css = (ROOT / "assets/site/css/main.css").read_text(encoding="utf-8")
check("ماکت رنگی نام تازه دارد", "hero/maket-rangi-day.webp" in hero_css and "hero/maket-day.webp" not in hero_css
      and '"maket-rangi"' in (ROOT / "assets/site/js/app.js").read_text(encoding="utf-8"))

# دکمهٔ «بالای صفحه» یک بار ناخواسته حذف شده بود؛ در صفحهٔ اول و صفحهٔ آسمان باید بماند
for pg in ("index.html", "sky.html"):
    check(f"دکمهٔ بالای صفحه در {pg} هست", 'id="toTop"' in (ROOT / pg).read_text(encoding="utf-8"))

# فیلتر منطقه: با استان(های) انتخابی فقط شهرهای همان‌ها؛ بدون استان همهٔ شهرها
_app = (ROOT / "assets/js/app.js").read_text(encoding="utf-8")
_dat = (ROOT / "assets/site/js/data.js").read_text(encoding="utf-8")
check("صفحهٔ جست‌وجو: هر دو فهرست شهر با استان محدود می‌شود", _app.count("inScope(c.id)") >= 2)
check("صفحهٔ اول و آسمان: یک فیلتر منطقهٔ مشترک", "scope().map" in _dat and all(
    "FM.regionFilter(" in (ROOT / f"assets/site/js/{f}.js").read_text(encoding="utf-8") for f in ("gallery", "sky")))

# یک ساختار: نه انتخاب طراحی، نه لایهٔ موازی، نه دادهٔ ساختگی
front = {p: p.read_text(encoding="utf-8-sig") for p in [*ROOT.glob("*.html"), *(ROOT / "assets/js").glob("*.js"), *(ROOT / "assets/css").glob("*.css"), *(ROOT / "assets/site").rglob("*.*")]}
bad = [p.name for p, t in front.items() if re.search(r"data-design|fmDesign|SAMPLE_LISTINGS|useSamples|name=\"design\"", t)]
check(f"هیچ طراحی دوم یا دادهٔ نمونه‌ای در کد نیست {bad}", not bad)
miss = [f"{p.name}→{u}" for p, t in front.items() if p.suffix == ".html" for u in re.findall(r'(?:src|href)="/?(assets/[^"?]+\.(?:js|css))', t) if not (ROOT / u).exists()]
check(f"همهٔ فایل‌های صفحه‌ها وجود دارند {miss}", not miss)
check("تنظیمات سایت داخل خود صفحه می‌آید", "<!--APP_BOOT-->" in front[ROOT / "app.html"])
import gzip  # noqa: E402
gz = lambda f: len(gzip.compress((ROOT / f).read_bytes()))  # noqa: E731
check("کره بدون کتابخانهٔ سه‌بعدی و سبک است", gz("assets/js/globe.js") < 9000 and not (ROOT / "assets/vendor/globe/three.module.min.js").exists())
for n in ("earth-day", "earth-night", "iran-day", "iran-night"):
    check(f"بافت {n} سبک است", (ROOT / f"assets/vendor/globe/{n}.webp").stat().st_size < 60 * 1024)
libs = [f for f in ("index.html", "sky.html", "account.html", "app.html") if re.search(r"gsap|lenis|ScrollTrigger|three\.module", front[ROOT / f])]
check(f"صفحه‌ها به کتابخانهٔ انیمیشن وابسته نیستند {libs}", not libs)
check("کتابخانهٔ نقشه فقط هنگام نیاز بار می‌شود", 'type="text/lazy-map"' in front[ROOT / "app.html"] and 'rel="lazy-map"' in front[ROOT / "app.html"])
import threading  # noqa: E402
slow = A.App.__new__(A.App)
slow._counts, slow._counts_lock = {"val": None, "at": 0, "took": 0, "busy": False, "done": threading.Event()}, threading.Lock()
slow.COUNTS_WAIT, slow._count_all = 0.2, lambda: time.sleep(1) or {"stats": {"total": 7}, "by_source": {}, "pending_details": 0, "districts": 0}
t0 = time.time()
first = slow.admin_counts()
check("ورود به پنل منتظر شمارش کند نمی‌ماند", time.time() - t0 < 0.8 and first["counting"] and first["stats"]["total"] == 0)
time.sleep(1.2)
check("شمارش پس از آماده شدن دیده می‌شود", slow.admin_counts()["stats"]["total"] == 7 and not slow.admin_counts()["counting"])
cfg_src = (ROOT / "server/app.py").read_text(encoding="utf-8").split("def public_config", 1)[1].split("\ndef ", 1)[0]
check("گزارش سنگین ارزش‌گذاری در تنظیمات عمومی نیست", "valuation_info" not in cfg_src)
print(f"\nهمهٔ {ok} بررسی سرعت گذشت")
