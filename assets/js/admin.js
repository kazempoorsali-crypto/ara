/* پنل مدیریت فرصت ملک — فقط روی سرور کار می‌کند */
(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const fa = (n) => Number(n || 0).toLocaleString("fa-IR");
  const when = (t) => (t ? new Date(t * 1000).toLocaleString("fa-IR", { dateStyle: "short", timeStyle: "short" }) : "—");
  const money = (v) => (!v ? "—" : v >= 1e9 ? fa(+(v / 1e9).toFixed(2)) + " میلیارد" : v >= 1e6 ? fa(Math.round(v / 1e6)) + " میلیون" : fa(v));
  let token = sessionStorage.getItem("ara-admin") || "";
  let S = null, tab = location.hash.slice(1) || "dash", timer = null;

  /* به‌روزرسانی خودکار از گیت‌هاب: وضعیت، روشن/خاموش و «به‌روزرسانی الان» */
  function autoBox(u) {
    if (!u) return "";
    const ago = (t) => t ? fa(Math.max(0, Math.round((Date.now() / 1000 - t) / 60))) + " دقیقه پیش" : "هنوز نه";
    const st = !u.active ? "غیرفعال (سرور زیر systemd اجرا نمی‌شود)" : !u.enabled ? "خاموش" : u.last_error ? "خطا: " + esc(u.last_error) : "روشن · آخرین بررسی " + ago(u.last_check);
    return `<div class="note" style="margin-bottom:18px;display:flex;flex-wrap:wrap;gap:10px;align-items:center" data-au>
      <span>🔄 <b>به‌روزرسانی خودکار از گیت‌هاب</b>: ${st}${u.local ? ` · نسخه <bdi dir="ltr">${esc(u.local)}</bdi>` : ""}${u.last_update ? " · آخرین نصب " + ago(u.last_update) : ""}</span>
      <label style="display:flex;gap:6px;align-items:center"><input type="checkbox" data-au-on ${u.enabled ? "checked" : ""}> خودکار</label>
      <button type="button" class="btn" data-au-now>به‌روزرسانی الان</button></div>`;
  }
  /* کلید «رایگان / پولی»: در داشبورد و بخش اشتراک؛ فقط با تأیید مدیر عوض می‌شود */
  function modeBox() {
    const free = !!S.billing.free_mode;
    return `<div class="panel" style="margin-bottom:18px;border:2px solid ${free ? "#1f9d63" : "#d5a626"}" data-mode-box>
      <h2>${free ? "🎁 سایت الان رایگان است" : "💳 سایت الان پولی است"}</h2>
      <p class="hint">${free ? "هر کس عضو شود، بدون پرداخت به همهٔ امکانات می‌رسد. مهمان‌ها دعوت به عضویت رایگان می‌بینند و خرید اشتراک بسته است." : "امکانات کامل فقط برای مشترکان باز است و خرید اشتراک فعال است."}</p>
      <div style="display:flex;flex-wrap:wrap;gap:10px" role="radiogroup" aria-label="حالت استفاده از سایت">
        <button type="button" class="btn ${free ? "btn--hot" : "btn--line"}" role="radio" aria-checked="${free}" data-mode="free">رایگان برای همهٔ اعضا</button>
        <button type="button" class="btn ${free ? "btn--line" : "btn--hot"}" role="radio" aria-checked="${!free}" data-mode="paid">پولی (با اشتراک)</button></div>
      <p class="hint" style="margin-top:10px">این حالت خودکار عوض نمی‌شود؛ هر وقت خواستید همین‌جا تغییرش دهید.</p></div>`;
  }
  document.addEventListener("click", async (e) => {
    const m = e.target.closest("[data-mode]");
    if (!m) return;
    const free = m.dataset.mode === "free";
    if (free === !!S.billing.free_mode) return;
    const warn = !free && !S.plans.length ? "\n\nتوجه: هنوز هیچ تعرفه‌ای تعیین نشده است؛ تا تعیین نکنید کسی نمی‌تواند بخرد." : "";
    if (!confirm(free ? "سایت رایگان شود؟ همهٔ اعضا بدون پرداخت به همهٔ امکانات می‌رسند." : "سایت پولی شود؟ از همین لحظه فقط مشترکان به امکانات کامل دسترسی دارند." + warn)) return;
    try { await api("admin/settings", { billing: { free_mode: free } }); S = await api("admin/state"); document.querySelectorAll("[data-mode-box]").forEach((b) => { b.outerHTML = modeBox(); }); toast(free ? "سایت رایگان شد" : "سایت پولی شد"); }
    catch (err) { toast(err.message); }
  });
  document.addEventListener("click", async (e) => {
    const now = e.target.closest("[data-au-now]"), on = e.target.closest("[data-au-on]");
    if (now) {
      now.disabled = true; now.textContent = "در حال بررسی…";
      try {
        const r = await api("admin/update_now", {});
        if (r.updated) { toast("نسخهٔ " + r.version + " نصب شد؛ سایت چند ثانیه دیگر تازه می‌شود"); setTimeout(() => location.reload(), 9000); }
        else toast(r.error ? "خطا: " + r.error : "سایت همین الان آخرین نسخه است (" + r.version + ")");
      } catch (err) { toast(err.message); }
      now.disabled = false; now.textContent = "به‌روزرسانی الان";
    } else if (on) {
      try { await api("admin/settings", { autoupdate: { enabled: on.checked } }); toast(on.checked ? "به‌روزرسانی خودکار روشن شد" : "به‌روزرسانی خودکار خاموش شد"); }
      catch (err) { toast(err.message); }
    }
  });
  function toast(m) { const t = $("#toast"); t.textContent = m; t.classList.add("is-on"); clearTimeout(toast.t); toast.t = setTimeout(() => t.classList.remove("is-on"), 2800); }
  async function api(path, body) {
    const r = await fetch("api/" + path, { method: body ? "POST" : "GET", headers: { "content-type": "application/json", "x-admin-token": token }, body: body ? JSON.stringify(body) : undefined });
    const j = await r.json().catch(() => ({}));
    if (r.status === 401) { token = ""; sessionStorage.removeItem("ara-admin"); login(); throw new Error("401"); }
    if (!r.ok) throw new Error(j.error || "خطا");
    return j;
  }

  /* ---------- ورود ---------- */
  async function login() {
    clearInterval(timer);
    let cfg;
    try { cfg = await (await fetch("api/config")).json(); }
    catch { $("#root").innerHTML = `<div class="login"><div class="panel" style="max-width:520px"><h2>پنل مدیریت فقط با سرور محلی کار می‌کند</h2><p class="muted">فایل <b>start-windows.bat</b> (ویندوز) یا <b>start-mac-linux.sh</b> را اجرا کنید؛ سپس نشانی <code>http://127.0.0.1:8000/admin.html</code> باز می‌شود.</p></div></div>`; return; }
    const setup = !cfg.admin_ready;
    $("#root").innerHTML = `<div class="login"><form id="lf">
      <div class="brand"><svg class="brand__mark" viewBox="0 0 48 48"><rect width="48" height="48" rx="14" fill="#13201c"/><path d="M10 31c4.5-3.4 9-3.4 13.5 0s9 3.4 13.5 0" stroke="#7fc7a6" stroke-width="2.6" fill="none" stroke-linecap="round"/><path d="M14 25l10-10 10 10" stroke="#fffdf9" stroke-width="2.8" fill="none" stroke-linecap="round" stroke-linejoin="round"/><circle cx="35" cy="13" r="3.4" fill="#e0531f"/></svg><span class="brand__txt"><b>پنل مدیریت</b><small>${esc(cfg.site.name)}</small></span></div>
      <h2 style="font-size:20px">${setup ? "تعیین رمز مدیر" : "ورود"}</h2>
      ${setup ? '<p class="muted small">اولین ورود است. رمزی دست‌کم ۶ نویسه انتخاب کنید و آن را جایی نگه دارید.</p>' : ""}
      <input class="input" type="password" name="pw" placeholder="رمز" required minlength="6" autocomplete="${setup ? "new-password" : "current-password"}">
      ${setup ? '<input class="input" type="password" name="pw2" placeholder="تکرار رمز" required minlength="6" autocomplete="new-password">' : ""}
      <button class="btn btn--ink btn--lg">${setup ? "ذخیره و ورود" : "ورود"}</button>
      <p class="note" data-err role="alert" hidden></p>
      <a class="btn btn--ghost" href="./">بازگشت به سایت</a>
    </form></div>`;
    $("#lf").addEventListener("submit", async (e) => {
      e.preventDefault();
      const f = e.target, btn = f.querySelector("button"), out = f.querySelector("[data-err]");
      if (setup && f.pw.value !== f.pw2.value) { toast("رمزها یکسان نیستند"); return; }
      out.hidden = true; btn.disabled = true; btn.textContent = "در حال ورود…";
      try {
        const r = await fetch("api/admin/" + (setup ? "setup" : "login"), { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify({ password: f.pw.value }) });
        const j = await r.json().catch(() => ({}));
        if (!r.ok) throw new Error(j.error || `سرور پاسخ درستی نداد (کد ${r.status})`);
        token = j.token; sessionStorage.setItem("ara-admin", token); btn.textContent = "رمز درست بود؛ پنل باز می‌شود…"; await load();
      } catch (err) {
        out.textContent = err instanceof TypeError ? "ارتباط با سرور قطع شد؛ دوباره بزنید." : err.message || "ورود ناموفق"; out.hidden = false;   // پیام می‌ماند تا خوانده شود
        btn.disabled = false; btn.textContent = setup ? "ذخیره و ورود" : "ورود";
      }
    });
  }

  /* ---------- اسکلت ---------- */
  const TABS = [["dash", "داشبورد"], ["visits", "بازدید سایت"], ["ingest", "دریافت آگهی‌ها"], ["valuation", "ارزش‌گذاری و امتیاز"], ["excluded", "آگهی‌های کنارگذاشته"], ["users", "کاربران و پرداخت‌ها"], ["support", "پشتیبانی و تیکت‌ها"], ["flags", "گزارش‌های کاربران"], ["articles", "مقاله‌ها و سئو"], ["billing", "اشتراک، درگاه و پیامک"], ["site", "تنظیمات سایت"], ["security", "رمز عبور"]];
  async function load() {
    try { S = await api("admin/state"); } catch (e) {
      if (e.message === "401") return;
      if (S) { toast(e.message); return; }
      $("#root").innerHTML = `<div class="login"><form id="rt"><h2 style="font-size:20px">پنل باز نشد</h2><p class="note" role="alert">${esc(e instanceof TypeError ? "ارتباط با سرور قطع شد." : e.message)}</p><button class="btn btn--ink btn--lg">تلاش دوباره</button></form></div>`;
      $("#rt").addEventListener("submit", (ev) => { ev.preventDefault(); ev.target.querySelector("button").disabled = true; load(); });
      return;
    }
    $("#root").innerHTML = `<div class="adm">
      <aside class="side">
        <a class="brand" href="./" target="_blank"><svg class="brand__mark" viewBox="0 0 48 48"><rect width="48" height="48" rx="14" fill="#fffdf9" fill-opacity=".08"/><path d="M10 31c4.5-3.4 9-3.4 13.5 0s9 3.4 13.5 0" stroke="#7fc7a6" stroke-width="2.6" fill="none" stroke-linecap="round"/><path d="M14 25l10-10 10 10" stroke="#fffdf9" stroke-width="2.8" fill="none" stroke-linecap="round" stroke-linejoin="round"/><circle cx="35" cy="13" r="3.4" fill="#e0531f"/></svg><span class="brand__txt"><b>${esc(S.site.name)}</b><small>پنل مدیریت</small></span></a>
        ${TABS.map(([k, n]) => `<button data-tab="${k}" class="${tab === k ? "is-on" : ""}">${n}${k === "excluded" && S.stats.excluded ? `<span class="badge">${fa(S.stats.excluded)}</span>` : ""}${k === "support" && S.tickets_unread ? `<span class="badge">${fa(S.tickets_unread)}</span>` : ""}${k === "flags" && S.flags && S.flags.review ? `<span class="badge">${fa(S.flags.review)}</span>` : ""}</button>`).join("")}
        <div class="side__foot"><a href="./" target="_blank">مشاهده سایت ↗</a><a href="#" id="logout">خروج</a></div>
      </aside>
      <main class="main" id="main"></main>
    </div>`;
    $$(".side [data-tab]").forEach((b) => b.addEventListener("click", () => { tab = b.dataset.tab; location.hash = tab; load(); }));
    $("#logout").addEventListener("click", (e) => { e.preventDefault(); token = ""; sessionStorage.removeItem("ara-admin"); login(); });
    ({ dash, visits: visitsTab, ingest, valuation: valuationTab, excluded, users, support, flags: flagsTab, articles, billing, site, security }[tab] || dash)();
    clearInterval(timer);
    if (tab === "dash" || tab === "ingest" || tab === "valuation") timer = setInterval(refreshLive, 15000);
  }
  async function refreshLive() {
    if (document.hidden || document.activeElement?.matches("input,select,textarea")) return;
    try { S = await api("admin/state"); ({ dash, ingest, valuation: valuationTab }[tab])?.(); } catch { /* سکوت */ }
  }
  const main = () => $("#main");
  const statusLine = () => {
    const st = S.status, cfg = S.ingest;
    const cls = st.error ? "err" : cfg.enabled ? "on" : "";
    const next = st.next_at ? Math.max(0, st.next_at - Date.now() / 1000) : null;
    return `<div class="status ${cls}"><i></i><b>${cfg.enabled ? (st.error ? "خطا در دریافت" : "دریافت فعال است") : "دریافت خاموش است"}</b>
      <span class="muted">${st.error ? esc(st.error) : st.last ? "آخرین کار: " + esc(st.last) + " · " + when(st.last_at) : ""}</span>
      ${cfg.enabled && next != null && !st.error ? `<span class="muted">نوبت بعد: ${fa(Math.round(next))} ثانیه دیگر</span>` : ""}</div>`;
  };

  /* ---------- داشبورد ---------- */
  function dash() {
    const st = S.stats, cfg = S.ingest;
    const missing = [];
    if (!S.plans.length) missing.push("تعرفه اشتراک");
    if (!S.billing.merchant_id && !S.billing.card_number && !S.billing.test_mode) missing.push("درگاه پرداخت یا شمارهٔ کارت");
    if (!S.sms_live && !(S.bale && S.bale.otp && S.bale.token)) missing.push("روش ارسال کد ورود: سامانه پیامک یا پیام‌رسان بله (در «اشتراک، درگاه و پیامک»)");
    if (S.billing.test_mode) missing.push("خاموش کردن «حالت آزمایشی پرداخت» (از اینترنت کار نمی‌کند، ولی پیش از انتشار خاموشش کنید)");
    main().innerHTML = `<h1>داشبورد</h1><p class="muted">نمای کلی سایت و موتور دریافت آگهی${S.version ? ` · نسخهٔ نصب‌شده: <bdi dir="ltr">v ${esc(S.version.replace("|", " — "))}</bdi>` : ""}</p>
      ${missing.length ? `<div class="note" style="margin-bottom:18px">برای شروع: ${missing.join("، ")} را در بخش «اشتراک، درگاه و پیامک» تنظیم کنید.</div>` : ""}
      ${S.disk_free != null && S.disk_free < 2e9 ? `<div class="note" role="alert" style="margin-bottom:18px"><b>فضای دیسک سرور رو به اتمام است: ${fa(Math.round(S.disk_free / 1e6))} مگابایت مانده.</b> اگر پر شود، آگهی تازه و نسخهٔ تازه نصب نمی‌شود.</div>` : ""}
      ${S.counting ? '<p class="hint">آگهی‌ها در حال شمارش‌اند؛ عددها چند لحظه دیگر می‌آیند.</p>' : ""}
      ${modeBox()}
      ${autoBox(S.autoupdate)}
      <div class="kpis">
        <div><b>${fa(st.total)}</b><span>آگهی فعال</span></div>
        <div><b>${fa(st.today)}</b><span>جدید در ۲۴ ساعت</span></div>
        <div><b>${fa(st.detailed)}</b><span>دارای جزئیات کامل</span></div>
        <div><b>${fa(S.pending_details)}</b><span>در صف جزئیات</span></div>
        <div><b>${fa(S.hour)} / ${fa(cfg.hourly_limit)}</b><span>درخواست در ساعت گذشته</span></div>
        <div><b>${fa(st.ranked)}</b><span>آگهی دارای امتیاز</span></div>
        <div><b>${fa(st.excluded)}</b><span>کنارگذاشته (پرت، تکراری، ...)</span></div>
        <div><b>${fa(S.users.total)}</b><span>کاربر ثبت‌نام‌کرده</span></div>
        <div><b>${fa(S.users.active)}</b><span>اشتراک فعال</span></div>
      </div>
      <div class="panel"><h2>وضعیت دریافت <button class="btn btn--line btn--sm" data-go="ingest">تنظیمات دریافت</button></h2>${statusLine()}
        <p class="hint">با سقف ${fa(cfg.hourly_limit)} درخواست در ساعت، هر ${fa(Math.round(3600 / cfg.hourly_limit))} ثانیه یک درخواست به دیوار ارسال می‌شود. هر درخواست فهرست تا ۲۴ تا ۳۰ آگهی خلاصه، و هر درخواست جزئیات یک آگهی کامل (عکس‌ها، متراژ، توضیحات) می‌آورد.</p></div>
      <div class="panel"><h2>مکان محله‌ها روی نقشه</h2>${(() => { const g = S.geo || {}, st = g.stats || {}; return `<p>${g.centers || 0} محله از ${g.districts || 0} محلهٔ دارای آگهی مکان دارند (از آگهی‌های دارای مختصات دقیق یا از روی نام در OpenStreetMap).</p>
        <p class="hint">مکان‌یابی خودکار در پس‌زمینه: ${st.found || 0} پیدا شد، ${st.notfound || 0} پیدا نشد، ${st.errors || 0} خطای شبکه${st.at ? "؛ آخرین اجرا " + when(st.at) : "؛ هنوز اجرا نشده"}.${st.errors && !st.found ? ' <b class="bad">سرور به OpenStreetMap دسترسی ندارد؛ تنظیم پروکسی خروجی را در «دریافت آگهی‌ها» بررسی کنید.</b>' : ""}${st.last_error ? `<br>آخرین خطا: <span class="bad" dir="ltr">${esc(st.last_error)}</span>` : ""}</p>`; })()}</div>
      <div class="panel"><h2>آخرین رویدادها</h2><div class="tbl-scroll"><table class="tbl"><thead><tr><th>زمان</th><th>نوع</th><th>نتیجه</th><th>شرح</th></tr></thead><tbody>
        ${S.log.slice(0, 20).map((r) => `<tr><td>${when(r.at)}</td><td>${{ search: "فهرست", detail: "جزئیات", test: "آزمون", discover: "کشف شناسه", sms: "پیامک" }[r.kind] || r.kind}</td><td class="${r.ok ? "ok" : "bad"}">${r.ok ? "موفق" : "خطا"}</td><td>${esc(r.note)}</td></tr>`).join("") || '<tr><td colspan="4" class="muted">هنوز درخواستی ارسال نشده است.</td></tr>'}
      </tbody></table></div></div>`;
    $$("[data-go]").forEach((b) => b.addEventListener("click", () => { tab = b.dataset.go; location.hash = tab; load(); }));
  }

  /* ---------- بازدید سایت ---------- */
  let vDays = 30;
  async function visitsTab() {
    main().innerHTML = `<h1>بازدید سایت</h1><p class="muted">در حال خواندن آمار…</p>`;
    let R;
    try { R = await api("admin/analytics", { days: vDays }); } catch (e) { main().innerHTML = `<h1>بازدید سایت</h1><p class="bad">${esc(e.message)}</p>`; return; }
    const t = R.totals || {};
    const dur = (s) => !s ? "—" : s < 60 ? fa(s) + " ثانیه" : fa(Math.floor(s / 60)) + " دقیقه" + (s % 60 ? " و " + fa(s % 60) + " ثانیه" : "");
    const bars = (rows, total, label) => {
      const max = Math.max(1, ...rows.map((r) => r.u || r.n));
      return rows.length ? `<div class="vbars">${rows.map((r) => `<div class="vbar"><span>${esc(label ? label(r) : r.k)}</span><i style="width:${Math.max(2, Math.round(100 * (r.u || r.n) / max))}%"></i><b>${fa(r.u != null ? r.u : r.n)}</b>${total ? `<small>${fa(Math.round(100 * (r.u || r.n) / Math.max(1, total)))}٪</small>` : ""}</div>`).join("")}</div>` : '<p class="muted">هنوز داده‌ای نیست.</p>';
    };
    const kindName = { search: "موتور جست‌وجو", ai: "هوش مصنوعی", social: "پیام‌رسان و شبکهٔ اجتماعی", direct: "مستقیم (تایپ نشانی یا نشانک)", ref: "سایت‌های دیگر" };
    const kinds = Object.entries(R.source_kinds || {}).map(([k, u]) => ({ k: kindName[k] || k, u })).sort((a, b) => b.u - a.u);
    const kSum = kinds.reduce((a, b) => a + b.u, 0);
    const ser = R.series || [], smax = Math.max(1, ...ser.map((d) => d.visitors));
    const botKind = { search: "موتور جست‌وجو", ai: "هوش مصنوعی", seo: "ابزار سئو" };
    main().innerHTML = `<h1>بازدید سایت</h1>
      <p class="muted">آمار از خود سرور سایت (بدون سرویس بیرونی و بدون نگه‌داری IP). بازدیدکنندهٔ یکتا در هر روز یک بار شمرده می‌شود؛ بازدیدهای پیش‌بارگذاری و ربات‌ها جزو بازدید نیستند.</p>
      <div class="seg" style="margin:10px 0 16px">${[1, 7, 30, 90, 365].map((d) => `<button class="btn btn--sm ${d === vDays ? "btn--ink" : "btn--line"}" data-vd="${d}">${d === 1 ? "امروز" : fa(d) + " روز"}</button>`).join(" ")}</div>
      <div class="kpis">
        <div><b>${fa(t.visitors || 0)}</b><span>بازدیدکنندهٔ یکتا</span></div>
        <div><b>${fa(t.views || 0)}</b><span>بازدید صفحه</span></div>
        <div><b>${fa(t.sessions || 0)}</b><span>نشست (ورود به سایت)</span></div>
        <div><b>${dur(t.avg_session)}</b><span>میانگین مدت ماندن در هر نشست</span></div>
        <div><b>${fa(t.pages_per_session || 0)}</b><span>صفحه در هر نشست</span></div>
        <div><b>${fa(t.bounce || 0)}٪</b><span>خروج پس از یک صفحه</span></div>
        <div><b>${fa(t.online || 0)}</b><span>آنلاین (۵ دقیقهٔ اخیر)</span></div>
        <div><b>${fa(t.today || 0)}</b><span>بازدیدکنندهٔ امروز</span></div>
        <div><b>${fa(t.users || 0)}</b><span>بازدید کاربران واردشده</span></div>
      </div>
      <div class="panel"><h2>روند روزانهٔ بازدیدکنندگان</h2>${ser.length ? `<div class="vser">${ser.map((d) => `<div title="${esc(d.day)}: ${fa(d.visitors)} بازدیدکننده، ${fa(d.views)} بازدید"><i style="height:${Math.max(3, Math.round(100 * d.visitors / smax))}%"></i><small>${fa(d.day.slice(8))}</small></div>`).join("")}</div>` : '<p class="muted">هنوز داده‌ای نیست.</p>'}</div>
      <div class="grid2">
        <div class="panel"><h2>از کجا آمده‌اند؟</h2>${bars(kinds, kSum)}<h3 style="margin-top:14px;font-size:14px">جزئیات منبع</h3>${bars(R.sources || [])}</div>
        <div class="panel"><h2>دستگاه</h2>${bars(R.devices || [], t.visitors)}<h3 style="margin-top:14px;font-size:14px">مرورگر</h3>${bars(R.browsers || [], t.visitors)}<h3 style="margin-top:14px;font-size:14px">سیستم‌عامل</h3>${bars(R.os || [], t.visitors)}</div>
      </div>
      <div class="grid2">
        <div class="panel"><h2>پربازدیدترین صفحه‌ها</h2>${bars(R.pages || [], 0, (r) => r.k)}</div>
        <div class="panel"><h2>خزنده‌ها: گوگل و دستیارهای هوش مصنوعی</h2><p class="hint">تعداد درخواست صفحه از ربات‌ها (برای ایندکس در گوگل یا پاسخ‌دادن دستیارهایی مثل ChatGPT و Perplexity)؛ جزو بازدید انسانی حساب نمی‌شود.</p>${bars((R.bots || []).map((b) => ({ k: b.k + " — " + (botKind[b.kind] || b.kind), n: b.n })), 0)}</div>
      </div>`;
    $$("[data-vd]").forEach((b) => b.addEventListener("click", () => { vDays = +b.dataset.vd; visitsTab(); }));
  }

  /* ---------- دریافت ---------- */
  function ingest() {
    const cfg = S.ingest, cat = S.catalog;
    const totalFeeds = S.feeds.length;
    main().innerHTML = `<h1>دریافت تدریجی آگهی‌ها (دیوار و شیپور)</h1>
      <div class="kpis"><div><b>${fa((S.by_source || {}).divar || 0)}</b><span>آگهی فعال از دیوار</span></div><div><b>${fa((S.by_source || {}).sheypoor || 0)}</b><span>آگهی فعال از شیپور</span></div><div><b>${fa((S.images || {}).w || 0)}</b><span>آگهی دارای عکس از ${fa((S.images || {}).n || 0)}</span></div></div>
      <p class="hint">سرور MCP دیوار در فهرست آگهی‌ها عکس نمی‌دهد؛ عکس هر آگهی با دریافت «جزئیات» آن می‌آید. فرصت‌ها و آگهی‌هایی که کاربران باز می‌کنند زودتر جزئیات می‌گیرند. برای عکس‌دار شدن سریع‌تر، «تعداد جزئیات به ازای هر صفحه فهرست» را بیشتر کنید.</p><p class="muted">آگهی‌های شهرهای انتخابی با سقف درخواست ساعتی، به‌تدریج و پیوسته دریافت می‌شوند و با خاموش و روشن شدن رایانه از همان‌جا ادامه می‌یابند.</p>
      ${statusLine()}<br>
      <form id="ingForm">
      <div class="panel"><h2>روشن / خاموش</h2>
        <label class="switch"><input type="checkbox" name="enabled" ${cfg.enabled ? "checked" : ""}><i></i>دریافت خودکار آگهی</label>
        <p class="hint">تا وقتی این برنامه روی رایانه باز است، دریافت ادامه دارد. بستن پنجره سیاه سرور، دریافت را متوقف می‌کند.</p></div>
      <div class="panel"><h2>منبع و سرعت</h2>
        <div class="grid2">
          <label class="field"><span>روش اتصال</span><select class="select" name="mode">
            <option value="mcp" ${cfg.mode === "mcp" || cfg.mode === "auto" ? "selected" : ""}>خودکار: سرور MCP دیوار، و اگر سهمیه‌اش تمام شد یا نرسید اتصال مستقیم (پیشنهادی)</option>
            <option value="mcp_only" ${cfg.mode === "mcp_only" ? "selected" : ""}>فقط سرور MCP دیوار</option>
            <option value="direct" ${cfg.mode === "direct" ? "selected" : ""}>فقط اتصال مستقیم به API دیوار</option></select>
            <span class="hint">MCP: سرور عمومی divar-mcp (بدون کلید؛ سقف خود سرور ۲۰ درخواست در دقیقه). مستقیم: همان نقاط پایانی وب دیوار؛ به شناسه عددی شهر نیاز دارد.</span></label>
          <label class="field"><span>نشانی سرور MCP</span><input class="input input--ltr" name="mcp_url" value="${esc(cfg.mcp_url)}" placeholder="https://divar-mcp.mmdju2.workers.dev/mcp"><span class="hint">خالی بماند تا نشانی پیش‌فرض استفاده شود.</span></label>
          <label class="field"><span>پروکسی</span><select class="select" name="proxy_sel">
            <option value="auto" ${!cfg.proxy || cfg.proxy === "auto" ? "selected" : ""}>خودکار (پروکسی سیستم؛ اگر خاموش بود، بدون پروکسی)</option>
            <option value="none" ${cfg.proxy === "none" ? "selected" : ""}>بدون پروکسی</option>
            <option value="custom" ${cfg.proxy && !["auto", "none"].includes(cfg.proxy) ? "selected" : ""}>پروکسی دلخواه</option></select>
            <input class="input input--ltr" name="proxy_url" placeholder="http://127.0.0.1:10809" value="${cfg.proxy && !["auto", "none"].includes(cfg.proxy) ? esc(cfg.proxy) : ""}" style="margin-top:6px">
            <span class="hint">اگر فیلترشکن خاموش است ولی ویندوز هنوز پروکسی آن را دارد، «خودکار» یا «بدون پروکسی» مشکل را حل می‌کند.</span></label>
          <label class="field"><span>سقف درخواست در ساعت</span><input class="input" name="hourly_limit" type="number" min="1" max="1200" value="${cfg.hourly_limit}"><span class="hint">پیش‌فرض ۳۰۰ (۵ در دقیقه، مشترک بین دیوار و شیپور). سقف رسمی سرور MCP دیوار ۲۰ در دقیقه برای هر IP است؛ بیش از ۶۰۰ توصیه نمی‌شود. اگر خطای «تعداد درخواست زیاد» دیدید، کمترش کنید.</span></label>
          <label class="field"><span>تازه‌سازی صفحه اول هر فهرست (ساعت)</span><input class="input" name="refresh_hours" type="number" min="1" max="72" value="${cfg.refresh_hours}"><span class="hint">برای گرفتن آگهی‌های تازه و تغییر قیمت‌ها.</span></label>
          <label class="field"><span>تعداد جزئیات به ازای هر صفحه فهرست</span><input class="input" name="detail_ratio" type="number" min="0" max="30" value="${cfg.detail_ratio}"><span class="hint">بیشتر = عکس و مشخصات کامل‌تر؛ کمتر = پوشش سریع‌تر تعداد آگهی.</span></label>
          <label class="field"><span>بازبینی آگهی‌های قدیمی (روز)</span><input class="input" name="recheck_days" type="number" min="1" max="60" value="${cfg.recheck_days}"><span class="hint">برای تشخیص آگهی‌های حذف‌شده.</span></label>
        </div></div>
      <div class="panel"><h2>منبع دوم: شیپور</h2>
        <label class="switch"><input type="checkbox" name="sheypoor" ${cfg.sheypoor ? "checked" : ""}><i></i>دریافت آگهی‌های ملک شیپور در کنار دیوار</label>
        <div class="grid2" style="margin-top:12px">
          <label class="field"><span>روش اتصال شیپور</span><select class="select" name="sheypoor_mode">
            <option value="auto" ${!cfg.sheypoor_mode || cfg.sheypoor_mode === "auto" ? "selected" : ""}>خودکار: اول سرور MCP، اگر نرسید اتصال مستقیم (پیشنهادی)</option>
            <option value="mcp" ${cfg.sheypoor_mode === "mcp" ? "selected" : ""}>فقط سرور MCP شیپور</option>
            <option value="direct" ${cfg.sheypoor_mode === "direct" ? "selected" : ""}>فقط اتصال مستقیم به شیپور</option></select></label>
          <label class="field"><span>نشانی سرور MCP شیپور</span><input class="input input--ltr" name="sheypoor_url" value="${esc(cfg.sheypoor_url || "")}" placeholder="https://sheypoor-mcp.farhamaghdasi.workers.dev/"><span class="hint">خالی بماند تا نشانی عمومی sheypoor-mcp استفاده شود.</span></label></div>
        <p class="hint">سقف درخواست ساعتی بین دو منبع مشترک است. دسته‌های ملک و شهرهای هر استان یک‌بار خودکار کشف می‌شوند. آگهی تکراری که در هر دو سایت آمده، با تطبیق شهر، متراژ و قیمت یک‌بار شمرده می‌شود. شیپور گاهی شمارهٔ آگهی‌دهنده را عمومی برمی‌گرداند؛ نمایش آن تابع تنظیم «اطلاعات تماس» در بخش تنظیمات سایت است.</p>
        <button type="button" class="btn btn--line" id="testSp" style="margin-top:10px">آزمون اتصال شیپور</button></div>
      <div class="panel"><h2>دسته‌های دیوار</h2><div class="checks">${cat.categories.map((c) => `<label><input type="checkbox" name="cat" value="${c.slug}" ${cfg.categories.includes(c.slug) ? "checked" : ""}><span>${c.name}</span></label>`).join("")}</div>
        <p class="hint">«همه املاک» کل بازار ملک را پوشش می‌دهد؛ زیردسته‌ها فقط برای تمرکز بیشتر هستند.</p></div>
      <div class="panel"><h2>شهرها <span><button type="button" class="btn btn--ghost btn--sm" id="allC">همه</button><button type="button" class="btn btn--ghost btn--sm" id="noneC">هیچ‌کدام</button></span></h2>
        ${Object.entries(cat.provinces).map(([pid, p]) => `<p style="font-weight:800;margin:10px 0 8px">${p.name}</p><div class="checks">${cat.cities.filter((c) => c.province === pid).map((c) => `<label><input type="checkbox" name="city" value="${c.key}" ${cfg.cities.includes(c.key) ? "checked" : ""}><span>${c.name}${cfg.mode === "direct" && !S.city_ids[c.key] ? " ⚠" : ""}</span></label>`).join("")}</div>`).join("")}
        <p class="hint">با ${fa(cfg.cities.length)} شهر × ${fa(cfg.categories.length)} دسته = ${fa(cfg.cities.length * cfg.categories.length)} فهرست. شهرهای پرآگهی (رشت، ساری، گرگان) چند روز طول می‌کشند تا کامل شوند.</p></div>
      ${cfg.mode !== "mcp_only" ? `<div class="panel"><h2>شناسه عددی شهرها در دیوار <button type="button" class="btn btn--line btn--sm" id="discover">کشف خودکار شناسه‌ها</button></h2>
        <p class="hint" style="margin-bottom:12px">فقط برای حالت اتصال مستقیم. شناسه رشت (۱۲)، گرگان (۲۱) و ساری (۲۲) معلوم است. کشف خودکار شناسه‌ها هر ۲٫۵ ثانیه یک شناسه را بررسی می‌کند (حدود یک ساعت). ${S.status.discover ? "<b>" + esc(S.status.discover) + "</b>" : ""}</p>
        <div class="grid3">${cat.cities.map((c) => `<label class="field"><span>${c.name}</span><input class="input" name="cid_${c.key}" inputmode="numeric" value="${S.city_ids[c.key] || ""}" ${c.divar_id ? "readonly" : ""}></label>`).join("")}</div></div>` : ""}
      <div style="display:flex;gap:10px;flex-wrap:wrap;margin-bottom:18px"><button class="btn btn--hot btn--lg">ذخیره تنظیمات</button><button type="button" class="btn btn--line btn--lg" id="test">آزمون اتصال</button></div>
      </form>
      <div class="panel" id="testOut" hidden></div>
      ${expansionPanel()}
      <div class="panel"><h2>پیشرفت هر فهرست <button class="btn btn--ghost btn--sm" id="resetFeeds">شروع دوباره همه فهرست‌ها</button></h2>
        <div class="tbl-scroll"><table class="tbl"><thead><tr><th>شهر</th><th>دسته</th><th>صفحه</th><th>آگهی جدید</th><th>وضعیت</th><th>آخرین تازه‌سازی</th></tr></thead><tbody>
        ${S.feeds.map((f) => { const c = cat.cities.find((x) => x.key === f.city_key); return `<tr><td>${c ? c.name : f.city_key}</td><td>${f.category.startsWith("sheypoor:") ? "شیپور: " + esc(((S.sheypoor_cats || []).find((c) => "sheypoor:" + c.id === f.category) || {}).name || f.category.slice(9)) : "دیوار: " + ((cat.categories.find((x) => x.slug === f.category) || {}).name || f.category)}</td><td>${fa(f.pages_done)}</td><td>${fa(f.items)}</td><td>${f.last_error ? `<span class="bad">${esc(f.last_error.slice(0, 60))}</span>` : f.has_next ? (f.pages_done ? "در حال پیمایش" : "در صف") : '<span class="ok">کامل</span>'}</td><td>${when(f.last_page1)}</td></tr>`; }).join("") || `<tr><td colspan="6" class="muted">پس از روشن کردن دریافت، ${fa(totalFeeds || cfg.cities.length * cfg.categories.length)} فهرست ساخته می‌شود.</td></tr>`}
        </tbody></table></div></div>`;
    bindExpansion();
    const form = $("#ingForm");
    $("#allC").addEventListener("click", () => $$("[name=city]", form).forEach((i) => (i.checked = true)));
    $("#noneC").addEventListener("click", () => $$("[name=city]", form).forEach((i) => (i.checked = false)));
    form.addEventListener("submit", async (e) => {
      e.preventDefault();
      const body = {
        enabled: form.enabled.checked, mode: form.mode.value, mcp_url: form.mcp_url.value.trim(),
        sheypoor: form.sheypoor.checked, sheypoor_url: form.sheypoor_url.value.trim(), sheypoor_mode: form.sheypoor_mode.value,
        proxy: form.proxy_sel.value === "custom" ? form.proxy_url.value.trim() : form.proxy_sel.value,
        hourly_limit: +form.hourly_limit.value, refresh_hours: +form.refresh_hours.value, detail_ratio: +form.detail_ratio.value, recheck_days: +form.recheck_days.value,
        categories: $$("[name=cat]:checked", form).map((i) => i.value), cities: $$("[name=city]:checked", form).map((i) => i.value),
      };
      if (!body.cities.length || !body.categories.length) { toast("دست‌کم یک شهر و یک دسته انتخاب کنید"); return; }
      const ids = {};
      $$("[name^=cid_]", form).forEach((i) => { if (i.value.trim()) ids[i.name.slice(4)] = i.value.trim().replace(/[۰-۹]/g, (d) => "۰۱۲۳۴۵۶۷۸۹".indexOf(d)); });
      if (Object.keys(ids).length) body.city_ids = ids;
      try { await api("admin/ingest", body); toast("ذخیره شد"); load(); } catch (err) { toast(err.message); }
    });
    form.mode.addEventListener("change", async () => { await api("admin/ingest", { mode: form.mode.value }); load(); });
    const runTest = async (e, source) => {
      const b = e.target, label = b.textContent; b.disabled = true; b.textContent = "در حال آزمون…";
      try {
        const r = await api("admin/test", { source });
        const out = $("#testOut"); out.hidden = false;
        out.innerHTML = r.ok ? `<h2 class="ok">اتصال برقرار است (${fa(r.ms)} میلی‌ثانیه)</h2><p>${fa(r.count)} آگهی در صفحه اول دریافت شد. نمونه:</p><ul>${r.sample.map((s) => `<li>${esc(s.title)} — ${money(s.price || s.deposit)}</li>`).join("")}</ul><pre class="raw">${esc(JSON.stringify(r.info, null, 1))}</pre>`
          : `<h2 class="bad">اتصال برقرار نشد</h2><pre class="raw">${esc(r.error)}</pre><p class="hint">پیام بالا علت را می‌گوید (فیلتر دامنه، پروکسی خاموش یا رد اتصال). اگر یک روش وصل نشد، روش دیگر (MCP یا مستقیم) را امتحان کنید. متن خطا را برای پشتیبانی بفرستید.</p>`;
      } catch (err) { toast(err.message); }
      b.disabled = false; b.textContent = label;
    };
    $("#test").addEventListener("click", (e) => runTest(e, "divar"));
    $("#testSp").addEventListener("click", (e) => runTest(e, "sheypoor"));
    $("#discover")?.addEventListener("click", async () => { await api("admin/discover", {}); toast("کشف شناسه‌ها آغاز شد"); setTimeout(load, 1500); });
    $("#resetFeeds").addEventListener("click", async () => { if (!confirm("پیمایش همه فهرست‌ها از صفحه اول شروع شود؟ آگهی‌های ذخیره‌شده حذف نمی‌شوند.")) return; await api("admin/reset-feeds", {}); load(); });
  }

  /* ---------- ارزش‌گذاری ---------- */
  function valuationTab() {
    const v = S.valuation_full || {}, th = S.thresholds, lb = v.labels || {};
    const KG = { apartment: "آپارتمان", villa: "ویلا", land: "زمین و باغ", commercial: "تجاری" };
    const DEAL = { sale: "فروش", rent: "رهن و اجاره", daily: "روزانه" };
    const cityName = (k) => (S.catalog.cities.find((c) => c.key === k) || {}).name || (S.catalog.provinces[k] || {}).name || k;
    main().innerHTML = `<h1>ارزش‌گذاری و امتیاز</h1><p class="muted">قیمت منصفانه و امتیاز همه آگهی‌ها هر ۱۰ دقیقه یا پس از هر ۲۵ تغییر، خودکار از نو محاسبه می‌شود.</p>
      <div class="kpis">
        <div><b>${fa(v.listings)}</b><span>آگهی بررسی‌شده</span></div>
        <div><b>${fa(v.ranked)}</b><span>دارای امتیاز</span></div>
        <div><b>${fa(v.excluded)}</b><span>کنار گذاشته</span></div>
        <div><b>${v.at ? when(v.at) : "—"}</b><span>آخرین محاسبه (${fa(v.seconds || 0)} ثانیه)</span></div>
      </div>
      <div class="kpis">${[["gold", "فرصت طلایی"], ["good", "فرصت مناسب"], ["fair", "منصفانه"], ["high", "بالاتر از ارزش"], ["over", "قیمت غیرمنطقی"], ["pending", "در انتظار داده (محلهٔ کم‌آگهی)"], ["sus", "مشکوک"], ["excluded", "کنار رفت"]].map(([k, n]) => `<div><b>${fa(lb[k] || 0)}</b><span>${n}</span></div>`).join("")}</div>
      <div class="panel"><h2>آستانه‌های حکم <button class="btn btn--line btn--sm" id="revalue">محاسبه دوباره اکنون</button></h2>
        <form id="wf" class="grid2">
          ${[["opp", "فرصت: دست‌کم چند درصد فاصله با برآورد بازار", 100], ["gold", "فرصت طلایی: دست‌کم چند درصد", 100], ["sus", "مشکوک: بیش از چند درصد ارزان‌تر", 100], ["sus_flagged", "مشکوک همراه با نشانهٔ متنی: بیش از چند درصد", 100], ["disp_k", "ضریب پراکندگی محله (۱ = یک انحراف معیار مقاوم)", 1], ["max_age_days", "آگهی قدیمی‌تر از چند روز کنار برود", 1], ["half_life_days", "نیمه‌عمر وزن آگهی (روز)", 1], ["trend_fixed", "روند ماهانهٔ قیمت ٪ (خالی = برآورد خودکار از داده)", 100], ["presale_monthly", "پیش‌فروش: تخفیف ماهانه تا تحویل ٪ (وقتی دادهٔ کافی برای برآورد نیست)", 100], ["presale_default_months", "پیش‌فروش: ماه تا تحویل وقتی آگهی چیزی نگفته", 1], ["presale_extra", "پیش‌فروش: سخت‌گیری اضافه در آستانهٔ فرصت (واحد درصد)", 100], ["spatial_tol", "فاصلهٔ مجاز قیمت محله با محله‌های مجاور ٪ (لگاریتمی)", 100], ["over", "قیمت غیرمنطقی: دست‌کم چند درصد بالاتر از ارزش", 100]].map(([k, n, m]) => `<label class="field"><span>${n}</span><input class="input" type="number" step="${["disp_k", "trend_fixed", "presale_monthly"].includes(k) ? "0.1" : "1"}" ${k === "trend_fixed" ? "" : 'min="0"'} name="${k}" data-m="${m}" value="${th[k] == null ? "" : +(th[k] * m).toFixed(2)}"></label>`).join("")}
          <div><button class="btn btn--hot">ذخیره آستانه‌ها</button></div>
        </form>
        <p class="hint">قیمت محله فقط از آگهی‌های همان محله ساخته می‌شود (دست‌کم ۵ آگهی معتبر هم‌نوع) و هرگز با میانهٔ شهر جایگزین نمی‌شود. پیش‌فرض: ۱۵، ۲۲، ۴۰، ۲۵ و ۱. برای زمان: آگهی‌های قدیمی‌تر از ۹۰ روز کنار می‌روند، وزن هر آگهی هر ۴۵ روز نصف می‌شود و قیمت آگهی‌های قدیمی‌تر با روند ماهانهٔ برآوردشده به نرخ امروز آورده می‌شود.</p></div>
      <div class="panel"><h2>دقت فرمول ارزش‌گذاری (بیرون از نمونه)</h2>
        ${(v.accuracy || []).length ? `<div class="tbl-scroll"><table class="tbl"><thead><tr><th>استان</th><th>نوع</th><th>معامله</th><th>آگهی سنجیده</th><th>میانهٔ خطا</th><th>در ±۱۰٪</th><th>در ±۲۰٪</th></tr></thead><tbody>
          ${v.accuracy.map((a) => `<tr><td>${esc(cityName(a.scope))}</td><td>${KG[a.kind] || a.kind}</td><td>${DEAL[a.deal] || a.deal}</td><td>${fa(a.n)}</td><td><b>${fa((a.mdape * 100).toFixed(1))}٪</b></td><td>${fa(Math.round(a.within10 * 100))}٪</td><td>${fa(Math.round(a.within20 * 100))}٪</td></tr>`).join("")}
        </tbody></table></div>` : '<p class="muted">پس از اولین محاسبه با دادهٔ کافی نمایش داده می‌شود.</p>'}
        <p class="hint">برای هر آگهی، قیمت محله بدون خود آن آگهی ساخته و قیمت منصفانه‌اش با قیمت درخواستی مقایسه می‌شود. «میانهٔ خطا» یعنی نیمی از آگهی‌ها کمتر از این درصد با برآورد فاصله دارند. این خطا شامل تفاوت واقعی قیمت‌ها هم هست، پس عدد کوچک‌تر = فرمول دقیق‌تر.</p>
        ${v.raised ? `<p class="hint"><b>پایش اثر سایت بر قیمت‌ها:</b> ${fa(v.raised.all)} آگهی فعال پس از درج قیمتشان را بالا برده‌اند${v.raised.was_opp ? `، از جمله ${fa(v.raised.was_opp)} آگهی که پیش‌تر «فرصت» بودند` : ""}. افزایش قیمت پس از درج در ساختن قیمت محله نادیده گرفته می‌شود تا هیچ فروشنده‌ای نتواند قیمت محله را بالا بکشد.</p>` : ""}</div>
      <div class="panel"><h2>محله‌های ناسازگار با مجاورها (احتمال تبانی یا دادهٔ کم)</h2>
        ${(v.spatial || []).length ? `<div class="tbl-scroll"><table class="tbl"><thead><tr><th>شهر</th><th>محله</th><th>نوع</th><th>معامله</th><th>فاصله با مجاورها</th><th>فروشندهٔ مستقل</th><th>تعدیل اعمال‌شده</th></tr></thead><tbody>
          ${v.spatial.map((a) => `<tr><td>${esc(cityName(a.city))}</td><td>${esc(a.district)}</td><td>${KG[a.kind] || a.kind}</td><td>${DEAL[a.deal] || a.deal}</td><td>${a.gap >= 0 ? "+" : "−"}${fa(Math.round(Math.abs(a.gap) * 100))}٪</td><td>${fa(a.sellers)}</td><td><b>${a.shift >= 0 ? "+" : "−"}${fa(Math.round(Math.abs(a.shift) * 100))}٪</b></td></tr>`).join("")}
        </tbody></table></div>` : '<p class="muted">محله‌ای با فاصلهٔ غیرعادی از مجاورهایش پیدا نشد.</p>'}
        <p class="hint">قیمت هر محله با محله‌های مجاور (تا ۴ کیلومتر) یا، اگر مختصات نباشد، با بقیهٔ محله‌های شهر مقایسه می‌شود. مازاد فاصله به نسبت کم بودن فروشندگان مستقل به سمت مجاورها برمی‌گردد؛ در این محله‌ها فرصت فقط وقتی اعلام می‌شود که در برابر قیمت مجاورها هم برقرار باشد.</p></div>
      <div class="panel"><h2>روند ماهانهٔ قیمت (برای به‌روز کردن قیمت آگهی‌های قدیمی‌تر)</h2>
        ${(v.trends || []).length ? `<div class="tbl-scroll"><table class="tbl"><thead><tr><th>استان</th><th>نوع</th><th>معامله</th><th>روند ماهانه</th><th>نمونه</th><th>منبع</th></tr></thead><tbody>
          ${v.trends.map((t) => `<tr><td>${esc(cityName(t.scope))}</td><td>${KG[t.kind] || t.kind}</td><td>${DEAL[t.deal] || t.deal}</td><td>${t.monthly >= 0 ? "+" : "−"}${fa(Math.abs(t.monthly * 100).toFixed(1))}٪</td><td>${fa(t.n)}</td><td class="small">${esc(t.source)}</td></tr>`).join("")}
        </tbody></table></div>` : '<p class="muted">پس از اولین محاسبه نمایش داده می‌شود.</p>'}
        <p class="hint">روند از خود آگهی‌ها برآورد می‌شود: آگهی‌ای که دو ماه پیش درج شده با قیمت آن روز است؛ اگر قیمت‌ها ماهانه رشد کنند، آگهی‌های قدیمی‌تر نسبت به محله ارزان‌تر به نظر می‌رسند و شیب همین فاصله، روند است. با کمتر از ۸۰ آگهی پاک یا وقتی همهٔ آگهی‌ها تازه‌اند، روند صفر گرفته می‌شود مگر عدد ثابت بدهید.</p></div>
      <div class="panel"><h2>مدل‌های قیمت ساخته‌شده</h2>
        ${(v.models || []).length ? `<div class="tbl-scroll"><table class="tbl"><thead><tr><th>محدوده</th><th>نوع</th><th>معامله</th><th>نمونه</th><th>R²</th><th>اثر ویژگی‌ها (ضریب استانداردشده لگاریتمی)</th></tr></thead><tbody>
          ${v.models.map((m) => `<tr><td>${esc(cityName(m.scope))}</td><td>${KG[m.kind] || m.kind}</td><td>${DEAL[m.deal] || m.deal}</td><td>${fa(m.n)}</td><td>${fa(m.r2)}</td><td class="small">${Object.entries(m.effects).sort((a, b) => Math.abs(b[1]) - Math.abs(a[1])).slice(0, 8).map(([k, e]) => `<span style="display:inline-block;margin:2px 6px" class="${e >= 0 ? "ok" : "bad"}">${esc(k)} ${e >= 0 ? "+" : "−"}${fa(Math.abs(e).toFixed(3))}</span>`).join("")}</td></tr>`).join("")}
        </tbody></table></div>` : '<p class="muted">هنوز هیچ شهر یا استانی ۶۰ آگهی پاک‌سازی‌شده هم‌نوع ندارد؛ فعلاً قیمت محله بدون تعدیل ویژگی‌ها، فقط میانهٔ همان محله است.</p>'}
        <p class="hint">روش: قیمت محله میانهٔ وزنی «قیمت هر متر تعدیل‌شده برای ویژگی‌ها» در همان محله است و مدل با برازش متناوب (سه دور) و رگرسیون ریج مقاوم ساخته می‌شود؛ پس ترکیب آگهی‌های محله (مثلاً بیشتر نوساز) خط پایه را منحرف نمی‌کند. فرصت فقط وقتی اعلام می‌شود که فاصله از عدم‌قطعیت برآورد بزرگ‌تر باشد و نزدیک‌ترین آگهی‌های مشابه همان محله هم آن را تأیید کنند.</p></div>`;
    $("#revalue").addEventListener("click", async (e) => { e.target.disabled = true; try { await api("admin/revalue", {}); toast("محاسبه شد"); load(); } catch (err) { toast(err.message); } });
    $("#wf").addEventListener("submit", async (e) => {
      e.preventDefault();
      const thresholds = Object.fromEntries($$("#wf input").map((i) => [i.name, i.value === "" ? null : +i.value / +i.dataset.m]));
      try { await api("admin/settings", { thresholds }); toast("ذخیره شد؛ حکم‌ها از نو محاسبه می‌شوند"); setTimeout(load, 1500); } catch (err) { toast(err.message); }
    });
  }

  /* ---------- آگهی‌های کنارگذاشته ---------- */
  async function excluded(q = "") {
    const r = await api("admin/listings?excluded=1&q=" + encodeURIComponent(q));
    main().innerHTML = `<h1>آگهی‌های کنارگذاشته</h1><p class="muted">این آگهی‌ها خودکار از محاسبه و رتبه‌بندی حذف شده‌اند. اگر موردی به اشتباه حذف شده، «تأیید دستی» را بزنید تا در محاسبه بیاید. سایت بدون این بازبینی هم کار می‌کند.</p>
      <div class="panel"><form id="lq" style="display:flex;gap:8px;margin-bottom:14px"><input class="input" name="q" value="${esc(q)}" placeholder="جست‌وجو در عنوان"><button class="btn btn--ink">جست‌وجو</button></form>
      <div class="tbl-scroll"><table class="tbl"><thead><tr><th>عنوان</th><th>شهر و محله</th><th>قیمت</th><th>متراژ</th><th>دلیل</th><th>تأیید دستی</th></tr></thead><tbody>
      ${r.items.map((l) => `<tr><td><a href="./#/ad/${encodeURIComponent(l.id)}" target="_blank">${esc(l.title)}</a>${l.url ? ` <a class="small" href="${esc(l.url)}" target="_blank">آگهی اصلی</a>` : ""}</td><td>${esc([l.city_name, l.district].filter(Boolean).join("، "))}</td><td>${money(l.pp)}</td><td>${l.area ? fa(l.area) : "—"}</td><td class="small bad">${esc(((l.explain || {}).flags || []).join("، "))}</td>
        <td><input type="checkbox" data-ov="${esc(l.id)}" ${l.override ? "checked" : ""}></td></tr>`).join("") || '<tr><td colspan="6" class="muted">آگهی کنارگذاشته‌ای نیست.</td></tr>'}
      </tbody></table></div></div>`;
    $("#lq").addEventListener("submit", (e) => { e.preventDefault(); excluded(e.target.q.value); });
    $$("[data-ov]").forEach((c) => c.addEventListener("change", async () => { await api("admin/listing", { id: c.dataset.ov, override: c.checked }); toast("ذخیره شد؛ محاسبه از نو انجام می‌شود"); }));
  }

  /* ---------- کاربران و پرداخت‌ها ---------- */
  async function users() {
    const r = await api("admin/users");
    const now = Date.now() / 1000;
    const ST = { paid: "موفق", pending: "در انتظار", failed: "ناموفق", review: "رسید ثبت شد؛ در انتظار بررسی", rejected: "رد شد" };
    const GW = { test: "آزمایشی", card: "کارت‌به‌کارت", zarinpal: "زرین‌پال", idpay: "آیدی‌پی" };
    const rv = r.payments.filter((p) => p.status === "review");
    main().innerHTML = `<h1>کاربران و پرداخت‌ها</h1><p class="muted">ثبت‌نام، پرداخت و فعال‌سازی اشتراک کاملاً خودکار است.</p>
      <div class="kpis"><div><b>${fa(S.users.total)}</b><span>کاربر</span></div><div><b>${fa(S.users.active)}</b><span>اشتراک فعال</span></div><div><b>${money(S.revenue)}</b><span>درآمد واقعی (تومان)</span></div><div><b>${fa(r.payments.filter((p) => p.status === "paid").length)}</b><span>پرداخت موفق</span></div></div>
      ${rv.length ? `<div class="panel"><h2>رسیدهای کارت‌به‌کارت در انتظار بررسی (${fa(rv.length)})</h2><p class="hint">مبلغ را با واریزهای حساب تطبیق دهید؛ سه رقم آخر هر مبلغ یکتاست. رد کردن، روزهای فعال‌شده را پس می‌گیرد.</p>
        <div class="tbl-scroll"><table class="tbl"><thead><tr><th>زمان</th><th>موبایل</th><th>مبلغ دقیق</th><th>کد پیگیری</th><th>یادداشت</th><th></th></tr></thead><tbody>
        ${rv.map((p) => `<tr><td>${when(p.created)}</td><td dir="ltr">${esc(p.phone)}</td><td><b>${fa(p.amount)}</b></td><td dir="ltr">${esc(p.ref_id || "")}</td><td class="small">${esc(p.note || "")}</td><td style="white-space:nowrap">${/رسید تصویری/.test(p.note || "") ? `<button class="btn btn--line btn--sm" data-rc="${p.id}">رسید</button> ` : ""}<button class="btn btn--ink btn--sm" data-ok="${p.id}">تأیید</button> <button class="btn btn--line btn--sm" data-no="${p.id}">رد</button></td></tr>`).join("")}
        </tbody></table></div></div>` : ""}
      <div class="panel"><h2>فعال‌سازی دستی اشتراک</h2><form id="gf" style="display:flex;gap:8px;flex-wrap:wrap"><input class="input input--ltr" name="phone" placeholder="09123456789" style="max-width:220px"><select class="select" name="plan" style="max-width:160px"><option value="weekly">هفتگی</option><option value="monthly">ماهانه</option></select><button class="btn btn--ink">فعال کن</button></form><p class="hint">فقط برای موارد استثنایی (مثلاً جبران خطای درگاه).</p></div>
      <div class="panel"><h2>پرداخت‌ها</h2><div class="tbl-scroll"><table class="tbl"><thead><tr><th>زمان</th><th>موبایل</th><th>طرح</th><th>مبلغ</th><th>درگاه</th><th>وضعیت</th><th>کد پیگیری</th></tr></thead><tbody>
        ${r.payments.map((p) => `<tr><td>${when(p.created)}</td><td dir="ltr">${esc(p.phone)}</td><td>${p.plan === "monthly" ? "ماهانه" : "هفتگی"}</td><td>${fa(p.amount)}</td><td>${GW[p.gateway] || esc(p.gateway)}</td><td class="${p.status === "paid" ? "ok" : p.status === "failed" ? "bad" : ""}">${ST[p.status] || p.status}</td><td>${esc(p.ref_id || "")}</td></tr>`).join("") || '<tr><td colspan="7" class="muted">پرداختی ثبت نشده است.</td></tr>'}
      </tbody></table></div></div>
      <div class="panel"><h2>کاربران</h2><div class="tbl-scroll"><table class="tbl"><thead><tr><th>موبایل</th><th>ثبت‌نام</th><th>آخرین ورود</th><th>اشتراک تا</th></tr></thead><tbody>
        ${r.users.map((u) => `<tr><td dir="ltr">${esc(u.phone)}</td><td>${when(u.created)}</td><td>${when(u.last_login)}</td><td class="${u.sub_until > now ? "ok" : ""}">${u.sub_until > now ? when(u.sub_until) : "—"}</td></tr>`).join("") || '<tr><td colspan="4" class="muted">هنوز کاربری ثبت‌نام نکرده است.</td></tr>'}
      </tbody></table></div></div>`;
    $$("[data-ok],[data-no]").forEach((b) => b.addEventListener("click", async () => { try { await api("admin/review", { id: +(b.dataset.ok || b.dataset.no), approve: !!b.dataset.ok }); toast("ثبت شد"); S = await api("admin/state"); users(); } catch (err) { toast(err.message); } }));
    $$("[data-rc]").forEach((b) => b.addEventListener("click", async () => {
      const res = await fetch("api/admin/receipt/" + b.dataset.rc, { headers: { "x-admin-token": token } });
      if (!res.ok) return toast("رسید پیدا نشد");
      window.open(URL.createObjectURL(await res.blob()), "_blank");
    }));
    $("#gf").addEventListener("submit", async (e) => { e.preventDefault(); try { await api("admin/grant", { phone: e.target.phone.value.trim(), plan: e.target.plan.value }); toast("فعال شد"); users(); } catch (err) { toast(err.message); } });
  }

  /* ---------- گسترش تدریجی استان‌ها ---------- */
  function expansionPanel() {
    const E = S.expansion, P = S.province_progress || {}, all = S.catalog.all_provinces;
    const next = E.order.find((p) => !E.active.includes(p));
    return `<div class="panel" id="expPanel"><h2>گسترش تدریجی به استان‌های دیگر</h2>
      <p class="hint">ابتدا شهرهای استان‌های آغازین (گیلان، مازندران، گلستان) کامل دریافت می‌شوند. وقتی دست‌کم ${fa(Math.round(E.threshold * 100))}٪ فهرست‌های هر استان فعال کامل شد (به انتهای فهرست رسید یا ${fa(E.deep_pages)} صفحه پیمایش شد)، استان بعدی به ترتیب زیر خودکار فعال می‌شود و شهرهایش به دریافت اضافه می‌شوند. سقف درخواست ساعتی ثابت می‌ماند؛ پس با هر استان تازه، تازه‌سازی شهرهای قبلی کمی کندتر می‌شود.</p>
      <label class="switch"><input type="checkbox" id="expAuto" ${E.auto ? "checked" : ""}><i></i>فعال شدن خودکار استان بعدی</label>
      <div class="grid2" style="margin-top:12px">
        <label class="field"><span>آستانهٔ کامل بودن (درصد فهرست‌ها)</span><input class="input" id="expTh" type="number" min="30" max="100" value="${Math.round(E.threshold * 100)}"></label>
        <label class="field"><span>کامل حساب شدن فهرست پس از چند صفحه</span><input class="input" id="expDp" type="number" min="1" max="500" value="${E.deep_pages}"></label>
      </div>
      <h3 style="margin:14px 0 8px">استان‌های فعال</h3>
      <div class="tbl-scroll"><table class="tbl"><thead><tr><th>استان</th><th>فهرست کامل</th><th>پیشرفت</th><th></th></tr></thead><tbody>
        ${E.active.map((p) => { const g = P[p] || { feeds: 0, done: 0, ratio: 0 }; return `<tr><td>${esc(all[p].name)}</td><td>${fa(g.done)} از ${fa(g.feeds)}</td><td>${fa(Math.round(g.ratio * 100))}٪</td><td>${["gilan", "mazandaran", "golestan"].includes(p) ? "" : `<button type="button" class="btn btn--line btn--sm" data-deact="${p}">غیرفعال</button>`}</td></tr>`; }).join("")}
      </tbody></table></div>
      <h3 style="margin:14px 0 8px">صف استان‌ها (به ترتیب جمعیت؛ با دکمه‌ها جابه‌جا کنید)</h3>
      <ol id="expOrder" style="display:grid;gap:4px;padding-inline-start:22px">${E.order.filter((p) => !E.active.includes(p)).map((p) => `<li data-p="${p}"><span>${esc(all[p].name)}</span> <button type="button" class="btn btn--ghost btn--sm" data-up="${p}">▲</button><button type="button" class="btn btn--ghost btn--sm" data-down="${p}">▼</button> <button type="button" class="btn btn--line btn--sm" data-act="${p}">فعال کن</button></li>`).join("")}</ol>
      <div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:12px"><button type="button" class="btn btn--ink" id="expSave">ذخیرهٔ تنظیمات گسترش</button>${next ? `<button type="button" class="btn btn--line" data-act="${next}">همین حالا ${esc(all[next].name)} را فعال کن</button>` : ""}</div>
      ${E.log.length ? `<p class="hint" style="margin-top:10px">${E.log.slice(0, 5).map((l) => `${when(l.at)}: ${esc(all[l.province]?.name || l.province)} (${esc(l.reason)})`).join("<br>")}</p>` : ""}
    </div>`;
  }
  function bindExpansion() {
    const box = $("#expPanel"); if (!box) return;
    const send = async (body) => { try { await api("admin/expansion", body); toast("ثبت شد"); S = await api("admin/state"); ingest(); } catch (err) { toast(err.message); } };
    box.addEventListener("click", (e) => {
      const b = e.target.closest("button"); if (!b) return;
      if (b.dataset.act) return send({ activate: b.dataset.act });
      if (b.dataset.deact) return confirm("دریافت شهرهای این استان متوقف شود؟ آگهی‌های قبلی می‌مانند.") && send({ deactivate: b.dataset.deact });
      const li = b.closest("li");
      if (b.dataset.up && li.previousElementSibling) li.parentNode.insertBefore(li, li.previousElementSibling);
      if (b.dataset.down && li.nextElementSibling) li.parentNode.insertBefore(li.nextElementSibling, li);
      if (b.id === "expSave") send({ auto: $("#expAuto").checked, threshold: (+$("#expTh").value || 90) / 100, deep_pages: +$("#expDp").value || 30,
        order: [...S.expansion.active.filter((p) => !["gilan", "mazandaran", "golestan"].includes(p)), ...$$("#expOrder li").map((x) => x.dataset.p)] });
    });
  }

  /* ---------- گزارش‌های کاربران ---------- */
  async function flagsTab() {
    const r = await api("admin/flags");
    main().innerHTML = `<h1>گزارش‌های کاربران</h1>
      <p class="muted">هیچ آگهی‌ای با گزارش خودکار حذف نمی‌شود. وقتی جمع وزن گزارش‌ها به ۳ برسد، دست‌کم ۳ کاربر واردشدهٔ متفاوت گزارش داده باشند و گزارش‌ها دست‌کم ۱۲ ساعت از هم فاصله داشته باشند، آگهی «در حال بررسی» می‌شود و در قیمت محله شرکت داده نمی‌شود. گزارش مهمان وزن ۰٫۲۵ دارد و گزارش کسی که قبلاً گزارش‌هایش رد شده، وزن کمتری می‌گیرد.</p>
      <div class="panel">${r.items.length ? `<div class="tbl-scroll"><table class="tbl"><thead><tr><th>آگهی</th><th>گزارش</th><th>کاربر واردشده</th><th>وزن</th><th>بازه</th><th>دلیل‌ها</th><th>وضعیت</th><th></th></tr></thead><tbody>
        ${r.items.map((f) => `<tr><td><a href="./#/ad/${encodeURIComponent(f.listing_id)}" target="_blank">${esc(f.title || f.listing_id)}</a><br><small class="muted">${esc([f.city_name, f.district].filter(Boolean).join("، "))}</small></td><td>${fa(f.n)}</td><td>${fa(f.users || 0)}</td><td>${fa((+f.w).toFixed(1))}</td><td class="small">${fa(Math.round((f.last - f.first) / 3600))} ساعت</td><td class="small">${Object.entries(f.reasons).map(([k, n]) => `${esc(k)} (${fa(n)})`).join("، ")}</td><td>${f.hidden ? "پنهان" : f.user_review ? '<b class="bad">در حال بررسی</b>' : "زیر آستانه"}</td><td style="white-space:nowrap"><button class="btn btn--ink btn--sm" data-acc="${esc(f.listing_id)}">تأیید و پنهان</button> <button class="btn btn--line btn--sm" data-rej="${esc(f.listing_id)}">رد گزارش‌ها</button></td></tr>`).join("")}
      </tbody></table></div>` : '<p class="muted">گزارش بازی نیست.</p>'}</div>`;
    $$("[data-acc],[data-rej]").forEach((b) => b.addEventListener("click", async () => {
      try { await api("admin/flag-review", { id: b.dataset.acc || b.dataset.rej, accept: !!b.dataset.acc }); toast("ثبت شد"); S = await api("admin/state"); flagsTab(); } catch (err) { toast(err.message); }
    }));
  }

  /* ---------- مقاله‌ها و سئو ---------- */
  async function articles() {
    const r = await api("admin/articles");
    const cities = S.catalog.cities;
    const form = (a = {}) => `<form class="panel" id="artForm"><h2>${a.slug ? "ویرایش مقاله" : "مقالهٔ تازه"}</h2>
      <div class="grid2"><label class="field"><span>عنوان (در گوگل نمایش داده می‌شود)</span><input class="input" name="title" value="${esc(a.title || "")}" maxlength="200"></label>
      <label class="field"><span>نشانی کوتاه (خالی = از روی عنوان)</span><input class="input" name="slug" value="${esc(a.slug || "")}" ${a.slug ? "readonly" : ""}></label></div>
      <label class="field"><span>خلاصه (توضیح زیر عنوان در گوگل، حدود ۱۵۰ نویسه)</span><input class="input" name="summary" value="${esc(a.summary || "")}" maxlength="300"></label>
      <label class="field"><span>شهر مرتبط (اختیاری)</span><select class="select" name="city_key"><option value="">—</option>${cities.map((c) => `<option value="${c.key}" ${a.city_key === c.key ? "selected" : ""}>${esc(c.name)}</option>`).join("")}</select></label>
      <label class="field"><span>پیوند ویدیوی موشن مقاله (اختیاری؛ آپارات یا یوتیوب)</span><input class="input input--ltr" name="video_url" value="${esc(a.video_url || "")}" placeholder="https://www.aparat.com/v/..."></label>
      <p class="hint">ویدیو زیر عنوان مقاله و با کنترل صدا و تمام‌صفحه نمایش داده می‌شود. تا وقتی این خانه خالی است، در صفحهٔ مقاله جای خالی‌ای دیده نمی‌شود.</p>
      <label class="field"><span>متن مقاله</span><textarea class="input" name="body" rows="16" style="padding:10px 14px;line-height:2">${esc(a.body || "")}</textarea></label>
      <p class="hint">قالب ساده: خطی که با «## » شروع شود عنوان بخش، با «- » فهرست؛ پیوند: [متن](/melk/rasht). هر پاراگراف یک خط. متن را خودتان و بر پایهٔ واقعیت بنویسید؛ گوگل محتوای تکراری، کپی یا انبوه ماشینی را جریمه می‌کند.</p>
      <label class="switch"><input type="checkbox" name="published" ${a.published === 0 ? "" : "checked"}><i></i>منتشر شود</label>
      <div style="display:flex;gap:8px;margin-top:12px"><button class="btn btn--hot">ذخیره</button>${a.slug ? `<button type="button" class="btn btn--line" id="artNew">مقالهٔ تازه</button>` : ""}</div></form>`;
    main().innerHTML = `<h1>مقاله‌ها و سئو</h1>
      <div class="panel"><h2>صفحه‌هایی که خودکار برای گوگل ساخته می‌شوند</h2>
        <p class="hint">برای هر شهر (<a href="/melk/rasht" target="_blank">/melk/rasht</a>)، هر محله با دست‌کم ۵ آگهی، هر آگهی (/ad/...)، راهنمای خرید هر شهر با دست‌کم ۲۰ آگهی (<a href="/rahnama/rasht" target="_blank">/rahnama/rasht</a>) و چک‌لیست‌های خرید و اجاره، صفحه‌ای با عنوان، توضیح و متن ساخته‌شده از دادهٔ واقعی همان لحظه. فهرست همهٔ این صفحه‌ها: <a href="/sitemap.xml" target="_blank">sitemap.xml</a> — این نشانی را در سرچ کنسول گوگل ثبت کنید.</p></div>
      <div id="artBox">${form()}</div>
      <div class="panel"><h2>مقاله‌ها</h2>${r.items.length ? `<div class="tbl-scroll"><table class="tbl"><thead><tr><th>عنوان</th><th>نشانی</th><th>وضعیت</th><th>به‌روزرسانی</th><th></th></tr></thead><tbody>
        ${r.items.map((a) => `<tr><td>${esc(a.title)}${a.video_url ? ' <span title="ویدیو دارد">🎬</span>' : ""}</td><td><a href="/maghale/${encodeURIComponent(a.slug)}" target="_blank" dir="ltr">/maghale/${esc(a.slug)}</a></td><td>${a.published ? "منتشرشده" : "پیش‌نویس"}</td><td>${when(a.updated)}</td><td style="white-space:nowrap"><button class="btn btn--line btn--sm" data-edit="${esc(a.slug)}">ویرایش</button> <button class="btn btn--ghost btn--sm" data-del="${esc(a.slug)}">حذف</button></td></tr>`).join("")}
      </tbody></table></div>` : '<p class="muted">هنوز مقاله‌ای ننوشته‌اید.</p>'}</div>`;
    const bind = () => {
      $("#artForm").addEventListener("submit", async (e) => {
        e.preventDefault();
        const f = e.target;
        try {
          await api("admin/article", { title: f.title.value, slug: f.slug.value, summary: f.summary.value, city_key: f.city_key.value, body: f.body.value, video_url: f.video_url.value.trim(), published: f.published.checked });
          toast("ذخیره شد"); articles();
        } catch (err) { toast(err.message); }
      });
      $("#artNew")?.addEventListener("click", () => { $("#artBox").innerHTML = form(); bind(); });
    };
    bind();
    $$("[data-edit]").forEach((b) => b.addEventListener("click", () => { $("#artBox").innerHTML = form(r.items.find((a) => a.slug === b.dataset.edit)); bind(); scrollTo({ top: 0, behavior: "smooth" }); }));
    $$("[data-del]").forEach((b) => b.addEventListener("click", async () => { if (!confirm("این مقاله حذف شود؟")) return; try { await api("admin/article", { slug: b.dataset.del, delete: true }); toast("حذف شد"); articles(); } catch (err) { toast(err.message); } }));
  }

  /* ---------- پشتیبانی ---------- */
  async function support() {
    const st = sessionStorage.getItem("tk_filter") || "";
    const r = await api("admin/tickets" + (st ? "?status=" + st : ""));
    const sp = r.support, CAT = { payment: "پرداخت و اشتراک", sms: "پیامک و کد ورود", listing: "آگهی‌ها و قیمت‌ها", other: "سایر" };
    main().innerHTML = `<h1>پشتیبانی و تیکت‌ها</h1><p class="muted">تیکت‌های کاربران؛ پیوست رسید تیکت‌های پرداخت، اگر کاربر پرداخت کارت‌به‌کارتِ در انتظار داشته باشد، خودکار به همان پرداخت وصل می‌شود و در «کاربران و پرداخت‌ها» برای تأیید می‌آید.</p>
      <div class="panel"><div style="display:flex;gap:6px;flex-wrap:wrap">${[["", "همه"], ["open", "در انتظار پاسخ"], ["answered", "پاسخ داده شد"], ["closed", "بسته"]].map(([k, n]) => `<button class="btn btn--sm ${st === k ? "btn--ink" : "btn--line"}" data-f="${k}">${n}</button>`).join("")}</div></div>
      ${r.items.length ? r.items.map((t) => `<div class="panel" style="${t.admin_unread && t.status !== "closed" ? "border-color:var(--narenj)" : ""}">
        <div style="display:flex;gap:10px;flex-wrap:wrap;align-items:center"><b>#${fa(t.id)} · ${esc(t.category_name)}</b><span dir="ltr">${esc(t.phone)}</span><span class="muted small">${when(t.created)}</span><span class="small">${esc(t.status_name)}</span>${t.payment_id ? `<span class="small">پرداخت #${fa(t.payment_id)}</span>` : ""}</div>
        <div style="display:grid;gap:6px;margin:10px 0">${t.messages.map((m) => `<div style="background:var(--sunk, #f4f1ea);border-radius:10px;padding:8px 12px"><small class="muted">${m.sender === "user" ? "کاربر" : m.sender === "auto" ? "پاسخ خودکار" : "پشتیبانی"} · ${when(m.created)}</small><div style="white-space:pre-wrap;overflow-wrap:anywhere">${esc(m.body || "")}</div>${m.has_image ? `<button class="btn btn--line btn--sm" data-img="${m.id}">نمایش پیوست</button>` : ""}</div>`).join("")}</div>
        <form data-t="${t.id}" style="display:grid;gap:8px"><textarea class="input" rows="2" placeholder="پاسخ به کاربر" style="padding:8px 12px"></textarea>
          <div style="display:flex;gap:8px;flex-wrap:wrap"><button class="btn btn--ink btn--sm" data-a="reply">ارسال پاسخ</button><button class="btn btn--line btn--sm" data-a="close">${t.status === "closed" ? "بازگشایی" : "پاسخ و بستن"}</button></div></form>
      </div>`).join("") : `<div class="panel muted">تیکتی نیست.</div>`}
      <form class="panel" id="spf"><h2>پاسخ خودکار</h2>
        <label class="switch"><input type="checkbox" name="auto_reply" ${sp.auto_reply ? "checked" : ""}><i></i>به هر تیکت تازه بی‌درنگ پاسخ خودکار داده شود (پاسخ شما بعداً اضافه می‌شود)</label>
        <div class="grid2" style="margin-top:12px">${Object.entries(CAT).map(([k, n]) => `<label class="field"><span>${n}</span><textarea class="input" name="t_${k}" rows="3" style="padding:8px 12px">${esc(sp.auto_text[k] || "")}</textarea></label>`).join("")}</div>
        <button class="btn btn--hot" style="margin-top:10px">ذخیره</button></form>`;
    $$("[data-f]").forEach((b) => b.addEventListener("click", () => { sessionStorage.setItem("tk_filter", b.dataset.f); support(); }));
    $$("[data-img]").forEach((b) => b.addEventListener("click", async () => {
      const res = await fetch("api/admin/ticket-img/" + b.dataset.img, { headers: { "x-admin-token": token } });
      if (!res.ok) return toast("پیوست پیدا نشد");
      window.open(URL.createObjectURL(await res.blob()), "_blank");
    }));
    $$("form[data-t]").forEach((f) => f.addEventListener("submit", async (e) => {
      e.preventDefault();
      const a = e.submitter?.dataset.a || "reply", t = r.items.find((x) => x.id === +f.dataset.t);
      const body = f.querySelector("textarea").value.trim();
      if (a === "reply" && !body) return toast("متن پاسخ را بنویسید");
      try {
        await api("admin/ticket", { id: +f.dataset.t, body, close: a === "close" && t.status !== "closed", reopen: a === "close" && t.status === "closed" });
        toast("ثبت شد"); S = await api("admin/state"); support();
      } catch (err) { toast(err.message); }
    }));
    $("#spf").addEventListener("submit", async (e) => {
      e.preventDefault();
      const f = e.target;
      try { await api("admin/settings", { support: { auto_reply: f.auto_reply.checked, auto_text: Object.fromEntries(Object.keys(CAT).map((k) => [k, f["t_" + k].value.trim()])) } }); toast("ذخیره شد"); } catch (err) { toast(err.message); }
    });
  }

  /* ---------- اشتراک، درگاه و پیامک ---------- */
  function billing() {
    const b = S.billing, sm = S.sms;
    main().innerHTML = `<h1>اشتراک، درگاه و پیامک</h1><p class="muted">تا تعرفه و درگاه تنظیم نشود، دکمه خرید غیرفعال است. هیچ مبلغی از پیش تعیین نشده است.</p>
      ${modeBox()}
      <form id="bf">
      <div class="panel"><h2>تعرفه اشتراک (تومان)</h2><div class="grid2">
        <label class="field"><span>اشتراک هفتگی</span><input class="input" name="weekly_price" type="number" min="0" value="${b.weekly_price || ""}" placeholder="مثلاً ۲۰۰۰۰۰"></label>
        <label class="field"><span>مدت هفتگی (روز)</span><input class="input" name="weekly_days" type="number" min="1" value="${b.weekly_days}"></label>
        <label class="field"><span>اشتراک ماهانه</span><input class="input" name="monthly_price" type="number" min="0" value="${b.monthly_price || ""}"></label>
        <label class="field"><span>مدت ماهانه (روز)</span><input class="input" name="monthly_days" type="number" min="1" value="${b.monthly_days}"></label>
        <label class="field"><span>گذرنامهٔ ۴۸ ساعته (خالی = پنهان)</span><input class="input" name="pass48_price" type="number" min="0" value="${b.pass48_price || ""}"></label>
        <label class="field"><span>مدت گذرنامه (روز)</span><input class="input" name="pass48_days" type="number" min="1" value="${b.pass48_days || 2}"></label>
        <label class="field"><span>اشتراک حرفه‌ای مشاوران VIP (خالی = پنهان)</span><input class="input" name="vip_price" type="number" min="0" value="${b.vip_price || ""}"></label>
        <label class="field"><span>مدت VIP (روز)</span><input class="input" name="vip_days" type="number" min="1" value="${b.vip_days || 30}"></label>
        <label class="field"><span>طول دورهٔ رایگان ثبت‌نام (روز؛ ۰ = بدون دورهٔ رایگان)</span><input class="input" name="trial_days" type="number" min="0" max="365" value="${b.trial_days ?? 3}"></label>
        <label class="switch" style="align-self:end;margin-bottom:12px"><input type="checkbox" name="trial_enabled" ${b.trial_enabled ? "checked" : ""}><i></i>دورهٔ رایگان: هر کس تازه ثبت‌نام کند، همهٔ امکانات برایش باز است</label>
        <label class="field"><span>تعداد نتیجهٔ رایگان هر جست‌وجو (بدون اشتراک)</span><input class="input" name="free_results" type="number" min="0" max="100" value="${b.free_results}"></label>
        <label class="field"><span>تعداد فرصت برتر رایگان با جزئیات کامل</span><input class="input" name="free_preview" type="number" min="0" max="50" value="${b.free_preview}"></label>
      </div><p class="hint">خالی یا صفر = آن طرح نمایش داده نمی‌شود.</p></div>
      <div class="panel"><h2>روش‌های پرداخت</h2>
        <p class="hint">هر روشی که روشن و تنظیم شده باشد، در صفحهٔ خرید قابل انتخاب است؛ بقیه با برچسب «فعلاً فعال نیست» دیده می‌شوند.</p>
        <div class="methods">${(S.pay_methods || []).map((m) => `<label class="switch"><input type="checkbox" name="pm_${m.id}" ${(b.pay_methods || (b.gateway ? [b.gateway] : [])).includes(m.id) ? "checked" : ""}><i></i>${esc(m.name)} <small class="${m.ready ? "ok" : "muted"}">${m.ready ? "آماده" : "تنظیم نشده"}</small></label>`).join("<br>")}</div>
        <div class="grid2" style="margin-top:12px">
        <label class="field"><span>کد پذیرندهٔ زرین‌پال (Merchant ID)</span><input class="input input--ltr" name="merchant_id" value="${esc(b.merchant_id)}"></label>
        <input type="hidden" name="gateway" value="${esc(b.gateway || "")}">
      </div>
      <p class="hint">بله‌پی و کارت‌به‌کارت نیازی به نماد اعتماد ندارند. بله‌پی کاملاً خودکار است (تأیید پرداخت از خود بله)؛ کارت‌به‌کارت با ثبت رسید باز می‌شود و تطبیق نهایی با صورت‌حساب بانک با شماست.</p>
      <h3 style="margin-top:16px">کارت‌به‌کارت خودکار (بزن به کارت)</h3>
      <p class="hint">بدون درگاه بانکی و نماد اعتماد: خریدار به صفحهٔ پرداخت «بزن به کارت» می‌رود، مبلغ یکتا را با اپ بانک خود کارت‌به‌کارت می‌کند و پس از تطبیق خودکار، اشتراک همین‌جا فعال می‌شود.
        راه‌اندازی: در <a href="https://bezanbecard.ir/login" target="_blank" rel="noopener">bezanbecard.ir</a> ثبت‌نام کنید، کارت دریافت وجه را در داشبورد ثبت کنید، از بخش کلیدهای API یک کلید بسازید و این‌جا وارد کنید، سپس «کارت‌به‌کارت خودکار» را در روش‌های پرداخت روشن کنید. (ساخت سفارش با API در طرح‌های دارای API عمومی ممکن است.)</p>
      <div class="grid2">
        <label class="field"><span>کلید API (x-api-key)</span><input class="input input--ltr" name="bezan_api_key" value="${esc(b.bezan_api_key || "")}" placeholder="کلید را از داشبورد بزن به کارت بسازید" autocomplete="off"></label>
        <label class="field"><span>لینک پرداخت (تا وقتی کلید API ندارید)</span><input class="input input--ltr" name="bezan_link" value="${esc(b.bezan_link || "")}" placeholder="https://bezanbecard.ir/pay/link/..." autocomplete="off"></label>
        <p class="hint">بدون کلید API، کاربر با همین لینک پرداخت می‌کند و کد پیگیری را در سایت ثبت می‌کند؛ پرداخت در «پرداخت‌های در انتظار بررسی» تأیید یا رد می‌شود (طبق تنظیم «فعال‌سازی فوری» کارت‌به‌کارت). با وارد کردن کلید API، تأیید خودکار جای آن را می‌گیرد.</p>
        <label class="field"><span>مهلت واریز (دقیقه، ۱۵ تا ۱۲۰)</span><input class="input" name="bezan_expiry" type="number" min="15" max="120" value="${b.bezan_expiry || 30}"></label>
      </div>
      <div style="margin-top:8px"><button type="button" class="btn btn--line btn--sm" id="bezanTest">آزمون اتصال</button> <span class="hint" id="bezanRes"></span></div>
      <h3 style="margin-top:16px">کارت‌به‌کارت با ثبت رسید</h3><div class="grid2">
        <label class="field"><span>شمارهٔ کارت ۱۶ رقمی</span><input class="input input--ltr" name="card_number" value="${esc(b.card_number)}" placeholder="شمارهٔ کارت شما"></label>
        <label class="field"><span>نام دارندهٔ کارت</span><input class="input" name="card_holder" value="${esc(b.card_holder)}"></label>
        <label class="field"><span>بانک</span><input class="input" name="card_bank" value="${esc(b.card_bank)}"></label>
      </div>
      <div class="grid2" style="margin-top:10px">
        <label class="field"><span>گام مبلغ یکتا (تومان)</span><input class="input" name="card_step" type="number" min="1" value="${b.card_step || 1000}"></label>
        <label class="field"><span>حداکثر تعداد گام بالا و پایین قیمت</span><input class="input" name="card_span" type="number" min="1" max="1000" value="${b.card_span || 100}"></label>
      </div>
      <p class="hint">هر خریدار مبلغی یکتا می‌بیند تا واریزش در صورت‌حساب بانکی دقیق شناخته شود؛ با گام ۱۰۰۰ و قیمت ۵۰۰٬۰۰۰: ۵۰۰، ۴۹۹، ۵۰۱، ۴۹۸، ۵۰۲ هزار تومان و ... (نزدیک‌ترین مبلغ آزاد).</p>
      <fieldset class="panel" style="margin-top:12px;padding:12px 16px"><legend style="font-weight:800">📱 تأیید خودکار با پیامک بانک (گوشی اندروید)</legend>
        <label class="switch"><input type="checkbox" name="bank_sms_enabled" ${b.bank_sms_enabled ? "checked" : ""}><i></i>فعال: واریزها با پیامک بانک در چند ثانیه خودکار تأیید و اشتراک باز شود (بی‌نیاز از رسید)</label>
        <div class="grid2" style="margin-top:10px">
          <label class="field"><span>شماره یا نام فرستندهٔ پیامک بانک (چندتا با ویرگول)</span><input class="input input--ltr" name="bank_sms_senders" value="${esc(b.bank_sms_senders || "")}" placeholder="مثلاً BankMellat یا +9830009..."></label>
          <label class="field"><span>واحد مبلغ در پیامک</span><select class="select" name="bank_sms_unit"><option value="rial" ${b.bank_sms_unit !== "toman" ? "selected" : ""}>ریال (بیشتر بانک‌ها)</option><option value="toman" ${b.bank_sms_unit === "toman" ? "selected" : ""}>تومان</option></select></label>
        </div>
        <div class="grid2" style="margin-top:8px">
          <label class="field"><span>گزارش روزانه (ساعت ۸ صبح) در بله به این موبایل</span><input class="input input--ltr" name="report_phone" value="${esc(b.report_phone || "")}" inputmode="tel" placeholder="09xxxxxxxxx"></label>
          <label class="field"><span>شمارهٔ مدیر با دسترسی کامل و دائمی (بدون قفل؛ چندتا با ویرگول)</span><input class="input input--ltr" name="owner_phones" value="${esc(b.owner_phones || "")}" inputmode="tel" placeholder="09xxxxxxxxx"></label>
          <div class="field"><span>&nbsp;</span><button type="button" class="btn btn--line" id="reportTest">ارسال آزمایشی گزارش همین حالا</button><small id="reportRes" class="hint">${(() => { const d = S.daily_report || {}; if (!d.at) return "هنوز گزارشی فرستاده نشده است."; return (d.ok ? "✅ آخرین ارسال موفق در " + esc(d.via || "") + ": " : "⚠️ آخرین تلاش ناموفق: " + esc(d.error || "") + " — ") + when(d.at); })()}</small></div>
        </div>
        <p class="hint">گزارش دیروزِ پرداخت‌ها و پیامک‌های بانک هر روز یک بار از ساعت ۸ صبح تهران فرستاده می‌شود. این شماره باید یک بار با «دریافت کد در بله» در سایت وارد شده باشد تا به ربات بله وصل شود. خالی = خاموش.</p>
        <label class="field" style="margin-top:8px"><span>نشانی برای برنامهٔ گوشی (محرمانه؛ در خانهٔ URL برنامه بگذارید)</span><input class="input input--ltr" readonly value="${esc((S.bank_sms || {}).url || "")}" onclick="this.select()"></label>
        <p class="hint">برنامهٔ «Incoming SMS to URL forwarder» روی گوشی‌ای که سیم‌کارتِ پیامک‌های همین کارت در آن است: فرستنده = همان نام بالای پیامک بانک، URL = نشانی بالا، بقیه پیش‌فرض. مبلغ واریز با مبلغ یکتای هر خرید تطبیق داده می‌شود. پیامک‌های غیرواریزی ذخیره نمی‌شوند.</p>
        ${((S.bank_sms || {}).recent || []).length ? `<table class="table" style="margin-top:8px"><thead><tr><th>زمان</th><th>فرستنده</th><th>مبلغ (تومان)</th><th>نتیجه</th></tr></thead><tbody>${S.bank_sms.recent.slice(0, 12).map((m) => `<tr><td>${when(m.at)}</td><td dir="ltr">${esc(m.sender)}</td><td>${m.amount ? fa(m.amount) : "—"}</td><td>${{ matched: "✅ تأیید شد" + (m.payment_id ? " (پرداخت " + fa(m.payment_id) + ")" : ""), unmatched: "واریز بدون خرید هم‌مبلغ", ambiguous: "چند خرید هم‌مبلغ؛ دستی بررسی کنید", ignored: "واریز نبود", rejected: "فرستندهٔ ناشناس" }[m.status] || esc(m.status)}</td></tr>`).join("")}</tbody></table>` : `<p class="hint">هنوز پیامکی نرسیده است. پس از تنظیم برنامه، دکمهٔ Test را در برنامه بزنید و این صفحه را تازه کنید.</p>`}
      </fieldset>
      <fieldset class="panel" style="margin-top:12px;padding:12px 16px"><legend style="font-weight:800">فعال‌سازی پس از ثبت رسید</legend>
        <label class="switch"><input type="radio" name="card_mode" value="auto" ${b.card_auto_activate ? "checked" : ""}> خودکار: اشتراک با ثبت رسید فوراً باز می‌شود؛ شما بعداً رسید را با صورت‌حساب بانک تطبیق می‌دهید و در صورت رد، روزها پس گرفته می‌شود.</label><br>
        <label class="switch" style="margin-top:8px"><input type="radio" name="card_mode" value="manual" ${b.card_auto_activate ? "" : "checked"}> دستی: اشتراک فقط پس از تأیید شما در «کاربران و پرداخت‌ها» باز می‌شود.</label>
        <p class="hint">تأیید واقعی واریز بدون اتصال به سامانهٔ بانک ممکن نیست؛ «خودکار» یعنی اعتماد اولیه به رسید و بررسی بعدی. در هر دو حالت، اگر الگوی پیامک فعال‌سازی تعریف شده باشد، پیامک «دسترسی شما باز شد» ارسال می‌شود.</p>
      </fieldset>
      <label class="switch" style="margin-top:14px"><input type="checkbox" name="sandbox" ${b.sandbox ? "checked" : ""}><i></i>محیط آزمایشی درگاه (Sandbox)</label><br><br>
      <label class="switch"><input type="checkbox" name="test_mode" ${b.test_mode ? "checked" : ""}><i></i>حالت آزمایشی پرداخت: اشتراک بدون پرداخت فعال شود</label>
      <p class="hint" style="color:var(--over)">حالت آزمایشی پرداخت فقط برای آزمون است؛ پیش از انتشار عمومی حتماً خاموشش کنید.</p></div>
      <div class="panel"><h2>پیام‌رسان بله: کد ورود، بله‌پی و پیام رسید</h2>
        <ol class="hint" style="line-height:2.1;padding-inline-start:18px">
          <li>در بله، ربات <b dir="ltr">@botfather</b> را باز کنید، دستور <b dir="ltr">/newbot</b> را بزنید و نام و نام کاربری ربات (مثلاً <span dir="ltr">forsatmelk_bot</span>) را بدهید. توکن ربات را این‌جا بگذارید.</li>
          <li>برای بله‌پی: در همان botfather، بخش پرداخت ربات را باز کنید و «توکن پرداخت» (Provider Token) را بگیرید؛ بسته به نوع حساب، شمارهٔ کارت، شمارهٔ کیف پول بله یا کد درگاه و پذیرنده است.</li>
          <li>کلیدهای زیر را روشن کنید و «ذخیره» و سپس «آزمون اتصال» را بزنید. سرور خودش پیام‌های ربات را می‌خواند؛ وب‌هوک لازم نیست.</li>
        </ol>
        <div class="grid2">
          <label class="field"><span>توکن ربات</span><input class="input input--ltr" name="bale_token" value="${esc(S.bale?.token || "")}" placeholder="123456789:AA..."></label>
          <label class="field"><span>نام کاربری ربات (بدون @)</span><input class="input input--ltr" name="bale_bot" value="${esc(S.bale?.bot_username || "")}" placeholder="forsatmelk_bot"></label>
          <label class="field"><span>توکن پرداخت (Provider Token)</span><input class="input input--ltr" name="bale_provider" value="${esc(S.bale?.provider_token || "")}"></label>
        </div>
        <label class="switch"><input type="checkbox" name="bale_otp" ${S.bale?.otp ? "checked" : ""}><i></i>ارسال کد ورود در بله (کاربر بار اول شماره‌اش را در ربات تأیید می‌کند)</label><br>
        <label class="switch"><input type="checkbox" name="bale_pay" ${S.bale?.pay ? "checked" : ""}><i></i>پرداخت با بله‌پی (کلید «بله‌پی» در روش‌های پرداخت را هم روشن کنید)</label><br>
        <label class="switch"><input type="checkbox" name="bale_notify" ${S.bale?.notify !== false ? "checked" : ""}><i></i>رسید پرداخت و پیام فعال‌سازی در بله</label>
        <p class="hint">وضعیت: ${S.bale_state?.running ? "در حال کار" : "خاموش (توکن یا نام ربات وارد نشده)"}${S.bale_state?.last_ok ? "، آخرین ارتباط موفق " + when(S.bale_state.last_ok) : ""}${S.bale_state?.last_error ? `، آخرین خطا: <span class="bad">${esc(S.bale_state.last_error)}</span>` : ""}؛ ${S.bale_state?.links || 0} کاربر ربات را وصل کرده‌اند.</p>
        <button type="button" class="btn btn--line" id="baleTest">آزمون اتصال ربات</button> <span id="baleRes" class="small"></span>
      </div>
      <div class="panel"><h2>ربات تلگرام: دستیار هوشمند، پشتیبانی و هشدار «خبرم کن»</h2>
        <ol class="hint" style="line-height:2.1;padding-inline-start:18px">
          <li>در تلگرام، ربات <b dir="ltr">@BotFather</b> را باز کنید، دستور <b dir="ltr">/newbot</b> را بزنید و نام و نام کاربری ربات را بدهید؛ توکن را این‌جا بگذارید.</li>
          <li>«ذخیره» و سپس «آزمون اتصال» را بزنید. کاربر ربات را باز و «Start» را می‌زند؛ منوی فارسی ظاهر می‌شود و با «👤 حساب من» شماره‌اش را تأیید می‌کند تا اشتراکش شناخته شود. در «خبرم کن» سایت هم گزینهٔ تلگرام هست.</li>
          <li><b>مهم:</b> اگر سرور در ایران است، سرور تلگرام (api.telegram.org) فقط با پروکسی خروجی در دسترس است؛ همان پروکسی بخش «دریافت آگهی‌ها» برای تلگرام هم به کار می‌رود. اگر آزمون اتصال خطا داد، پروکسی را بررسی کنید.</li>
        </ol>
        <div class="grid2">
          <label class="field"><span>توکن ربات تلگرام</span><input class="input input--ltr" name="tg_token" value="${esc(S.telegram?.token || "")}" placeholder="123456789:AA..."></label>
          <label class="field"><span>نام کاربری ربات (بدون @)</span><input class="input input--ltr" name="tg_bot" value="${esc(S.telegram?.bot_username || "")}" placeholder="forsatmelk_bot"></label>
        </div>
        <label class="field"><span>نشانی واسط تلگرام (اگر سرور در ایران است)</span><input class="input input--ltr" name="tg_api" value="${esc(S.telegram?.api_base || "")}" placeholder="https://forsatmelk-tg.yourname.workers.dev"></label>
        <p class="hint">سرورهای ایران به api.telegram.org دسترسی ندارند (خطای «Network is unreachable»). یک واسط رایگان بسازید و نشانی آن را این‌جا بگذارید: اسکریپت گوگل (فایل <b dir="ltr">deploy/telegram-relay-apps-script.gs</b>؛ نشانی به <b dir="ltr">/exec</b> ختم می‌شود) یا Cloudflare Workers (فایل <b dir="ltr">deploy/telegram-relay-worker.js</b>). خالی یعنی اتصال مستقیم.</p>
        <label class="switch"><input type="checkbox" name="tg_relay_get" ${S.telegram?.relay_get ? "checked" : ""}><i></i>واسط اسکریپت گوگل: بدنهٔ درخواست در نشانی (GET) فرستاده شود — فقط پس از جای‌گذاری نسخهٔ تازهٔ <b dir="ltr">telegram-relay-apps-script.gs</b> و Deploy دوباره روشن کنید</label><br>
        <label class="switch"><input type="checkbox" name="tg_assistant" ${S.telegram?.assistant !== false ? "checked" : ""}><i></i>دستیار هوشمند فارسی (منو، جست‌وجوی شهر و محله، شکارهای طلایی، رادار، ماشین‌حساب، قیمت محله، پرسش‌ها و تیکت پشتیبانی)</label><br>
        <label class="switch"><input type="checkbox" name="tg_alerts" ${S.telegram?.alerts !== false ? "checked" : ""}><i></i>ارسال هشدار «خبرم کن» در تلگرام فعال باشد</label><br>
        <label class="switch"><input type="checkbox" name="tg_notify" ${S.telegram?.notify !== false ? "checked" : ""}><i></i>رسید پرداخت، پاسخ تیکت‌ها و یادآوری تمدید اشتراک در تلگرام</label>
        <p class="hint">پرسشی که ربات پاسخ مطمئنش را ندارد، با تأیید کاربر به‌صورت تیکت در بخش «پشتیبانی» همین پنل ثبت می‌شود و پاسخ شما خودکار در تلگرام به کاربر می‌رسد.</p>
        <p class="hint">وضعیت: ${S.telegram_state?.running ? "در حال کار" : "خاموش (توکن یا نام ربات وارد نشده)"}${S.telegram_state?.last_poll ? "، آخرین بررسی پیام‌های تازهٔ تلگرام " + when(S.telegram_state.last_poll) : "، دریافت پیام از تلگرام هنوز موفق نبوده"}${S.telegram_state?.poll_error ? `، <span class="bad">${esc(S.telegram_state.poll_error)}</span>` : ""}${S.telegram_state?.last_error && S.telegram_state.last_error !== S.telegram_state.poll_error ? `، آخرین خطا: <span class="bad">${esc(S.telegram_state.last_error)}</span>` : ""}؛ ${fa(S.telegram_state?.links || 0)} کاربر ربات را وصل کرده‌اند و ${fa(S.telegram_state?.alerts || 0)} هشدار فعال تلگرامی هست.</p>
        <button type="button" class="btn btn--line" id="tgTest">آزمون اتصال ربات تلگرام</button> <span id="tgRes" class="small"></span>
      </div>
      <div class="panel"><h2>سامانه پیامک برای کد ورود</h2><div class="grid2">
        <label class="field"><span>سامانه</span><select class="select" name="provider">
          <option value="payamak" ${sm.provider === "payamak" ? "selected" : ""}>پنل پیامک هاست‌ایران / ملی پیامک</option>
          <option value="kavenegar" ${sm.provider !== "payamak" ? "selected" : ""}>کاوه‌نگار</option></select></label>
        <label class="field" data-only="payamak"><span>نام کاربری پنل پیامک</span><input class="input input--ltr" name="username" value="${esc(sm.username || "")}"></label>
        <label class="field"><span data-only="payamak">رمز پنل یا کلید API</span><span data-only="kavenegar">کلید API</span><input class="input input--ltr" name="api_key" value="${esc(sm.api_key)}"></label>
        <label class="field"><span data-only="payamak">کد الگو (bodyId)</span><span data-only="kavenegar">نام قالب Verify</span><input class="input input--ltr" name="template" value="${esc(sm.template)}"></label>
        <label class="field"><span data-only="payamak">کد الگوی پیامک فعال‌سازی (اختیاری)</span><span data-only="kavenegar">نام قالب پیامک فعال‌سازی (اختیاری)</span><input class="input input--ltr" name="notify_template" value="${esc(sm.notify_template || "")}"></label>
        <label class="field"><span>الگوی پیامک «تیکت شما دریافت شد» (اختیاری؛ متغیر: شمارهٔ تیکت)</span><input class="input input--ltr" name="ticket_template" value="${esc(sm.ticket_template || "")}"></label>
        <label class="field"><span>الگوی پیامک «پاسخ تیکت آماده است» (اختیاری؛ متغیر: شمارهٔ تیکت)</span><input class="input input--ltr" name="reply_template" value="${esc(sm.reply_template || "")}"></label>
      </div>
      <p class="hint">تأیید ثبت تیکت و آماده شدن پاسخ، همیشه در بله برای کاربرانی که ربات را وصل کرده‌اند ارسال می‌شود؛ پیامکش فقط وقتی که الگوی آن را این‌جا بگذارید.</p>
      <p class="hint">پیامک فعال‌سازی: الگویی دوم بسازید، مثلاً «دسترسی شما به فرصت ملک برای {0} روز باز شد.»؛ متغیر آن تعداد روز اشتراک است. ${S.sms_last_notify ? `آخرین ارسال: ${S.sms_last_notify.ok ? "موفق" : "ناموفق"} به ${esc(S.sms_last_notify.phone)}${S.sms_last_notify.ok ? "" : " — " + esc(S.sms_last_notify.resp)}` : ""}</p>
      <label class="switch" style="margin-top:14px"><input type="checkbox" name="dev_mode" ${sm.dev_mode ? "checked" : ""}><i></i>تا تنظیم پیامک، کد ورود روی صفحه نمایش داده شود (فقط روی همین رایانه، هرگز از اینترنت)</label>
      <p class="hint" data-only="payamak">در پنل پیامک، بخش «وب‌سرویس خدماتی (الگو)»، یک الگو بسازید، مثلاً: «کد ورود شما به فرصت ملک: {0}». پس از تأیید الگو، کد عددی آن را این‌جا وارد کنید. متغیر اول الگو همان کد پنج‌رقمی است.</p>
      <p class="hint" data-only="kavenegar">در قالب Verify کاوه‌نگار، متغیر کد را %token قرار دهید.</p></div>
      <div class="panel"><h2>ایمیل (خوش‌آمد و بازیابی رمز)</h2>
        <p class="hint">برای ایمیل خوش‌آمد پس از ثبت‌نام و لینک بازیابی رمز. مشخصات SMTP را از سرویس ایمیل خود (مثلاً ایمیل دامنهٔ هاست) بگیرید. تا تنظیم نشود، بازیابی رمز فقط با موبایل (پیامک یا بله) انجام می‌شود.</p>
        <div class="grid2">
          <label class="field"><span>سرور SMTP</span><input class="input input--ltr" name="em_host" value="${esc(S.email?.host || "")}" placeholder="mail.forsatmelk.ir"></label>
          <label class="field"><span>پورت</span><input class="input input--ltr" name="em_port" type="number" value="${S.email?.port || 465}"></label>
          <label class="field"><span>امنیت اتصال</span><select class="select" name="em_sec">${[["ssl", "SSL (پورت ۴۶۵)"], ["starttls", "STARTTLS (پورت ۵۸۷)"], ["none", "بدون رمزنگاری"]].map(([v, n]) => `<option value="${v}" ${(S.email?.security || "ssl") === v ? "selected" : ""}>${n}</option>`).join("")}</select></label>
          <label class="field"><span>نام کاربری SMTP</span><input class="input input--ltr" name="em_user" value="${esc(S.email?.user || "")}"></label>
          <label class="field"><span>رمز SMTP</span><input class="input input--ltr" name="em_pass" type="password" value="${esc(S.email?.password || "")}" autocomplete="new-password"></label>
          <label class="field"><span>نشانی فرستنده</span><input class="input input--ltr" name="em_from" value="${esc(S.email?.from_addr || "")}" placeholder="no-reply@forsatmelk.ir"></label>
        </div>
        <div style="display:flex;gap:8px;align-items:center;margin-top:10px;flex-wrap:wrap"><input class="input input--ltr" id="emTo" placeholder="ایمیل آزمایشی شما" style="max-width:280px"><button type="button" class="btn btn--line" id="emTest">ارسال ایمیل آزمایشی</button><span id="emRes" class="small"></span></div>
        ${S.email_last ? `<p class="hint">آخرین ارسال: ${when(S.email_last.at)} به ${esc(S.email_last.to)} — ${S.email_last.ok ? '<span class="ok">موفق</span>' : `<span class="bad">${esc(S.email_last.error)}</span>`}</p>` : ""}
      </div>
      <button class="btn btn--hot btn--lg">ذخیره</button></form>`;
    $("#emTest").addEventListener("click", async () => {
      $("#emRes").textContent = "در حال ارسال… (اول «ذخیره» را زده باشید)";
      try { const r = await api("admin/email-test", { to: $("#emTo").value.trim() }); $("#emRes").innerHTML = r.ok ? '<span class="ok">ارسال شد</span>' : `<span class="bad">${esc(r.error)}</span>`; } catch (err) { $("#emRes").textContent = err.message; }
    });
    $("#tgTest").addEventListener("click", async () => {
      $("#tgRes").textContent = "در حال آزمون…";
      try { const r = await api("admin/telegram-test", {}); $("#tgRes").innerHTML = r.ok ? `<span class="ok">متصل است: ${esc(r.bot.first_name || "")} @${esc(r.bot.username || "")}</span>` : `<span class="bad">${esc(r.error)}</span>`; }
      catch (err) { $("#tgRes").textContent = err.message; }
    });
    $("#baleTest").addEventListener("click", async () => {
      $("#baleRes").textContent = "در حال آزمون…";
      try { const r = await api("admin/bale-test", {}); $("#baleRes").innerHTML = r.ok ? `<span class="ok">متصل است: ${esc(r.bot.first_name || "")} @${esc(r.bot.username || "")}</span>` : `<span class="bad">${esc(r.error)}</span>`; }
      catch (err) { $("#baleRes").textContent = err.message; }
    });
    $("#reportTest")?.addEventListener("click", async () => {
      $("#reportRes").textContent = "در حال ارسال… (اگر شماره را تازه وارد کرده‌اید، اول «ذخیره» را بزنید)";
      try { const r = await api("admin/daily-report-test", {}); $("#reportRes").innerHTML = r.ok ? `<span class="ok">گزارش در بله فرستاده شد ✓</span>` : `<span class="bad">${esc(r.error || "ارسال نشد")}</span>`; }
      catch (err) { $("#reportRes").textContent = err.message; }
    });
    $("#bezanTest")?.addEventListener("click", async () => {
      $("#bezanRes").textContent = "در حال آزمون… (اگر کلید را تازه وارد کرده‌اید، اول «ذخیره» را بزنید)";
      try { const r = await api("admin/bezan-test", {}); $("#bezanRes").innerHTML = r.ok ? `<span class="ok">متصل است: ${esc(r.store || "")}${r.subscription?.status ? " · اشتراک: " + esc(r.subscription.status) : ""}</span>` : `<span class="bad">${esc(r.error)}</span>`; }
      catch (err) { $("#bezanRes").textContent = err.message; }
    });
    const showSms = () => $$("#bf [data-only]").forEach((el) => { el.hidden = el.dataset.only !== $("#bf [name=provider]").value; });
    $("#bf [name=provider]").addEventListener("change", showSms);
    showSms();
    $("#bf").addEventListener("submit", async (e) => {
      e.preventDefault();
      const f = e.target;
      const body = {
        billing: { weekly_price: +f.weekly_price.value || 0, weekly_days: +f.weekly_days.value || 7, monthly_price: +f.monthly_price.value || 0, monthly_days: +f.monthly_days.value || 30, pass48_price: +f.pass48_price.value || 0, pass48_days: +f.pass48_days.value || 2, vip_price: +f.vip_price.value || 0, vip_days: +f.vip_days.value || 30,
          free_preview: +f.free_preview.value || 0, free_results: +f.free_results.value || 0, trial_enabled: f.trial_enabled.checked && +f.trial_days.value > 0, trial_days: f.trial_days.value === "" ? 3 : Math.max(0, +f.trial_days.value),
          card_number: f.card_number.value.trim(), card_holder: f.card_holder.value.trim(), card_bank: f.card_bank.value.trim(), card_auto_activate: f.card_mode.value === "auto", card_step: +f.card_step.value || 1000, card_span: +f.card_span.value || 100, bank_sms_enabled: f.bank_sms_enabled.checked, bank_sms_senders: f.bank_sms_senders.value.trim(), bank_sms_unit: f.bank_sms_unit.value, report_phone: f.report_phone.value.trim(), owner_phones: f.owner_phones.value.trim(), gateway: f.gateway.value, merchant_id: f.merchant_id.value.trim(), bezan_api_key: f.bezan_api_key.value.trim(), bezan_link: f.bezan_link.value.trim(), bezan_expiry: Math.min(120, Math.max(15, +f.bezan_expiry.value || 30)), sandbox: f.sandbox.checked, test_mode: f.test_mode.checked,
          pay_methods: (S.pay_methods || []).map((m) => m.id).filter((id) => f["pm_" + id] && f["pm_" + id].checked) },
        email: { host: f.em_host.value.trim(), port: +f.em_port.value || 465, security: f.em_sec.value, user: f.em_user.value.trim(), password: f.em_pass.value, from_addr: f.em_from.value.trim() },
        telegram: { token: f.tg_token.value.trim(), bot_username: f.tg_bot.value.trim(), alerts: f.tg_alerts.checked, assistant: f.tg_assistant.checked, notify: f.tg_notify.checked, api_base: f.tg_api.value.trim(), relay_get: f.tg_relay_get.checked },
        bale: { token: f.bale_token.value.trim(), bot_username: f.bale_bot.value.trim(), provider_token: f.bale_provider.value.trim(), otp: f.bale_otp.checked, pay: f.bale_pay.checked, notify: f.bale_notify.checked },
        sms: { provider: f.provider.value, username: f.username.value.trim(), api_key: f.api_key.value.trim(), template: f.template.value.trim(), notify_template: f.notify_template.value.trim(), ticket_template: f.ticket_template.value.trim(), reply_template: f.reply_template.value.trim(), dev_mode: f.dev_mode.checked },
      };
      try { await api("admin/settings", body); toast("ذخیره شد"); S = await api("admin/state"); } catch (err) { toast(err.message); }
    });
  }

  /* ---------- تنظیمات سایت ---------- */
  function site() {
    const s = S.site;
    main().innerHTML = `<h1>تنظیمات سایت</h1><p class="muted">نام و معرفی سایت روی همه صفحه‌ها نمایش داده می‌شود.</p>
      <form id="sf"><div class="panel"><div class="grid2">
        <label class="field"><span>نام سایت</span><input class="input" name="name" value="${esc(s.name)}"></label>
        <label class="field"><span>شعار کوتاه</span><input class="input" name="tagline" value="${esc(s.tagline)}"></label>
        <label class="field"><span>ایمیل پشتیبانی (اختیاری)</span><input class="input input--ltr" name="email" type="email" value="${esc(s.email)}"></label>
      </div><label class="field" style="margin-top:14px"><span>درباره سایت</span><textarea class="textarea" name="about">${esc(s.about)}</textarea></label></div>
      <div class="panel"><h2>ویدیوهای معرفی صفحهٔ اول</h2>
        <p class="hint">هر ویدیو را در آپارات بارگذاری کنید و نشانی صفحهٔ آن را در یک ردیف بگذارید (مثلاً <span dir="ltr">https://www.aparat.com/v/AbCd1</span>؛ کد جاسازی آپارات، یوتیوب یا فایل mp4 هم پذیرفته می‌شود). از ویدیوهای «فعال»، برای هر بازدید یکی به‌تصادف نمایش داده می‌شود؛ اگر فقط یکی فعال باشد، همیشه همان. عنوان و توضیح هر ردیف اختیاری است و اگر خالی بماند، عنوان و توضیح عمومی پایین به کار می‌رود.</p>
        <style>@media (max-width:760px){.vrow{grid-template-columns:auto minmax(0,1fr) auto!important}.vrow .v_title,.vrow .v_desc{grid-column:1/-1}}</style>
        <div id="vids" style="display:grid;gap:10px;margin-top:10px"></div>
        <button type="button" class="btn btn--line btn--sm" id="vidAdd" style="margin-top:10px">+ افزودن ویدیو</button>
        <div class="grid2" style="margin-top:16px">
          <label class="field"><span>عنوان عمومی بخش</span><input class="input" name="video_title" value="${esc(s.video_title || "")}" placeholder="فرصت ملک در یک نگاه"></label>
          <label class="field"><span>توضیح عمومی زیر عنوان</span><input class="input" name="video_desc" value="${esc(s.video_desc || "")}"></label>
        </div>
        <p class="hint"><a href="/#video" target="_blank" rel="noopener">دیدن بخش ویدیو در سایت ↗</a> (با هر بار تازه کردن صفحه ممکن است ویدیوی دیگری بیاید)</p>
      </div>
      <div class="panel"><h2>منبع نقشه (اختیاری)</h2>
        <p class="hint">نقشه از طریق سرور خود سایت و با چند منبع پشتیبان (OpenStreetMap و منابع ماهواره‌ای) نمایش داده و ذخیره می‌شود. اگر از یک سرویس نقشهٔ ایرانی مثل Map.ir کلید گرفته‌اید، نشانی کاشی‌اش را این‌جا بگذارید تا همیشه اول از همان گرفته شود (سریع‌تر در ایران و مستقل از اینترنت بین‌الملل). نشانی باید {z}، {x} و {y} داشته باشد؛ کلید را داخل خود نشانی بگذارید.</p>
        <div class="grid2"><label class="field"><span>نقشهٔ خیابان</span><input class="input input--ltr" id="tileStreet" value="${esc((S.tiles || {}).street || "")}" placeholder="https://…/{z}/{x}/{y}.png?x-api-key=…"></label>
        <label class="field"><span>نقشهٔ ماهواره‌ای</span><input class="input input--ltr" id="tileSat" value="${esc((S.tiles || {}).sat || "")}" placeholder="https://…/{z}/{x}/{y}.jpg"></label></div></div>
      <div class="panel"><h2>اطلاعات تماس آگهی برای مشترکان</h2>
        <label class="field"><span>شمارهٔ تلفن آگهی</span><select class="select" id="contactMode">
          <option value="none" ${S.display_full.contact_mode === "none" ? "selected" : ""}>نمایش داده نشود</option>
          <option value="owner" ${S.display_full.contact_mode === "owner" ? "selected" : ""}>فقط شمارهٔ مالک (آگهی‌های شخصی، نه مشاور املاک)</option>
          <option value="all" ${S.display_full.contact_mode === "all" ? "selected" : ""}>شمارهٔ هر آگهی‌دهنده</option></select></label>
        <label class="switch" style="margin-top:12px"><input type="checkbox" id="showAddress" ${S.display_full.show_address ? "checked" : ""}><i></i>نمایش نشانی تقریبی و موقعیت دقیق نقشه برای مشترکان</label>
        <p class="hint">شماره فقط وقتی ذخیره و نمایش داده می‌شود که منبع آگهی آن را بدون ورود به حساب کاربری برگرداند. برای کاربران بدون اشتراک، شماره و نشانی هرگز ارسال نمی‌شود و موقعیت نقشه حدود یک کیلومتر گرد می‌شود.</p></div>
      <div class="panel"><h2>هویت و پشتیبانی</h2><p class="hint">تا خالی است، سطر مربوط در سایت نمایش داده نمی‌شود.</p><div class="grid2">
        <label class="field"><span>پیوند پشتیبانی (https:// یا tel: یا mailto:)</span><input class="input input--ltr" id="o_support_url" value="${esc(S.owner.support_url)}"></label>
        <label class="field"><span>متن پیوند پشتیبانی</span><input class="input" id="o_support_label" value="${esc(S.owner.support_label)}"></label>
        <label class="field"><span>نام حقوقی و شناسه</span><input class="input" id="o_legal_name" value="${esc(S.owner.legal_name)}"></label>
        <label class="field"><span>پیوند نماد اعتماد الکترونیکی</span><input class="input input--ltr" id="o_enamad_url" value="${esc(S.owner.enamad_url)}"></label>
        <label class="field"><span>تلفن پشتیبانی (در پانویس و دادهٔ گوگل)</span><input class="input input--ltr" id="o_phone" placeholder="021-12345678" value="${esc(S.owner.phone || "")}"></label>
        <label class="field"><span>ساعت پاسخ‌گویی</span><input class="input" id="o_hours" placeholder="شنبه تا پنجشنبه، ۹ تا ۱۸" value="${esc(S.owner.hours || "")}"></label>
        ${[["instagram", "اینستاگرام"], ["telegram", "تلگرام"], ["bale", "بله"], ["eitaa", "ایتا"], ["aparat", "آپارات"], ["linkedin", "لینکدین"]].map(([k, l]) =>
          `<label class="field"><span>صفحهٔ ${l} (https://)</span><input class="input input--ltr" id="o_${k}" value="${esc(S.owner[k] || "")}"></label>`).join("")}
      </div><p class="hint">تلفن، ساعت و شبکه‌های اجتماعی در نوار اعتماد پانویس همهٔ صفحه‌ها و در دادهٔ ساخت‌یافتهٔ سازمان (sameAs) برای گوگل می‌آیند.</p><label class="field" style="margin-top:12px"><span>سیاست بازگشت وجه (یک یا دو جمله)</span><textarea class="textarea" id="o_refund_text">${esc(S.owner.refund_text)}</textarea></label></div>
      <button class="btn btn--hot btn--lg">ذخیره</button></form>`;
    // ردیف‌های ویدیو: دست‌کم سه ردیف؛ پیوند تکی قدیمی هم به‌عنوان ردیف اول می‌آید
    const vlist = (s.videos && s.videos.length ? s.videos : s.video_url ? [{ url: s.video_url, on: true }] : []).slice();
    const vrow = (v = {}) => {
      const r = document.createElement("div");
      r.className = "vrow";
      r.style.cssText = "display:grid;grid-template-columns:auto minmax(0,2fr) minmax(0,1fr) minmax(0,1.2fr) auto;gap:8px;align-items:center;padding:10px;border:1px solid var(--line,#ddd);border-radius:12px";
      r.innerHTML = `<label title="فعال" style="display:flex;align-items:center;gap:6px;white-space:nowrap"><input type="checkbox" class="v_on" ${v.on !== false && v.url ? "checked" : v.url ? "" : "checked"}> فعال</label>
        <input class="input input--ltr v_url" placeholder="https://www.aparat.com/v/..." value="${esc(v.url || "")}">
        <input class="input v_title" placeholder="عنوان (اختیاری)" value="${esc(v.title || "")}">
        <input class="input v_desc" placeholder="توضیح کوتاه (اختیاری)" value="${esc(v.desc || "")}">
        <button type="button" class="btn btn--ghost btn--sm v_del" title="حذف ردیف">✕</button>`;
      r.querySelector(".v_del").addEventListener("click", () => { r.remove(); if ($$("#vids .vrow").length < 1) $("#vids").appendChild(vrow()); });
      return r;
    };
    while (vlist.length < 3) vlist.push({});
    vlist.forEach((v) => $("#vids").appendChild(vrow(v)));
    $("#vidAdd").addEventListener("click", () => { if ($$("#vids .vrow").length < 12) $("#vids").appendChild(vrow()); });
    $("#sf").addEventListener("submit", async (e) => {
      e.preventDefault();
      const data = Object.fromEntries(new FormData(e.target).entries());
      data.videos = $$("#vids .vrow").map((r) => ({ url: r.querySelector(".v_url").value.trim(), title: r.querySelector(".v_title").value.trim(), desc: r.querySelector(".v_desc").value.trim(), on: r.querySelector(".v_on").checked })).filter((v) => v.url);
      data.video_url = (data.videos.find((v) => v.on) || {}).url || "";   // سازگاری با نسخه‌های قبلی
      const OK = ["support_url", "support_label", "legal_name", "enamad_url", "refund_text", "phone", "hours", "instagram", "telegram", "bale", "eitaa", "aparat", "linkedin"];
      const owner = Object.fromEntries(OK.map((k) => [k, $("#o_" + k).value.trim()]));
      OK.forEach((k) => delete data[k]);
      try { await api("admin/settings", { tiles: { street: $("#tileStreet").value.trim(), sat: $("#tileSat").value.trim() }, site: data, owner, display: { contact_mode: $("#contactMode").value, show_address: $("#showAddress").checked } }); toast("ذخیره شد"); S = await api("admin/state"); } catch (err) { toast(err.message); }
    });
  }

  /* ---------- رمز ---------- */
  function security() {
    main().innerHTML = `<h1>رمز عبور</h1><p class="muted">رمز ورود به این پنل</p>
      <form id="pw" class="panel" style="max-width:460px;display:grid;gap:12px"><input class="input" type="password" name="a" placeholder="رمز جدید" minlength="6" required autocomplete="new-password"><input class="input" type="password" name="b" placeholder="تکرار رمز جدید" minlength="6" required autocomplete="new-password"><button class="btn btn--ink">تغییر رمز</button></form>`;
    $("#pw").addEventListener("submit", async (e) => {
      e.preventDefault();
      if (e.target.a.value !== e.target.b.value) { toast("رمزها یکسان نیستند"); return; }
      try { await api("admin/settings", { new_password: e.target.a.value }); toast("رمز تغییر کرد"); e.target.reset(); } catch (err) { toast(err.message); }
    });
  }

  token ? load() : login();
})();
