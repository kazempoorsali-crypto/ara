"""لایه ذخیره‌سازی SQLite: آگهی‌ها، تاریخچه قیمت، وضعیت دریافت، تنظیمات و درخواست مشتریان."""
from __future__ import annotations

import json
import queue
import sqlite3
import statistics
import threading
import time
from pathlib import Path

RENT_RATE = 0.03  # تبدیل اجاره ماهانه به ودیعه معادل

SCHEMA = """
CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS listings (
  id TEXT PRIMARY KEY, source TEXT, token TEXT, url TEXT,
  vertical TEXT, category TEXT, kind TEXT, deal TEXT,
  title TEXT, description TEXT,
  city_key TEXT, city_name TEXT, province TEXT, district TEXT,
  price INTEGER, deposit INTEGER, rent INTEGER, negotiable INTEGER DEFAULT 0, pp REAL, ppm REAL,
  area INTEGER, rooms INTEGER, year INTEGER, mileage INTEGER, floor INTEGER,
  brand TEXT, gearbox TEXT, fuel TEXT, color TEXT, body TEXT,
  amenities TEXT, attributes TEXT, images TEXT, image TEXT,
  lat REAL, lng REAL, latlng_exact INTEGER DEFAULT 0,
  seller_type TEXT, time_text TEXT,
  first_seen INTEGER, last_seen INTEGER, detail_at INTEGER, checked_at INTEGER,
  status TEXT DEFAULT 'active', featured INTEGER DEFAULT 0, hidden INTEGER DEFAULT 0,
  price_drop REAL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS ix_l_city ON listings(city_key, vertical, deal);
CREATE INDEX IF NOT EXISTS ix_l_seen ON listings(first_seen);
CREATE INDEX IF NOT EXISTS ix_l_detail ON listings(detail_at);
CREATE TABLE IF NOT EXISTS price_history (listing_id TEXT, at INTEGER, price INTEGER, deposit INTEGER, rent INTEGER);
CREATE INDEX IF NOT EXISTS ix_ph ON price_history(listing_id, at);
CREATE TABLE IF NOT EXISTS feeds (
  city_key TEXT, category TEXT, page INTEGER DEFAULT 0, cursor TEXT, has_next INTEGER DEFAULT 1,
  last_page1 INTEGER DEFAULT 0, pages_done INTEGER DEFAULT 0, items INTEGER DEFAULT 0,
  last_error TEXT, PRIMARY KEY (city_key, category)
);
CREATE TABLE IF NOT EXISTS requests_log (at INTEGER, kind TEXT, ok INTEGER, note TEXT);
CREATE INDEX IF NOT EXISTS ix_rl ON requests_log(at);
CREATE TABLE IF NOT EXISTS market (city_key TEXT, district TEXT, kind TEXT, deal TEXT, n INTEGER, median REAL, p25 REAL, p75 REAL);
CREATE TABLE IF NOT EXISTS users (phone TEXT PRIMARY KEY, created INTEGER, sub_until INTEGER DEFAULT 0, plan TEXT, last_login INTEGER);
CREATE TABLE IF NOT EXISTS otps (phone TEXT PRIMARY KEY, code_hash TEXT, expires INTEGER, attempts INTEGER DEFAULT 0, sent_at INTEGER);
CREATE TABLE IF NOT EXISTS user_sessions (token TEXT PRIMARY KEY, phone TEXT, expires INTEGER);
CREATE TABLE IF NOT EXISTS payments (
  id INTEGER PRIMARY KEY AUTOINCREMENT, phone TEXT, plan TEXT, amount INTEGER, gateway TEXT, authority TEXT,
  status TEXT DEFAULT 'pending', ref_id TEXT, created INTEGER, paid_at INTEGER, note TEXT
);
CREATE TABLE IF NOT EXISTS leads (
  id INTEGER PRIMARY KEY AUTOINCREMENT, at INTEGER, name TEXT, phone TEXT, message TEXT,
  listing_id TEXT, kind TEXT, status TEXT DEFAULT 'new'
);
"""

COLUMNS = ["id", "source", "token", "url", "vertical", "category", "kind", "deal", "title", "description",
           "city_key", "city_name", "province", "district", "price", "deposit", "rent", "negotiable", "pp", "ppm",
           "area", "rooms", "year", "mileage", "floor", "brand", "gearbox", "fuel", "color", "body",
           "amenities", "attributes", "images", "image", "lat", "lng", "latlng_exact", "seller_type", "time_text",
           "first_seen", "last_seen", "detail_at", "checked_at", "status", "featured", "hidden", "price_drop",
           "feat", "flags", "excluded", "fair_ppm", "fair_price", "discount", "score", "confidence", "explain", "label", "settlement", "phone", "address", "posted_at", "presale", "last_drop_at"]
JSON_COLS = {"amenities", "attributes", "images", "feat", "flags", "explain"}
NEW_COLS = {"feat": "TEXT", "flags": "TEXT", "excluded": "INTEGER DEFAULT 0", "fair_ppm": "REAL", "fair_price": "REAL",
            "discount": "REAL", "score": "REAL", "confidence": "TEXT", "explain": "TEXT", "label": "TEXT", "settlement": "TEXT", "phone": "TEXT", "address": "TEXT", "posted_at": "INTEGER",
            "user_review": "INTEGER DEFAULT 0", "presale": "INTEGER DEFAULT 0", "last_drop_at": "INTEGER",
            # اثر انگشت آخرین ارزش‌گذاری نوشته‌شده؛ در COLUMNS نیست، پس هر upsert آن را خالی می‌کند و ردیف دوباره نوشته می‌شود
            "val_sig": "INTEGER"}

# شاخص‌های پرس‌وجوهای پرتکرار صفحهٔ اول، جست‌وجو، صفحهٔ آگهی و حساب کاربر
INDEXES = (
    "CREATE INDEX IF NOT EXISTS ix_l_source_seen ON listings(source, last_seen)",
    "CREATE INDEX IF NOT EXISTS ix_ph_listing_at ON price_history(listing_id, at DESC)",
    "CREATE INDEX IF NOT EXISTS ix_market_loc ON market(city_key, district)",
    "CREATE INDEX IF NOT EXISTS ix_payments_phone ON payments(phone)",
    "CREATE INDEX IF NOT EXISTS ix_sessions_phone ON user_sessions(phone)",
)

# شرط ثابت همهٔ فهرست‌ها؛ متن آن باید در پرس‌وجو و شاخص یکی باشد تا SQLite شاخص جزئی را به کار ببرد
LIVE = "status='active' AND hidden=0 AND vertical='estate' AND COALESCE(excluded,0)=0"
# شاخص‌های سنگین (روی ~۵۰۰ هزار آگهی): بدون آن‌ها هر صفحهٔ اول، آمار، شمارش و فهرست کل جدول چندگیگابایتی را می‌خواند.
# در پس‌زمینه و پس از باز شدن پورت ساخته می‌شوند (build_heavy_indexes)، نه هنگام راه‌اندازی.
HEAVY_INDEXES = (
    # پوششی: آمار، شمارش‌ها و فیلترها بدون دست زدن به خود جدول (~۱۰۰ مگابایت به‌جای چند گیگابایت)
    ("ix_l_cover", """listings(status, hidden, vertical, city_key, deal, kind, excluded, label, score, discount, pp, area, rooms, year, ppm,
        price_drop, last_drop_at, presale, settlement, province, district, featured, first_seen, posted_at, last_seen, detail_at, id)"""),
    ("ix_l_loc", "listings(status, hidden, vertical, city_key, district, first_seen, label, settlement, excluded, deal)"),
    ("ix_l_live_score", f"listings(score DESC, discount DESC, label, deal) WHERE {LIVE}"),
    ("ix_l_live_city_score", f"listings(city_key, score DESC, discount DESC) WHERE {LIVE}"),
    ("ix_l_live_new", f"listings(featured DESC, COALESCE(posted_at, first_seen) DESC, label, deal) WHERE {LIVE}"),
    ("ix_l_live_dropnew", f"listings(last_drop_at DESC, price_drop DESC, label, deal) WHERE {LIVE}"),
)
ORDER_INDEX = {"score DESC, discount DESC": "ix_l_live_score", "featured DESC, COALESCE(posted_at, first_seen) DESC": "ix_l_live_new",
               "last_drop_at DESC, price_drop DESC": "ix_l_live_dropnew"}
# شاخص‌هایی که جایشان را بالایی‌ها گرفته‌اند؛ حذف می‌شوند تا هر بازنویسی امتیاز سبک‌تر شود
OLD_INDEXES = ("ix_l_active_score", "ix_l_score", "ix_l_active_drop", "ix_l_last_drop", "ix_l_active_loc")

BUSY_MS = 5000          # هیچ نوشتنی بیش از ۵ ثانیه منتظر قفل نمی‌ماند (پیش‌تر ۳۰ ثانیه)
READ_POOL = 8           # بیشینهٔ اتصال‌های خواندنی بیکار در استخر (هر کدام تا ۸ مگابایت کش)


def _configure_conn(conn, readonly=False):
    """تنظیم یکسان همهٔ اتصال‌های SQLite (نویسنده، خواننده‌ها و فرایند جدای ارزش‌گذاری)."""
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")      # در WAL امن است و fsync هر commit را حذف می‌کند
    # خواننده‌ها ۸ مگابایت (استخر ۲۴تایی ×۶۴ مگابایت تا ۱٫۵ گیگابایت حافظهٔ سرور را می‌گرفت)؛ کش اصلی حافظهٔ مشترک سیستم‌عامل است
    conn.execute(f"PRAGMA cache_size=-{8000 if readonly else 32000}")
    conn.execute("PRAGMA temp_store=MEMORY")
    conn.execute("PRAGMA mmap_size=268435456")     # ۲۵۶ مگابایت نگاشت حافظه
    conn.execute(f"PRAGMA busy_timeout={BUSY_MS}")
    if readonly:
        conn.execute("PRAGMA query_only=ON")       # خواننده هرگز قفل نوشتن نمی‌گیرد
    conn.row_factory = sqlite3.Row
    return conn


def primary_price(d: dict) -> float | None:
    if d.get("deal") == "rent":
        if d.get("deposit") is None and d.get("rent") is None:
            return None
        return (d.get("deposit") or 0) + (d.get("rent") or 0) / RENT_RATE
    return d.get("price")


class Store:
    def __init__(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.path = path
        # یک اتصال نویسنده (فقط برای نوشتن‌های کوتاه، با self.lock) و استخری از اتصال‌های خواندنی بدون قفل سراسری
        self.db = _configure_conn(sqlite3.connect(str(path), check_same_thread=False, timeout=BUSY_MS / 1000))
        self.conn = self.db
        self.lock = threading.RLock()
        self._readers: queue.LifoQueue = queue.LifoQueue()
        self._local = threading.local()
        with self.lock:
            self.db.executescript(SCHEMA)
            have = {r[1] for r in self.db.execute("PRAGMA table_info(listings)")}
            for col, typ in NEW_COLS.items():  # ارتقای پایگاه داده نسخه قبل
                if col not in have:
                    self.db.execute(f"ALTER TABLE listings ADD COLUMN {col} {typ}")
                    if col == "presale":  # آگهی‌های موجود: از ویژگی‌های استخراج‌شده
                        self.db.execute("""UPDATE listings SET presale=1 WHERE feat LIKE '%"market_flags"%' AND feat LIKE '%"presale"%'""")
                    if col == "last_drop_at":   # یک بار: زمان آخرین کاهش قیمت از تاریخچه (جای زیرپرس‌وجوی کند مرتب‌سازی)
                        self.db.execute("""UPDATE listings SET last_drop_at=(SELECT MAX(at) FROM price_history ph WHERE ph.listing_id=listings.id)
                                           WHERE price_drop > 0""")
            for sql in INDEXES:
                self.db.execute(sql)
            self.db.commit()
        self._median_cache = (0, {})
        self._counts: dict = {}
        self.indexing = False

    def build_heavy_indexes(self) -> int:
        """ساخت شاخص‌های سنگین؛ یک بار روی هر پایگاه داده. قفل بین دو شاخص آزاد می‌شود تا نوشتن‌های سایت رد شوند."""
        have = {r["name"] for r in self.q("SELECT name FROM sqlite_master WHERE type='index'")}
        todo = [(n, d) for n, d in HEAVY_INDEXES if n not in have]
        self.indexing = bool(todo)   # ارزش‌گذاری تا پایان ساخت شاخص‌ها صبر می‌کند (تداخل قفل نوشتن)
        for name, ddl in todo:
            t = time.time()
            self.x(f"CREATE INDEX IF NOT EXISTS {name} ON {ddl}")
            print(f"[index] {name}: {time.time() - t:.1f}s", flush=True)
            time.sleep(0.5)
        for name in OLD_INDEXES:
            if name in have:
                self.x(f"DROP INDEX IF EXISTS {name}")
                time.sleep(0.2)
        self.indexing = False
        return len(todo)

    # ---------------------------------------------------------- helpers
    def _reader(self):
        try:
            return self._readers.get_nowait()
        except queue.Empty:
            return _configure_conn(sqlite3.connect(str(self.path), check_same_thread=False, timeout=BUSY_MS / 1000), readonly=True)

    def q(self, sql, args=(), one=False):
        """خواندن بدون قفل سراسری: هر رشته یک اتصال خواندنی جدا از استخر می‌گیرد (WAL: خواننده‌ها منتظر نویسنده نمی‌مانند).
        سرور برای هر درخواست رشتهٔ تازه می‌سازد، پس اتصال‌ها در استخر بازمصرف می‌شوند نه در threading.local."""
        held = getattr(self._local, "conn", None)
        if held is not None:   # همان رشته در میانهٔ خواندن تو در تو
            rows = held.execute(sql, args).fetchall()
            return (rows[0] if rows else None) if one else rows
        conn = self._reader()
        self._local.conn = conn
        try:
            rows = conn.execute(sql, args).fetchall()
        except sqlite3.OperationalError as e:
            if "readonly" in str(e) or "query_only" in str(e) or "attempt to write" in str(e):
                with self.lock:   # پرس‌وجوی نوشتنی که از راه q آمده: روی اتصال نویسنده
                    rows = self.db.execute(sql, args).fetchall()
                    self.db.commit()
            else:
                raise
        finally:
            self._local.conn = None
            if self._readers.qsize() < READ_POOL:
                self._readers.put(conn)
            else:
                conn.close()
        return (rows[0] if rows else None) if one else rows

    def x(self, sql, args=()):
        with self.lock:
            cur = self.db.execute(sql, args)
            self.db.commit()
            return cur

    def batch(self, sql, rows, size=100, pause=0.05):
        """نوشتن انبوه در تراکنش‌های کوچک (۱۰۰ ردیف) با مکث کوتاه بین آن‌ها، تا قفل نوشتن هر بار فقط چند میلی‌ثانیه گرفته شود."""
        rows = list(rows)
        for i in range(0, len(rows), size):
            with self.lock:
                self.db.executemany(sql, rows[i:i + size])
                self.db.commit()
            if pause and i + size < len(rows):
                time.sleep(pause)
        return len(rows)

    @staticmethod
    def row_to_dict(r) -> dict:
        d = dict(r)
        d.pop("val_sig", None)
        for c in JSON_COLS:
            if d.get(c):
                try:
                    d[c] = json.loads(d[c])
                except (TypeError, json.JSONDecodeError):
                    d[c] = [] if c != "attributes" else {}
            else:
                d[c] = {} if c in ("attributes", "feat", "explain") else []
        return d

    # ---------------------------------------------------------- settings
    def get_setting(self, key, default=None):
        r = self.q("SELECT value FROM settings WHERE key=?", (key,), one=True)
        return json.loads(r["value"]) if r else default

    def set_setting(self, key, value):
        self.x("INSERT INTO settings(key,value) VALUES(?,?) ON CONFLICT(key) DO UPDATE SET value=excluded.value",
               (key, json.dumps(value, ensure_ascii=False)))

    # ---------------------------------------------------------- listings
    def get(self, lid: str) -> dict | None:
        r = self.q("SELECT * FROM listings WHERE id=?", (lid,), one=True)
        return self.row_to_dict(r) if r else None

    def upsert(self, d: dict) -> str:
        """درج یا به‌روزرسانی؛ تغییر قیمت در تاریخچه ثبت و کاهش قیمت علامت‌گذاری می‌شود. خروجی: new/updated/same."""
        now = int(time.time())
        old = self.get(d["id"])
        d = dict(d)
        d["pp"] = primary_price(d)
        if d.get("vertical") == "estate" and d.get("deal") == "sale" and d.get("price") and d.get("area"):
            d["ppm"] = d["price"] / d["area"]
        result = "new"
        if old:
            result = "same"
            if old.get("detail_at") and not d.get("detail_at"):
                # خلاصه کارت نباید مشخصات دقیق صفحه کامل آگهی را بازنویسی کند
                for k in ("feat", "attributes", "images", "area", "rooms", "year", "floor", "amenities", "kind", "deal", "description"):
                    d.pop(k, None)
            merged = {**old, **{k: v for k, v in d.items() if v not in (None, "", [], {})}}
            old_pp, new_pp = old.get("pp"), merged.get("pp")
            if old_pp and new_pp and abs(new_pp - old_pp) / old_pp > 0.001:
                result = "updated"
                if new_pp < old_pp:
                    merged["price_drop"] = round((old_pp - new_pp) / old_pp, 4)
                    merged["last_drop_at"] = now
                self.x("INSERT INTO price_history VALUES(?,?,?,?,?)",
                       (d["id"], now, merged.get("price"), merged.get("deposit"), merged.get("rent")))
            merged["last_seen"] = now
            if merged.get("status") == "removed" and d.get("status") != "removed":
                merged["status"] = "active"
            d = merged
        else:
            d.setdefault("first_seen", now)
            d["last_seen"] = now
            if d.get("pp"):
                self.x("INSERT INTO price_history VALUES(?,?,?,?,?)",
                       (d["id"], now, d.get("price"), d.get("deposit"), d.get("rent")))
        # زمان درج آگهی در منبع: زودترین زمانی که تا حالا دیده یا از متن «… پیش» برداشت شده
        from catalog import parse_posted
        cands = [x for x in (d.get("posted_at"), parse_posted(d.get("time_text"), now), (old or {}).get("posted_at")) if x]
        if cands:
            d["posted_at"] = min(min(cands), d.get("first_seen") or now)
        if d.get("vertical") == "estate":
            from features import settlement
            d["settlement"] = settlement(d.get("title"), d.get("description"), d.get("district"),
                                         d.get("feat") if isinstance(d.get("feat"), dict) else None)
        if isinstance(d.get("feat"), dict):
            d["presale"] = 1 if "presale" in (d["feat"].get("market_flags") or []) else 0
        for c, default in (("status", "active"), ("hidden", 0), ("featured", 0), ("negotiable", 0),
                           ("price_drop", 0), ("latlng_exact", 0), ("excluded", 0)):
            if d.get(c) is None:
                d[c] = default
        vals = []
        for c in COLUMNS:
            v = d.get(c)
            if c in JSON_COLS and v is not None and not isinstance(v, str):
                v = json.dumps(v, ensure_ascii=False)
            vals.append(v)
        self.x(f"INSERT OR REPLACE INTO listings({','.join(COLUMNS)}) VALUES({','.join('?' * len(COLUMNS))})", vals)
        return result

    def mark(self, lid, **fields):
        sets = ",".join(f"{k}=?" for k in fields) + ", val_sig=NULL"   # ارزش‌گذاری بعدی این ردیف را حتماً دوباره بنویسد
        self.x(f"UPDATE listings SET {sets} WHERE id=?", (*fields.values(), lid))

    def history(self, lid):
        return [dict(r) for r in self.q("SELECT at,price,deposit,rent FROM price_history WHERE listing_id=? ORDER BY at", (lid,))]

    # ---------------------------------------------------------- verdict
    @staticmethod
    def verdict(d: dict) -> dict | None:
        """حکم قیمت: برچسب (طلایی، زیر قیمت، منصفانه، بالاتر، مشکوک)، فاصله تا قیمت محله و اطمینان."""
        disc = d.get("discount")
        label = d.get("label")
        if disc is None or (d.get("excluded") and label != "sus"):
            return None
        ex = d.get("explain") or {}
        return {"label": label, "delta": round(-disc, 3), "fair": d.get("fair_price"), "fair_ppm": d.get("fair_ppm"),
                "n": ex.get("district_n") or 0, "city_n": ex.get("city_n") or 0, "confidence": d.get("confidence"),
                "score": d.get("score"), "wide": ex.get("wide"), "rank": ex.get("rank"), "rank_n": ex.get("rank_n"), "estimated_profit": ex.get("estimated_profit"), "trust_score": ex.get("trust_score")}

    # ---------------------------------------------------------- search
    def search(self, f: dict) -> dict:
        where, args = ["status='active'", "hidden=0", "vertical='estate'"], []
        if f.get("include_excluded"):
            pass
        elif f.get("sus"):
            where.append("(COALESCE(excluded,0)=0 OR label='sus')")
        else:
            where.append("COALESCE(excluded,0)=0")

        def add(cond, *a):
            where.append(cond)
            args.extend(a)

        if f.get("city") and f.get("province"):
            from catalog import CITY_BY_KEY
            cities = [c.strip() for c in str(f["city"]).split(",") if c.strip()]
            # استانی که شهری از آن انتخاب شده، با همان شهر محدود می‌شود (نه کل استان)؛ فقط استان‌های بدون شهرِ انتخابی کامل می‌آیند
            narrowed = {CITY_BY_KEY[c]["province"] for c in cities if c in CITY_BY_KEY}
            provinces = [p.strip() for p in str(f["province"]).split(",") if p.strip() and p.strip() not in narrowed]
            if provinces:
                add(f"(city_key IN ({','.join('?' * len(cities))}) OR province IN ({','.join('?' * len(provinces))}))", *cities, *provinces)
            else:
                add(f"city_key IN ({','.join('?' * len(cities))})", *cities)
        elif f.get("city"):
            cities = [c.strip() for c in str(f["city"]).split(",") if c.strip()]
            if len(cities) == 1:
                add("city_key=?", cities[0])
            elif len(cities) > 1:
                add(f"city_key IN ({','.join('?' * len(cities))})", *cities)
        elif f.get("province"):
            provinces = [p.strip() for p in str(f["province"]).split(",") if p.strip()]
            if len(provinces) == 1:
                add("province=?", provinces[0])
            elif len(provinces) > 1:
                add(f"province IN ({','.join('?' * len(provinces))})", *provinces)
        if f.get("deal"):
            add("deal=?", f["deal"])
        if f.get("kinds"):
            ks = [k for k in f["kinds"].split(",") if k]
            add(f"kind IN ({','.join('?' * len(ks))})", *ks)
        for key, col, op in (("min", "pp", ">="), ("max", "pp", "<="), ("areaMin", "area", ">="), ("areaMax", "area", "<="),
                             ("yearMin", "year", ">="), ("yearMax", "year", "<="), ("minScore", "score", ">=")):
            if f.get(key):
                add(f"{col} {op} ?", float(f[key]))
        if f.get("rooms") not in (None, ""):
            rs = sorted({int(x) for x in str(f["rooms"]).split(",") if x.strip().isdigit()})
            conds = [("rooms >= ?" if r >= 4 else "rooms = ?") for r in rs]
            if conds:
                add("(" + " OR ".join(conds) + ")", *rs)
        if f.get("ageMax"):
            from features import jalali_year_now
            add("year >= ?", jalali_year_now() - int(f["ageMax"]))
        if f.get("fresh"):  # تازگی آگهی بر پایهٔ زمان درج در منبع
            add("COALESCE(posted_at, first_seen) >= ?", int(time.time()) - int(f["fresh"]) * 86400)
        if f.get("depMax"):
            add("deposit <= ?", float(f["depMax"]))
        if f.get("rentMax"):
            add("rent <= ?", float(f["rentMax"]))
        if str(f.get("presale")) in ("1", "0"):  # ۱: فقط پیش‌فروش، ۰: بدون پیش‌فروش
            add("COALESCE(presale,0) = ?", int(f["presale"]))
        if f.get("settle") in ("urban", "rural"):
            add("COALESCE(settlement,'urban') = ?", f["settle"])
        if f.get("opp"):
            where.append("label IN ('gold','good')")
        if f.get("label"):
            ls = [x for x in f["label"].split(",") if x in ("gold", "good", "fair", "high", "over", "sus", "pending")]
            if ls:
                add(f"label IN ({','.join('?' * len(ls))})", *ls)
        for a in [a for a in (f.get("amenities") or "").split(",") if a]:
            add("amenities LIKE ?", f'%"{a}"%')
        if f.get("district"):
            # نام محله با واژه‌ها سنجیده می‌شود: «منفرد» ← «بلوار منفرد» و «منفرد نیاکی»
            from districts import matches
            ds = [x.strip() for x in f["district"].split(",") if x.strip()][:12]
            cities = [c.strip() for c in str(f.get("city") or "").split(",") if c.strip()]
            cand = self.distinct_districts(cities)
            hit = [d for d in cand if any(matches(w, d) for w in ds)] or ds
            add(f"district IN ({','.join('?' * len(hit))})", *hit)
        if f.get("dq"):
            # نام محله‌ای که در فهرست نیست: در نام محله، عنوان و متن آگهی (بی‌توجه به فاصله و نیم‌فاصله)
            from catalog import norm
            w = norm(str(f["dq"])).replace(" ", "")[:40]
            if w:
                sq = lambda c: f"REPLACE(REPLACE(REPLACE(REPLACE(COALESCE({c},''),' ',''),char(8204),''),'ي','ی'),'ك','ک') LIKE ?"
                add(f"({sq('district')} OR {sq('title')} OR {sq('description')})", f"%{w}%", f"%{w}%", f"%{w}%")
        if f.get("ranked"):
            where.append("score IS NOT NULL")
        if f.get("q"):
            for word in f["q"].split()[:5]:
                add("(title LIKE ? OR description LIKE ? OR district LIKE ?)", f"%{word}%", f"%{word}%", f"%{word}%")
        if f.get("photo"):
            where.append("image IS NOT NULL AND image != ''")
        if f.get("drop"):
            where.append("price_drop > 0")
        if f.get("owner"):   # فقط آگهی‌های شخصی (مالک مستقیم)، بدون دفاتر و مشاوران املاک
            where.append("COALESCE(LOWER(seller_type),'') NOT IN ('business','real-estate-business','shop') "
                         "AND COALESCE(feat,'') NOT LIKE '%\"agency\": 1%' AND COALESCE(feat,'') NOT LIKE '%\"agency\":1%'")
        if f.get("ids"):
            ids = f["ids"].split(",")[:100]
            add(f"id IN ({','.join('?' * len(ids))})", *ids)
        w = " AND ".join(where)
        order = {"new": "featured DESC, COALESCE(posted_at, first_seen) DESC", "score": "score DESC, discount DESC", "deal": "discount DESC",   # در SQLite تهی کوچک‌ترین است: DESC خودش آخر می‌بردش
                 "cheap": "pp IS NULL, pp ASC", "exp": "pp DESC", "area_asc": "area IS NULL, area ASC", "age_asc": "year IS NULL, year DESC", "exp": "pp DESC", "ppm": "ppm IS NULL, ppm ASC", "area": "area DESC",
                 "drop": "price_drop DESC",
                 # تازه‌ترین کاهش قیمت اول (آخرین تغییر ثبت‌شده در تاریخچهٔ قیمت)
                 "drop_new": "last_drop_at DESC, price_drop DESC"}.get(f.get("sort") or "score", "score DESC, discount DESC")
        lite = bool(f.get("_lite"))  # فقط چند آگهی (مثلاً «مشابه‌ها»): بدون شمارش کل و بدون ۳۰۰۰ نقطهٔ نقشه
        limit = max(1, min(int(f.get("limit") or 24), 60))
        offset = max(0, int(f.get("offset") or 0))
        # دو گام: اول فقط شناسهٔ ردیف‌ها (از شاخص)، بعد خواندن کامل همان چند ردیف؛ نه مرتب‌سازی ردیف‌های چندکیلوبایتی
        ids = self.ordered_rowids(where, args, order, limit, offset)
        got = {r["_rid"]: r for r in self.q(f"SELECT rowid _rid, * FROM listings WHERE rowid IN ({','.join('?' * len(ids))})", ids)} if ids else {}
        items = [self.row_to_dict(got[i]) for i in ids if i in got]
        for d in items:
            d.pop("_rid", None)
        total = len(items) + offset if lite else offset + len(ids) if ids and len(ids) < limit else self.count(w, args)
        for d in items:
            d["verdict"] = self.verdict(d)
        # نقطه‌های نقشه (تا ۳۰۰۰) فقط وقتی صریحاً points=1 خواسته شود (نقشهٔ جست‌وجو)؛ فهرست‌ها و صفحهٔ اول هرگز
        points = [] if lite or str(f.get("points") or "").lower() not in ("1", "true", "yes") else \
            [dict(r) for r in self.q(f"SELECT id,lat,lng,deal,pp,price,deposit,rent,vertical,city_key,score,label FROM listings WHERE {w} AND lat IS NOT NULL LIMIT 3000", args)]
        if f.get("drop_info"):
            infos = self.last_drops(items)   # یک پرس‌وجو برای همه (نه یکی برای هر آگهی)
            for d in items:
                d["drop_info"] = infos.get(d["id"])
        for d in items:
            d.pop("description", None)
            d["images"] = d["images"][:8 if f.get("imgs") else 1]   # imgs=1: عکس‌های بیشتر برای نمایش چرخشی گالری
        return {"total": total, "items": items, "points": points}

    def ordered_rowids(self, where, args, order, limit, offset) -> list:
        """فهرست‌های کل کشور (بی‌فیلتر یا فقط «فرصت‌ها»/نوع معامله): از شاخصِ ازپیش‌مرتب فقط چند ردیف اول خوانده می‌شود.
        خود SQLite این شاخص را انتخاب نمی‌کند و همهٔ ~۴۷۰ هزار ردیف را مرتب می‌کند، پس نامش صریح گفته می‌شود."""
        w = " AND ".join(where)
        sql = "SELECT rowid FROM listings {} WHERE " + w + f" ORDER BY {order} LIMIT ? OFFSET ?"
        ix = ORDER_INDEX.get(order)
        if ix and w.startswith(LIVE) and set(where[4:]) <= {"label IN ('gold','good')", "deal=?", "price_drop > 0"}:
            try:
                return [r[0] for r in self.q(sql.format("INDEXED BY " + ix), (*args, limit, offset))]
            except sqlite3.OperationalError:   # شاخص هنوز ساخته نشده است
                pass
        return [r[0] for r in self.q(sql.format(""), (*args, limit, offset))]

    def count(self, w, args) -> int:
        """تعداد کل نتیجه‌های یک جست‌وجو؛ ۶۰ ثانیه نگه داشته می‌شود (صفحه‌بندی و بازدید هم‌زمان دوباره نمی‌شمارند)."""
        key, now = (w, tuple(args)), time.time()
        hit = self._counts.get(key)
        if hit and now - hit[0] < 60:
            return hit[1]
        n = self.q(f"SELECT COUNT(*) n FROM listings WHERE {w}", args, one=True)["n"]
        if len(self._counts) > 500:
            self._counts.clear()
        self._counts[key] = (now, n)
        return n

    _dist_cache: dict = {}

    def distinct_districts(self, cities=()) -> list:
        """نام محله‌های موجود (برای تطبیق نام محلهٔ جست‌وجو)؛ ۵ دقیقه در حافظه نگه داشته می‌شود."""
        key = ",".join(sorted(cities))
        hit = self._dist_cache.get(key)
        if hit and time.time() - hit[0] < 300:
            return hit[1]
        val = [r[0] for r in self.q("SELECT DISTINCT district FROM listings WHERE district IS NOT NULL AND district != ''"
                                    + (f" AND city_key IN ({','.join('?' * len(cities))})" if cities else ""), list(cities))]
        if len(self._dist_cache) > 200:
            self._dist_cache.clear()
        self._dist_cache[key] = (time.time(), val)
        return val

    def last_drops(self, items) -> dict:
        """آخرین کاهش قیمت چند آگهی با یک پرس‌وجو: id ← {prev, now, at, pct} (همان نتیجهٔ last_drop برای هر آگهی)."""
        ids = [d["id"] for d in items]
        if not ids:
            return {}
        hist: dict = {}
        for r in self.q(f"""SELECT listing_id, at, price, deposit, rent FROM price_history
                            WHERE listing_id IN ({','.join('?' * len(ids))}) ORDER BY listing_id, at DESC""", ids):
            h = hist.setdefault(r["listing_id"], [])
            if len(h) < 8:
                h.append(r)
        out = {}
        for d in items:
            out[d["id"]] = self._drop_from(d, hist.get(d["id"], []))
        return out

    @staticmethod
    def _drop_from(d, rows):
        pps = [(r["at"], primary_price({"deal": d.get("deal"), "price": r["price"], "deposit": r["deposit"], "rent": r["rent"]})) for r in rows]
        for (at_new, pp_new), (_, pp_old) in zip(pps, pps[1:]):
            if pp_new and pp_old and pp_new < pp_old * 0.999:
                return {"prev": pp_old, "now": pp_new, "at": at_new, "pct": round((pp_old - pp_new) / pp_old, 4)}
        return None

    def last_drop(self, d: dict) -> dict | None:
        """آخرین کاهش قیمت از تاریخچه: قیمت قبلی، قیمت بعد از کاهش و زمان آن (فقط داده‌های ثبت‌شده؛ چیزی ساخته نمی‌شود)."""
        rows = self.q("SELECT at,price,deposit,rent FROM price_history WHERE listing_id=? ORDER BY at DESC LIMIT 8", (d["id"],))
        return self._drop_from(d, rows)

    # ---------------------------------------------------------- stats
    def stats(self) -> dict:
        day = int(time.time()) - 86400
        base = "status='active' AND hidden=0 AND vertical='estate'"
        r = self.q(f"""SELECT COUNT(*) total, SUM(COALESCE(excluded,0)=0) estate, SUM(first_seen > ?) today,
                SUM(price_drop > 0) drops, SUM(detail_at IS NOT NULL) detailed, SUM(score IS NOT NULL) ranked,
                SUM(excluded=1) excluded, SUM(label IN ('gold','good')) deals, SUM(label='gold') gold,
                SUM(label='sus') sus, MAX(last_seen) updated
              FROM listings WHERE {base}""", (day,), one=True)
        cities = {row["city_key"]: {"n": row["n"], "estate": row["n"], "ranked": row["rk"]} for row in
                  self.q(f"SELECT city_key, COUNT(*) n, SUM(score IS NOT NULL) rk FROM listings WHERE {base} AND COALESCE(excluded,0)=0 GROUP BY city_key")}
        agg = {}
        for m in self.q("SELECT city_key, kind, n, median FROM market WHERE deal='sale' AND kind IN ('apartment','villa')"):
            agg.setdefault((m["city_key"], m["kind"]), []).append((m["median"], m["n"]))
        for (ck, kind), cells in agg.items():
            vals = sorted(v for v, n in cells for _ in range(n))
            if ck in cities and len(vals) >= 5:
                cities[ck].setdefault("ppm", {})[kind] = vals[len(vals) // 2]
        return {**{k: (r[k] or 0) for k in r.keys()}, "car": 0, "cities": cities}

    def districts(self, city: str, deal: str | None = None) -> list:
        """همهٔ محله‌های یک شهر با تعداد آگهی فعال، نوع سکونتگاه و تعداد فرصت (برای فیلتر محله)."""
        sql = """SELECT district, COUNT(*) n, SUM(label IN ('gold','good')) opp,
                        SUM(COALESCE(settlement,'urban')='rural') rural
                 FROM listings WHERE status='active' AND hidden=0 AND vertical='estate' AND COALESCE(excluded,0)=0
                   AND city_key=? AND district IS NOT NULL AND district != ''"""
        args = [city]
        if deal:
            sql += " AND deal=?"
            args.append(deal)
        groups = {}
        for r in self.q(sql + " GROUP BY district", args):
            key = r["district"].replace(" ", "").replace("\u200c", "")
            g = groups.setdefault(key, {"name": r["district"], "n": 0, "opp": 0, "rural": 0, "_best": 0})
            g["n"] += r["n"]; g["opp"] += r["opp"] or 0; g["rural"] += r["rural"] or 0
            if r["n"] > g["_best"]:
                g["name"], g["_best"] = r["district"], r["n"]
        out = [{"name": g["name"], "n": g["n"], "opp": g["opp"], "rural": g["rural"] * 2 > g["n"]} for g in groups.values()]
        return sorted(out, key=lambda x: -x["n"])

    def market_rows(self, city=None):
        sql, args = "SELECT * FROM market", []
        if city:
            sql += " WHERE city_key=?"
            args.append(city)
        return [dict(r) for r in self.q(sql + " ORDER BY city_key, kind, deal, n DESC", args)]

    def requests_in_last(self, seconds: int, ads_only: bool = False) -> int:
        extra = " AND kind NOT IN ('discover','test','sms')" if ads_only else ""
        return self.q(f"SELECT COUNT(*) n FROM requests_log WHERE at > ?{extra}", (int(time.time()) - seconds,), one=True)["n"]

    _log_pruned = 0.0

    def log_request(self, kind, ok, note=""):
        self.x("INSERT INTO requests_log VALUES(?,?,?,?)", (int(time.time()), kind, int(ok), note[:300]))
        if time.time() - self._log_pruned > 3600:   # پاک‌سازی سوابق قدیمی ساعتی یک بار، نه با هر ثبت
            self._log_pruned = time.time()
            self.x("DELETE FROM requests_log WHERE at < ?", (int(time.time()) - 7 * 86400,))
