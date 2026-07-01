# 8 West IT Frontdoor Website Deployment Guide

This repository contains the static frontdoor website for **8 West IT, LLC**.

The frontdoor website is separate from the Milepost application workspace.

## Critical Boundary

Do not edit, stage, commit, upload, format, search, or manage:

```text
web_app/
```

## Blog System

The public blog is generated as static files under:

```text
blog/
```

The local owner/admin tool lives under:

```text
tools/blog-admin/
```

Run it locally with:

```powershell
node tools/blog-admin/server.js
```

Then open `http://127.0.0.1:8787`, edit posts, and click `Generate Static Site`.

For the full workflow, see `BLOG_ADMIN.md`.

Deploy the generated static output only. Upload the normal frontdoor site files plus `blog/`, `assets/`, `styles.css`, `script.js`, `analytics.js`, `robots.txt`, `sitemap.xml`, and `site.webmanifest`.

Do not upload `tools/blog-admin/` as a public admin panel. Do not add WordPress or a database for the blog; this system is intentionally static and HostGator-friendly.

Scheduled posts stay private in the source JSON until their publish date has passed and the static blog is generated again. Regenerate before each deployment so `blog/`, RSS, and `sitemap.xml` match the intended public state.
