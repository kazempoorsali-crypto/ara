# Performance & Reliability Audit — forsatmelk.ir

Read-only audit of branch `claude/upbeat-franklin-28se6o` at commit `3b92673`. No code or configuration was changed; this file is the only artifact.
Line numbers refer to that commit.

---

## 1. Tech Stack & Architecture Overview

| Area | Finding | Evidence |
|---|---|---|
| Framework | **No web framework.** Pure Python standard library: `http.server.ThreadingHTTPServer` + `BaseHTTPRequestHandler`; one `Handler` class routes everything with `if url.path == ...` chains. | `server/app.py:23`, `server/app.py:164-187` (`BoundedServer`), `server/app.py:591` (`do_GET`), `server/app.py:749` (`do_POST`) |
| Rendering | **Hybrid.** Static HTML files (`index.html`, `app.html`, `property.html`, `sky.html`, `account.html`) are read from disk per request; the server injects JSON boot data (`window.FM_BOOT`), live stats, SEO head/body and a ticker by string replacement, then the browser renders with vanilla JS. No build step, no bundler, no SSR framework. | `server/app.py:621-694` (SITE_PAGES branch), `server/sitepage.py:239-263` (`boot`), `server/sitepage.py:333` (`inject`) |
| Database | **SQLite (single file) with no ORM.** One process-wide `sqlite3` connection, `check_same_thread=False`, guarded by one `threading.RLock`. WAL enabled; no other PRAGMAs. | `server/store.py:76-93`, `server/store.py:96-107` |
| Background work | In-process daemon threads: listing ingestion, valuation loop (spawns a child process per run), alerts (every 10 min), Bale/Telegram long-polling, daily report, reminders, IndexNow (hourly), auto-update (`git fetch` every 3 min, then `os._exit`). | `server/ingest.py:257-292`, `server/alerts.py:200-212`, `server/bale.py:243-280`, `server/seo.py:960-985`, `server/autoupdate.py:59-95` |
| Hosting | Single Ubuntu VPS. Caddy reverse proxy (`reverse_proxy 127.0.0.1:8000`, `lb_try_duration 8s`, `response_header_timeout 40s`) → systemd service running `/usr/bin/python3 server/app.py` as **one process**. | `deploy/Caddyfile.template:8-29`, `deploy/forsatyab.service:1-21`, `deploy/install.sh:11-38` |
| Build / deps | No `package.json`, no Dockerfile, no requirements file. Optional Pillow for WebP. Front-end libraries are vendored: `assets/vendor/fx/gsap.min.js` (72 KB), `ScrollTrigger.min.js` (44 KB), `lenis.min.js`, `assets/vendor/leaflet/*`, `assets/vendor/globe/three.module.min.js` (675 KB). | `deploy/update.sh:16-19` (Pillow), `assets/vendor/` |
| Cache busting | `?v=<git short hash>` rewritten into every asset URL at serve time. | `server/app.py:490-496` (`versioned`), `server/app.py:205` (`VERSION`) |

**Architectural consequence:** one Python process (one GIL) does HTTP serving, JSON serialization, image transcoding, tile/image proxying to foreign hosts, SQLite access through one locked connection, and background jobs. Every slow part competes with page requests.

---

## 2. Server / SSR / API & Database Bottlenecks (Root Cause of Timeouts)

### 2.1 One shared SQLite connection behind one global lock (all requests serialized)
- `server/store.py:79` creates a single `sqlite3.connect(..., check_same_thread=False, timeout=30)`; `server/store.py:81` creates one `threading.RLock`.
- **Every** read (`q`, `server/store.py:96-100`) and write (`x`, `server/store.py:102-107`) takes that lock **and holds it while `fetchall()` materializes the whole result**.
- Up to **160** concurrent handler threads are allowed (`server/app.py:171`, `ARA_MAX_CONN` default 160), but they all queue on this one lock. A single slow query blocks every other page, API call, image and tile request that touches the DB.
- `timeout=30` (`server/store.py:79`) is SQLite's busy timeout: if the valuation child process (separate connection) holds the write lock, a main-process `x()` call can wait **up to 30 s while still holding the global RLock**, freezing all readers in the process. That matches the "sometimes it never loads" symptom (Caddy gives up after `response_header_timeout 40s`, `deploy/Caddyfile.template:25`).
- Many modules take `store.lock` directly for multi-statement work: `server/valuation.py:442`, `886`, `890`; `server/ingest.py:92`, `117`; `server/districts.py:129`, `191`; `server/analytics.py:100`; `server/seo.py:637`.

### 2.2 Missing SQLite tuning (an unused optimized helper exists)
- `server/store.py:84` sets only `PRAGMA journal_mode=WAL`. With WAL and the default `synchronous=FULL`, **every commit fsyncs**.
- An unused helper `get_optimized_db` (`server/app.py:26-35`) shows the intended settings (`synchronous=NORMAL`, `cache_size=-64000`), but nothing calls it (`grep get_optimized_db` finds only its definition).

### 2.3 Writes with a commit (fsync) on hot paths
- Every page view inserts into `visits` and commits: `server/analytics.py:128-130` (called from `POST /api/t`, `server/app.py:753-760`).
- `log_request` does **two** commits per call (INSERT, then a `DELETE ... WHERE at < now-7d` that runs every time): `server/store.py:398-400`. It is called for every ingestion request and every OTP send (`server/billing.py:223`, `231`).
- `queue_recheck` rewrites a JSON settings row on ad page views: `server/app.py:1053-1060`, called from `listing_payload` (`server/app.py:1088-1089`).

### 2.4 Heavy per-request queries without suitable indexes
Existing indexes on `listings` are only `ix_l_city(city_key, vertical, deal)`, `ix_l_seen(first_seen)`, `ix_l_detail(detail_at)` (`server/store.py:30-32`) and `ix_l_score(score)` (`server/store.py:92`). There is **no index** on `status`, `hidden`, `label`, `excluded`, `province`, `district`, `source`, `last_seen`, `price_drop`, `lat`, on the `market` table (`server/store.py:42`), or on `payments(phone)` / `user_sessions(phone)` (`server/store.py:45-49`).

| Query | Location | Why it is slow |
|---|---|---|
| `/api/listings` → `store.search` runs **3 queries**: page `SELECT *`, a full `COUNT(*)`, and up to **3000 map points** | `server/store.py:324`, `325`, `328-329` | Points are returned **by default** unless the client sends `points=0` (`server/store.py:328`). `COUNT(*)` re-scans the same filter. All three run under the global lock. |
| Free-text and amenity filters use leading-wildcard `LIKE` on `title`, `description`, `district`, `amenities`, `feat` | `server/store.py:282-283`, `297-299`, `302-304`, `309-311` | `LIKE '%x%'` cannot use an index → full table scan with `REPLACE(...)` per row (`server/store.py:298`). |
| District filter does `SELECT DISTINCT district FROM listings` before the real query | `server/store.py:289-290` | Extra full scan per request with a district filter. |
| Sort `drop_new` uses a correlated subquery per row | `server/store.py:320` | `(SELECT MAX(at) FROM price_history WHERE listing_id = listings.id)` evaluated for every matching row before `LIMIT`. Used by the home page "تازه ارزان‌شده‌ها" (`assets/site/js/gallery.js` `DROPQ`, `sort: "drop_new"`). |
| `drop_info` adds one `price_history` query **per item** (N+1) | `server/store.py:330-332`, `335-342` | Home "drops" request asks for 12 items with `drop_info: 1` → 12 extra queries under the lock. |
| `stats()` aggregates the whole `listings` table (≥11 `SUM`s), then a `GROUP BY city_key`, then all `market` rows | `server/store.py:348-366` | Called twice when the home cache is cold (`server/sitepage.py:128` and again inside `regions()` at `server/sitepage.py:55`), and **uncached** from `seo._fill` (`server/seo.py:751-753`) on every guide/article page whose text contains `__` placeholders. |
| `/api/config` runs `SELECT MAX(last_seen) FROM listings WHERE source IN (...)` | `server/app.py:324` (in `public_config`, served uncached at `server/app.py:1124-1125`) | Full scan (no index on `source`/`last_seen`) on **every page load** (`assets/site/js/api.js:35`, `assets/js/api.js:22`) and every 60 s per open `app.html` tab (`assets/js/app.js:1016-1029`). |
| Ad page (`/ad/<id>`) → `listing_payload` → `similar()` runs up to **3** `store.search` calls | `server/app.py:1073-1095`, `server/app.py:1101-1112` | Each `search` here is `_lite`, but each district-filtered one still does the `SELECT DISTINCT district` scan. |
| `recheck_by_image` (on any image 404) | `server/app.py:1062-1071` | `images LIKE '%name%' OR image LIKE '%name%'` over all active listings (full scan, JSON text column). |

### 2.5 Valuation and ingestion load
- `value_loop` recomputes every 5–10 minutes while ingestion is active and **immediately after every restart** (`or not last`): `server/ingest.py:283-290`. Auto-update restarts the process after each deploy (`server/autoupdate.py:59-67`, `79-82`).
- The recompute runs in a spawned child process (`server/ingest.py:266-274`) but loads **all active listings with `SELECT *`** (`server/valuation.py:431`, `461`) and writes back in 400-row batches (`server/valuation.py:441-444`, `885-889`), plus `DELETE FROM market` and a full re-insert (`server/valuation.py:890-893`). During those write batches, main-process writes wait on SQLite's busy timeout while holding the global lock (see 2.1).
- If spawning fails, it falls back to **in-process** recompute (`server/ingest.py:275-277`), i.e. heavy CPU on the web server's GIL.

### 2.6 Synchronous outbound HTTP on request threads (long timeouts, retries)
| Call | Location | Worst case per request |
|---|---|---|
| Map tile proxy, cache miss | `server/app.py:822-840`, `844-877` | up to **3 sources × 2 proxy routes × 6 s ≈ 36 s** (`timeout=6`, `server/app.py:864`). A source is skipped only after **4** consecutive failures (`server/app.py:872-874`), so every cold tile after a restart pays the full cost again (`TILE_HEALTH` is in memory, `server/app.py:144`). A map view needs dozens of tiles. |
| Listing image proxy, cache miss | `server/app.py:887-929` | `timeout=15` (`server/app.py:905`) × up to 2 proxy routes ≈ **30 s**; home page cards and the "drops" strip all go through `/img?u=`. |
| Image transcode to WebP with Pillow on the request thread | `server/app.py:934-951` | CPU-bound, holds GIL portions; two transcodes possible per image. |
| `prune_imgcache` every 200 image writes | `server/app.py:810-820`, called at `server/app.py:922` | Lists **and stats every file** in a cache capped at 1.5 GB, synchronously on the request thread. |

### 2.7 Memory / cold caches
- All caches are per-process dicts: `_CACHE` (`server/sitepage.py:99-119`), `SITEMAP`/`LLMS` (`server/app.py:188-189`), `TILE_HEALTH` (`server/app.py:144`). They are emptied on every restart, so the first requests after each auto-update rebuild them **synchronously** (`server/sitepage.py:117-119`).
- `_CACHE` has no size bound (keys like `top`, `top-sub`, `common` are few, so growth is limited; noted for completeness).

---

## 3. External Dependencies & Iran Network Compatibility (Blocking Requests)

### 3.1 Loaded by the visitor's browser
| URL | Where | Risk |
|---|---|---|
| None from HTML `<script>`/`<link>`; no Google Fonts; fonts are local (`/assets/fonts/Vazirmatn-Variable.woff2`, `index.html:36`) | `grep` of `src=`/`href=` with `https://` in `*.html` returns nothing | ✅ Good |
| No external CSS `@import`/`url()` | `assets/site/css/*.css`, `assets/css/*.css` | ✅ Good |
| `https://tile.openstreetmap.org/...` and `https://server.arcgisonline.com/...` | `assets/js/ui.js:304-305` | Used **only** when `DataLayer.server` is false (offline/sample mode); otherwise tiles go through `/tiles/...`. Low risk in production. |
| Video iframe: `https://www.aparat.com/...` (Iranian, OK) or `https://www.youtube-nocookie.com/embed/...` | `server/sitepage.py:288-303` | YouTube is filtered in Iran; if an admin sets a YouTube URL, that iframe will hang for Iranian users. |

### 3.2 Fetched by the server (each one can block a request thread or a worker)
| URL | Where | Iran risk |
|---|---|---|
| `https://tile.openstreetmap.org`, `https://{a,b,c}.tile.openstreetmap.fr`, `https://tile.openstreetmap.de` | `server/app.py:136-139` | International; slow/unstable from Iranian datacenters. |
| `https://mt{n}.google.com/vt/lyrs=s...` | `server/app.py:140` | **Google is filtered in Iran** → guaranteed timeouts (6 s each) until marked unhealthy. |
| `https://server.arcgisonline.com/...`, `https://tiles.maps.eox.at/...` | `server/app.py:141-142` | International; slow. |
| Divar/Sheypoor image CDNs (`divarcdn.com`, `sheypoor.com`) | `server/app.py:887-905` | Domestic, usually OK; 15 s timeout. |
| `https://api.divar.ir`, `https://divar-mcp.mmdju2.workers.dev/mcp` | `server/divar_client.py:26-27` | `workers.dev` (Cloudflare) is often blocked/throttled in Iran. Background ingestion, not page render. |
| `https://www.sheypoor.com/api/v10.0.0`, `https://sheypoor-mcp.farhamaghdasi.workers.dev/` | `server/sheypoor_client.py:21-22` | Same `workers.dev` concern (background). |
| `https://nominatim.openstreetmap.org/search` | `server/districts.py:293-303` | International; background geocoding. |
| `https://api.indexnow.org/indexnow` | `server/seo.py:975-976` | International, hourly background, `timeout=20`. |
| Telegram API / relay (`api.telegram.org`, Cloudflare Worker, `script.google.com`) | `server/bale.py:315-319` | Filtered; background long-poll threads. |
| Bale API (`tapi.bale.ai`), Bezan (`bezanbecard.ir`), Zarinpal/IDPay, SMS providers | `server/bale.py:39`, `server/billing.py:45`, `100`, `145`, `392`, `402`, `436` | Mostly domestic; called synchronously on payment-start / OTP request paths (`server/billing.py:392-436`) with 15–20 s timeouts (`server/billing.py:145`). |

---

## 4. Subpage Hanging / Routing / Hydration Bugs

| Finding | Evidence | Effect |
|---|---|---|
| **No timeout / `AbortController` on any `fetch`** | `assets/site/js/api.js:26-27` (`get`/`post`), `assets/js/api.js:22-28`, `241`, `258`; `grep AbortController` → no matches | When the backend stalls (Section 2), spinners/skeletons stay forever; the user sees a "hanging" subpage. |
| Startup **waterfall** in `app.html` | `assets/js/api.js:20-29`: `await config` → `await stats` → `await me`, sequentially | Three serial round-trips (each hitting the global DB lock) before the app renders search/market/support subpages. |
| Polling every 60 s per open tab | `assets/js/app.js:1016-1030` (`/api/stats` + uncached `/api/config`) | Steady background load proportional to open tabs. |
| Home prefetches the entire Sky/App bundle on fast desktops | `assets/site/js/app.js:838-848` (prefetch of `three.module.min.js` 675 KB, globe images, `/app.html?embed=1`, and the full `assets/js/*` stack 8 s after load) | Every desktop visitor issues ~20 extra requests to the same single-process server. |
| `speculationrules` prerender of `/ad/*` and `/sky.html` (eagerness `moderate`) plus prefetch of `/app.html`, `/account.html` | `index.html:39-48` | Hovering cards triggers full server renders of ad pages (`listing_payload` + `similar()` + SEO), multiplying DB work. |
| Ad page HTML is never cacheable | `server/app.py:694`, `717` (`cache="private, no-cache"`) | Each back/forward or prerender rebuilds the page server-side. |
| Short client restart window after each deploy | `server/autoupdate.py:59-67` (`sleep(3)` then `os._exit(0)`), `deploy/update.sh:21` (`RestartSec=2`) | During restart Caddy retries for 8 s (`deploy/Caddyfile.template:22`), then 502; the first requests afterwards hit cold caches (2.7). |

No infinite reactive loops were found (no framework); the `setInterval` timers found (`assets/site/js/app.js:560`, `assets/site/js/gallery.js:404,415`, `assets/js/app.js:478`) clear or guard themselves.

---

## 5. Caching & HTTP Headers Audit

| Resource | Header | Evidence | Assessment |
|---|---|---|---|
| Versioned JS/CSS (`?v=`) and `assets/vendor/`, `assets/img/` | `public, max-age=31536000, immutable` | `server/app.py:802-805` | ✅ Good |
| Other media under `assets/` | `public, max-age=2592000` | `server/app.py:804-805` | ✅ Good |
| Unversioned JS/CSS (e.g. `index.html` scripts `price-sheet.js`, `estimator.js` before rewrite; `theme-auto.js`) | `no-cache` | `server/app.py:805` | Acceptable — the `versioned()` rewrite adds `?v=` at serve time (`server/app.py:490-496`). |
| Map tiles `/tiles/...` | `public, max-age=2592000` | `server/app.py:837-839` | ✅ Good (browser). Server-side disk cache also exists. |
| Listing images `/img?u=` | served from disk cache | `server/app.py:897-929` | ✅ Disk cache; first fetch is the problem (2.6). |
| **All JSON APIs** (`send_json`) | `cache-control: no-store` | `server/app.py:454-460` | ❌ Even anonymous, identical responses (`/api/config`, `/api/stats`, `/api/listings` for guests) cannot be cached by the browser or a proxy. |
| HTML pages | `private, no-cache` | `server/app.py:694`, `717` | ❌ No micro-caching for anonymous visitors. |
| Server-side caches | `sitepage.cached` stale-while-revalidate (60–300 s) for `common`, `top`, `regions-js`, `api-stats`; `SITEMAP` 600 s; `LLMS` 1800 s; SEO home 120 s | `server/sitepage.py:99-123`, `156`, `221`, `249-251`, `271`; `server/app.py:1189-1190`, `626`, `634`, `675` | ✅ Exists, but **missing** for `/api/config`, `/api/listings`, ad pages, city/district SEO pages, and `seo._fill`'s `stats()`. |
| Compression | gzip in app (`server/app.py:454-460`, `525-533`) **and** `encode zstd gzip` in Caddy | `deploy/Caddyfile.template:9` | ✅ OK (double layer, harmless). |
| Caddy proxy timeouts | `dial_timeout 3s`, `response_header_timeout 40s`, `lb_try_duration 8s` | `deploy/Caddyfile.template:21-27` | A request stuck behind the DB lock can wait up to 40 s before the user sees an error. |

---

## 6. Frontend Bundle & Media Weight

### 6.1 Files > 300 KB in the repository
| Size | File | Loaded on home? |
|---|---|---|
| 783 KB | `assets/img/scene/house.jpg` | No (not referenced in HTML/CSS/JS; dead weight) |
| 698 KB | `assets/vendor/globe/earth-night.jpg` | No (Sky page uses `-1024/-2048.webp`) |
| 675 KB | `assets/vendor/globe/three.module.min.js` | **Prefetched on desktop** after 8 s (`assets/site/js/app.js:839`); loaded on `sky.html:37` |
| 613 KB | `assets/img/scene/living.jpg` | No (home uses `living-1280.webp`, 119 KB, `index.html:132`) |
| 591 KB | `assets/vendor/globe/earth-day.jpg` | No |
| 586 KB | `assets/img/scene/house.webp` | No (home uses `house-1280.webp` 175 KB / `house-soft.webp` 6 KB) |
| 442 KB | `assets/img/scene/living.webp` | No |
| 362 KB | `assets/vendor/globe/earth-day.webp` | No |
| 327 KB | `assets/js/app.js` (legacy `app.html` bundle) | Not on home; loaded on every `app.html` subpage (search, market, ad pages) and prefetched from home on desktop |
| 320 KB | `assets/img/rebuild/market-map-v17.webp` | Not on home |

Totals: `assets/img` 4.7 MB, `assets/vendor` 3.3 MB, `assets/fonts` 124 KB.

### 6.2 Home page payload (`index.html`)
- 3 stylesheets: `main.css` (67 KB), `account.css` (134 KB, `index.html:50`), `share.css` (`index.html:51`). `account.css` is the largest file on the critical render path and mostly serves other pages.
- 15 scripts, all at the end of `<body>` and **without `defer`** except two (`index.html:15`, `415-416`, `557-568`): GSAP 72 KB + ScrollTrigger 44 KB + Lenis + 10 site scripts (`account.js` 65 KB, `app.js` 48 KB, `gallery.js` 38 KB, `data.js` 33 KB, `poster.js` 28 KB, …). They block `DOMContentLoaded` and parse/execute before interaction.
- `poster.js`, `share-kit.js`, `alerts.js`, `assistant.js`, `price-sheet.js`, `estimator.js` are loaded eagerly although they are only needed after user actions (share, alert, chat, report studio, calculator).
- Images in cards use `loading="lazy"` (`assets/site/js/gallery.js` `ncardEl`), menu images use `data-src` lazy loading (`index.html:131-134`) — ✅.

### 6.3 `app.html` (all subpages: search, market, ad pages, support)
- Loads Leaflet CSS/JS eagerly (`app.html` head and body) even on routes without a map, plus `assets/js/app.js` 327 KB, `ui.js`, `data.js`, `nlp.js`, `ribbons.js`, `cine.js`, `fx.js` (see the `app.html` script list), no code splitting.

---

## 7. Prioritized Root-Cause Summary & Fix Plan (NOT APPLIED)

| # | Severity | Issue | Files | Recommended fix |
|---|---|---|---|---|
| 1 | **CRITICAL** | Every request is serialized on one SQLite connection + one global `RLock`, held during `fetchall()`; main-process writes can wait 30 s (busy timeout) **while holding that lock**. | `server/store.py:79-107`, plus direct `store.lock` users (Section 2.1) | Use per-thread (or pooled) read connections in WAL mode so reads never take the global lock; keep a single writer connection/queue for writes; lower `busy_timeout` for request-path writes (e.g. 2–3 s) and never hold the read lock while waiting on the writer. |
| 2 | **CRITICAL** | Map tiles and listing images fetched from foreign/slow hosts **synchronously on request threads** with 6–15 s timeouts × retries (up to ~30–36 s each); Google tiles are filtered in Iran. | `server/app.py:136-143`, `822-877`, `887-929` | Remove `mt{n}.google.com` from defaults; prefer an Iranian tile source (`tiles` setting already supported, `server/app.py:852-854`); mark a source unhealthy after **1** timeout; cap total tile fetch time to ~3 s; move image/tile fetches off the shared pool (separate small worker pool or return 404 quickly and fill the cache in background). |
| 3 | **HIGH** | Missing indexes and full-scan queries on hot APIs (`/api/config`, `/api/listings` COUNT + 3000 points by default, `LIKE '%..%'`, correlated `drop_new`, N+1 `drop_info`, uncached `stats()` in `seo._fill`). | `server/store.py:30-34`, `289-290`, `297-304`, `320-332`, `348-366`; `server/app.py:324`, `1124-1125`; `server/seo.py:751-753` | Add composite indexes (e.g. `listings(status, hidden, vertical, score)`, `(status, hidden, city_key, district)`, `(source, last_seen)`, `market(city_key, district)`, `payments(phone)`, `user_sessions(phone)`); default `points` to off; cache `/api/config` and `stats()` (60 s, like `api-stats`); replace `drop_new` correlated subquery with a stored `last_drop_at` column; batch `drop_info` into one query; consider SQLite FTS5 for text search. |
| 4 | **HIGH** | fsync on every commit (no `synchronous=NORMAL`), per-view `visits` INSERT, double-commit `log_request`. | `server/store.py:84`, `398-400`; `server/analytics.py:128-130`; unused `server/app.py:26-35` | Set `PRAGMA synchronous=NORMAL`, `cache_size`, `mmap_size`, `temp_store=MEMORY` on the real connection; batch `visits` inserts (in-memory buffer flushed every few seconds); prune `requests_log` on a timer, not per insert. |
| 5 | **HIGH** | Valuation runs immediately on every restart and every 5–10 min, reading all rows with `SELECT *`; falls back to in-process on failure. Auto-update restarts empty all caches. | `server/ingest.py:257-290`; `server/valuation.py:431`, `461`, `441-444`, `885-893`; `server/autoupdate.py:59-82` | Delay the first valuation after start (e.g. 10 min); select only needed columns; write in smaller, shorter transactions; drop the in-process fallback; warm `sitepage` caches in a background thread right after start. |
| 6 | **HIGH** | Client requests have no timeout; `app.html` boot is a 3-step waterfall; 60 s polling per tab. | `assets/site/js/api.js:26-27`; `assets/js/api.js:20-29`, `241`, `258`; `assets/js/app.js:1016-1030` | Wrap `fetch` with `AbortController` (e.g. 10–15 s) and show a retry state; run `config`/`stats`/`me` in parallel; poll only when visible and back off (e.g. 5 min). |
| 7 | **MEDIUM** | Prefetch/prerender amplification: home prefetches ~20 Sky/App resources on desktop; `speculationrules` prerenders `/ad/*` on hover. | `assets/site/js/app.js:829-850`; `index.html:39-48` | Limit prefetch to intent only (hover/touch), remove `/app.html?embed=1` and the `assets/js/*` stack from the warm list, switch `/ad/*` prerender to `conservative` or prefetch-only. |
| 8 | **MEDIUM** | `prune_imgcache` / Pillow WebP conversion on request threads; `recheck_by_image` full `LIKE` scan on image 404. | `server/app.py:810-820`, `922`, `934-951`, `1062-1071` | Run pruning in a background timer; pre-generate thumbnails during ingestion; index image file names (separate table) or skip the lookup on request path. |
| 9 | **MEDIUM** | No micro-caching for anonymous HTML/JSON (`no-store` / `private, no-cache`). | `server/app.py:454-460`, `694`, `717` | For logged-out users, allow `public, max-age=30, stale-while-revalidate=120` on `/api/config`, `/api/stats`, guest `/api/listings`, and city/district/ad SEO pages (or cache rendered HTML in-process for 30–60 s). |
| 10 | **MEDIUM** | Home critical path weight: `account.css` 134 KB on home; 13 non-deferred scripts; feature scripts loaded eagerly; `app.html` loads Leaflet + 327 KB `app.js` on every subpage. | `index.html:50`, `557-568`; `app.html` script list; `assets/js/app.js` | Add `defer`; lazy-load `poster.js`, `share-kit.js`, `assistant.js`, `alerts.js`, `price-sheet.js`, `estimator.js` on first use; split `account.css`; load Leaflet only on map routes. |
| 11 | **MEDIUM** | YouTube embed option is filtered in Iran; `workers.dev` relays for Divar/Sheypoor/Telegram are frequently blocked. | `server/sitepage.py:297-299`; `server/divar_client.py:26`; `server/sheypoor_client.py:21` | Prefer Aparat/self-hosted video only; keep a domestic fallback for ingestion; surface relay health in the panel. |
| 12 | **LOW** | Large unused assets in repo (`house.jpg` 783 KB, `living.jpg` 613 KB, `earth-*.jpg`, `house.webp` 586 KB, `living.webp` 442 KB). | `assets/img/scene/`, `assets/vendor/globe/` | Remove from the deploy or keep only the sized WebP variants actually referenced. |
