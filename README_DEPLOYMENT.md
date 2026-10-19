# 8 West IT Deployment Guide

This repository contains the public website for **8 West IT, LLC**. Pages remain static HTML/CSS/JS. The September 2026 Westy redesign adds a narrow PHP inquiry endpoint and a private delivery worker, described in `ops/README.md`. The blog admin tool is local-only and generates static files for upload.

The site is served from the shared EC2 server (`milepost-ec2` SSH alias, Apache).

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


### Rollback

Point `current` back at the previous release:

```bash
ssh milepost-ec2 "sudo -n ln -sfn /srv/8west/www/8westit.com/releases/<previous-release> /srv/8west/www/8westit.com/current"
```

List available releases with:

```bash
ssh milepost-ec2 "sudo -n ls /srv/8west/www/8westit.com/releases/"
```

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
