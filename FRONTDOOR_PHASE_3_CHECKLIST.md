# Frontdoor Website Phase 3 Checklist

## Branch Status
- [x] Working on `frontdoor-phase-3`
- [x] Confirmed working tree was clean before Phase 3 work
- [x] Confirmed `web_app/` is not tracked by the frontdoor repo
- [x] Confirmed Phase 3 work does not touch `web_app/`

## SEO and Crawling
- [x] Updated `robots.txt`
- [x] Updated `sitemap.xml`
- [x] Confirmed canonical domain is `https://8westit.com/`
- [x] Confirmed sitemap points only to public frontdoor website URLs

## Browser and Install Metadata
- [x] Updated `site.webmanifest`
- [x] Confirmed theme color matches 8 West IT brand
- [x] Confirmed manifest uses existing frontdoor assets only

## Error Handling
- [x] Updated `404.html`
- [x] Added branded not-found page
- [x] Added clear links back to the homepage and contact section

## Server Readiness
- [x] Updated `.htaccess`
- [x] Added HTTPS redirect
- [x] Added basic security headers
- [x] Added browser caching rules
- [x] Added compression rules where supported
- [x] Disabled directory browsing

## Deployment Documentation
- [x] Updated `README_DEPLOYMENT.md`
- [x] Documented frontdoor deployment process
- [x] Documented `web_app/` exclusion rule
- [x] Added rollback notes

## QA
  - [x] Test homepage locally with Live Server
- [x] Test 404 page locally by opening `404.html`
- [x] Confirm nav still works on homepage
- [x] Confirm mobile layout still works
- [x] Confirm no files inside `web_app/` changed
- [x] Commit Phase 3
- [ ] Push Phase 3 branch if remote exists

## Phase Status
- [x] Phase 3 complete