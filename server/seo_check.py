"""بررسی خودکار سئوی یک صفحهٔ HTML: داده‌های ساخت‌یافته (JSON-LD)، سربرگ‌ها و پیوند متعارف.

هم آزمون‌ها (tests/test_seo.py) و هم بررسی سایت زنده (scripts/validate_jsonld.py) از همین تابع‌ها استفاده می‌کنند.
خروجی هر تابع فهرست خطاهاست؛ فهرست خالی یعنی صفحه سالم است.
"""
from __future__ import annotations

import json
import re

# نوع‌هایی که گوگل برای نتیجهٔ غنی، این فیلدها را لازم یا به‌شدت توصیه‌شده می‌داند
REQUIRED = {
    "Organization": ("name", "url", "logo"),
    "WebSite": ("name", "url", "publisher"),
    "WebPage": ("name", "url"),
    "CollectionPage": ("name", "url"),
    "AboutPage": ("name", "url"),
    "Article": ("headline", "author", "publisher", "image", "mainEntityOfPage"),
    "TechArticle": ("headline", "author", "publisher", "image", "mainEntityOfPage"),
    "BlogPosting": ("headline", "author", "publisher", "image", "mainEntityOfPage"),
    "BreadcrumbList": ("itemListElement",),
    "FAQPage": ("mainEntity",),
    "ItemList": ("itemListElement",),
    "Dataset": ("name", "description", "creator"),
    "RealEstateListing": ("name", "url"),
    "HowTo": ("name", "step"),
}


def blocks(html: str) -> list:
    """همهٔ بلوک‌های JSON-LD صفحه؛ بلوکی که JSON معتبر نیست به شکل خطا برمی‌گردد."""
    out = []
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', html, re.S):
        try:
            out.append(json.loads(m.group(1)))
        except ValueError as e:
            out.append({"__error__": f"JSON نامعتبر: {e}"})
    return out


def _nodes(x):
    """همهٔ گره‌های دارای @type (با گره‌های تودرتو و @graph)."""
    if isinstance(x, dict):
        if "@type" in x:
            yield x
        for v in x.values():
            yield from _nodes(v)
    elif isinstance(x, list):
        for v in x:
            yield from _nodes(v)


def _refs(x):
    """ارجاع‌های خالص {"@id": ...} (بدون نوع)."""
    if isinstance(x, dict):
        if set(x) == {"@id"}:
            yield x
        for v in x.values():
            yield from _refs(v)
    elif isinstance(x, list):
        for v in x:
            yield from _refs(v)


def _empty(x, path="$"):
    """مقدار خالی (رشتهٔ خالی، None، فهرست خالی) هر جای داده: نشانهٔ عدد یا متنی که ساخته نشده است."""
    if x is None or x == "" or x == []:
        yield path
    elif isinstance(x, dict):
        for k, v in x.items():
            yield from _empty(v, f"{path}.{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from _empty(v, f"{path}[{i}]")


def check_ld(items: list, base: str) -> list:
    errs, ids, refs = [], set(), []
    for b in items:
        if "__error__" in b:
            errs.append(b["__error__"])
            continue
        if b.get("@context") != "https://schema.org":
            errs.append(f"@context نادرست: {b.get('@context')}")
        errs += [f"مقدار خالی در {p}" for p in _empty(b)]
        for n in _nodes(b):
            if "@id" in n and len(n) > 1:
                ids.add(n["@id"])
            types = n["@type"] if isinstance(n["@type"], list) else [n["@type"]]
            for t in types:
                errs += [f"{t}: فیلد «{f}» نیست" for f in REQUIRED.get(t, ()) if f not in n]
            if "BreadcrumbList" in types:
                lis = n.get("itemListElement", [])
                if [li.get("position") for li in lis] != list(range(1, len(lis) + 1)):
                    errs.append("BreadcrumbList: شمارهٔ ردیف‌ها پیوسته نیست")
                errs += [f"BreadcrumbList: نشانی نسبی یا بیرونی {li.get('item')}" for li in lis if not str(li.get("item", "")).startswith(base)]
            if "FAQPage" in types:
                errs += ["FAQPage: پرسش بی‌پاسخ" for q in n.get("mainEntity", []) if not (q.get("name") and (q.get("acceptedAnswer") or {}).get("text"))]
            if "Offer" in types and not (n.get("price") and n.get("priceCurrency")):
                errs.append("Offer: قیمت یا واحد پول نیست")
        refs += [r["@id"] for r in _refs(b)]
    errs += [f"ارجاع به @id ناموجود: {r}" for r in refs if r not in ids]
    if not any(n.get("@type") == "Organization" and n.get("@id") for b in items if "__error__" not in b for n in _nodes(b)):
        errs.append("گراف سازمان (Organization با @id) در صفحه نیست")
    return errs


def check_head(html: str) -> list:
    errs = []
    t = re.search(r"<title>(.*?)</title>", html, re.S)
    if not t or not t.group(1).strip():
        errs.append("عنوان خالی")
    elif len(t.group(1)) > 120:
        errs.append(f"عنوان بلند ({len(t.group(1))} نویسه)")
    d = re.search(r'<meta name="description" content="([^"]*)"', html)
    if not d or len(d.group(1)) < 50:
        errs.append("توضیح متا نیست یا کوتاه است")
    c = re.findall(r'<link rel="canonical" href="([^"]+)"', html)
    if len(c) != 1:
        errs.append(f"پیوند متعارف باید یکی باشد ({len(c)} تا)")
    elif not c[0].startswith("http"):
        errs.append("پیوند متعارف نسبی است")
    errs += [f"سربرگ {tag} نیست" for tag in ('property="og:title"', 'property="og:description"', 'property="og:image"',
                                             'name="twitter:card"', 'name="twitter:image"') if tag not in html]
    if len(re.findall(r'<meta name="robots"', html)) > 1:
        errs.append("بیش از یک سربرگ robots")
    return errs


def check_page(html: str, base: str) -> list:
    return check_head(html) + check_ld(blocks(html), base)
