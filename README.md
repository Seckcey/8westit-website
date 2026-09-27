# 8westit.com

The public website for **8 West IT, LLC**. Two offers, two distinct audiences,
one repository:

| Path | Audience | Job |
|---|---|---|
| `/` | Small and medium-sized businesses | Convert visitors into **8 West IT managed-support** customers |
| `/services.html`, `/service-area.html` | Small and medium-sized businesses worldwide | Managed IT support details and worldwide remote coverage |
| `/8-west-it-365/` | MSP owners and IT support businesses | Sell **8 West IT 365**, the suite built and used inside the 8 West IT MSP |
| `/pricing.html` | MSP owners and IT support businesses | Published 8 West IT 365 product pricing |
| `/trail/` | MSP owners and technicians | Playable product tour that connects the 8 West Trail to the real workflow |
| `/plenipo/` | People organizing AI work on Windows | Plenipo overview with a link to the current product site |
| `/blog/` | Both | Ten posts, eight aimed at MSPs |

Live at **https://8westit.com**.

## What it is built from

Hand-written static HTML, one stylesheet, one script file. **No framework, no build
step, no dependencies, no package manager.** That is deliberate: the whole site
is served as files by Apache, first byte lands in under 200ms, and anybody can
open `index.html` and read it.

```
index.html          8 West IT managed support — the SMB conversion page
8-west-it-365/      8 West IT 365 — the MSP/IT support business product page
trail/index.html    The 8 West Trail campaign landing page
pricing.html        Four plans, published prices
services.html       Worldwide managed IT services
service-area.html   Worldwide remote support and service planning
signin.html         Static app launcher for existing tenants
privacy.html        Privacy notice
404.html
styles.css          One stylesheet, ~2500 lines, sectioned by page area
script.js           Nav, scroll reveals, the founding-places counter
analytics.js        Consent-gated GA4, 11 approved events, gated by tests/
assets/             Brand marks, Westy avatars, OG image, Trail campaign art
blog/               GENERATED — do not hand-edit, see BLOG_ADMIN.md
tools/              LOCAL ONLY — never deployed
tests/              Analytics privacy contract, runs in CI
```

## Working on it

The homepage, IT 365, Central and Plenipo pages are generated from
`tools/build-automation.py` and `tools/automation/`. Edit their source templates,
then run `python tools/build-automation.py` and its `--check` mode. See
[Plenipo feature notes](docs/PLENIPO_FEATURE_2026-09-27.md) for assets and release scope.

There is nothing to install. Edit the files, then:

```bash
python -m http.server 8080     # open http://127.0.0.1:8080
python -m unittest discover -s tests
python tools/stamp-assets.py   # only if you changed an image
```

Deploying is documented in **[README_DEPLOYMENT.md](README_DEPLOYMENT.md)** and the
file list lives in **[DEPLOYMENT_MANIFEST.md](DEPLOYMENT_MANIFEST.md)**. Read both
before your first deploy; there are two traps in there that have each cost a day.

## Things worth knowing before you change something

**The blog is generated.** `blog/` is written by `tools/blog-admin`. Editing it by
hand works until the next generation silently overwrites you. See
[BLOG_ADMIN.md](BLOG_ADMIN.md). The generator also owns `sitemap.xml`, so add new
static pages to its `staticUrls` list or they vanish on the next publish.

**Images are cache-stamped.** `.htaccess` caches images for seven days and
Cloudflare honours it, so replacing a file changes nothing a visitor sees — the
CDN keeps serving the old bytes from the same URL. `tools/stamp-assets.py` appends
a content hash to image URLs. **Run it after changing any image, before deploying.**

**Analytics events are a contract.** `analytics.js` may only send the eleven approved
event names, with categorical properties, never free-form URLs or page text.
`tests/test_analytics_contract.py` enforces this in CI and will fail the build if a
new event appears. That is intentional — it is the guardrail on a deliberately
privacy-narrow analytics setup.

**Google Analytics is explicit opt-in.** The Google tag is not requested and no
Google analytics network call is made until a visitor chooses **Allow analytics**.
The choice is stored in that browser's local storage and can be changed from
`privacy.html`. Advertising storage, advertising user data, advertising
personalization, Google Signals, and URL passthrough stay disabled. Page views use
the validated canonical static-page origin and path plus fixed page and
referring-source categories; query strings, hashes, page text, raw clicked-link
URLs, and user IDs are not sent by this site code. Missing, non-HTTPS, foreign-host,
or port-bearing canonical values fall back to the fixed `/404.html` location.

### GA4 stream setup contract

`analytics.js` uses the production web stream created for 8 West IT 365:

```text
Measurement ID: G-33982TC49Q
GA4 Property ID: 549416304
Web Stream ID: 15415551232
```

The website uses the public **Measurement ID** (`G-...`). Westalytics uses the
numeric **GA4 Property ID**. The analytics contract test rejects the former
placeholder and any unexpected stream ID; all tests must pass before deployment.

The GA4 web stream must match the code's narrow collection boundary:

1. Use `https://8westit.com` as the web stream URL.
2. Turn **Enhanced Measurement off**. The site sends one manual `page_view` and its
   eleven approved categorical events; leaving Enhanced Measurement on would add a
   second, broader set of page, outbound-click, scroll, search, download, and form
   events.
3. Keep Google Signals, ads personalization, and user-provided data collection off
   in the GA property as well as in the site code.
4. Mark only `signup_started` as the initial key event.
5. Do not configure cross-domain measurement, User-ID, or additional tracking in
   `id.8westit.com` as part of this website cutover.
6. Run `python -m unittest discover -s tests -v` and require a completely green run.

**Everything the product page claims is built.** `/8-west-it-365/` names what is *not* finished
(patch management, EDR, non-Windows agents) rather than leaving buyers to discover
it later. The pricing is published because two of the seven competitors in the
comparison table will not publish theirs — that contrast is the argument. Do not
add a claim you cannot demonstrate; it costs more here than the feature is worth.

**The Founding Crew count is real.** 36 places, and the number on the product and
pricing pages matches
what signup will actually accept. See [docs/PRODUCT_STRATEGY_STATUS.md](docs/PRODUCT_STRATEGY_STATUS.md).

## Where the rest of it lives

This repo is only the website. The managed-support service is presented here, while
the 8 West IT 365 product sold at `/8-west-it-365/` runs in separate repositories:

| | |
|---|---|
| Sign-in, tenants, billing | `Seckcey/8_west_id` — id.8westit.com |
| Milepost (RMM) | `Seckcey/8westit_webapp` — support.8westit.com |
| Safeharbor (help desk) | `Seckcey/8_west_helpdesk` — safeharbor.8westit.com |
| Coastmark (billing) | `Seckcey/coastmark` — coastmark.8westit.com |
| Control Panel | `Seckcey/8_west_control_panel` — cp.8westit.com |
| Westy (the assistant) | `Seckcey/8_west_westy` — westy.8westit.com |

Signup, Checkout and subscription state are all in **8 West ID**, not here. The
website only links to `id.8westit.com/signup.php`.

## Documentation index

| File | What it covers |
|---|---|
| [README_DEPLOYMENT.md](README_DEPLOYMENT.md) | How to deploy, roll back, and the release history |
| [DEPLOYMENT_MANIFEST.md](DEPLOYMENT_MANIFEST.md) | Exactly what ships and what must never ship |
| [BLOG_ADMIN.md](BLOG_ADMIN.md) | Running the local blog tool, drafts and scheduling |
| [docs/PRODUCT_STRATEGY_STATUS.md](docs/PRODUCT_STRATEGY_STATUS.md) | Positioning, pricing, and which older strategy docs are void |
| [assets/westy/README.md](assets/westy/README.md) | Westy's avatar slots and how to generate new poses |
| [docs/archive/](docs/archive/) | Completed 2026 rollout checklists, kept for history |
