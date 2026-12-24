/* ═══════════════════════════════════════════════════════════
   صفحهٔ «قیمت از دید آسمان»
   کرهٔ زمین و نقشهٔ زنده (assets/js/globe.js) + قیمت محله‌ها
   فیلتر استان/شهر/محله هر دو را هم‌زمان به‌روز می‌کند
   ═══════════════════════════════════════════════════════════ */
(function () {
  "use strict";

  /* ---------- فیلترها ---------- */
  var selProvince = document.getElementById("fProvince");
  var selCity = document.getElementById("fCity");
  var selDistrict = document.getElementById("fDistrict");
  var btnReset = document.getElementById("fReset");
  var statusEl = document.getElementById("skyStatus");
  var mapScope = document.getElementById("mapScope");
  var globeLabel = document.getElementById("globeLabel");
  var pinsBox = document.querySelector("[data-map-pins]");
  var statsBox = document.querySelector("[data-map-stats]");

  FM.region = { province: "", city: "", district: "" };
  FM.theme = document.documentElement.getAttribute("data-theme") || "dark";
  function option(v, l) { var o = document.createElement("option"); o.value = v; o.textContent = l; return o; }
  function findProvince(id) { return FM.data.regions.filter(function (p) { return p.id === id; })[0] || null; }
  function findCity(pid, cid) { var p = findProvince(pid); return p ? p.cities.filter(function (c) { return c.id === cid; })[0] || null : null; }

  function fillProvinces() {
    selProvince.innerHTML = ""; selProvince.appendChild(option("", "همهٔ استان‌ها"));
    FM.data.regions.forEach(function (p) { selProvince.appendChild(option(p.id, p.name)); });
  }
  var picker = null;
  function fillCities() {
    if (!picker && !selCity.dataset.plain) {
      try {
        picker = FM.cityPicker(selCity, function (ids) {
          FM.region.city = ids.join(","); FM.region.district = "";
          fillDistricts(); apply();
        });
      } catch (e) {
        // اگر انتخاب چندشهری در این مرورگر کار نکرد، همان فهرست ساده (یک شهر) نمایش داده می‌شود
        picker = null; selCity.dataset.plain = "1";
        var pf = document.querySelector(".cpick-field"); if (pf) pf.remove();
        var f0 = selCity.closest(".searchbar__field"); if (f0) f0.style.display = "";
        selCity.hidden = false;
        selCity.addEventListener("change", function () { FM.region.city = selCity.value; FM.region.district = ""; fillDistricts(); apply(); });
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

  function apply() {
    var label = FM.regionLabel(FM.region) || "ایران";
    statusEl.innerHTML = label === "ایران" ? "نمایش همهٔ مناطق تحت پوشش" : "نمایش بازار <b>" + label + "</b>";
    if (mapScope) mapScope.textContent = label;
    if (globeLabel) globeLabel.textContent = label + (FM.region.city ? " — نمای نزدیک" : " — نمای کل");
    btnReset.hidden = !(FM.region.province || FM.region.city || FM.region.district);
    advUI();
    renderPins(true);
    renderStats();
    sendLive();
  }
  /* فیلتر به کرهٔ زمین و نقشهٔ زندهٔ زیر آن فرستاده می‌شود */
  function sendLive() {
    var f = document.getElementById("skyLive");
    if (!f || !f.contentWindow) return;
    var ids = FM.cityIds(FM.region);
    try { f.contentWindow.postMessage({ fmSky: 1, province: ids.length ? "" : FM.region.province || "", cities: ids, city: ids.length === 1 ? ids[0] : "", district: FM.region.district || "" }, location.origin); } catch (e) { /* هنوز بار نشده */ }
  }
  (function () {
    var f = document.getElementById("skyLive");
    if (!f) return;
    f.addEventListener("load", function () { if (f.src) { sendLive(); setTimeout(sendLive, 1500); } });
    // کرهٔ سه‌بعدی بعد از نمایش فیلترها بار می‌شود تا صفحه همان اول قفل نشود
    var start = function () { if (!f.src && f.dataset.src) f.src = f.dataset.src; };
    // دیگر منتظر بار شدن همهٔ عکس‌های صفحه نمی‌ماند: کمی بعد از نمایش فیلترها (فایل‌هایش از صفحهٔ اول در کش است)
    var idle = function () { (window.requestIdleCallback || function (cb) { setTimeout(cb, 120); })(start, { timeout: 400 }); };
    idle();   // در پیش‌بارگذاری (prerender) هم همین حالا، تا با کلیک کره آماده باشد
  })();

  selProvince.addEventListener("change", function () {
    FM.region.province = selProvince.value;
    if (picker) picker.province(FM.region.province);
    if (!FM.cityIds(FM.region).length) apply();
  });
  selDistrict.addEventListener("change", function () { FM.region.district = selDistrict.value; apply(); });
  btnReset.addEventListener("click", function () {
    FM.region = { province: "", city: "", district: "" };
    selProvince.value = ""; fillCities(); fillDistricts(); apply();
    var on = vcats ? vcats.querySelector("button[data-vp='']") : null;
    if (vcats) vcats.querySelectorAll("button").forEach(function (x) { x.classList.toggle("is-on", x === on); });
  });

  /* ---------- چیپ‌های دستهٔ تصویری (همان فیلتر صفحهٔ اصلی): انتخاب منطقه، پرواز کره ---------- */
  var vcats = document.getElementById("visualCats");
  if (vcats) vcats.addEventListener("click", function (e) {
    var b = e.target.closest("button[data-vp]"); if (!b) return;
    vcats.querySelectorAll("button").forEach(function (x) { x.classList.toggle("is-on", x === b); });
    FM.region = { province: b.dataset.vp || "", city: b.dataset.vc || "", district: "" };
    selProvince.value = FM.region.province;
    fillCities(); fillDistricts();
    if (selCity.dataset.plain) selCity.value = FM.region.city;
    apply();
  });

  /* ---------- فیلتر پیشرفته: همان فیلترهای جست‌وجوی کامل سایت؛
     کره و نقشه قیمت محله‌ها را نشان می‌دهند، پس این فیلترها وضعیت و پیوند «دیدن فرصت‌ها» را
     با همان شرایط به‌روز می‌کنند تا با یک کلیک همان جست‌وجو باز شود ---------- */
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
  /* وضعیت + پیوند CTA با فیلتر کامل (منطقه + پیشرفته) به‌روز می‌شود */
  function advUI() {
    var n = advActive();
    if (advCount) { advCount.hidden = !n; advCount.textContent = FM.fa(n); }
    if (n) {
      var label = FM.regionLabel(FM.region) || "ایران";
      statusEl.innerHTML = (label === "ایران" ? "نمایش همهٔ مناطق تحت پوشش" : "نمایش بازار <b>" + label + "</b>") + " + " + FM.fa(n) + " فیلتر پیشرفته";
    }
    var cta = document.querySelector("[data-sky-cta]");
    if (cta) {
      var r = FM.region, q = Object.assign({ opp: 1, sort: "score", province: r.city ? "" : r.province, city: r.city, district: r.district }, advParams());
      Object.keys(q).forEach(function (k) { if (q[k] === "" || q[k] == null) delete q[k]; });
      cta.href = "/app.html#/s?" + Object.keys(q).map(function (k) { return k + "=" + encodeURIComponent(q[k]); }).join("&");
    }
  }
  if (advPanel && advToggle) {
    advToggle.addEventListener("click", function () {
      var open = advPanel.hidden;
      advPanel.hidden = !open; advToggle.setAttribute("aria-expanded", open); advToggle.classList.toggle("is-open", open);
    });
    var tmr = null;
    var later = function () { clearTimeout(tmr); tmr = setTimeout(advUI, 350); };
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
      advPanel.querySelectorAll(".advf__chips button").forEach(function (x) { x.classList.toggle("is-on", x.dataset.v === ""); });
      advPanel.querySelectorAll("input").forEach(function (x) { x.value = ""; });
      document.getElementById("advRent").hidden = true; document.getElementById("advPriceH").textContent = "بودجه (تومان)";
      advUI();
    });
    document.getElementById("advDone").addEventListener("click", function () {
      var g = document.querySelector(".skylive");
      if (g) (FM.scrollToEl ? FM.scrollToEl(g, { offset: -80 }) : g.scrollIntoView({ behavior: "smooth" }));
    });
  }

  /* ---------- «خبرم کن»: همان منطق مشترک صفحهٔ اصلی (alerts.js) ---------- */
  var alertBtn = document.getElementById("alertBtn");
  if (alertBtn) alertBtn.addEventListener("click", function () {
    FM.alertGate({ province: FM.region.province, city: FM.region.city, district: FM.region.district, deal: ADV.deal || "", kinds: (ADV.kinds || []).join(","), max_price: ADV.max || "" });
  });

  function districtsOfRegion() {
    var r = FM.region, list = [];
    FM.data.regions.forEach(function (p) {
      var ids = FM.cityIds(r);
      if (r.province && !ids.length && p.id !== r.province) return;
      p.cities.forEach(function (c) {
        if (ids.length && ids.indexOf(c.id) < 0) return;
        c.districts.forEach(function (d) { if (!r.district || d.id === r.district) list.push({ d: d, city: c.name, cityId: c.id }); });
      });
    });
    return list;
  }

  function renderPins(animate) {
    if (!pinsBox) return;
    // فقط پرآگهی‌ترین محله‌ها (کل کشور هزاران محله دارد و رسم همه، صفحه را قفل می‌کرد)
    var list = districtsOfRegion().sort(function (a, b) { return b.d.n - a.d.n; }).slice(0, 36);
    pinsBox.innerHTML = "";
    var maxP = Math.max.apply(null, list.map(function (x) { return x.d.price; }).concat([1]));
    var gold = 137.508;
    list.forEach(function (entry, i) {
      var d = entry.d;
      var x = 50 + 42 * Math.cos(i * gold * Math.PI / 180);
      var y = 50 + 34 * Math.sin(i * gold * Math.PI / 180);
      x = Math.min(86, Math.max(14, x)); y = Math.min(72, Math.max(26, y));
      var el = document.createElement("div");
      el.className = "spin-pin" + (d.price / maxP > 0.8 ? " is-highest" : "") + (FM.region.district === d.id ? " is-highest" : "");
      el.style.setProperty("--x", x + "%");
      el.style.setProperty("--y", y + "%");
      el.innerHTML = "<i></i><b>" + FM.esc(d.name) + "</b><span>" + FM.mm(d.price) + " م.ت / متر</span>";
      pinsBox.appendChild(el);
      if (animate) FM.enter(el, { opacity: 0 }, { ms: 500, delay: i * 60 });
      else el.style.opacity = 1;
    });
  }

  function renderStats() {
    if (!statsBox) return;
    var list = districtsOfRegion();
    var avg = FM.districtPrice(FM.region);
    var max = list.length ? Math.max.apply(null, list.map(function (x) { return x.d.price; })) : 0;
    var min = list.length ? Math.min.apply(null, list.map(function (x) { return x.d.price; })) : 0;
    statsBox.innerHTML =
      "<div><b>" + FM.fa(list.length) + "</b><small>محله در نمای فعلی</small></div>" +
      "<div><b>" + FM.mm(avg) + "</b><small>میانهٔ هر متر (م.ت)</small></div>" +
      "<div><b>" + FM.mm(max) + "</b><small>گران‌ترین محله</small></div>" +
      "<div><b>" + FM.mm(min) + "</b><small>ارزان‌ترین محله</small></div>";

    /* کارت‌های محله‌های همین نما */
    var cardsBox = document.querySelector("[data-skycards]");
    if (cardsBox) {
      cardsBox.innerHTML = "";
      var sorted = list.slice().sort(function (a, b) { return b.d.n - a.d.n; }).slice(0, 48).sort(function (a, b) { return b.d.price - a.d.price; });
      sorted.forEach(function (entry) {
        var d = entry.d;
        var el = document.createElement("a");
        el.className = "skycard";
        el.href = "/app.html#/s?city=" + encodeURIComponent(entry.cityId) + "&district=" + encodeURIComponent(d.name);
        el.innerHTML =
          "<b>" + FM.esc(d.name) + "</b><small>" + FM.esc(entry.city) + "</small>" +
          '<span class="skycard__price">' + FM.mm(d.price) + " م.ت هر متر</span>" +
          '<span class="skycard__trend">' + FM.fa(d.n) + " آگهی سنجیده‌شده</span>";
        cardsBox.appendChild(el);
      });
      FM.enter(cardsBox.children, { opacity: 0, transform: "translateY(22px)" }, { ms: 450, stagger: 20 });
    }
  }

  fillProvinces(); fillCities(); fillDistricts();
  /* با تغییر تم، کره و نقشهٔ زنده با همان تم دوباره بارگذاری می‌شوند */
  document.documentElement.addEventListener("fm:theme", function () {
    var f = document.getElementById("skyLive");
    if (f) setTimeout(function () { f.src = "/app.html?embed=1&t=" + Date.now() + "#/sky"; }, 120);
  });
  apply();
  renderPins(true);
  renderStats();
})();
