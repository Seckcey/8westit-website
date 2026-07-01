# 8 West IT HostGator Deployment Guide

This repository contains the static public website for **8 West IT, LLC**. The blog admin tool is local-only and generates static files for upload. The site must remain simple, static, and HostGator-friendly.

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

7. Upload only the public website files listed in `DEPLOYMENT_MANIFEST.md`.

## HostGator Upload Checklist

Upload these public files and folders to the HostGator site root, usually `public_html/`:

```text
.htaccess
404.html
index.html
privacy.html
service-area.html
services.html
styles.css
script.js
analytics.js
robots.txt
sitemap.xml
site.webmanifest
assets/
blog/index.html
blog/blog.js
blog/posts.json
blog/rss.xml
blog/posts/
```

If a post references images or downloads outside `assets/`, also upload those specific public asset folders only after confirming they are intended for the website.

## Do Not Upload

Never upload the local admin tool:

```text
tools/blog-admin/
```

Never upload the separate app workspace:

```text
web_app/
```

Do not upload draft-only or scheduled source content unless the goal is a private source backup outside HostGator public hosting:

```text
tools/blog-admin/content/posts/
```

Do not upload local project files, source documents, Git folders, workspace settings, temporary files, or secrets.

## Scheduled Posts

Scheduled posts become public only when all of these are true:

1. The post status is `Scheduled`.
2. The publish date/time has passed.
3. `Generate Static Site` has been run again.
4. The regenerated public files have been uploaded to HostGator.

Future scheduled posts must not appear in `blog/posts.json`, RSS, generated post pages, or `sitemap.xml`.

## Final Pre-Upload Check

1. Review `DEPLOYMENT_MANIFEST.md`.
2. Confirm `robots.txt` only references public crawl instructions and the public sitemap.
3. Confirm `sitemap.xml` includes published public blog URLs only.
4. Confirm `tools/blog-admin/` and `web_app/` are not in the upload queue.
5. Upload the public files.
6. Visit `https://8westit.com/`, `https://8westit.com/blog/`, and one published post URL after upload.

For admin usage details, see `BLOG_ADMIN.md`.
