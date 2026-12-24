/* لایهٔ داده: فقط دادهٔ واقعی سرور. تنظیمات و آمار داخل خود HTML می‌آید (window.APP_BOOT)
   و بقیه از API خوانده می‌شود؛ هیچ حالت نمونه یا جایگزینی وجود ندارد. */
const DataLayer = (() => {
  const RENT_RATE = 0.03;
  const BOOT = window.APP_BOOT;
  const config = BOOT.config;
  let stats = BOOT.stats, me = null;
  const tok = { get() { try { return localStorage.getItem("fy:token") || ""; } catch { return ""; } },
                set(v) { try { v ? localStorage.setItem("fy:token", v) : localStorage.removeItem("fy:token"); } catch { /* حالت خصوصی */ } cookie(v); } };
  // کوکی fy_t: سرور صفحهٔ آگهی را از همان اول برای کاربر واردشده (مشترک بدون قفل) می‌سازد
  const cookie = (v) => { try { document.cookie = "fy_t=" + (v || "") + "; path=/; SameSite=Lax" + (v ? "; max-age=2592000" : "; max-age=0") + (location.protocol === "https:" ? "; Secure" : ""); } catch { /* */ } };
  cookie(tok.get());
  const H = () => ({ "content-type": "application/json", "x-user-token": tok.get() });
  // هر درخواست سقف زمانی دارد (۱۲ ثانیه؛ ارسال عکس رسید ۶۰ ثانیه). خواندن‌ها (GET) اگر روی اینترنت ناپایدار
  // قطع شوند یک بار دیگر خودکار فرستاده می‌شوند؛ ارسال‌ها (پرداخت، ثبت‌نام) هرگز تکرار نمی‌شوند.
  const SLOW = "ارتباط با سرور کند است؛ دوباره امتحان کنید";
  const once = (url, opt, ms) => {
    const ac = new AbortController(), t = setTimeout(() => ac.abort(), ms);
    return window.fetch(url, { ...opt, signal: ac.signal }).finally(() => clearTimeout(t));
  };
  const fetch = (url, opt = {}) => {
    const big = typeof opt.body === "string" && opt.body.length > 200000;
    const first = once(url, opt, big ? 60000 : 12000);
    return (opt.method ? first : first.catch(() => once(url, opt, 20000)))
      .catch((e) => { throw e && e.name === "AbortError" ? new Error(SLOW) : e; });
  };

  async function init() {
    if (tok.get()) await fetch("api/me", { headers: H() }).then(async (r) => { if (r.ok) me = (await r.json()).user; }).catch(() => {});
    return { config, stats, me };
  }

  const qs = (f) => new URLSearchParams(Object.entries(f).filter(([, v]) => v !== "" && v != null && v !== 0 && v !== false)).toString();
  async function json(r) { const j = await r.json().catch(() => ({})); if (!r.ok) throw new Error(j.error || "خطا"); return j; }

  async function search(f) {
    // شهر انتخاب شده: نتیجه فقط همان شهرهاست؛ استان در نشانی فقط دامنهٔ فهرست شهرها را نگه می‌دارد
    if (f.city && f.province) f = { ...f, province: "" };
    // نقطه‌های نقشه (تا ۳۰۰۰ مورد، چند صد کیلوبایت) فقط برای صفحهٔ جست‌وجو که نقشه دارد
    return json(await fetch("/api/listings?" + qs(f.points ? f : { ...f, points: "0" }), { headers: H() }));
  }
  async function get(id) {
    // دادهٔ همین آگهی که سرور همراه صفحه فرستاده (یک بار؛ بعد از ورود/خروج دوباره از سرور خوانده می‌شود)
    const pre = window.AD_PRELOAD;
    if (pre && pre.id === id && pre.data) { window.AD_PRELOAD = null; return pre.data; }
    const r = await fetch("api/listing/" + encodeURIComponent(id), { headers: H() });
    return r.ok ? r.json() : null;
  }
  async function districts(city, deal) {
    if (!city) return { items: [] };
    return json(await fetch("api/districts?" + qs({ city, deal })));
  }
  // همهٔ محله‌های یک شهر برای نقشهٔ زنده (همهٔ نوع‌ها، با مرکز محله)
  async function districtMap(city) {
    return json(await fetch("api/district_map?" + qs({ city })));
  }
  async function market(city, deal, kind) {
    return json(await fetch("api/market?" + qs({ city, deal, kind })));
  }

  /* ---------- حساب کاربری ---------- */
  async function requestOtp(phone, channel = "sms") {
    return json(await fetch("api/auth/otp", { method: "POST", headers: H(), body: JSON.stringify({ phone, channel }) }));
  }
  async function verifyOtp(phone, code) {
    const r = await json(await fetch("api/auth/verify", { method: "POST", headers: H(), body: JSON.stringify({ phone, code }) }));
    tok.set(r.token); me = r.user;
    return { ...r.user, trial_started: r.trial_days || 0 };
  }
  // حساب کامل: ثبت‌نام، ورود با رمز، بازیابی رمز و ویرایش مشخصات
  const post = async (path, body) => json(await fetch("api/" + path, { method: "POST", headers: H(), body: JSON.stringify(body) }));
  const sess = (r) => { tok.set(r.token); me = r.user; return { ...r.user, trial_started: r.trial_days || 0 }; };
  async function register(d) { return sess(await post("auth/register", d)); }
  async function login(ident, password) { return sess(await post("auth/login", { ident, password })); }
  async function resetRequest(ident, channel) { return post("auth/reset/request", { ident, channel }); }
  async function resetCode(ident, code, password) { return sess(await post("auth/reset/code", { ident, code, password })); }
  async function resetToken(token, password) { return sess(await post("auth/reset/token", { token, password })); }
  async function saveProfile(d) { const r = await post("me/profile", d); me = r.user; return r.user; }
  async function refreshMe() {
    if (!tok.get()) return (me = null);
    me = (await json(await fetch("api/me", { headers: H() }))).user;
    if (!me) tok.set("");
    return me;
  }
  async function logout() {
    await fetch("api/auth/logout", { method: "POST", headers: H(), body: "{}" }).catch(() => {});
    tok.set(""); me = null;
  }
  async function submitReceipt(payment_id, tracking, image) {
    return json(await fetch("api/pay/receipt", { method: "POST", headers: H(), body: JSON.stringify({ payment_id, tracking, image }) }));
  }
  /* ---------- پشتیبانی ---------- */
  const tkeys = { get: () => { try { return JSON.parse(localStorage.getItem("ticket_keys") || "[]"); } catch { return []; } },
    add: (k) => { try { localStorage.setItem("ticket_keys", JSON.stringify([k, ...tkeys.get()].slice(0, 20))); } catch { /* */ } } };
  const TKH = () => ({ ...H(), "x-ticket-keys": tkeys.get().join(",") });
  async function tickets() {
    return json(await fetch("api/tickets", { headers: TKH() }));
  }
  async function createTicket(body) {
    const r = await json(await fetch("api/tickets", { method: "POST", headers: TKH(), body: JSON.stringify(body) }));
    if (r.key) tkeys.add(r.key);
    return r;
  }
  async function replyTicket(id, body, image) {
    return json(await fetch(`api/tickets/${id}/reply`, { method: "POST", headers: TKH(), body: JSON.stringify({ body, image }) }));
  }
  async function seenTicket(id) { return fetch(`api/tickets/${id}/seen`, { method: "POST", headers: TKH(), body: "{}" }).catch(() => {}); }
  async function ticketImage(mid) {
    const r = await fetch(`api/ticket-img/${mid}`, { headers: TKH() });
    if (!r.ok) throw new Error("فایل پیدا نشد");
    return URL.createObjectURL(await r.blob());
  }
  async function flag(id, reason) {
    return json(await fetch(`api/listing/${encodeURIComponent(id)}/flag`, { method: "POST", headers: H(), body: JSON.stringify({ reason }) }));
  }
  async function startPayment(plan, method) {
    return json(await fetch("api/pay/start", { method: "POST", headers: H(), body: JSON.stringify({ plan, method }) }));
  }
  async function payCheck(pid) { return json(await fetch("api/pay/check?pid=" + encodeURIComponent(pid), { headers: H() })); }
  async function invoice(pid) {
    return json(await fetch("api/pay/invoice?" + qs({ pid }), { headers: H(), cache: "no-store" }));
  }

  return { init, search, get, market, districtMap, districts, requestOtp, verifyOtp, register, login, resetRequest, resetCode, resetToken, saveProfile, refreshMe, logout, startPayment, payCheck, invoice, submitReceipt, flag, tickets, createTicket, replyTicket, seenTicket, ticketImage,
    get config() { return config; }, get stats() { return stats; }, set stats(v) { if (v) stats = v; }, get me() { return me; }, RENT_RATE };
})();
