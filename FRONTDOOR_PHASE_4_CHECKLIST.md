# Frontdoor Website Phase 4 Checklist

## Branch Status
- [x] Created `frontdoor-phase-4`
- [x] Confirmed working tree was clean before rollout work
- [x] Confirmed `web_app/` is not tracked by the frontdoor repo
- [x] Confirmed rollout does not touch `web_app/`

## Deployment Package
- [ ] Created deployment ZIP with approved frontdoor files only
- [ ] Confirmed ZIP does not include `web_app/`
- [ ] Confirmed ZIP does not include `.git/`
- [ ] Confirmed ZIP does not include `.vscode/`
- [ ] Confirmed ZIP does not include markdown project files
- [ ] Confirmed ZIP includes `.htaccess`

## Approved Production Files
- [ ] `.htaccess`
- [ ] `404.html`
- [ ] `assets/`
- [ ] `index.html`
- [ ] `robots.txt`
- [ ] `script.js`
- [ ] `site.webmanifest`
- [ ] `sitemap.xml`
- [ ] `styles.css`

## HostGator Backup
- [ ] Logged into HostGator/cPanel
- [ ] Opened correct `8westit.com` webroot
- [ ] Backed up existing frontdoor production files
- [ ] Did not delete or overwrite `web_app/`

## Upload
- [ ] Uploaded approved frontdoor files only
- [ ] Overwrote existing frontdoor files
- [ ] Did not upload `.git/`
- [ ] Did not upload `.vscode/`
- [ ] Did not upload `web_app/`
- [ ] Did not upload phase checklist markdown files

## Production QA
- [ ] Tested `https://8westit.com/`
- [ ] Tested homepage navigation anchors
- [ ] Tested mobile layout
- [ ] Tested `https://8westit.com/404.html`
- [ ] Tested `https://8westit.com/robots.txt`
- [ ] Tested `https://8westit.com/sitemap.xml`
- [ ] Tested `https://8westit.com/site.webmanifest`
- [ ] Confirmed HTTPS works
- [ ] Confirmed non-www domain works
- [ ] Confirmed no obvious broken images
- [ ] Confirmed no `web_app/` production changes were made

## Rollback
- [ ] Production backup exists
- [ ] Rollback path is understood

## Phase Status
- [ ] Phase 4 complete