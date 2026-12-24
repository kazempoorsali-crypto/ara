/* ═══════════════════════════════════════════════════════════
   فرصت ملک — هستهٔ تجربهٔ سینمایی v2
   بدون هیچ کتابخانهٔ انیمیشن (Web Animations خود مرورگر) · منوی پلکانی · Hero لایه‌ای
   قفل/رهاسازی اسکرول · بازگشت‌به‌بالا · اشتراک‌گذاری · تم
   ═══════════════════════════════════════════════════════════ */
(function () {
  "use strict";

  window.FM = window.FM || {};

  var forceLite = false;
  try { forceLite = new URLSearchParams(location.search).get("lite") === "1"; } catch (e) {}
  var LITE =
    forceLite ||
    matchMedia("(prefers-reduced-motion: reduce)").matches ||
    (navigator.deviceMemory && navigator.deviceMemory <= 2) ||
    (navigator.hardwareConcurrency && navigator.hardwareConcurrency <= 2);
  document.documentElement.classList.toggle("lite", LITE);
  FM.lite = LITE;
  FM.isHome = document.body.dataset.page === "home";

  /* ---------- تم ---------- */
  FM.theme = document.documentElement.getAttribute("data-theme") || "dark";
  FM.setTheme = function (t, animate) {
    if (t !== "light" && t !== "dark") return;
    FM.theme = t;
    var root = document.documentElement;
    var apply = function () {
      root.setAttribute("data-theme", t);
      try { localStorage.setItem("fmTheme", t); } catch (e) {}
      var m = document.querySelector('meta[name="theme-color"]');
      if (m) m.setAttribute("content", t === "dark" ? "#0b120e" : "#f4f1e9");
    };
    if (animate && !LITE) {
      root.classList.add("theming"); apply();
      setTimeout(function () { root.classList.remove("theming"); }, 550);
    } else apply();
    root.dispatchEvent(new CustomEvent("fm:theme", { detail: { theme: t } }));
  };
  (function initTheme() {
    var btn = document.getElementById("themeBtn");
    if (btn && !btn.dataset.fmThemeBound) {
      btn.dataset.fmThemeBound = "1";
      btn.addEventListener("click", function () {
        FM.setTheme(FM.theme === "dark" ? "light" : "dark", true); window.FMTheme && FMTheme.choose(FM.theme);
      });
    }
  })();

  /* ---------- حرکت‌ها: Web Animations خود مرورگر ---------- */
  var OUT = "cubic-bezier(.22,.8,.3,1)";
  /* ورود نرم: از حالت from به حالت طبیعی خود عنصر؛ اگر مرورگر پشتیبانی نکند، عنصر همان‌طور پیداست */
  FM.enter = function (els, from, o) {
    o = o || {};
    Array.prototype.forEach.call(els.length === undefined ? [els] : els, function (el, i) {
      el.style.opacity = "";
      if (LITE || !el.animate) return;
      try { el.animate([from, {}], { duration: o.ms || 700, delay: (o.delay || 0) + i * (o.stagger || 0), easing: o.ease || OUT, fill: "backwards" }); } catch (e) {}
    });
  };
  FM.leave = function (el, to, ms, done) {
    if (LITE || !el.animate) return done();
    try { el.animate([{}, to], { duration: ms, easing: "ease-in" }).onfinish = done; } catch (e) { done(); }
  };
  /* یک بار، وقتی عنصر به دید می‌رسد. آنچه از همان اول در دید است بی‌درنگ و بدون پنهان شدن نمایش داده می‌شود */
  FM.reveal = function (el, targets, from, o) {
    if (LITE || !("IntersectionObserver" in window) || el.getBoundingClientRect().top < innerHeight) return;
    var list = targets.length === undefined ? [targets] : targets;
    Array.prototype.forEach.call(list, function (x) { x.style.opacity = "0"; });
    var io = new IntersectionObserver(function (es) {
      if (!es.some(function (e) { return e.isIntersecting || e.boundingClientRect.top < 0; })) return;
      io.disconnect(); FM.enter(list, from, o);
    }, { rootMargin: "0px 0px -10% 0px" });
    io.observe(el);
  };
  FM.stopScroll = function () { document.documentElement.classList.add("is-locked"); };
  FM.startScroll = function () { document.documentElement.classList.remove("is-locked"); };
  FM.scrollToEl = function (target, opts) {
    var y = typeof target === "number" ? target : Math.max(0, target.getBoundingClientRect().top + window.scrollY - 10);
    window.scrollTo({ top: y, behavior: LITE || (opts && opts.immediate) ? "auto" : "smooth" });
  };

  /* ---------- ناوبری ---------- */
  function initNav() {
    var nav = document.getElementById("nav");
    var lastY = 0;
    window.addEventListener("scroll", function () {
      var y = window.scrollY;
      var h = document.documentElement.scrollHeight - innerHeight;   // خواندن اندازه پیش از هر تغییر، تا مرورگر دوباره چیدمان نکند
      nav.classList.toggle("is-scrolled", y > 40);
      nav.classList.toggle("is-hidden", y > 460 && y > lastY && !document.body.classList.contains("menu-open"));
      lastY = y;
      var bar = document.getElementById("scrollBar");
      if (bar) {
        bar.style.transform = "scaleX(" + (h > 0 ? y / h : 0) + ")";
      }
    }, { passive: true });

    document.querySelectorAll("[data-navpage]").forEach(function (a) {
      a.addEventListener("click", function () {
        try { sessionStorage.setItem("fmScroll:" + location.pathname, String(Math.round(window.scrollY))); } catch (err) {}
      });
    });

    /* ویدیوی معرفی: دکمهٔ تمام‌صفحه کنار پخش‌کننده (صدا و تمام‌صفحهٔ خود آپارات هم داخل پخش‌کننده هست).
       آیفون تمام‌صفحهٔ iframe را پشتیبانی نمی‌کند؛ آن‌جا دکمهٔ تمام‌صفحهٔ داخل پخش‌کننده کار می‌کند و این دکمه پنهان است */
    /* جعبهٔ دوتبهٔ بالای صفحه */
    document.querySelectorAll("[data-hbox]").forEach(function (box) {
      box.addEventListener("click", function (e) {
        var t = e.target.closest("[data-hbox-tab]"); if (!t) return;
        box.querySelectorAll("[data-hbox-tab]").forEach(function (b) { var on = b === t; b.classList.toggle("is-on", on); b.setAttribute("aria-selected", on); });
        box.querySelectorAll("[data-hbox-panel]").forEach(function (p) { p.hidden = p.getAttribute("data-hbox-panel") !== t.getAttribute("data-hbox-tab"); });
      });
    });
    /* ویدیو: پخش‌کنندهٔ آپارات (حدود ۳۰۰ کیلوبایت) فقط با کلیک کاربر بار می‌شود */
    document.querySelectorAll("[data-vid-src]").forEach(function (b) {
      b.addEventListener("click", function () {
        var f = document.createElement("iframe");
        f.src = b.getAttribute("data-vid-src"); f.title = b.getAttribute("data-vid-title") || "";
        f.allow = "autoplay; fullscreen; picture-in-picture"; f.setAttribute("allowfullscreen", ""); f.referrerPolicy = "strict-origin-when-cross-origin";
        b.replaceWith(f);
      });
    });
    var gg = document.querySelector(".gglobe");
    if (gg) {
      if ("IntersectionObserver" in window) {
        var gio = new IntersectionObserver(function (es) { if (es[0].isIntersecting) { gg.classList.add("is-in"); gio.disconnect(); } }, { rootMargin: "400px" });
        gio.observe(gg);
      } else gg.classList.add("is-in");
    }
    document.querySelectorAll("[data-vid-fs]").forEach(function (b) {
      var box = b.parentNode.querySelector(".vid__frame"), v = box && box.querySelector("video");
      var can = box && (box.requestFullscreen || box.webkitRequestFullscreen || (v && v.webkitEnterFullscreen));
      if (!can) { b.hidden = true; return; }
      b.addEventListener("click", function () {
        if (box.requestFullscreen) box.requestFullscreen().catch(function () {});
        else if (box.webkitRequestFullscreen) box.webkitRequestFullscreen();
        else if (v) v.webkitEnterFullscreen();
      });
    });


    document.querySelectorAll("[data-scroll-to]").forEach(function (a) {
      a.addEventListener("click", function (e) {
        var id = a.getAttribute("href");
        if (!id || id.charAt(0) !== "#") return;
        var t = document.querySelector(id);
        if (!t) { if (location.pathname !== "/") { e.preventDefault(); location.href = "/" + id; } return; }
        e.preventDefault();
        var wasMenu = document.body.classList.contains("menu-open");
        closeMenu();
        /* موقعیت فعلی را همین حالا ذخیره کن و تا پایان انیمیشن، ذخیرهٔ خودکار را قفل کن */
        try { sessionStorage.setItem("fmScroll:" + location.pathname, String(Math.round(window.scrollY))); } catch (err) {}
        navLock = true;
        setTimeout(function () { navLock = false; }, 2200);
        /* اگر از داخل منو آمده‌ایم، ورودی منو در تاریخچه جای خود را به بخش می‌دهد */
        if (wasMenu && menuPushed) {
          try { history.replaceState({ fm: "sec", id: id.slice(1) }, "", id); menuPushed = false; } catch (err) {}
        } else {
          try { history.pushState({ fm: "sec", id: id.slice(1) }, "", id); } catch (err) {}
        }
        FM.scrollToEl(t);
      });
    });

    /* ---------- Back در کل سایت: بازگشت به بخش یا موقعیت قبلی ---------- */
    var scrollSaveT = null;
    var navLock = false;
    window.addEventListener("scroll", function () {
      if (navLock) return;
      clearTimeout(scrollSaveT);
      scrollSaveT = setTimeout(function () {
        try { sessionStorage.setItem("fmScroll:" + location.pathname, String(Math.round(window.scrollY))); } catch (e) {}
      }, 250);
    }, { passive: true });

    /* اگر #main در صفحه نبود (مثل sky)، بقیهٔ initNav نباید بمیرد */
    var mainEl = document.getElementById("main");
    mainEl && mainEl.addEventListener("click", function (e) {
      var card = e.target.closest("a.dcard, a.ncard, a.hcard, .msg-card");
      if (card) {
        try { sessionStorage.setItem("fmScroll:" + location.pathname, String(Math.round(window.scrollY))); } catch (err) {}
      }
    }, true);

    window.addEventListener("popstate", function (e) {
      var st = e.state || {};
      if (FM.chatOpen && FM.chatOpen()) return;   // برگشت فقط دستیار را می‌بندد (assistant.js)
      if (menuOpen) { closeMenu(); return; }
      if (st.fm === "menu") { openMenu(); return; }
      if (st.fm === "sec" && st.id) {
        var t = document.getElementById(st.id);
        if (t) { FM.scrollToEl(t, { immediate: true }); return; }
      }
      /* بازگشت به موقعیت ذخیره‌شدهٔ همین صفحه */
      var saved = parseInt(sessionStorage.getItem("fmScroll:" + location.pathname) || "0", 10);
      navLock = true;
      setTimeout(function () { navLock = false; }, 2200);
      window.scrollTo(0, saved);
    });
  }

  /* ---------- منوی تمام‌صفحه ---------- */
  var menuOpen = false, menuAnim = null;
  var MENU_CLIP = ["circle(0% at calc(100% - 60px) 40px)", "circle(160% at calc(100% - 60px) 40px)"];
  function menuMotion(menu, open, done) {
    var bg = menu.querySelector(".menu__bg");
    if (menuAnim) { menuAnim.onfinish = null; menuAnim.cancel(); menuAnim = null; }
    bg.style.clipPath = open ? MENU_CLIP[1] : "";
    if (LITE || !bg.animate) return done && done();
    menuAnim = bg.animate({ clipPath: open ? MENU_CLIP : [MENU_CLIP[1], MENU_CLIP[0]] }, { duration: open ? 600 : 420, easing: "cubic-bezier(.65,0,.35,1)" });
    menuAnim.onfinish = function () { menuAnim = null; done && done(); };
    if (!open) return;
    FM.enter(menu.querySelectorAll(".menu__link"), { opacity: 0, transform: "translateX(70px) rotate(2deg)" }, { ms: 550, delay: 260, stagger: 50 });
    FM.enter(menu.querySelectorAll(".menu__img"), { opacity: 0 }, { ms: 700, delay: 320, stagger: 80 });
    FM.enter(menu.querySelector(".menu__foot"), { opacity: 0 }, { ms: 400, delay: 600 });
  }
  var menuPushed = false;
  function openMenu() {
    document.querySelectorAll(".menu__img img[data-src]").forEach(function (im) { im.src = im.getAttribute("data-src"); im.removeAttribute("data-src"); });
    var menu = document.getElementById("menu");
    if (menuOpen || !menu || !document.getElementById("menuBtn")) return;
    menuOpen = true;
    try { history.pushState({ fm: "menu" }, "", location.hash || location.pathname); menuPushed = true; } catch (e) {}
    document.body.classList.add("menu-open");
    var menuBtn = document.getElementById("menuBtn");
    menuBtn.classList.add("is-open");
    menuBtn.setAttribute("aria-expanded", "true");
    menu.classList.add("is-open");
    menu.setAttribute("aria-hidden", "false");
    FM.stopScroll();
    menuMotion(menu, true);
  }
  function closeMenu() {
    if (!menuOpen) return;
    menuOpen = false;
    document.body.classList.remove("menu-open");
    var menu = document.getElementById("menu");
    if (!menu) return;
    var btn = document.getElementById("menuBtn");
    btn && btn.classList.remove("is-open");
    btn && btn.setAttribute("aria-expanded", "false");
    menu.setAttribute("aria-hidden", "true");
    FM.startScroll();
    menuMotion(menu, false, function () { if (!menuOpen) menu.classList.remove("is-open"); });
  }
  function initMenu() {
    var menuBtn = document.getElementById("menuBtn");
    var menuEl = document.getElementById("menu");
    if (!menuBtn || !menuEl) return; /* صفحاتی که منو ندارند */
    menuBtn.addEventListener("click", function () {
      menuOpen ? history.back() : openMenu();
    });
    var mc = document.getElementById("menuClose");
    mc && mc.addEventListener("click", function () { menuPushed ? history.back() : closeMenu(); });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && menuOpen) menuPushed ? history.back() : closeMenu();
    });
  }

  /* ---------- سه صحنهٔ بخش اول: فقط رایانه و پس از باز شدن کامل صفحه ---------- */
  function initScenes() {
    var dots = document.querySelector("[data-hero-dots]"), base = document.querySelector("[data-hero-photo]"), root = document.documentElement;
    var net = navigator.connection || {};
    if (!dots || !base || matchMedia("(max-width: 760px)").matches || net.saveData || /2g/.test(net.effectiveType || "")) return;
    var ORDER = ["tehran", "nama", "maket"], ready = { tehran: 1 }, timer = 0, visible = true, want = "tehran";
    var still = LITE || matchMedia("(prefers-reduced-motion: reduce)").matches;   /* تعویض فقط با دست */
    var pause = dots.querySelector("[data-scene-pause]"), paused = still;
    var url = function (n) { return "/assets/img/hero/" + (n === "maket" ? "maket-rangi" : n) + (FM.theme === "light" ? "-day" : "-night") + ".webp"; };
    var load = function (n, cb) {
      var im = new Image();
      im.onload = function () {
        if (!base.parentNode.querySelector(".hero__photo--" + n)) {
          var d = document.createElement("div");
          d.className = "hero__photo hero__photo--" + n;
          d.setAttribute("aria-hidden", "true"); d.setAttribute("data-hero-photo", "");
          base.parentNode.insertBefore(d, base.parentNode.querySelector(".hero__scrim"));
          d.offsetWidth;   /* تا محو شدن از صفر شروع شود */
        }
        ready[n] = 1; if (cb) cb();
      };
      im.src = url(n);
    };
    var show = function (n) {
      root.setAttribute("data-scene", n);
      dots.querySelectorAll("[data-scene-to]").forEach(function (b) { b.setAttribute("aria-pressed", String(b.dataset.sceneTo === n)); });
    };
    var go = function (n) { want = n; if (ready[n]) show(n); else load(n, function () { if (want === n) show(n); }); };
    var plan = function () {
      clearTimeout(timer);
      if (paused) return;
      timer = setTimeout(function () {
        if (!document.hidden && visible && window.scrollY < 150) go(ORDER[(ORDER.indexOf(root.getAttribute("data-scene")) + 1) % 3]);
        plan();
      }, 8000);
    };
    dots.addEventListener("click", function (e) {
      var b = e.target.closest("button"); if (!b) return;
      if (b === pause) { paused = !paused; pause.setAttribute("aria-pressed", String(paused)); pause.setAttribute("aria-label", paused ? "ادامهٔ تعویض خودکار تصویر" : "توقف تعویض خودکار تصویر"); }
      else go(b.dataset.sceneTo);
      plan();
    });
    root.addEventListener("fm:theme", function () { ready = { tehran: 1 }; });
    if ("IntersectionObserver" in window) new IntersectionObserver(function (es) { visible = es[es.length - 1].isIntersecting; }).observe(base);
    if (still) pause.hidden = true;
    dots.hidden = false;
    plan();
  }

  /* ---------- چرخش سه‌بعدی کارت‌ها به سمت ماوس (یک شنونده برای همه) ---------- */
  function initTilt() {
    if (LITE || !matchMedia("(hover: hover) and (min-width: 761px)").matches) return;
    var cur = null, ev = null, raf = 0;
    var off = function () { if (cur) { cur.classList.remove("is-t3"); cur = null; } };
    document.addEventListener("pointermove", function (e) {
      if (e.pointerType === "touch") return;
      ev = e;
      if (!raf) raf = requestAnimationFrame(function () {
        raf = 0;
        var el = ev.target.closest && ev.target.closest(".ncard, .pros__card, .problem__card, .level, .skygateway__card");
        if (el !== cur) { off(); cur = el; if (el) el.classList.add("t3", "is-t3"); }
        if (!el) return;
        var r = el.getBoundingClientRect(), x = Math.min(1, Math.max(0, (ev.clientX - r.left) / r.width)), y = Math.min(1, Math.max(0, (ev.clientY - r.top) / r.height)), k = r.width > 700 ? 3 : 9;
        el.style.setProperty("--ry", ((x - .5) * k).toFixed(2) + "deg"); el.style.setProperty("--rx", ((.5 - y) * k).toFixed(2) + "deg");
        el.style.setProperty("--mx", (x * 100).toFixed(1) + "%"); el.style.setProperty("--my", (y * 100).toFixed(1) + "%");
      });
    }, { passive: true });
    document.documentElement.addEventListener("pointerleave", off);
  }

  /* ---------- Hero: Idle Loop + Mouse-follow چندلایه ---------- */
  function initHero() {
    if (!FM.isHome) return;
    var stats = document.querySelector("[data-hero-stats]");
    var stage = document.querySelector("[data-hero-stage]");
    var photo = document.querySelector("[data-hero-photo]");
    /* متن و دکمه‌ها از نخستین نقاشی صفحه پیدا هستند؛ هیچ اسکریپتی آن‌ها را پنهان نمی‌کند تا دوباره ظاهر کند */

    /* شمارنده‌ها — در LITE هم باید مقدار نهایی دیده شود */
    document.querySelectorAll("[data-count]").forEach(function (el) {
      var target = +el.dataset.count, suffix = el.dataset.suffix || "";
      if (el.dataset.stat && !target) { var box = el.closest(".hero__stat"); if (box) box.hidden = true; return; }
      var put = function (v) { el.textContent = FM.fa(Math.round(v).toLocaleString("en-US").replace(/,/g, "٬")) + suffix; };
      if (LITE || !("IntersectionObserver" in window)) { put(target); return; }
      var io = new IntersectionObserver(function (es) {
        if (!es[0].isIntersecting) return;
        io.disconnect();
        var t0 = 0;
        requestAnimationFrame(function step(now) {
          t0 = t0 || now;
          var k = Math.min(1, (now - t0) / 1400);
          put(target * (1 - Math.pow(1 - k, 3)));
          if (k < 1) requestAnimationFrame(step);
        });
      });
      io.observe(el);
    });

    if (document.readyState === "complete") initScenes(); else window.addEventListener("load", initScenes);
    initTilt();

    if (LITE) return;

    /* عمق بخش اول: تصویر خلاف جهت ماوس و جعبه‌ها هم‌جهت آن، چند پیکسل جابه‌جا می‌شوند */
    if (stage && matchMedia("(hover: hover) and (min-width: 761px)").matches) {
      var px = 0, py = 0, pend = false;
      stage.addEventListener("pointermove", function (e) {
        px = e.clientX / innerWidth - .5; py = e.clientY / innerHeight - .5;
        if (pend) return;
        pend = true;
        requestAnimationFrame(function () {
          pend = false;
          stage.style.setProperty("--px", px.toFixed(3)); stage.style.setProperty("--py", py.toFixed(3));
        });
      }, { passive: true });
    }

    /* بیرون از دید: همهٔ انیمیشن‌های دائمی بخش اول می‌ایستند تا اسکرول بقیهٔ صفحه سبک باشد */
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(function (es) { stage.classList.toggle("is-off", !es[es.length - 1].isIntersecting); }).observe(stage);
    }

    /* نورافکن فرصت‌ها: برترین ملک‌ها یکی‌یکی بالای ساختمان‌ها ظاهر و پس از چند ثانیه محو می‌شوند (قابل کلیک) */
    var topOf = function (list) {
      return (list || []).filter(function (p) { return p.score != null; }).sort(function (x, y) { return y.score - x.score; }).slice(0, 8);
    };
    var topProps = topOf(FM.data.properties);
    /* با اعمال فیلتر صفحهٔ اصلی، نورافکن هم فقط ملک‌های همان فیلتر را نشان می‌دهد */
    document.addEventListener("fm:filtered", function (e) {
      var list = e.detail && e.detail.items;
      topProps = list ? topOf(list) : topOf(FM.data.properties);
      if (typeof propIdx !== "undefined") propIdx = 0;
      if (typeof live !== "undefined") live.forEach(function (a) { a.classList.remove("is-on"); a.classList.add("is-out"); });
    });
    if (stage) {
      var spots = document.createElement("div");
      spots.className = "hspots";
      stage.appendChild(spots);
      var mobile = matchMedia("(max-width: 760px)").matches;
      /* گوشی: کارت‌های کوچک‌تر و چندتایی هم‌زمان (مثل رایانه)، در جاهایی که روی دکمهٔ دستیار نیفتند */
      var SLOTS = mobile ? [{ r: 30, b: 0, lane: 1 }, { r: 72, b: 0, lane: 2 }]
        : [{ r: 76, b: 30 }, { r: 84, b: 40 }, { r: 75, b: 47 }, { r: 86, b: 24 }];
      if (mobile) spots.classList.add("is-mini");
      var slotIdx = 0, propIdx = 0, paused = false, live = [];
      /* بدون لگ: فقط وقتی بخش اول دیده می‌شود و کاربر بالای صفحه است؛ هم‌زمان حداکثر یک کارت */
      var heroOn = true;
      if ("IntersectionObserver" in window) {
        new IntersectionObserver(function (es) { heroOn = es[0].isIntersecting; }).observe(stage);
      }
      var spawn = function () {
        if (paused || document.hidden || !topProps.length || !heroOn || window.scrollY > 150) return;
        if (live.some(function (x) { return !x.classList.contains("is-out"); })) return;
        /* جایی که هنوز کارت قبلی رویش است رد می‌شود تا دو کارت روی هم نیفتند */
        var si = -1;
        for (var k = 0; k < SLOTS.length; k++) {
          var c = (slotIdx + k) % SLOTS.length;
          if (!live.some(function (x) { return x._slot === c && !x.classList.contains("is-out"); })) { si = c; break; }
        }
        if (si < 0) return;
        slotIdx = si + 1;
        var p = topProps[propIdx++ % topProps.length];
        var slot = SLOTS[si];
        var a = document.createElement("a");
        a.className = "hspot";
        a._slot = si;
        a.dataset.status = p.status;
        a.href = FM.propUrl(p.id);
        a.style.bottom = slot.b + "%";
        a.innerHTML = '<span class="hspot__img"><img src="' + FM.esc(FM.thumb(p.img, 360)) + '" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.src=FM.NOIMG"></span>' +
          '<span class="hspot__txt">' + FM.badge(p) + '<b>' + FM.esc(p.title) + '</b><small>' + FM.esc(p.diffText || p.tag) + '</small></span>' +
          '<span class="hspot__score">' + FM.fa(p.score) + '</span>';
        spots.appendChild(a);
        live.push(a);
        var sr = stage.getBoundingClientRect(), w = a.offsetWidth, h = a.offsetHeight;
        var cx = sr.width * (1 - slot.r / 100), cardY = sr.bottom - sr.height * slot.b / 100, btnB = 0;
        var minL = 8, maxR = sr.width - 8;
        if (slot.lane) {
          /* گوشی: کارت زیر دکمه‌ها، روی عکس */
          heroBtns.forEach(function (b) { var r = b.getBoundingClientRect(); if (r.height) btnB = Math.max(btnB, r.bottom); });
          cardY = Math.max(btnB + 8 + h, Math.min(sr.bottom - 26, btnB + 8 + h + 40));
          if (slot.lane === 1) minL = sr.width / 2 + 4; else maxR = sr.width / 2 - 4;
        }
        var left = Math.min(Math.max(cx - w / 2, minL), maxR - w);
        if (slot.lane === 1 && left < minL) {
          /* گوشی باریک: دو کارت کنار هم جا نمی‌شوند؛ کارت راست یک ردیف بالاتر، وگرنه این نوبت نمایش داده نمی‌شود */
          cardY -= h + 8;
          if (cardY - h < btnB + 6) { a.remove(); live = live.filter(function (x) { return x !== a; }); return; }
          left = Math.min(Math.max(cx - w / 2, 8), maxR - w);
        }
        a.style.bottom = Math.round(sr.bottom - cardY) + "px";
        a.style.left = left + "px";
        a.style.setProperty("--fx", "0px");
        a.style.setProperty("--fy", "26px");
        setTimeout(function () { a.classList.add("is-on"); }, 30);
        setTimeout(function () {
          a.classList.remove("is-on"); a.classList.add("is-out");
          setTimeout(function () { a.remove(); live = live.filter(function (x) { return x !== a; }); }, 700);
        }, mobile ? 5000 : 5600);
      };
      var heroBtns = Array.prototype.slice.call(document.querySelectorAll("[data-hero] .hero__content .btn"));
      spots.addEventListener("pointerenter", function () { paused = true; });
      spots.addEventListener("pointerleave", function () { paused = false; });
      setTimeout(function () { spawn(); setTimeout(spawn, 900); }, LITE ? 300 : 2400);
      setInterval(spawn, mobile ? 1900 : 2600);
    }
    /* اسکرول: عکس کمی آهسته‌تر حرکت می‌کند و متن محو می‌شود */
    var hero = document.querySelector("[data-hero]"), txt = hero.querySelector(".hero__content"), moving = false;
    function parallax() {
      moving = false;
      var h = hero.offsetHeight || 1, k = Math.min(1, Math.max(0, window.scrollY / h));
      stage.style.setProperty("--sy", (-6 * k).toFixed(2) + "%");
      txt.style.opacity = k ? (1 - k).toFixed(3) : "";
      txt.style.translate = k ? "0 " + (-120 * k).toFixed(1) + "px" : "";
      if (stats) stats.style.opacity = k ? (1 - k).toFixed(3) : "";
    }
    window.addEventListener("scroll", function () {
      if (moving || window.scrollY > innerHeight * 2) return;
      moving = true; requestAnimationFrame(parallax);
    }, { passive: true });
  }

  /* ---------- قفل/رهاسازی اسکرول ---------- */
  function initLock() {
    if (!FM.isHome) return;
    var btn = document.getElementById("lockToggle");
    if (!btn) return;
    var locked = false;
    btn.addEventListener("click", function () {
      locked = !locked;
      btn.setAttribute("aria-pressed", String(locked));
      btn.classList.toggle("is-locked", locked);
      if (locked) FM.stopScroll(); else FM.startScroll();
    });
    /* نمایش فقط وقتی ویترین در دید است — بررسی در اسکرول/لود/تغییر اندازه */
    var goldenEl = document.getElementById("golden");
    var lockChecking = false;
    function checkLock() {
      if (!goldenEl) return;
      var r = goldenEl.getBoundingClientRect();
      var inView = r.top < innerHeight * 0.8 && r.bottom > 0;
      if (inView && btn.hidden) { btn.hidden = false; FM.enter(btn, { opacity: 0 }, { ms: 450 }); }
      else if (!inView && !btn.hidden && !lockChecking) {
        lockChecking = true;
        FM.leave(btn, { opacity: 0 }, 300, function () { btn.hidden = true; lockChecking = false; });
      }
    }
    var lockTick = false;
    window.addEventListener("scroll", function () {
      if (lockTick) return;
      lockTick = true;
      requestAnimationFrame(function () { lockTick = false; checkLock(); });
    }, { passive: true });
    window.addEventListener("resize", checkLock);
    window.addEventListener("load", checkLock);
    /* بعد از Intro هم یک بار بررسی شود */
    setTimeout(checkLock, 600);
    setTimeout(checkLock, 3600);
  }

  /* ---------- بازگشت به ابتدا ---------- */
  function initToTop() {
    var btn = document.getElementById("toTop");
    if (!btn) return;
    btn.addEventListener("click", function () { FM.scrollToEl(0); });
    window.addEventListener("scroll", function () {
      var show = window.scrollY > 700;
      if (show && btn.hidden) { btn.hidden = false; FM.enter(btn, { opacity: 0 }, { ms: 350 }); }
      else if (!show && !btn.hidden) btn.hidden = true;
    }, { passive: true });
  }

  /* اشتراک‌گذاری: FM.share و دکمه‌های [data-share] در data.js و share-kit.js (پنجرهٔ پیوند و پوستر) */
  FM.toast = function (msg) {
    var t = document.createElement("div");
    t.className = "fm-toast";
    t.textContent = msg;
    document.body.appendChild(t);
    setTimeout(function () { t.classList.add("is-on"); }, 10);
    setTimeout(function () { t.classList.remove("is-on"); setTimeout(function () { t.remove(); }, 400); }, 2400);
  };


  /* ---------- Reveal و split عمومی ---------- */
  FM.splitWords = function (el) {
    var spans = [];
    Array.prototype.slice.call(el.childNodes).forEach(function (node) {
      var words = node.textContent.trim().split(/\s+/).filter(Boolean);
      if (!words.length) { el.appendChild(node.cloneNode(true)); return; }
      words.forEach(function (w) {
        var s = document.createElement("span");
        s.className = "w";
        if (node.nodeType === 1) { var inner = node.cloneNode(false); inner.textContent = w; s.appendChild(inner); }
        else s.textContent = w;
        spans.push(s);
      });
    });
    el.textContent = "";
    spans.forEach(function (s) { el.appendChild(s); el.appendChild(document.createTextNode(" ")); });
    return spans;
  };
  function initReveals() {
    document.querySelectorAll("[data-reveal]").forEach(function (el) {
      FM.reveal(el, el, { opacity: 0, transform: "translateY(34px)" }, { ms: 800 });
    });
    document.querySelectorAll("[data-split]").forEach(function (el) {
      FM.reveal(el, FM.splitWords(el), { opacity: 0, transform: "translateY(60%)" }, { ms: 700, stagger: 45 });
    });
  }

  /* ---------- دکمه‌ها ---------- */
  function initButtons() {
    document.querySelectorAll(".btn").forEach(function (btn) {
      btn.addEventListener("click", function () {
        btn.classList.remove("is-pressed");
        void btn.offsetWidth;
        btn.classList.add("is-pressed");
      });
    });
  }

  /* برگشت از صفحهٔ فرعی (ملک، اشتراک و …): به همان نقطه‌ای از صفحه که کاربر از آن رفته بود */
  function restoreBackY(y) {
    if (!FM.backNav || y < 40) return;
    var touched = false;
    var stop = function () { touched = true; };
    ["wheel", "touchstart", "keydown", "mousedown"].forEach(function (ev) { window.addEventListener(ev, stop, { once: true, passive: true }); });
    var go = function () {
      if (touched || Math.abs(window.scrollY - y) < 4) return;
      window.scrollTo(0, y);
    };
    go();
    /* محتوای دیررس (نتیجهٔ فیلترِ برگشته، تصاویر) ارتفاع صفحه را عوض می‌کند؛ چند بار دیگر هم تنظیم شود */
    document.addEventListener("fm:filtered", function () { setTimeout(go, 80); }, { once: true });
    if (document.readyState !== "complete") window.addEventListener("load", function () { setTimeout(go, 80); });
    setTimeout(go, 700);
    setTimeout(go, 1600);
    setTimeout(function () { touched = true; }, 4000);
  }

  function boot() {
    var backY = 0;
    try { backY = parseInt(sessionStorage.getItem("fmScroll:" + location.pathname) || "0", 10) || 0; } catch (e) {}
    initNav();
    initMenu();
    initHero();
    initLock();
    initToTop();
    initReveals();
    initButtons();
    if (FM.backNav && backY >= 40) restoreBackY(backY);
    else if (location.hash.length > 1) {
      var t = document.getElementById(decodeURIComponent(location.hash.slice(1)));
      if (t) setTimeout(function () { FM.scrollToEl(t, { immediate: true }); }, 80);
    }
  }

  boot();

  /* نصب روی صفحهٔ گوشی (PWA): اندروید با دکمهٔ نصب خود مرورگر، آیفون با راهنمای «Add to Home Screen»؛
     بعد از ۲۵ ثانیه ماندن در سایت، و اگر کاربر «بعداً» زد تا ۱۴ روز دوباره نمی‌آید */
  (function installHint() {
    var KEY = "fmInstallLater", standalone = matchMedia("(display-mode: standalone)").matches || navigator.standalone;
    if (standalone || !matchMedia("(max-width: 860px)").matches) return;
    try { if (+localStorage.getItem(KEY) > Date.now()) return; } catch (e) {}
    var deferred = null, ios = /iphone|ipad|ipod/i.test(navigator.userAgent) && !/crios|fxios/i.test(navigator.userAgent);
    addEventListener("beforeinstallprompt", function (e) { e.preventDefault(); deferred = e; });
    setTimeout(function () {
      if (!deferred && !ios) return;
      var b = document.createElement("div");
      b.className = "ihint";
      b.innerHTML = '<img src="/assets/img/icon-192.png" alt=""><div><b>فرصت ملک روی صفحهٔ گوشی</b><small>' +
        (deferred ? "با یک لمس، بدون بازار و گوگل‌پلی، مثل یک برنامه باز شود." : "در سافاری دکمهٔ اشتراک <bdi>⬆︎</bdi> را بزنید و «Add to Home Screen» را انتخاب کنید.") +
        '</small></div><div class="ihint__acts">' + (deferred ? '<button type="button" class="btn btn--gold" data-i="ok">نصب</button>' : "") + '<button type="button" class="ihint__later" data-i="later">بعداً</button></div>';
      document.body.appendChild(b);
      requestAnimationFrame(function () { b.classList.add("is-on"); });
      b.addEventListener("click", function (e) {
        var a = e.target.closest("[data-i]"); if (!a) return;
        if (a.dataset.i === "ok" && deferred) { deferred.prompt(); deferred = null; }
        try { localStorage.setItem(KEY, String(Date.now() + 14 * 864e5)); } catch (err) {}
        b.classList.remove("is-on"); setTimeout(function () { b.remove(); }, 400);
      });
    }, 25000);
  })();

  /* پیش‌واکشی برای مرورگرهایی که Speculation Rules ندارند (سافاری، فایرفاکس):
     - با نزدیک شدن نشانگر (۶۵ میلی‌ثانیه) یا لمس یک پیوند داخلی، همان صفحه پیش‌واکشی می‌شود
     - در زمان بیکاری بعد از بار کامل، صفحهٔ «قیمت از دید آسمان» و اسکریپت‌هایش آماده می‌شوند */
  (function prefetchFallback() {
    if (HTMLScriptElement.supports && HTMLScriptElement.supports("speculationrules")) return;
    var conn = navigator.connection;
    if (conn && (conn.saveData || /2g/.test(conn.effectiveType || ""))) return;   // اینترنت کند یا صرفه‌جویی داده: نه
    var done = {};
    function pf(url) {
      if (done[url]) return; done[url] = 1;
      var l = document.createElement("link"); l.rel = "prefetch"; l.href = url; document.head.appendChild(l);
    }
    function internal(a) { return a && a.origin === location.origin && /^\/(ad\/|sky\.html|app\.html|account\.html)/.test(a.pathname) && a.pathname !== location.pathname; }
    var t = null;
    document.addEventListener("pointerover", function (e) {
      var a = e.target.closest && e.target.closest("a[href]"); if (!internal(a)) return;
      clearTimeout(t); t = setTimeout(function () { pf(a.pathname + a.search); }, 65);
    }, { passive: true });
    document.addEventListener("pointerout", function () { clearTimeout(t); }, { passive: true });
    document.addEventListener("touchstart", function (e) {
      var a = e.target.closest && e.target.closest("a[href]"); if (internal(a)) pf(a.pathname + a.search);
    }, { passive: true });
  })();

  /* گرم کردن «قیمت از دید آسمان» برای همهٔ مرورگرها: بعد از بار شدن صفحه و در زمان بیکاری، فایل‌های سنگین آن
     (کرهٔ سه‌بعدی، بافت زمین، نقشهٔ زندهٔ داخل صفحه و اسکریپت‌هایش) با اولویت پایین در کش مرورگر گذاشته می‌شوند تا با کلیک فوراً باز شود.
     با موس روی پیوند یا لمس آن، خود صفحه هم فوراً گرفته می‌شود. */
  (function warmSky() {
    var conn = navigator.connection;
    if (conn && (conn.saveData || /2g/.test(conn.effectiveType || ""))) return;
    if (location.pathname === "/sky.html") return;
    var tag = ((document.querySelector('script[src*="/assets/site/js/app.js"]') || {}).src || "").split("?v=")[1] || "";
    var v = tag ? "?v=" + tag : "";
    var dark = document.documentElement.getAttribute("data-theme") !== "light";
    var tone = dark ? "night" : "day";
    var done = {};
    function pf(url, as) {
      if (done[url]) return; done[url] = 1;
      var l = document.createElement("link"); l.rel = "prefetch"; l.href = url; if (as) l.as = as; document.head.appendChild(l);
    }
    var SKY = ["/sky.html", "/assets/site/js/sky.js" + v, "/assets/site/css/pages.css" + v,
      "/assets/vendor/globe/earth-" + tone + ".webp", "/assets/vendor/globe/iran-" + tone + ".webp",
      "/assets/vendor/leaflet/leaflet.js" + v, "/assets/vendor/leaflet/leaflet.css" + v];
    function warm() { SKY.forEach(function (u) { pf(u); }); }
    // پیش‌واکشی خودکار حذف شد (بار اضافه روی سرور با هر بازدید)؛ فقط با نیت کاربر
    // نیت کاربر: موس یا لمس روی هر پیوند به آسمان ← همان لحظه
    function intent(e) { var a = e.target.closest && e.target.closest('a[href*="sky.html"]'); if (a) warm(); }
    document.addEventListener("pointerover", intent, { passive: true });
    document.addEventListener("touchstart", intent, { passive: true });
  })();
})();
