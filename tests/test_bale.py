"""آزمون بله: کد ورود (بار اول با تأیید شماره، سپس مستقیم)، بله‌پی خودکار، رد مبلغ نادرست و روش غیرفعال.
سرور بله شبیه‌سازی می‌شود (بدون شبکه)."""
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "server"))
import json
import urllib.request
from bale import Bale, send_instant_opportunity_alert  # noqa: E402
from billing import Billing  # noqa: E402
from store import Store  # noqa: E402


def ok(cond, msg):
    if not cond:
        raise SystemExit("✘ " + msg)
    print("✔ " + msg)


tmp = tempfile.mkdtemp()
st = Store(Path(tmp) / "t.db")
bill = Billing(st)
st.set_setting("billing", {**(st.get_setting("billing") or {}), "free_mode": False})   # این آزمون‌ها حالت پولی را می‌سنجند
bale = Bale(st, bill)
bill.bale = bale
calls = []


def fake_call(method, body=None, timeout=30):
    calls.append((method, body or {}))
    return {"ok": True}


bale.call = fake_call
PHONE, CHAT, UID = "09121234567", 555, 777

# روش‌ها پیش از تنظیم: همه دیده می‌شوند ولی آماده نیستند
ok(not any(c["ready"] for c in bill.login_channels() if c["id"] == "bale"), "کد در بله پیش از تنظیم «فعلاً فعال نیست»")
try:
    bill.send_otp(PHONE, local=False, channel="bale")
    ok(False, "باید خطا می‌داد")
except ValueError as e:
    ok("فعال نیست" in str(e), "درخواست کد بله پیش از فعال‌سازی رد می‌شود")

st.set_setting("bale", {"token": "1:abc", "bot_username": "forsatmelk_bot", "provider_token": "6037000000000000", "otp": True, "pay": True})
ok(bill.login_channels()[1]["ready"], "پس از تنظیم در پنل، «دریافت کد در بله» فعال است")

# ---- کد ورود، بار اول: پیوند ربات و تأیید شماره
r = bill.send_otp(PHONE, local=False, channel="bale")
ok(r["channel"] == "bale" and not r["sent"] and r["link"].startswith("https://ble.ir/forsatmelk_bot?start=otp_"), "بار اول پیوند ربات برمی‌گردد")
nonce = r["link"].split("start=")[1]
bale.handle({"message": {"chat": {"id": CHAT}, "from": {"id": UID}, "text": "/start " + nonce}})
ok(calls[-1][1].get("reply_markup", {}).get("keyboard"), "ربات دکمهٔ «اشتراک شمارهٔ من» را می‌فرستد")
# شمارهٔ کس دیگر پذیرفته نمی‌شود
bale.handle({"message": {"chat": {"id": CHAT}, "from": {"id": UID}, "contact": {"phone_number": "989121234567", "user_id": 999}}})
ok("خودتان" in calls[-1][1]["text"], "شمارهٔ شخص دیگر رد می‌شود")
bale.handle({"message": {"chat": {"id": CHAT}, "from": {"id": UID}, "contact": {"phone_number": "989121234567", "user_id": UID}}})
txt = calls[-1][1]["text"]
code = "".join(ch for ch in txt.split("کد ورود شما به فرصت ملک:")[1].split("\n")[0] if ch.isdigit())
ok(len(code) == 5, f"پس از تأیید شماره، کد در بله ارسال شد ({code})")
res = bill.verify_otp(PHONE, code)
ok(res["token"] and res["user"]["phone"] == PHONE, "ورود با کد بله موفق است")

# ---- بار دوم: کد مستقیم
st.x("UPDATE otps SET sent_at=0")
r = bill.send_otp(PHONE, local=False, channel="bale")
ok(r["sent"] and calls[-1][0] == "sendMessage" and calls[-1][1]["chat_id"] == CHAT, "بار دوم کد مستقیم در بله ارسال می‌شود")

# ---- بله‌پی
st.set_setting("billing", {"free_mode": False, "monthly_price": 500000, "monthly_days": 30, "pay_methods": ["bale", "card"], "trial_enabled": False})
ms = {m["id"]: m["ready"] for m in bill.methods_public()}
ok(ms["bale"] and not ms["card"] and not ms["zarinpal"], "بله‌پی آماده؛ کارت‌به‌کارت (بی‌شماره کارت) و زرین‌پال «فعلاً فعال نیست»")
try:
    bill.start(PHONE, "monthly", "http://x/cb", local=False, method="zarinpal")
    ok(False, "باید خطا می‌داد")
except ValueError as e:
    ok("فعال نیست" in str(e), "انتخاب روش غیرفعال پیام «فعلاً فعال نیست» می‌دهد")
r = bill.start(PHONE, "monthly", "http://x/cb", local=False, method="bale")
pid = r["payment_id"]
inv = calls[-1]
ok(r["bale"]["sent"] and inv[0] == "sendInvoice" and inv[1]["prices"][0]["amount"] == 5000000 and inv[1]["currency"] == "IRR", "صورت‌حساب ۵۰۰٬۰۰۰ تومانی (ریال) در بله ارسال شد")
payload = inv[1]["payload"]
# پیش‌پرداخت با مبلغ نادرست رد می‌شود
bale.handle({"pre_checkout_query": {"id": "q1", "invoice_payload": payload, "total_amount": 100}})
ok(calls[-1] == ("answerPreCheckoutQuery", {"pre_checkout_query_id": "q1", "ok": False, "error_message": calls[-1][1].get("error_message")}), "پیش‌پرداخت با مبلغ نادرست رد می‌شود")
# بار جعلی (امضای نادرست)
bale.handle({"pre_checkout_query": {"id": "q2", "invoice_payload": f"pay:{pid}:deadbeefdeadbeef", "total_amount": 5000000}})
ok(calls[-1][1]["ok"] is False, "صورت‌حساب جعلی رد می‌شود")
bale.handle({"pre_checkout_query": {"id": "q3", "invoice_payload": payload, "total_amount": 5000000}})
ok(calls[-1][1]["ok"] is True, "پیش‌پرداخت معتبر پذیرفته می‌شود")
before = bill.user(PHONE)["days_left"]
bale.handle({"message": {"chat": {"id": CHAT}, "from": {"id": UID}, "successful_payment": {"invoice_payload": payload, "total_amount": 5000000, "provider_payment_charge_id": "BP-123"}}})
u = bill.user(PHONE)
pay = st.q("SELECT * FROM payments WHERE id=?", (pid,), one=True)
ok(u["active"] and u["days_left"] == before + 30 and pay["status"] == "paid" and pay["ref_id"] == "BP-123", "پس از پرداخت، اشتراک خودکار فعال و پرداخت ثبت شد")
ok(any(c[0] == "sendMessage" and "پرداخت شما دریافت شد" in c[1].get("text", "") and "فاکتور" in c[1]["text"] for c in calls[-3:]), "رسید و فاکتور فوراً در بله ارسال شد")
inv = bill.invoice(PHONE, pid)
ok(inv["status"] == "paid" and inv["amount"] == 500000 and inv["gateway"] == "بله‌پی", "فاکتور در سایت آماده است")
# تکرار پیام پرداخت، اشتراک را دوبار تمدید نمی‌کند
bale.handle({"message": {"chat": {"id": CHAT}, "from": {"id": UID}, "successful_payment": {"invoice_payload": payload, "total_amount": 5000000}}})
ok(bill.user(PHONE)["days_left"] == before + 30, "پیام تکراری پرداخت، اشتراک را دوبار تمدید نمی‌کند")
try:
    bill.invoice("09350000000", pid)
    ok(False, "باید خطا می‌داد")
except ValueError:
    ok(True, "فاکتور هر کاربر فقط برای خودش باز می‌شود")

# ---- هشدار فوری فرصت ملکی (send_instant_opportunity_alert)
class DummyResponse:
    def __init__(self, status):
        self.status = status
    def __enter__(self):
        return self
    def __exit__(self, *args):
        pass

sent_reqs = []
def fake_urlopen(req, timeout=5):
    sent_reqs.append(req)
    return DummyResponse(200)

orig_urlopen = urllib.request.urlopen
urllib.request.urlopen = fake_urlopen

try:
    deal = {
        "neighborhood": "سعادت‌آباد",
        "area": 110,
        "age": 5,
        "total_price_billion": 12.5,
        "listed_sqm": 113.6,
        "discount_pct": 18,
        "potential_profit_billion": 2.7,
        "source_url": "https://divar.ir/v/test",
        "risk_score": 10
    }
    res = send_instant_opportunity_alert(CHAT, deal, "test_token")
    ok(res is True, "ارسال بلادرنگ آگهی شکار شده با موفقیت انجام شد")
    ok(len(sent_reqs) == 1, "درخواست HTTP ارسال شد")
    req_body = json.loads(sent_reqs[0].data.decode("utf-8"))
    ok("🟢 تایید اولیه سند رسمی" in req_body["text"], "علامت سطح ریسک پایین 🟢 به‌درستی نمایش داده شد")
    ok(req_body["chat_id"] == CHAT, "chat_id به‌درستی ست شد")

    # تست ریسک متوسط
    deal["risk_score"] = 50
    send_instant_opportunity_alert(CHAT, deal, "test_token")
    req_body = json.loads(sent_reqs[-1].data.decode("utf-8"))
    ok("🟡 نیازمند استعلام سند ثبتی" in req_body["text"], "علامت سطح ریسک متوسط 🟡 به‌درستی نمایش داده شد")

    # تست ریسک بالا
    deal["risk_score"] = 80
    send_instant_opportunity_alert(CHAT, deal, "test_token")
    req_body = json.loads(sent_reqs[-1].data.decode("utf-8"))
    ok("🔴 هشدار: احتمال آگهی صوری" in req_body["text"], "علامت سطح ریسک بالا 🔴 به‌درستی نمایش داده شد")

finally:
    urllib.request.urlopen = orig_urlopen

# شمارهٔ تازه (وصل‌نشده به ربات) دو بار پشت سر هم «دریافت کد در بله» می‌زند: هر دو بار پیوند ربات برمی‌گردد (گیر نمی‌کند)
NEWP = "09015550000"
r1 = bill.send_otp(NEWP, local=False, channel="bale")
r2 = bill.send_otp(NEWP, local=False, channel="bale")
ok(not r1["sent"] and r1["link"] and not r2["sent"] and "start=otp_" in r2["link"], "درخواست دوباره در مهلت ۹۰ ثانیه: باز هم پیوند ربات (نه خطای «کد قبلی هنوز معتبر است»)")
try:
    bill.send_otp(PHONE, local=False, channel="bale")
    bill.send_otp(PHONE, local=False, channel="bale")
    ok(False, "شمارهٔ وصل‌شده باید محدودیت ارسال دوباره داشته باشد")
except ValueError as e:
    ok("ثانیه" in str(e), "شمارهٔ وصل‌شده: محدودیت ارسال دوباره همچنان برقرار است")

# تلگرام از واسط: Cloudflare Worker و اتصال مستقیم همان POST؛ اسکریپت گوگل با relay_get بدنه را در کوئری با GET می‌فرستد
from bale import Telegram  # noqa: E402
import urllib.parse  # noqa: E402
tg = Telegram(st, bill)
TOK = "123:abc"
body = {"chat_id": 5, "text": "سلام فرصت ملک"}
r0 = tg.request({"token": TOK, "api_base": ""}, "sendMessage", body)
ok(r0.get_method() == "POST" and r0.full_url == "https://api.telegram.org/bot123:abc/sendMessage" and json.loads(r0.data)["text"] == body["text"], "اتصال مستقیم: POST عادی")
r1 = tg.request({"token": TOK, "api_base": "https://x.y.workers.dev"}, "sendMessage", body)
ok(r1.get_method() == "POST" and r1.full_url == "https://x.y.workers.dev/bot123:abc/sendMessage", "Cloudflare Worker: بدون تغییر، POST عادی")
GS = "https://script.google.com/macros/s/ID/exec"
r2 = tg.request({"token": TOK, "api_base": GS}, "sendMessage", body)
ok(r2.get_method() == "POST" and r2.get_header("User-agent") == "Mozilla/5.0" and "?path=bot123:abc/sendMessage" in r2.full_url, "اسکریپت گوگل بدون گزینهٔ GET: همان POST قبلی (سازگار با اسکریپت قدیمی)")
r3 = tg.request({"token": TOK, "api_base": GS, "relay_get": True}, "sendMessage", body)
q = urllib.parse.parse_qs(urllib.parse.urlsplit(r3.full_url).query)
ok(r3.get_method() == "GET" and r3.data is None and r3.get_header("User-agent") == "Mozilla/5.0", "اسکریپت گوگل با گزینهٔ GET: درخواست GET با User-Agent مرورگر")
ok(q["path"] == ["bot123:abc/sendMessage"] and json.loads(q["body"][0]) == body, "بدنه URL-encoded در پارامتر body و مسیر در path")
r4 = tg.request({"token": TOK, "api_base": GS, "relay_get": True}, "sendMessage", {"chat_id": 5, "text": "ی" * 3000})
ok(r4.get_method() == "POST", "پیام خیلی بلند (نشانی طولانی): همان POST عادی")
print("همهٔ آزمون‌های بله موفق بود.")
