# Frontdoor Website Phase 4 Checklist

## Branch Status
- [x] Created `frontdoor-phase-4`
- [x] Confirmed working tree was clean before rollout work
- [x] Confirmed `web_app/` is not tracked by the frontdoor repo
- [x] Confirmed rollout does not touch `web_app/`

## Deployment Package
- [x] Created deployment ZIP with approved frontdoor files only
- [x] Confirmed ZIP does not include `web_app/`
- [x] Confirmed ZIP does not include `.git/`
- [x] Confirmed ZIP does not include `.vscode/`
- [x] Confirmed ZIP does not include markdown project files
- [x] Confirmed ZIP includes `.htaccess`

## Approved Production Files
- [x] `.htaccess`
- [x] `404.html`
- [x] `assets/`
- [x] `index.html`
- [x] `robots.txt`
- [x] `script.js`
- [x] `site.webmanifest`
- [x] `sitemap.xml`
- [x] `styles.css`

## HostGator Backup
- [x] Logged into HostGator/cPanel
- [x] Opened correct `8westit.com` webroot
- [x] Backed up existing frontdoor production files
- [x] Did not delete or overwrite `web_app/`

## Upload
- [x] Uploaded approved frontdoor files only
- [x] Overwrote existing frontdoor files
- [x] Did not upload `.git/`
- [x] Did not upload `.vscode/`
- [x] Did not upload `web_app/`
- [x] Did not upload phase checklist markdown files

## Production QA
- [x] Tested `https://8westit.com/`
- [x] Tested homepage navigation anchors
- [x] Tested mobile layout
- [x] Tested `https://8westit.com/404.html`
- [x] Tested `https://8westit.com/robots.txt`
- [x] Tested `https://8westit.com/sitemap.xml`
- [x] Tested `https://8westit.com/site.webmanifest`
- [x] Confirmed HTTPS works
- [x] Confirmed non-www domain works
- [x] Confirmed no obvious broken images
- [x] Confirmed no `web_app/` production changes were made

## Rollback
- [x] Production backup exists
- [x] Rollback path is understood

## Phase Status
- [x] Phase 4 complete