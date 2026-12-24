/* ═══════════════════════════════════════════════════════════
   فیلتر منطقه (بعد از ویترین) + گالری ستونی پلکانی که به فیلتر
   واکنش نشان می‌دهد + دکمهٔ «مشاهدهٔ همهٔ املاک»
   + اسکرول افقی پروژه‌ها
   ═══════════════════════════════════════════════════════════ */
(function () {
  "use strict";

  /* ---------- فیلترهای صفحهٔ اصلی ---------- */
  FM.region = FM.region || { province: "", city: "", district: "" };

  var selProvince = document.getElementById("fProvince");
  var selCity = document.getElementById("fCity");
  var selDistrict = document.getElementById("fDistrict");
  var btnReset = document.getElementById("fReset");
  var statusEl = document.getElementById("homeFilterStatus");
  var allBtn = document.querySelector("[data-show-all]");
  var allCount = document.getElementById("allCount");
  var hasFilters = !!(selProvince && selCity && selDistrict);

  function option(v, l) { var o = document.createElement("option"); o.value = v; o.textContent = l; return o; }
  function findProvince(id) { return FM.data.regions.filter(function (p) { return p.id === id; })[0] || null; }
  function findCity(pid, cid) { var p = findProvince(pid); return p ? p.cities.filter(function (c) { return c.id === cid; })[0] || null : null; }

  function fillProvinces() {
    if (!hasFilters) return;
    selProvince.innerHTML = ""; selProvince.appendChild(option("", "همهٔ استان‌ها"));
    FM.data.regions.forEach(function (p) { selProvince.appendChild(option(p.id, p.name)); });
  }
  var picker = null;
  function fillCities() {
    if (!picker && !selCity.dataset.plain) {
      try {
        picker = FM.cityPicker(selCity, function (ids) {
          FM.region.city = ids.join(","); FM.region.district = "";
          fillDistricts(); refresh();
        });
      } catch (e) {
        // اگر انتخاب چندشهری در این مرورگر کار نکرد، همان فهرست ساده (یک شهر) نمایش داده می‌شود
        picker = null; selCity.dataset.plain = "1";
        var pf = document.querySelector(".cpick-field"); if (pf) pf.remove();
        var f0 = selCity.closest(".searchbar__field"); if (f0) f0.style.display = "";
        selCity.hidden = false;
        selCity.addEventListener("change", function () { FM.region.city = selCity.value; FM.region.district = ""; fillDistricts(); refresh(); });
      }
    }
    if (picker) { picker.province(FM.region.province); picker.set(FM.cityIds(FM.region)); return; }
    selCity.innerHTML = ""; selCity.appendChild(option("", "همهٔ شهرها"));
    var pv = findProvince(FM.region.province);
    if (pv) { pv.cities.forEach(function (c) { selCity.appendChild(option(c.id, c.name)); }); selCity.disabled = false; }
    else selCity.disabled = true;
  }
  function fillDistricts() {
    selDistrict.innerHTML = ""; selDistrict.appendChild(option("", "همهٔ محله‌ها"));
    var ids = FM.cityIds(FM.region), c = ids.length === 1 ? FM.cityById(ids[0]) : null;   // محله فقط با یک شهر
    if (c) { c.districts.forEach(function (d) { selDistrict.appendChild(option(d.id, d.name)); }); selDistrict.disabled = false; }
    else selDistrict.disabled = true;
  }

  var E = FM.esc;
  /* نتیجهٔ فیلتر منطقه از خود سرور خوانده می‌شود (همهٔ آگهی‌های سنجیده‌شدهٔ آن منطقه، نه فقط ویترین) */
  var current = (FM.data.properties || []).slice(), seq = 0;
  /* ---------- فیلتر پیشرفته: همان فیلترهای جست‌وجوی کامل سایت ---------- */
  var ADV = {};   // { deal, kinds, min, max, depMax, rentMax, areaMin, areaMax, rooms, ageMax, fresh, settle, amenities, opp, drop }
  var advPanel = document.getElementById("advPanel"), advToggle = document.getElementById("advToggle"), advCount = document.getElementById("advCount");
  function toNum(t) {
    t = String(t || "").replace(/[۰-۹]/g, function (d) { return "۰۱۲۳۴۵۶۷۸۹".indexOf(d); }).replace(/[٠-٩]/g, function (d) { return "٠١٢٣٤٥٦٧٨٩".indexOf(d); }).replace(/[,٬،\s]/g, "").replace("٫", ".");
    var m = t.match(/[\d.]+/); if (!m) return "";
    var n = parseFloat(m[0]); if (!n) return "";
    if (/میلیارد/.test(t)) n *= 1e9; else if (/میلیون/.test(t)) n *= 1e6; else if (/هزار/.test(t)) n *= 1e3;
    else if (n < 1000) n *= 1e6;   // عدد خالی کوچک: میلیون تومان
    return Math.round(n);
  }
  function digits(t) { var m = String(t || "").replace(/[۰-۹]/g, function (d) { return "۰۱۲۳۴۵۶۷۸۹".indexOf(d); }).match(/\d+/); return m ? +m[0] : ""; }
  function advParams() {
    var q = {}, d = ADV.deal || "";
    if (d === "presale") { q.deal = "sale"; q.presale = 1; } else if (d) q.deal = d;
    ["kinds", "rooms", "amenities"].forEach(function (k) { if (ADV[k] && ADV[k].length) q[k] = ADV[k].join(","); });
    ["min", "max", "depMax", "rentMax", "areaMin", "areaMax", "ageMax", "fresh", "settle", "opp", "drop"].forEach(function (k) { if (ADV[k]) q[k] = ADV[k]; });
    return q;
  }
  function advActive() { return Object.keys(advParams()).filter(function (k) { return k !== "presale"; }).length; }
  function anyFilter() { var r = FM.region; return !!(r.province || r.city || r.district || advActive()); }
  function queryOf(extra) {
    var r = FM.region, q = Object.assign({ province: r.city ? "" : r.province, city: r.city, district: r.district }, advParams(), extra || {});
    Object.keys(q).forEach(function (k) { if (q[k] === "" || q[k] == null) delete q[k]; });
    return q;
  }
  function searchUrl() {
    var q = queryOf({ sort: "score" });
    return "/app.html#/s?" + Object.keys(q).map(function (k) { return k + "=" + encodeURIComponent(q[k]); }).join("&");
  }
  if (advPanel && advToggle) {
    /* فیلتر پیشرفته پنجرهٔ جداگانه است: اسکرول فقط داخل خودش (صفحهٔ زیر تکان نمی‌خورد) و «برگشت» آن را می‌بندد */

    var advBd = document.createElement("div"); advBd.className = "advf__bd"; advBd.hidden = true; document.body.appendChild(advBd);
    if (!advPanel.querySelector(".advf__top")) {
      advPanel.insertAdjacentHTML("afterbegin", '<div class="advf__top"><b>فیلتر پیشرفته</b><button type="button" class="advf__x" aria-label="بستن">✕</button></div>');
    }
    document.body.appendChild(advPanel);   // روی همهٔ صفحه، نه وسط بخش فیلتر
    var advBack = null;
    function advShow(on) {
      if (on === !advPanel.hidden) return;
      advPanel.hidden = !on; advBd.hidden = !on;
      advPanel.classList.toggle("is-sheet", on);
      advToggle.setAttribute("aria-expanded", on); advToggle.classList.toggle("is-open", on);
      document.body.classList.toggle("adv-open", on);
      if (on) {
        FM.stopScroll && FM.stopScroll();
        var g = advPanel.querySelector(".advf__grid"); if (g) g.scrollTop = 0;
        advBack = FM.backable ? FM.backable(advPanel, function () { advBack = null; advShow(false); }) : null;
      } else {
        FM.startScroll && FM.startScroll();
        if (advBack) { var f = advBack; advBack = null; f(); }
      }
    }
    advToggle.addEventListener("click", function () { advShow(advPanel.hidden); });
    advBd.addEventListener("click", function () { advShow(false); });
    advPanel.addEventListener("click", function (e) { if (e.target.closest(".advf__x")) advShow(false); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !advPanel.hidden) advShow(false); });
    var tmr = null;
    var later = function () { clearTimeout(tmr); tmr = setTimeout(refresh, 350); };
    advPanel.addEventListener("click", function (e) {
      var b = e.target.closest(".advf__chips button"); if (!b) return;
      var box = b.parentNode, k = box.dataset.adv, v = b.dataset.v;
      if (box.hasAttribute("data-one")) {
        ADV[k] = v;
        box.querySelectorAll("button").forEach(function (x) { x.classList.toggle("is-on", x === b); });
        if (k === "deal") {
          var rent = v === "rent";
          document.getElementById("advRent").hidden = !rent;
          document.getElementById("advPriceH").textContent = rent ? "رهن کامل (تومان)" : v === "daily" ? "اجارهٔ هر شب (تومان)" : "بودجه (تومان)";
        }
      } else if (k === "drop") {
        ADV.drop = ADV.drop ? "" : 1; b.classList.toggle("is-on", !!ADV.drop);
      } else {
        var arr = ADV[k] = ADV[k] || [], i = arr.indexOf(v);
        if (i >= 0) arr.splice(i, 1); else arr.push(v);
        b.classList.toggle("is-on", i < 0);
      }
      later();
    });
    [["advMin", "min", toNum], ["advMax", "max", toNum], ["advDep", "depMax", toNum], ["advRentMax", "rentMax", toNum],
     ["advAMin", "areaMin", digits], ["advAMax", "areaMax", digits]].forEach(function (x) {
      var el = document.getElementById(x[0]);
      if (el) el.addEventListener("input", function () { ADV[x[1]] = x[2](el.value); later(); });
    });
    document.getElementById("advClear").addEventListener("click", function () {
      ADV = {};
      advPanel.querySelectorAll(".advf__chips button").forEach(function (x) { x.classList.toggle("is-on", x.dataset.v === "" ); });
      advPanel.querySelectorAll("input").forEach(function (x) { x.value = ""; });
      document.getElementById("advRent").hidden = true; document.getElementById("advPriceH").textContent = "بودجه (تومان)";
      refresh();
    });
    document.getElementById("advDone").addEventListener("click", function () {
      advShow(false);
      var g = document.getElementById("gallery");
      if (g) (FM.scrollToEl ? FM.scrollToEl(g, { offset: -80 }) : g.scrollIntoView({ behavior: "smooth" }));
    });
  }

  /* فیلترها در همین زبانه نگه داشته می‌شوند تا با «برگشت» از صفحهٔ ملک، همان نتیجه‌ها دوباره بیایند */
  var ADV_INPUTS = ["advMin", "advMax", "advDep", "advRentMax", "advAMin", "advAMax"];
  function saveFilters() {
    try {
      var inp = {};
      ADV_INPUTS.forEach(function (id) { var el = document.getElementById(id); if (el && el.value) inp[id] = el.value; });
      sessionStorage.setItem("fmHomeFilter", JSON.stringify({ region: FM.region, adv: ADV, inp: inp }));
    } catch (e) { /* حالت خصوصی */ }
  }
  function loadFilters() {
    if (!hasFilters || !FM.backNav) return false;
    var st = null;
    try { st = JSON.parse(sessionStorage.getItem("fmHomeFilter") || "null"); } catch (e) { return false; }
    if (!st || !st.region) return false;
    FM.region = { province: st.region.province || "", city: st.region.city || "", district: st.region.district || "" };
    ADV = st.adv || {};
    if (!anyFilter()) return false;
    selProvince.value = FM.region.province;
    fillCities(); fillDistricts();
    selDistrict.value = FM.region.district;
    if (selCity.dataset.plain) selCity.value = FM.region.city;
    if (advPanel) {
      advPanel.querySelectorAll(".advf__chips").forEach(function (box) {
        var k = box.dataset.adv, v = ADV[k];
        box.querySelectorAll("button").forEach(function (b) {
          var on = box.hasAttribute("data-one") ? String(v || "") === b.dataset.v : Array.isArray(v) ? v.indexOf(b.dataset.v) >= 0 : !!v;
          b.classList.toggle("is-on", on);
        });
      });
      var rentBox = document.getElementById("advRent"), priceH = document.getElementById("advPriceH");
      if (rentBox) rentBox.hidden = ADV.deal !== "rent";
      if (priceH) priceH.textContent = ADV.deal === "rent" ? "رهن کامل (تومان)" : ADV.deal === "daily" ? "اجارهٔ هر شب (تومان)" : "بودجه (تومان)";
      Object.keys(st.inp || {}).forEach(function (id) { var el = document.getElementById(id); if (el) el.value = st.inp[id]; });
    }
    return true;
  }

  /* رادار کاهش قیمت: تازه‌ترین کاهش‌های قیمت ثبت‌شده با قیمت قبلی و زمان کاهش (از تاریخچهٔ واقعی قیمت) */
  var DROPQ = { drop: 1, sort: "drop_new", limit: 12, imgs: 1, drop_info: 1 };
  function loadDrops(my, byCity) {
    var more = document.querySelector("[data-drops-all]");
    if (more) more.href = "/app.html#/s?" + (function (q) { return Object.keys(q).map(function (k) { return k + "=" + encodeURIComponent(q[k]); }).join("&"); })(queryOf({ drop: 1, sort: "drop" }));
    if (!FM.api) { renderHunts(bootHunts()); return; }
    var ids = FM.cityIds(FM.region);
    var run = byCity ? byCity(Object.assign({}, DROPQ)) : FM.api.search(queryOf(DROPQ)).then(function (r) { return [r]; });
    run.then(function (rs) {
      if (my !== seq) return;
      var hs = [];
      rs.forEach(function (res, i) {
        var items = (res.items || []).map(FM.mapListing);
        if (byCity && ids.length > 1 && items.length) hs.push({ head: (FM.cityById(ids[i]) || {}).name || ids[i] });
        hs.push.apply(hs, items);
      });
      renderHunts(hs);
    }).catch(function () {});
  }

  function refresh() {
    var my = ++seq;
    saveFilters();
    if (allBtn) allBtn.href = searchUrl();
    var n = advActive();
    if (advCount) { advCount.hidden = !n; advCount.textContent = FM.fa(n); }
    /* مشترک با فیلتر خاموش: ویترین از سرور با دادهٔ کامل (ارزش کارشناسی همهٔ کارت‌ها و عکس‌های چرخشی) می‌آید، نه از دادهٔ مهمانِ بوت */
    var subFetch = !!(FM.api && FM.isSub && FM.isSub());
    if (!anyFilter() || !FM.api) {
      if (subFetch) {
        statusEl.textContent = "در حال جست‌وجو…";
        FM.api.search({ opp: 1, deal: "sale", sort: "score", ranked: 1, limit: 30, imgs: 1 }).then(function (r) {
          if (my !== seq) return;
          current = (r.items || []).map(FM.mapListing);
          current.total = r.total || current.length;
          applyFilterUI(); renderMasonry(true);
          document.dispatchEvent(new CustomEvent("fm:filtered", { detail: { items: current } }));
        }).catch(function () { if (my === seq) { current = (FM.data.properties || []).slice(); applyFilterUI(); renderMasonry(true); } });
        loadDrops(my, null);
        return;
      }
      current = (FM.data.properties || []).slice(); applyFilterUI(); renderMasonry(true); loadDrops(my, null); document.dispatchEvent(new CustomEvent("fm:filtered", { detail: { items: null } })); return;
    }
    statusEl.textContent = "در حال جست‌وجو…";
    var scoredOnly = !ADV.deal || ADV.deal === "sale" || ADV.deal === "presale";
    var ids = FM.cityIds(FM.region);
    /* چند شهر: هر شهر جداگانه و به ترتیب انتخاب (اول شهر اول، بعد بقیه) */
    var byCity = function (extra) {
      if (ids.length < 2) return FM.api.search(queryOf(extra)).then(function (r) { return [r]; });
      return Promise.all(ids.map(function (id) { return FM.api.search(queryOf(Object.assign({}, extra, { city: id, limit: Math.min(extra.limit, 12) }))).catch(function () { return { items: [] }; }); }));
    };
    byCity({ ranked: scoredOnly ? 1 : "", sort: "score", limit: 30, imgs: 1 }).then(function (rs) {
      if (my !== seq) return;
      current = [];
      current.groups = rs.map(function (res, i) { return { id: ids[i], name: ids.length > 1 ? (FM.cityById(ids[i]) || {}).name || ids[i] : "", items: (res.items || []).map(FM.mapListing), locked: res.locked_more || 0 }; });
      current.groups.forEach(function (g) { current.push.apply(current, g.items); });
      current.total = rs.reduce(function (a, r) { return a + (r.total || 0); }, 0) || current.length;
      current.locked = rs.reduce(function (a, r) { return a + (r.locked_more || 0); }, 0);
      applyFilterUI(); renderMasonry(true);
      document.dispatchEvent(new CustomEvent("fm:filtered", { detail: { items: current } }));
    }).catch(function () { if (my === seq) statusEl.textContent = "ارتباط با سرور برقرار نشد؛ دوباره تلاش کنید."; });
    /* رادار کاهش قیمت هم با همین فیلتر (هر شهر جدا، به ترتیب انتخاب) */
    loadDrops(my, byCity);
  }

  function matchesRegion(p) {
    var r = FM.region;
    if (r.province && p.region.province !== r.province) return false;
    if (r.city && FM.cityIds(r).indexOf(p.region.city) < 0) return false;
    if (r.district && p.region.district !== r.district) return false;
    return true;
  }

  /* مشترک فعال (از /api/me یا همان دادهٔ آغازین صفحه برای کاربر واردشده) */
  function subNow() { return FM.isSub() || !!(window.FM_BOOT && FM_BOOT.me && FM_BOOT.me.active && !(FM.api && FM.api.me)); }
  /* بنر شفافیت بازه‌ها بالای گالری (فقط غیرمشترک)؛ عدد نمونه‌های باز از free_preview واقعی سرور */
  function renderTrust() {
    var gal = document.querySelector("[data-gallery]"); if (!gal) return;
    var box = document.getElementById("rangeTrust");
    if (subNow()) { if (box) box.hidden = true; return; }
    if (!box) {
      box = document.createElement("div"); box.id = "rangeTrust"; box.className = "rtrust";
      var head = gal.querySelector(".gallery__head");
      if (head) head.after(box); else gal.prepend(box);
    }
    var n = +(freePreview()) || 0;
    box.hidden = false;
    box.innerHTML = '<b>🔒 چرا متراژ و قیمت برخی کارت‌ها به صورت «محدوده» نوشته شده است؟</b>' +
      FW("<p>سیستم فرصت ملک قیمت و متراژ دقیق تمام آگهی‌ها را دارد؛ اما برای حفظ انحصار شکارها برای مشترکین، در کارت‌های قفل‌شده اعداد به صورت بازه نمایش داده می‌شوند.") +
      (n > 0 ? " (" + FM.fa(n) + " کارت اول به عنوان نمونه کاملاً باز " + (n > 1 ? "هستند" : "است") + ".)" : "") + "</p>";
  }
  function freePreview() { return (window.FM_BOOT && FM_BOOT.free_preview != null) ? FM_BOOT.free_preview : (FM.api && FM.api.config && FM.api.config.free_preview) || 0; }
  /* دکمهٔ بزرگ زیر ویترین با تعداد واقعی آگهی‌های سنجیده‌شده (آمار سرور) */
  function allLabel() {
    var t = +((FM.data.stats || {}).total) || 0;
    return "🔍 مشاهده و فیلتر تمام " + (t ? FM.fa(t.toLocaleString("en-US").replace(/,/g, "٬")) + " " : "") + "آگهی کارشناسی‌شده در جست‌وجوی پیشرفته ←";
  }

  function applyFilterUI() {
    if (!hasFilters) return;
    var label = FM.regionLabel(FM.region) || "همهٔ مناطق";
    var reg = FM.region.province || FM.region.city || FM.region.district, any = anyFilter();
    statusEl.innerHTML = any ? "گالری و شکارهای بازار با فیلتر <b>" + E(label) + "</b>" + (advActive() ? " + " + FM.fa(advActive()) + " فیلتر پیشرفته" : "") : "نمایش همهٔ املاک ویترین";
    btnReset.hidden = !reg;
    if (allCount) allCount.textContent = any ? "همهٔ آگهی‌های " + label + " با فیلتر کامل" : "جست‌وجوی کامل با فیلتر و نقشه";
    if (allBtn) allBtn.querySelector("b").textContent = any ? "مشاهدهٔ همه در جست‌وجوی فرصت‌ها" : allLabel();
    if (allBtn) allBtn.classList.toggle("is-big", !any);
  }

  if (hasFilters) {
    fillProvinces(); fillCities(); fillDistricts(); applyFilterUI();
    /* کادر شهر: هر بار که فیلتر به دید می‌آید یا کاربر به صفحه برمی‌گردد، کادر وارسی و دوباره نقاشی می‌شود؛
       اگر به هر دلیلی از صفحه افتاده بود، از نو ساخته می‌شود */
    var healCity = function () {
      if (!picker) return;
      if (!document.contains(picker.field)) { picker = null; fillCities(); return; }
      picker.repaint();
    };
    var hf = document.getElementById("homefilter");
    if (hf && "IntersectionObserver" in window) new IntersectionObserver(function (es) { if (es[0].isIntersecting) healCity(); }, { threshold: 0.05 }).observe(hf);
    addEventListener("pageshow", healCity);
    document.addEventListener("visibilitychange", function () { if (!document.hidden) healCity(); });

    selProvince.addEventListener("change", function () {
      FM.region.province = selProvince.value;
      if (picker) picker.province(FM.region.province);
      if (!FM.cityIds(FM.region).length) refresh();
    });
    selDistrict.addEventListener("change", function () {
      FM.region.district = selDistrict.value;
      refresh();
    });
    btnReset.addEventListener("click", function () {
      FM.region = { province: "", city: "", district: "" };
      selProvince.value = ""; fillCities(); fillDistricts(); refresh();
    });
    if (allBtn) allBtn.href = searchUrl();
  }

  /* ---------- «خبرم کن»: منطق مشترک در alerts.js است (صفحهٔ آسمان هم همان را استفاده می‌کند) ---------- */
  var alertBtn = document.getElementById("alertBtn");
  if (alertBtn) alertBtn.addEventListener("click", function () {
    FM.alertGate({ province: FM.region.province, city: FM.region.city, district: FM.region.district, deal: ADV.deal || "", kinds: (ADV.kinds || []).join(","), max_price: ADV.max || "" });
  });

  /* ---------- چیپ‌های دستهٔ تصویری (همهٔ ایران / مازندران و ساحلی / رشت و گیلان / …) ---------- */
  var vcats = document.getElementById("visualCats");
  if (vcats) vcats.addEventListener("click", function (e) {
    var b = e.target.closest("button[data-vp]"); if (!b) return;
    vcats.querySelectorAll("button").forEach(function (x) { x.classList.toggle("is-on", x === b); });
    FM.region = { province: b.dataset.vp || "", city: b.dataset.vc || "", district: "" };
    if (hasFilters) {
      selProvince.value = FM.region.province;
      fillCities(); fillDistricts();
      if (selCity.dataset.plain) selCity.value = FM.region.city;
    }
    refresh();
  });

  /* ---------- گالری ستونی ---------- */
  var wrap = document.querySelector("[data-masonry-wrap]");
  var cols = document.querySelectorAll("[data-col-speed]");

  function ncardEl(p, cardIdx) {
    var a = document.createElement("a");
    a.className = "ncard";
    a.href = FM.propUrl(p.id);
    a.dataset.status = p.status;
    if (p.noimg) a.classList.add("is-noimg");
    if (p.locked) a.classList.add("is-locked");
    /* غیرمشترک: کارت باز ویترین «نمونهٔ باز» است (تعداد از free_preview سرور) */
    var sample = !p.locked && !subNow();
    a.innerHTML =
      '<span class="ncard__media">' + FM.badge(p, "ncard__badge") + FM.cardActs(p) +
      (sample ? '<span class="ncard__sample">🔓 نمونه باز</span>' : "") +
      '<img src="' + E(FM.thumb(p.img)) + '" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.src=FM.NOIMG">' +
      (p.imgs.length > 1 ? '<span class="ncard__swap">' + FM.fa(p.imgs.length) + " عکس</span>" + '<span class="ncard__dots">' + p.imgs.slice(0, 8).map(function (_, i) { return "<i" + (i ? "" : ' class="is-on"') + "></i>"; }).join("") + "</span>" : "") +
      "</span>" +
      '<span class="ncard__body"><b>' + E(p.title) + "</b>" +
      '<span class="ncard__meta"><small>' + E(p.loc) + "</small>" +
      '<small class="st-text" data-status="' + p.status + '">' + E(p.diffText || p.tag) + "</small></span>" +
      (p.locked
        ? FW('<span class="ncard__lockline">🔒 قیمت و متراژ دقیق: مخفی (بازگشایی با اشتراک)</span>') +
          (p.raw && p.raw.pp_lo ? '<span class="ncard__price is-range">حدود ' + E(FM.moneyRange(p.raw.pp_lo, p.raw.pp_hi)) + "</span>" : "")
        : '<span class="ncard__price">' + E(p.priceText) + "</span>") + FM.whyLine(p) +
      FM.savingLine(p) + "</span>";
    if (p.imgs.length > 1) slideshow(a, p.imgs.slice(0, 8).map(function (u) { return FM.thumb(u); }));
    return a;
  }

  /* با رفتن موس روی کارت، بقیهٔ عکس‌های همان ملک یکی‌یکی نشان داده می‌شوند */
  function slideshow(a, imgs) {
    var timer = null, i = 0, img, dots;
    function show(n) {
      i = n % imgs.length;
      var pre = new Image();
      pre.onload = function () { if (timer !== null || n === 0) img.src = imgs[i]; };
      pre.src = imgs[i];
      Array.prototype.forEach.call(dots, function (d, k) { d.classList.toggle("is-on", k === i); });
    }
    // گوشی و لمسی (بدون موس): وقتی کارت در صفحه دیده می‌شود، عکس‌ها خودشان جابه‌جا می‌شوند
    if (matchMedia("(hover: none)").matches && "IntersectionObserver" in window) {
      var start = function () {
        img = a.querySelector(".ncard__media img"); dots = a.querySelectorAll(".ncard__dots i");
        if (timer === null) timer = setInterval(function () { show(i + 1); }, 2200 + Math.random() * 900);
      };
      var stop = function () { clearInterval(timer); timer = null; };
      new IntersectionObserver(function (es) {
        es.forEach(function (e) { if (e.isIntersecting && e.intersectionRatio > 0.6) start(); else stop(); });
      }, { threshold: [0, 0.6] }).observe(a);
      return;
    }
    a.addEventListener("mouseenter", function () {
      img = a.querySelector(".ncard__media img"); dots = a.querySelectorAll(".ncard__dots i");
      clearInterval(timer);
      timer = setInterval(function () { show(i + 1); }, 1100);
      show(1);
    });
    a.addEventListener("mouseleave", function () {
      clearInterval(timer); timer = null;
      if (img) show(0);
    });
  }

  /* بقیهٔ نتیجه‌ها برای غیرمشترک: کارت‌های مات با قفل و شمار واقعی همان جست‌وجو؛ دکمه، پنجرهٔ اشتراک را باز می‌کند */
  function lockTeaser(n, where) {
    var box = document.createElement("div");
    box.className = "lockteaser";
    box.innerHTML = '<div class="lockteaser__ghosts" aria-hidden="true"><i></i><i></i><i></i><i></i></div>' +
      '<div class="lockteaser__body"><span class="lockteaser__ico">🔒</span><b>' + FM.fa(n) + " فرصت دیگر" + (where ? " در " + E(where) : "") + " قفل است</b>" +
      FW("<small>با اشتراک همهٔ نتیجه‌ها، قیمت منصفانه، درصد دقیق زیر بازار، سود تخمینی و پیوند آگهی اصلی باز می‌شود.</small>") +
      '<button type="button" class="btn btn--gold" data-fm-sub>' + FW("دیدن همه با اشتراک") + "</button></div>";
    return box;
  }

  /* ویترین سبک صفحهٔ اول: بدون فیلتر فقط ۵ کارت؛ بقیه در جست‌وجوی پیشرفته */
  var SHOWCASE = 5;
  function renderMasonry(animate) {
    if (!wrap || !cols.length) return;
    var limited = anyFilter();
    var items = limited ? current : current.slice(0, SHOWCASE);
    renderTrust();
    if (limited) {
      statusEl.innerHTML = items.length
        ? "بهترین‌های <b>" + E(FM.regionLabel(FM.region) || "همهٔ مناطق") + "</b> با این فیلترها" + (current.total > items.length ? "؛ " + FM.fa(current.total) + " آگهی پیدا شد" : "") + (current.locked ? FW(" — بقیه با اشتراک در جست‌وجوی کامل") : "")
        : "با این فیلترها آگهی سنجیده‌شده‌ای پیدا نشد؛ فیلترها را کمتر کنید.";
    } else {
      statusEl.innerHTML = items.length ? "بهترین فرصت‌های امروز بر پایهٔ امتیاز فرصت" : "هنوز آگهی سنجیده‌شده‌ای نداریم.";
    }
    var gal = document.querySelector("[data-gallery]");
    if (gal) gal.classList.toggle("is-empty", !items.length);

    /* چند شهر: هر شهر یک بخش جدا، به ترتیب انتخاب */
    var groupsBox = document.querySelector("[data-cgroups]");
    var grouped = !!(limited && current.groups && current.groups.filter(function (g) { return g.name; }).length > 1);
    if (!groupsBox) { groupsBox = document.createElement("div"); groupsBox.className = "cgroups"; groupsBox.setAttribute("data-cgroups", ""); wrap.after(groupsBox); }
    wrap.hidden = grouped; groupsBox.hidden = !grouped;
    var lt = document.querySelector("[data-lockslot]");
    if (!lt) { lt = document.createElement("div"); lt.setAttribute("data-lockslot", ""); groupsBox.after(lt); }
    lt.innerHTML = "";
    if (limited && !grouped && current.locked) lt.appendChild(lockTeaser(current.locked, FM.regionLabel(FM.region)));
    if (grouped) {
      groupsBox.innerHTML = "";
      current.groups.forEach(function (g, gi) {
        var sec = document.createElement("section"); sec.className = "cgroup";
        sec.innerHTML = '<h3 class="cgroup__h"><i>' + FM.fa(gi + 1) + "</i>فرصت‌های " + E(g.name) + " <small>" + (g.items.length ? FM.fa(g.items.length) + " ملک" : "موردی با این فیلترها پیدا نشد") + "</small></h3>";
        var grid = document.createElement("div"); grid.className = "cgroup__grid";
        g.items.forEach(function (p, idx) { grid.appendChild(ncardEl(p, idx)); });
        sec.appendChild(grid);
        if (g.locked) sec.appendChild(lockTeaser(g.locked, g.name));
        groupsBox.appendChild(sec);
      });
      return;
    }
    /* فقط ستون‌های دیده‌شده (در صفحهٔ باریک ستون‌های کمتری نمایش داده می‌شود) */
    var vis = Array.prototype.filter.call(cols, function (c) { return getComputedStyle(c).display !== "none"; });
    if (!vis.length) vis = Array.prototype.slice.call(cols);
    var perCol = Array.prototype.map.call(cols, function () { return []; });
    items.forEach(function (p, i) { p._gIdx = i; perCol[Array.prototype.indexOf.call(cols, vis[i % vis.length])].push(p); });

    cols.forEach(function (col, ci) {
      col.innerHTML = "";
      perCol[ci].forEach(function (p, ii) {
        var el = ncardEl(p, p._gIdx);
        col.appendChild(el);
      });
      if (animate) FM.enter(col.children, { opacity: 0, transform: "translateY(30px)" }, { ms: 500, stagger: 60 });
    });

    /* ستون‌ها ثابت و هم‌تراز (حرکت خلاف‌جهت ستون‌ها حذف شد تا کارت‌ها راحت مقایسه شوند) */
  }

  renderMasonry(false);

  /* ---------- اسکرول افقی: فرصت‌های واقعی زیر برآورد بازار ---------- */
  var hpin = document.querySelector("[data-hscroll-pin]");
  var htrack = document.querySelector("[data-hscroll-track]");
  function bootHunts() { return (FM.data.properties || []).filter(function (p) { return p.label === "gold" || p.label === "good"; }).slice(0, 8); }
  /* شکارهای بازار: بدون اشتراک فقط سه شکار اول (در هر شهر) باز است؛ بقیه مات با قفل */
  var HUNT_FREE = 3, lastHunts = [];
  /* با مشخص‌شدن وضعیت ورود/اشتراک، ویترین با دادهٔ تازه (ارزش کارشناسی همهٔ کارت‌ها برای مشترک) دوباره خوانده می‌شود */
  var lastSubState = null;
  addEventListener("fm:me", function () {
    if (lastHunts.length) renderHunts(lastHunts);
    var st = !!(FM.api && FM.api.me && FM.api.me.active);
    if (st !== lastSubState) { lastSubState = st; refresh(); }
  });
  function ago(ts) {
    var m = Math.max(1, Math.round((Date.now() / 1000 - ts) / 60));
    if (m < 60) return FM.fa(m) + " دقیقه پیش";
    var h = Math.round(m / 60); if (h < 24) return FM.fa(h) + " ساعت پیش";
    var d = Math.round(h / 24); return d < 31 ? FM.fa(d) + " روز پیش" : FM.fa(Math.round(d / 30)) + " ماه پیش";
  }
  function dropBits(p) {
    var di = p.raw && p.raw.drop_info;
    if (!di) return { chip: "", prices: "", when: "" };
    return {
      chip: '<span class="hcard__drop">↓ ' + FM.fa(Math.max(1, Math.round(di.pct * 100))) + "٪</span>",
      prices: '<span class="hcard__prices"><s>' + E(FM.money(di.prev)) + "</s><b>" + E(FM.money(di.now)) + "</b></span>",
      when: '<small class="hcard__when">' + ago(di.at) + " ارزان شد  |  " + E(FM.money(di.prev - di.now)) + " کمتر</small>",
    };
  }
  function renderHunts(hunts) {
    if (!htrack) return;
    lastHunts = hunts;
    var sub = FM.isSub(), n = 0;
    htrack.innerHTML = hunts.length ? hunts.map(function (p) {
      if (p.head) { n = 0; return '<div class="hcard hcard--head"><span>ارزان‌شده‌های</span><b>' + E(p.head) + "</b></div>"; }
      var d = dropBits(p);
      if (!sub && n++ >= HUNT_FREE) {
        return '<div class="hcard is-locked">' + d.chip + '<img src="' + E(FM.thumb(p.img)) + '" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.src=FM.NOIMG">' +
          '<span class="hcard__lock"><i>🔒</i><b>کاهش قیمت قفل‌شده</b><button type="button" class="btn btn--gold" data-fm-sub>' + FW("باز کردن با اشتراک") + "</button></span>" +
          "<figcaption><b>" + (d.when ? d.when.replace(/<[^>]+>/g, "") : E(p.diffText || "")) + "</b><small>" + (p.area ? FM.fa(p.area) + " متر" : "") + "</small></figcaption></div>";
      }
      return '<a class="hcard" href="' + FM.propUrl(p.id) + '">' + FM.badge(p, "hcard__badge") + d.chip + FM.cardActs(p) + '<img src="' + E(FM.thumb(p.img)) + '" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.src=FM.NOIMG"><figcaption><b>' + E(p.title) + "</b><small>" +
        (p.area ? FM.fa(p.area) + " متر  |  " : "") + E(p.loc || p.tag) + "</small>" + d.prices + d.when + "</figcaption></a>";
    }).join("") : '<p class="hscroll__empty">با این فیلترها فعلاً کاهش قیمتی ثبت نشده است.</p>';
    var hs = document.querySelector("[data-hscroll]"); if (hs && hunts.length) hs.hidden = false;
  }

  var hunts = bootHunts();
  renderHunts(hunts);
  if (htrack && hunts.length < 3) { var hs = document.querySelector("[data-hscroll]"); if (hs) { hs.hidden = false; hs.classList.add("is-static"); } hpin = null; }
  /* رادار کاهش قیمت: همیشه نوار افقی آزاد (کشیدن، چرخ موس افقی، دکمه‌های قبلی/بعدی)؛ اسکرول عمودی صفحه هرگز قفل نمی‌شود */
  (function hNav() {
    var box = document.querySelector("[data-hscroll]"); if (!box || !htrack) return;
    /* یک فلش در هر طرف نوار؛ راست‌به‌چپ است: چپ «بعدی»، راست «قبلی» */
    var rail = document.createElement("div"); rail.className = "hscroll__rail";
    htrack.parentNode.insertBefore(rail, htrack); rail.appendChild(htrack);
    var arrow = function (dir, label, d) {
      var b = document.createElement("button");
      b.type = "button"; b.className = "hscroll__arrow hscroll__arrow--" + dir; b.setAttribute("aria-label", label);
      b.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="' + d + '"/></svg>';
      b.addEventListener("click", function () { htrack.scrollBy({ left: Math.max(220, htrack.clientWidth * 0.8) * (dir === "left" ? -1 : 1), behavior: "smooth" }); });
      rail.appendChild(b); return b;
    };
    var right = arrow("right", "قبلی", "m9 5 7 7-7 7"), left = arrow("left", "بعدی", "m15 5-7 7 7 7");
    /* در ابتدا و انتهای نوار، فلش همان طرف خاموش می‌شود؛ اگر همه جا شوند هر دو پنهان‌اند */
    var raf = 0, sync = function () {
      raf = 0;
      var max = htrack.scrollWidth - htrack.clientWidth, x = Math.abs(htrack.scrollLeft);
      rail.classList.toggle("is-fit", max < 8);
      right.disabled = x < 20; left.disabled = x > max - 20;
    };
    var ask = function () { if (!raf) raf = requestAnimationFrame(sync); };
    htrack.addEventListener("scroll", ask, { passive: true });
    addEventListener("resize", ask, { passive: true });
    if ("MutationObserver" in window) new MutationObserver(ask).observe(htrack, { childList: true });
    ask();
    /* گوشی: تا وقتی نوار هم‌ارتفاع دکمهٔ «بالای صفحه» است، آن دکمه کنار می‌رود تا روی کارت و فلش نیفتد */
    var top = document.getElementById("toTop");
    if (top && "IntersectionObserver" in window) new IntersectionObserver(function (es) { top.classList.toggle("is-over", es[es.length - 1].isIntersecting); }, { rootMargin: "-56% 0px -32% 0px" }).observe(rail);
    var down = false, sx = 0, sl = 0, moved = false;
    htrack.addEventListener("pointerdown", function (e) { if (e.pointerType !== "mouse") return; down = true; moved = false; sx = e.clientX; sl = htrack.scrollLeft; });
    addEventListener("pointermove", function (e) { if (!down) return; var dx = e.clientX - sx; if (Math.abs(dx) > 4) moved = true; htrack.scrollLeft = sl - dx; });
    addEventListener("pointerup", function () { down = false; });
    htrack.addEventListener("click", function (e) { if (moved) { e.preventDefault(); moved = false; } }, true);
  })();
  /* بدون پین (گوشی، دستگاه ضعیف): نوار با انگشت یا اسکرول افقی خودش جابه‌جا می‌شود */
  { var hsx = document.querySelector("[data-hscroll]"); if (hsx) hsx.classList.add("is-free"); }
  /* برگشت از صفحهٔ ملک: همان فیلترها و نتیجه‌ها دوباره ساخته می‌شوند */
  if (loadFilters()) { FM.filterRestoring = true; refresh(); }
  else loadDrops(seq, null);
})();
