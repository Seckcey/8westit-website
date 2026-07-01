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
