/* حالت استفاده از سایت (کلید «رایگان / پولی» در پنل مدیریت). سرور در حالت رایگان کلاس is-free را روی <html> می‌گذارد.
   FW: همان نوشته را در حالت رایگان به زبان «عضویت رایگان» برمی‌گرداند؛ در حالت پولی دست‌نخورده می‌ماند. */
(function () {
  "use strict";
  var root = document.documentElement;
  var RULES = [["ویژهٔ مشترکان", "ویژهٔ اعضا (عضویت رایگان)"], ["برای حفظ انحصار شکارها برای مشترکین", "تا پیش از عضویت"], ["برای مشترکان", "برای اعضا"],
    ["با اشتراک", "با عضویت رایگان"], ["فعال‌سازی اشتراک", "عضویت رایگان"], ["خرید اشتراک", "عضویت رایگان"], ["دیدن اشتراک‌ها", "عضویت رایگان"],
    ["(اشتراک)", "(عضویت رایگان)"], ["ورود و اشتراک", "ورود / عضویت رایگان"], ["پیش از اشتراک", "پیش از عضویت"]];
  window.FMFree = function () { return root.classList.contains("is-free"); };
  window.FW = function (s) {
    if (!window.FMFree()) return s;
    return RULES.reduce(function (t, r) { return t.split(r[0]).join(r[1]); }, String(s));
  };

  /* نوار دعوت برای مهمان: یک بار بسته شود، سه روز دیده نمی‌شود؛ برای عضو اصلاً نمی‌آید (CSS با is-sub پنهانش می‌کند) */
  var KEY = "fmFreeBar", DAYS = 3;
  function closed() { try { return Date.now() - (+localStorage.getItem(KEY) || 0) < DAYS * 864e5; } catch (e) { return false; } }
  function bar() {
    if (window.top !== window.self) return;   // کادر کرهٔ داخل «قیمت از دید آسمان»: خود صفحه نوار را دارد
    if (/^\/ad\//.test(location.pathname)) return;   // صفحهٔ آگهی: قفل‌ها خودشان دعوت می‌کنند و نوار روی قیمت می‌افتاد
    if (!window.FMFree() || root.classList.contains("is-sub") || closed() || document.querySelector(".freebar")) return;
    var d = document.createElement("aside");
    d.className = "freebar"; d.setAttribute("aria-label", "عضویت رایگان");
    d.innerHTML = '<button type="button" class="freebar__x" data-free-x aria-label="بستن">×</button>' +
      "<b>🎁 فعلاً همه‌چیز رایگان است</b><span>با شمارهٔ موبایل عضو شوید تا همهٔ آگهی‌ها، قیمت دقیق و لینک آگهی اصلی برایتان باز شود.</span>" +
      '<a class="freebar__go" href="/account.html?register=1" data-free-join>عضویت رایگان</a>';
    document.body.appendChild(d);
    requestAnimationFrame(function () { requestAnimationFrame(function () { d.classList.add("is-on"); }); });
  }
  document.addEventListener("click", function (e) {
    var x = e.target.closest("[data-free-x]"), j = e.target.closest("[data-free-join]"), b = document.querySelector(".freebar");
    if (x) { try { localStorage.setItem(KEY, String(Date.now())); } catch (er) { /* حالت خصوصی */ } if (b) b.remove(); return; }
    if (j && window.FMJoin) { e.preventDefault(); window.FMJoin(); }
  });
  if (document.body && !/^(account|property)$/.test(document.body.dataset.page || "")) setTimeout(bar, 4000);
})();
