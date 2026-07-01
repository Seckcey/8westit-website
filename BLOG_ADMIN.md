# 8 West IT Blog Admin

This blog system keeps the public 8westit.com site static for HostGator. The local admin tool writes source posts under `tools/blog-admin/content/posts` and generates deployable HTML, JSON, RSS, and sitemap files under `blog/` plus `sitemap.xml`.

## Start the Local Admin

From the website root:

```powershell
node tools/blog-admin/server.js
```

Open:

```text
http://127.0.0.1:8787
```

The admin server binds to localhost only. Do not upload `tools/blog-admin` to HostGator unless you intentionally want the source/admin files on the server.

## Post Workflow

1. Select an existing post or click the `+` button.
2. Write the title, excerpt, metadata, tags, and Markdown content.
3. Use `Save Draft` for unpublished work.
4. Use `Schedule` with a future publish date.
5. Use `Publish Now` to make a post eligible for the public static site immediately.
6. Click `Preview` to render the article locally.
7. Click `Generate Static Site` to write deployable files.

The `Title` field becomes the public article headline. Do not repeat the title as the first Markdown heading in the `Content` field unless you intentionally want that heading inside the article body.

After any draft, publish, or schedule change, click `Generate Static Site` before uploading the site files. Saving a post updates the source JSON only; generating writes the public `blog/` files.

## Scheduling Behavior

HostGator static hosting cannot safely publish future posts by itself without exposing future content or adding a backend. Scheduled posts become public when all three are true:

1. The post status is `Scheduled`.
2. The publish date/time has passed.
3. The static site is generated again and deployed.

For automatic scheduling, use a local Windows scheduled task or another deployment job that runs the generator after the scheduled time, then uploads the generated static files.

Future scheduled posts are intentionally excluded from `blog/index.html`, `blog/posts.json`, RSS, `sitemap.xml`, and generated post pages until the publish date has passed and the static site is generated again.

## Generated Public Files

The generator writes:

```text
blog/index.html
blog/blog.js
blog/posts.json
blog/rss.xml
blog/posts/<slug>/index.html
sitemap.xml
```

Only currently public posts are written into `blog/posts.json`, RSS, the blog listing, post pages, and `sitemap.xml`.

## HostGator Deployment

Upload the static website files needed for the public site:

```text
index.html
services.html
service-area.html
privacy.html
404.html
styles.css
script.js
analytics.js
robots.txt
sitemap.xml
site.webmanifest
assets/
blog/
```

Do not upload or modify:

```text
web_app/
```

Keep this local unless you have a specific reason to publish it:

```text
tools/blog-admin/
```

Do not add a public admin login, database, or WordPress install for this workflow. The intended setup is local editing plus static HostGator-friendly output.

## Source Content Backup

Back up this folder regularly:

```text
tools/blog-admin/content/posts/
```

Each post is a JSON file. The owner should use the admin UI for normal editing rather than editing JSON by hand.
