# Frontdoor Website Phase 7 Checklist

## Branch Status
- [x] Created `frontdoor-phase-7`
- [x] Confirmed working tree was clean before Phase 7 work
- [x] Confirmed `web_app/` is not tracked by the frontdoor repo
- [x] Confirmed Phase 7 does not touch `web_app/`

## Analytics Readiness
- [ ] Added `analytics.js`
- [ ] Added privacy-safe analytics placeholder
- [ ] Did not activate Google Analytics without a real Measurement ID
- [ ] Added contact-click tracking hooks
- [ ] Added outbound-link tracking hooks
- [ ] Added page-load tracking readiness

## Privacy and Trust
- [ ] Added `privacy.html`
- [ ] Added analytics/privacy disclosure language
- [ ] Added privacy page links to site footers
- [ ] Confirmed privacy page does not overpromise legal guarantees

## Contact Conversion Readiness
- [ ] Confirmed email CTA links work
- [ ] Confirmed contact CTAs can be tracked later
- [ ] Confirmed all mailto links use `info@8westit.com`
- [ ] Confirmed no fake contact form was added

## Sitemap and Documentation
- [ ] Updated `sitemap.xml`
- [ ] Added `https://8westit.com/privacy.html`
- [ ] Updated `README_DEPLOYMENT.md`
- [ ] Confirmed deployment docs still exclude `web_app/`

## QA
- [ ] Tested homepage locally
- [ ] Tested `services.html` locally
- [ ] Tested `service-area.html` locally
- [ ] Tested `privacy.html` locally
- [ ] Tested `404.html` locally
- [ ] Tested mobile navigation
- [ ] Confirmed no broken images
- [ ] Confirmed `git ls-files web_app` returns nothing

## Phase Status
- [ ] Phase 7 complete