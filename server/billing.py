"""عضویت با موبایل، کد یک‌بارمصرف، اشتراک و درگاه پرداخت (بدون دخالت انسان).

پیامک: کاوه‌نگار (سرویس verify/lookup). تا کلید API وارد نشده، «حالت آزمایشی» کد را روی صفحه نشان می‌دهد.
درگاه: زرین‌پال (نسخه ۴) یا آیدی‌پی. تا کد پذیرنده وارد نشده، خرید غیرفعال است مگر «حالت آزمایشی پرداخت»
روشن باشد که اشتراک را بدون پول فعال می‌کند (فقط برای آزمون؛ در پنل هشدار داده می‌شود).
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import secrets
import time
import urllib.error
import urllib.parse
import urllib.request

ALERT_TRIAL_DAYS = 5   # روزهای رایگان «خبرم کن» از زمان ثبت‌نام
DEFAULT_BILLING = {
    # حالت استفاده (کلید «رایگان / پولی» در پنل): True = هر عضو، بدون پرداخت، به همهٔ امکانات (حتی بخش‌های VIP) می‌رسد؛
    # False = فقط مشترکان. هیچ‌وقت خودکار پولی نمی‌شود؛ اشتراک‌های خریداری‌شده دست‌نخورده می‌مانند
    "free_mode": True,
    "weekly_price": 98000, "monthly_price": 248000, "weekly_days": 7, "monthly_days": 30,
    # طرح‌های تازه؛ قیمت فقط از پنل (۰ = پنهان): گذرنامهٔ ۴۸ ساعته (قلاب اعتماد) و اشتراک حرفه‌ای مشاوران (VIP)
    "pass48_price": 0, "pass48_days": 2, "vip_price": 0, "vip_days": 30,
    "gateway": "", "merchant_id": "", "sandbox": False, "test_mode": False,
    "free_preview": 2,   # تعداد فرصت برتر که بدون اشتراک کامل نمایش داده می‌شود (نمونهٔ اعتمادساز)
    "free_results": 10,  # تعداد نتیجهٔ اول هر جست‌وجو که برای همه نمایش داده می‌شود
    # کارت‌به‌کارت: مبلغ هر پرداخت با سه رقم یکتا پایان می‌یابد تا واریز بدون نیاز به انسان قابل شناسایی باشد
    "card_number": "", "card_holder": "", "card_bank": "", "card_auto_activate": True,
    # مبلغ یکتا: قیمت طرح ± چند گام (پیش‌فرض گام هزار تومانی؛ برای قیمت ۵۰۰ هزار: ۴۹۸، ۴۹۹، ۵۰۰، ۵۰۱، ۵۰۲ هزار ...)
    "card_step": 1000, "card_span": 100,
    # تأیید خودکار کارت‌به‌کارت با پیامک بانک: گوشی اندرویدی صاحب کارت پیامک واریز را به سایت می‌فرستد
    # (برنامهٔ Incoming SMS to URL forwarder)؛ مبلغ واریز با مبلغ یکتای پرداخت تطبیق داده و اشتراک فوراً فعال می‌شود
    "bank_sms_enabled": False, "bank_sms_key": "", "bank_sms_senders": "", "bank_sms_unit": "rial",
    # گزارش روزانهٔ کارت‌به‌کارت و پیامک‌های بانک، هر روز ساعت ۸ صبح تهران در بلهٔ همین شماره (خالی = خاموش)
    "report_phone": "09119041271",
    # شماره‌های مدیر: همیشه دسترسی کامل (مثل VIP بی‌پایان)، بدون قفل و بدون یادآوری تمدید؛ چندتا با ویرگول
    "owner_phones": "09119041271",
    # دورهٔ رایگان: هر کس تازه ثبت‌نام کند، این تعداد روز به همهٔ امکانات دسترسی کامل دارد
    "trial_enabled": False, "trial_days": 3,
    # روش‌های پرداخت روشن (هر روش جداگانه؛ روش آماده‌نشده در سایت «فعلاً فعال نیست» نشان داده می‌شود)
    "pay_methods": ["bezan", "card"],
    # «بزن به کارت»: کارت‌به‌کارت با مبلغ یکتا و تأیید خودکار؛ بدون درگاه بانکی و نماد اعتماد (کلید API از داشبورد bezanbecard.ir)
    "bezan_api_key": "", "bezan_expiry": 30,
    # تا کلید API برسد: لینک پرداخت ثابت «بزن به کارت»؛ کاربر پرداخت می‌کند و کد پیگیری را ثبت می‌کند (مثل کارت‌به‌کارت)
    "bezan_link": "https://bezanbecard.ir/pay/link/tSwM5reKIc",
}
PLAN_INFO = (
    ("pass48", "گذرنامهٔ ۴۸ ساعته (تست و بررسی سریع)", "برای بررسی صحت ارزیابی‌ها و باز کردن قفل فرصت‌ها به مدت ۲ روز کامل"),
    ("weekly", "هفتگی", "دسترسی کامل یک هفته‌ای"),
    ("monthly", "ویژهٔ خریدار و سرمایه‌گذار (ماهانه)", "قفل همهٔ فرصت‌های سراسر ایران، پیوند آگهی اصلی و تماس، و ۵ هشدار «خبرم کن» در تلگرام و بله"),
    ("vip", "حرفه‌ای مشاوران املاک و دپارتمان‌ها (VIP)", "همهٔ امکانات خریدار + برگهٔ تحلیل قیمت با نام و تماس خود مشاور + فیلتر آگهی‌های شخصی + ۲۰ هشدار «خبرم کن»"),
)
PAY_METHODS = [("bale", "بله‌پی (پرداخت در پیام‌رسان بله)"), ("bezan", "کارت‌به‌کارت خودکار (بزن به کارت)"),
               ("zarinpal", "درگاه زرین‌پال"), ("card", "کارت‌به‌کارت با ثبت رسید")]
BEZAN_API = os.environ.get("ARA_BEZAN_API") or "https://bezanbecard.ir/api/v1"
# provider: kavenegar (کلید API + نام قالب Verify) یا payamak (پنل پیامک هاست‌ایران / ملی پیامک:
# نام کاربری + رمز یا کلید API پنل + کد الگو bodyId؛ ارسال از خط خدماتی با الگو)
DEFAULT_SMS = {"provider": "kavenegar", "api_key": "", "username": "", "template": "", "dev_mode": True,
               # الگوی دوم برای پیامک «دسترسی شما باز شد»؛ تنها متغیر الگو تعداد روز اشتراک است
               "notify_template": "",
               # الگوهای پیامک تأیید ثبت تیکت و آماده شدن پاسخ (متغیر: شمارهٔ تیکت)
               "ticket_template": "", "reply_template": ""}
PAYAMAK_URL = os.environ.get("ARA_PAYAMAK_URL") or "https://rest.payamak-panel.com/api/SendSMS/BaseServiceNumber"

OTP_TTL = 180
OTP_RESEND = 90
SESSION_DAYS = 30


def norm_phone(p: str) -> str | None:
    p = (p or "").translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789"))
    p = "".join(ch for ch in p if ch.isdigit() or ch == "+")
    if p.startswith("+98"):
        p = "0" + p[3:]
    elif p.startswith("98") and len(p) == 12:
        p = "0" + p[2:]
    elif p.startswith("9") and len(p) == 10:
        p = "0" + p
    return p if len(p) == 11 and p.startswith("09") else None


def _hash(code: str, phone: str) -> str:
    return hashlib.sha256(f"{phone}:{code}".encode()).hexdigest()


def _http_json(method, url, body=None, headers=None, timeout=20):
    """درخواست به درگاه یا پیامک؛ اگر پروکسی سیستم خاموش باشد، خودکار بدون پروکسی تکرار می‌شود."""
    from divar_client import NET, _opener, _system_proxies
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("accept", "application/json")
    if data is not None:
        req.add_header("content-type", "application/json")
    for k, v in (headers or {}).items():
        req.add_header(k, v)
    tries = [NET["proxy"]] + (["none"] if NET["proxy"] == "auto" and _system_proxies() else [])
    err = None
    for proxy in tries:
        try:
            with _opener(proxy).open(req, timeout=timeout) as r:
                return json.loads(r.read().decode() or "{}")
        except urllib.error.HTTPError as e:
            try:
                return json.loads(e.read().decode() or "{}")
            except Exception:
                return {"error": f"HTTP {e.code}"}
        except Exception as e:  # شبکه
            err = e
    return {"error": str(err)}


class Billing:
    def __init__(self, store):
        self.store = store
        self.bale = None   # در App مقداردهی می‌شود
        self.telegram = None
        from accounts import ensure_schema
        ensure_schema(store)
        with store.lock:
            store.db.execute("CREATE TABLE IF NOT EXISTS bank_sms (id INTEGER PRIMARY KEY AUTOINCREMENT, at INTEGER, sender TEXT, body TEXT, "
                             "amount INTEGER, status TEXT, payment_id INTEGER, hash TEXT UNIQUE)")
            store.db.commit()

    def cfg(self):
        return {**DEFAULT_BILLING, **(self.store.get_setting("billing") or {})}

    def free_mode(self) -> bool:
        return bool(self.cfg().get("free_mode"))

    def sms_cfg(self):
        return {**DEFAULT_SMS, **(self.store.get_setting("sms") or {})}

    def sms_live(self) -> bool:
        s = self.sms_cfg()
        if s["provider"] == "payamak":
            return bool(s["username"] and s["api_key"] and s["template"])
        return bool(s["api_key"] and s["template"])

    def _send_code(self, s, phone, code):
        if s["provider"] == "payamak":
            # بدنهٔ فرم: username، password، text (مقادیر متغیرهای الگو، با ; جدا)، to، bodyId (کد الگو)
            req = urllib.request.Request(PAYAMAK_URL, data=urllib.parse.urlencode(
                {"username": s["username"], "password": s["api_key"], "text": code, "to": phone, "bodyId": s["template"]}).encode(),
                headers={"content-type": "application/x-www-form-urlencoded", "accept": "application/json"})
            from divar_client import NET, _opener, _system_proxies
            for proxy in [NET["proxy"]] + (["none"] if NET["proxy"] == "auto" and _system_proxies() else []):
                try:
                    with _opener(proxy).open(req, timeout=20) as resp:
                        r = json.loads(resp.read().decode() or "{}")
                    break
                except Exception as e:  # noqa: BLE001
                    r = {"error": str(e)}
            ok = str(r.get("RetStatus")) == "1" and len(str(r.get("Value") or "")) > 3
            return ok, r
        url = (f"https://api.kavenegar.com/v1/{urllib.parse.quote(s['api_key'])}/verify/lookup.json?"
               + urllib.parse.urlencode({"receptor": phone, "token": code, "template": s["template"]}))
        r = _http_json("GET", url)
        return (r.get("return") or {}).get("status") == 200, r

    def plans(self):
        c = self.cfg()
        out = []
        for key, name, desc in PLAN_INFO:
            price = int(c.get(f"{key}_price") or 0)
            if price > 0:
                out.append({"id": key, "name": name, "desc": desc, "price": price,
                            "days": int(c.get(f"{key}_days") or {"pass48": 2, "weekly": 7}.get(key, 30))})
        return out

    def enabled_methods(self):
        c = self.cfg()
        on = list(c.get("pay_methods") or [])
        if not on and c.get("gateway"):   # تنظیم قدیمی: یک درگاه
            on = [c["gateway"]]
        return on

    def method_ready(self, m) -> bool:
        c = self.cfg()
        if m not in self.enabled_methods():
            return False
        if m == "bale":
            return bool(self.bale and self.bale.pay_ready())
        if m in ("zarinpal", "idpay"):
            return bool(c["merchant_id"])
        if m == "card":
            return len(c["card_number"].replace("-", "").replace(" ", "")) == 16
        if m == "bezan":
            return len(str(c.get("bezan_api_key") or "")) >= 8 or self.bezan_link_ok()
        return False

    def bezan_link_ok(self) -> bool:
        return str(self.cfg().get("bezan_link") or "").startswith("https://bezanbecard.ir/")

    def methods_public(self):
        return [{"id": m, "name": n, "ready": self.method_ready(m)} for m, n in PAY_METHODS]

    def login_channels(self, local=False):
        s = self.sms_cfg()
        return [{"id": "sms", "name": "پیامک", "ready": self.sms_live() or bool(s["dev_mode"] and local)},
                {"id": "bale", "name": "پیام‌رسان بله", "ready": bool(self.bale and self.bale.otp_ready())}]

    def payable(self):
        c = self.cfg()
        return bool(self.plans()) and (c["test_mode"] or any(self.method_ready(m) for m, _ in PAY_METHODS)
                                       or (c["gateway"] == "idpay" and c["merchant_id"]))

    # ---------------------------------------------------------- OTP
    def fresh_code(self, phone) -> str:
        now = int(time.time())
        code = f"{secrets.randbelow(90000) + 10000}"
        self.store.x("INSERT OR REPLACE INTO otps(phone, code_hash, expires, attempts, sent_at) VALUES(?,?,?,?,?)",
                     (phone, _hash(code, phone), now + OTP_TTL, 0, now))
        return code

    def send_otp(self, phone_raw: str, local: bool = True, channel: str = "sms") -> dict:
        phone = norm_phone(phone_raw)
        if not phone:
            raise ValueError("شماره موبایل معتبر نیست")
        now = int(time.time())
        row = self.store.q("SELECT * FROM otps WHERE phone=?", (phone,), one=True)
        # بله، شمارهٔ هنوز وصل‌نشده: کد فقط پس از «اشتراک شمارهٔ من» در ربات ساخته و فرستاده می‌شود؛
        # پس در مهلت ارسال دوباره هم پیوند ربات برمی‌گردد تا کاربر در صفحهٔ کد گیر نکند
        if (channel == "bale" and self.bale and self.bale.otp_ready() and not self.bale.chat_of(phone)
                and row and now - (row["sent_at"] or 0) < OTP_RESEND):
            r = self.bale.start_otp(phone, None)
            return {"ok": True, "phone": phone, "channel": "bale", **r}
        if row and now - (row["sent_at"] or 0) < OTP_RESEND:
            raise ValueError(f"کد قبلی هنوز معتبر است؛ {str(OTP_RESEND - (now - row['sent_at'])).translate(str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹'))} ثانیه دیگر دوباره امتحان کنید")
        if channel == "bale":
            if not (self.bale and self.bale.otp_ready()):
                raise ValueError("دریافت کد در بله فعلاً فعال نیست")
            code = self.fresh_code(phone)
            r = self.bale.start_otp(phone, code)
            self.store.log_request("sms", True, f"کد ورود در بله برای {phone[:4]}***{phone[-3:]}" + ("" if r["sent"] else " (پیوند ربات)"))
            return {"ok": True, "phone": phone, "channel": "bale", **r}
        if not self.sms_live() and not (self.sms_cfg()["dev_mode"] and local):
            raise ValueError("دریافت کد با پیامک فعلاً فعال نیست؛ «پیام‌رسان بله» را انتخاب کنید" if self.bale and self.bale.otp_ready() else "ورود موقتاً در دسترس نیست")
        code = self.fresh_code(phone)
        s = self.sms_cfg()
        if self.sms_live():
            ok, r = self._send_code(s, phone, code)
            self.store.log_request("sms", ok, f"ارسال کد به {phone[:4]}***{phone[-3:]}" + ("" if ok else f": {str(r)[:200]}"))
            if not ok:
                raise ValueError("ارسال پیامک ناموفق بود؛ چند دقیقه دیگر امتحان کنید")
            return {"ok": True, "phone": phone}
        if s["dev_mode"] and local:  # کد روی صفحه فقط روی همین رایانه، هرگز از اینترنت
            return {"ok": True, "phone": phone, "dev_code": code}
        raise ValueError("ورود موقتاً در دسترس نیست")

    def check_otp(self, phone_raw: str, code: str) -> str:
        """کد را می‌سنجد و مصرف می‌کند؛ خروجی: شمارهٔ استاندارد."""
        phone = norm_phone(phone_raw)
        code = (code or "").translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789")).strip()
        row = self.store.q("SELECT * FROM otps WHERE phone=?", (phone,), one=True) if phone else None
        now = int(time.time())
        if not row or row["expires"] < now:
            raise ValueError("کد منقضی شده است؛ دوباره درخواست دهید")
        if row["attempts"] >= 5:
            raise ValueError("تلاش زیاد بود؛ کد منقضی شد، کد تازه بگیرید")
        if not secrets.compare_digest(row["code_hash"], _hash(code, phone)):
            self.store.x("UPDATE otps SET attempts=attempts+1 WHERE phone=?", (phone,))
            left = 4 - row["attempts"]
            raise ValueError(f"کد نادرست است؛ {str(left).translate(str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹'))} تلاش دیگر باقی است" if left > 0 else "کد نادرست است؛ کد تازه بگیرید")
        self.store.x("DELETE FROM otps WHERE phone=?", (phone,))
        return phone

    def start_session(self, phone) -> dict:
        now = int(time.time())
        new = self.store.x("INSERT OR IGNORE INTO users(phone, created) VALUES(?,?)", (phone, now)).rowcount == 1
        self.store.x("UPDATE users SET last_login=? WHERE phone=?", (now, phone))
        c = self.cfg()
        trial = 0
        if new and not c.get("free_mode") and c.get("trial_enabled") and int(c.get("trial_days") or 0) > 0:
            trial = int(c["trial_days"])
            self.store.x("UPDATE users SET sub_until=?, plan='trial' WHERE phone=?", (now + trial * 86400, phone))
        token = secrets.token_urlsafe(32)
        self.store.x("INSERT INTO user_sessions VALUES(?,?,?)", (token, phone, now + SESSION_DAYS * 86400))
        self.store.x("DELETE FROM user_sessions WHERE expires < ?", (now,))
        return {"token": token, "user": self.user(phone), "trial_days": trial, "new": new}

    def verify_otp(self, phone_raw: str, code: str) -> dict:
        phone = norm_phone(phone_raw)
        code = (code or "").translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789")).strip()
        row = self.store.q("SELECT * FROM otps WHERE phone=?", (phone,), one=True) if phone else None
        now = int(time.time())
        if not row or row["expires"] < now:
            raise ValueError("کد منقضی شده است؛ دوباره درخواست دهید")
        if row["attempts"] >= 5:
            raise ValueError("تلاش زیاد بود؛ کد منقضی شد، کد تازه بگیرید")
        if not secrets.compare_digest(row["code_hash"], _hash(code, phone)):
            self.store.x("UPDATE otps SET attempts=attempts+1 WHERE phone=?", (phone,))
            left = 4 - row["attempts"]
            raise ValueError(f"کد نادرست است؛ {str(left).translate(str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹'))} تلاش دیگر باقی است" if left > 0 else "کد نادرست است؛ کد تازه بگیرید")
        self.store.x("DELETE FROM otps WHERE phone=?", (phone,))
        new = self.store.x("INSERT OR IGNORE INTO users(phone, created) VALUES(?,?)", (phone, now)).rowcount == 1
        self.store.x("UPDATE users SET last_login=? WHERE phone=?", (now, phone))
        c = self.cfg()
        trial = 0
        if new and not c.get("free_mode") and c.get("trial_enabled") and int(c.get("trial_days") or 0) > 0:
            trial = int(c["trial_days"])
            self.store.x("UPDATE users SET sub_until=?, plan='trial' WHERE phone=?", (now + trial * 86400, phone))
        token = secrets.token_urlsafe(32)
        self.store.x("INSERT INTO user_sessions VALUES(?,?,?)", (token, phone, now + SESSION_DAYS * 86400))
        self.store.x("DELETE FROM user_sessions WHERE expires < ?", (now,))
        return {"token": token, "user": self.user(phone), "trial_days": trial}

    def user_by_token(self, token: str | None):
        if not token:
            return None
        r = self.store.q("SELECT phone FROM user_sessions WHERE token=? AND expires>?", (token, int(time.time())), one=True)
        return self.user(r["phone"]) if r else None

    def owner_phones(self) -> set:
        """شماره‌های مدیر سایت (از پنل): دسترسی کامل و دائمی."""
        return {p for p in (norm_phone(x) for x in str(self.cfg().get("owner_phones") or "").replace("،", ",").split(",")) if p}

    def user(self, phone):
        r = self.store.q("SELECT * FROM users WHERE phone=?", (phone,), one=True)
        if not r:
            return None
        now = int(time.time())
        d = dict(r)
        if r["phone"] in self.owner_phones():   # مدیر: همهٔ بخش‌ها باز، مثل VIP بی‌پایان
            return {"phone": r["phone"], "sub_until": now + 3650 * 86400, "plan": "vip", "owner": True, "active": True, "paid": True, "free": False, "vip": True, "days_left": 3650,
                    "trial": False, "first_name": d.get("first_name") or "", "last_name": d.get("last_name") or "",
                    "email": d.get("email") or "", "username": d.get("username") or "", "has_password": bool(d.get("pw_hash")),
                    "alert_trial_left": 0}
        paid, free = (r["sub_until"] or 0) > now, self.free_mode()
        return {"phone": r["phone"], "sub_until": r["sub_until"] or 0, "plan": r["plan"],
                # active: دسترسی کامل دارد؛ paid: اشتراک خودش اعتبار دارد؛ free: دسترسی فقط به‌خاطر حالت رایگان سایت است
                "active": paid or free, "paid": paid, "free": free and not paid, "vip": free or (paid and r["plan"] == "vip"), "days_left": max(0, -(-((r["sub_until"] or 0) - now) // 86400)),
                "trial": r["plan"] == "trial", "first_name": d.get("first_name") or "", "last_name": d.get("last_name") or "",
                "email": d.get("email") or "", "username": d.get("username") or "", "has_password": bool(d.get("pw_hash")),
                # «خبرم کن» برای ثبت‌نامی‌های تازه چند روز رایگان است (بقیهٔ امکانات همچنان ویژهٔ مشترکان)
                "alert_trial_left": max(0, -(-((r["created"] or 0) + ALERT_TRIAL_DAYS * 86400 - now) // 86400)) if r["created"] else 0}

    def logout(self, token):
        self.store.x("DELETE FROM user_sessions WHERE token=?", (token,))

    # ---------------------------------------------------------- payment
    def activate(self, phone, plan_id, pay_id=None, ref=None, notify=True):
        plan = next((p for p in self.plans() if p["id"] == plan_id), None)
        days = plan["days"] if plan else {"weekly": 7, "pass48": 2}.get(plan_id, 30)
        now = int(time.time())
        r = self.store.q("SELECT sub_until FROM users WHERE phone=?", (phone,), one=True)
        start = max(now, (r["sub_until"] or 0) if r else 0)
        until = start + days * 86400
        self.store.x("UPDATE users SET sub_until=?, plan=? WHERE phone=?", (until, plan_id, phone))
        if pay_id:
            self.store.x("UPDATE payments SET status='paid', paid_at=?, ref_id=? WHERE id=?", (now, ref, pay_id))
        if notify:
            self.notify_active(phone, days)
            pay = self.store.q("SELECT amount, id FROM payments WHERE id=?", (pay_id,), one=True) if pay_id else None
            for bot in (self.bale, self.telegram):   # رسید فوری در بله و تلگرام (اگر کاربر ربات را وصل کرده باشد)
                if not bot:
                    continue
                try:
                    bot.notify_paid(phone, plan["name"] if plan else plan_id, days, until, pay["amount"] if pay else 0, pay["id"] if pay else 0)
                except Exception:  # noqa: BLE001
                    pass

    def start(self, phone, plan_id, callback_url, local: bool = True, method: str | None = None) -> dict:
        if self.free_mode():
            raise ValueError("فعلاً همهٔ امکانات برای اعضا رایگان است و نیازی به پرداخت نیست")
        plan = next((p for p in self.plans() if p["id"] == plan_id), None)
        if not plan:
            raise ValueError("این طرح اشتراک فعال نیست")
        c = {**self.cfg()}
        if not c["test_mode"]:
            ready = [m for m, _ in PAY_METHODS if self.method_ready(m)]
            if method and method not in ready:
                raise ValueError("این روش پرداخت فعلاً فعال نیست؛ روش دیگری را انتخاب کنید")
            m = method or (ready[0] if ready else c["gateway"])
            if m == "bale":
                pid = self.store.x("INSERT INTO payments(phone, plan, amount, gateway, created) VALUES(?,?,?,?,?)",
                                   (phone, plan_id, plan["price"], "bale", int(time.time()))).lastrowid
                return {"ok": True, "bale": self.bale.start_pay(pid), "payment_id": pid}
            if m == "bezan":
                if len(str(c.get("bezan_api_key") or "")) < 8:   # هنوز کلید API نیست: لینک پرداخت + ثبت کد پیگیری
                    return self._bezan_link_start(phone, plan)
                return self._bezan_start(phone, plan, callback_url)
            c["gateway"] = m
        if c["test_mode"] and not local:  # پرداخت آزمایشی فقط روی همین رایانه
            c["test_mode"] = False
        now = int(time.time())
        cur = self.store.x("INSERT INTO payments(phone, plan, amount, gateway, created) VALUES(?,?,?,?,?)",
                           (phone, plan_id, plan["price"], "test" if c["test_mode"] else c["gateway"], now))
        pid = cur.lastrowid
        if c["test_mode"]:
            self.activate(phone, plan_id, pid, "TEST", notify=False)
            self.store.x("UPDATE payments SET note='حالت آزمایشی؛ پولی دریافت نشد' WHERE id=?", (pid,))
            return {"ok": True, "activated": True, "test": True, "payment_id": pid}
        if c["gateway"] == "card":
            return self._card_start(pid, plan)
        rial = plan["price"] * 10
        cb = f"{callback_url}?pid={pid}"
        if c["gateway"] == "zarinpal":
            host = "sandbox.zarinpal.com" if c["sandbox"] else "payment.zarinpal.com"
            r = _http_json("POST", f"https://{host}/pg/v4/payment/request.json",
                           {"merchant_id": c["merchant_id"], "amount": rial, "callback_url": cb,
                            "description": f"اشتراک {plan['name']} فرصت ملک", "metadata": {"mobile": phone}})
            auth = (r.get("data") or {}).get("authority")
            if not auth:
                self.store.x("UPDATE payments SET status='failed', note=? WHERE id=?", (json.dumps(r, ensure_ascii=False)[:300], pid))
                raise ValueError("اتصال به درگاه ناموفق بود")
            self.store.x("UPDATE payments SET authority=? WHERE id=?", (auth, pid))
            return {"ok": True, "redirect": f"https://{host}/pg/StartPay/{auth}"}
        if c["gateway"] == "idpay":
            r = _http_json("POST", "https://api.idpay.ir/v1.1/payment",
                           {"order_id": str(pid), "amount": rial, "phone": phone, "callback": cb, "desc": f"اشتراک {plan['name']}"},
                           {"X-API-KEY": c["merchant_id"], "X-SANDBOX": "1" if c["sandbox"] else "0"})
            if not r.get("link"):
                self.store.x("UPDATE payments SET status='failed', note=? WHERE id=?", (json.dumps(r, ensure_ascii=False)[:300], pid))
                raise ValueError("اتصال به درگاه ناموفق بود")
            self.store.x("UPDATE payments SET authority=? WHERE id=?", (r.get("id"), pid))
            return {"ok": True, "redirect": r["link"]}
        raise ValueError("درگاه پرداخت هنوز تنظیم نشده است")

    # ---------------------------------------------------------- بزن به کارت (کارت‌به‌کارت خودکار)
    def _bezan_headers(self):
        return {"x-api-key": str(self.cfg().get("bezan_api_key") or "")}

    def bezan_sig(self, pid) -> str:
        """امضای نشانی اعلان سرور‌به‌سرور؛ اعلان فقط بهانهٔ بررسی است و وضعیت همیشه از API خوانده می‌شود."""
        import hmac
        key = (str(self.cfg().get("bezan_api_key") or "") + "|fm-bezan").encode()
        return hmac.new(key, str(pid).encode(), hashlib.sha256).hexdigest()[:24]

    def _bezan_start(self, phone, plan, callback_url):
        c = self.cfg()
        rial = int(plan["price"]) * 10
        if rial < 10000:
            raise ValueError("مبلغ این طرح برای کارت‌به‌کارت خودکار کمتر از حداقل (۱٬۰۰۰ تومان) است")
        now = int(time.time())
        pid = self.store.x("INSERT INTO payments(phone, plan, amount, gateway, created) VALUES(?,?,?,?,?)",
                           (phone, plan["id"], plan["price"], "bezan", now)).lastrowid
        base = callback_url.rsplit("/pay/callback", 1)[0]
        body = {"amount": rial, "merchant_order_id": f"fm-{pid}", "customer_phone": phone,
                "description": f"اشتراک {plan['name']} فرصت ملک",
                "return_url": f"{callback_url}?pid={pid}",
                "callback_url": f"{base}/api/pay/bezan/hook?pid={pid}&sig={self.bezan_sig(pid)}",
                "expiry_minutes": max(15, min(120, int(c.get("bezan_expiry") or 30)))}
        r = _http_json("POST", f"{BEZAN_API}/public/orders", body, {**self._bezan_headers(), "Idempotency-Key": f"forsatmelk-{pid}"})
        if not r.get("payment_url") or not r.get("payment_token"):
            self.store.x("UPDATE payments SET status='failed', note=? WHERE id=?", (json.dumps(r, ensure_ascii=False)[:300], pid))
            raise ValueError("اتصال به «بزن به کارت» ناموفق بود؛ روش دیگری را امتحان کنید" + (f" ({r.get('detail')})" if r.get("detail") else ""))
        uniq = int(r.get("unique_amount") or rial)
        self.store.x("UPDATE payments SET authority=?, note=? WHERE id=?",
                     (r["payment_token"], f"مبلغ یکتا {uniq:,} ریال؛ در انتظار واریز", pid))
        return {"ok": True, "redirect": r["payment_url"], "payment_id": pid, "unique_amount": uniq}

    def _bezan_link_start(self, phone, plan):
        if not self.bezan_link_ok():
            raise ValueError("لینک پرداخت «بزن به کارت» هنوز در پنل وارد نشده است")
        pid = self.store.x("INSERT INTO payments(phone, plan, amount, gateway, created, note) VALUES(?,?,?,?,?,?)",
                           (phone, plan["id"], plan["price"], "bezan", int(time.time()), "لینک پرداخت؛ در انتظار کد پیگیری")).lastrowid
        return {"ok": True, "link": self.cfg()["bezan_link"], "payment_id": pid, "amount": plan["price"], "plan": plan["name"],
                "auto": bool(self.cfg()["card_auto_activate"])}

    def bezan_check(self, pid) -> str:
        """وضعیت یک پرداخت «بزن به کارت» را از خود سرویس می‌خواند و در صورت پرداخت، اشتراک را فعال می‌کند.
        خروجی: paid | pending | needs_review | expired | missing"""
        pay = self.store.q("SELECT * FROM payments WHERE id=? AND gateway='bezan'", (int(pid or 0),), one=True)
        if not pay or not pay["authority"]:
            return "missing"
        if pay["status"] == "paid":
            return "paid"
        r = _http_json("GET", f"{BEZAN_API}/public/orders/{urllib.parse.quote(pay['authority'])}", None, self._bezan_headers())
        st = r.get("status") or "pending"
        if st == "paid" and pay["status"] != "paid":
            self.activate(pay["phone"], pay["plan"], pay["id"], str(r.get("order_code") or r.get("order_id") or pay["authority"]))
        elif st == "expired" and pay["status"] == "pending":
            self.store.x("UPDATE payments SET status='failed', note='مهلت واریز تمام شد' WHERE id=?", (pay["id"],))
        elif st == "needs_review":
            self.store.x("UPDATE payments SET note='بزن به کارت: نیاز به بررسی (مبلغ یا کارت مغایرت دارد)' WHERE id=?", (pay["id"],))
        return st

    def bezan_poll(self):
        """پشتیبان اعلان: پرداخت‌های در انتظار چند ساعت اخیر هر دقیقه بررسی می‌شوند."""
        if not self.method_ready("bezan"):
            return
        since = int(time.time()) - 4 * 3600
        for p in self.store.q("SELECT id FROM payments WHERE gateway='bezan' AND status='pending' AND authority IS NOT NULL AND created>?", (since,)):
            try:
                self.bezan_check(p["id"])
            except Exception:  # noqa: BLE001
                pass

    def start_bezan_poller(self):
        import threading
        def loop():
            while True:
                time.sleep(60)
                try:
                    self.bezan_poll()
                except Exception:  # noqa: BLE001
                    pass
        threading.Thread(target=loop, daemon=True, name="bezan-poll").start()

    # ---------------------------------------------------------- card to card
    def _card_start(self, pid, plan):
        c = self.cfg()
        if len(c["card_number"].replace("-", "").replace(" ", "")) != 16:
            raise ValueError("شماره کارت هنوز در پنل وارد نشده است")
        amount = self.unique_amount(plan["price"], exclude=pid)
        self.store.x("UPDATE payments SET amount=?, note='در انتظار رسید کارت‌به‌کارت' WHERE id=?", (amount, pid))
        return self._card_info(pid, amount, plan)

    def _card_info(self, pid, amount, plan):
        """دادهٔ صفحهٔ پرداخت کارت‌به‌کارت (برای شروع یا ادامهٔ همان پرداخت)."""
        c = self.cfg()
        return {"ok": True, "card": {"number": c["card_number"], "holder": c["card_holder"], "bank": c["card_bank"]},
                "payment_id": pid, "amount": amount, "price": plan["price"], "plan": plan["name"], "auto": bool(c["card_auto_activate"]),
                "sms": self.bank_sms_ready()}

    # ---------------------------------------------------------- پیامک واریز بانک (تأیید آنی کارت‌به‌کارت)
    def bank_sms_ready(self) -> bool:
        c = self.cfg()
        return bool(c.get("bank_sms_enabled") and c.get("bank_sms_key"))

    def bank_sms_key(self) -> str:
        """کلید محرمانهٔ نشانی دریافت پیامک؛ اولین بار ساخته و ذخیره می‌شود."""
        c = self.cfg()
        if not c.get("bank_sms_key"):
            cur = self.store.get_setting("billing") or {}
            cur["bank_sms_key"] = secrets.token_urlsafe(18)
            self.store.set_setting("billing", cur)
            return cur["bank_sms_key"]
        return c["bank_sms_key"]

    @staticmethod
    def parse_deposit(text: str):
        """مبلغ واریز از متن پیامک بانک (همان عدد پیامک، معمولاً ریال). برداشت، خرید و پیامک بی‌مبلغ: None. مانده کنار گذاشته می‌شود."""
        t = (text or "").translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789"))
        t = t.replace("٬", ",").replace("،", ",").replace("٫", ".")
        t = re.sub(r"(مانده|موجودی|موجودي|balance|bal)\s*[:：]?\s*[+-]?\s*[\d,.]+\s*[+-]?", " ", t, flags=re.I)
        num = r"(\d{1,3}(?:,\d{3})+|\d{4,})"
        dep = r"(واریز|واريز|بستانکار|انتقال\s*به|نشست|deposit|credit)"
        if re.search(r"(برداشت|خرید|خريد|کسر|كسر|withdraw|debit)", t, re.I):
            return None
        m = re.search(num + r"\s*\+", t) or re.search(r"\+\s*" + num, t)
        if m:
            return int(m.group(1).replace(",", ""))
        if not re.search(dep, t, re.I):
            return None
        m = re.search(r"مبلغ[^\d]{0,15}" + num, t)
        if m:
            return int(m.group(1).replace(",", ""))
        m = re.search(dep + r"[^\d]{0,40}?" + num, t, re.I)
        if m:
            return int(m.group(2).replace(",", ""))
        m = re.search(dep + r".{0,80}?(\d{1,3}(?:,\d{3})+)", t, re.I | re.S)
        return int(m.group(2).replace(",", "")) if m else None

    @staticmethod
    def _sender_key(x: str) -> str:
        k = re.sub(r"[^0-9a-z\u0600-\u06FF]", "", (x or "").lower().translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789"))).lstrip("0")
        return k[-10:] if k.isdigit() and len(k) > 10 else k

    def bank_sms_receive(self, sender: str, body: str) -> dict:
        """پیامک رسیده از گوشی صاحب کارت: ثبت، تطبیق با پرداخت کارت‌به‌کارتِ هم‌مبلغ و فعال‌سازی فوری اشتراک.
        وضعیت: matched | unmatched | ambiguous | ignored | rejected | duplicate"""
        import hashlib
        c = self.cfg()
        sender, body = (sender or "").strip()[:40], (body or "").strip()[:2000]
        allowed = [self._sender_key(a) for a in str(c.get("bank_sms_senders") or "").split(",") if a.strip()]
        sk = self._sender_key(sender)
        ok = not allowed or any(sk == a or (sk.isdigit() and a.isdigit() and min(len(sk), len(a)) >= 5 and (sk.endswith(a) or a.endswith(sk))) for a in allowed)
        raw = self.parse_deposit(body) if ok else None
        amount = None
        if raw is not None:
            amount = (raw // 10 if raw % 10 == 0 else None) if c.get("bank_sms_unit", "rial") == "rial" else raw
        status, pid = ("rejected" if not ok else "ignored" if amount is None else "unmatched"), None
        h = hashlib.sha256(f"{sender}|{body}".encode()).hexdigest()
        if self.store.q("SELECT 1 FROM bank_sms WHERE hash=?", (h,), one=True):
            return {"status": "duplicate", "amount": amount}
        if amount is not None:
            rows = self.store.q("SELECT * FROM payments WHERE gateway='card' AND amount=? AND status IN ('pending','review') AND created>? ORDER BY id DESC",
                                (amount, int(time.time()) - 3 * 86400))
            if len(rows) == 1:
                pay = rows[0]
                pid, status = pay["id"], "matched"
                if pay["status"] == "review" and "فعال‌شده" in (pay["note"] or ""):   # پیش‌تر با رسید فعال شده بود: فقط قطعی می‌شود
                    self.store.x("UPDATE payments SET status='paid', paid_at=?, note=? WHERE id=?",
                                 (int(time.time()), "واریز با پیامک بانک تأیید شد", pid))
                else:
                    self.activate(pay["phone"], pay["plan"], pid, "SMS")
                    self.store.x("UPDATE payments SET note='واریز با پیامک بانک خودکار تأیید شد' WHERE id=?", (pid,))
            elif len(rows) > 1:
                status = "ambiguous"
        if amount is None:   # پیامک غیرواریزی ذخیره نمی‌شود (ممکن است رمز یکبار مصرف داشته باشد)
            body = "— متن پیامک غیرواریزی ذخیره نشد —"
        self.store.x("INSERT INTO bank_sms (at, sender, body, amount, status, payment_id, hash) VALUES (?,?,?,?,?,?,?)",
                     (int(time.time()), sender, body, amount, status, pid, h))
        self.store.x("DELETE FROM bank_sms WHERE at < ?", (int(time.time()) - 90 * 86400,))
        return {"status": status, "amount": amount, "payment": pid}

    def bank_sms_list(self, limit=40):
        return [dict(r) for r in self.store.q("SELECT id, at, sender, body, amount, status, payment_id FROM bank_sms ORDER BY id DESC LIMIT ?", (limit,))]

    def unique_amount(self, price: int, exclude=None) -> int:
        """نزدیک‌ترین مبلغ آزاد به قیمت طرح با گام ثابت (۰، −۱، +۱، −۲، +۲ ... گام) تا هر واریز با مبلغش شناخته شود."""
        c = self.cfg()
        step = max(1, int(c.get("card_step") or 1000))
        span = max(1, int(c.get("card_span") or 100))
        busy = {r["amount"] for r in self.store.q(
            "SELECT amount FROM payments WHERE gateway='card' AND status IN ('pending','review') AND created>? AND id!=?",
            (int(time.time()) - 3 * 86400, exclude or 0))}
        for k in range(span + 1):
            for a in ((price,) if k == 0 else (price - k * step, price + k * step)):
                if a > 0 and a not in busy:
                    return a
        while True:  # همهٔ گام‌ها پر است: پایان سه‌رقمی تصادفی
            a = price + (span + 1) * step + secrets.randbelow(900) + 100
            if a not in busy:
                return a

    def notify_active(self, phone, days):
        """پیامک «دسترسی شما باز شد» با الگوی دوم پنل پیامک؛ اگر الگو تعریف نشده باشد چیزی ارسال نمی‌شود."""
        s = self.sms_cfg()
        if not (self.sms_live() and s.get("notify_template")):
            return
        def run():
            try:
                ok, r = self._send_code({**s, "template": s["notify_template"]}, phone, str(days))
            except Exception as e:  # noqa: BLE001
                ok, r = False, {"error": str(e)}
            self.store.set_setting("sms_last_notify", {"at": int(time.time()), "phone": phone[:4] + "***" + phone[-2:], "ok": bool(ok), "resp": str(r)[:200]})
        import threading
        threading.Thread(target=run, daemon=True).start()

    def card_receipt(self, phone, pid, tracking, image: bytes | None, receipts_dir) -> dict:
        pay = self.store.q("SELECT * FROM payments WHERE id=? AND phone=? AND (gateway='card' OR (gateway='bezan' AND authority IS NULL))", (int(pid or 0), phone), one=True)
        if not pay:
            raise ValueError("پرداخت پیدا نشد")
        if pay["status"] not in ("pending",):
            raise ValueError("رسید این پرداخت قبلاً ثبت شده است")
        tracking = "".join(ch for ch in str(tracking or "").translate(str.maketrans("۰۱۲۳۴۵۶۷۸۹", "0123456789")) if ch.isalnum())[:40]
        if len(tracking) < 4 and not image:
            raise ValueError("کد پیگیری یا تصویر رسید را وارد کنید")
        if image:
            receipts_dir.mkdir(parents=True, exist_ok=True)
            (receipts_dir / f"{pay['id']}.img").write_bytes(image)
        auto = self.cfg()["card_auto_activate"]
        self.store.x("UPDATE payments SET status='review', ref_id=?, note=? WHERE id=?",
                     (tracking, ("فعال‌شده پیش از بررسی" if auto else "در انتظار بررسی") + ("؛ رسید تصویری دارد" if image else ""), pay["id"]))
        if auto:
            self.activate(phone, pay["plan"])
        return {"ok": True, "activated": bool(auto)}

    def review(self, pid, approve: bool):
        """تأیید یا رد واریز کارت‌به‌کارت؛ رد کردن، روزهای اشتراک فعال‌شده را پس می‌گیرد."""
        pay = self.store.q("SELECT * FROM payments WHERE id=?", (int(pid),), one=True)
        if not pay or pay["status"] != "review":
            raise ValueError("این پرداخت در انتظار بررسی نیست")
        now = int(time.time())
        if approve:
            if "فعال‌شده" not in (pay["note"] or ""):
                self.activate(pay["phone"], pay["plan"])
            self.store.x("UPDATE payments SET status='paid', paid_at=? WHERE id=?", (now, pay["id"]))
            return
        if "فعال‌شده" in (pay["note"] or ""):
            plan = next((p for p in self.plans() if p["id"] == pay["plan"]), None)
            days = plan["days"] if plan else 7
            self.store.x("UPDATE users SET sub_until=MAX(0, sub_until-?) WHERE phone=?", (days * 86400, pay["phone"]))
        self.store.x("UPDATE payments SET status='rejected' WHERE id=?", (pay["id"],))

    def callback(self, params: dict):
        pid = int(params.get("pid") or params.get("order_id") or 0)
        pay = self.store.q("SELECT * FROM payments WHERE id=?", (pid,), one=True)
        if not pay or pay["status"] == "paid":
            return bool(pay and pay["status"] == "paid")
        if pay["gateway"] == "bezan":
            # بازگشت خریدار از صفحهٔ «بزن به کارت»: وضعیت از خود سرویس خوانده می‌شود؛ «در انتظار» شکست نیست
            st = self.bezan_check(pid)
            return True if st == "paid" else ("pending" if st in ("pending", "needs_review") else False)
        c = self.cfg()
        ok, ref = False, None
        if pay["gateway"] == "zarinpal" and params.get("Status") == "OK":
            host = "sandbox.zarinpal.com" if c["sandbox"] else "payment.zarinpal.com"
            r = _http_json("POST", f"https://{host}/pg/v4/payment/verify.json",
                           {"merchant_id": c["merchant_id"], "amount": pay["amount"] * 10, "authority": params.get("Authority") or pay["authority"]})
            d = r.get("data") or {}
            ok, ref = d.get("code") in (100, 101), d.get("ref_id")
        elif pay["gateway"] == "idpay" and str(params.get("status")) in ("10", "100"):
            r = _http_json("POST", "https://api.idpay.ir/v1.1/payment/verify", {"id": params.get("id") or pay["authority"], "order_id": str(pid)},
                           {"X-API-KEY": c["merchant_id"], "X-SANDBOX": "1" if c["sandbox"] else "0"})
            ok, ref = int(r.get("status") or 0) in (100, 101), (r.get("payment") or {}).get("track_id")
        if ok:
            self.activate(pay["phone"], pay["plan"], pid, str(ref))
        else:
            self.store.x("UPDATE payments SET status='failed' WHERE id=?", (pid,))
        return ok

    # ---------------------------------------------------------- invoice
    GW_NAMES = {"bale": "بله‌پی", "bezan": "کارت‌به‌کارت خودکار", "zarinpal": "زرین‌پال", "idpay": "آیدی‌پی", "card": "کارت‌به‌کارت", "test": "آزمایشی"}

    def my_payments(self, phone) -> dict:
        """پرداخت‌ها و رسیدهای خود کاربر (صفحهٔ حساب) و کارت‌به‌کارتِ نیمه‌تمام برای ادامهٔ پرداخت."""
        rows = self.store.q("SELECT * FROM payments WHERE phone=? AND (status IN ('paid','review') OR created>?) ORDER BY id DESC LIMIT 20",
                            (phone, int(time.time()) - 3 * 86400))
        names = {p["id"]: p["name"] for p in self.plans()}
        items = [{"id": r["id"], "plan": names.get(r["plan"], r["plan"]), "amount": r["amount"], "gateway": self.GW_NAMES.get(r["gateway"], r["gateway"]),
                  "status": r["status"], "created": r["created"], "paid_at": r["paid_at"]} for r in rows]
        pend = next((r for r in rows if r["gateway"] == "card" and r["status"] == "pending" and r["created"] > time.time() - 3 * 86400), None)
        pending = None
        if pend and self.method_ready("card"):
            plan = next((p for p in self.plans() if p["id"] == pend["plan"]), None) or {"name": pend["plan"], "price": pend["amount"]}
            pending = self._card_info(pend["id"], pend["amount"], plan)
        return {"items": items, "pending": pending}

    def invoice(self, phone, pid) -> dict:
        """فاکتور یک پرداخت برای صاحبش (صفحهٔ «پرداخت موفق»)."""
        pay = self.store.q("SELECT * FROM payments WHERE id=? AND phone=?", (int(pid or 0), phone), one=True)
        if not pay:
            raise ValueError("پرداخت پیدا نشد")
        plan = next((p for p in self.plans() if p["id"] == pay["plan"]), None)
        u = self.user(phone) or {}
        names = {"bale": "بله‌پی", "bezan": "کارت‌به‌کارت خودکار", "zarinpal": "زرین‌پال", "idpay": "آیدی‌پی", "card": "کارت‌به‌کارت", "test": "آزمایشی"}
        return {"id": pay["id"], "status": pay["status"], "plan": plan["name"] if plan else pay["plan"], "days": plan["days"] if plan else None,
                "amount": pay["amount"], "gateway": names.get(pay["gateway"], pay["gateway"]), "ref": pay["ref_id"],
                "created": pay["created"], "paid_at": pay["paid_at"], "sub_until": u.get("sub_until"), "phone": phone[:4] + "***" + phone[-3:]}

    # ---------------------------------------------------------- اطلاع‌رسانی عمومی
    def notify_user(self, phone, text, sms_template_key=None, sms_var=None):
        """پیام فوری به کاربر: در بله (اگر ربات را وصل کرده) و با پیامک الگویی (اگر الگوی آن رویداد تعریف شده). بی‌وقفه برای درخواست."""
        import threading

        def run():
            for bot in (self.bale, self.telegram):   # بله و تلگرام (هر کدام که کاربر وصل کرده باشد)
                try:
                    if bot and bot.ready() and bot.cfg().get("notify", True):
                        chat = bot.chat_of(phone)
                        if chat:
                            bot.send(chat, text)
                except Exception:  # noqa: BLE001
                    pass
            s = self.sms_cfg()
            tpl = s.get(sms_template_key) if sms_template_key else None
            if tpl and self.sms_live():
                try:
                    ok, r = self._send_code({**s, "template": tpl}, phone, str(sms_var or ""))
                    self.store.log_request("sms", ok, f"اطلاع‌رسانی ({sms_template_key}) به {phone[:4]}***{phone[-3:]}")
                except Exception:  # noqa: BLE001
                    pass
        threading.Thread(target=run, daemon=True).start()
