"""بررسی سئوی سایت زنده: داده‌های ساخت‌یافته، سربرگ‌ها و پیوند متعارف صفحه‌های اصلی و نمونه‌ای از نقشهٔ سایت.

    python3 scripts/validate_jsonld.py https://forsatmelk.ir        # ۵ نشانی از هر بخش نقشهٔ سایت
    python3 scripts/validate_jsonld.py https://forsatmelk.ir 20     # ۲۰ نشانی از هر بخش

خروجی صفر یعنی همهٔ صفحه‌ها سالم‌اند؛ در غیر این صورت خطاهای هر صفحه چاپ می‌شود.
"""
import re
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "server"))
import seo_check  # noqa: E402

FIXED = ["/", "/rahnama", "/method", "/about", "/maghale", "/sky.html", "/maghale/asansor-arzesh",
         "/rahnama/melk-arzan", "/rahnama/gheymat-mahalle", "/rahnama/kharid-melk"]


def get(url):
    req = urllib.request.Request(url, headers={"user-agent": "Mozilla/5.0 (compatible; forsatmelk-seo-check)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return 2
    base, per = sys.argv[1].rstrip("/"), int(sys.argv[2]) if len(sys.argv) > 2 else 5
    urls = [base + p for p in FIXED]
    try:
        for part in re.findall(r"<loc>([^<]+)</loc>", get(base + "/sitemap.xml")):
            urls += re.findall(r"<loc>([^<]+)</loc>", get(part))[:per]
    except Exception as e:  # noqa: BLE001
        print("نقشهٔ سایت خوانده نشد:", e)
    urls = list(dict.fromkeys(urls))
    bad = 0
    for u in urls:
        try:
            errs = seo_check.check_page(get(u), base)
        except Exception as e:  # noqa: BLE001
            errs = [f"دریافت نشد: {e}"]
        print(("✔ " if not errs else "✘ ") + u)
        for e in errs:
            print("    - " + e)
        bad += bool(errs)
    print(f"\n{len(urls) - bad} صفحه سالم، {bad} صفحه با خطا")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
