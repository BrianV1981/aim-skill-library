---
name: aim-static-site
description: >
  Build, optimize, QA-test, and ship fast static launch/brand sites (HTML +
  CSS design tokens + vanilla JS) to Cloudflare Pages with self-hosted WOFF2
  fonts, <=160 KiB WebP assets, 320px zero-overflow Playwright QA, SEO/JSON-LD,
  and llms.txt. Pairs with official Cloudflare plugin skills/MCP (wrangler,
  cf-cli, cloudflare-one, cloudflare-email-service) rather than duplicating them.
  Use when asked to build or ship a static website, launch page, press kit, or
  Cloudflare Pages site. Slash: /aim-static-site.
---

# `aim-static-site`

> **MANDATE:** Ship fast, distinct, brand-native static sites — never generic bloated templates, never heavy frameworks on public marketing pages, never unverified layouts.

Companion templates & QA script: [`references/QA_HARNESS.md`](references/QA_HARNESS.md). Read it when scaffolding `_headers`, `_redirects`, media recipes, or `tests/test_site_qa.py`.

---

## 1. Architecture & Non-Generic Design Rules

1. **Lean Static Stack:** Semantic HTML5, **one** CSS design-token file (`css/tokens.css`), one layout stylesheet (`css/site.css`), and vanilla ES6 progressive enhancement (`js/main.js`). Keep initial above-the-fold payload near **~300 KiB**.
2. **Distinct Layout Geometry:** Choose a deliberate spatial rhythm per brand (alternating dark/paper bands, asymmetric editorial grids, split heroes, interactive media players, or tabbed data ledgers) — never clone one boxed SaaS skeleton with a color swap.
3. **Self-Hosted Fonts Only:** Store `.woff2` font files in `src/assets/fonts/` with `font-display: swap`. Zero external Google Fonts CDN calls.
4. **Honest Copy & Zero Fake Forms:** Plain-English, brand-specific copy. Zero raw Markdown backticks inside rendered HTML. Never ship dummy forms that silently discard submissions or client-side unlock passcodes.
5. **Delegate Cloudflare Platform Ops:** Do **not** duplicate official Cloudflare docs. Use installed Cloudflare plugin skills (`wrangler`, `cf-cli`, `cloudflare-email-service`, `cloudflare-one`, `web-perf`) and the Cloudflare MCP server for DNS, Email Routing, Access policies, and Workers config.

---

## 2. Asset & Performance Budgets

- **Images (WebP):** Resize to `<= 1200 px` wide (portraits `<= 320 px`), convert to WebP (`-q 76–84`), enforce **`<= 160 KiB`** per WebP file. Set explicit `width` and `height` attributes on every `<img>` to prevent CLS (`0`).
- **Hero Video (Optional):** `ffmpeg` `1280×720` H.264, `-an -movflags +faststart`, **`< 725 KiB`**, WebP poster image, lazy-started via `IntersectionObserver`. Always honor `prefers-reduced-motion` and `navigator.connection.saveData`.
- **Audio Previews (Optional):** Encode mono `64 kbps` `32 kHz` MP3 (plays cleanly on Safari/iOS as well as Chromium/Firefox), `preload="none"` so initial page weight pays **0 bytes** until clicked.
- **Cloudflare Pages Limit:** Every deployed file must stay strictly under **`25 MiB`**. Offload large media to R2 or an external host.

---

## 3. Mobile, Accessibility & Discovery Baseline

- **320px Zero Overflow:** `document.documentElement.scrollWidth == 320` on **every** route at a `320×800` viewport. Apply `overflow-wrap: anywhere` and `min-width: 0` on prose/grid children.
- **Never Clip Hero CTAs:** Do **not** put `max-height` on hero containers; use `min-height: 100svh` so CTAs remain reachable on short viewports.
- **Accessibility:** Skip-to-content link, semantic `<header>/<nav>/<main>/<footer>`, visible `:focus-visible` outlines, descriptive `alt` text, `aria-expanded` / `aria-pressed` / `aria-selected` on interactive controls, and `prefers-reduced-motion: reduce` support.
- **Discovery & Security:** Include `_headers` (security headers + immutable caching on fonts/versioned assets), `_redirects`, `robots.txt`, `sitemap.xml`, `llms.txt`, canonical tags, OpenGraph/Twitter meta (`1200×630` JPG), and valid `JSON-LD` (`Organization` / `WebSite` + product/software schema).
- **Lighthouse Targets:** Mobile & Desktop Performance **94+**, Accessibility / Best Practices / SEO **100**, CLS **0**. Always prefix Lighthouse with **`TMPDIR=/tmp`** on WSL so Windows-style temp folders are not written into the repo.

---

## 4. Scaffold, QA & Deploy Workflow

```text
1. Scaffold:
   <site-repo>/
   ├── README.md
   ├── src/
   │   ├── index.html          # + clean sub-pages (e.g. docs, press-kit, transparency)
   │   ├── css/{tokens,site}.css
   │   ├── js/main.js
   │   ├── assets/{fonts,img,audio,video}/
   │   ├── _headers  _redirects  robots.txt  sitemap.xml  llms.txt
   └── tests/test_site_qa.py

2. Convert assets & verify budgets (see references/QA_HARNESS.md).
3. Run automated QA BEFORE deploy:
   python3 -m pytest -v tests/test_site_qa.py
   # Verifies: 200 OK every route, scrollWidth == 320, <= 160 KiB WebP,
   # zero console/page errors, zero broken images, valid JSON-LD, zero stray backticks.
4. Visually inspect screenshots (1440×900 hero + full page + 320×800 mobile).
   Fix overflow, wrapping, contrast, or framing issues; bump CSS/JS ?v= query strings; re-run QA.
5. Commit cleanly on main.
6. Deploy to Cloudflare Pages:
   npx wrangler login
   npx wrangler pages project create <project> --production-branch main
   npx wrangler pages deploy ./src --project-name <project>
7. Domain, Mail & Private Preview (via Cloudflare Dashboard / MCP):
   - Attach custom domain -> proxied CNAME to <project>.pages.dev, SSL Full (strict).
   - Enable free Email Routing for hello@<domain> if forwarding is needed.
   - Protect private staging/tester subdomains with Cloudflare Access email allowlists.
   - Set apex SPF/DMARC (p=quarantine) even when sending no outbound mail.
8. Live Smoke Check: fetch live HTTPS routes, confirm headers/CSP/caching, audio/images 200 OK.
```

---

## 5. Traps to Avoid

- **Raw bash `$` prices:** Always single-quote bash strings containing `$19.99`-style amounts so the shell does not expand `$1`.
- **WSL Lighthouse temp junk:** Prefix with `TMPDIR=/tmp` when invoking Lighthouse on WSL.
- **Unclosed browser tabs:** When inspecting with `aim-browser`, reuse one tab lease and always `--release-tab <lease>` when done.
- **Shared-host blast radius:** Keep standalone launch sites isolated on Cloudflare Pages free edge rather than piling them onto unrelated shared WordPress servers or production pilot VMs.
