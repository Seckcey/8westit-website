# 8 West IT Deployment Guide

This repository contains the static public website for **8 West IT, LLC**. The blog admin tool is local-only and generates static files for upload. The site must remain simple and static.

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

2. Create a new release as a copy of the active one, overlay the public files from the repo,
   and flip the symlink:

   ```bash
   TS=$(date -u +%Y%m%dT%H%M%SZ); REL="deploy-$TS"
   PREV=$(ssh milepost-ec2 "basename \$(sudo -n readlink -f /srv/8west/www/8westit.com/current)")
   ssh milepost-ec2 "sudo -n cp -a /srv/8west/www/8westit.com/releases/$PREV /srv/8west/www/8westit.com/releases/$REL"
   tar czf - .htaccess 404.html index.html platform.html signin.html privacy.html service-area.html \
     services.html styles.css script.js analytics.js robots.txt sitemap.xml site.webmanifest \
     assets blog/index.html blog/blog.js blog/posts.json blog/rss.xml blog/posts \
     | ssh milepost-ec2 "sudo -n tar xzf - -C /srv/8west/www/8westit.com/releases/$REL/public"
   ssh milepost-ec2 "sudo -n ln -sfn /srv/8west/www/8westit.com/releases/$REL /srv/8west/www/8westit.com/current"
   ```

   Never put `$(readlink -f /srv/8west/www/8westit.com/current)` directly inside an `ssh` command
   from Git Bash — it can be expanded locally (to nothing) before SSH sees it, which once flipped
   `current` to an empty release. Resolve the previous release name in its own step as above, and
   confirm the symlink only after the new release is fully populated.

   Adjust the `tar` file list if `DEPLOYMENT_MANIFEST.md` changes. Never include `web_app/`,
   `tools/`, `blog/.generated-posts.json`, or any other manifest "do not upload" entry.

3. Verify:

   ```bash
   for u in https://8westit.com/ https://8westit.com/signin.html https://8westit.com/blog/; do
     echo -n "$u -> "; curl -s -o /dev/null -w "%{http_code}\n" "$u";
   done
   ```

   Also open one published blog post URL.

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

| Release | Date (UTC) | Notes |
| --- | --- | --- |
| `hostgator-20260717T121624Z` | 2026-07-17 | Final HostGator-era snapshot |
| `analytics-20260720T091437Z` | 2026-07-20 | Umami analytics replacement |
| `suite-20260722T163205Z` | 2026-07-22 | MSP suite platform page + pricing (`platform.html`) |
| `signin-20260722T164421Z` | 2026-07-22 | Tenant sign-in app launcher (`signin.html`) with suite app tiles |
| `mspplatform-20260722T165632Z` | 2026-07-22 | `signin.html` becomes the MSP Platform page; `platform.html` removed; "Try 8 West IT 365" mailto CTA |
| `platform-split-20260722T170617Z` | 2026-07-22 | `platform.html` rebuilt as marketing page; `signin.html` kept as interim launcher |
| `tenant-login-20260722T173658Z` | 2026-07-22 | Tenant Login points to 8 West ID (`https://id.8westit.com`) |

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
2. Confirm `robots.txt` only references public crawl instructions and the public sitemap.
3. Confirm `sitemap.xml` includes published public URLs only.
4. Confirm `tools/blog-admin/`, `web_app/`, and draft source JSON are not in the tar list.
5. Deploy, then verify `https://8westit.com/`, `https://8westit.com/blog/`, and one published post URL.

For admin usage details, see `BLOG_ADMIN.md`.

## HostGator (historical, do not use)

The site was previously uploaded manually to HostGator `public_html/`. That hosting was
retired in July 2026; DNS for `8westit.com` now points at the EC2 server. The public
`.htaccess` guardrail that returns 404 for `/tools` and `/web_app` still ships with the
site as defense-in-depth.
