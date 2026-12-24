/* کرهٔ زمین کادر زنده: بدون هیچ کتابخانه‌ای (WebGL خام، حدود ۵ کیلوبایت فشرده) تا روی اینترنت کند هم زود بیاید.
   کره با یک سایه‌زن روی یک مستطیل کشیده می‌شود (برخورد پرتو با کره)، پس لبه‌اش همیشه صاف است.
   بافت سبک کل زمین اول می‌آید و جزئیات خاورمیانه (برش iran-*.webp) بعد رویش می‌نشیند.
   مرز ایران، شهرها و حلقه‌ها روی بوم دوبعدی بالای کره رسم می‌شوند.
   focus(): دوربین به شهرهای انتخابی پرواز می‌کند و پس از رسیدن onArrive صدا زده می‌شود. */
const D = Math.PI / 180;
// مرز ایران (داده‌های Natural Earth، مالکیت عمومی): طول و عرض ×۱۰
const IRAN = [539,373,546,374,549,378,554,380,562,381,564,382,572,382,573,381,574,380,580,378,583,377,588,377,593,375,595,372,600,370,603,366,611,366,612,362,612,360,612,359,613,355,611,353,612,351,611,349,610,346,607,345,609,343,606,343,605,341,605,336,609,335,606,331,608,322,608,315,617,314,618,313,618,309,608,299,613,294,616,288,619,286,624,284,626,282,628,282,628,275,628,273,633,272,633,271,632,267,624,266,622,264,618,262,618,258,617,258,616,252,614,251,607,253,605,254,604,253,596,254,595,255,590,254,588,256,582,256,579,257,578,256,573,258,571,264,570,268,567,271,564,272,561,271,556,270,554,268,553,268,548,265,542,267,537,267,535,269,527,273,525,276,520,278,515,279,513,281,511,287,508,289,509,291,507,292,506,294,502,299,501,302,496,300,490,303,490,304,492,304,492,305,490,305,490,304,489,303,489,301,485,300,484,300,483,303,480,305,480,310,477,310,477,314,478,318,474,324,471,325,464,329,461,330,462,332,460,334,459,335,459,336,457,336,454,340,455,342,454,344,455,346,456,346,457,348,461,351,461,353,460,355,460,357,463,358,458,358,454,360,452,364,450,365,450,367,449,368,448,371,448,373,446,374,446,377,442,379,444,383,443,384,443,388,442,389,442,391,440,394,444,394,445,397,446,398,448,396,451,393,455,390,462,389,466,389,475,395,480,397,483,394,481,393,483,390,480,389,480,388,486,384,489,384,490,379,491,377,494,375,501,374,505,370,511,367,518,366,522,366,538,369,539,369,537,368,540,368,540,370,539,373];

const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const norm = (a) => { const l = Math.hypot(...a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
const mix = (a, b, k) => norm([a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k]);
export function vec(lat, lng) {
  const c = Math.cos(lat * D);
  return [c * Math.cos(lng * D), Math.sin(lat * D), -c * Math.sin(lng * D)];
}
const ease = (t) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);

const VS = "attribute vec2 p; varying vec2 q; void main(){ q = p; gl_Position = vec4(p, 0., 1.); }";
const FS = `precision highp float;
varying vec2 q;
uniform sampler2D base, fine;
uniform vec3 eye, F, R, U, glow;
uniform vec2 tn;
uniform float px, day, hasFine;
const float PI = 3.14159265;
void main(){
  vec3 rd = normalize(F + R * q.x * tn.x + U * q.y * tn.y);
  float b = dot(eye, rd), miss = sqrt(max(dot(eye, eye) - b * b, 0.));
  // جو بیرون کره: درخشش نرم که سمت نور پررنگ‌تر است
  vec3 near = normalize(eye - rd * b);
  float side = .55 + .45 * dot(near, normalize(U * .7 - R * .7));
  float halo = exp(-max(miss - 1., 0.) * 15.) * (.35 + .65 * side);
  halo *= smoothstep(1.32, 1.05, miss);
  vec4 col = vec4(glow * halo * mix(.85, .7, day), halo * mix(.55, .75, day));
  float cover = smoothstep(1. + px, 1. - px, miss);
  if (cover > 0.) {
    float d = 1. - miss * miss;
    vec3 n = normalize(eye + rd * (-b - sqrt(max(d, 0.))));
    float lat = asin(clamp(n.y, -1., 1.)), lng = atan(-n.z, n.x);
    vec3 c = texture2D(base, vec2(lng / (2. * PI) + .5, .5 - lat / PI)).rgb;
    vec2 f = vec2((lng / PI * 180. - 10.) / 90., 1. - lat / PI * 180. / 60.);
    vec2 e = smoothstep(vec2(0.), vec2(.09), f) * smoothstep(vec2(0.), vec2(.09), 1. - f);
    c = mix(c, texture2D(fine, clamp(f, 0., 1.)).rgb, e.x * e.y * hasFine);
    vec3 L = normalize(-F * 1.1 + U * .75 - R * .7);
    float lit = max(dot(n, L), 0.), rim = pow(1. - max(dot(n, -rd), 0.), 2.6);
    float sea = smoothstep(.02, .14, c.b - max(c.r, c.g) * .92);
    vec3 H = normalize(L - rd);
    vec3 dayC = c * (.42 + 1.05 * lit) + vec3(1., .96, .86) * pow(max(dot(n, H), 0.), 42.) * .38 * sea + vec3(.5, .76, 1.) * rim * .75;
    float lamp = smoothstep(.16, .75, max(c.r, c.g));
    vec3 nightC = c * (.75 + .75 * lit) + vec3(1., .72, .36) * lamp * .55 + vec3(.05, .11, .15) * lit * .55 + glow * rim * .8;
    col = mix(col, vec4(mix(nightC, dayC, day), 1.), cover);
  }
  gl_FragColor = col;
}`;

const loadImg = (src) => new Promise((ok, no) => { const i = new Image(); i.decoding = "async"; i.onload = () => ok(i); i.onerror = () => no(new Error("texture")); i.src = src; });

export async function mountGlobe(host, { cities = [], day = false, onPick, onArrive, lite = false } = {}) {
  const tone = day ? "day" : "night", dir0 = "/assets/vendor/globe/";
  const el = document.createElement("canvas"), over = document.createElement("canvas");
  const gl = el.getContext("webgl", { alpha: true, premultipliedAlpha: true, antialias: false, powerPreference: "low-power" });
  if (!gl) throw new Error("webgl");
  const baseImg = await loadImg(`${dir0}earth-${tone}.webp`);
  let fineImg = null, u = {};
  const upload = (unit, img) => {
    gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
    [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]].forEach(([k, v]) => gl.texParameteri(gl.TEXTURE_2D, k, v));
    if (img) gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, img);
    else gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, 1, 1, 0, gl.RGB, gl.UNSIGNED_BYTE, new Uint8Array(3));
  };
  const setup = () => {
    const pr = gl.createProgram();
    [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, FS]].forEach(([t, src]) => { const s = gl.createShader(t); gl.shaderSource(s, src); gl.compileShader(s); gl.attachShader(pr, s); });
    gl.linkProgram(pr);
    if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) throw new Error("shader " + gl.getProgramInfoLog(pr));
    gl.useProgram(pr);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    const a = gl.getAttribLocation(pr, "p"); gl.enableVertexAttribArray(a); gl.vertexAttribPointer(a, 2, gl.FLOAT, false, 0, 0);
    u = {}; ["base", "fine", "eye", "F", "R", "U", "glow", "tn", "px", "day", "hasFine"].forEach((n) => { u[n] = gl.getUniformLocation(pr, n); });
    upload(0, baseImg); upload(1, fineImg);
    gl.uniform1i(u.base, 0); gl.uniform1i(u.fine, 1);
    gl.uniform1f(u.day, day ? 1 : 0); gl.uniform1f(u.hasFine, fineImg ? 1 : 0);
    gl.uniform3fv(u.glow, day ? [0.56, 0.8, 1] : [0.3, 0.86, 0.62]);
  };
  setup();
  let lost = false, dirty = true;
  el.addEventListener("webglcontextlost", (e) => { e.preventDefault(); lost = true; });
  el.addEventListener("webglcontextrestored", () => { setup(); size(); lost = false; });
  loadImg(`${dir0}iran-${tone}.webp`).then((i) => { fineImg = i; if (lost) return; upload(1, i); gl.uniform1f(u.hasFine, 1); dirty = true; }).catch(() => { /* بافت کلی کافی است */ });

  over.className = "globe__over"; host.append(el, over);
  const g = over.getContext("2d");
  const accent = day ? "224,83,31" : "120,240,180";
  const marks = cities.map((c) => ({ c, p: vec(c.lat, c.lng), r: 2 + 2.6 * Math.min(1, Math.sqrt((c.n || 1) / 300)), on: false }));
  const border = []; for (let i = 0; i < IRAN.length; i += 2) border.push(vec(IRAN[i + 1] / 10, IRAN[i] / 10));
  let rings = [];
  // نام شهرها هنگام نزدیک شدن (بزرگ‌نمایی با چرخ موس یا دو انگشت)
  const labels = document.createElement("div");
  labels.className = "globe__labels"; host.appendChild(labels);
  marks.forEach((m) => { m.el = document.createElement("span"); m.el.textContent = m.c.name; labels.appendChild(m.el); });

  const MIN_D = 1.24, MAX_D = 3.4, HOME = 2.95;
  const small = lite || innerWidth < 760, reduced = matchMedia("(prefers-reduced-motion: reduce)").matches;
  let dist = HOME, dir = vec(29, 53), anim = null, drag = null, raf = 0, visible = true, paused = false, dead = false;
  let auto = true, idleFrom = 0, W = 1, H = 1, dpr = 1, tx = 1, ty = 1, F, R, U, eye, last = 0;
  function size() {
    W = host.clientWidth || 1; H = host.clientHeight || 1;
    dpr = Math.min(lite ? 1 : small ? 1.5 : 2, window.devicePixelRatio || 1);
    el.width = over.width = Math.round(W * dpr); el.height = over.height = Math.round(H * dpr);
    gl.viewport(0, 0, el.width, el.height);
    // کره با هاله‌اش همیشه کامل در کادر جا می‌شود (افقی یا عمودی)
    const as = W / H, fit = 1.14 / Math.sqrt(HOME * HOME - 1);
    ty = as < 1 ? fit / as : fit; tx = ty * as; dirty = true;
  }
  size();
  const ro = new ResizeObserver(size); ro.observe(host);
  const io = new IntersectionObserver((es) => { visible = es[es.length - 1].isIntersecting; dirty = true; }); io.observe(host);

  const place = () => { eye = dir.map((v) => v * dist); F = dir.map((v) => -v); R = norm(cross(F, [0, 1, 0])); U = cross(R, F); };
  place();
  // جای هر نقطهٔ روی کره در کادر (null: پشت کره)
  const project = (p) => {
    if (dot(p, eye) < 1.02) return null;
    const v = [p[0] - eye[0], p[1] - eye[1], p[2] - eye[2]], z = dot(v, F);
    return { x: (dot(v, R) / z / tx + 1) / 2 * W, y: (1 - dot(v, U) / z / ty) / 2 * H };
  };
  const inside = (q) => q && q.x > 4 && q.y > 4 && q.x < W - 4 && q.y < H - 4;

  function drawOver(now) {
    g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, W, H);
    // مرز ایران با درخشش
    const pts = border.map(project);
    if (pts.every(Boolean)) {
      g.beginPath(); pts.forEach((p, i) => (i ? g.lineTo(p.x, p.y) : g.moveTo(p.x, p.y))); g.closePath(); g.lineJoin = "round";
      g.fillStyle = `rgba(${accent},${day ? 0.1 : 0.09})`; g.fill();
      [[7, 0.13], [3.4, 0.28], [1.3, 0.95]].forEach(([w, a]) => { g.lineWidth = w; g.strokeStyle = `rgba(${accent},${a})`; g.stroke(); });
    }
    const zoom = Math.min(1.9, Math.max(1, 1 + (2.6 - dist) * 0.6)) * Math.min(1, Math.max(0.55, Math.min(W, H) / 560));
    marks.forEach((m) => {
      const q = m.q = project(m.p); if (!inside(q)) { m.q = null; return; }
      const r = m.r * zoom * (m.on ? 1.5 + 0.3 * Math.sin(now / 380) : 1);
      g.fillStyle = `rgba(${accent},.24)`; g.beginPath(); g.arc(q.x, q.y, r * 2.3, 0, 7); g.fill();
      g.fillStyle = day ? "#fff" : "#eafff4"; g.beginPath(); g.arc(q.x, q.y, r, 0, 7); g.fill();
      if (day) { g.lineWidth = 1.4; g.strokeStyle = `rgba(${accent},1)`; g.stroke(); }
    });
    const k = (now / 1400) % 1;
    rings.forEach((p) => { const q = project(p); if (!q) return; g.lineWidth = 2; g.strokeStyle = `rgba(${accent},${1 - k})`; g.beginPath(); g.arc(q.x, q.y, 10 + 26 * k, 0, 7); g.stroke(); });
    const show = dist < 2.2;
    labels.classList.toggle("is-on", show);
    if (!show) return;
    const placed = [];
    [...marks].sort((a, b) => (b.c.n || 0) - (a.c.n || 0)).forEach((m) => {
      const p = m.q;
      // نام‌ها روی هم نیفتند
      if (!p || placed.some((q) => Math.abs(q.x - p.x) < 70 && Math.abs(q.y - p.y) < 18)) { m.el.style.display = "none"; return; }
      placed.push(p); m.el.style.display = ""; m.el.style.transform = `translate(${p.x.toFixed(1)}px, ${(p.y - 12).toFixed(1)}px) translate(-50%, -100%)`;
    });
  }

  const tick = (now) => {
    raf = requestAnimationFrame(tick);
    if (!visible || paused || lost || document.hidden) return;
    const busy = anim || drag || rings.length;
    if (!busy && !dirty && now - last < (lite ? 60 : 30)) return;   // بی‌کار: نرخ کمتر تا باتری و پردازنده آزاد بماند
    const dt = Math.min(100, now - last); last = now;
    if (anim) {
      const t = Math.min(1, Math.max(0, (now - anim.t0) / anim.ms)), k = ease(t);
      dir = mix(anim.from, anim.to, k); dist = anim.d0 + (anim.d1 - anim.d0) * k;
      if (t >= 1) { const cb = anim.cb; anim = null; cb && cb(); if (dead) return; }
    } else if (auto && !drag && !reduced && now > idleFrom) {
      // آرام دور ایران تاب می‌خورد؛ ایران همیشه جلوی دید می‌ماند
      dir = mix(dir, vec(29 + 4 * Math.sin(now / 11000), 53 + 24 * Math.sin(now / 8000)), Math.min(1, dt / 1400));
    } else if (!busy && !dirty) return;
    dirty = false;
    place();
    gl.uniform3fv(u.eye, eye); gl.uniform3fv(u.F, F); gl.uniform3fv(u.R, R); gl.uniform3fv(u.U, U);
    gl.uniform2f(u.tn, tx, ty); gl.uniform1f(u.px, dist * ty * 1.6 / el.height);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
    drawOver(now);
  };
  raf = requestAnimationFrame(tick);

  // نزدیک‌ترین شهر به نشانگر (تا ۱۸ پیکسل)
  const nearest = (cx, cy) => {
    const r = over.getBoundingClientRect(), x = cx - r.left, y = cy - r.top;
    let best = null, bd = 18 * 18;
    marks.forEach((m) => { if (!m.q) return; const d = (m.q.x - x) ** 2 + (m.q.y - y) ** 2; if (d < bd) { bd = d; best = m; } });
    return best;
  };
  const rest = () => { idleFrom = performance.now() + 3500; dirty = true; };
  const touches = new Map(); let pinch0 = 0, dist0 = 0;
  const span = () => { const [a, b] = [...touches.values()]; return Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY); };
  // کشیدن: چرخاندن؛ لمس نقطه: انتخاب شهر؛ دو انگشت: بزرگ‌نمایی
  over.addEventListener("pointerdown", (e) => {
    drag = { x: e.clientX, y: e.clientY, moved: false }; over.setPointerCapture(e.pointerId);
    if (e.pointerType === "touch") touches.set(e.pointerId, e);
    if (touches.size === 2) { pinch0 = span(); dist0 = dist; drag = null; }
  });
  over.addEventListener("pointermove", (e) => {
    if (touches.has(e.pointerId)) {
      touches.set(e.pointerId, e);
      if (touches.size === 2 && pinch0) { dist = Math.min(MAX_D, Math.max(MIN_D, dist0 * pinch0 / Math.max(1, span()))); auto = false; dirty = true; return; }
    }
    if (!drag) { const m = nearest(e.clientX, e.clientY); over.style.cursor = m ? "pointer" : ""; over.title = m ? m.c.name + " — برای انتخاب بزنید" : ""; return; }
    const dx = e.clientX - drag.x, dy = e.clientY - drag.y;
    if (Math.abs(dx) + Math.abs(dy) > 3) drag.moved = true;
    const sp = 0.005 * (dist - 1.02), lat = Math.max(-72, Math.min(72, Math.asin(dir[1]) / D + dy * sp / D));
    dir = vec(lat, Math.atan2(-dir[2], dir[0]) / D - dx * sp / D);
    drag.x = e.clientX; drag.y = e.clientY; dirty = true;
  });
  over.addEventListener("pointerup", (e) => {
    const moved = !drag || drag.moved; drag = null; rest();
    if (moved || !onPick) return;
    const m = nearest(e.clientX, e.clientY); if (m) onPick(m.c);
  });
  const tEnd = (e) => { touches.delete(e.pointerId); if (touches.size < 2) pinch0 = 0; if (e.type === "pointercancel") { drag = null; rest(); } };
  over.addEventListener("pointerup", tEnd); over.addEventListener("pointercancel", tEnd);
  // چرخ موس؛ در مرز بزرگ‌نمایی، اسکرول صفحه آزاد می‌ماند
  over.addEventListener("wheel", (e) => {
    const nd = Math.min(MAX_D, Math.max(MIN_D, dist * Math.exp(e.deltaY * 0.0012)));
    if (Math.abs(nd - dist) < 1e-4) return;
    e.preventDefault(); anim = null; auto = false;
    if (nd < dist) {   // به سمت نقطهٔ زیر نشانگر
      const r = over.getBoundingClientRect(), x = ((e.clientX - r.left) / W * 2 - 1) * tx, y = (1 - (e.clientY - r.top) / H * 2) * ty;
      const rd = norm(F.map((v, i) => v + R[i] * x + U[i] * y)), b = dot(eye, rd), d = b * b - dist * dist + 1;
      if (d > 0) { const t = -b - Math.sqrt(d); dir = mix(dir, norm(eye.map((v, i) => v + rd[i] * t)), Math.min(0.5, (dist - nd) / (dist - 1) * 0.9)); }
    }
    dist = nd; dirty = true;
  }, { passive: false });

  const fly = (to, d1, ms, cb) => { anim = { from: dir, to, d0: dist, d1, t0: performance.now(), ms: reduced ? 1 : ms, cb }; };
  return {
    focus(points, { zoom = 1.32 } = {}) {
      auto = false;
      marks.forEach((m) => { m.on = points.some((p) => p.id === m.c.id); });
      rings = points.map((p) => vec(p.lat, p.lng));
      const avg = (k) => points.reduce((a, p) => a + p[k], 0) / points.length;
      fly(vec(avg("lat"), avg("lng")), zoom, 1700, () => onArrive && onArrive());
    },
    home() {
      rings = []; marks.forEach((m) => { m.on = false; });
      fly(vec(29, 53), HOME, 1300, () => { auto = true; });
    },
    // پس از جابه‌جایی کادر (تمام صفحه) اندازه و نمایش دوباره سنجیده شود
    refresh() { visible = true; size(); },
    // وقتی نقشه روی کره باز است، کره رسم نمی‌شود
    pause(v) { paused = !!v; dirty = true; },
    destroy() {
      dead = true; cancelAnimationFrame(raf); ro.disconnect(); io.disconnect();
      const x = gl.getExtension("WEBGL_lose_context"); if (x) x.loseContext();
      el.remove(); over.remove(); labels.remove();
    },
  };
}
