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
The hold is enforced: `deploy/deploy.sh` refuses any commit that contains
`deploy/PUBLICATION_HOLD`. Delete that file in the pull request that launches the trial.

The upload list is `PUBLIC_PATHS` in `deploy/deploy.sh`; nothing outside it ever ships.
`DEPLOYMENT_MANIFEST.md` explains it and lists what must never be uploaded.

## Shared page frame (site.css, Inter, markers and partials)

- **`site.css`** (repo root) holds the self-hosted Inter `@font-face`, the shared colour and type
  tokens, the focus rings, the shared button rules and every shared component: the one header
  and footer (`sf-` classes), the plan picks (`.sf-picks`, which switch to a compact tile by
  container query when the group is 440px or narrower), the approved terms and identity lines,
  the analytics prompt bar and the services "two ways" block. It is the last stylesheet on every page
  except the retired `/central/` notice, so it wins over the older stylesheets. Like `styles.css`
  it has no `?v=` stamp: `.htaccess` serves CSS with `no-cache`, so a CSS edit rewrites no page.
  It ships through `PUBLIC_PATHS`.
- **`assets/fonts/inter-latin-wght-normal-<sha256[:8]>.woff2`** is Inter's variable latin file,
  copied unchanged from `@fontsource-variable/inter` 5.3.0 (the version and full sha256 are in
  `site.css`'s header comment), with its licence beside it in `assets/fonts/OFL-Inter.txt`.
  `.htaccess` serves `.woff2` as `font/woff2` with `Cache-Control: public, max-age=31536000,
  immutable`, so never overwrite the file: add a new font under its own hash, point `FONT` in
  `tools/build-automation.py` and the `@font-face` URL in `site.css` at it, and rebuild. The
  generator stops if the file is missing, its name does not carry its hash, or `site.css` does
  not load it.
- **Generated pages:** `tools/build-automation.py` ends every page's `<head>` with the font
  preload and `/site.css`, and stops if any stylesheet would follow `/site.css`.
- **Hand-written pages** (services, service-area, privacy, 404, signin and `trail/index.html`)
  carry `<!-- sf:head --><!-- /sf:head -->` just before `</head>`, and `sf:header` and `sf:footer`
  regions where their header and footer go (services.html also has an `sf:paths` region, filled
  with the managed-services and plan-picks block from `services_paths()`). The generator owns everything between the markers and
  rewrites it on every run; edit the rest of each page by hand as before and keep the markers in
  place. Change the header and footer in the generator (`FRAME`, `site_header()`, `site_footer()`).
- **Blog:** the generator also writes `tools/site-frame/{head,header,footer}.html` (`tools/` never
  ships), and `tools/blog-admin/lib/blog-core.js` copies them into every blog page. After a frame change, run
  the generator and then the blog tool (`Generate Static Site`, or
  `node -e "require('./tools/blog-admin/lib/blog-core.js').generateSite()"`).
  `python tools/build-automation.py --check` fails with "blog chrome is stale: run the blog tool"
  until the blog carries the current frame.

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

### Deploy

1. **If you changed any image, stamp the asset URLs and commit the result first:**
   `python tools/stamp-assets.py`. `.htaccess` caches images for seven days and Cloudflare
   honours it, so a replaced file under an unchanged URL keeps showing the old picture. Files
   under `assets/trail/` and `assets/westy/2026/` carry a content hash in their names instead:
   add a newly hashed copy and update the references; never overwrite one.
2. Merge the change to `main` with green CI. Then, from a clone of this repo in Git Bash:

   ```bash
   bash deploy/deploy.sh --check      # what would change; changes nothing
   bash deploy/deploy.sh              # ship origin/main
   ```

   The script copies the live release to a new folder under `releases/`, so server-only files
   (`metrics_history.php`, the private inquiry code) carry over. It lays the public files from
   git on top with the owner and permissions of the files they replace, checks that Apache can
   read them, switches `current` to the new folder in one step, reloads the contact form's PHP
   runtime and checks the real HTTPS pages. If a check fails it switches straight back. Nothing
   is ever deleted from a release.
3. Form or delivery changes also need the private inquiry procedure in `ops/README.md`; public
   files alone do not configure inquiry delivery.
4. Check the plain URLs, without cache-busters, the way a browser would:

   ```bash
   for u in / /8-west-it-365/ /pricing.html /trail/ /services.html /service-area.html /blog/ /privacy.html; do
     printf "%-24s " "$u"; curl -s -o /dev/null -w "%{http_code}\n" "https://8westit.com$u"
   done
   ```

### Rollback

```bash
bash deploy/deploy.sh --rollback   # switch back to the release that was live before the last deploy
```

Older releases stay in `/srv/8west/www/8westit.com/releases/`; the script keeps the ten newest
it made, and never removes the live or previous one.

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

7. Commit, merge and deploy with `bash deploy/deploy.sh` (the public blog files are in its upload list).

## Scheduled Posts

Scheduled posts become public only when all of these are true:

1. The post status is `Scheduled`.
2. The publish date/time has passed.
3. `Generate Static Site` has been run again.
4. The regenerated public files have been deployed to EC2.

Future scheduled posts must not appear in `blog/posts.json`, RSS, generated post pages, or `sitemap.xml`.
