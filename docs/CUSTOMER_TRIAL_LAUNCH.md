# Planned v2.0 customer trial website candidate — October 13, 2026

**Status, November 1, 2026:** the owner lifted the publication hold. The trial pages
were already public before that: a check that day found them live and in the sitemap,
with ID offers and Checkout switched on and the live Stripe prices in place. So lifting
the hold released the redesign and page fixes, not the trial itself.

The gates below are not all met. Open on November 2, from reading the code:

- No real card has gone through signup, trial, day-8 charge and cancel.
- Licensed protection is staff-run per customer and per PC, with no customer-visible
  status and no licence release on cancel.
- MSP plans say "Cancel anytime" with no self-serve route, and no live Stripe billing
  portal is configured.
- 8 West sends no trial-ending or failed-payment email, and customers can't update a
  card ahead of time.
- Westy is not tied to trial or payment.

Fixed and deployed November 2: Plan and billing now shows the first charge date, renewal
and how to cancel before payment (8 West ID #207), and cancelling while past due ends the
subscription with no further automatic charge (also #207). Owners are sent to the
protection request forms, and each new request emails staff (Milepost #765).

The rest of this document is the original candidate record. Its statements about the
hold and about what was deployed describe that time.

Original status: website source and preview only; public launch is held. This change does
not deploy the website, change ID, create a subscription, collect payment,
activate protection or restart the archived Central application.

## Planned suite milestone: v2.0

The founder designated the release combining this website copy and matching
family and business onboarding as the active **v2.0** milestone. On October 14,
he confirmed that the personal Claude session has no pending Companion PR:
Milepost #713 shipped in 1.26.22. No additional Companion candidate is required
for this release. Colonel owns integration and release sequencing; v2.0 and its
customer trial remain planned until the customer-launch gates below are met.

The milestone name does not change component, API, schema or offer versions.
Approved prices, seven-day trial terms, account/device boundaries and the exact
ID-owned entry contract below remain unchanged. This website PR contains no
Companion implementation or public "v2.0 live" badge.

## Customer-facing changes

- Free Trial replaces Start Here on the homepage and customer navigation. The
  existing `/start-here/` URL is retained for inbound links, and it opens on the
  plan choice itself: both plans, their prices and the short trial terms in the
  first screen, then the cards, the steps, the questions and a closing band.
- The home hero offers both plans directly ("Choose business", "Choose family"),
  with the prices and the short trial terms beside them. On home, /start-here/
  and the business and family pages, the header's Free Trial jumps to that page's
  own plan choice instead of reloading or leaving the page.
- Home and pricing introduce Small Business Essentials and FamilyCare. Every
  plan choice (hero picks, cards and closing bands) leads to `/business-signup/`
  or `/family-signup/`, then the matching ID-owned offer selection. No website
  account or payment form is introduced.
- Central is removed from public marketing navigation and the sitemap. Its former
  public route redirects to the homepage, with a generated noindex retirement
  notice replacing the old page in copied releases. Historical internal source,
  legal records and backend account compatibility remain intact. FamilyCare is
  a website customer offer, not a claim that the Central application is live.
- Managed services, MSP technician plans, Plenipo and other product routes remain
  separate. The four existing MSP prices and signup plan parameters are unchanged.
- All five customer-page footers explicitly label Customer sign in (the existing
  Safeharbor customer portal) and MSP sign in (8 West ID). Pricing navigation uses
  those same labels and destinations; no authentication behavior changes.

## Approved commercial copy

### October 22 identity and service-area correction

The homepage now identifies 8 West IT as veteran-owned, based in San Diego /
East County and serving North America. Homepage, services and service-area
metadata and ProfessionalService JSON-LD identify San Diego County plus the
United States, Canada and Mexico. The homepage social preview uses the existing
corporate mark instead of the old image containing “Worldwide.” Westy's plain
description explains AI assistance with PC problems; connected actions still
require setup and supported tools, and licensed protection requires installation
and activation. Prices, trial terms and ID offer links are unchanged.

These are source changes under the existing `deploy/PUBLICATION_HOLD`, not proof
of publication or backend readiness. The accepted ID technical lead owns the
live-to-default-branch source reconciliation and release decision. Exact private
tracker wording remains a separate pending owner input; the title here implements
the direct human location request and is not claimed as a recovered tracker title.

Read-only release comparison on October 22 found all 177 public files selected
by `PUBLIC_PATHS` at main `e5bf755` present on the live server: 98 were byte-equal
and 79 differed only in CRLF/LF line endings. No other public content difference
was found, including in the existing trial pages. The retained `REVISION` label
`301ee985` therefore does not identify those public bytes. This comparison does
not cover private inquiry code, runtime configuration or working signup/payment
behavior, and does not release the publication hold.

Validation: generator check, 25-page structure/link validator, location/schema/meta
consistency, and desktop/mobile homepage render at 1440/390 pixels (no horizontal
overflow). Existing privacy and signup tests pass on Windows; the inquiry Unix
permission test requires Linux and passed all 54 PHP checks in an isolated,
network-disabled Coastline container. The same Windows permission assertion also
fails on unchanged `e5bf755`. PR Linux CI is the full-suite gate.

| Plan | Monthly USD terms | Accounts and supported PCs |
|---|---|---|
| Small Business Essentials | $29 per paid employee; minimum 3 ($87/month) | One supported Windows PC per paid employee; no family account cap applied to businesses |
| FamilyCare, 2 PCs | $39 per household; $15 per extra PC | 2 included supported Windows PCs; up to 6 accounts including the owner |
| FamilyCare, 5 PCs | $69 per household; $15 per extra PC | 5 included supported Windows PCs; up to 6 accounts including the owner |

Payment method at signup, seven free days, first billing on day 8 unless canceled,
then monthly renewal. Exact price, first billing and renewal dates, and cancellation
instructions must be shown by the authoritative signup flow before commitment.
The website does not calculate a billing date or create a browser price authority.

Promised services are Westy AI computer care and the agreed licensed Windows
protection. No human helpdesk, Microsoft 365 licenses, Mac/mobile, parental-control
or unlimited AI promise is added. Actual supplier licensing and the existing
selected-device installation authority remain backend delivery gates; signup
does not imply automatic fleet installation.

## ID-owned route contract and availability

The ID lead supplied this finite target contract on October 13 for the same
trial/onboarding implementer. The route is the existing HTTPS
`https://id.8westit.com/customer-signup.php`:

| Selection | Exact query fields |
|---|---|
| Business | `offer=small_business_essentials&offer_version=1&seats=3` |
| Family 2 PCs | `offer=home_family_care_2&offer_version=1&extra_pcs=0` |
| Family 5 PCs | `offer=home_family_care_5&offer_version=1&extra_pcs=0` |

Business `seats` defaults to the minimum; family `extra_pcs` defaults to zero.
Customers choose further quantities in ID. Family quantities are not business
seats or member counts. The website passes no price, currency, trial duration,
coupon, tenant or identity assertion. GET only selects a plan; ID must revalidate
the selection and own subsequent account, payment and access changes.

At the handoff, only the business selection exists in merged ID source
`808ced82a82488529e9880ca37e8827b15bb4709`. The family keys and trial behavior are
**prospective ID-owned instructions**, not implemented/deployed proof. The retained
runtime observation was ID 715 with offers and Checkout disabled. Do not infer
availability from a valid URL, a static screenshot or these contract tests.
Reconcile any backend counterproposal with the same ID author before integration.
The initial backend attempt stopped before a final source report or commit.
Colonel subsequently reported restored Claude access and a resumed run of the
same trial/onboarding assignment. A resumed run is not final source or route
acceptance: matching backend delivery and release verification remain pending.
The original partial work and assignment stay with their existing owner.

## Generation and validation

Edit `tools/automation/{free-trial,business-trial,family-signup,customer-packages,customer-faq,customer-steps,pricing-customer}.html`,
`tools/build-automation.py` (the picks, terms line, identity line, next steps and closing band
are generator helpers, so every page shows the same strings), `signup.css` and the shared
components in `site.css`; regenerate instead of hand-editing the public pages. The new family route is included in the deployment manifest,
sitemap generator and static-page validator. Existing analytics consent/event
contracts are unchanged.

```text
python tools/build-automation.py
python tools/build-automation.py --check
python -m unittest discover -s tests -p 'test_*.py'
node scripts/validate-westalytics-surface.mjs
```

The unit tests pin the signup link contract (the exact ID query fields, counts and order) and the
analytics and consent rules. Copy, terms and unresolved template tokens are not covered by tests:
the generator's `finalize()` stops on any `@@TOKEN@@`, and approved wording is a review item.

Rendered verification serves an isolated copy of the candidate through `httpd:2.4` with the
repository's `.htaccess` (only the force-HTTPS rule removed in that copy) and drives it with
Playwright (Chromium; WebKit and Firefox for the header and analytics prompt). Abort every
request that leaves the copy. With a fresh profile (analytics prompt open), check:

1. The budget rule: at 390x844 and 1440x900 every first-screen pick, Start or "See plans"
   control ends at least 40px above the prompt; at 375x667 both picks (or the first Start)
   and the terms line are above it; no focused control is ever under it.
2. The route: home and `/start-here/` picks → `/business-signup/` and `/family-signup/` →
   the one business and two family ID links (2-PC first); the header's Free Trial jumps to the
   page's own plan choice; pricing's four MSP links stay founding, crew, fleet, harbor.
3. Phone, tablet and desktop screenshots of home, `/start-here/`, both plan pages and pricing,
   the open phone menu, and the no-JavaScript menu.

It does not submit an ID signup or call a provider. Screenshots are review artifacts outside
the repository.

## Publication and handoff gates

1. ID confirms exact implemented offer keys/quantity fields and passing matching
   business/household onboarding tests; static query agreement is insufficient.
2. The app owners complete normal integration and protected release, including
   working trial benefits, licensed protection, payment-method collection,
   real billing/renewal dates, cancellation and matching account/device access.
3. The agreed website integration/release owner reviews the complete candidate,
   required CI, documentation, current deployed source and rollback, then releases
   the website with the functioning launch. Include `family-signup/index.html`.
   Deleting `deploy/PUBLICATION_HOLD` in that pull request is what lets
   `deploy/deploy.sh` ship it.
4. The broader customer-launch tracker stays open until the full journey and
   owner acceptance are complete. Website source/CI is a separate evidence tier.
   The October 14 Companion clarification above removes the earlier pending-PR
   dependency; it does not complete the customer-launch gates.
