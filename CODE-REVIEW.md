# Controls D. Automation — Website Code Review

**Reviewed revision:** `326befc` ("Declare smooth route scrolling"), branch `main`, clean working tree
**Scope:** 145 tracked files — 14 route groups, 12 content modules, 3 API routes, 11 components, 2 tooling scripts
**Method:** full read of every source file; three independent passes (server/API security, front-end/Next 16 correctness, content-data integrity) with live HTTP verification of every remote asset and download URL.

### Verification limits — read this first

- **`node_modules` is not installed.** No `.next`, no `next-env.d.ts`. This checkout has never been built. `lint`, `build`, and `tsc` **have not been run**, so no finding here is backed by a compiler or a test run.
- The `AGENTS.md` instruction to read `node_modules/next/dist/docs/` **could not be followed** — that path does not exist yet. Next 16 claims below rest on the code alone rather than the bundled docs.
- Outbound TLS from PowerShell is blocked in this environment and image content types cannot be fetched, so the **subject matter** of the seven live Unsplash photos is unverified. Only the 404s are asserted as hard failures.
- `npm run dev` fails in PowerShell on this machine: `npm.ps1` is blocked by execution policy. Use `npm.cmd`, or `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.
- Verified by execution rather than inspection: the timezone/date defect (ran it), the repository's public visibility (GitHub API), byte-level asset duplication (SHA-256), and every dead URL (HTTP).

---

## P0 — Broken, lost, or legally exposed right now

### P0-1 · Every form submission is silently discarded in production

[src/lib/submissions.ts:4](src/lib/submissions.ts#L4) derives `isServerless` from `process.env.VERCEL`. On Vercel that is true, so [lines 8-11](src/lib/submissions.ts#L8-L11) do `console.info(...)` and return — no file, no email, no webhook, no database. Meanwhile [contact/route.ts:44-53](src/app/api/contact/route.ts#L44-L53) swallows persistence errors and returns success anyway, and the UI tells the visitor:

> "Thanks — your message was received. We will follow up using the contact details you provided."

The license path is the same ([license-orders.ts:85-91](src/lib/license-orders.ts#L85-L91)) while the pricing page promises *"we will follow up with payment instructions and your license key."* `readJsonArray` also returns `[]` serverless, so visitor reviews never appear.

**Impact:** the site's entire lead-generation and software-order funnel drops every submission while reporting success to the customer.

**Fix:** send to a transactional email provider (Resend/Postmark) and **never return success unless delivery succeeded**. On failure, surface an error and show the phone number.

### P0-2 · Customer PII is published to a public GitHub repository

`data/contact-submissions.json` and `data/review-submissions.json` are **git-tracked and not gitignored** (`git check-ignore` returns no match). GitHub API confirms `KphungFROMM/Controls-D-Automation` is `"private": false`, `"visibility": "public"`.

A single local form submission writes a real customer's name, email, phone, company, and message into a tracked file. The next `git add -A && git commit && git push` publishes it permanently into git history, where it is world-readable and effectively unremovable. `data/license-requests.json` (contact details **plus Machine ID**) behaves identically once created.

**Status:** confirmed that no real submissions have been committed yet — the files are still `[]`. No history rewrite needed.

**Fix:** add `data/*.json` to `.gitignore` with a committed `.gitkeep`.

### P0-3 · Anyone can post an auto-approved 5-star testimonial

[src/app/api/reviews/route.ts:40-46](src/app/api/reviews/route.ts#L40-L46) hardcodes `approved: true` with no auth, no moderation, no rate limit, and **no maximum length** (`comment.length < 12` is the only bound). Reviews then render on `/reviews` and the home page.

Two exposures: arbitrary text injected as your own customer testimonials, and unbounded writes — `persistJsonArray` re-reads and rewrites the entire JSON file on every POST, so a trivial script exhausts disk and memory. Same unbounded-input, no-rate-limit pattern on contact and license endpoints.

**Fix:** store as `approved: false`, moderate by pasting keepers into [content/reviews.ts](content/reviews.ts), add a honeypot + minimum time-on-form, and cap field lengths.

### P0-4 · The paid-license funnel has no fulfillment path

`/api/license-request` creates a `pending_payment` order and returns an `orderId`, but there is no payment integration (`checkoutProvider: "manual"`), no owner notification, and no admin view. The only trace is a JSON file on whichever machine handled the request. The pricing page actively solicits orders for $99–$3,999 SKUs.

### P0-5 · Homepage hero image is a hard 404

[src/app/page.tsx:75](src/app/page.tsx#L75) — `https://images.unsplash.com/photo-1581092921461-eab62e97a782?auto=format&fit=crop&w=2000&q=80` returns **404** (verified 3×). It is a CSS `background-image`, so it **degrades silently** — visitors see the dark gradient overlay, no photo, no broken-image icon. This is the LCP element on the site's most valuable page.

**Fix:** download to `public/hero/` and reference locally so it cannot rot.

### P0-6 · Automotive industry hero is a hard 404

[content/industries.ts:247](content/industries.ts#L247) — `photo-1486262715619-67b85e0b08aa` returns **404** (verified 4×, including without query params). Rendered via `<Image src={industry.image} fill priority>` at [industries/[slug]/page.tsx:43-50](src/app/industries/[slug]/page.tsx#L43-L50), so `/industries/automotive` shows a broken hero. The other seven industry photos return 200.

### P0-7 · All three KonnectOEE trial downloads are broken

[content/software.ts:416-417](content/software.ts#L416-L417) sets `version: "1.0.1"` and builds the URL from `RELEASE_BASE` = `.../releases/download/v1.0.0`. That release publishes `KonnectOEE-Setup-1.0.0.exe`; the `1.0.1` asset **does not exist → HTTP 404** (verified). All three "Download trial" CTAs for OEE 404.

**Structural cause:** a single shared `RELEASE_BASE` cannot express per-product versions. The four other installers (BootP, ModbusTools, NetworkScan, PIDTuner at 1.0.0) all resolve correctly.

**Fix:** correct to `KonnectOEE-Setup-1.0.0.exe` / `version: "1.0.0"`, or publish v1.0.1 and make the release base per-product.

### P0-8 · Fabricated content is live and labelled as such

- [content/projects.ts:118](content/projects.ts#L118) — the `beverage-line-scada-consolidation` summary begins with the literal prefix **"Realistic sample engagement: "**. The other three projects carry no qualifier, so the site implies those are real while confessing this one is invented.
- [content/reviews.ts](content/reviews.ts) — three reviews with plausible names and employers ("Morgan Ellis / Midwest Packaging Co.", "Priya Nandakumar / Riverbend Treatment Plant", "Chris Delgado / Northline Manufacturing") are published as *"Customer ratings and feedback"* with a computed 4.7 average. [README.md:70](README.md#L70) calls them "Seed / editorial reviews."
- [content/partners.ts](content/partners.ts) — all four partners are placeholders (`status: "placeholder"`) rendered as the live "Current partners / Partner network," each showing a literal box reading **"Partner"** instead of a logo. `status` is never read.

Publishing invented testimonials is the largest legal exposure on the site — the FTC's rule on fake reviews carries civil penalties per violation.

**Fix:** decide each one's fate — remove, relabel as anonymized composites, or replace with real content. Then delete the fake-review endpoint's auto-approval (P0-3).

### P0-9 · KonnectSymbols ownership conflict

[content/symbols.ts:12](content/symbols.ts#L12) calls KonnectSymbols "a Controls D Automation product." The live konnectsymbols.com footer reads *"© 2026 Kim Phung. KonnectSymbols is independently operated."* Rendered at [/products/symbols](src/app/products/symbols/page.tsx#L110). **Resolve ownership/attribution before this claim stays published.**

---

## P1 — Significant defects

### P1-1 · Wrong canonical domain in three places

`metadataBase`, `robots.ts`, and `sitemap.ts` all hardcode `https://controls-d-automation.vercel.app` ([layout.tsx:38](src/app/layout.tsx#L38), [robots.ts:9](src/app/robots.ts#L9), [sitemap.ts:7](src/app/sitemap.ts#L7)) while the business address is `@controlsdautomation.com`. Every canonical URL, OG image, and sitemap entry points search engines at the preview domain. **Fix:** move the base URL into [src/lib/site.ts](src/lib/site.ts) as the single source.

### P1-2 · Dates render a day early for US visitors, with hydration mismatches

[ProjectCard.tsx:16](src/components/ProjectCard.tsx#L16) and [ReviewsClient.tsx:51](src/components/ReviewsClient.tsx#L51) call `new Date(date).toLocaleDateString(...)` on date-only strings, which parse as UTC midnight. Verified on this machine (Eastern): UTC → `Dec 2`, local → `Dec 1`.

- `ReviewsClient` is a client component: server renders "Dec 2," browser hydrates to "Dec 1" → **React hydration error**.
- `ProjectCard` is rendered under the client-side `ProjectsFilter` on `/projects` → **same mismatch**.
- `projects/[slug]/page.tsx:58` is pure server — no mismatch, but it bakes the build machine's timezone into prerendered HTML.

**Fix:** format in the data layer, or pin `timeZone: "UTC"`.

### P1-3 · `Reveal` renders most of the site invisible without JavaScript

[globals.css:237-248](src/app/globals.css#L237-L248) sets `.reveal { opacity: 0 }`, cleared only by [Reveal.tsx:23](src/components/Reveal.tsx#L23) inside a `useEffect`. `Reveal` wraps the page h1/lede and most sections on every page. With JS off, blocked, or erroring, **every page renders blank.** The `IntersectionObserver` construction is also unguarded, and there is no `error.tsx`, so a throw in `useEffect` unmounts the tree.

**Fix:** invert the default — visible in CSS, hidden only once JS confirms it can animate.

### P1-4 · `StatsCounter` server-renders zeros as your headline numbers

[StatsCounter.tsx:19](src/components/StatsCounter.tsx#L19) starts at `useState(0)` and renders the animated value. The initial HTML for [page.tsx:379](src/app/page.tsx#L379) therefore contains **"0 Years delivering control systems", "0+ Systems commissioned", "0.0%"**. Wrong for non-JS crawlers, print, and any observer failure — plus a visible flash of zeros on first paint. The count-up also has **no `prefers-reduced-motion` check**.

**Fix:** seed state with the real value and animate only on the client.

### P1-5 · The star rating contradicts the number beside it

[StarRating.tsx:17](src/components/StarRating.tsx#L17) uses `Math.round(rating)`, so a 4.7 average renders **five gold stars next to the text "4.7"** ([page.tsx:440-441](src/app/page.tsx#L440-L441)) and announces *"5 out of 5 stars."*

### P1-6 · No privacy policy or terms, while collecting personal data

No `/privacy` or `/terms` route exists and there is no mention of privacy or cookies anywhere in `src`. The site collects name, email, phone, company, message, and a license Machine ID, and markets nationally. CalOPPA requires a privacy policy for commercial sites collecting PII from California residents; CCPA/CPRA adds obligations.

### P1-7 · No `metadata` export on the home page

Every other route defines one. The highest-value page inherits the generic layout title and description. [not-found.tsx](src/app/not-found.tsx) has none either.

### P1-8 · Open Graph is identical on all 20+ routes

[layout.tsx:32-37](src/app/layout.tsx#L32-L37) is the only `openGraph` block in the codebase and **no page overrides it**. Every link shared to LinkedIn, Teams, or email produces the same undifferentiated preview card.

### P1-9 · Eight indexable duplicate pricing pages, no canonical anywhere

The `?sku=<id>` links generated from [pricing/page.tsx](src/app/products/software/pricing/page.tsx#L87) and two components produce variant URLs serving byte-identical HTML and metadata (the SKU is applied client-side by `useSearchParams`). `alternates.canonical` appears **zero times** in `src`. **Fix:** one canonical tag on that route.

### P1-10 · Auto-scrolling marquee cannot be paused (WCAG 2.2.2)

[PlatformCarousel.tsx:5](src/components/PlatformCarousel.tsx#L5) duplicates the list; [globals.css:310-316](src/app/globals.css#L310-L316) runs a 28s infinite `translateX` paused **only on `:hover`**. Keyboard focus does not pause it and no control exists. The duplication also puts each platform link in the tab order **twice**.

### P1-11 · `prefers-reduced-motion` covers 2 of 5 animations

[globals.css:318-326](src/app/globals.css#L318-L326) disables only `.partner-track` and `.hero-media`. Still active: `.fade-up`, `.nav-enter`, the `.reveal` transition, `scroll-behavior: smooth`, and the JS counter.

### P1-12 · Pricing page lists NetworkScan twice

`freeProducts` matches `(isFree || freeForever)` and `paidProducts` matches `pricingSkuIds.length > 0` ([pricing/page.tsx:43-48](src/app/products/software/pricing/page.tsx#L43-L48)). `network-scan` has **both** `freeForever: true` ([software.ts:302](content/software.ts#L302)) and `pricingSkuIds` ([software.ts:314](content/software.ts#L314)), so it appears in the free band *and* the Full-license grid. Arguably intentional for its hybrid model; it reads as a duplicate card.

### P1-13 · Stale product claims and a dead catalog link

[content/symbols.ts:10,14](content/symbols.ts#L10) advertises *"71 Modern SCADA symbols live."* The live site shows **2,802 symbols / 6 packs**, Animated pack **800 live**, Guest tier **12 visible**. [symbols.ts:6](content/symbols.ts#L6) `catalogUrl` → `/catalog` **404s** (live path is `/library`) and is used as an href twice. The 71 figure survives only inside the stale screenshot `symbols/hero.png`, which also shows a nav item the live site no longer has.

### P1-14 · Marketing screenshots show errors and pre-alpha state

- `edge/designer-canvas.png` visibly reads **"v0.1.0 native draft"**, a **"DriverHost not found (offline design OK)"** banner, and status bar **"Runtime: DriverHost offline"** — contradicting its declared `version: "Preview"`.
- `oee/dashboard-supervisor.png` shows a live error banner: **"Using default reasons — line catalog unavailable."**
- The release notes warn installers are **unsigned** (SmartScreen "Unknown publisher"), which no content file mentions — the #1 expected support call.

### P1-15 · Dangling foreign key: `desktop-bundle`

Two SKUs carry `productSlug: "desktop-bundle"` ([software.ts:133,142](content/software.ts#L133)) but no such entry exists in `softwareProducts[]`. `getSoftwareProduct("desktop-bundle")` returns `undefined` while `getSkusForProduct("desktop-bundle")` returns two SKUs. The bundle exists only as the separate `desktopBundle` const ([software.ts:573](content/software.ts#L573)). Also, its SKU label "Desktop Bundle" does not match `desktopBundle.name` = **"Desktop Commissioning Bundle"** — and that label is what the customer sees in the order form and the persisted order.

### P1-16 · Latent empty-`href` bug

Coming-soon products carry `downloadUrl: ""`. [SoftwareProductHero.tsx:59](src/components/SoftwareProductHero.tsx#L59) and [products/software/[slug]/page.tsx:124](src/app/products/software/[slug]/page.tsx#L124) guard the download link only with `!comingSoon`, while [SoftwareProductCard.tsx:13-16](src/components/SoftwareProductCard.tsx#L13-L16) correctly checks `Boolean(product.downloadUrl)`. **No `href=""` renders today** — it is safe only because `comingSoon` happens to be true. The moment a product flips to publishable without a URL, two pages emit a link that reloads the page. **Fix:** one shared `canDownload(product)` helper.

### P1-17 · 20 asymmetric service↔industry relations

`service.relatedIndustries` drives `/services/[slug]`; `industry.services` drives `/industries/[slug]`. They disagree in 20 places. `getIndustriesByService()` ([industries.ts:256-258](content/industries.ts#L256-L258)) — the function that would use the industry side — is **never imported**.

- **Service claims it, industry doesn't reciprocate (16):** `hmi`→material-handling; `scada`→manufacturing; `system-integration`→general-industrial; `migrations`→manufacturing, water-wastewater, general-industrial, food-beverage; `commissioning`→manufacturing, packaging; `diagnostics`→manufacturing, material-handling; `maintenance`→food-beverage. (`plc` is fully reciprocal.)
- **Industry lists it, service doesn't reciprocate (4):** `pharmaceutical`→plc, scada; `automotive`→system-integration, migrations.

**Effect:** `/services/migrations` advertises four related industries that never link back to it, and vice versa.

### P1-18 · Broken headings and redundant links

- **Heading order:** `/projects` goes h1 → h3 (no h2 exists until the trailing CTA block). `/partners`, `/products/software`, and `/about` each end with an h3 → h2 inversion.
- **Redundant links:** `/industries` renders **three separate links to the same target** per card, one named only by a photo's alt text. `ProjectCard` does the same twice.
- **Filters change silently:** [ProjectsFilter.tsx:64-72](src/components/ProjectsFilter.tsx#L64-L72) re-renders with no `aria-live` region and no result count.
- **Star state is colour-only:** filled and empty use the identical `★` glyph, distinguished only by colour (WCAG 1.4.1).
- **`aria-label` on a roleless `<div>`:** [StarRating.tsx:12-15](src/components/StarRating.tsx#L12-L15) — not allowed on `role="generic"`, so several screen readers ignore it.
- **No skip-to-content link** despite the header rendering two nav landmarks.

### P1-19 · No security headers

[next.config.ts](next.config.ts) defines only `images.remotePatterns` — no CSP, HSTS, `X-Frame-Options`/`frame-ancestors`, `Referrer-Policy`, or `X-Content-Type-Options`.

### P1-20 · Company name misspelled in 4 content files

Canonical is **"Controls D. Automation"** ([site.ts:2](src/lib/site.ts#L2)). The period is missing in [software.ts:49](content/software.ts#L49), [symbols.ts:12](content/symbols.ts#L12), [faqs.ts:18](content/faqs.ts#L18), and [reviews.ts:18](content/reviews.ts#L18) — all user-visible. Everything in `src/` uses the canonical form, so the defect is concentrated in the content layer. [README.md:1,3](README.md#L1) also uses the wrong form.

---

## P2 — Quality and maintainability

- **Bundle "separately" totals are hardcoded arithmetic.** [software.ts:580-581](content/software.ts#L580-L581). **Currently correct** (verified: $527 / $1,047 vs bundle $399 / $799 — a 24.3% / 23.7% saving). But change one SKU price and the struck-through comparison silently becomes false advertising. Derive from `pricingSkus`.
- **Case-study bodies ship to every visitor.** `/projects` passes the full `Project[]` — including `challenge`, `solution`, `results`, `process` that `ProjectCard` never renders — into the client component, landing the entire content file in the RSC payload.
- **Brand generator is fragile three ways.** [generate.mjs:5](scripts/horizon-d/generate.mjs#L5) imports `sharp`, **not declared in `package.json`** (resolves only as Next's transitive optional dep). [Line 8](scripts/horizon-d/generate.mjs#L8) reaches into `node_modules/next/dist/compiled/@next/font/dist/fontkit`, a private unexported Next internal. [Line 9](scripts/horizon-d/generate.mjs#L9) reads hardcoded `C:/Windows/Fonts/bahnschrift.ttf` — Windows-only, and the wordmark's letterforms are outlined from **Bahnschrift, a licensed Microsoft font**. Worth an IP review.
- **Generator doesn't update the live site.** It writes only into `concept-kit-horizon-d/`, yet `public/branding/logo.svg` is byte-identical (SHA-256 match) to `concept-kit-horizon-d/logos/svg/horizon-d-horizontal.svg`. The copy into `public/` is manual and undocumented, so regenerating silently leaves the deployed logo stale. The generator is also not wired to any npm script.
- **773 KB zip duplicates a 33-file directory.** `deliverables/Controls-D-Horizon-D-Concept-Kit.zip` repackages `concept-kit-horizon-d/` exactly; both are tracked.
- **All FKs are plain `string`,** so a dangling reference compiles — and one already exists (P1-15). `Industry.services`, `Service.relatedIndustries`, `Project.industry`/`.platforms`/`.services`, `PricingSku.productSlug`, `SoftwareProduct.pricingSkuIds` are all unconstrained. Slug unions or a relation-integrity test would prevent the whole class.
- **Project `platforms` uses display names, not slugs** ("Rockwell Automation", not `rockwell`). Nothing resolves them today, but a future `platforms.find(p => p.slug === ...)` silently returns undefined.
- **Three overlapping booleans** (`isFree` + `freeForever` + `comingSoon`) can express nonsense; `getAccessBadge` resolves conflicts by checking `comingSoon` first. `edge` is already self-contradictory (`isFree: false` while its summary calls the designer free).
- **Dead fields:** `partners[].status` (never read), `konnectSymbols.slug` (never read).
- **Two project↔industry mismatches:** the packaging project lists `hmi` which its industry doesn't declare; the manufacturing project lists `migrations`/`commissioning`, neither declared.
- **Home page omits KonnectReports** from its hand-listed suite ([page.tsx:269-291](src/app/page.tsx#L269-L291)) while the paragraph above says "Edge and Reports are coming soon." `/products` renders all 7 dynamically — the two will drift.
- **Project coverage gaps:** 4 of 8 industries have no project; all 4 projects are `featured: true`, so the home page's `.slice(0,3)` silently drops the fourth.
- **Home-page rating can diverge from `/reviews`:** [page.tsx:63-64](src/app/page.tsx#L63-L64) computes from `getApprovedReviews()` with no submissions, while `/reviews` is `force-dynamic` and merges them.
- **Unlayered element selectors force `!important`.** [globals.css:53-61](src/app/globals.css#L53-L61) sets `color: var(--navy)` on `h1..h4` outside any `@layer`, beating Tailwind's layered utilities — hence `!text-white` at [page.tsx:88](src/app/page.tsx#L88) and a bespoke shim at [globals.css:63-67](src/app/globals.css#L63-L67) which lists only `h1,h2,h3` while the navy rule includes `h4`. No `<h4>` exists in `src` today, so the trap is latent.
- **No max content width.** `.site-wrap { max-width: none !important }` ([globals.css:172](src/app/globals.css#L172)) lets text run the full viewport — unreadable on ultrawide, and the `!important` fights Tailwind's `max-w-*`.
- **No JSON-LD beyond FAQPage.** The home page's real `Review`/`AggregateRating` data has no schema.org markup.
- **Sitemap `lastModified: new Date()`** on every static route is a weak freshness signal (project routes correctly use `project.date`).
- **Annual→perpetual ratio is consistent** across products (~2×) and no price is hardcoded in `src/` — both good.
- **Dead assets:** `public/` — `next.svg`, `vercel.svg`, `globe.svg`, `window.svg`, `file.svg`, `branding/mark.svg`, `branding/app-icon.png`, `software/branding/logo.svg`, `software/branding/app-icon-180.png`, `software/branding/favicon-32.png`. The live icons come from `src/app/icon.png`, `favicon.ico`, `apple-icon.png`. README references a `public/partners/` directory that **does not exist**.
- **Stale README:** omits five live routes, never mentions the license-request API or `data/license-requests.json`, claims the logo "lives at `public/branding/logo.png"` (header/footer use the SVGs), and its "Logo TBD" text does not exist in the code.
- **No tests, no CI.** No `.github` directory, no test runner.
- **Housekeeping:** 4 stale `cursor/*` remote branches; GitHub Pages enabled on the public repo; `Company Branding.png` loose at repo root.

---

## P3 — Polish

- `generateMetadata` fallbacks return one-word, description-less titles (`"Service"`, `"Industry"`, `"Project"`, `"Software"`) for unknown slugs. Next 15/16 allows `notFound()` inside `generateMetadata` — prefer that.
- Redundant `?? ""` on non-nullable indexes ([software/[slug]:43](src/app/products/software/[slug]/page.tsx#L43), [SoftwareProductCard.tsx:79](src/components/SoftwareProductCard.tsx#L79), [SoftwareProductHero.tsx:16](src/components/SoftwareProductHero.tsx#L16)).
- `Reveal`'s `className` prop is never passed anywhere.
- `--font-display: var(--font-display)` ([globals.css:34](src/app/globals.css#L34)) is self-referential — but **latent, not live**: every call site uses the arbitrary value `font-[family-name:var(--font-display)]`, so the theme variable is never consumed. `--font-sans` is likewise unused.
- Two different CTAs for NetworkScan on one page: "Full from $129" (hero) vs "Upgrade to Full" (aside). Capitalization drifts between "Download free" and "Download Free"; trial products get no download link on suite cards.
- Delta-glyph drift in project metrics: `↓35%`, `↓40%`, `↓28%` but `−38%` (U+2212) for alarm count.
- OEE's trial is capacity-limited while ModbusTools/PIDTuner are time-limited, with no customer-facing explanation.
- `SoftwareScreenshotGallery` renders `alt` and an identical `figcaption`, so descriptions are announced twice.
- Unused `sizes` on a `display:none` image at [pricing/page.tsx:69-77](src/app/products/software/pricing/page.tsx#L69-L77).
- All project dates are 2025 — the newest case study is ~11 months stale.
- Installers are unsigned; no content mentions the SmartScreen warning.

---

## Duplication map — refactor backlog

1. **FAQ accordion, byte-identical:** [faq/page.tsx:50-70](src/app/faq/page.tsx#L50-L70) vs [services/[slug]/page.tsx:103-123](src/app/services/[slug]/page.tsx#L103-L123). → `<FaqAccordion />`
2. **Detail hero / breadcrumb shell, byte-identical classes:** four copies — [services/[slug]:40-52](src/app/services/[slug]/page.tsx#L40-L52), [projects/[slug]:41-43](src/app/projects/[slug]/page.tsx#L41-L43), [SoftwareProductHero.tsx:20-46](src/components/SoftwareProductHero.tsx#L20-L46), plus the image-backed variant at [industries/[slug]:41-63](src/app/industries/[slug]/page.tsx#L41-L63). → `<DetailHero />`
3. **"Related entity" grid:** [services/[slug]:164-186](src/app/services/[slug]/page.tsx#L164-L186) vs [industries/[slug]:122-144](src/app/industries/[slug]/page.tsx#L122-L144); the card class appears a third time at [page.tsx:341](src/app/page.tsx#L341). → `<RelatedGrid />`
4. **Sidebar shell, five copies:** [services/[slug]:130](src/app/services/[slug]/page.tsx#L130), [industries/[slug]:95](src/app/industries/[slug]/page.tsx#L95), [projects/[slug]:130](src/app/projects/[slug]/page.tsx#L130), plus variants at [products/symbols:121](src/app/products/symbols/page.tsx#L121), [products/software/[slug]:99](src/app/products/software/[slug]/page.tsx#L99). → `<DetailAside />` + `<RelatedLinks />`
5. **Numbered step list, three copies:** [services/[slug]:86-95](src/app/services/[slug]/page.tsx#L86-L95), [projects/[slug]:115-124](src/app/projects/[slug]/page.tsx#L115-L124), [products/software/[slug]:81-93](src/app/products/software/[slug]/page.tsx#L81-L93). → `<StepList />`
6. **Bordered bullet list, nine copies** of two class strings; the whole "Capabilities" block is duplicated between [products/symbols:83-106](src/app/products/symbols/page.tsx#L83-L106) and [products/software/[slug]:52-76](src/app/products/software/[slug]/page.tsx#L52-L76). → `<FeatureList />`
7. **`fromPrice` + `pricingHref` computed three times:** [SoftwareProductCard.tsx:7-10](src/components/SoftwareProductCard.tsx#L7-L10), [SoftwareProductHero.tsx:12-16](src/components/SoftwareProductHero.tsx#L12-L16), [products/software/[slug]:39-43](src/app/products/software/[slug]/page.tsx#L39-L43). → move into `content/software.ts`
8. **Feature-card shell, four copies** at [page.tsx:195](src/app/page.tsx#L195), [page.tsx:239](src/app/page.tsx#L239), [products/page.tsx:34](src/app/products/page.tsx#L34), [products/page.tsx:86](src/app/products/page.tsx#L86).
9. **Hand-rolled duplicate of an existing component:** [products/page.tsx:167-193](src/app/products/page.tsx#L167-L193) re-implements [SoftwareProductCard.tsx:20-34](src/components/SoftwareProductCard.tsx#L20-L34).

---

## Verified correct — do not churn on these

**Next 16 / React 19:**
- `params` is awaited in **8 of 8** occurrences, all typed `Promise<{ slug: string }>` — no synchronous destructuring anywhere. No page reads `searchParams`.
- All four dynamic routes have `generateStaticParams` + `generateMetadata` + `notFound()`.
- `useSearchParams` is inside `<Suspense>` in **3 of 3** cases. Client boundaries are exactly right; the one `force-dynamic` is justified.
- `layout.tsx` uses Next 16's generated `LayoutProps<"/">`.

**Images:** every `next/image` is either `width`+`height` or `fill` with `sizes`, and every `fill` parent is positioned. All remote images are on the Unsplash allowlist; all 16 content-referenced local screenshots exist on disk. `public/branding/logo.png` is genuinely 1600×362 as declared. `logo.svg` and `logo-reversed.svg` are the same byte length but genuinely different files (different fills — the reversed variant is correct).

**Code quality:** no `any`, no `@ts-ignore`, no non-null assertions, no `Math.random()`, no `Date.now()` in a render path. No division by zero (`getAverageRating` guards empty). No duplicate React keys — every keyed array and all 22 FAQ questions checked. No interactive `div`/`span` with `onClick`. No missing form labels. No `outline: none` anywhere, so focus stays visible. `<details>`/`<summary>` accordions keep native keyboard semantics. No commented-out code.

**Other:** all `target="_blank"` links carry `rel="noreferrer"`. The license endpoint re-resolves the SKU server-side, so prices can't be tampered with. Only one `dangerouslySetInnerHTML`, with static content. No "Lorem ipsum", "TODO", "FIXME", or "example.com" anywhere. All dates are well-formed ISO and in the past. SKU ids are unique, product↔SKU back-references are consistent, bundle arithmetic is correct, and no price is hardcoded in `src/`.

---

## Suggested sequence

1. **Stop the bleeding** — P0-1 (durable delivery), P0-2 (gitignore `data/`), P0-3 (moderation + limits), P0-5/6/7 (the three dead URLs). Small diff, all high impact.
2. **Resolve the content and legal questions** — P0-8 (fabricated reviews, projects, partners), P0-9 (KonnectSymbols ownership), P1-6 (privacy policy), P1-13 (stale symbol claims), P1-20 (company name). These need your decisions, not just code.
3. **Fix the rendering and SEO layer** — P1-1/2/3/4/5, P1-7/8/9, P1-18, P1-19.
4. **Refactor and harden** — the duplication map, P2 type-safety, the `/projects` client-payload trim.
5. **Stand up CI** — `tsc --noEmit`, `eslint`, and one relation-integrity test that would have caught P1-15 and P1-17 before they shipped.

---

## Open question blocking the P0-1 fix

Submission delivery needs a decision. Recommendation: **email-first, no database** — Resend (free tier 3,000/mo) routing contact and quote forms to `derick.montes@controlsdautomation.com` with `reply_to` set to the submitter, license requests formatted as orders, and reviews **not** emailed but stored unapproved for paste-in moderation. The one rule that matters more than the provider: never return success unless delivery succeeded.
