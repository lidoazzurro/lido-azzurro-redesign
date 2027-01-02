# Lido Azzurro — Unified Customer Touchpoint Routing Specification

**Model:** First-Pass Crisp-First + Live Spiagge.it & PassKit (`v1.1.0`) · **Target Draft:** `draft-a1.html` (*Etna Dolce Vita*)  
**Last Updated:** 2027-01-01 · **Interactive Dashboard:** [`touchpoints.html`](./touchpoints.html) · **Machine-Readable Catalog:** [`touchpoints.json`](./touchpoints.json)

---

## 1. Executive Architecture — "First-Pass Crisp-First + Live Spiagge.it & PassKit"

Every interactive customer touchpoint across all **12 views** of Lido Azzurro's redesigned site (`68` total touchpoints) is assigned a unique `data-tp-id`, an explicit primary & fallback destination, a Crisp session segment, and a GA4/GTM `dataLayer` event so zero guest inquiries disappear into unmonitored `mailto:` links, blocked popups, or static mocks.

In **`v1.1.0`**, daily & multi-day beach booking is **LIVE inline via Spiagge.it** (License ID `2852`, slug `it-ct-95100-lido-azzurro`), **Azzurro Card** links directly to **PassKit** as a **100% FREE digital loyalty card**, and `#view-prenota` cleanly separates **Track A (Spiagge.it Online Umbrella Map)** from **Track B (`#cabana-concierge` for Seasonal/Bi-Monthly/Monthly Cabanas, Seasonal Parking, Compass Heylight installments & Events)**.

### Verified Channel Constants

| Channel | Canonical Destination | Notes |
| :--- | :--- | :--- |
| **Spiagge.it Online Booking (LIVE)** | `https://widget.spiagge.it/stabilimenti-balneari/prenotazione/it-ct-95100-lido-azzurro/?target=iframe&lang={it\|en}` (License ID `2852`) | **LIVE inline iframe (`#spiaggeBookingFrame`)** + full-screen fallback (`?lang={it\|en}` for iOS Safari pinch-zoom / Apple Pay). `allow="payment; geolocation"`; dynamic `lang` synced by `setLang()`. **344 daily spots** (Standard, 1st-Row Premium, Azzurro Beach Club, **Dog Friendly Area** spots `1045–1067`), May 1–Oct 4, Stripe checkout only (**official beach tariff + small Spiagge.it platform service fee ~€2–3 itemized before payment**; no online fee at beach desk), Voucher refund up to 1 day prior. |
| **PassKit Azzurro Card (LIVE)** | `https://pub1.pskt.io/t/cdbdkw` | **100% FREE digital loyalty card** (Apple Wallet & Google Wallet): **€3 parking** (vs €5), **€25 Azzurro Playa package for two** (vs €28), **1 point/visit → 7 visits = 1 free Mon–Fri spot**. *(NOT a paid season pass — seasonal cabana wallet passes are **Digitessera**: 4 Mini / 6 Basic / 7 Standard & Classic.)* |
| **Crisp AI & Live Chat** | `CRISP_WEBSITE_ID = "3a498d84-c9e8-4988-bf2a-a3e02620b57f"` (`https://client.crisp.chat/l.js`) | `check_domain: false` verified live on static HTML; guarded with `if (!window.CRISP_WEBSITE_ID)` for WordPress parity; mobile bubble lifted above `.mobile-bar` (`76px + safe-area`). |
| **Public Email → Crisp** | `website@lidoazzurrocatania.com` | Already connected to Crisp inbound mailer **`lidoazzurrocatania.on.crisp.email`**; replaces unverified `customerservice@lidoazzurrocatania.com`. |
| **WhatsApp (Text Only)** | `+39 389 945 4837` (`https://wa.me/393899454837?text=...`) | Localized IT/EN prefilled greetings across all 9 WA touchpoints; labeled **`(solo messaggi)` / `(message only)`**; `#bookForm` is popup-safe with inline clickable fallback. |
| **Reception Landline** | `+39 095 340972` (`tel:+39095340972`) | Voice calls daily `08:00–20:00` across 7 touchpoints. |
| **Web Forms → Crisp** | `#bookForm` (Track B Cabana/Concierge: WA primary + Crisp AI secondary), `#eventForm` (Crisp primary + Email/WA fallbacks), `#contactForm` (Crisp primary + Email/WA fallbacks), `#newsForm` (Crisp `newsletter-2026` capture) | `#bookForm` handles Seasonal/Bi-Monthly/Monthly Cabanas (`bookingOnlineCabin: false` on Spiagge.it), Seasonal Parking (€200/€250), Compass Heylight (3–4 installments) & custom requests. |
| **Transit & Directions** | Google Maps (`Viale Presidente Kennedy 11, Catania`) + AMTS Linea D JSON (`./data/amts-linea-d.json`) + Moovle Live Stops (`kennedy-ovest-3`, `kennedy-est-18`) | Daily-synced official AMTS GTFS feed + zero-ad live arrivals (`stop_id=1053` 82 m, `stop_id=1131` 35 m). |
| **Analytics (GA4 / GTM)** | `window.dataLayer.push({ event: "lido_touchpoint", touchpoint_id, channel })` | Maps cleanly to live Google Site Kit (`GT-PJWWT44` / `GTM-K6CTK49X`) under CookieYes Consent Mode v2. |

### Coverage Summary (`68` Touchpoints)

| Metric | Count | Breakdown |
| :--- | :---: | :--- |
| **Total Touchpoints Cataloged** | **68** | 12 views (`Header` 4 · `Hero` 5 · `Cabane & Daily` 7 · `Eventi` 3 · `Trovarci` 9 · `Prenota` 8 · `Prezzi` 8 · `Eventi Privati` 4 · `Contatti` 5 · `Footer` 8 · `Mobile Bar` 4 · `Global Crisp Chat` 3) |
| **Routed Directly to Crisp** | **13** | `8` Crisp AI Chat / SDK Forms (`crisp_chat`) + `5` Crisp Inbound Mailer (`email_crisp`); **55** touchpoints carry Crisp session segment attribution |
| **WhatsApp Deep-Links** | **9** | 8 direct localized `wa.me/393899454837?text=...` anchors + 1 popup-safe Track B `#bookForm` WA generator |
| **Phone / Maps / Transit** | **14** | `7` Reception Phone (`tel:`) · `4` Google Maps Directions · `3` AMTS Linea D / Moovle Live Stops |
| **SPA Navigation & Funnel** | **23** | Header/Footer nav, IT/EN switcher (also syncing Spiagge.it `lang`), Hero rotator, Reviews carousel, Track A Spiagge.it & Track B `#cabana-concierge` pre-selection CTAs |
| **Live Booking & Loyalty** | **4** | `2` **LIVE Spiagge.it** (`booking_external`: inline 344-spot iframe + full-screen fallback) · `2` **LIVE PassKit** (`loyalty_external`: free Azzurro Card Wallet links) |
| **Social / Legal / Analytics** | **5** | `4` Social & Legal/Attribution (`social_external`) · `1` GA4/GTM Hook (`analytics`) |
| **Status Split** | **68** | **`52` `wired_first_pass`** · **`10` `live_external`** · **`3` `phase2_wp`** · **`3` `owner_confirm`** |

---

## 2. Owner Action Checklist (`v1.1.0` — Remaining Phase 2 & Confirmations)

- [x] **COMPLETED (`v1.1.0`) — Live Spiagge.it Inline Booking & PassKit Azzurro Card:** Spiagge.it (License ID `2852`, `?target=iframe&lang={it|en}`, `allow="payment; geolocation"`, 344 spots + full-screen iOS fallback) and direct PassKit signup (`https://pub1.pskt.io/t/cdbdkw` for the 100% free Azzurro Card) are now **LIVE** across Draft A.1 and the `lidoazzurro-2026` WordPress theme!
- [ ] **1. Connect WhatsApp Business inside Crisp (`tp-global-crisp-wa-plugin`):** Link the official WhatsApp number (`+39 389 945 4837`) via **Crisp Dashboard → Plugins → WhatsApp Business** so all WhatsApp guest messages converge into the exact same Crisp AI + human inbox (`Daniele` & `Damiano`) alongside web chat and `website@` emails. *(Click to Chat PRO's floating mobile icon is already hidden on staging via `lido_hide_floating_ctc = 1` so it does not duplicate `.mobile-bar`.)*
- [ ] **2. Forward `prenotazioni@lidoazzurrocatania.com` into Crisp & Confirm Social URLs (`tp-prenota-email-forwarding`, `tp-footer-social-fb`, `tp-footer-social-ig`):** Public website links standardize on `website@lidoazzurrocatania.com` (already routed to `lidoazzurrocatania.on.crisp.email`). Add a Hostinger mail forwarder from `prenotazioni@lidoazzurrocatania.com` → `lidoazzurrocatania.on.crisp.email` so returning seasonal cabana guests emailing the legacy address are tracked in Crisp, and confirm official Facebook & Instagram profile URLs to replace footer placeholders.
- [ ] **3. Optional Server-Side WP Forms (`tp-eventi-wp-form`):** `#eventForm` and `#contactForm` already submit cleanly via Crisp SDK with Email/WhatsApp fallbacks; during final WordPress cutover, optionally pair them with Elementor Pro Forms + WP Mail SMTP + Google reCAPTCHA delivering into `website@lidoazzurrocatania.com`.
- [ ] **4. Map GA4 / Site Kit Conversion Events (`tp-global-ga4-sitekit`):** Register custom GTM trigger `lido_touchpoint` (reading `touchpoint_id` and `channel`) inside `GTM-K6CTK49X` → GA4 `GT-PJWWT44` (already deployed via Site Kit + CookieYes Consent Mode v2) and mark `lido_spiagge_booking_open`, `lido_spiagge_fullscreen_open`, `lido_azzurro_card_passkit_click`, `lido_book_form_whatsapp`, `lido_book_form_crisp`, `lido_event_form_submit`, and `lido_whatsapp_click` as Key Events.

---

## 3. Crisp Session Segment Taxonomy

| Segment | Used By | Purpose in Crisp Inbox |
| :--- | :--- | :--- |
| `hero-chat` | Hero AI chat trigger, Hero & Mobile Bar WhatsApp | High-intent first-fold guest questions |
| `cabane-2026` | Cabana Mini/Basic/Standard/Classic CTAs (`#cabana-concierge`), `prenotazioni@` | Seasonal/Bi-Monthly/Monthly 2026 cabana inquiries (`€1.100–€1.850`, Digitessera 4/6/7 passes, Compass Heylight 3–4 installments, Seasonal Parking €200/€250) |
| `giornaliero` | LIVE Spiagge.it inline map & full-screen fallback, Daily Entry CTA, Prezzi daily rates & Spiagge CTA, Home Azzurro Card PassKit | Same-day & multi-day beach visitors (Standard €18–€35 · Beach Club €25–€40 · Dog Area · free Azzurro Card loyalty) |
| `eventi-privati` | Ferragosto CTA, `#eventForm`, Eventi Privati panel | Weddings, birthdays, corporate events, Ferragosto 2026 |
| `prezzi` | Price list nav, Prezzi cabana rows, Prezzi Azzurro Card PassKit | Pricing, seasonal parking & installment questions |
| `come-arrivare` | Hero directions, Maps, AMTS Linea D drawer, Moovle stops, `#trovarci` contacts | Transit, parking, and arrival assistance |
| `web-form` + `prenota` / `eventi-privati` / `contatti` | Track B `#bookForm`, `#eventForm`, `#contactForm` | Structured form submissions piped directly via Crisp SDK |
| `newsletter-2026` | Footer `#newsForm` | Seasonal opening & Ferragosto mailing list capture |
| `global-chat` / `whatsapp-inbox` | Global Crisp widget & Phase 2 WA Business plugin | Catch-all floating widget & unified WhatsApp inbox |

---

## 4. Complete Touchpoint Routing Matrix (`68` Touchpoints)

| ID (`data-tp-id`) | View | Section | Label (IT / EN) | Channel | Primary Target | Fallback Target | Crisp Segment | GA4 Event | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `tp-header-brand` | Header | `header.site .brand` | Logo Lido Azzurro / Lido Azzurro Logo | `spa_nav` | `#/home` | `./draft-a1.html#/home` | — | `lido_nav_click` | `wired_first_pass` |
| `tp-header-nav-links` | Header | `header.site nav.main & #mobileMenu` | Menu Principale / Main Navigation | `spa_nav` | `#/home \| #/prezzi \| #/eventi-privati \| #/contatti` | `./draft-a1.html#/home` | — | `lido_nav_click` | `wired_first_pass` |
| `tp-header-lang-switch` | Header | `header.site .lang-switch` | Selettore Lingua (IT / EN) / Language Switcher | `spa_nav` | `setLang('it'\|'en')` + Spiagge.it `lang` + Crisp `site_lang` | — | — | `lido_lang_switch` | `wired_first_pass` |
| `tp-header-book-cta` | Header | `header.site a.header-cta` | Prenota (Header) / Book now (Header) | `spa_nav` | `#/prenota` (Track A Live Spiagge.it) | Spiagge.it (`?lang=it`) | `prenota` | `lido_cta_book_click` | `wired_first_pass` |
| `tp-hero-book-cta` | Hero | `#heroSection .hero-ctas` | Prenota (Hero Primario) / Book now (Hero) | `spa_nav` | `#/prenota` (Track A Live Spiagge.it) | Spiagge.it (`?lang=it`) | `prenota` | `lido_hero_book_click` | `wired_first_pass` |
| `tp-hero-whatsapp` | Hero | `#heroSection .hero-ctas` | WhatsApp (Hero · solo messaggi) / (message only) | `whatsapp` | `https://wa.me/393899454837?text=Ciao%20Lido%20Azzurro!` | `lidoOpenCrisp('hero-chat')` | `hero-chat` | `lido_whatsapp_click` | `wired_first_pass` |
| `tp-hero-find-us` | Hero | `#heroSection .hero-ctas` | Come arrivare / How to get here | `spa_nav` | `#trovarci` | Google Maps Directions | `come-arrivare` | `lido_hero_directions_click` | `wired_first_pass` |
| `tp-hero-rotator` | Hero | `#heroRotatorUi` | Selettore Scena Hero / Hero Scene Rotator | `spa_nav` | `#heroTab0..2 \| #heroPauseBtn` | — | — | `lido_hero_slide_select` | `wired_first_pass` |
| `tp-hero-crisp-trigger` | Hero | `#heroSection` (AI Trigger) | Assistente AI Lido Azzurro / AI Assistant | `crisp_chat` | `window.lidoOpenCrisp('hero-chat')` | `wa.me/393899454837` | `hero-chat` | `lido_crisp_open` | `wired_first_pass` |
| `tp-cabane-all-prices` | Cabane & Daily | `#cabane .sec-head` | Tutti i prezzi / All prices | `spa_nav` | `#/prezzi` | `./draft-a1.html#/prezzi` | `prezzi` | `lido_prices_click` | `wired_first_pass` |
| `tp-daily-book-cta` | Cabane & Daily | `#cabane .daily-card` | Prenota online su Spiagge.it / Book online on Spiagge.it | `spa_nav` | `#/prenota` (Track A Live Spiagge.it) | Spiagge.it (`?lang=it`) | `giornaliero` | `lido_book_item_select` | `wired_first_pass` |
| `tp-cabana-mini-cta` | Cabane & Daily | `#cabane .cab-grid` (Card 1) | Prenota — Cabana Mini (€1.100 · 4 Digitessera) | `spa_nav` | `#/prenota` (Track B `#cabana-concierge` · Mini) | `wa.me/393899454837?text=...` | `cabane-2026` | `lido_book_item_select` | `wired_first_pass` |
| `tp-cabana-basic-cta` | Cabane & Daily | `#cabane .cab-grid` (Card 2) | Prenota — Cabana Basic (€1.450 · 6 Digitessera) | `spa_nav` | `#/prenota` (Track B `#cabana-concierge` · Basic) | `wa.me/393899454837?text=...` | `cabane-2026` | `lido_book_item_select` | `wired_first_pass` |
| `tp-cabana-standard-cta` | Cabane & Daily | `#cabane .cab-grid` (Card 3) | Prenota — Cabana Standard (€1.750 · 7 Digitessera) | `spa_nav` | `#/prenota` (Track B `#cabana-concierge` · Standard) | `wa.me/393899454837?text=...` | `cabane-2026` | `lido_book_item_select` | `wired_first_pass` |
| `tp-cabana-classic-cta` | Cabane & Daily | `#cabane .cab-grid` (Card 4) | Prenota — Cabana Classic (€1.850 · 7 Digitessera) | `spa_nav` | `#/prenota` (Track B `#cabana-concierge` · Classic) | `wa.me/393899454837?text=...` | `cabane-2026` | `lido_book_item_select` | `wired_first_pass` |
| `tp-azzurro-card-passkit` | Cabane & Daily | `#cabane .azzurro` | Attiva gratis su Wallet ↗ — Azzurro Card / Get Free Digital Card ↗ | `loyalty_external` | `https://pub1.pskt.io/t/cdbdkw` | `wa.me/393899454837?text=...` | `giornaliero` | `lido_azzurro_card_passkit_click` | `live_external` |
| `tp-eventi-ferragosto-book` | Eventi | `.event-feature` | Prenota — Ferragosto (14 Agosto) | `spa_nav` | `#/prenota` | `wa.me/393899454837?text=...` | `eventi-privati` | `lido_event_book_click` | `wired_first_pass` |
| `tp-eventi-private-cta` | Eventi | `.event-feature` | Il tuo evento privato / Your private event | `spa_nav` | `#/eventi-privati` | `./draft-a1.html#/eventi-privati` | `eventi-privati` | `lido_private_event_nav` | `wired_first_pass` |
| `tp-reviews-carousel` | Eventi | `.carousel` (`#revPrev/#revNext`) | Controlli Carosello Recensioni / Reviews Nav | `spa_nav` | `#revTrack scrollBy(±cardWidth)` | — | — | `lido_reviews_scroll` | `wired_first_pass` |
| `tp-trovarci-map-img` | Trovarci | `#trovarci .map-box` | Mappa OSM → Indicazioni Google Maps | `maps` | `https://www.google.com/maps/dir/?api=1&destination=...` | — | `come-arrivare` | `lido_maps_directions_click` | `live_external` |
| `tp-trovarci-map-credit` | Trovarci | `#trovarci .map-credit` | Attribuzione © OpenStreetMap contributors | `social_external` | `https://www.openstreetmap.org/copyright` | — | — | `lido_outbound_click` | `live_external` |
| `tp-trovarci-bus-drawer` | Trovarci | `#trovarci details.bus-drawer` | Vedi prossimi bus (AMTS Linea D) / Next Bus | `transit` | `./data/amts-linea-d.json` | Moovle `kennedy-ovest-3` | `come-arrivare` | `lido_bus_drawer_toggle` | `wired_first_pass` |
| `tp-trovarci-moovle-to-lido` | Trovarci | `#trovarci details.bus-drawer` | Moovle Live — Kennedy Ovest (3) · 82 m | `transit` | `https://www.moovle.me/regioni/catania/fermate/kennedy-ovest-3/` | EN `/regions/catania/stops/kennedy-ovest-3/` | `come-arrivare` | `lido_moovle_click` | `live_external` |
| `tp-trovarci-moovle-to-city` | Trovarci | `#trovarci details.bus-drawer` | Moovle Live — Kennedy Est (18) · 35 m | `transit` | `https://www.moovle.me/regioni/catania/fermate/kennedy-est-18/` | EN `/regions/catania/stops/kennedy-est-18/` | `come-arrivare` | `lido_moovle_click` | `live_external` |
| `tp-trovarci-phone` | Trovarci | `#trovarci .fact-block` | Reception Telefono (+39 095 340972) | `phone` | `tel:+39095340972` | — | `come-arrivare` | `lido_phone_click` | `wired_first_pass` |
| `tp-trovarci-whatsapp` | Trovarci | `#trovarci .fact-block` | WhatsApp (+39 389 945 4837 · solo messaggi) | `whatsapp` | `https://wa.me/393899454837?text=...` | `lidoOpenCrisp('come-arrivare')` | `come-arrivare` | `lido_whatsapp_click` | `wired_first_pass` |
| `tp-trovarci-email` | Trovarci | `#trovarci .fact-block` | Email (`website@lidoazzurrocatania.com`) | `email_crisp` | `mailto:website@lidoazzurrocatania.com` | `lidoOpenCrisp('come-arrivare')` | `come-arrivare` | `lido_email_click` | `wired_first_pass` |
| `tp-trovarci-directions-btn` | Trovarci | `#trovarci .fact-block` | Indicazioni stradali / Get Directions | `maps` | `https://www.google.com/maps/dir/?api=1&destination=...` | — | `come-arrivare` | `lido_maps_directions_click` | `live_external` |
| `tp-prenota-spiagge-iframe` | Prenota | `#spiaggeBookingFrame` (Track A) | Prenota Ombrellone Online — Mappa Spiagge.it (344 postazioni) | `booking_external` | `https://widget.spiagge.it/.../it-ct-95100-lido-azzurro/?target=iframe&lang=it` | Spiagge.it Full-Screen (`?lang=it`) | `giornaliero` | `lido_spiagge_booking_open` | `wired_first_pass` |
| `tp-prenota-spiagge-fullscreen` | Prenota | `#view-prenota` (Track A Bar) | Apri mappa a schermo intero ↗ / Open full-screen map ↗ | `booking_external` | `https://widget.spiagge.it/.../it-ct-95100-lido-azzurro/?lang=it` | Spiagge.it EN (`?lang=en`) | `giornaliero` | `lido_spiagge_fullscreen_open` | `wired_first_pass` |
| `tp-prenota-card-whatsapp` | Prenota | `#cabana-concierge .choice-grid` (1) | WhatsApp — Scrivici ora / Message us now | `whatsapp` | `https://wa.me/393899454837?text=Buongiorno%20Lido%20Azzurro%2C%20vorrei%20prenotare.` | `lidoOpenCrisp('prenota')` | `prenota` | `lido_whatsapp_click` | `wired_first_pass` |
| `tp-prenota-card-phone` | Prenota | `#cabana-concierge .choice-grid` (2) | Telefono — +39 095 340972 | `phone` | `tel:+39095340972` | — | `prenota` | `lido_phone_click` | `wired_first_pass` |
| `tp-prenota-card-email` | Prenota | `#cabana-concierge .choice-grid` (3) | Email — `website@lidoazzurrocatania.com` | `email_crisp` | `mailto:website@lidoazzurrocatania.com` | `lidoOpenCrisp('prenota')` | `prenota` | `lido_email_click` | `wired_first_pass` |
| `tp-prenota-form-wa` | Prenota | `#cabana-concierge #bookForm` (Track B) | Invia richiesta Cabana / Concierge su WhatsApp | `whatsapp` | `https://wa.me/393899454837?text=<payload>` (popup-safe) | `lidoOpenCrisp('prenota', ...)` | `web-form, prenota` | `lido_book_form_whatsapp` | `wired_first_pass` |
| `tp-prenota-form-crisp` | Prenota | `#cabana-concierge #bookForm` (Track B) | Invia richiesta Cabana / Concierge in Chat AI Crisp | `crisp_chat` | `window.lidoOpenCrisp('prenota', summary, userInfo)` | `mailto:website@lidoazzurrocatania.com` | `web-form, prenota` | `lido_book_form_crisp` | `wired_first_pass` |
| `tp-prenota-email-forwarding` | Prenota | Inbound Mail Policy | Inoltro `prenotazioni@` → Crisp Mailer | `email_crisp` | `mailto:prenotazioni@lidoazzurrocatania.com` | `lidoazzurrocatania.on.crisp.email` | `cabane-2026` | `lido_email_click` | `owner_confirm` |
| `tp-prezzi-daily-spiagge` | Prezzi | `#view-prezzi` (Tariffe Giornaliere 2026) | Prenota subito online su Spiagge.it / Book online on Spiagge.it | `spa_nav` | `#/prenota` (Track A Live Spiagge.it) | Spiagge.it (`?lang=it`) | `giornaliero` | `lido_price_spiagge_click` | `wired_first_pass` |
| `tp-prezzi-cabana-mini` | Prezzi | `table.prices` (Row 1) | Prenota — Cabana Mini (€1.100 · 4 Digitessera) | `spa_nav` | `#/prenota` (Track B `#cabana-concierge` · Mini) | `wa.me/393899454837?text=...` | `prezzi` | `lido_price_book_click` | `wired_first_pass` |
| `tp-prezzi-cabana-basic` | Prezzi | `table.prices` (Row 2) | Prenota — Cabana Basic (€1.450 · 6 Digitessera) | `spa_nav` | `#/prenota` (Track B `#cabana-concierge` · Basic) | `wa.me/393899454837?text=...` | `prezzi` | `lido_price_book_click` | `wired_first_pass` |
| `tp-prezzi-cabana-standard` | Prezzi | `table.prices` (Row 3) | Prenota — Cabana Standard (€1.750 · 7 Digitessera) | `spa_nav` | `#/prenota` (Track B `#cabana-concierge` · Standard) | `wa.me/393899454837?text=...` | `prezzi` | `lido_price_book_click` | `wired_first_pass` |
| `tp-prezzi-cabana-classic` | Prezzi | `table.prices` (Row 4) | Prenota — Cabana Classic (€1.850 · 7 Digitessera) | `spa_nav` | `#/prenota` (Track B `#cabana-concierge` · Classic) | `wa.me/393899454837?text=...` | `prezzi` | `lido_price_book_click` | `wired_first_pass` |
| `tp-prezzi-azzurro-card-passkit` | Prezzi | `.panel` (Azzurro Card) | Attiva gratis su Wallet ↗ — Azzurro Card / Get Free Digital Card ↗ | `loyalty_external` | `https://pub1.pskt.io/t/cdbdkw` | `wa.me/393899454837?text=...` | `prezzi` | `lido_azzurro_card_passkit_click` | `live_external` |
| `tp-prezzi-daily-wa` | Prezzi | `.note-box` (Tariffe giornaliere) | WhatsApp Tariffe Giornaliere (solo messaggi) | `whatsapp` | `https://wa.me/393899454837?text=...` | `lidoOpenCrisp('giornaliero')` | `giornaliero` | `lido_whatsapp_click` | `wired_first_pass` |
| `tp-prezzi-daily-phone` | Prezzi | `.note-box` (Tariffe giornaliere) | Chiama la reception (095 340972) | `phone` | `tel:+39095340972` | — | `giornaliero` | `lido_phone_click` | `wired_first_pass` |
| `tp-eventi-form-crisp` | Eventi Privati | `#eventForm` | Invia la richiesta (Crisp First-Pass) | `crisp_chat` | `window.lidoOpenCrisp('eventi-privati', summary, userInfo)` | `mailto:website@...` \| `wa.me/393899454837` | `web-form, eventi-privati` | `lido_event_form_submit` | `wired_first_pass` |
| `tp-eventi-panel-phone` | Eventi Privati | `.panel` (Come funziona) | Reception Eventi (+39 095 340972) | `phone` | `tel:+39095340972` | — | `eventi-privati` | `lido_phone_click` | `wired_first_pass` |
| `tp-eventi-panel-whatsapp` | Eventi Privati | `.panel` (Come funziona) | WhatsApp Eventi (solo messaggi) | `whatsapp` | `https://wa.me/393899454837?text=...` | `lidoOpenCrisp('eventi-privati')` | `eventi-privati` | `lido_whatsapp_click` | `wired_first_pass` |
| `tp-eventi-wp-form` | Eventi Privati | `#eventForm` (Phase 2 WP) | Elementor Pro Form + WP Mail SMTP + reCAPTCHA | `crisp_chat` | WP Elementor Pro Form → `website@` (Crisp) | `lidoOpenCrisp('eventi-privati', ...)` | `web-form, eventi-privati` | `lido_event_form_wp` | `phase2_wp` |
| `tp-contatti-form-crisp` | Contatti | `#contactForm` | Invia il messaggio (Crisp First-Pass) | `crisp_chat` | `window.lidoOpenCrisp('contatti', summary, userInfo)` | `mailto:website@...` \| `wa.me/393899454837` | `web-form, contatti` | `lido_contact_form_submit` | `wired_first_pass` |
| `tp-contatti-phone` | Contatti | `#view-contatti .fact-block` | Reception Telefono (+39 095 340972) | `phone` | `tel:+39095340972` | — | `contatti` | `lido_phone_click` | `wired_first_pass` |
| `tp-contatti-whatsapp` | Contatti | `#view-contatti .fact-block` | WhatsApp (+39 389 945 4837 · solo messaggi) | `whatsapp` | `https://wa.me/393899454837?text=...` | `lidoOpenCrisp('contatti')` | `contatti` | `lido_whatsapp_click` | `wired_first_pass` |
| `tp-contatti-email` | Contatti | `#view-contatti .fact-block` | Email (`website@lidoazzurrocatania.com`) | `email_crisp` | `mailto:website@lidoazzurrocatania.com` | `lidoOpenCrisp('contatti')` | `contatti` | `lido_email_click` | `wired_first_pass` |
| `tp-contatti-directions` | Contatti | `#view-contatti .fact-block` | Indicazioni · Get Directions | `maps` | `https://www.google.com/maps/dir/?api=1&destination=...` | — | `come-arrivare` | `lido_maps_directions_click` | `live_external` |
| `tp-footer-social-fb` | Footer | `footer.site .socials` | Facebook — Lido Azzurro | `social_external` | `https://lidoazzurrocatania.com/` *(placeholder)* | `https://www.facebook.com/` | — | `lido_social_click` | `owner_confirm` |
| `tp-footer-social-ig` | Footer | `footer.site .socials` | Instagram — Lido Azzurro | `social_external` | `https://lidoazzurrocatania.com/` *(placeholder)* | `https://www.instagram.com/` | — | `lido_social_click` | `owner_confirm` |
| `tp-footer-nav-links` | Footer | `footer.site .foot-links` | Link Esplora Footer / Footer Explore Links | `spa_nav` | `#/home \| #/prenota \| #/prezzi \| #/eventi-privati \| #/contatti` | `./draft-a1.html#/home` | — | `lido_footer_nav_click` | `wired_first_pass` |
| `tp-footer-phone` | Footer | `footer.site .foot-links` | Telefono Footer (+39 095 340972) | `phone` | `tel:+39095340972` | — | — | `lido_phone_click` | `wired_first_pass` |
| `tp-footer-whatsapp` | Footer | `footer.site .foot-links` | WhatsApp · +39 389 945 4837 (solo messaggi) | `whatsapp` | `https://wa.me/393899454837?text=Ciao%20Lido%20Azzurro!` | `lidoOpenCrisp('contatti')` | `contatti` | `lido_whatsapp_click` | `wired_first_pass` |
| `tp-footer-email` | Footer | `footer.site .foot-links` | Email Footer (`website@lidoazzurrocatania.com`) | `email_crisp` | `mailto:website@lidoazzurrocatania.com` | `lidoOpenCrisp('contatti')` | `contatti` | `lido_email_click` | `wired_first_pass` |
| `tp-footer-newsletter` | Footer | `footer.site #newsForm` | Iscrizione Newsletter 2026 (`#newsForm` → Crisp) | `crisp_chat` | `$crisp.push` `user:email` + `newsletter-2026` | `mailto:website@...?subject=Newsletter%202026` | `newsletter-2026` | `lido_newsletter_signup` | `wired_first_pass` |
| `tp-footer-privacy` | Footer | `footer.site .foot-bottom` | Privacy Policy (Sito Live) | `social_external` | `https://lidoazzurrocatania.com/privacy-policy/` | — | — | `lido_privacy_click` | `live_external` |
| `tp-mobile-bar-book` | Mobile Bar | `nav.mobile-bar a.primary` | Barra Mobile — Prenota / Book | `spa_nav` | `#/prenota` (Track A Live Spiagge.it) | Spiagge.it (`?lang=it`) | `prenota` | `lido_mobile_bar_book` | `wired_first_pass` |
| `tp-mobile-bar-whatsapp` | Mobile Bar | `nav.mobile-bar a.wa` | Barra Mobile — WhatsApp | `whatsapp` | `https://wa.me/393899454837?text=Ciao%20Lido%20Azzurro!` | `lidoOpenCrisp('hero-chat')` | `hero-chat` | `lido_whatsapp_click` | `wired_first_pass` |
| `tp-mobile-bar-phone` | Mobile Bar | `nav.mobile-bar` | Barra Mobile — Chiama / Call | `phone` | `tel:+39095340972` | — | — | `lido_phone_click` | `wired_first_pass` |
| `tp-mobile-bar-directions` | Mobile Bar | `nav.mobile-bar` | Barra Mobile — Direzioni / Directions | `maps` | `https://www.google.com/maps/dir/?api=1&destination=...` | — | `come-arrivare` | `lido_maps_directions_click` | `live_external` |
| `tp-global-crisp-widget` | Global Crisp Chat | `client.crisp.chat/l.js` | Chat AI & Live Crisp (Widget Globale) | `crisp_chat` | `client.crisp.chat/l.js` (`3a498d84-c9e8-4988-bf2a-a3e02620b57f`) | `wa.me/393899454837` | `global-chat` | `lido_crisp_open` | `wired_first_pass` |
| `tp-global-crisp-wa-plugin` | Global Crisp Chat | Crisp Plugins | Crisp WhatsApp Business (`+39 389 945 4837`) | `crisp_chat` | Crisp Dashboard → Plugins → WhatsApp Business | `https://wa.me/393899454837` | `whatsapp-inbox` | `lido_whatsapp_crisp_sync` | `phase2_wp` |
| `tp-global-ga4-sitekit` | Global Crisp Chat | `window.dataLayer` | Tracciamento GA4 / GTM (`lido_touchpoint`) | `analytics` | `dataLayer.push({ event: 'lido_touchpoint', ... })` | — | — | `lido_touchpoint` | `phase2_wp` |
