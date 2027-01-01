# Lido Azzurro 2026 — WordPress Staging Deploy & QA Guide

**Target Staging Site:** `https://new.lidoazzurrocatania.com/` (Hostinger hPanel · WordPress 7.1.5 · PHP 8.5 · LiteSpeed Cache)  
**Installable Theme Package:** `lidoazzurro-2026.zip` (47.2 MiB / 49.5 MB · 42 files · 24 curated `preview-media/` assets + bundled AMTS fallback + Admin-Only Touchpoint Matrix)  
**Standalone Admin Plugin (Optional for Production / Any Theme):** `lido-touchpoints-admin.zip` (65.1 KiB / 66.7 KB · 11 files · works on `lidoazzurrocatania.com` without changing the active theme)  
**Theme Slug / Text Domain:** `lidoazzurro-2026`

> **Note:** `lidoazzurro-2026.zip` and `lido-touchpoints-admin.zip` are release artifacts kept outside Git (never committed to the repository).

---

## 1. Optional Lock-Down in Hostinger hPanel (30 sec)

`new.lidoazzurrocatania.com` is already hidden from search engines (`<meta name="robots" content="nofollow, noindex" />` + `robots.txt` `Disallow: /`). For strict link-only secrecy before sharing with stakeholders:

1. Open **Hostinger hPanel → Websites → `new.lidoazzurrocatania.com` → Advanced → Directory Privacy**.
2. Protect `public_html` with a temporary HTTP Basic Auth username/password.
3. *(Optional)* If you want exact parity with production plugin versions (`Elementor 4.4.2`, `WPML 5.4.2`, `WP Mail SMTP`), refresh staging from live in hPanel **before** uploading the theme.

---

## 2. Upload & Activate `lidoazzurro-2026.zip` (2 min)

### Option A — WP-Admin Upload (Fastest)
1. Sign in to `https://new.lidoazzurrocatania.com/wp-admin/`.
2. Go to **Appearance → Themes → Add New → Upload Theme**.
3. Select `lidoazzurro-2026.zip` → click **Install Now** → click **Activate**.
4. Immediately click **LiteSpeed Cache (top admin bar) → Purge All**.

### Option B — If Hostinger `upload_max_filesize` is `< 64 MB`
Either raise limits in **hPanel → Advanced → PHP Configuration → PHP Options** (`upload_max_filesize = 64M`, `post_max_size = 64M`), **or** upload directly to `wp-content/themes/`:

- **Via hPanel File Manager:** Upload `lidoazzurro-2026.zip` into `domains/new.lidoazzurrocatania.com/public_html/wp-content/themes/`, right-click → **Extract** (creates `wp-content/themes/lidoazzurro-2026/`), delete the `.zip`, then activate in **WP-Admin → Appearance → Themes**.
- **Via 1-command SSH/SFTP:**
  ```bash
  scp -P 65002 lidoazzurro-2026.zip USER@HOST:~/domains/new.lidoazzurrocatania.com/public_html/wp-content/themes/ && \
  ssh -p 65002 USER@HOST 'cd ~/domains/new.lidoazzurrocatania.com/public_html/wp-content/themes && unzip -oq lidoazzurro-2026.zip && rm -f lidoazzurro-2026.zip'
  ```

### Built-In Theme Behavior on Activation
- **Staging Banner (`.draft-tag`):** Automatically **visible** on `new.lidoazzurrocatania.com` (and `localhost`), and automatically **hidden** on production `lidoazzurrocatania.com`. Override anytime in **Appearance → Customize → Lido Azzurro 2026** or via `define( 'LIDO_SHOW_STAGING_BANNER', false );` in `wp-config.php`.
- **AMTS Linea D Daily WP-Cron Harvester (`lido_sync_amts_gtfs`):** Automatically schedules a daily cron job and triggers an immediate background sync (+10s) that fetches `https://www.amts.ct.it/GTFS/AMTCT.zip` with `ETag` caching, extracts Route `D` stops `1053` (`Kennedy Ovest (3)`) and `1131` (`Kennedy Est (18)`) via streaming PHP `ZipArchive`, checks AMTS WP service alerts, and writes static `wp-content/uploads/amts-linea-d.json`. If the upload file hasn't run yet, the theme transparently falls back to its bundled `assets/data/amts-linea-d.json`.
  - Optional manual trigger over SSH: `wp lido sync-amts --force`
- **WP Admin Bar Offset:** Sticky header automatically offsets `32px` (desktop) / `46px` (mobile `≤ 782px`) for logged-in WordPress admins.
- **Administrator-Only Private Touchpoint Routing Matrix (`inc/touchpoints-private.php`):** Bundled directly inside `lidoazzurro-2026` and also available as the standalone plugin `lido-touchpoints-admin.zip` (details in Section 3 below).

---

## 3. Administrator-Only Private Touchpoint Routing Matrix

The full 66-touchpoint interactive Routing Console (`touchpoints.html` + `touchpoints.json` + `TOUCHPOINTS.md`) is built into **`lidoazzurro-2026.zip`** and also packaged as a lightweight standalone WordPress plugin **`lido-touchpoints-admin.zip`** (65.1 KiB) so you can access it on production `https://lidoazzurrocatania.com/` immediately without switching the active theme.

### Installing Standalone `lido-touchpoints-admin.zip` (Production or Any Theme)
1. Sign in to `https://lidoazzurrocatania.com/wp-admin/` (or `new.lidoazzurrocatania.com/wp-admin/`).
2. Go to **Plugins → Add New → Upload Plugin** → upload `lido-touchpoints-admin.zip` → click **Install Now** → **Activate**.
3. **Co-activation safety:** Both the theme (`inc/touchpoints-private.php`) and plugin (`lido-touchpoints-admin.php`) are guarded by `LIDO_TOUCHPOINTS_LOADED`, so activating **both** at the same time never causes duplicate declarations, duplicate menus, or fatal errors.

### Private Admin-Only Entry Points (`manage_options` Required)
1. **WP-Admin Menu (`Lido Touchpoints`):** Top-level WP-Admin menu item (`admin.php?page=lido-touchpoints`, icon `dashicons-networking`) rendering the interactive console inside WP-Admin with a 1-click **Open Full-Screen Private View ↗** button.
2. **Private Full-Screen Frontend Route:**
   - Primary URL: `https://new.lidoazzurrocatania.com/touchpoints-matrix/` (or `https://lidoazzurrocatania.com/touchpoints-matrix/`, plus WPML `/it/touchpoints-matrix/` and fallback `/?lido_touchpoints=1`).
   - Guarded data endpoints: `/?lido_touchpoints_json=1` (live adapted JSON) and `/?lido_touchpoints_spec=1` (Markdown spec) — both require an authenticated Administrator session.
   - Zero WordPress block-editor `<script>` stripping — all 66 touchpoints, KPI cards, view/channel/status filters, live search, copy-target buttons, and rewritten live Test ↗ links work 100% interactively.

### Security, Visibility & LiteSpeed Cache Bypass
- **Genuine HTTP 404 for Visitors & Bots:** Any request where `!is_user_logged_in() || !current_user_can('manage_options')` immediately triggers `$wp_query->set_404(); status_header(404); nocache_headers();` (and disables WordPress 404 permalink guessing), making the route indistinguishable from a nonexistent URL.
- **Zero Caching / Zero Indexing:** Always defines `DONOTCACHEPAGE`, `DONOTCDN`, `DONOTMINIFY`, and `LSCACHE_NO_CACHE`, fires `litespeed_control_set_nocache`, and sends `X-LiteSpeed-Cache-Control: no-cache`, `Cache-Control: no-store, no-cache, must-revalidate, private, max-age=0`, `Pragma: no-cache`, `Vary: Cookie`, and `X-Robots-Tag: noindex, nofollow, noarchive` (plus `<meta name="robots" content="noindex, nofollow, noarchive" />` in HTML). LiteSpeed Cache and Hostinger hCDN will never cache or leak this admin console to public visitors.
- **Direct Asset Protection:** `assets/touchpoints/.htaccess` (`Require all denied`) and `index.php` block direct public HTTP access to the bundled `.html`/`.json`/`.md` files on LiteSpeed/Apache; only authenticated PHP reads them.

---

## 4. Live Plugin QA Checklist (`new.lidoazzurrocatania.com`)

Run through this checklist in an **incognito window** (desktop `1440×900` + mobile `390×844`):

| # | Plugin / Layer | What to Verify on `new.lidoazzurrocatania.com` | Pass |
| :-: | :--- | :--- | :-: |
| 1 | **Crisp AI / Live Chat** (`crisp-js`) | Open DevTools → Network: confirm `client.crisp.chat/l.js` loads **exactly once** (the theme's guarded `if (!window.CRISP_WEBSITE_ID)` fallback yields cleanly to the WP plugin). Test **Invia in Chat AI (Crisp)** on `#/prenota`, plus `#/eventi-privati` and `#/contatti` forms — verify Crisp opens with prefilled message, AI responds, and session segments (`web-form`, `prenota`, `eventi-privati`, `contatti`) attach. On mobile (`390×844`), verify Crisp bubble clears `.mobile-bar`. | ☐ |
| 2 | **CookieYes** (`cookie-law-info`) | Verify the CookieYes banner renders above the sticky header and `.mobile-bar` (`z-index: 999999`), Accept/Reject toggles save cleanly, and revisit icon clears `.mobile-bar` on mobile. Confirm Google Consent Mode v2 (`gcm.min.js`) updates cleanly in DevTools. | ☐ |
| 3 | **Site Kit / GTM** (`GT-PJWWT44`, `GTM-K6CTK49X`) | Click a booking/WhatsApp CTA and inspect `window.dataLayer` in DevTools Console: confirm `{ event: "lido_touchpoint", touchpoint_id: "...", channel: "..." }` events push cleanly alongside Site Kit tags. | ☐ |
| 4 | **Click to Chat PRO (WhatsApp)** | **Recommended:** Disable the floating Click-to-Chat widget on this theme because WhatsApp (`+39 389 945 4837`) is already built natively into the Hero, `#/prenota`, Footer, and Mobile Bar. Toggle via **Appearance → Customize → Lido Azzurro 2026 → Hide floating Click to Chat PRO button** (or turn off floating display in Click to Chat settings). If kept enabled, verify `.ht-ctc-chat` clears `.mobile-bar` on mobile. | ☐ |
| 5 | **Spiagge.it Booking Widget** | **Phase 1:** Verify `#/prenota` WhatsApp, Phone, Email, and Crisp AI form flows work end-to-end. **Phase 2 drop-in test:** Paste the Spiagge.it shortcode or widget URL (`https://widget.spiagge.it/stabilimenti-balneari/prenotazione/it-ct-95100-lido-azzurro/`) into **Appearance → Customize → Lido Azzurro 2026 → Spiagge.it Widget Shortcode / Embed** — verify it mounts cleanly inside `#view-prenota` (`<!-- SPIAGGE_WIDGET_SLOT -->` / `[lido_spiagge_slot]`). | ☐ |
| 6 | **WPML (`/` EN ↔ `/it/` IT)** | Load `https://new.lidoazzurrocatania.com/` (confirm auto-EN copy, WA messages, and Crisp locale `en-us`) and `https://new.lidoazzurrocatania.com/it/` (confirm auto-IT copy, WA messages, and Crisp locale `it-it`). Click the header `IT \| EN` switch to confirm clean WPML URL routing while preserving `#/...` views. | ☐ |
| 7 | **AMTS Linea D Bus Drawer (`#trovarci`)** | Scroll to `#trovarci` and expand **Prossimi autobus (Linea D)** / **Next Bus Times (Line D)**. Verify `amts-linea-d.json` loads with `HTTP 200` (from `/wp-content/uploads/amts-linea-d.json` once cron completes, or theme fallback), shows next departures for stops `1053` and `1131`, and opens Moovle live stop links cleanly. | ☐ |
| 8 | **LiteSpeed Cache & Media Streaming** | Run **LiteSpeed Cache → Purge All**. Confirm hero poster (`hero_main_34_edited.jpg`) loads immediately with `data-no-lazy="1"` (no lazy-load flicker), all 3 hero rotating slides and all 5 animated area cards play smoothly, and Hostinger hCDN serves `.mp4` files with `206 Partial Content` / `Accept-Ranges: bytes` (required for iOS Safari autoplay). | ☐ |
| 9 | **Rank Math PRO & Staging Privacy** | Inspect `<head>` in View Source: confirm **single** `<title>` managed by Rank Math PRO (zero duplicate theme `<title>`), `<meta name="robots" content="nofollow, noindex">` remains active on staging, and `https://new.lidoazzurrocatania.com/robots.txt` still contains `Disallow: /`. | ☐ |
| 10 | **Legal / Subpages & WP Admin Bar** | Visit `/privacy-policy/` to confirm `page.php` renders cleanly with solid-top header and working return links back to `/#/home`. Log in as WP Admin and verify the sticky header clears the WordPress Admin Bar (`32px` desktop / `46px` mobile). | ☐ |
| 11 | **Private Touchpoint Matrix (`/touchpoints-matrix/`)** | **Incognito (logged out):** Visit `/touchpoints-matrix/` and `/?lido_touchpoints_json=1` — confirm **HTTP 404** and zero console/JSON output. **Logged in as WP Admin:** Open **WP-Admin → Lido Touchpoints** and click **Open Full-Screen Private View ↗** (`/touchpoints-matrix/`) — confirm **HTTP 200**, response headers include `X-LiteSpeed-Cache-Control: no-cache`, `Cache-Control: no-store, no-cache, must-revalidate, private`, and `X-Robots-Tag: noindex, nofollow, noarchive`, and all **66 touchpoints**, KPI filters, search, and Test ↗ links work interactively. | ☐ |

---

## 5. Production Cutover Notes (`lidoazzurrocatania.com`)

Once all 11 QA checks pass on `new.lidoazzurrocatania.com`:

1. Upload and activate the verified `lidoazzurro-2026.zip` on `lidoazzurrocatania.com` (or use Hostinger hPanel **Push Staging to Live** after verifying Rank Math indexability settings). If `lido-touchpoints-admin` is already installed on production, it may safely remain active or be deactivated once `lidoazzurro-2026` is active.
2. Confirm the top `.draft-tag` staging banner is **automatically hidden** on `lidoazzurrocatania.com`.
3. Confirm Rank Math PRO is set to `index, follow` and `sitemap_index.xml` / `llms.txt` remain healthy (and `/touchpoints-matrix/` does **not** appear in any sitemap and still returns HTTP 404 when logged out).
4. Purge **LiteSpeed Cache** and Hostinger **hCDN**, then smoke-test Home, `#/prenota`, `#trovarci` AMTS drawer, Crisp AI chat, `/touchpoints-matrix/` (logged out = 404, admin = 200), and mobile `390×844`.

