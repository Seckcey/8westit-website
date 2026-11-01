# 8 West IT Blog Admin

This blog system keeps 8westit.com static. The admin tool is local-only: it edits source JSON files under `tools/blog-admin/content/posts/` and generates public HTML, JSON, RSS, and sitemap files for upload.

Do not upload `tools/blog-admin/` to the web server. Do not add a public admin login, database, or WordPress install for this workflow.

## Start The Admin Tool

From the website root, run:

```powershell
node tools/blog-admin/server.js
```

Open the local admin page:

```text
http://127.0.0.1:8787
```

The server binds to `127.0.0.1` only. Press `Ctrl+C` in the terminal to stop it.

## Create A Post

1. Click the `+` button in the Posts rail.
2. Enter the `Title`; the `Slug` will fill automatically.
3. Fill in `Excerpt`, `Author`, `Category`, `Tags`, `Meta Title`, and `Meta Description`.
4. Write the article body in the `Content` field using simple Markdown.
5. Use `Preview` to check the local rendering.

The `Title` field becomes the public article headline. Do not repeat the title as the first Markdown heading in `Content` unless that repeated heading should appear in the article body.

## Save A Draft

1. Leave `Status` as `Draft`, or click `Save Draft`.
2. Confirm the save state changes to `Saved`.

Drafts stay local in `tools/blog-admin/content/posts/`. Drafts are excluded from `blog/index.html`, `blog/posts.json`, `blog/rss.xml`, generated post pages, and `sitemap.xml`.

## Schedule A Post

1. Set `Status` to `Scheduled`.
2. Set `Publish Date` to the intended local date and time.
3. Click `Schedule`.
4. Click `Generate Static Site` before deployment.

Future scheduled posts stay private until the scheduled time has passed and the static site is generated again. The web server will not publish scheduled posts by itself because this is a static site.

## Publish Now

1. Open the post.
2. Click `Publish Now`.
3. The tool sets `Status` to `Published` and updates `Publish Date` to the current time.
4. Click `Generate Static Site`.

Published posts appear publicly only after the generated files are deployed.

## Regenerate Public Blog Files

Click `Generate Static Site` in the admin header after any draft, schedule, publish, or edit action. This writes the public blog output and updates `sitemap.xml`.

The generator writes:

```text
blog/index.html
blog/blog.js
blog/posts.json
blog/rss.xml
blog/posts/<published-slug>/index.html
sitemap.xml
```

The generator also maintains this local tracking file:

```text
blog/.generated-posts.json
```

That hidden tracking file is not needed on the web server.

## Upload After Blog Changes

Upload these generated public files after regenerating:

```text
blog/index.html
blog/blog.js
blog/posts.json
blog/rss.xml
blog/posts/
sitemap.xml
```

Also upload any changed shared public assets that the post uses, such as files under `assets/`, `images/`, `css/`, `js/`, or changed root files like `styles.css`.

## Keep Local Only

Never upload these paths to the public web server:

```text
web_app/
tools/blog-admin/
tools/blog-admin/content/posts/
blog/.generated-posts.json
.git/
.vscode/
```

Draft-only and scheduled source JSON files should remain local unless they are being backed up to a private storage location such as OneDrive. Do not place source drafts in the public docroot.

## Blog Publishing Checklist

1. Start the local admin tool with `node tools/blog-admin/server.js`.
2. Create, draft, schedule, or publish the post.
3. Click `Generate Static Site`.
4. Confirm future scheduled posts are not listed in `blog/posts.json` or `sitemap.xml`.
5. Upload only the public files listed in `DEPLOYMENT_MANIFEST.md`.
6. Do not upload `tools/blog-admin/`, `web_app/`, draft JSON files, or source-only documents.

## Source Content Backup

Back up this folder privately:

```text
tools/blog-admin/content/posts/
```

Each post is stored as one JSON file. Use the admin UI for normal editing instead of editing JSON by hand.

## The generator also owns sitemap.xml

`Generate Static Site` rewrites `sitemap.xml` from scratch, using the static page
list in `tools/blog-admin/lib/blog-core.js` (`renderSitemap`, the `staticUrls`
array) plus every public post.

**A new static page must be added to that array**, or it will silently disappear
from the sitemap the next time anybody publishes a blog post. `/pricing.html` is in
there; `/platform.html` was removed when that page was retired.

The header and footer on every blog page are not written here. `tools/build-automation.py`
owns them (its `FRAME` table and `site_header()` / `site_footer()`) and writes
`tools/site-frame/header.html` and `footer.html`, which `renderSiteHeader` /
`renderSiteFooter` in `tools/blog-admin/lib/blog-core.js` copy into every blog page.
To change the site nav, change the generator, run `python tools/build-automation.py`,
then `Generate Static Site`. `python tools/build-automation.py --check` fails with
"blog chrome is stale: run the blog tool" until the blog carries the current chrome.
The same holds for `tools/site-frame/head.html` (the Inter preload and `/site.css`, which must
stay the last stylesheet on every blog page).

After a run made only to refresh the chrome, keep the commit to the chrome: the tool also
rewrites `sitemap.xml` (it reformats the hand-compacted entries and bumps `lastmod`) and the
timestamp in `blog/.generated-posts.json`. If no post changed, restore both with
`git checkout -- sitemap.xml blog/.generated-posts.json` before committing.
