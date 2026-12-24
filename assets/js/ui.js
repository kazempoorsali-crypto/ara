/* ابزارهای نمایشی مشترک: قالب‌بندی، آیکون، تصویرسازی، کارت آگهی، نمودار و نقشه */
const UI = (() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const fa = (n) => Number(n).toLocaleString("fa-IR");
  const tt = (s) => esc(String(s ?? "").replace(/\d/g, (d) => "۰۱۲۳۴۵۶۷۸۹"[d]));
  const faY = (n) => Number(n).toLocaleString("fa-IR", { useGrouping: false });
  const num = (s) => { const v = parseFloat(NLP.toEn(String(s ?? "")).replace(/[^\d.]/g, "")); return isNaN(v) ? 0 : v; };
  const store = {
    get(k, d) { try { const v = localStorage.getItem("ara:" + k); return v ? JSON.parse(v) : d; } catch { return d; } },
    set(k, v) { try { localStorage.setItem("ara:" + k, JSON.stringify(v)); } catch { /* حالت خصوصی */ } },
  };
  function money(v) {
    if (v == null || v === 0) return null;
    if (v >= 1e9) return fa(+(v / 1e9).toFixed(v >= 1e10 ? 1 : 2)) + " میلیارد";
    if (v >= 1e6) return fa(+(v / 1e6).toFixed(v >= 1e8 ? 0 : 1)) + " میلیون";
    if (v >= 1e3) return fa(Math.round(v / 1e3)) + " هزار";
    return fa(v);
  }
  function ago(ts) {
    if (!ts) return "";
    const s = Date.now() / 1000 - ts;
    if (s < 3600) return "لحظاتی پیش";
    if (s < 86400) return fa(Math.floor(s / 3600)) + " ساعت پیش";
    if (s < 86400 * 30) return fa(Math.floor(s / 86400)) + " روز پیش";
    return fa(Math.floor(s / 86400 / 30)) + " ماه پیش";
  }
  const cityOf = (k) => CITIES.find((c) => c.id === k);
  const provOf = (k) => PROVINCES.find((p) => p.id === k);
  const kindName = (k) => (PROPERTY_TYPES.find((t) => t.id === k) || { name: "" }).name;
  const dealName = (d) => (DEAL_TYPES.find((x) => x.id === d) || { name: "" }).name;

  function toast(msg) {
    const t = $("#toast"); t.textContent = msg; t.classList.add("is-on");
    clearTimeout(toast.t); toast.t = setTimeout(() => t.classList.remove("is-on"), 2800);
  }

  /* ---------- آیکون‌ها ---------- */
  const I = {
    sun: '<circle cx="12" cy="12" r="4.5"/><path d="M12 2v2.5M12 19.5V22M4.2 4.2l1.8 1.8M18 18l1.8 1.8M2 12h2.5M19.5 12H22M4.2 19.8 6 18M18 6l1.8-1.8"/>',
    moon: '<path d="M20.5 14.2A8.5 8.5 0 1 1 9.8 3.5a6.8 6.8 0 0 0 10.7 10.7z"/>',
    bed: '<path d="M3 19v-7h18v7M3 16h18M5 12V7a1.5 1.5 0 011.5-1.5h11A1.5 1.5 0 0119 7v5M8 12v-2h8v2"/>',
    date: '<rect x="4" y="5" width="16" height="15" rx="2"/><path d="M4 10h16M8 3v4M16 3v4"/>',
    drop: '<path d="M3 6l6.5 6.5 4-4L21 16M21 10v6h-6"/>',
    home: '<path d="M3 11l9-7 9 7v9a1 1 0 01-1 1h-5v-6H9v6H4a1 1 0 01-1-1z"/>',
    car: '<path d="M5 16l1.5-5.2A2 2 0 018.4 9.3h7.2a2 2 0 011.9 1.5L19 16M4 16h16v3a1 1 0 01-1 1h-1.5a1 1 0 01-1-1v-1h-9v1a1 1 0 01-1 1H5a1 1 0 01-1-1z"/><circle cx="7.5" cy="16.5" r=".6"/><circle cx="16.5" cy="16.5" r=".6"/>',
    spark: '<path d="M12 2l1.9 5.6L19.5 9.5l-5.6 1.9L12 17l-1.9-5.6L4.5 9.5l5.6-1.9z" fill="currentColor" stroke="none"/>',
    heart: '<path d="M12 20.5s-7.6-4.6-9.4-9.4C1.4 7.9 3.5 4.5 7 4.5c2 0 3.4 1 5 3 1.6-2 3-3 5-3 3.5 0 5.6 3.4 4.4 6.6-1.8 4.8-9.4 9.4-9.4 9.4z"/>',
    phone: '<path d="M5 3h3l2 5-2.5 1.5a11 11 0 005 5L14 12l5 2v3a2 2 0 01-2 2A15 15 0 013 5a2 2 0 012-2"/>',
    chat: '<path d="M4 5h16v11H8l-4 4z"/>',
    send: '<path d="M21 3L3 10.5l7 2.5 2.5 7z"/><path d="M10 13l11-10"/>',
    check: '<path d="M5 12.5l4.5 4.5L19 7"/>',
    x: '<path d="M6 6l12 12M18 6L6 18"/>',
    search: '<circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/>',
    pin: '<path d="M12 21s-7-6.2-7-11.5a7 7 0 0114 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
    share: '<circle cx="18" cy="5" r="2.5"/><circle cx="6" cy="12" r="2.5"/><circle cx="18" cy="19" r="2.5"/><path d="M8.2 10.8l7.6-4.4M8.2 13.2l7.6 4.4"/>',
    copy: '<rect x="8" y="8" width="12" height="12" rx="2"/><path d="M16 8V5a1 1 0 00-1-1H5a1 1 0 00-1 1v10a1 1 0 001 1h3"/>',
    list: '<path d="M8 6h13M8 12h13M8 18h13M3 6h.01M3 12h.01M3 18h.01"/>',
    map: '<path d="M9 4L3 6v14l6-2 6 2 6-2V4l-6 2z"/><path d="M9 4v14M15 6v14"/>',
    split: '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M12 4v16"/>',
    bell: '<path d="M6 16V11a6 6 0 0112 0v5l2 2H4z"/><path d="M10 20a2 2 0 004 0"/>',
    arrow: '<path d="M19 12H5M11 6l-6 6 6 6"/>',
    layers: '<path d="M12 3l9 5-9 5-9-5 9-5z"/><path d="M3 13l9 5 9-5"/>',
    plus: '<path d="M12 5v14M5 12h14"/>',
    minus: '<path d="M5 12h14"/>',
    target: '<circle cx="12" cy="12" r="7"/><circle cx="12" cy="12" r="2"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3"/>',
    down: '<path d="M12 5v14M6 13l6 6 6-6"/>',
    tg: '<path d="M21 4L3 11l6 2 2 6 3-4 5 4z"/>',
    alert: '<path d="M12 3l9.5 17h-19z"/><path d="M12 10v4M12 17h.01"/>',
    lock: '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 018 0v3"/>',
    user: '<circle cx="12" cy="8" r="4"/><path d="M4 21c1.5-4 4.5-6 8-6s6.5 2 8 6"/>',
    logout: '<path d="M15 4h3a2 2 0 012 2v12a2 2 0 01-2 2h-3M10 17l-5-5 5-5M5 12h11"/>',
    info: '<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 8h.01"/>',
    upload: '<path d="M12 16V4M6 10l6-6 6 6M4 20h16"/>',
    expand: '<path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/>',
    shrink: '<path d="M9 4v5H4M15 4v5h5M9 20v-5H4M15 20v-5h5"/>',
  };
  const icon = (n, extra = "") => `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" ${extra}>${I[n] || ""}</svg>`;

  /* ---------- تصویرسازی برداری برای آگهی بدون عکس ---------- */
  const PAL = {
    sea: ["#cfe4ea", "#f4efe4", "#3d8aa8", "#e9d6a6"], forest: ["#d8e4d4", "#f2efe4", "#2c6a55", "#1d4a3c"],
    mountain: ["#dde2e6", "#f3efe6", "#7d8c94", "#4e5d66"], field: ["#efe6c9", "#f7f2e4", "#9cb65a", "#5c7a2e"],
    city: ["#ecdfd6", "#f6f0e6", "#b9a99a", "#7d6b5d"], road: ["#dfe6ea", "#f4f0e8", "#8a969c", "#3f4a50"],
  };
  function scene(l, v = 0) {
    const [s1, s2, g1, g2] = PAL[l.scene] || PAL.city;
    const id = "s" + String(l.id).replace(/\W/g, "") + v;
    const sx = 60 + ((String(l.id).length * 37 + v * 90) % 260);
    let ground = "", obj = "";
    if (l.scene === "sea") ground = `<path d="M0 150 Q100 142 200 150 T400 148 V240 H0Z" fill="${g1}"/><path d="M0 168 Q50 163 100 168 T200 168 T300 168 T400 168" stroke="#fff" stroke-opacity=".55" fill="none"/><path d="M0 198 Q200 186 400 198 V240 H0Z" fill="${g2}"/>`;
    else if (l.scene === "forest") ground = `<path d="M0 135 L40 88 L70 122 L110 66 L150 128 L200 78 L240 122 L290 72 L330 126 L370 88 L400 116 V240 H0Z" fill="${g2}" opacity=".5"/><path d="M0 178 Q200 156 400 178 V240 H0Z" fill="${g1}"/>`;
    else if (l.scene === "mountain") ground = `<path d="M0 160 L90 64 L150 120 L230 44 L320 132 L400 84 V240 H0Z" fill="${g1}"/><path d="M230 44 l18 22 l-12 -3 l-8 10 l-10 -8 l-6 3z" fill="#fff"/><path d="M0 186 Q200 172 400 186 V240 H0Z" fill="#a9c79a"/>`;
    else if (l.scene === "field") ground = `<path d="M0 150 Q200 132 400 150 V240 H0Z" fill="${g1}"/>${[0, 1, 2, 3, 4, 5, 6].map((i) => `<path d="M${i * 66} 240 L${190 + i * 4} 152" stroke="${g2}" stroke-opacity=".25"/>`).join("")}`;
    else if (l.scene === "road") ground = `<path d="M0 150 L120 120 L250 138 L400 112 V240 H0Z" fill="${g1}" opacity=".45"/><rect y="176" width="400" height="64" fill="${g2}"/><path d="M0 208 H400" stroke="#f4f0e8" stroke-width="3" stroke-dasharray="22 18"/>`;
    else ground = `<g fill="${g1}" opacity=".55"><rect x="20" y="92" width="40" height="110"/><rect x="70" y="62" width="50" height="140"/><rect x="300" y="82" width="45" height="120"/><rect x="350" y="108" width="40" height="94"/></g><rect y="196" width="400" height="44" fill="${g2}" opacity=".35"/>`;
    const roof = v % 2 ? "#c24a20" : "#1d4a3c";
    const k = l.kind;
    if (l.vertical === "car") {
      const body = ["#f4f0e8", "#13201c", "#9aa3a8", "#c24a20", "#2a6d8c"][(String(l.id).length + v) % 5];
      obj = `<g transform="translate(110 118)"><path d="M10 58 L28 30 Q34 20 48 20 H128 Q142 20 150 30 L170 56 Q182 58 182 70 V80 H0 V70 Q0 60 10 58Z" fill="${body}" stroke="#13201c" stroke-opacity=".25"/><path d="M40 30 H86 V54 H24Z M94 30 H132 L150 54 H94Z" fill="#cfe4ea" opacity=".9"/><circle cx="40" cy="82" r="16" fill="#13201c"/><circle cx="40" cy="82" r="6" fill="#9aa3a8"/><circle cx="146" cy="82" r="16" fill="#13201c"/><circle cx="146" cy="82" r="6" fill="#9aa3a8"/></g>`;
    } else if (k === "villa") obj = `<g transform="translate(128 90)"><rect y="50" width="144" height="72" rx="3" fill="#fffdf9"/><path d="M-10 54 L72 6 L154 54Z" fill="${roof}"/><rect x="20" y="72" width="26" height="22" rx="2" fill="#a9cfdc"/><rect x="98" y="72" width="26" height="22" rx="2" fill="#a9cfdc"/><rect x="60" y="80" width="24" height="42" rx="2" fill="#7a4a2a"/>${(l.amenities || []).includes("pool") ? '<rect x="152" y="104" width="62" height="16" rx="8" fill="#5fb2cf" stroke="#fff" stroke-width="2"/>' : ""}</g>`;
    else if (k === "apartment" || k === "office") obj = `<g transform="translate(150 40)"><rect width="100" height="162" rx="4" fill="#fffdf9"/>${Array.from({ length: 6 }, (_, r) => [0, 1, 2].map((c) => `<rect x="${12 + c * 28}" y="${12 + r * 24}" width="20" height="14" rx="2" fill="${(r + c + v) % 3 ? "#a9cfdc" : "#f2c48d"}"/>`).join("")).join("")}</g>`;
    else if (k === "suite") obj = `<g transform="translate(150 112)"><rect width="100" height="80" rx="4" fill="#fffdf9"/><rect y="-8" width="100" height="10" rx="3" fill="${roof}"/><rect x="14" y="20" width="30" height="24" rx="2" fill="#a9cfdc"/><rect x="58" y="30" width="26" height="50" rx="2" fill="#7a4a2a"/></g>`;
    else if (k === "shop") obj = `<g transform="translate(130 92)"><rect width="140" height="100" rx="3" fill="#fffdf9"/>${[0, 1, 2, 3, 4, 5, 6].map((i) => `<path d="M${i * 20} 0 h20 l-3 16 h-14z" fill="${i % 2 ? "#fffdf9" : roof}"/>`).join("")}<rect x="14" y="40" width="70" height="60" fill="#cfe4ea"/><rect x="94" y="48" width="32" height="52" fill="#45524c"/></g>`;
    else if (k === "garden") obj = Array.from({ length: 9 }, (_, i) => `<g transform="translate(${40 + i * 40} ${166 + (i % 2) * 18})"><rect x="-3" width="6" height="22" fill="#7a4a2a"/><circle r="18" cy="-6" fill="${g2}"/><circle r="4" cx="6" cy="-10" fill="#e0531f"/></g>`).join("");
    else if (k === "land") obj = `<g stroke="#7a4a2a" stroke-width="3">${Array.from({ length: 11 }, (_, i) => `<line x1="${30 + i * 34}" y1="172" x2="${30 + i * 34}" y2="202"/>`).join("")}<line x1="30" y1="180" x2="370" y2="180"/><line x1="30" y1="194" x2="370" y2="194"/></g>`;
    return `<svg viewBox="0 0 400 240" preserveAspectRatio="xMidYMid slice" role="img" aria-label="${esc(l.title)}"><defs><linearGradient id="${id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${s1}"/><stop offset="1" stop-color="${s2}"/></linearGradient></defs><rect width="400" height="240" fill="url(#${id})"/><circle cx="${sx}" cy="50" r="20" fill="#f6d27a" opacity=".85"/>${ground}${obj}</svg>`;
  }
  // در حالت سرور، عکس از طریق همان سرور (با کش) بارگذاری می‌شود تا محدودیت نمایش در سایت دیگر مشکلی نسازد
  const imgSrc = (u) => (/^https:\/\/[^/]*(divarcdn\.com|divar\.ir|sheypoor\.com|sheypoor\.ir)\//i.test(u) ? "/img?u=" + encodeURIComponent(u) : u);
  // w: عرض نسخهٔ کوچک (کارت‌ها و کاشی‌های کنار گالری)؛ بدون w همان عکس کامل (نمای بزرگ)
  function media(l, i = 0, cls = "", w = 0) {
    const imgs = l.images && l.images.length ? l.images : l.image ? [l.image] : [];
    const src = (u) => { const x = imgSrc(u); return w && x.indexOf("/img?u=") === 0 ? x + "&w=" + w : x; };
    if (imgs[i]) return `<img src="${esc(src(imgs[i]))}" alt="${esc(l.title)}" loading="lazy" referrerpolicy="no-referrer" class="${cls} img-blur-load" onload="this.classList.add('is-loaded')" onerror="this.replaceWith(Object.assign(document.createElement('div'),{innerHTML:UI.scene(${esc(JSON.stringify({ id: l.id, title: l.title, scene: l.scene || (l.vertical === "car" ? "road" : "city"), kind: l.kind, vertical: l.vertical, amenities: l.amenities }))},${i})}).firstChild)">`;
    return scene({ ...l, scene: l.scene || (l.vertical === "car" ? "road" : "city") }, i);
  }

  /* ---------- قیمت ---------- */
  function priceHTML(l, big = false) {
    const m = (v) => money(v);
    // غیرمشترک: فقط بازهٔ قیمت (قیمت دقیق، آگهی را در منبع پیدا می‌کند)
    if (l.pp_lo || l.deposit_lo) return `<b>🔒 حدود ${m(l.pp_lo || l.deposit_lo)} تا ${m(l.pp_hi || l.deposit_hi)}</b><small>قیمت دقیق ویژهٔ اعضا</small>`;
    if (l.deal === "rent") {
      if (!l.deposit && !l.rent) return `<b>توافقی</b>`;
      return `<b>${m(l.deposit) || "بدون ودیعه"}</b><small>ودیعه</small>${l.rent ? `<span class="sep">|</span><b>${m(l.rent)}</b><small>ماهانه</small>` : ""}`;
    }
    if (!l.price) return `<b>توافقی</b>`;
    return `<b>${m(l.price)}</b><small>${l.deal === "daily" ? "تومان / شب" : "تومان"}</small>`;
  }
  function pinLabel(p) {
    if (p.pp_lo || p.deposit_lo) return "حدود " + money(p.pp_lo || p.deposit_lo);
    if (p.deal === "rent") return p.deposit ? "ودیعه " + money(p.deposit) : p.rent ? money(p.rent) + "/ماه" : "توافقی";
    if (!p.price) return "توافقی";
    return money(p.price) + (p.deal === "daily" ? "/شب" : "");
  }
  const pct = (d) => fa(Math.abs(Math.round(d * 100))) + "٪";
  // مقیاس پنج‌سطحی: قیمت غیرمنطقی، بالاتر از ارزش واقعی، قیمت متعادل، فرصت مناسب، فرصت طلایی (+ مشکوک و در انتظار داده)
  const LABELS = { gold: "فرصت طلایی", good: "فرصت مناسب", fair: "قیمت متعادل", high: "بالاتر از ارزش واقعی", over: "قیمت غیرمنطقی", sus: "قیمت مشکوک", pending: "در انتظار داده" };
  const CONF = { high: "اطمینان بالا", medium: "اطمینان متوسط", low: "اطمینان کم" };
  const labelPill = (v) => (v && v.label ? `<span class="lab lab--${v.label}">${LABELS[v.label] || ""}</span>` : "");
  // برای غیرمشترکان درصد دقیق نمی‌آید، فقط بازهٔ ۵ درصدی (مثلاً «۲۵ تا ۳۰٪»)
  const gapPct = (v) => (v.approx ? (Math.abs(v.delta) < 0.05 ? "کمتر از ۵٪" : `${fa(Math.round(Math.abs(v.delta) * 100))} تا ${fa(Math.round(Math.abs(v.delta) * 100) + 5)}٪`) : pct(v.delta));
  const gapText = (v) => (!v ? "" : v.approx && Math.abs(v.delta) < 0.05 ? "نزدیک برآورد بازار" : v.delta < -0.005 ? `${gapPct(v)} فاصله با برآورد بازار` : v.delta > 0.005 ? `${gapPct(v)} بالاتر از برآورد بازار` : "هم‌سطح برآورد بازار");
  // سازگاری با فراخوانی‌های قبلی: برچسب + فاصله
  const dealPill = (v) => (v ? `${labelPill(v)} <span class="gap gap--${v.delta < 0 ? "below" : "above"}">${gapText(v)}</span>` : "");
  const confLine = (v) => (v && v.confidence ? `${CONF[v.confidence]}${v.n ? "، " + fa(v.n) + " مقایسه در محله" : ""}` : "");
  const scoreBadge = (l) => (l.score != null ? `<span class="score score--${scoreCls(l)}" title="امتیاز ۰ تا ۱۰۰ رتبهٔ آگهی در محلهٔ خودش است؛ ۱۰۰ یعنی بهترین فرصت همین محله، نه اطمینان کامل"><b>${fa(Math.round(l.score))}</b><i>امتیاز</i></span>` : "");
  const cards = {};   // آگهی‌های کارت‌شده برای دکمهٔ اشتراک/پوستر
  const seen = { has: (id) => store.get("seen", []).includes(id), add: (id) => { const s = store.get("seen", []); if (!s.includes(id)) { s.unshift(id); store.set("seen", s.slice(0, 400)); } } };
  /* نوار طیف قیمت کارشناسی در سراسر سایت:
     کف و سقف قیمت منصفانهٔ همین ملک، خط میانه (قیمت تعادلی)، و نقطهٔ چشمک‌زن همین آگهی؛
     رنگ نوار از سبز (نزدیک کف) به قرمز (نزدیک سقف) و رنگ نقطه بر پایهٔ حکم: طلایی، سبز، قهوه‌ای یا قرمز */
  const DOT = { gold: "#f5c542", good: "#22c55e", fair: "#9aa3a0", high: "#ef4444", over: "#dc2626", sus: "#a78bfa" };
  /* کلاس رنگ دایرهٔ امتیاز از خودِ حکم می‌آید (طلایی/سبز/…)، نه فقط از عدد امتیاز؛
     اگر حکم نداشت، مثل قبل از عدد حدس می‌خورد */
  const scoreCls = (l) => {
    const lb = l.verdict && l.verdict.label;
    return lb && ["gold", "good", "fair", "high", "over"].indexOf(lb) >= 0 ? lb : l.score >= 85 ? "hi" : l.score >= 65 ? "mid" : "lo";
  };
  function priceBar(me, exp, opts = {}) {
    if (!me || !exp) return "";
    const hasRange = opts.lo > 0 && opts.hi > opts.lo;
    const floor = hasRange ? opts.lo : null, ceil = hasRange ? opts.hi : null;
    const lo = Math.min(me, floor || exp * 0.8) * 0.92, hi = Math.max(me, ceil || exp * 1.2) * 1.08;
    const X = (v) => Math.min(97, Math.max(3, ((v - lo) / (hi - lo)) * 100));
    const diff = (me - exp) / exp, diffPct = Math.round(Math.abs(diff) * 100);
    const label = opts.label || (diff <= -0.15 ? "good" : diff <= 0.04 && diff >= -0.04 ? "fair" : diff > 0 ? "high" : "good");
    const TAG = { gold: "فرصت طلایی", good: "فرصت مناسب", fair: "نزدیک قیمت تعادلی", high: "بالاتر از ارزش واقعی", over: "قیمت غیرمنطقی", sus: "قیمت مشکوک" };
    const dot = DOT[label] || (diff < 0 ? DOT.good : DOT.high);
    const xF = floor ? X(floor) : X(exp * 0.9), xM = X(exp), xC = ceil ? X(ceil) : X(exp * 1.1);
    // جهت راست‌به‌چپ: ته طیف (تخفیف عمیق) زون طلایی، بعد سبز (فرصت مناسب)، خاکستری در تعادل،
    // به سمت سقف قرمز و لبهٔ چپ (گران‌ترین) قرمز تیره
    const grad = `linear-gradient(to left, #d4a017 0%, #d4a017 6%, #10b981 18%, #10b981 ${xF}%, #9aa3a0 ${xM}%, #ef4444 ${xC}%, #991b1b 100%)`;
    const H = opts.mini ? 8 : 12, D = opts.mini ? 10 : 16;
    // برچسب نزدیک لبه به داخل نوار تکیه می‌کند تا بریده نشود
    const capPos = (x) => (x > 78 ? "right:auto;left:-4px;transform:none" : x < 22 ? "right:-4px;transform:none" : "");
    /* اگر کف و سقف نزدیک هم‌اند، برچسب‌ها از خط خودشان به بیرون (چپ/راست) باز می‌شوند تا هرگز به هم نچسبند */
    const crowd = hasRange && (xC - xF) < 26;
    const dropPos = (x, side) => crowd
      ? (side === "r" ? `right:${x}%;left:auto;transform:translateX(100%)` : `right:${x}%;left:auto;transform:translateX(-100%)`)
      : capPos(x);
    return `<div class="pbar${opts.mini ? " pbar--mini" : ""}" role="img" aria-label="این آگهی متری ${money(me)}، قیمت تعادلی متری ${money(exp)}${hasRange ? `، کف ${money(floor)} و سقف ${money(ceil)}` : ""}" style="display:grid;gap:6px;margin:${opts.mini ? "6px 0" : "10px 0 4px"};">
      ${opts.mini ? "" : `<div style="display:flex;justify-content:space-between;align-items:center;font-size:12px;">
        <span style="font-weight:700;color:var(--ink);">طیف ارزش برآوردی همین ملک</span>
        <span style="font-size:11px;padding:2px 8px;border-radius:6px;font-weight:700;color:#111;background:${dot};">${TAG[label] || ""}${diffPct ? ` · ${fa(diffPct)}٪ ${diff < 0 ? "زیر" : "بالای"} تعادل` : ""}</span>
      </div>`}
      <div class="pbar__track" style="position:relative;height:${H}px;border-radius:999px;background:${grad};border:1px solid var(--line);margin:${opts.mini ? "0" : hasRange ? "18px 0 46px" : "18px 0 20px"};">
        ${hasRange && !opts.mini ? `<b class="pbar__tick pbar__tick--drop" style="right:${xF}%" title="کف قیمت منصفانه"><span class="pbar__cap pbar__cap--drop" style="${dropPos(xF, "r")}"><b>کف قیمت</b><i>${money(Math.round(floor))}</i></span></b><b class="pbar__tick pbar__tick--drop" style="right:${xC}%" title="سقف قیمت منصفانه"><span class="pbar__cap pbar__cap--drop" style="${dropPos(xC, "l")}"><b>سقف قیمت</b><i>${money(Math.round(ceil))}</i></span></b>` : ""}
        <b class="pbar__exp" style="position:absolute;top:-6px;bottom:-6px;width:3px;background:#fff;box-shadow:0 0 4px rgba(0,0,0,.6);border-radius:2px;right:${xM}%;transform:translateX(50%);" title="میانه / قیمت تعادلی: ${money(exp)}">${opts.mini ? "" : `<span class="pbar__cap pbar__cap--top" style="${capPos(xM)}">میانه ${money(Math.round(exp))}</span>`}</b>
        <b class="pbar__me${opts.mini ? "" : " is-blink"}" style="--dot:${dot};position:absolute;top:50%;width:${D}px;height:${D}px;border-radius:50%;background:${dot};border:2px solid #fff;transform:translate(50%, -50%);right:${X(me)}%;z-index:2;" title="این آگهی: ${money(me)}">${opts.mini ? "" : `<span class="pbar__cap pbar__cap--bot" style="color:${dot};${capPos(X(me))}">این ملک ${money(Math.round(me))}</span>`}</b>
      </div>
      ${opts.mini ? "" : hasRange ? `<div class="pbar__labs" style="display:flex;justify-content:space-between;font-size:11px;color:var(--ink-2);white-space:nowrap;">
        <span><i style="color:#d4a017">●</i> ارزان‌تر — سمت فرصت</span><span>گران‌تر <i style="color:#ef4444">●</i></span>
      </div>` : `<div class="pbar__labs" style="display:flex;justify-content:space-between;font-size:11px;color:var(--ink-2);white-space:nowrap;">
        <span><i style="color:#10b981">●</i> ارزان‌تر</span><span>${FW("کف و سقف دقیق برای مشترکان")}</span><span><i style="color:#ef4444">●</i> گران‌تر</span>
      </div>`}
    </div>`;
  }
  function typePill(l) {
    return `<span class="pill pill--${l.deal}">${dealName(l.deal)}</span>`;
  }
  function specs(l) {
    return [kindName(l.kind), l.area && fa(l.area) + " متر", l.rooms != null && (l.rooms ? fa(l.rooms) + " خواب" : "بدون اتاق"), l.year && "ساخت " + faY(l.year)].filter(Boolean);
  }

  /* ---------- کارت ---------- */
  function card(l, opts = {}) {
    const favs = App.favs, c = cityOf(l.city_key), v = l.verdict;
    const loc = [c ? c.name : l.city_name, l.district].filter(Boolean).join("، ");
    const sig = l.signals || {};
    const ppmLine = l.deal === "sale" && l.ppm ? `متری ${money(l.ppm)}` : "";
    const profit = (v && v.estimated_profit) || l.estimated_profit;
    const profitText = profit && profit >= 1e7
      ? `<div class="card__profit"><span>${icon("spark")} تخمین سود خرید:</span> <b>${money(profit)} تومان</b></div>`
      : "";
    const isMulti = /انواع فایل|چند مورد|چندواحد|چند واحد|مواردی دیگر|فایل فروش در|فایل های مشابه|واحد های مختلف|شروع قیمت از/.test(((l.title || "") + " " + (l.description || "")).toLowerCase());
    const multiPill = isMulti ? `<span class="pill pill--multi" title="آگهی شامل چند واحد یا فایل مختلف است">${icon("layers")} چندموردی</span>` : "";
    const verdictRow = l.label === "sus"
      ? `<p class="card__verdict"><span class="lab lab--sus">قیمت مشکوک</span> <span class="small">${esc(l.sus_reason || "")}</span></p>`
      : v ? `<p class="card__verdict">${dealPill(v)}</p><p class="card__conf">${confLine(v)}${v.wide ? "، قیمت‌های این محله پراکنده‌اند" : ""}</p>`
      : `<p class="card__verdict"><span class="lab lab--pending">در انتظار داده</span></p>`;
    return `<article class="card${l.label === "gold" ? " card--gold" : ""}" data-id="${esc(l.id)}">
      <div class="card__media">${media(l, 0, "", 560)}
        ${scoreBadge(l)}
        <div class="card__badges">${typePill(l)}${l.presale ? '<span class="pill pill--presale">پیش‌فروش</span>' : ""}${multiPill}${l.price_drop ? `<span class="pill pill--drop">${fa(Math.round(l.price_drop * 100))}٪ کاهش</span>` : ""}${l.featured ? '<span class="pill pill--feat">ویژه</span>' : ""}${l.source === "sample" ? '<span class="pill pill--glass">نمونه</span>' : ""}${seen.has(l.id) ? '<span class="pill pill--glass">دیده‌ای</span>' : ""}</div>
        <button class="card__fav ${favs.has(l.id) ? "is-on" : ""}" data-fav="${esc(l.id)}" aria-label="ذخیره">${icon("heart")}</button>
        <button class="card__share" data-cshare="${esc(l.id)}" aria-label="اشتراک‌گذاری یا پوستر">${(cards[l.id] = l, icon("share"))}</button>
      </div>
      <div class="card__body">
        ${verdictRow}
        ${profitText}
        <div class="card__price">${priceHTML(l)}${ppmLine ? `<small class="card__ppm">${ppmLine}</small>` : ""}</div>
        <h3 class="card__title"><a href="#/ad/${encodeURIComponent(l.id)}">${tt(l.title)}</a></h3>
        <p class="card__loc">${esc(loc)}${l.posted_at || l.first_seen ? "، درج " + ago(l.posted_at || l.first_seen) : l.time_text ? "، " + esc(l.time_text) : ""}</p>
        <div class="card__specs">${specs(l).map((s) => `<span>${esc(s)}</span>`).join("")}</div>
        ${sig.caution || sig.fake ? `<p class="card__warn">${icon("alert")} پیش از خرید: ${[sig.fake && "عکس‌ها مال این ملک نیست", sig.caution && fa(sig.caution) + " مورد برای استعلام"].filter(Boolean).join("، ")}</p>` : ""}
        <div class="card__actions">
          ${opts.compare !== false ? `<label class="card__cmp"><input type="checkbox" data-cmp="${esc(l.id)}" ${App.compare.includes(l.id) ? "checked" : ""}> مقایسه</label>` : ""}
          <button class="card__flag-btn" type="button" data-flag="${esc(l.id)}" onclick="event.stopPropagation();event.preventDefault();if(window.openReportDialog)window.openReportDialog(\'${esc(l.id)}\');return false;" title="گزارش آگهی فیک، فروش‌رفته یا اطلاعات نادرست">${icon("alert")} گزارش تخلف</button>
        </div>
      </div>
    </article>`;
  }
  /* کارت قفل: نتیجه‌های بعد از سهم رایگان */
  function lockCard(n) {
    if (FMFree()) return `<article class="card card--lock"><div class="lockbox">${icon("lock")}<h3>${fa(n)} نتیجهٔ دیگر برای اعضا</h3><p>عضویت فعلاً رایگان است؛ با شمارهٔ موبایل عضو شوید تا همهٔ نتیجه‌ها، قیمت دقیق و پیوند مستقیم آگهی اصلی باز شود.</p><a class="btn btn--hot" href="/account.html?register=1" data-free-join>عضویت رایگان</a></div></article>`;
    return `<article class="card card--lock"><div class="lockbox">${icon("lock")}<h3>${fa(n)} نتیجهٔ دیگر برای مشترکان</h3><p>${fa(DataLayer.config.free_results || 10)} نتیجهٔ اول هر جست‌وجو رایگان است. با اشتراک، همهٔ نتیجه‌ها، آگهی‌های مشکوک همراه با دلیل و پیوند مستقیم آگهی اصلی باز می‌شود.</p>${DataLayer.config.trial_days && !DataLayer.me ? `<a class="btn btn--hot" href="/account.html">ثبت‌نام و ${fa(DataLayer.config.trial_days)} روز رایگان</a>` : `<a class="btn btn--hot" href="/account.html">دیدن اشتراک‌ها</a>`}</div></article>`;
  }

  /* ---------- نمودار تاریخچه قیمت ---------- */
  /* تاریخچهٔ قیمت آگهی: جملهٔ خلاصهٔ روشن، نمودار پله‌ای با مبلغ هر دوره، کاهش سبز ▼ و افزایش نارنجی ▲؛
     تغییرهای بیش از ۶۰٪ (معمولاً اشتباه یا اصلاح رقم در آگهی) خاکستری و جدا علامت می‌خورند، نه به‌عنوان تغییر بازار */
  function spark(hist, deal) {
    const rent = deal === "rent";
    const val = (h) => (rent ? (h.deposit || h.rent ? (h.deposit || 0) + (h.rent || 0) / 0.03 : 0) : h.price || 0);
    const pts = hist.map((h) => ({ at: h.at, v: val(h) })).filter((p) => p.v > 0);
    if (pts.length < 2) return "";
    const what = rent ? "رهن کامل (ودیعه + اجارهٔ ماهانه تبدیل‌شده)" : "قیمت کل آگهی";
    const day = (t) => new Date(t * 1000).toLocaleDateString("fa-IR", { month: "long", day: "numeric" });
    const fullDay = (t) => new Date(t * 1000).toLocaleDateString("fa-IR", { year: "numeric", month: "long", day: "numeric" });
    const chg = pts.map((p, i) => { if (!i) return null; const r = (p.v - pts[i - 1].v) / pts[i - 1].v; return { r, odd: r >= 1 || r <= -0.6 }; });
    const real = chg.filter((c) => c && c.r && !c.odd), odd = chg.filter((c) => c && c.odd).length;
    const downs = real.filter((c) => c.r < 0).length, ups = real.filter((c) => c.r > 0).length;
    const first = pts[0], last = pts[pts.length - 1];
    const pctTxt = (r) => fa(Math.abs(Math.round(r * 1000) / 10)) + "٪";

    const W = 600, H = 210, PX = 18, PT = 40, PB = 30;
    const now = Math.max(last.at, Math.floor(Date.now() / 1000));
    const vs = pts.map((p) => p.v), lo = Math.min(...vs), hi = Math.max(...vs), pad = (hi - lo) * 0.2 || hi * 0.05;
    const X = (t) => PX + ((t - first.at) / (now - first.at || 1)) * (W - 2 * PX);
    const Y = (v) => H - PB - ((v - (lo - pad)) / (hi + pad - (lo - pad) || 1)) * (H - PT - PB);
    let svg = "", lastLx = -1e9;
    pts.forEach((p, i) => {
      const xa = X(p.at), xb = X(i < pts.length - 1 ? pts[i + 1].at : now), y = Y(p.v);
      svg += `<line class="pc-seg" x1="${xa.toFixed(1)}" y1="${y.toFixed(1)}" x2="${xb.toFixed(1)}" y2="${y.toFixed(1)}"/>`;
      // مبلغ همین دوره، بالای خط (اگر جا هست)
      if (xb - xa > 70 || i === pts.length - 1) svg += `<text class="pc-v" direction="rtl" x="${Math.min(xa + 6, W - PX).toFixed(1)}" y="${(y - 8).toFixed(1)}" text-anchor="end">${money(p.v)}</text>`;
      if (i) {
        const c = chg[i], ya = Y(pts[i - 1].v), cls = c.odd ? "odd" : c.r < 0 ? "down" : "up";
        svg += `<line class="pc-${cls}" x1="${xa.toFixed(1)}" y1="${ya.toFixed(1)}" x2="${xa.toFixed(1)}" y2="${y.toFixed(1)}"/>`;
        const near = xa - lastLx < 84; lastLx = xa;
        const ty = near || c.odd ? Math.max(ya, y) + 22 : Math.min(ya, y) - 24;
        svg += `<text direction="rtl" class="pc-t pc-${cls}" x="${xa.toFixed(1)}" y="${ty.toFixed(1)}" text-anchor="middle">${c.odd ? "تغییر غیرعادی" : (c.r < 0 ? "▼ " : "▲ ") + pctTxt(c.r)}</text>`;
      }
      svg += `<circle class="${i ? "pc-" + (chg[i].odd ? "odd" : chg[i].r < 0 ? "down" : chg[i].r > 0 ? "up" : "") : ""}" cx="${xa.toFixed(1)}" cy="${y.toFixed(1)}" r="4.5"><title>${fullDay(p.at)}: ${money(p.v)}</title></circle>`;
    });
    const total = (last.v - first.v) / first.v;
    const summary = `قیمت این آگهی از ${day(first.at)} تا امروز ${fa(real.length + odd)} بار تغییر کرده` +
      (real.length ? `: ${downs ? fa(downs) + " بار کاهش" : ""}${downs && ups ? " و " : ""}${ups ? fa(ups) + " بار افزایش" : ""}` : "") +
      (odd ? `${real.length ? " و " : ": "}${fa(odd)} تغییر غیرعادی` : "") +
      `. ${what} اکنون <b>${money(last.v)}</b> است` + (!odd && total ? ` (${total < 0 ? "کاهش" : "افزایش"} ${pctTxt(total)} نسبت به اولین ثبت)` : "") + ".";
    return `<p class="pc-sum">${summary}</p>
      <div class="pc-what">نمودار: ${what} در طول زمان؛ هر پله یعنی فروشنده قیمت را عوض کرده است.</div>
      <svg class="spark pchart" viewBox="0 0 ${W} ${H}" style="direction:ltr" role="img" aria-label="نمودار تغییر قیمت">
        <line class="pc-axis" x1="${PX}" y1="${H - PB + 8}" x2="${W - PX}" y2="${H - PB + 8}"/>
        <text class="pc-d" direction="rtl" x="${PX}" y="${H - 6}" text-anchor="end">اولین ثبت: ${day(first.at)}</text><text class="pc-d" direction="rtl" x="${W - PX}" y="${H - 6}" text-anchor="start">امروز</text>${svg}</svg>
      ${odd ? `<p class="pc-odd">«تغییر غیرعادی» یعنی رقم آگهی بیش از ۶۰٪ عوض شده؛ این معمولاً اشتباه تایپی یا اصلاح رقم در خود آگهی است، نه تغییر واقعی قیمت بازار، و در جمع‌بندی بالا حساب نشده است.</p>` : ""}
      <ol class="spark-steps">${pts.map((p, i) => { const c = chg[i];
        return `<li><time>${fullDay(p.at)}</time><b>${money(p.v)}</b>${i ? `<em class="${c.odd ? "is-odd" : c.r < 0 ? "is-down" : c.r > 0 ? "is-up" : ""}">${c.odd ? "تغییر غیرعادی" : c.r ? `${c.r < 0 ? "▼ کاهش" : "▲ افزایش"} ${pctTxt(c.r)}` : "بدون تغییر"}</em>` : "<em>اولین ثبت</em>"}</li>`; }).reverse().join("")}</ol>`;
  }

  /* ---------- نقشه ---------- */
  // کاشی‌های نقشه از سرور خود سایت (کش دائمی؛ در قطع اینترنت بین‌الملل هم ناحیه‌های دیده‌شده باز می‌شوند)
  // کاشی نیامده یک بار دیگر (با کمی تأخیر) خواسته می‌شود؛ سرور منبع بعدی را امتحان می‌کند
  const tileRetry = (layer) => layer.on("tileerror", (e) => { const t = e.tile; if (t.dataset.r) return; t.dataset.r = "1"; setTimeout(() => { t.src = t.src.split("?")[0] + "?r=" + Date.now(); }, 1500); });
  const tileUrl = (style) => `/tiles/${style}/{z}/{x}/{y}.png`;
  // کتابخانهٔ نقشه با نخستین نیاز بار می‌شود (یک بار؛ اگر نرسید، نوبت بعد دوباره تلاش می‌شود)
  let leafletJob = null;
  function leaflet() {
    if (window.L) return Promise.resolve();
    return leafletJob = leafletJob || new Promise((ok, no) => {
      const css = document.querySelector('link[rel="lazy-map"]'); if (css) css.rel = "stylesheet";
      const s = document.createElement("script"); s.src = document.querySelector('script[type="text/lazy-map"]').src;
      s.onload = ok; s.onerror = () => { s.remove(); leafletJob = null; no(new Error("نقشه بار نشد")); };
      document.head.appendChild(s);
    });
  }
  // وقتی el نزدیک دید کاربر رسید: کتابخانه بار و نقشه ساخته می‌شود
  function whenMap(el, opts, cb) {
    const start = () => leaflet().then(() => { if (el.isConnected) cb(makeMap(el, opts)); }, () => {
      if (!el.isConnected) return;
      el.innerHTML = '<p class="muted" style="padding:40px;text-align:center">نقشه بار نشد.<br><button type="button" class="btn btn--line btn--sm" style="margin-top:12px">دوباره</button></p>';
      el.querySelector("button").addEventListener("click", () => { el.innerHTML = ""; start(); });
    });
    if (!("IntersectionObserver" in window)) return start();
    const io = new IntersectionObserver((es) => { if (es.some((e) => e.isIntersecting)) { io.disconnect(); start(); } }, { rootMargin: "300px" });
    io.observe(el);
  }
  function makeMap(el, opts = {}) {
    // چرخ موس و کشیدن تک‌انگشتی صفحه را پیمایش می‌کنند، نه نقشه را؛ بزرگ‌نمایی با Ctrl + چرخ، دکمه‌های + و − یا دو انگشت
    const touch = window.matchMedia && matchMedia("(pointer: coarse)").matches;
    const isDragging = opts.dragging !== undefined ? opts.dragging : !touch;
    const isWheel = opts.scrollWheelZoom !== undefined ? opts.scrollWheelZoom : false;
    const map = L.map(el, { zoomControl: opts.zoomControl !== undefined ? opts.zoomControl : true, scrollWheelZoom: isWheel, dragging: isDragging, keyboard: true, keyboardPanDelta: 80, tap: false, attributionControl: true }).setView(opts.center || [36.9, 52.2], opts.zoom || 7);
    let hintT = null;
    const hint = (txt) => {
      let h = el.querySelector(".map-hint");
      if (!h) { h = document.createElement("div"); h.className = "map-hint"; el.appendChild(h); }
      h.textContent = txt; h.classList.add("is-on");
      clearTimeout(hintT); hintT = setTimeout(() => h.classList.remove("is-on"), 1400);
    };
    if (opts.wheel !== false) {
      el.addEventListener("wheel", (e) => {
        if (e.ctrlKey || e.metaKey) { e.preventDefault(); map.setZoom(map.getZoom() + (e.deltaY < 0 ? 1 : -1)); }
        else hint("برای بزرگ‌نمایی نقشه Ctrl را نگه دارید و چرخ موس را بچرخانید");
      }, { passive: false });
    }
    if (touch) {
      el.addEventListener("touchstart", (e) => {
        if (e.touches.length > 1) map.dragging.enable();
        else hint("برای جابه‌جایی نقشه از دو انگشت استفاده کنید");
      }, { passive: true });
      el.addEventListener("touchend", (e) => { if (!e.touches.length) map.dragging.disable(); }, { passive: true });
    }
    let errs = 0;
    L.tileLayer(tileUrl("osm"), { maxZoom: 19, attribution: "© OpenStreetMap" })
      .on("tileerror", () => { if (++errs === 4) el.classList.add("no-tiles"); }).addTo(map);
    return map;
  }

  /* ---------- کادر انتخاب جست‌وجوپذیر با تفکیک گروه (استان ← شهر) ---------- */
  const fold = (t) => String(t || "").replace(/[آأإٱ]/g, "ا").replace(/[ىيئ]/g, "ی").replace(/ك/g, "ک").replace(/[ةۀ]/g, "ه").replace(/ؤ/g, "و")
    .replace(/[\u200c\u200f\u064b-\u065f\u0640\s]/g, "").replace(/[۰-۹]/g, (d) => "۰۱۲۳۴۵۶۷۸۹".indexOf(d)).toLowerCase();
  function combo(host, o) {
    // o: { items:[{id,label,group,hint}], groups:[{id,name}], value, placeholder, allLabel, groupPick, onChange({id, group}) }
    const groups = o.groups || [];
    const gname = (g) => (groups.find((x) => x.id === g) || {}).name || "";
    let gsel = "", hi = 0, rows = [];
    const cur = () => o.items.find((x) => x.id === o.value);
    host.innerHTML = `<div class="cb"><input class="input cb__in" role="combobox" aria-expanded="false" autocomplete="off" placeholder="${esc(o.placeholder || "جست‌وجو یا انتخاب")}"><span class="cb__arrow" aria-hidden="true">▾</span>
      <div class="cb__panel" hidden>${groups.length ? `<div class="cb__groups"><button type="button" class="chip is-on" data-g="">همه</button>${groups.map((g) => `<button type="button" class="chip" data-g="${esc(g.id)}">${esc(g.name)}</button>`).join("")}</div>` : ""}<ul class="cb__list" role="listbox"></ul></div></div>`;
    const root = host.firstElementChild, inp = root.querySelector(".cb__in"), panel = root.querySelector(".cb__panel"), list = root.querySelector(".cb__list");
    const label = () => { const c = cur(); return c ? c.label + (o.showGroup && c.group ? "، " + gname(c.group) : "") : o.value === "" && o.allLabel ? "" : ""; };
    inp.value = label();
    if (!cur() && o.groupValue) inp.value = (o.groupLabel || "") + gname(o.groupValue);
    function draw() {
      const q = fold(inp.value === label() ? "" : inp.value);
      let items = o.items.filter((x) => !gsel || x.group === gsel);
      rows = [];
      if (q) {
        items = items.map((x) => { const f = fold(x.label); const r = f.startsWith(q) ? 0 : x.label.split(/[\s\u200c]+/).some((w) => fold(w).startsWith(q)) ? 1 : f.includes(q) ? 2 : 9; return [r, x]; })
          .filter(([r]) => r < 9).sort((a, b) => a[0] - b[0] || a[1].label.localeCompare(b[1].label, "fa")).map(([, x]) => x);
        rows = items.map((x) => ({ type: "item", x }));
        // نام دلخواه (مثلاً محله‌ای که در فهرست نیست): جست‌وجو در متن آگهی‌های همین شهر
        const raw = inp.value.trim();
        if (o.freeText && raw.length >= 2 && !items.some((x) => fold(x.label) === q)) rows.push({ type: "free", q: raw });
      } else {
        if (o.allLabel && !gsel) rows.push({ type: "item", x: { id: "", label: o.allLabel } });
        const order = groups.length ? (gsel ? [gsel] : groups.map((g) => g.id)) : [null];
        order.forEach((g) => {
          const its = items.filter((x) => g === null || x.group === g);
          if (!its.length) return;
          if (g !== null && !gsel) rows.push({ type: "head", g });
          if (g !== null && o.groupPick) rows.push({ type: "group", g });
          its.forEach((x) => rows.push({ type: "item", x }));
        });
      }
      const pick = rows.filter((r) => r.type !== "head");
      hi = Math.min(hi, Math.max(0, pick.length - 1));
      let k = -1;
      list.innerHTML = rows.length ? rows.map((r) => {
        if (r.type === "head") return `<li class="cb__head">${esc(gname(r.g))}</li>`;
        k++;
        const on = k === hi ? " is-hi" : "";
        if (r.type === "group") return `<li class="cb__opt cb__opt--group${on}" data-k="${k}" role="option">کل استان ${esc(gname(r.g))}</li>`;
        if (r.type === "free") return `<li class="cb__opt cb__opt--free${on}" data-k="${k}" role="option">${esc(o.freeText(r.q))}</li>`;
        return `<li class="cb__opt${on}${r.x.id === o.value ? " is-sel" : ""}" data-k="${k}" role="option">${esc(r.x.label)}${q && r.x.group ? `<small>${esc(gname(r.x.group))}</small>` : r.x.hint ? `<small>${esc(r.x.hint)}</small>` : ""}</li>`;
      }).join("") : `<li class="cb__empty">موردی پیدا نشد</li>`;
      list._pick = pick;
      list.querySelector(".is-hi")?.scrollIntoView({ block: "nearest" });
    }
    const open = () => { panel.hidden = false; inp.setAttribute("aria-expanded", "true"); hi = 0; draw(); };
    const close = () => { panel.hidden = true; inp.setAttribute("aria-expanded", "false"); inp.value = label() || (o.groupValue && !cur() ? (o.groupLabel || "") + gname(o.groupValue) : "") || (o.value == null && o.freeValue) || ""; };
    const choose = (r) => {
      if (!r) return;
      if (r.type === "group") { o.value = null; o.groupValue = r.g; close(); o.onChange && o.onChange({ id: "", group: r.g }); return; }
      if (r.type === "free") { o.value = null; o.freeValue = r.q; panel.hidden = true; inp.setAttribute("aria-expanded", "false"); inp.value = r.q; o.onChange && o.onChange({ id: "", free: r.q }); return; }
      o.value = r.x.id; o.groupValue = r.x.group || ""; close(); o.onChange && o.onChange({ id: r.x.id, group: r.x.group || "" });
    };
    inp.addEventListener("focus", () => { inp.select(); open(); });
    inp.addEventListener("input", () => { hi = 0; if (panel.hidden) open(); else draw(); });
    inp.addEventListener("keydown", (e) => {
      const n = (list._pick || []).length;
      if (e.key === "ArrowDown") { e.preventDefault(); if (panel.hidden) open(); hi = Math.min(n - 1, hi + 1); draw(); }
      else if (e.key === "ArrowUp") { e.preventDefault(); hi = Math.max(0, hi - 1); draw(); }
      else if (e.key === "Enter") { e.preventDefault(); choose((list._pick || [])[hi]); inp.blur(); }
      else if (e.key === "Escape") { close(); inp.blur(); }
    });
    list.addEventListener("mousedown", (e) => { const li = e.target.closest("[data-k]"); if (li) { e.preventDefault(); choose(list._pick[+li.dataset.k]); inp.blur(); } });
    root.querySelector(".cb__groups")?.addEventListener("mousedown", (e) => {
      const b = e.target.closest("[data-g]"); if (!b) return;
      e.preventDefault(); gsel = b.dataset.g; hi = 0;
      root.querySelectorAll("[data-g]").forEach((x) => x.classList.toggle("is-on", x === b));
      if (inp.value === label()) inp.value = "";
      draw(); inp.focus();
    });
    inp.addEventListener("blur", () => setTimeout(() => { if (document.activeElement !== inp) close(); }, 120));
    root.querySelector(".cb__arrow").addEventListener("mousedown", (e) => { e.preventDefault(); inp.focus(); });
    return { set(v) { o.value = v; inp.value = label(); }, setItems(items, v) { o.items = items; if (v !== undefined) o.value = v; inp.value = label(); if (!panel.hidden) draw(); }, focus: () => inp.focus(), get value() { return o.value; } };
  }
  /* کادر شهر با تفکیک استان؛ برای گسترش به کل ایران فقط فهرست استان‌ها و شهرها بزرگ‌تر می‌شود */
  const cityItems = () => CITIES.map((c) => ({ id: c.id, label: c.name, group: c.province }));
  const cityPicker = (host, o) => combo(host, { items: cityItems(), groups: PROVINCES.map((p) => ({ id: p.id, name: p.name })), placeholder: "نام شهر را بنویس یا از فهرست استان‌ها انتخاب کن", ...o });

  // تابع ساخت برچسب هوشمند حکم فرصت
  function dealBadge(deal) {
    if (!deal) return '';

    var verdict = deal.verdict || 'قیمت عرف';
    var discount = deal.discount_pct || 0;
    var colorClass = 'badge-sky';

    if (verdict === 'اکازیون استثنایی') {
      colorClass = 'badge-emerald';
    } else if (verdict === 'مشکوک به آگهی صوری/طعمه') {
      colorClass = 'badge-red';
    } else if (verdict === 'گران‌تر از ارزش واقعی') {
      colorClass = 'badge-amber';
    }

    var html = '<div class="deal-pill ' + esc(colorClass) + '">';
    html += '<span class="deal-title font-bold">' + esc(verdict) + '</span>';

    if (discount > 0) {
      html += '<span class="deal-discount font-mono mr-1">(' + fa(Math.abs(discount)) + '٪ زیر قیمت)</span>';
    } else if (discount < -5) {
      html += '<span class="deal-discount font-mono mr-1">(' + fa(Math.abs(discount)) + '٪ حباب قیمت)</span>';
    }

    html += '</div>';
    return html;
  }

  // نمایش سود تخمینی خرید
  function profitEstimate(profitBillion) {
    if (!profitBillion || profitBillion <= 0) return '';
    return '<div class="deal-profit-tag text-emerald-400 text-xs mt-1">' +
      '<span>سود برآورد شده خرید: </span>' +
      '<strong>+' + fa(profitBillion) + ' میلیارد تومان</strong>' +
      '</div>';
  }

  /* نوار افقی با فلش‌های جابه‌جایی: فلش‌ها فقط وقتی که گزینه‌ها از کادر بیرون می‌زنند دیده می‌شوند */
  function hscroll(sc) {
    if (!sc || sc.parentElement?.classList.contains("hs")) { sc?._hsUpdate?.(); return; }
    const box = document.createElement("div"); box.className = "hs";
    sc.parentNode.insertBefore(box, sc); box.append(sc); sc.classList.add("hs__sc");
    const mk = (cls, label) => { const b = document.createElement("button"); b.type = "button"; b.className = "hs__btn " + cls; b.setAttribute("aria-label", label); b.innerHTML = icon("arrow"); b.hidden = true; box.append(b); return b; };
    const prev = mk("hs__btn--prev", "گزینه‌های قبلی"), next = mk("hs__btn--next", "گزینه‌های بعدی");
    const rtl = getComputedStyle(sc).direction === "rtl";
    // در راست‌به‌چپ، «بعدی» یعنی رفتن به چپ؛ مقدار scrollLeft در کروم و فایرفاکس منفی است
    const pos = () => Math.abs(sc.scrollLeft), max = () => sc.scrollWidth - sc.clientWidth;
    const update = () => {
      const over = max() > 2, p = pos();
      prev.hidden = !over || p < 4; next.hidden = !over || p > max() - 4;
      box.classList.toggle("has-prev", !prev.hidden); box.classList.toggle("has-next", !next.hidden);
    };
    const go = (dir) => sc.scrollBy({ left: (rtl ? -1 : 1) * dir * Math.max(120, sc.clientWidth * 0.8), behavior: "smooth" });
    prev.addEventListener("click", (e) => { e.stopPropagation(); go(-1); });
    next.addEventListener("click", (e) => { e.stopPropagation(); go(1); });
    sc.addEventListener("scroll", update, { passive: true });
    if ("ResizeObserver" in window) new ResizeObserver(update).observe(sc);
    new MutationObserver(update).observe(sc, { childList: true });
    sc._hsUpdate = update;
    update();
  }

  return { cards, hscroll, combo, cityPicker, fold, LABELS, CONF, labelPill, gapText, gapPct, confLine, priceBar, seen, lockCard, pct, scoreBadge, $, $$, esc, tt, fa, faY, num, store, money, ago, cityOf, provOf, kindName, dealName, toast, icon, scene, media, priceHTML, pinLabel, dealPill, dealBadge, profitEstimate, typePill, specs, card, spark, makeMap, whenMap, leaflet, imgUrl: imgSrc, tileUrl, tileRetry };
})();
