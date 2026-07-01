# Frontdoor Website Phase 7 Checklist

## Branch Status
- [x] Created `frontdoor-phase-7`
- [x] Confirmed working tree was clean before Phase 7 work
- [x] Confirmed `web_app/` is not tracked by the frontdoor repo
- [x] Confirmed Phase 7 does not touch `web_app/`

## Analytics Readiness
- [x] Added `analytics.js`
- [x] Added privacy-safe analytics placeholder
- [x] Did not activate Google Analytics without a real Measurement ID
- [x] Added contact-click tracking hooks
- [x] Added outbound-link tracking hooks
- [x] Added page-load tracking readiness

## Privacy and Trust
- [x] Added `privacy.html`
- [x] Added analytics/privacy disclosure language
- [x] Added privacy page links to site footers
- [x] Confirmed privacy page does not overpromise legal guarantees

## Contact Conversion Readiness
- [x] Confirmed email CTA links work
- [x] Confirmed contact CTAs can be tracked later
- [x] Confirmed all mailto links use `info@8westit.com`
- [x] Confirmed no fake contact form was added
- [x] Standardized header navigation across public pages
- [x] Removed redundant header Contact link and kept Schedule a Consultation CTA

## Sitemap and Documentation
- [x] Updated `sitemap.xml`
- [x] Added `https://8westit.com/privacy.html`
- [x] Updated `README_DEPLOYMENT.md`
- [x] Confirmed deployment docs still exclude `web_app/`

## QA
- [x] Tested homepage locally
- [x] Tested `services.html` locally
- [x] Tested `service-area.html` locally
- [x] Tested `privacy.html` locally
- [x] Tested `404.html` locally
- [x] Tested mobile navigation
- [x] Confirmed no broken images
- [x] Confirmed `git ls-files web_app` returns nothing

## Phase Status
- [x] Phase 7 complete