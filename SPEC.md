# 8westit.com layout and signup: implementation spec

Prepared 2026-10-31 for Frank (8 West IT, LLC). Base: proposal A (the judges' winner), with grafts from B and C. Every judge concern is resolved in section 1 or in a work package, or is listed under "Needs Frank". Paths are relative to the repository; `BA` = `tools/build-automation.py`; line numbers are main at `e48f551` (they shift after WP2, so locate edits by content). W-numbers are AUDIT.md findings. A-1 is a defect found while writing this spec: the light-surface eyebrow colour `#bd8422` (signup.css:5) is 3.24:1 on white and 2.96:1 on paper at 12.8px.

## 0. Ground rules

**Owner defaults applied.** D1: `deploy/PUBLICATION_HOLD` is never touched; every package merges to main for a later release. D2: `customer-signup.php` links exist only on `/business-signup/` (1) and `/family-signup/` (2, the 2-PC link first). Picks, cards and bands lead only to those two pages, and `/start-here/` keeps its URL. The existing MSP `signup.php` links stay, and none are added. D3: plans reachable from the 365 first screen; no price figure or Founding availability in the hero or meta; every MSP pricing link lands on MSP plans. D4: opt-in prompt with equal buttons; Inter self-hosted. D5: no new events, pageContext or privacy.html promise changes (decisions in 1.9). D6: no new claims, testimonials, contact lines or urgency. D7: "Customer sign in" and "MSP sign in" in all shared chrome; signin.html stays. D8: app pages get chrome, visual system and contrast only. D9: artwork untouched (WebP copies, width/height, lazy loading and woff2 caching only). D10: blog content, blog.js, Plenipo positioning, Service area and the Cloudflare script are out.

**Each work package (WP)** is one pull request to main that leaves the repository green.

**CHECKS** (after every WP):
1. `python tools/build-automation.py && python tools/build-automation.py --check`
2. `python -m unittest discover -s tests -p 'test_*.py' -v` (the full suite in PR CI; the inquiry tests need Linux and PHP mbstring)
3. `node scripts/validate-westalytics-surface.mjs`
4. `node --check` on script.js, automation.js, automation-data.js, westy.js and analytics.js, plus blog/blog.js after any blog run.
5. Greps: no `@@` in public HTML; `customer-signup.php` appears 1× on business and 2× on family (2-PC first); pricing's `signup.php?plan=` values read founding, crew, fleet, harbor; analytics.js contains none of textContent, innerText, innerHTML, FormData, link.href, user_id, user_properties; `git diff --exit-code deploy/PUBLICATION_HOLD`.
6. After a blog run (`node -e "require('./tools/blog-admin/lib/blog-core.js').generateSite()"`), revert lastmod-only hunks in sitemap.xml (blog-core.js:750) and the timestamp-only change to blog/.generated-posts.json.

**Render rig.** Only on Coastline (never desktop Docker). Use a fresh task directory with a CRLF-safe `git archive` of the PR head and a unique Compose project (`sf-wpN-<date>`). The web container is `httpd:2.4` with `AllowOverride All` and `network_mode: none`; a Playwright container joins it with `network_mode: "service:web"`. Pull the images first and run `docker compose -p … down -v` afterwards. Measure after `document.fonts.ready`. Use Chromium for everything, and also WebKit and Firefox for WP4 and WP5. "Prompt open" means a fresh profile; "closed" means `localStorage['8westit.analytics-consent.v1']='denied'`.
- **R-core:** 1440x900, 820x1180 and 390x844, with the prompt open and closed.
- **R-phone:** 375x667, 360x740, 360x640 and 320x568.
- **R-head:** widths 1024, 1101, 1280, 412, 430 and 480, plus WCAG 1.4.12 text spacing at 1024-1280.
- **R-zoom:** 844x390, 200% and 400% (320x256).

**Budget rule (prompt open).**
- At 390x844 and 1440x900, every first-screen pick, Start or "See plans" control ends at least 40px above the prompt's top edge (`.analytics-consent` getBoundingClientRect).
- At 375x667, the first pick or Start and the terms line beside it are fully visible.
- At every size, no Tab stop's rect intersects the prompt's rect.
- Positions quoted below are estimates; the rule is the test.

## 1. Decisions (how the judges' concerns are resolved)

1. **Base A, with new class names (B).** Shared chrome uses `sf-` classes. The header keeps only `site-header` (analytics source "primary_navigation") and the `data-header`, `data-nav-toggle` and `data-nav` hooks that script.js and westy.js use. No legacy `.site-nav`, `.nav-toggle`, `.brand`, `.au-header`, `.wy-header` or trail-nav rule can match.
2. **One versioning scheme.** `/site.css` is unversioned on every page, like styles.css; .htaccess:47-49 already sends no-cache. A CSS edit therefore never rewrites hand-written pages or the blog. Only the font is content-hashed and immutable.
3. **site.css is the last stylesheet everywhere.** For generated pages, `finalize()` inserts it immediately before `</head>`, after every other head patch, and asserts it. Hand-written pages get it in a BA-managed `<!-- sf:head -->` region placed just before `</head>`, and the blog gets it from a BA-written partial after blog-core.js:428.
4. **Generator safety first (C).** WP2 is byte-identical and gated by `git diff --exit-code`. Its `patch()` takes an explicit count. The counts were verified by instrumenting `build()`: every patch matches once, except BA:243 `'Meet Westy'` (2), BA:245 (2), `customer_signin_links()` on pricing (2) and BA:169 `'<a href="/central/">Central</a>'` (0, deleted).
5. **Blog chrome comes from partials (B).** BA writes `tools/site-frame/{head,header,footer}.html` (never deployed: .htaccess:28 and PUBLIC_PATHS). blog-core.js reads them, and `--check` fails while blog/index.html carries stale chrome.
6. **Header CTA.** It is doubled in the markup (A), so the DOM order matches the visual order. It is never a self-link: it jumps to the page's own plan choice, otherwise `/start-here/`. It is drawn as a light outline wherever the page's first screen has its own gold choice (home, start-here, business, family, pricing), so Start and the picks stay the only gold in view. On 365 the desktop header keeps the gold "Book a walkthrough" (Q7 least change), the phone row shows a compact "See plans", and only one header link to `#pricing` is visible at any width. The walkthrough label shortens to a visible "Walkthrough" at 480px and below; its accessible name stays "Book a walkthrough". This replaces A's 381px rule.
7. **Menu collapse (A).** It collapses with `(scripting:enabled)` and falls back to `.nav-ready`, so links never hide without JavaScript. There is `flex-wrap` at every width (WCAG 1.4.12), the menu closes on focus-out, and its max-height subtracts `--consent-reserve`.
8. **Footer.** `analytics_footer` (B) adds `site-footer` only where a footer has it today: the six hand-written pages, the blog and pricing. The MSP variant (365, app pages, Trail, signin) has no customer group, so app pages gain no route to customer signup (D8); "MSP plans" replaces the existing "Pricing". The `extra` slot keeps "Plenipo" (home, /plenipo/) and "Explore apps" (app pages).
9. **D5, written down.**
   - (a) analytics.js:336 also matches `/8-west-it-365/#pricing` and `/pricing.html#msp-plans`. This is the same event, so links that D3 moves stay counted (confirm: Needs Frank).
   - (b) Generated footers keep source_area "page".
   - (c) The customer header "Plans & pricing" stays `/pricing.html#customer-plans` (uncounted, as now).
   - (d) Reported side effects: legacy and MSP "Sign in" clicks split into sandbox_opened (Customer sign in) and suite_signin_clicked (MSP sign in), and the blog header's `/#contact` source disappears.
10. **Analytics prompt.** It is a flush bottom bar (A) inserted after the skip link, or after its opener on privacy (C). Its title is a `<p>`, its role is `region`, and privacy.html:138 loses `aria-haspopup` (C). While it is open, `--consent-reserve` sets body padding and `scroll-padding-bottom`. It becomes static at heights of 500px or less, and focus returns to the opener with an explicit opener argument for Safari (A). It is not placed in the page flow, which would move the page on cold loads.
11. **Focus.** One `--sf-focus` property is set per surface (C): `#f5c569` on navy, navy on gold and on Trail's cream panel, and `#164c77` on light surfaces, including light cards nested in navy heroes.
12. **Picks (B accessibility, A size).** Each link's name stays "Choose business" or "Choose family", the price line is joined with `aria-describedby`, an `::after` overlay makes the whole tile clickable, and a focus ring marks the tile. On phones the tiles use a compact row layout. Components use div, span and strong, never `<p>`, inside heroes and cards (signup.css:5 and automation.css:12 would restyle a `<p>`).
13. **Terms.** The short line sits directly above every Start group and directly under every pick group. "What happens next" follows the approved free-trial.html:3 order: account, then review, then payment.
14. **No global refactors this round.**
    - No unscoped `.au-button` aliasing, global `.container`, `.wy-shell` or `.au-shell` width changes, class renames, or `.signup-lead` conversion.
    - Button unification is scoped.
    - The subgrid cards set `row-gap` themselves and the parent's row-gap is 0 (C).
    - The MSP cards get content parity with pricing but keep their classes.
15. **Palette (W-47, A-1).** One navy (`#071b2c`) and one gold (`#f1b94f`), per the brand notes. Old variable sets alias only navy and gold; no text-colour variable is aliased. Light-surface eyebrows become `#8a5a12` (5.9:1).

## 2. Shared system

### 2.1 Files and cascade
| File | Versioning | Holds |
|---|---|---|
| `site.css` (new, root; add to deploy.sh:34) | none (no-cache) | font, tokens, base, focus, buttons, header, footer, picks, terms and identity lines, prompt |
| `assets/fonts/inter-latin-wght-normal-<sha8>.woff2` and `assets/fonts/OFL-Inter.txt` | content hash, immutable | Inter, copied unchanged from an exact `@fontsource-variable/inter` 5.x release; record the version and sha256 in site.css's header comment and the PR |
| signup.css (hashed) | `?v=` | plan hero, start card, tiers, next steps, cards, band |
| automation.css, westy.css, automation-theme.css, styles.css, app-pages.css | as today | page sections; dead chrome is removed in WP10 |

### 2.2 Token set (site.css, in full)
```css
/* site.css: shared frame and visual system. Last stylesheet on every page.
   Inter variable latin, @fontsource-variable/inter@<exact version>, SIL OFL 1.1 (/assets/fonts/OFL-Inter.txt). */
@font-face{font-family:"Inter";src:url("/assets/fonts/inter-latin-wght-normal-HASH8.woff2") format("woff2");font-weight:100 900;font-style:normal;font-display:swap}
@font-face{font-family:"Inter Fallback";src:local("Arial");size-adjust:107.12%;ascent-override:90.44%;descent-override:22.52%;line-gap-override:0%}
:root{
 --sf-navy:#071b2c;--sf-navy-deep:#04121f;--sf-ink:#102b3f;--sf-muted:#415666;--sf-line:#d3dfe4;--sf-paper:#f3f5f5;
 --sf-on-navy:#e3ebf1;--sf-on-navy-2:#c9d6e0;
 --sf-gold:#f1b94f;--sf-gold-hover:#ffd280;--sf-gold-tint:#f8f1e5;
 --sf-eyebrow-dark:#f5c569;--sf-eyebrow-light:#8a5a12;--sf-teal:#0b7773;--sf-link:#164c77;--sf-field:#6b8091;
 --sf-focus-light:#164c77;--sf-focus-dark:#f5c569;--sf-focus-gold:#071b2c;--sf-focus:var(--sf-focus-light);
 --sf-font:"Inter","Inter Fallback",ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif;
 --sf-h1:clamp(1.875rem,1.25rem + 2.6vw,3.5rem);--sf-h2:clamp(1.625rem,1.2rem + 1.6vw,2.5rem);--sf-h3:1.25rem;
 --sf-lead:clamp(1rem,.95rem + .25vw,1.125rem);--sf-small:.875rem;--sf-fine:.8125rem;
 --sf-s1:4px;--sf-s2:8px;--sf-s3:12px;--sf-s4:16px;--sf-s5:24px;--sf-s6:32px;--sf-s7:48px;--sf-s8:64px;--sf-section:clamp(48px,6vw,88px);
 --sf-shell:1180px;--sf-gutter:40px;--sf-header-h:80px;--sf-radius:8px;--sf-radius-card:16px;--sf-tap:44px;
 --consent-reserve:0px;
 --auto-navy:var(--sf-navy);--auto-navy-deep:var(--sf-navy-deep);--auto-gold:var(--sf-gold)}
.automation-site{--au-navy:var(--sf-navy);--au-gold:var(--sf-gold)}
@media (max-width:1100px){:root{--sf-gutter:28px;--sf-header-h:72px}}
@media (max-width:650px){:root{--sf-gutter:20px;--sf-header-h:64px}}
@media (max-width:360px){:root{--sf-gutter:16px;--sf-header-h:60px}}
body,.automation-site,.westy-site{font-family:var(--sf-font)}
:where(h1,h2,h3){text-wrap:balance}
:root :is(.signup-intro,.au-hero,.ad-hero,.plenipo-hero) h1,body:not(.westy-site) :is(.hero,.signin-hero,.blog-hero,.blog-post-hero) h1{font-size:var(--sf-h1);line-height:1.1;letter-spacing:-.03em}
.trial-heading h2,.product-pricing .wy-pricing-intro h2{font-size:var(--sf-h2);line-height:1.15;letter-spacing:-.03em}
.sf-shell{width:min(var(--sf-shell),calc(100% - 2*var(--sf-gutter)));margin-inline:auto}
.sf-sr{position:absolute;width:1px;height:1px;margin:-1px;padding:0;overflow:hidden;clip-path:inset(50%);white-space:nowrap;border:0}
:focus-visible{outline:3px solid var(--sf-focus);outline-offset:3px}
:is(.site-header,.site-footer,.sf-footer,.au-footer,.analytics-consent,.signup-intro,.au-hero,.au-accountability,.au-calculator,.ad-hero,.ad-closing,.plenipo-hero,.plenipo-closing,.hero,.signin-hero,.blog-post-hero,.wy-pricing-intro,.wy-contact-dark,.trail-page){--sf-focus:var(--sf-focus-dark)}
:is(.signup-band,.trail-landing-panel){--sf-focus:var(--sf-focus-gold)}
:is(.sf-start,.sf-paths,.trial-package,.contact-card,.blog-post-body){--sf-focus:var(--sf-focus-light)}
.sf-btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:var(--sf-tap);padding:10px 18px;border:1px solid transparent;border-radius:var(--sf-radius);background:var(--sf-gold);color:var(--sf-navy);font:700 var(--sf-small)/1.2 var(--sf-font);text-decoration:none;white-space:nowrap;cursor:pointer}
.sf-btn:hover{background:var(--sf-gold-hover)}
.sf-btn--line{background:transparent;color:#fff;border-color:#ffffffb3}.sf-btn--line:hover{background:#ffffff1a}
.automation-site :is(.au-button,.wy-button){border-radius:var(--sf-radius)}
body:not(.westy-site) .button{border-radius:var(--sf-radius);font-weight:700;transform:none}
body:not(.westy-site) .button-primary{background:var(--sf-gold);color:var(--sf-navy);box-shadow:none}
.product-pricing .wy-button{border-color:transparent;border-radius:var(--sf-radius);background:var(--sf-gold);box-shadow:none;font-weight:700}
.product-pricing .wy-button:hover{background:var(--sf-gold-hover)}
@media (max-width:650px){:is(.au-hero,.ad-hero) .au-actions>.au-button,:is(.trial-package,.sf-start,.signup-band) .au-button{width:100%}}
```
Measured contrast:

| Token pair | Ratio |
|---|---|
| navy on gold | 9.8:1 |
| on-navy on navy | 14.5:1 |
| on-navy-2 on navy | 11.8:1 |
| muted on white / paper | 7.6:1 / 7.0:1 |
| eyebrow-dark on navy | 10.9:1 |
| eyebrow-light on white / paper | 5.9:1 / 5.4:1 |
| teal on white / paper | 5.4:1 / 4.9:1 |
| link and focus-light on white | 9.0:1 |
| focus-dark on navy | 10.9:1 |
| focus-gold on gold | 9.8:1 |
| field border on white / `#f4f7f8` | 4.1:1 / 3.8:1 |

Breakpoints are 1100 (menu collapses), 900, 860 (heroes stack), 650 (phone layout), 480 (short labels), 360 and `max-height:500px` (static prompt). The 13px floor (`--sf-fine`) applies to all new small text.

### 2.3 Header (markup in full)
BA `site_header(route)` emits this. Hand-written pages carry the same string between markers; the blog reads `tools/site-frame/header.html`. The skip link stays outside, as the first child of body. Example for home:
```html
<header class="site-header sf-header" data-header><div class="sf-shell sf-bar">
<a class="sf-brand" href="/" aria-label="8 West IT home"><picture><source srcset="/assets/automation/8westit-horizontal-f22937cb.webp" type="image/webp"><img src="/assets/brand/corporate/8westit-horizontal-transparent-20260909.png" alt="8 West IT, LLC" width="1726" height="594"></picture></a>
<a class="sf-btn sf-btn--line sf-cta sf-cta--row" href="#packages">Free Trial</a>
<button class="sf-toggle" type="button" data-nav-toggle aria-controls="primary-nav" aria-expanded="false" aria-label="Open navigation"><span></span><span></span><span></span></button>
<nav class="sf-nav" id="primary-nav" data-nav aria-label="Primary navigation"><a href="/pricing.html#customer-plans">Plans &amp; pricing</a><a href="/services.html">Services</a><a href="/blog/">Blog</a><a href="/8-west-it-365/">For MSPs</a><a href="https://safeharbor.8westit.com/portal/">Customer sign in</a><a href="https://id.8westit.com/">MSP sign in</a><a class="sf-btn sf-btn--line sf-cta sf-dup" href="#packages">Free Trial</a></nav>
</div></header>
```
365 version (the product name is a current-page span; on app pages it is `<a class="sf-product" href="/8-west-it-365/">`):
```html
<header class="site-header sf-header" data-header><div class="sf-shell sf-bar">
<a class="sf-brand" href="/" aria-label="8 West IT home">…same picture…</a><span class="sf-product" aria-current="page">8 West IT 365</span>
<a class="sf-btn sf-btn--line sf-cta sf-cta--row" href="#pricing">See plans</a>
<button class="sf-toggle" …same…></button>
<nav class="sf-nav" id="primary-nav" data-nav aria-label="Primary navigation"><a href="/8-west-it-365/#westy">See it work</a><a href="/8-west-it-365/#apps">The suite</a><a class="sf-dup" href="#pricing">Pricing</a><a href="https://id.8westit.com/">MSP sign in</a><a class="sf-btn sf-cta" href="#contact"><span class="sf-cta-pre">Book a </span><span class="sf-cta-main">walkthrough</span></a></nav>
</div></header>
```
**Link sets.**
- **Customer:** as in the home example.
- **Pricing:** Customer plans `#customer-plans`, MSP plans `#msp-plans`, For MSPs, Customer sign in, MSP sign in.
- **MSP:** See it work, The suite, Pricing (`#pricing` on 365, otherwise `/8-west-it-365/#pricing`), then on Trail only `Play the Trail<span class="sf-sr"> (opens in a new tab)</span>`, which opens the existing `utm_content=trail_mobile_nav` game URL in a new tab, then MSP sign in.

A link to the current page renders as `<span aria-current="page">` (Services on services.html). The blog partial keeps Blog as a link.

**CTA map.** Items equal to the row CTA carry `sf-dup` in the menu.

| Page | Set | Row CTA (1100px and below) | Desktop and menu CTA | Style |
|---|---|---|---|---|
| home, start-here | customer | Free Trial → `#packages` | same (`sf-dup`) | line |
| business / family | customer | Free Trial → `#start` / `#plans` | same | line |
| pricing | pricing | Free Trial → `#customer-plans` | same | line |
| services, service-area, privacy, 404, blog, /plenipo/ | customer | Free Trial → `/start-here/` | same | gold |
| 365 | msp | See plans → `#pricing` (Pricing gets `sf-dup`) | Book a walkthrough → `#contact` | row line, desktop gold |
| app pages | msp | Book a walkthrough → `/8-west-it-365/#contact` | same | gold |
| Trail, signin | msp | Get started → `https://id.8westit.com/signup.php?plan=founding` | same | gold |

**Key CSS (site.css).**
```css
.site-header.sf-header{position:sticky;top:0;z-index:1000;min-height:var(--sf-header-h);background:var(--sf-navy);border-bottom:1px solid #ffffff1f;box-shadow:none;backdrop-filter:none}
.site-header.sf-header.is-scrolled{background:var(--sf-navy);box-shadow:0 6px 18px #00000038}
.sf-bar{display:flex;flex-wrap:wrap;align-items:center;column-gap:24px;min-height:var(--sf-header-h)}
.sf-brand{display:inline-flex;flex:none}.sf-header .sf-brand img{display:block;width:182px;height:auto;border-radius:0}
.sf-product{padding-left:20px;border-left:1px solid #ffffff40;color:#fff;font:600 var(--sf-small)/1.3 var(--sf-font);white-space:nowrap;text-decoration:none}
.sf-nav{display:flex;flex-wrap:wrap;justify-content:flex-end;align-items:center;gap:0 20px;margin-left:auto;font:500 var(--sf-small)/1.3 var(--sf-font)}
.sf-nav>a:not(.sf-btn),.sf-nav>span{display:inline-flex;align-items:center;min-height:var(--sf-tap);color:var(--sf-on-navy);white-space:nowrap;text-decoration:none}
.sf-nav>a:not(.sf-btn):hover,.sf-nav>span[aria-current]{color:#fff;text-decoration:underline;text-underline-offset:5px}
.sf-cta--row,.sf-toggle{display:none}
.sf-toggle{place-content:center;gap:4px;width:var(--sf-tap);height:var(--sf-tap);padding:0;border:1px solid #ffffff73;border-radius:var(--sf-radius);background:transparent;cursor:pointer}
.sf-toggle span{display:block;width:20px;height:2px;background:#fff}
@media (max-width:1100px){
 .sf-bar{column-gap:10px}.sf-header .sf-brand img{width:154px}
 .sf-cta--row{display:inline-flex;margin-left:auto}
 .sf-nav{order:9;flex:1 0 100%;flex-direction:column;align-items:stretch;gap:0;margin:0 0 12px;font-size:1rem;overflow-y:auto;max-height:calc(100vh - var(--sf-header-h) - var(--consent-reserve));max-height:calc(100dvh - var(--sf-header-h) - var(--consent-reserve))}
 .sf-nav>a:not(.sf-btn),.sf-nav>span{min-height:48px;border-top:1px solid #ffffff1a}
 .sf-nav>.sf-btn{align-self:flex-start;margin-top:12px}
 .sf-header .sf-nav>.sf-dup{display:none}
 .sf-header.nav-ready .sf-toggle{display:inline-grid}.sf-header.nav-ready .sf-nav:not(.is-open){display:none}}
@media (max-width:1100px) and (scripting:enabled){.sf-toggle{display:inline-grid}.sf-nav:not(.is-open){display:none}}
@media (max-width:650px){.sf-header .sf-brand img{width:137px}.sf-cta{padding-inline:14px}}
@media (max-width:480px){.sf-product{display:none}.sf-cta-pre{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}.sf-cta-main{text-transform:capitalize}}
@media (max-width:360px){.sf-header .sf-brand img{width:117px}.sf-bar{column-gap:8px}.sf-cta{padding-inline:10px}}
@media (forced-colors:active){.sf-toggle span{background:ButtonText;forced-color-adjust:none}}
html{scroll-padding-top:calc(var(--sf-header-h) + 16px)}
```
Fit at 320px: 117 + 8 + the CTA ("Get started" about 104px with 10px padding) + 8 + 44 = 281px, within 288px.

### 2.4 Footer (markup in full)
This is the customer variant. `site-footer` is added only when `analytics_footer`; the footer logo is lazy (D9).
```html
<footer class="sf-footer site-footer"><div class="sf-shell sf-foot">
<div class="sf-foot-id"><a class="sf-brand" href="/" aria-label="8 West IT home"><picture><source srcset="/assets/automation/8westit-horizontal-f22937cb.webp" type="image/webp"><img src="/assets/brand/corporate/8westit-horizontal-transparent-20260909.png" alt="8 West IT, LLC" width="1726" height="594" loading="lazy" decoding="async"></picture></a>
<div class="sf-idline"><span>Veteran-owned</span> · <span>Based in San Diego / East County</span> · <span>Serving North America</span></div></div>
<nav class="sf-foot-nav" aria-label="Footer navigation">
<div><h2 class="sf-foot-h">Computer care</h2><a href="/start-here/">Free Trial</a><a href="/pricing.html">Plans &amp; pricing</a></div>
<div><h2 class="sf-foot-h">For MSPs</h2><a href="/8-west-it-365/">8 West IT 365</a><a href="/8-west-it-365/#pricing">MSP plans</a></div>
<div><h2 class="sf-foot-h">Company</h2><a href="/services.html">Services</a><a href="/service-area.html">Service area</a><a href="/blog/">Blog</a><a href="/privacy.html">Privacy</a></div>
<div><h2 class="sf-foot-h">Sign in</h2><a href="https://safeharbor.8westit.com/portal/">Customer sign in</a><a href="https://id.8westit.com/">MSP sign in</a></div>
</nav>
<small class="sf-copy">© <span data-year>2026</span> 8 West IT, LLC</small>
</div></footer>
```
**MSP variant:** the "Computer care" group is removed and the identity line drops the "Serving North America" span. App pages append `<a href="/8-west-it-365/#app-directory">Explore apps</a>` to "For MSPs". Home and /plenipo/ append `<a href="/plenipo/">Plenipo</a>` to "Company". A link to the current page gets `aria-current="page"`.
```css
.sf-footer{margin:0;padding:48px 0 32px;border:0;background:var(--sf-navy);color:var(--sf-on-navy-2);font:400 var(--sf-small)/1.5 var(--sf-font)}
.sf-foot{display:grid;grid-template-columns:minmax(200px,1fr) 3fr;gap:32px 48px;align-items:start}
.sf-footer .sf-brand img{display:block;width:182px;height:auto;border-radius:0}
.sf-foot-nav{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:24px}
.sf-footer .sf-foot-h{margin:0 0 8px;color:var(--sf-eyebrow-dark);font:800 var(--sf-fine)/1.3 var(--sf-font);letter-spacing:.08em;text-transform:uppercase}
.sf-foot-nav a{display:flex;align-items:center;width:fit-content;min-height:32px;color:var(--sf-on-navy);text-decoration:none}
.sf-foot-nav a:hover{color:#fff;text-decoration:underline}
.sf-footer .sf-copy{grid-column:1/-1;display:block;padding-top:16px;border-top:1px solid #ffffff26;font-size:var(--sf-fine)}
@media (max-width:900px){.sf-foot{grid-template-columns:1fr}.sf-foot-nav{grid-template-columns:repeat(2,minmax(0,1fr))}}
```
`.sf-footer .sf-brand img` is (0,2,1); it beats branding-20260907.css:6 (0,1,2). No `<p>` appears in the chrome, so `p{color:var(--muted)}` cannot reach it.

### 2.5 Components
**Picks.** BA `picks(prefix, layout)` emits the markup. `layout` is `rows` (the default: one column, text left, button right) or `split` (two stacked tiles, home at 901px and above). `light` is used on services.
```html
<div class="sf-picks" role="group" aria-label="Choose a plan">
<div class="sf-pick"><span class="sf-pick__aud">Small business</span><span class="sf-pick__price" id="{p}-business-price"><strong>$29</strong> per paid employee / month · minimum 3 ($87/month)</span><a class="sf-btn sf-pick__go" href="/business-signup/" aria-describedby="{p}-business-price">Choose business</a></div>
<div class="sf-pick"><span class="sf-pick__aud">Family</span><span class="sf-pick__price" id="{p}-family-price"><strong>$39</strong> per household / month · 2 supported Windows PCs · $69 for 5</span><a class="sf-btn sf-pick__go" href="/family-signup/" aria-describedby="{p}-family-price">Choose family</a></div>
</div>
```
```css
.sf-picks{display:grid;gap:10px;max-width:520px}.sf-picks--split{grid-template-columns:repeat(2,minmax(0,1fr));max-width:640px;gap:12px}
.sf-pick{position:relative;display:grid;grid-template-columns:minmax(0,1fr) auto;grid-template-areas:"aud go" "price go";gap:2px 16px;align-items:center;padding:12px 16px;border:1px solid #ffffff59;border-radius:12px;background:#ffffff0f;color:var(--sf-on-navy)}
.sf-picks--split .sf-pick{grid-template-columns:1fr;grid-template-areas:"aud" "price" "go";align-content:start}
.sf-pick__aud{grid-area:aud;color:var(--sf-eyebrow-dark);font:800 var(--sf-fine)/1.3 var(--sf-font);letter-spacing:.08em;text-transform:uppercase}
.sf-pick__price{grid-area:price;font-size:var(--sf-small);line-height:1.45}.sf-pick__price strong{color:#fff;font-size:1.25rem}
.sf-pick__go{grid-area:go}.sf-picks--split .sf-pick__go{justify-self:start;margin-top:10px}
.sf-pick__go::after{content:"";position:absolute;inset:0;border-radius:inherit}
.sf-pick:hover{border-color:var(--sf-gold)}.sf-pick:has(.sf-pick__go:focus-visible){outline:3px solid var(--sf-focus);outline-offset:3px}
@supports selector(:has(*)){.sf-pick .sf-pick__go:focus-visible{outline:none}}
.sf-picks--light .sf-pick{background:#fff;border-color:var(--sf-line);color:var(--sf-ink)}.sf-picks--light .sf-pick__aud{color:var(--sf-eyebrow-light)}.sf-picks--light .sf-pick__price strong{color:var(--sf-ink)}
@media (max-width:900px){.sf-picks--split{grid-template-columns:1fr;max-width:520px}.sf-picks--split .sf-pick{grid-template-columns:minmax(0,1fr) auto;grid-template-areas:"aud go" "price go"}.sf-picks--split .sf-pick__go{margin-top:0}}
@media (max-width:360px){.sf-pick,.sf-picks--split .sf-pick{grid-template-columns:1fr;grid-template-areas:"aud" "price" "go"}.sf-pick__go{justify-self:stretch;margin-top:8px}}
```
**Terms line and identity line** (site.css). The approved strings are BA constants `TERMS_LINE` and `IDLINE`.
```html
<div class="sf-terms-line">7 days free. Payment method required. First bill on day 8 unless canceled.</div>
<div class="sf-idline"><span>Veteran-owned</span> · <span>Based in San Diego / East County</span> · <span>Serving North America</span></div>
```
```css
.sf-terms-line{margin-top:12px;font:600 var(--sf-small)/1.45 var(--sf-font);color:var(--sf-on-navy)}
.sf-idline{margin-top:12px;font-size:var(--sf-fine);line-height:1.5;color:var(--sf-on-navy-2)}.sf-idline span{white-space:nowrap}
.sf-on-light :is(.sf-terms-line,.sf-idline){color:var(--sf-muted)}.signup-band .sf-terms-line{color:var(--sf-navy)}
```
**Start card, tiers and "What happens next"** (signup.css; markup in WP7):
```css
.signup-intro.sf-hero--plan{padding:44px 0 56px}
.sf-plan{display:grid;grid-template-columns:minmax(0,1fr) minmax(340px,440px);grid-template-areas:"head card" "lead card";column-gap:56px;align-items:start}
.sf-plan__head{grid-area:head}.sf-plan__lead{grid-area:lead}.sf-start{grid-area:card}
.sf-start{padding:28px;border-radius:var(--sf-radius-card);background:#fff;color:var(--sf-ink);box-shadow:0 18px 40px #0003}
.sf-start .sf-start__title{margin:0 0 10px;font-size:1.25rem;line-height:1.3;letter-spacing:-.01em}
.sf-price{font:800 2.25rem/1.1 var(--sf-font);letter-spacing:-.03em;color:var(--sf-ink)}.sf-price span{font-size:var(--sf-fine);font-weight:500;letter-spacing:0;color:var(--sf-muted)}
.sf-callout{margin:10px 0;padding:8px 12px;border-radius:8px;background:var(--sf-gold-tint);font-size:var(--sf-small)}
.sf-start .sf-terms-line{margin:10px 0 12px;color:var(--sf-ink)}.sf-start .au-button{width:100%}
.sf-tier{display:grid;gap:4px;padding:12px 0;border-top:1px solid var(--sf-line)}.sf-tier h3{margin:0;font-size:1rem;letter-spacing:0}.sf-tier .sf-price{font-size:1.75rem}
.sf-fine{margin-top:10px;font-size:var(--sf-fine);line-height:1.5;color:var(--sf-muted)}.sf-start a:not(.au-button){color:var(--sf-link)}
.sf-next{margin-top:16px;padding-top:14px;border-top:1px solid var(--sf-line)}.sf-next h3{margin:0 0 8px;font-size:.9375rem;letter-spacing:0}
.sf-next ol{margin:0;padding-left:1.25em;font-size:var(--sf-small);line-height:1.55;color:var(--sf-muted)}
@media (max-width:860px){.sf-plan{grid-template-columns:1fr;grid-template-areas:"head" "card" "lead";row-gap:16px}}
@media (max-width:650px){.signup-intro.sf-hero--plan{padding:16px 0 32px}.sf-start{padding:20px}.sf-start .sf-start__title{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}.sf-price{font-size:2rem}.sf-tier .sf-price{font-size:1.5rem}}
```
BA `next_steps(kind)` (tokens `@@NEXT_BUSINESS@@` and `@@NEXT_FAMILY@@`):
```html
<div class="sf-next"><h3>What happens next</h3><ol role="list">
<li>You continue on 8 West ID (id.8westit.com) and create your account with an email code and a password.</li>
<li>{business: Choose your employee count | family: Choose any extra PCs}, then review your price, billing dates and cancellation steps.</li>
<li>Add a payment method to start your 7 free days. First bill on day 8 unless canceled.</li></ol></div>
```

### 2.6 Analytics prompt
**CSS (site.css):**
```css
.analytics-consent{position:fixed;z-index:9998;left:0;right:0;bottom:0;margin:0;max-height:calc(100vh - var(--sf-header-h));max-height:calc(100dvh - var(--sf-header-h));overflow-y:auto;overscroll-behavior:contain;padding:12px var(--sf-gutter) calc(12px + env(safe-area-inset-bottom,0px));background:var(--sf-navy);color:var(--sf-on-navy);border-top:2px solid var(--sf-gold);box-shadow:0 -8px 24px #0006;font:400 var(--sf-fine)/1.45 var(--sf-font)}
.analytics-consent:focus{outline:3px solid var(--sf-focus-dark);outline-offset:-3px}
.analytics-consent .analytics-consent__body{display:grid;grid-template-columns:minmax(0,1fr) auto;align-items:center;gap:8px 24px;max-width:var(--sf-shell);margin:0 auto}
.analytics-consent .analytics-consent__copy .analytics-consent__title{display:inline;margin:0 .4em 0 0;color:#fff;font-weight:700}
.analytics-consent .analytics-consent__copy p{display:inline;margin:0;max-width:none;color:var(--sf-on-navy-2);font-size:inherit}
.analytics-consent .analytics-consent__link{margin-left:.4em;color:var(--sf-eyebrow-dark);font-weight:700}
.analytics-consent .analytics-consent__actions{display:flex;gap:8px}
.analytics-consent .analytics-consent__actions .button{flex:1 1 0;width:auto;min-width:132px;min-height:var(--sf-tap);padding:0 16px;border:1px solid #ffffffb3;border-radius:var(--sf-radius);background:transparent;color:#fff;font:700 var(--sf-small)/1.2 var(--sf-font);box-shadow:none;transform:none}
.analytics-consent .analytics-consent__actions .button:hover{background:#ffffff1a}
@media (max-width:700px){.analytics-consent .analytics-consent__body{grid-template-columns:1fr}.analytics-consent .analytics-consent__actions .button{min-width:0}}
@media (max-height:500px){.analytics-consent{position:static;max-height:none;box-shadow:none;border-top:0;border-bottom:2px solid var(--sf-gold)}}
html.consent-open{scroll-padding-bottom:calc(var(--consent-reserve) + 8px)}
html.consent-open body{padding-bottom:var(--consent-reserve)}
```
The estimated heights are about 70px at 1440, 100px at 820 and 172px at 390. The two buttons are identical.

**analytics.js** (no new events, no banned tokens, consent untouched):
```js
// after line 22
  let consentOpener = null;
  let consentObserver = null;
  function reserveConsentSpace() {
    if (!consentPrompt) return;
    const root = document.documentElement;
    const fixed = window.getComputedStyle(consentPrompt).position === "fixed";
    root.classList.toggle("consent-open", fixed);
    root.style.setProperty("--consent-reserve", fixed ? Math.ceil(consentPrompt.getBoundingClientRect().height) + "px" : "0px");
  }
// closeConsentPrompt (436-440) becomes:
  function closeConsentPrompt() {
    if (!consentPrompt) return;
    const hadFocus = consentPrompt.contains(document.activeElement);
    if (consentObserver) consentObserver.disconnect();
    window.removeEventListener("resize", reserveConsentSpace);
    consentPrompt.remove();
    consentPrompt = null;
    consentObserver = null;
    document.documentElement.classList.remove("consent-open");
    document.documentElement.style.removeProperty("--consent-reserve");
    if (hadFocus) {
      const main = document.getElementById("main");
      const target = consentOpener && document.body.contains(consentOpener) ? consentOpener : main;
      if (target === main && main && !main.hasAttribute("tabindex")) main.setAttribute("tabindex", "-1");
      if (target) target.focus({ preventScroll: true });
    }
    consentOpener = null;
  }
// showConsentPrompt(focusPrompt, opener):
//   early-return branch (464-467) also does: if (opener) consentOpener = opener;
//   470-471 become: panel.setAttribute("role", "region");   (aria-modal removed)
//   478 becomes: const title = makeElement("p", "analytics-consent__title", "Your analytics choice");
//   509-510 become:
    consentOpener = opener || null;
    const skip = document.querySelector("body > .skip-link");
    if (consentOpener) consentOpener.insertAdjacentElement("afterend", panel);
    else if (skip) skip.insertAdjacentElement("afterend", panel);
    else document.body.insertBefore(panel, document.body.firstChild);
    consentPrompt = panel;
    reserveConsentSpace();
    if ("ResizeObserver" in window) {
      consentObserver = new ResizeObserver(reserveConsentSpace);
      consentObserver.observe(panel);
    }
    window.addEventListener("resize", reserveConsentSpace, { passive: true });
// attachPreferenceControls (519): showConsentPrompt(true, control);
```

## 3. Work packages

### WP1. Make the broken live pages readable
**Goal.** CSS and hand-written HTML only; no generated output changes.

**Fixes.** W-04, W-05 and W-27. Also W-19 #1 (the count and the claim, because restoring Trail makes them readable) and W-61 #1, #2 and #5.

**Edits.**
1. In automation-theme.css:15, `body:not(.westy-site) {` becomes `body:not(.westy-site):not(.trail-page) {`.
2. Append to automation-theme.css:
```css
body:not(.westy-site) :is(.services,.approach,.contact,.blog-listing,.blog-post-body,.blog-related) :is(h2,h3){color:var(--auto-ink)}
body:not(.westy-site) .blog-card h2 a{color:var(--auto-ink)}
body:not(.westy-site) .blog-card h2 a:is(:hover,:focus-visible){color:#164c77}
body:not(.westy-site) :is(.contact-card,.services,.blog-hero,.blog-post-aside) .button-secondary{color:var(--auto-ink);border-color:#53647b;background:transparent}
body:not(.westy-site) .contact-details{background:#fff;border-color:var(--auto-line)}
body:not(.westy-site) .contact-details :is(p,strong){color:var(--auto-ink)}
body:not(.westy-site) .contact-details a{color:#164c77}
body:not(.westy-site) .blog-post-hero{background:var(--auto-navy)}
body:not(.westy-site) .blog-related{background:var(--auto-bone)}
body:not(.westy-site) :is(.hero,.signin-hero,.site-footer,.blog-post-hero){--muted:#aebed4;--muted-strong:#d5e2f5;--border:rgba(255,255,255,.16)}
body:not(.westy-site) :is(.services,.approach,.contact,.blog-hero,.blog-listing,.blog-post-body,.blog-related) :is(.eyebrow,.blog-card-kicker){color:#0b7773}
body:not(.westy-site) :is(.services,.approach,.contact,.blog-hero,.blog-listing,.blog-post-body,.blog-related) :focus-visible{outline-color:#164c77}
@media (max-width:820px){body:not(.westy-site) .trust-row span{flex:0 0 auto;width:auto}}
.trail-page .trail-landing-panel :focus-visible{outline-color:#082a59}
```
   Line 59 (secondary buttons on navy) stays.
3. trail/index.html:38-46 becomes:
```html
<aside class="founding-bar" aria-label="Founding Crew offer"><div class="container"><p>Founding Crew: $39 per tech per month. Founding price while you stay. Unlimited endpoints, no technician minimum, no setup fee.</p><a href="https://id.8westit.com/signup.php?plan=founding" rel="noopener">Get started<span aria-hidden="true"> →</span></a></div></aside>
```
   The `data-founding-remaining` span is gone, so script.js:67-83 does nothing; "never goes up while you stay" is removed.

**Acceptance (R-core).** Check services, service-area, privacy, 404, signin, the blog index, one post and Trail.
- axe-core `color-contrast` reports zero violations.
- Pixel checks: Trail's bar text and link, story headings and workflow paragraph are 4.5:1 or better; privacy's "Review analytics preferences" shows navy text and a 6:1 border; focus rings are 3:1 or better on white, bone and the cream panel; no place count appears on Trail.
- CHECKS pass, and `git diff --name-only` lists only automation-theme.css and trail/index.html.

**Depends on.** Nothing.

### WP2. Generator safety (byte-identical)
**Goal.** Turn every silent exact-string patch into a counted one, and fold home's patches into functions, with no output change.

**Fixes.** The audit 4.4 traps. This WP enables every later one.

**Edits (BA).**
1. Add after line 43:
```python
def patch(source, old, new, n=1):
    found = source.count(old)
    if found != n: raise SystemExit(f'patch: expected {n} match(es) of {old[:70]!r}, found {found}')
    return source.replace(old, new)
def rsub(pattern, repl, source, n, flags=0):
    result, found = re.subn(pattern, repl, source, flags=flags)
    if found != n: raise SystemExit(f'rsub: expected {n} match(es) of {pattern[:70]!r}, found {found}')
    return result
def finalize(name, html):
    if '@@' in html: raise SystemExit(f'{name}: unresolved @@ token')
    if html.count('</head>') != 1: raise SystemExit(f'{name}: expected one </head>')
    return html
```
2. Route through `patch()`: BA:64, 65, 88 and 89; 165-168; 172, with `customer_signin_links(source, n=1)` taking `n=2` from BA:255; and 245 (n=2), 246, 247, 250 and 251. BA:215-231 are folded in step 3. Route BA:241 (n=2), 242 (1), 252 (1), 253 (2) and 254 (1) through `rsub()`. The `@@TOKEN@@` loops (51, 67, 179, 188-189) stay plain. Delete BA:169, which matches nothing.
3. **Fold home.**
   - `home()` returns the body that BA:216, 219-227 and 229-230 produce today: the hero with the BA:219-225 strings, the packages and FAQ before `#services` (226-227), and the Plenipo feature and band before `contact()`.
   - `shell(body, product, data, extra_head='')` emits `\n{extra_head}</head>`. Home passes the plenipo.css and signup.css links (BA:215, 228).
   - The non-product header is `signup_header()` (BA:218). The non-product footer is `customer_signin_links(patch(footer(), '<a href="/services.html">Services</a>', '<a href="/plenipo/">Plenipo</a><a href="/services.html">Services</a>'))` (BA:217, 231).
   - Delete BA:215-231.
4. **Pricing template absorbs BA:243-244 and 248-249.**
   - Line 34 "Meet Westy" and line 42 "Meet Westy and explore" read "See it work"; the output is unchanged, so there is no copy revert.
   - Add `<link rel="stylesheet" href="/automation-theme.css?v=20260918">` on its own line after line 30.
   - Line 31 gets the body class `product-pricing westy-site automation-supporting`.
   - Line 38 gets `id="msp-plans"`, and line 41 becomes the H2 from BA:248.
   - Then delete those four patches. Keep `<main id="main">` byte-exact (BA:247).
5. Wrap every HTML output in `finalize()`.

**Acceptance.** After regenerating, `git diff --exit-code -- index.html start-here business-signup family-signup pricing.html 8-west-it-365 plenipo central milepost safeharbor coastmark logbook cloudline control-panel 8-west-id automation-data.js` is clean. Altering one search string locally makes the build exit with that patch's message. CHECKS pass.

**Depends on.** Nothing.

### WP3. Foundation: Inter, site.css, heads, focus, buttons, type scale
**Goal.** One typeface and token set on every page, with site.css last.

**Fixes.** W-24, W-33, W-64, W-13, A-1, W-47 (tokens and buttons), W-29 #1 and W-48 #1-2.

**Edits.**
1. **Font.** Add the woff2 and OFL-Inter.txt (2.1). Add `site.css` with 2.2 and put the real hash in its `@font-face`.
2. **BA.**
   - Constants: `FONT` and `FRAME_HEAD = '<link rel="preload" href="/'+FONT+'" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="/site.css">'`.
   - `check_font()` at the start of `build()`: the file exists, its sha256[:8] is in its name, and site.css contains `'/'+FONT`.
   - `finalize()` inserts FRAME_HEAD before `</head>` (except central/index.html) and asserts that the last stylesheet before `</head>` is `/site.css`.
   - Delete the Google Fonts lines at BA:93 and BA:120, and plenipo-page.html:8.
   - Add `splice(text, region, content)`, which requires exactly one `<!-- sf:{region} -->…<!-- /sf:{region} -->`, and a `FRAME_PAGES` table: services.html, service-area.html, privacy.html and 404.html (customer), and signin.html and trail/index.html (msp). Their `head` regions become outputs.
   - Write `tools/site-frame/head.html`. `--check` also fails unless blog/index.html contains FRAME_HEAD, with the message "blog chrome is stale: run the blog tool".
3. **Hand-written pages.**
   - Add empty `<!-- sf:head --><!-- /sf:head -->` markers just before `</head>` in the six pages.
   - Delete the PNG preloads at services.html:19, service-area.html:19, privacy.html:19, signin.html:14 and trail/index.html:28. Keep trail:29.
4. **blog-core.js.** Add `const frame = (n) => fs.readFileSync(path.resolve(ROOT_DIR,'tools','site-frame',n),'utf8').trim();`. Insert `  ${frame('head.html')}` after line 428 and delete line 424. Run the blog tool (CHECKS 6).
5. **Focus rules read the surface property.**
   - automation.css:21 becomes `outline:3px solid var(--sf-focus,#078b92)`; delete :22 and :181.
   - signup.css:2 `.signup-page a:focus-visible…` becomes `outline:3px solid var(--sf-focus,#a66b12)`.
   - westy.css:44 becomes `var(--sf-focus,#008db5)`.
   - automation-theme.css:86 becomes `var(--sf-focus,var(--auto-cyan))`; delete WP1's light-section `:focus-visible` line.
6. **Colour fixes.** In signup.css:4, `.signup-band p{margin:0;color:#071b2c}` (W-13). In signup.css:5, `.signup-eyebrow` uses `color:var(--sf-eyebrow-light,#8a5a12)` (A-1).
7. Delete styles.css:2770-2839 (`.action-bar` and its 78px body padding).
8. Add `site.css` to deploy.sh:34.
9. **.htaccess.** Add `AddType font/woff2 .woff2` (in the block at :68-71) and `<FilesMatch "\.woff2$">Header set Cache-Control "public, max-age=31536000, immutable"</FilesMatch>` after :53.
10. In README_DEPLOYMENT.md, document site.css, fonts, the markers and the partials.

**Acceptance.**
- On every validator page and the seven app pages, `document.fonts.check('600 16px Inter')` is true. There is exactly one same-origin woff2 request and none to fonts.googleapis.com or fonts.gstatic.com. The last stylesheet is /site.css.
- Cold-load CLS stays under 0.05 on home, start-here and business (4x CPU, 1.6 Mbps); tune the fallback metrics if needed. Re-check H1 wraps at R-core.
- The 78px band under footers is gone at 820 and 390.
- Hero H1s are 56px or less at 1440, and the legacy H1 is no longer 94px.
- Focus rings are `#164c77` on light surfaces, gold on navy and navy on the home band.
- `curl -I` on the Coastline copy shows `font/woff2` and the immutable header.
- `bash deploy/deploy.sh --check` lists site.css and assets/fonts.
- `grep -r fonts.googleapis --include=*.html .` finds nothing outside tools/. CHECKS pass.
- → and ← fall outside Inter's latin subset; they stay `aria-hidden` and use the fallback glyph.

**Depends on.** WP1 and WP2.

### WP4. One header and one footer
**Goal.** The 2.3 and 2.4 chrome on every page except /central/.

**Fixes.**
- W-08, W-09 (the loop), W-14, W-15 (every header and footer link, Trail :66 and :193, blog-core.js:386, signin's "Pricing"), W-17 #3, W-22 #1, W-23, W-49 and W-50 (names).
- W-61 #3 and W-63 #4-6.

**Edits.**
1. **BA.**
   - Delete `header()`, `footer()`, `signup_header()` and `customer_signin_links()` with all their patches: BA:64-65, 88-89 and 245, 250, 251 and 255, plus the WP2 shell footer patch.
   - Add `SKIP`, the link sets, a `FRAME` route table (2.3 CTA map), `site_header(route)` and `site_footer(route)`.
   - `shell()`, `app_page()`, `signup_page()` and `plenipo_template()` emit `SKIP + site_header(route)` and `site_footer(route)`.
   - In pricing-page.html, replace :32-36 with `@@SITE_HEADER@@` and :142-146 with `@@SITE_FOOTER@@`, and fill them with `patch()`. The founding header link leaves with the template header, so pricing still has exactly four `signup.php` links.
   - Splice `header` and `footer` regions into the six FRAME_PAGES, and write `tools/site-frame/header.html` (customer, gold → /start-here/) and `footer.html` (customer, `site-footer`). `--check` covers them as in WP3.
   - `finalize()` also asserts exactly one `class="site-header sf-header"` and one `<footer class="sf-footer`, and both sign-in labels in the footer.
2. **Hand-written pages.**
   - Replace each `<header class="site-header" …>…</header>` and `<footer class="site-footer">…</footer>` with empty `sf:header` and `sf:footer` markers: services, service-area and privacy at :70-91 and :279-302, :271-294 and :242-265; 404 at :22-43 and :90-113; signin at :23-44 and :106-129; Trail at :48-73 and :182-201.
   - Add `id="start"` to business-trial.html:2's `<section class="signup-form">` and `id="plans"` to family-signup.html:2's `.signup-choices` div, so the CTA anchors work before WP7.
3. **blog-core.js:346-397.** `renderSiteHeader()` returns `'\n  ' + frame('header.html')` and `renderSiteFooter()` returns `'\n  ' + frame('footer.html')`. Run the blog tool.
4. **site.css.** Add the 2.3 and 2.4 CSS.
5. **script.js.** :36 becomes `'(min-width: 1101px)'`. After :35 add `nav.addEventListener('focusout', (event) => { const next = event.relatedTarget; if (nav.classList.contains('is-open') && next && !nav.contains(next) && !navToggle.contains(next)) setNavOpen(false); });`
6. **analytics.js:336.** Add `|| href === "/8-west-it-365/#pricing" || href === "/pricing.html#msp-plans"` (1.9a).
7. **Delete dead rules.** automation-theme.css:24-45, 82-85 and 96-108 (the no-JS menu rules that out-specify a scripting collapse). In signup.css, line 1, the `.product-pricing .site-nav{gap:16px}` tail of :2, the `.signup-page .au-header…` and `.signup-page .au-footer…` tail of :7, line 8, and `.business-home .site-nav>a{font-size:1rem}` in :9.
8. In BLOG_ADMIN.md, note that BA owns the chrome partials and that `--check` requires a blog run after a chrome change.

**Acceptance.**
- **Structure:** every page has one header and one footer matching 2.3 and 2.4; no CTA or nav link points at its own page; "Customer sign in" and "MSP sign in" appear in every footer and in pricing's nav; `site-footer` appears only on the six hand-written pages, the blog and pricing.
- **Desktop 1440x900:** the header is 80px and the logo is 182px at x=130. The nav and CTA fit one row at 1101, 1280 and 1440 on the customer, pricing, 365 and Trail headers.
- **R-head:** text spacing wraps the header and never clips it, and there is no horizontal scroll.
- **Tablet 820x1180:** the header is 72px with logo, CTA and toggle. The menu is closed on load with no 329px pre-script header, opens as 48px rows, and closes on Escape, an outside click or focus-out.
- **Phone 390x844:** the logo is 137px and uncropped, and the CTA is visible. Nothing wraps at 320-480; the walkthrough label is short at 480 and below.
- **Behaviour:** forced colours show the toggle bars; anchors land below the header.
- **No JavaScript (scripting disabled):** the menu links show expanded.
- CHECKS pass.

**Depends on.** WP3.

### WP5. Analytics prompt
**Goal.** The prompt never hides the next step or a focused control (WCAG 2.4.11, 1.4.10) and has one look.

**Fixes.** W-02, and W-63 (no heading before the H1).

**Edits.**
- Make the 2.6 analytics.js edits and add the 2.6 CSS to site.css.
- Delete styles.css:3172-3254 (keep :3154-3170), automation.css:160-162, westy.css:1836-1857 and automation-theme.css:87-90.
- Remove `aria-haspopup="dialog"` from privacy.html:138.
- Add `tabindex="-1"` to `<main id="main">` in services.html:93, service-area.html:93, privacy.html:51, 404.html:45, signin.html:46 and trail/index.html:75.

**Acceptance.**
- Prompt height is 80px or less at 1440x900, 110px or less at 820x1180 and 180px or less at 390x844. It is identical on home, pricing, the legacy pages and Trail, and Decline and Allow have identical computed styles.
- The budget rule holds at R-core and R-phone.
- Tab order runs skip link, prompt, header. After Decline or Allow, focus goes to `main` without scrolling; on privacy it returns to "Review analytics preferences" in Chromium, WebKit and Firefox.
- At 844x390 and 400% zoom the prompt is static and its first line can be read.
- Cold-load CLS is 0 from the prompt at heights of 501px and more.
- The phone menu stays scrollable above the reserve.
- On localhost no request goes to googletagmanager.com.
- CHECKS pass, including the banned tokens.

**Depends on.** WP3; test after WP4.

### WP6. Customer chooser: home, /start-here/, cards, pricing's customer half
**Goal.** Put the plan choice with price and terms in the first screen of the three choosing pages, with a closing action on each.

**Fixes.** W-01, W-07, W-11 (option A), W-12 (identity line, pricing closing row), W-17 #1, W-20, W-21, W-38 (part), W-40, W-41, W-42, W-43 #1-2, W-44, W-45, W-46 and W-48 #3.

**Edits.**
1. **BA `customer_template(name, page)`.**
   - New tokens: `PICKS_HERO` (`picks('hero', …)`), `TERMS_LINE`, `IDLINE`, `STEPS` (new `tools/automation/customer-steps.html`) and `BAND`.
   - `PACKAGES_ID`: `packages`, or `customer-plans` on pricing.
   - `PACKAGES_HEADING`: home keeps the visible `.trial-heading`; the other pages get `<h2 class="au-sr-only" id="packages-title">Choose your plan</h2>`.
   - `BAND`: `<section class="signup-band"><div class="au-shell"><div><h2>Find your everyday peace of mind.</h2>{TERMS_LINE}</div><div class="au-actions">{link('Choose business','/business-signup/')}{link('Choose family','/family-signup/')}</div></div></section>`
2. **customer-steps.html** reuses free-trial.html:3's text as `<section class="au-section sf-steps" id="how"><div class="au-shell"><h2>From your plan to your PCs.</h2><ol class="au-three-steps" role="list">`. Each step is `<li><span aria-hidden="true">1</span><div><h3>Choose your plan.</h3><p>…</p></div></li>`, and so on for 2 and 3.
3. **customer-packages.html.**
   - Use `id="@@PACKAGES_ID@@"` and `@@PACKAGES_HEADING@@`.
   - Eyebrows read "For small businesses · 7 days free" and "For families · 7 days free".
   - Each card has exactly six children: eyebrow, h3, `.trial-price`, `<div class="trial-callout">` (the business detail; the family detail plus `.trial-family-tier`), the button, then `<ul>`.
   - Drop `trial-package-family`.
   - The terms title `<strong>` becomes `<h3>`, and a third paragraph holds the two qualifiers from customer-faq.html:5 word for word.
4. **free-trial.html** becomes:
```html
<section class="signup-intro sf-hero--chooser"><div class="au-shell sf-chooser"><div class="sf-chooser__copy"><p class="signup-eyebrow">7 days free · Small businesses &amp; families</p><h1>A little less IT.<br>A lot more everyday.</h1><p>Choose a plan for your team or your household. Start with seven free days of Westy AI computer care and licensed protection for your supported Windows PCs.</p>@@IDLINE@@</div><div class="sf-chooser__picks">@@PICKS_HERO@@ @@TERMS_LINE@@</div></div></section>
@@PACKAGES@@ @@STEPS@@ @@FAQ@@ @@BAND@@
<section class="au-shell signup-return">…existing h2 and three links, each arrow as <span aria-hidden="true"> →</span>…</section>
```
5. **`home()`.** The hero copy column (`<div class="sf-home-copy">`) holds, in order:
   - the identity line with nowrap spans;
   - the existing H1 and lead;
   - `picks('hero','split')`;
   - TERMS_LINE;
   - `<a class="au-text-link au-light sf-more" href="#packages">Compare plans{arrow()}</a>`.

   The art keeps only the Westy wave; the orbit and the BA:223-224 buttons and note go. Below the hero, in order:
   - packages;
   - STEPS;
   - FAQ;
   - BAND;
   - `#services` without the `au-fit-choice` "Your selection" box, as `au-fit-layout au-fit-layout--single`;
   - the BA:134 band removed;
   - the bridge (`#platform`);
   - the Plenipo feature (`#plenipo`);
   - `contact()`.
6. **Pricing BA:247** inserts, inside `<div class="automation-site">`:
   - the chooser hero: eyebrow "Small businesses & families", the H1 "Pick your people.<br>We’ll help care for their PCs.", "Simple monthly plans.", `<div class="sf-fork">Run an MSP? <a href="#msp-plans">See per-technician plans</a></div>` and IDLINE, with the picks and terms on the right;
   - packages (`customer-plans`);
   - FAQ;
   - BAND.

   pricing-page.html head: :8 `#071b2c`, :12 `/site.webmanifest`, :16 `summary`, :18 `8 West IT, LLC`, and :20-24 the corporate square (`/assets/brand/corporate/8westit-square-20260907.png`, 1254x1254, alt "8 West IT, LLC"). Icons wait for W-32.
7. **signup.css.**
   - Remove the 1100px caps at :2, :5 and :7, and the gold top border.
   - `.trial-package-grid{column-gap:24px;row-gap:0}` and `.trial-package{display:grid;grid-row:span 6;grid-template-rows:subgrid;row-gap:12px}`. Child margins become 0, and the button gets `justify-self:start`.
   - At 760px and below, `.trial-package-grid{row-gap:24px}.trial-package{display:flex;flex-direction:column;gap:12px;grid-row:auto}`.
   - `.trial-terms h3{font-size:1.1rem;margin:0}`, `.trial-terms p{max-width:68ch}`.
   - `.signup-return{padding:56px 0;text-align:left}`; the steps take 3 columns, 1 at 900px and below.
   - `.signup-intro.sf-hero--chooser{padding:40px 0 56px}` (16px 0 32px at 650px and below); `.sf-chooser{display:grid;grid-template-columns:minmax(0,1fr) minmax(360px,500px);gap:48px;align-items:center}`, one column at 860px and below.
   - At 650px and below, the phone order is set with CSS; the DOM order is unchanged and the reordered text has no links before the picks:
```css
.sf-chooser,.sf-home-copy{display:flex;flex-direction:column}.sf-chooser>div{display:contents}
.sf-chooser .signup-eyebrow{order:1}.sf-chooser h1{order:2}.sf-chooser .sf-picks{order:3}.sf-chooser .sf-terms-line{order:4}.sf-chooser__copy>p:not(.signup-eyebrow){order:5}.sf-fork{order:6}.sf-chooser .sf-idline{order:7}
.sf-home-copy>.sf-idline{order:1}.sf-home-copy>h1{order:2}.sf-home-copy>.sf-picks{order:3}.sf-home-copy>.sf-terms-line{order:4}.sf-home-copy>.sf-more{order:5}.sf-home-copy>.au-lead{order:6}
```
   - `.au-home-hero .sf-idline{margin:0 0 14px}` (W-46); `.au-fit-layout--single{grid-template-columns:minmax(0,760px)}`; `.business-home .au-contact .wy-button{background:var(--sf-navy);color:#fff}`; `.sf-fork a{color:#fff;font-weight:700}`.
8. **Plenipo feature.** plenipo-feature.html:3 uses `au-button au-outline`; plenipo.css:3 gets `justify-content:start`.
9. **docs/CUSTOMER_TRIAL_LAUNCH.md:22-26.** The home hero offers both plans directly; header Free Trial jumps to the cards; /start-here/ opens on the choice.

**Acceptance.**

| Page | 1440x900 | 820x1180 | 390x844 (prompt top ≈672) |
|---|---|---|---|
| home | Choose buttons ≈525-570, terms under them | picks ≈470-650 | identity 84-122, H1 132-231, picks ≈247-473, terms ≈483-523 |
| start-here | right-column Choose ≈160-300, cards from ≤520 | picks ≈380-580 | H1 124-190, picks ≈205-420, terms ≈430-470 |
| pricing | as start-here, fork line in the hero | picks ≈420-620 | picks ≈220-430, terms ≈440-480 |

- At R-phone, the budget rule passes and both picks are visible at 375x667.
- The heading order is h1, then h2, then h3, and `aria-labelledby="packages-title"` resolves.
- The card buttons share one y at 1440 and 820.
- There is one gold action per section, and the band text is 9.8:1.
- No `<p>` appears inside `.sf-picks` (grep).
- Anchors `#packages`, `#customer-plans`, `#how`, `#trial-faq`, `#services`, `#platform`, `#plenipo` and `#contact` resolve.
- A pricing share preview shows the corporate card.
- CHECKS pass, and the link contract is unchanged.

**Depends on.** WP4 and WP5.

### WP7. Plan pages
**Goal.** Put the Start card, terms and next steps in the hero, with no loop.

**Fixes.** W-06, W-09, W-10, W-39, W-41, W-42 (family meta), W-43 #3-4 and W-63 #3.

**Edits.**
1. **business-trial.html** becomes:
```html
<section class="signup-intro sf-hero--plan"><div class="au-shell sf-plan">
<div class="sf-plan__head"><a class="signup-back" href="/start-here/"><span aria-hidden="true">← </span>Compare plans</a><p class="signup-eyebrow">Small Business Essentials · 7 days free</p><h1>Care for the PCs<br>your team counts on.</h1></div>
<div class="sf-start" id="start"><h2 class="sf-start__title">Your business trial starts here.</h2><div class="sf-price">$29 <span>USD / paid employee / month</span></div><div class="sf-callout">Minimum 3 paid employees: <strong>$87/month</strong>.</div><div class="sf-terms-line">7 days free. Payment method required. First bill on day 8 unless canceled.</div><a class="au-button" href="@@BUSINESS_URL@@">Start business free trial @@ARROW@@</a><div class="sf-fine">Your subscription then renews monthly. Signup shows the exact billing and renewal dates, selected price and cancellation instructions.</div>@@NEXT_BUSINESS@@<div class="sf-fine">AI computer care and licensed protection for supported Windows PCs. Human helpdesk, Microsoft 365 licenses, Mac/mobile, parental controls and unlimited AI are not included. <a href="/privacy.html">Privacy information</a>.</div></div>
<div class="sf-plan__lead"><p>Westy AI computer care and licensed Windows protection. $29 USD per paid employee per month, with one supported Windows PC per employee.</p><p>Connected computer actions require setup and supported tools. Licensed Windows protection is separate and requires installation and activation on covered PCs.</p>@@IDLINE@@</div>
</div></section>
<div class="au-shell signup-layout"><aside class="signup-side">…existing "Set up your team" list; cross-link arrows in aria-hidden spans…</aside></div>
```
2. **family-signup.html** uses the same frame with the eyebrow "FamilyCare · 7 days free", the existing H1 and `<div class="sf-start" id="plans">`. Inside the card, in order:
   - "Your family trial starts here.";
   - TERMS_LINE, first;
   - `<div class="sf-tier"><h3>2 supported Windows PCs</h3><div class="sf-price">$39 <span>USD / household / month</span></div><a class="au-button" href="@@FAMILY2_URL@@">Start 2-PC free trial @@ARROW@@</a></div>`;
   - the same tier for 5 PCs, $69 and `@@FAMILY5_URL@@`;
   - `.sf-fine` "Each extra supported Windows PC is $15/month. Choose extra PCs during signup and review your total. Your subscription then renews monthly.";
   - `@@NEXT_FAMILY@@`;
   - the not-included `.sf-fine` with the Privacy link.

   The lead column holds the existing paragraph, the qualifiers and IDLINE. Below the hero, `.trial-family-details` keeps "Your household. Your own accounts.", the long terms under `<h3>Seven free days. Clear terms before you begin.</h3>`, and the cross-link. The filler lines and tagline titles go.
3. **BA.** Register `NEXT_BUSINESS` and `NEXT_FAMILY`. In BA:234, the description ends "…extra PCs $15/month. Seven free days; payment method required."
4. **signup.css.** Add the 2.5 start-card CSS and `.signup-layout{grid-template-columns:minmax(0,760px)}`, because only the aside remains. Delete the `.signup-choices`, `.signup-choice` and `.signup-form` rules that are no longer used (grep first).

**Acceptance.**

| Page | 1440x900 | 820x1180 | 390x844 (prompt open) |
|---|---|---|---|
| business | Start ≈336-386, terms above it | Start ≈490-540 | Start ≈400-450 (at most 500) |
| family | 2-PC ≈316-366, 5-PC ≈455-505 | 2-PC ≈465-515, 5-PC ≈600-650 | 2-PC ≈393-437, 5-PC ≈517-561 (at most 632) |

- At 375x667 the terms line and the first Start are visible.
- The header CTA is an outline jumping to `#start` or `#plans`.
- The card focus ring is `#164c77`.
- Tests count 1 and 2 links (2-PC first).
- No `<p>` appears inside `.sf-start`.
- CHECKS pass.

**Depends on.** WP6.

### WP8. MSP pages: 365, pricing's MSP half, app pages, Trail
**Goal.** Plans one click from the 365 first screen, MSP pricing links landing on MSP plans, and readable plan cards.

**Fixes.**
- W-03, the rest of W-15, W-16 #1 and #3, W-17 #2, W-18 (Pricing link only), W-19 #2-3, W-28, W-34, W-35 (declared sizes), W-45 #2 and W-53 #2.
- W-54 (partly), W-58 (part), W-60 #2 and #4, and W-62 #1.

**Edits.**
1. **`product()`.**
   - BA:159 actions become `{link('See plans and pricing','#pricing')}{link('Book a walkthrough','#contact','au-button au-outline-light')}{link('Try the workflow','#westy','au-text-link au-light')}`, then `<div class="sf-terms-line">Per-technician plans · Unlimited computers · No technician minimum · No setup fee</div>` and the existing "Westy drafts. You decide." No price appears in the hero or meta.
   - Order: `{workflow}{suite}{plans}{app_directory}{calculator}`, proof, the FAQ section, `contact(True)`, then `{trail}` last.
   - BA:163's heading becomes "Questions before you start?" and "View current pricing" points to `#pricing`.
2. **plans.html.** Copy the four `<ul>` lists from pricing-page.html:56-90 verbatim, placing each after its `Get started` button. :30 points to `/pricing.html#msp-plans`. Keep `id="pricing"` and the four `aria-label`s.
3. **pricing-page.html.**
   - In each article (:51-90), move the `Get started` link before `<ul>`, keeping the order founding, crew, fleet, harbor.
   - :98 reads "MSP questions: a few things worth knowing.", and :115 "MSP walkthrough: want to see it together?".
   - westy.css gets `.product-pricing .wy-plan ul{margin:16px 0 0;min-height:0}`.
4. **westy.css.**
   - `.wy-shell` width becomes `min(100% - 2*var(--sf-gutter,40px),1180px)`, and :1085 padding is 40px (32px in the 700px block).
   - `.product-pricing .wy-pricing-layout{grid-template-columns:160px minmax(0,1fr) 160px}` above 1150px.
   - 13px floor: :124, :1032, :1768 and :1799 become 13px.
5. **automation.css.**
   - :93 border becomes `#6b8091`.
   - Add `.automation-site .wy-plan ul{margin:16px 0 0;padding-left:18px;font-size:.875rem;line-height:1.6}` and `.au-progress li > span{color:#536478}`.
   - Text below .8125rem in the plan, fine-print, calculator-label and preview-caption rules is raised to .8125rem; the plan buttons get .875rem.
6. **`suite()` BA:153.** Use `*APP_ASSET_SIZES[APP_SLUGS[app['key']]]` (real sizes; the WebPs match the PNGs).
7. **`app_page()` BA:98.** Add `APP_WEBP = {APP_SLUGS[k]: LOGOS[k] for k in LOGOS}`. The six apps in it get `<picture><source srcset="/assets/automation/{APP_WEBP[slug]}" type="image/webp"><img …existing PNG…></picture>`; the WebPs have the same dimensions as the PNGs. Cloudline keeps its PNG and og:image is unchanged. In app-pages.css:14, add `height:auto`.
8. **trail.html:5.** The `aria-label` gives way to the visible text plus `<span class="au-sr-only"> (opens in a new tab)</span>`.
9. **trail/index.html.**
   - :80 kicker reads "The 8 West Trail · For MSPs and IT support teams".
   - After `#workflow`, add `<section class="trail-closing section-pad"><div class="container"><p class="eyebrow">For MSPs and IT support teams</p><h2>See how the apps fit your work.</h2><div class="hero-actions"><a class="button button-primary" href="/8-west-it-365/#pricing">See plans and pricing</a><a class="button button-secondary" href="/8-west-it-365/#contact">Book a walkthrough</a></div></div></section>`, with `.trail-closing{text-align:center}` in styles.css.

**Acceptance.**
- **365:** "See plans and pricing" and "Book a walkthrough" are in the first screen at R-core (about 405-455 at 1440, and 300-410 at 390). The header jump lands on four cards with inclusions in one row at 1440; at 390 the Founding card is complete.
- **365 anchors and behaviour:** `#westy`, `#apps`, `#pricing`, `#app-directory`, `#answers`, `#contact`, `#how` and `#trail` resolve, and the tabs, demo and calculator still work.
- **Pricing:** the MSP grid is centred at 1440 (within 4px) on a 1180px shell; fine print is 13px.
- **App pages:** a WebP loads with no letterbox; apart from the chrome and the logo `<picture>`, the body text is byte-identical.
- **Form fields:** borders are 3.8:1 or better.
- CHECKS pass, with pricing's four links in order.

**Depends on.** WP4.

### WP9. Information pages
**Goal.** Give each information page a route to both offers and the shared visual system.

**Fixes.** W-22 #2-3, W-29 #2-5, W-30 (CSS only) and W-63 #1-2 on the legacy pages.

**Edits.**
1. **services.html.** After the hero (:135), add an `sf:paths` region filled by BA:
```html
<section class="sf-paths sf-on-light section-pad" aria-labelledby="paths-title"><div class="container"><h2 id="paths-title">Two ways to work with 8 West IT</h2><div class="sf-paths__grid"><div><h3>Managed IT team (arranged separately)</h3><p>Managed IT, Microsoft 365 administration and security services are arranged separately from Small Business Essentials and FamilyCare.</p><a class="button button-secondary" href="/services.html#contact">Get in touch</a></div><div><h3>AI computer-care plans</h3><p>These plans include AI computer care, not a human helpdesk or Microsoft 365 licenses.</p>{picks('svc','rows',light)}{TERMS_LINE}</div></div></div></section>
```
   site.css adds `.sf-paths{background:#fff}`, `.sf-paths :is(h2,h3){color:var(--sf-ink)}`, `.sf-paths__grid{display:grid;grid-template-columns:1fr 1fr;gap:32px}` (one column at 820px and below) and `body:not(.westy-site) .sf-paths .button-secondary{color:var(--sf-ink);border-color:#53647b}` (it must out-rank automation-theme.css:59). In :241, "Start here" becomes "Talk to us".
2. **404.html.** :58 becomes `href="/"`; delete the trust row (:62-67).
3. **Services, service-area, privacy and 404.** Remove the `aria-label` from `.trust-row` and `.hero-card`. `.hero-logo` gets `width="640" height="640" alt=""`.
4. In automation-theme.css, add `@media (max-width:820px){body:not(.westy-site) .hero-card{display:none}}`.
5. **styles.css (the blog).** `.blog-feature-panel img{height:auto}`; `.blog-search input{background:#fff;color:#10233f;border-color:#6b8091}`, with a placeholder colour of `#5b6b80` and `:focus-visible{outline:3px solid var(--sf-focus)}`; `.blog-filter-button{border:1px solid #6b8091}`. No blog.js or content change (D10).

**Acceptance.**
- **Services at 390x844:** the paths block follows the hero, its picks are fully readable and both its buttons are 44px or taller.
- **Legacy pages:** the H1 is 56px or less. The phone hero shows no hero card, so the first content section starts above y=1,000 (it was about 1,600).
- **Blog:** the panel is about 260px tall, and the search text, placeholder and border are 4.5:1, 5.4:1 and 4.1:1.
- **404:** the home link works.
- CHECKS pass.

**Depends on.** WP4 and WP6.

### WP10. Cleanup, docs and full verification
**Goal.** Remove dead rules only after the overrides render correctly, then verify everything.

**Fixes.** W-70 #1 and #3, the remainder of W-23, and the docs.

**Edits.**
1. Delete CSS whose classes no public HTML contains any longer; grep first for `au-header`, `au-nav`, `au-footer`, `wy-header`, `wy-nav`, `wy-footer`, `site-nav`, `nav-toggle`, `nav-cta`, `nav-login` and `trail-mobile-play`:
   - **automation.css:** 39-47, 100-105 and their lines in the 1100/900/650/360 blocks (226-229, 246-254, 290-291, 296-299, 362, 365-367);
   - **westy.css:** 135-163 and 636-667, and their 1150/900/700 counterparts;
   - **styles.css:** 3269-3274 and the trail-nav-enabled header rules (3883-3891, 3913-3965).
2. **Righteous and central.css on home.** In `shell()`, non-product `extra_css` emits nothing (never `href="None"`); site.css adds `.au-bridge .product-name{font-family:inherit}`.
3. **Docs.** Finish README_DEPLOYMENT.md, BLOG_ADMIN.md, DEPLOYMENT_MANIFEST.md (assets/fonts) and docs/CUSTOMER_TRIAL_LAUNCH.md (the verification path).

**Acceptance.**
- The full matrix (R-core, R-phone, R-head and R-zoom) passes on home, start-here, business, family, pricing (top and `#msp-plans`), 365 (top and `#pricing`), milepost, Trail, services, privacy, 404, the blog and one post.
- No horizontal scroll at 320; the logo is uncropped; one gold action per section; layout shift is under 0.05.
- Home requests neither central.css nor Righteous.
- CHECKS pass, and the hold file is unchanged.

**Depends on.** WP1-WP9.

## 4. Not in this change
- W-18 hero, closing and access copy, and the per-app plan routes (D8, Q8).
- W-25, W-26 and W-32, and the re-exports in W-35 (D9, Q9).
- W-31, the W-30 blog.js ARIA and status line, and the blog cover attributes (D10).
- W-36 Cloudflare (D10, Q11). W-37 privacy wording and date (D5).
- W-51 measurement, including pageContext for the signup and app pages (D5, Q5).
- W-12's contact line and W-16's MSP terms and setup FAQ (Q6, Q10).
- W-52; W-53's demo and calculator next steps; W-55, W-56 and W-57; W-59 titles (Q6); W-60 #1 and #3.
- W-61 phone art and gutters; W-62 #2-6; W-65 to W-68 (signin.html body untouched, D7); W-69 share cards (except pricing); W-71 beyond woff2; W-72 to W-74.
- A shared MSP plan component (full W-54); the 365 progress-label layout (W-58).
- C's global refactors: unscoped button aliasing, global shell widths, class renames and the `.signup-lead` conversion.

## 5. Needs Frank (audit section 5.3)
- **Q1, hold:** WP1 fixes live pages but cannot ship while the hold is on main. Decide release and sign-off.
- **Q2, route:** confirm the hero picks to the plan pages and /start-here/ as a chooser (applied). Do not merge it with pricing.
- **Q3 and Q7, 365 main action:** the desktop header keeps the gold walkthrough, so 365 desktop is the one first screen with two gold actions (header and hero). If you choose self-serve first, the header CTA becomes "See plans". No "from $39" appears.
- **Q4:** confirm the flush bottom prompt (static at 500px height and below) and the self-hosted Inter.
- **Q5:** confirm the analytics.js:336 parity hrefs (1.9a) and the sign-in event split (1.9d). The W-51 work is yours to schedule.
- **Q6, approvals:**
  - a pre-signup contact line;
  - "Cancel anytime" on the MSP plans (left unchanged);
  - removing the Founding count and "never goes up while you stay" (done);
  - "Fewer than 3 employees";
  - removing home's "Our team reviews the next step" band (done, W-21);
  - the home title.
- **Q7:** confirm the sign-in labels everywhere (applied) and that signin.html stays.
- **Q8:** which app pages may show plan routes, and the 8 West ID access wording.
- **Q9, brand:** the palette tokens (navy `#071b2c`, gold `#f1b94f`, bronze `#8a5a12`, teal `#0b7773`), resized assets and the share art.
- **Q10, ID lead:** confirm the "What happens next" order and wording (account, email code and password, then review, then payment); the MSP billing terms and setup steps; the cancellation wording; where customers sign in after signup; and a definition of "supported Windows PC".
- **Q11:** the Cloudflare beacon and email obfuscation.
- **Q12:**
  - Plenipo stays on home, moved below the MSP bridge, with an outline button;
  - the blog's audiences;
  - folding Service area into Services;
  - "Serving North America" being dropped from MSP footers.
