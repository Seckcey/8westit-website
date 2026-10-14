# 8 West IT Deployment Guide

This repository contains the public website for **8 West IT, LLC**. Pages remain static HTML/CSS/JS. The September 2026 Westy redesign adds a narrow PHP inquiry endpoint and a private delivery worker, described in `ops/README.md`. The blog admin tool is local-only and generates static files for upload.

> **Hosting note (2026-07):** The site was migrated off HostGator and is now served from the
> Milepost EC2 server (`milepost-ec2` SSH alias, Apache). The HostGator workflow below the
> EC2 section is retained for historical reference only — do not use it.

## Critical Boundary

Do not edit, stage, commit, upload, format, or manage:

```text
web_app/
```

That folder is separate from the public 8westit.com static website.

## Deployment Manifest

**Planned v2.0 customer launch candidate:** do not publish the Free Trial/FamilyCare pages
until the matching ID offer selection, payment-method collection, seven-day trial,
renewal/cancellation disclosure and licensed service delivery pass the agreed
launch gates. [Customer launch notes](docs/CUSTOMER_TRIAL_LAUNCH.md) distinguish
the ID-owned prospective URLs from implemented and deployed functionality.
Source or website CI success alone does not release this hold.
The v2.0 milestone combines this website, matching business/family onboarding and
the forthcoming separately owned Companion PR. It does not describe a live
release or change component/API/schema/offer versions.

Use `DEPLOYMENT_MANIFEST.md` as the authoritative upload list. It separates:

```text
Public files and folders to upload
Local-only files and folders that must not be uploaded
```

## EC2 Deployment (current process)

### Server layout

- SSH alias: `milepost-ec2` (defined in the OneDrive-synced SSH config; passwordless `sudo` is available).
- Web server: Apache. The `8westit.com` vhost (`/etc/apache2/sites-enabled/8westit.conf`) points at:

  ```text
  DocumentRoot /srv/8west/www/8westit.com/current/public
  ```

- Releases live in `/srv/8west/www/8westit.com/releases/<name>/public`, and `current` is a
  symlink to the active release. Each release contains a `public/` docroot. Some files exist
  only on the server (e.g. `metrics_history.php`) — always seed a new release by copying the
  current one, never from scratch.

### Deploy steps (from the repo root, Git Bash)

1. Make sure the working tree is what you intend to ship and it has been pushed to `origin/main`.

2. **If you changed any image, stamp the asset URLs first:**

   ```bash
   python tools/stamp-assets.py
   ```

   Skipping this is the single easiest way to waste an afternoon. `.htaccess` caches
   images for seven days and Cloudflare honours it, so a replaced file deploys
   perfectly and changes nothing anyone can see — the CDN keeps serving the old bytes
   from the same unchanged URL. It happened on 2026-08-10 with a Westy avatar: the
   plain URL returned the previous file while the same URL with `?cb=` returned the
   new one, `cf-cache-status: HIT`. Stamping appends a content hash so the URL moves
   when the bytes do. Commit the stamped pages.

   Note this also means **verifying a deploy with a cache-buster hides the bug**.
   Check the plain URL, the way a browser would.

   Files under `assets/trail/` use a content hash in the filename instead of a
   query-string stamp. If one changes, copy it under a new hashed filename and
   update every reference. Do not overwrite an existing hashed Trail asset.

3. Create a new release as a copy of the active one, overlay the public files from the repo,
   and flip the symlink:

   **The current `DEPLOYMENT_MANIFEST.md` is the authoritative public upload list.**
   Reconcile the example below with that manifest for every release; it is not an
   alternative release inventory. Plenipo requires `plenipo/index.html`,
   `plenipo.css`, its two images under `assets/brand/plenipo/`, and the updated
   homepage and sitemap. The app discovery release adds seven `*/index.html`
   routes listed in the manifest, `app-pages.css`, seven stamped logo copies in
   `assets/brand/apps/`, the 365 page, pricing FAQ, and sitemap. Build the pages with `python tools/build-automation.py`
   and pass its `--check` mode before packaging. A Plenipo-only release can seed
   from the current release and overlay those six verified public files, leaving
   the existing private inquiry setup and server-only files intact.

   **Changes to forms or delivery also require the private inquiry procedure in
   `ops/README.md`.** Public files alone do not configure inquiry delivery; never
   copy the private implementation or queue into the public document root.

   ```bash
   TS=$(date -u +%Y%m%dT%H%M%SZ); REL="deploy-$TS"
   PREV=$(ssh milepost-ec2 "basename \$(sudo -n readlink -f /srv/8west/www/8westit.com/current)")
   ssh milepost-ec2 "sudo -n cp -a /srv/8west/www/8westit.com/releases/$PREV /srv/8west/www/8westit.com/releases/$REL"
   tar czf - .htaccess 404.html index.html pricing.html privacy.html service-area.html \
     services.html signin.html styles.css script.js analytics.js robots.txt sitemap.xml site.webmanifest \
     central/index.html central.css plenipo/index.html plenipo.css \
     8-west-id/index.html milepost/index.html coastmark/index.html safeharbor/index.html \
     logbook/index.html cloudline/index.html control-panel/index.html app-pages.css \
     westy.css westy.js automation.css automation-theme.css automation.js automation-data.js api/inquiries.php \
     site-365.webmanifest \
     8-west-it-365/index.html trail/index.html assets blog/index.html blog/blog.js blog/posts.json blog/rss.xml blog/posts \
     | ssh milepost-ec2 "sudo -n tar xzf - -C /srv/8west/www/8westit.com/releases/$REL/public"
   ssh milepost-ec2 "sudo -n ln -sfn /srv/8west/www/8westit.com/releases/$REL /srv/8west/www/8westit.com/current"
   ```

   Never put `$(readlink -f /srv/8west/www/8westit.com/current)` directly inside an `ssh` command
   from Git Bash — it can be expanded locally (to nothing) before SSH sees it, which once flipped
   `current` to an empty release. Resolve the previous release name in its own step as above, and
   confirm the symlink only after the new release is fully populated.

   Before switching, verify Apache's actual user (`www-data` on this host) can
   traverse the candidate directories and read every public file. A private
   deployment umask can turn a requested `0750` directory into `0700`; explicitly
   set reviewed new public directories to `root:www-data 0750` and files to
   `root:www-data 0640`, then check readability with `sudo -u www-data test -r`
   and directory traversal with `test -x`. Preserve unrelated existing entries
   and keep protected controls/backups root-only. A failed origin check after
   switching must restore the retained previous symlink before retrying.

   A new release is always a **copy of the current one**, never an empty directory: some files
   exist only on the server (`metrics_history.php`) and starting from scratch loses them.

   Adjust the `tar` file list if `DEPLOYMENT_MANIFEST.md` changes. Never include `web_app/`,
   `tools/`, `blog/.generated-posts.json`, or any other manifest "do not upload" entry.

4. Verify — plain URLs, no cache-busting:

   ```bash
   for u in / /8-west-it-365/ /pricing.html /trail/ /services.html /service-area.html /blog/ /privacy.html; do
     printf "%-24s " "$u"; curl -s -o /dev/null -w "%{http_code}
" "https://8westit.com$u";
   done
   ```

   For the app discovery release, also check the seven plain URLs, their
   self-canonicals, logo requests, links back to `/8-west-it-365/`, and desktop
   and phone navigation. `robots.txt` must allow the routes and `sitemap.xml`
   must list them. Crawl eligibility does not prove search-engine indexing.

   Confirm the product route's badge-free identity, fonts, manifest, and social
   card all resolve from their plain public URLs:

   ```bash
   for u in \
     /site-365.webmanifest \
     /assets/brand/8w365/8w365-symbol-dark.svg \
     /assets/brand/8w365/fonts/Righteous-Regular.ttf \
     /assets/brand/8w365/fonts/BarlowCondensed-ExtraBold.ttf \
     /assets/og/8w365-open-graph-v2.png; do
     printf "%-72s " "$u"; curl -s -o /dev/null -w "%{http_code}\n" "https://8westit.com$u";
   done
   ```

   Open both conversion routes as separate audience checks: `/` must lead a
   small or medium-sized business toward 8 West IT managed support, while
   `/8-west-it-365/` must lead an MSP or IT support business toward the product.
   The corporate header on both routes must remain the normal 8 West IT logo;
   both hero sections present Westy over the connected-world artwork. The small
   corporate-to-product bridge retains the established woody brand symbol.

   Confirm the retired campaign shortcut redirects to the canonical 8 West IT 365 product page
   and preserves attribution parameters:

   ```bash
   curl -sI "https://8westit.com/365?utm_source=legacy" | grep -Ei "^(HTTP/|location:)"
   ```

   Also open one published blog post, and if you changed an image, confirm the page
   requests the stamped URL and that URL returns the new file.

5. Add a row to the release history below.

### Rollback

Point `current` back at the previous release:

```bash
ssh milepost-ec2 "sudo -n ln -sfn /srv/8west/www/8westit.com/releases/<previous-release> /srv/8west/www/8westit.com/current"
```

List available releases with:

```bash
ssh milepost-ec2 "sudo -n ls /srv/8west/www/8westit.com/releases/"
```

### Release history

Newest first. `ssh milepost-ec2 "sudo -n ls /srv/8west/www/8westit.com/releases/"` is the
authoritative list; this table is the reason each one exists.

| Release | Date (UTC) | Notes |
| --- | --- | --- |
| `business-signup-20261002T140903Z-878adcf` | 2026-10-02 | Business/MSP signup paths from `878adcfed781f35d8f6706a44f82e12ad4ce799a` ([PR #33](https://github.com/Seckcey/8westit-website/pull/33)); exact-main CI `37003289414` passed. Five-file overlay, exact origin hashes, 18 public URL checks, desktop/phone browser and keyboard checks, and completed real customer signup/MFA/portal acceptance verified; 217 unrelated entries preserved. An initial new-directory permission failure rolled back automatically before a corrected Apache-user-readable candidate passed. Previous `app-discovery-20260927T203759Z-c417d6e` retained. See the [cross-app release record](https://github.com/Seckcey/8westit_webapp/blob/main/docs/deployment/BUSINESS_SIGNUP_RELEASE_2026_10_02.md). |
| `app-discovery-20260927T203759Z-c417d6e` | 2026-09-27 | Seven public IT 365 app discovery pages from merge `c417d6ece7c5cfcb2b651b76e262b793bab70e5f` ([PR #31](https://github.com/Seckcey/8westit-website/pull/31)); exact-main CI `36348355421` passed. Eighteen-file public overlay, origin hashes, plain public URLs, desktop/mobile rendering, Apache syntax, and rollback target verified. Previous `plenipo-20260927T165146Z-9d9a39d` retained. See [release record](docs/APP_DISCOVERY_2026-09-27.md#production-release). |
| `plenipo-20260927T165146Z-9d9a39d` | 2026-09-27 | Plenipo homepage feature and `/plenipo/` page from merge `9d9a39d7eff17a9a3e311c0a29c053bcbb067d29` ([PR #29](https://github.com/Seckcey/8westit-website/pull/29)); six-file public overlay, exact-main CI, source hashes and live desktop/mobile checks passed. Previous `central-family-20260924-87153cb` retained for rollback. See [release record](docs/PLENIPO_FEATURE_2026-09-27.md#production-release). |
| `corporate-branding-20260907T071746Z` | 2026-09-07 | Cursive corporate horizontal/square branding across headers, blog templates and site icons; merge `2df3b92a491d09ae4d131a5c5803e315be182012`. 24-file overlay, public hash and desktop/mobile checks passed. See [release record](docs/CORPORATE_BRANDING_2026-09-07.md). |
| `worldwide-20260907T0443Z` | 2026-09-07 | Worldwide copy, service coverage metadata, connected-world hero artwork and separate social cards for home and 365; merge `46eb44a26205e6b2d67948f91d027816bd0ccf8d`. Eight public files overlaid onto the prior release; public assets, routes and browser rendering verified. See the [release record](docs/WORLDWIDE_RELEASE_2026-09-07.md). |
| `westy-redesign-20260906-2` | 2026-09-06 | Previous Westy redesign and current rollback target, with the mail-worker configuration isolation fix; merge `301ee98569a3996b8e3fdc0ceb26798a81718bbb`. Public pages, asset hashes, inquiry token endpoint and empty delivery-worker run verified. See the [release record](docs/design/westy-redesign-2026-09-06/RELEASE.md). |
| `westy-redesign-20260906` | 2026-09-06 | Initial Westy visual release from merge `f535ee92fa800295a5d305730f029363ff27cae4`; superseded by `-2` after a mailer bootstrap variable collision was caught. Do not use this version as the delivery-worker rollback target. |
| `restore-corporate-home-20260829T075041Z` | 2026-08-29 | Restores the original small-business IT support homepage, keeps 8 West IT 365 on its dedicated product page, and adds one restrained branded 365 section to the corporate homepage; exact merge `ca2f31c3202abdbf0eca47aee540edb1e1a7b133` |
| `support-365-split-20260829T070707Z` | 2026-08-29 | Splits the SMB managed-support homepage from the MSP-facing 8 West IT 365 product funnel, restores the corporate header logo, and adds the badge-free Coast Highway product identity; exact merge `c320c7148e468709f2db6abe3cfde8526f97e4be` |
| `customer-service-status-20260829T004743Z` | 2026-08-29 | Updates the public status of live versioned service goals and human-approved technician time; exact merge `3c44c89026ba40550070838f7d5c36991e4f4d3d` |
| `dogfood-20260827T061259Z` | 2026-08-27 | Names 8 West IT as the MSP behind and using 8 West IT 365; clarifies app boundaries, unfinished handoffs, and human-only ticket closure |
| `trail-launch-20260827T001924Z` | 2026-08-27 | 8 West Trail homepage module and landing page, consent-gated Trail analytics, campaign-safe game links, and legacy `/365` redirect |
| `copy-20260811T075423Z` | 2026-08-11 | Mission Control retired; whole site rewritten in plain English; `#apps` moved above Westy; two pricing FAQ answers made visible to match their structured data |
| `ga4-cutover-20260811T035911Z` | 2026-08-11 | Consent-first GA4 cutover and Search Console verification tag |
| `westy-set-20260811T000448Z` | 2026-08-11 | Fourth Westy pose; all four slots real art |
| `westy-approve-20260810T235954Z` | 2026-08-10 | Approving Westy — the "he drafts, you approve" image |
| `stamped-20260810T235615Z` | 2026-08-10 | Content-hash stamping on image URLs (fixes the stale-CDN bug) |
| `westy-size-20260810T235220Z` | 2026-08-10 | Avatars rendered larger; 62px was too small to read a pose |
| `westy-point-20260810T234854Z` | 2026-08-10 | Pointing Westy, keyed off magenta |
| `westy-20260810T225102Z` | 2026-08-10 | Westy section, self-healing section, founding cohort of 36 |
| `frontpage-20260810T212440Z` | 2026-08-10 | Real OG image, product marks, comparison table, sticky mobile CTA |
| `blog-20260810T173552Z` | 2026-08-10 | Eight overdue posts published |
| `msp365-20260810T163151Z` | 2026-08-10 | Homepage becomes 8 West IT 365; local services move to `/services.html`; `platform.html` retired with a 301 |
| `tenant-login-20260722T173658Z` | 2026-07-22 | Tenant Login points to 8 West ID |
| `platform-split-20260722T170617Z` | 2026-07-22 | `platform.html` rebuilt as marketing page (later retired) |
| `mspplatform-20260722T165632Z` | 2026-07-22 | `signin.html` becomes the MSP Platform page |
| `signin-20260722T164421Z` | 2026-07-22 | Tenant sign-in app launcher with suite app tiles |
| `suite-20260722T163205Z` | 2026-07-22 | MSP suite platform page + per-technician pricing |
| `analytics-20260720T091437Z` | 2026-07-20 | Umami analytics replaces the dormant GA4 loader |
| `hostgator-20260717T121624Z` | 2026-07-17 | Final HostGator-era snapshot |

Keep this table updated on every deploy.

## Blog Deployment Steps

1. Start the local admin tool:

   ```powershell
   node tools/blog-admin/server.js
   ```

2. Open the admin locally:

   ```text
   http://127.0.0.1:8787
   ```

3. Create, edit, draft, schedule, or publish the post.
4. Click `Generate Static Site`.
5. Confirm the generated public blog files exist:

   ```text
   blog/index.html
   blog/blog.js
   blog/posts.json
   blog/rss.xml
   blog/posts/
   sitemap.xml
   ```

6. Confirm future scheduled posts are not visible in:

   ```text
   blog/index.html
   blog/posts.json
   blog/rss.xml
   sitemap.xml
   blog/posts/
   ```

7. Deploy to EC2 with the steps above (the tar list already includes the public blog files).

## Scheduled Posts

Scheduled posts become public only when all of these are true:

1. The post status is `Scheduled`.
2. The publish date/time has passed.
3. `Generate Static Site` has been run again.
4. The regenerated public files have been deployed to EC2.

Future scheduled posts must not appear in `blog/posts.json`, RSS, generated post pages, or `sitemap.xml`.

## Final Pre-Deploy Check

1. Review `DEPLOYMENT_MANIFEST.md`.
2. If any image changed, confirm `python tools/stamp-assets.py` has been run and the
   stamped pages are committed.
3. Run `python -m unittest discover -s tests` — the analytics contract must pass.
4. Confirm `robots.txt` only references public crawl instructions and the public sitemap.
5. Confirm `sitemap.xml` includes published public URLs only, including
   `https://8westit.com/8-west-it-365/`.
6. Confirm `tools/blog-admin/`, `web_app/`, and draft source JSON are not in the tar list.
7. Deploy, then verify `https://8westit.com/`, `https://8westit.com/8-west-it-365/`,
   `https://8westit.com/pricing.html`, `https://8westit.com/trail/`,
   `https://8westit.com/blog/`, and one published post URL.

For admin usage details, see `BLOG_ADMIN.md`.

## HostGator (historical, do not use)

The site was previously uploaded manually to HostGator `public_html/`. That hosting was
retired in July 2026; DNS for `8westit.com` now points at the EC2 server. The public
`.htaccess` guardrail that returns 404 for `/tools` and `/web_app` still ships with the
site as defense-in-depth.
