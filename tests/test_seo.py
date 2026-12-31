"""آزمون سئو روی سرور واقعی: هر نوع صفحه (اصلی، شهر، محله، آگهی، راهنماها، مقاله، روش، دربارهٔ ما، آسمان، آسانسور ارزش)
باید داده‌های ساخت‌یافتهٔ معتبر با گراف یکتای سازمان، سربرگ‌های کامل و پیوند متعارف داشته باشد؛ نقشهٔ سایت تاریخ واقعی داشته باشد
و اطلاعات اعتماد فقط وقتی دیده شود که در پنل ثبت شده است (هیچ مقدار ساختگی)."""
import json
import math
import random
import re
import socket
import subprocess
import sys
import tempfile
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "server"))
import features  # noqa: E402
import seo_check  # noqa: E402
import valuation  # noqa: E402
from store import Store  # noqa: E402


def ok(cond, msg):
    if not cond:
        raise SystemExit("✘ " + msg)
    print("✔ " + msg)


data = Path(tempfile.mkdtemp())
st = Store(data / "ara.db")
rnd = random.Random(3)
now_year = features.jalali_year_now()
DIST = {"گلسار": 95e6, "منظریه": 70e6, "معلم": 60e6}
for i in range(150):
    d = rnd.choice(list(DIST))
    area, age = rnd.randint(60, 160), rnd.randint(0, 20)
    ppm = DIST[d] * math.exp(-0.012 * age) * math.exp(rnd.gauss(0, 0.06))
    item = {"id": f"s{i}", "source": "test", "vertical": "estate", "kind": "apartment", "deal": "sale", "title": f"آپارتمان {area} متری",
            "description": "آسانسور دارد. پارکینگ دارد.", "city_key": "rasht", "city_name": "رشت", "province": "gilan", "district": d,
            "price": round(ppm * area / 1e6) * 1e6, "area": area, "rooms": 2, "year": now_year - age, "images": ["a"], "detail_at": 1,
            "posted_at": int(time.time() - rnd.uniform(0, 30) * 86400)}
    item["feat"] = features.extract(item)
    st.upsert(item)
valuation.recompute(st)
# اطلاعات اعتماد: یک صفحهٔ معتبر و یک پیوند نامعتبر (http) که نباید هیچ‌جا بیاید
st.set_setting("owner", {"instagram": "https://instagram.com/forsatmelk_test", "eitaa": "http://eitaa.com/bad", "phone": "021-12345678"})
st.set_setting("telegram", {"token": "1:test", "bot_username": "fm_test_bot"})   # ربات فعال: نشانی‌اش خودکار راه ارتباط می‌شود
st.set_setting("bale", {"token": "", "bot_username": "fm_off_bot"})   # ربات خاموش: نمایش داده نمی‌شود
AD = st.q("SELECT id FROM listings WHERE status='active' ORDER BY score DESC LIMIT 1", one=True)["id"]
del st

s = socket.socket()
s.bind(("127.0.0.1", 0))
PORT = s.getsockname()[1]
s.close()
BASE = f"http://127.0.0.1:{PORT}"
proc = subprocess.Popen([sys.executable, "server/app.py", "--port", str(PORT), "--no-browser", "--data", str(data)], cwd=ROOT,
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def get(path):
    with urllib.request.urlopen(BASE + path, timeout=30) as r:
        return r.status, r.read().decode()


try:
    for _ in range(100):
        try:
            get("/robots.txt")
            break
        except Exception:  # noqa: BLE001
            time.sleep(0.2)
    pages = ["/", "/melk/rasht", "/melk/rasht/" + urllib.parse.quote("گلسار"), f"/ad/{AD}", "/rahnama", "/rahnama/melk-arzan",
             "/rahnama/gheymat-mahalle", "/rahnama/kharid-melk", "/rahnama/rasht", "/maghale", "/method", "/about", "/sky.html",
             "/maghale/asansor-arzesh"]
    arts = re.findall(r'href="(/maghale/[^"#]+)"', get("/maghale")[1])
    pages += [a for a in dict.fromkeys(arts) if a != "/maghale/asansor-arzesh"][:2]
    bad = {}
    for p in pages:
        code, html = get(p)
        errs = seo_check.check_page(html, BASE) if code == 200 else [f"HTTP {code}"]
        if errs:
            bad[p] = errs
    ok(not bad, f"{len(pages)} صفحه: JSON-LD معتبر، گراف سازمان، سربرگ‌های og/twitter و پیوند متعارف"
       + (f" — {json.dumps(bad, ensure_ascii=False)[:1500]}" if bad else ""))

    home = get("/")[1]
    lds = seo_check.blocks(home)
    orgs = [n for b in lds for n in seo_check._nodes(b) if n.get("@type") == "Organization"]
    ok(len(orgs) == 1, "صفحهٔ اصلی فقط یک تعریف سازمان دارد")
    ok(orgs[0].get("sameAs") == ["https://instagram.com/forsatmelk_test", "https://t.me/fm_test_bot"], "sameAs: پیوند https پنل و ربات فعال (پیوند http و ربات خاموش کنار رفتند)")
    ok("telephone" not in orgs[0] and orgs[0]["contactPoint"]["url"] == "https://t.me/fm_test_bot" and orgs[0]["logo"]["width"] == 512, "راه ارتباط سازمان ربات تلگرام است، نه تلفن")
    ok("021-12345678" not in home and "شنبه تا چهارشنبه، ۸ تا ۱۶" in home, "شمارهٔ تلفن هیچ‌جا نمی‌آید؛ ساعت اداری نمایش داده می‌شود")
    ok('class="foot-trust"' in home and "instagram.com/forsatmelk_test" in home and "eitaa.com/bad" not in home, "نوار اعتماد پانویس صفحهٔ اصلی")
    city = get("/melk/rasht")[1]
    ok('class="foot-trust"' in city and 'href="/rahnama/rasht"' in city and 'href="/rahnama/melk-arzan"' in city and 'href="/rahnama"' in city,
       "صفحهٔ شهر: نوار اعتماد و پیوند به راهنمای شهر، راهنماهای موضوعی و صفحهٔ مادر")
    ad = get(f"/ad/{AD}")[1]
    ok('href="/rahnama/kharid-melk"' in ad and 'href="/method"' in ad, "صفحهٔ آگهی فروش: پیوند به چک‌لیست خرید و روش ارزش‌گذاری")
    guide = get("/rahnama/melk-arzan")[1]
    ok('href="/rahnama/gheymat-mahalle"' in guide and 'href="/rahnama/rasht"' in guide, "راهنمای موضوعی: «گام بعدی» به راهنماهای هم‌موضوع و راهنمای شهرها")
    hub = get("/rahnama")[1]
    ok(all(f'href="/rahnama/{g}"' in hub for g in ("melk-arzan", "gheymat-mahalle", "kharid-melk", "ejare", "pish-forosh", "rasht")),
       "صفحهٔ مادر همهٔ راهنماها را دارد")

    rob = get("/robots.txt")[1]
    ok("Disallow: /account.html" in rob and "Disallow: /admin.html" in rob, "robots.txt صفحهٔ حساب و پنل را می‌بندد")
    ok('content="noindex, follow"' in get("/app.html")[1], "پوستهٔ /app.html نمایه نمی‌شود ولی پیوندهایش دنبال می‌شوند")
    sm = get("/sitemap-pages.xml")[1]
    urls = re.findall(r"<url>(.*?)</url>", sm)
    ok(urls and all("<lastmod>" in u for u in urls), f"همهٔ {len(urls)} نشانی نقشهٔ صفحه‌ها تاریخ واقعی (lastmod) دارند")
    ok(f"<loc>{BASE}/rahnama</loc>" in sm, "صفحهٔ مادر راهنماها در نقشهٔ سایت")
    ok("/rahnama" in get("/llms.txt")[1], "صفحهٔ مادر راهنماها در llms.txt")
finally:
    proc.terminate()
    try:
        proc.wait(5)
    except Exception:  # noqa: BLE001
        proc.kill()
print("همهٔ آزمون‌های سئو موفق بود.")
