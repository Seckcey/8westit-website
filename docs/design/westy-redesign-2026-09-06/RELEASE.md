# Westy website release — September 6, 2026

Historical record: the worldwide copy/graphics update superseded this public
visual release on September 7. See [the current release record](../../WORLDWIDE_RELEASE_2026-09-07.md).
The corrected inquiry worker from this release remains unchanged.

The homepage, canonical 365 landing page and pricing page are deployed on
`8westit.com`. `/365` still redirects to `/8-west-it-365/` and preserves query
parameters. Westy leads the two main heroes and appears across service stories,
interactive examples, the app guide, proof and conversion sections.

## Source and production

- Website repository: `Seckcey/8westit-website`.
- Visual release: [PR 15](https://github.com/Seckcey/8westit-website/pull/15), merged as `f535ee92fa800295a5d305730f029363ff27cae4`.
- Worker correction: [PR 16](https://github.com/Seckcey/8westit-website/pull/16), merged as `301ee98569a3996b8e3fdc0ceb26798a81718bbb`.
- Host: `milepost-ec2`, verified hostname `ip-172-31-31-195`.
- Active release: `/srv/8west/www/8westit.com/releases/westy-redesign-20260906-2`.
- Public root: `/srv/8west/www/8westit.com/current/public`.
- Active runtime revision: `301ee98569a3996b8e3fdc0ceb26798a81718bbb`; subsequent documentation-only commits do not change deployed bytes.
- Original visual rollback: `restore-corporate-home-20260829T075041Z`. Preserve the new shared queue and stop the inquiry timer if returning to that release. The intermediate `westy-redesign-20260906` had the worker collision and is not a suitable worker rollback target.

The final release was seeded from the active release and overlaid with 15
reviewed public files, two private PHP files and two systemd unit files. All
archive hashes were checked before activation. No suite application code,
database, account configuration or credential was changed. Server-only
`metrics_history.php` remains byte-identical, SHA-256
`48c29bbd9c50efe2dacc2088a2999b5cd273ac82e6880a71f96e83c2119e052d`.

## Verified

- All 35 Python tests pass. These include 35 PHP intake/delivery assertions and
  an additional regression test that runs the real worker with a mock mailer
  defining a conflicting global configuration variable.
- JavaScript/PHP syntax and all 20 public-page metadata/link checks pass.
- GitHub checks passed for both implementation PRs.
- Local HTTP checks cover token/no-store behavior, origin rejection, missing
  origin, unsupported body type, invalid JSON, oversized body and unsupported method.
- Local browser forms accepted a walkthrough and recovered from an injected
  service outage without losing the consultation message. No local test emails
  leave the isolated local queue.
- Desktop/phone browser evidence and fidelity adjustments are recorded in
  `DESIGN-SPEC.md`. The live 365 example was also completed through its visible
  controls, with no relevant console errors.
- Plain public URLs for home, `/365`, canonical 365, pricing, services, service
  area, blog, privacy, Trail, sign-in and inquiry token endpoint returned 200.
- Nine plain public CSS/JS/image URLs match source hashes exactly. Cloudflare
  rewrites email links in HTML, so HTML byte hashes intentionally differ; the
  new content and rendered browser behavior were verified separately.
- `/ops/inquiries.php`, `/private/inquiries.php`, `/docs/design/` and the PHP
  test path return 404. The public token response is JSON with no-store headers;
  a cross-origin POST was rejected with 403 without creating an inquiry.
- Apache and the inquiry timer are active. The corrected worker returns success
  and an empty-queue result with zero failures. The initial variable collision
  was corrected before any inquiry was present in the production queue.
- The existing protected Microsoft mail transport authenticated successfully.
  No secret values were printed, copied to the website or retained in artifacts.

The Windows Python HTTP client received Cloudflare 403 responses. Public
checks were completed through the in-app browser and normal server-side curl
requests; no Cloudflare rule or access setting was changed.

## Measurement and remaining acceptance limits

Analytics remains opt-in and sends only fixed categories. `signup_link_clicked`
replaces the misleading `signup_started` navigation event; `sales_email_clicked`
replaces the mailto-based `walkthrough_requested`. `inquiry_submitted` fires
only after durable acceptance, and `westy_example_completed` records the selected
illustration. Form contents and contact identities never enter analytics.
Existing historical events are unchanged; downstream reporting should use the
new names for activity after this release. Signup clicks are not purchases.

Production inbox placement has not been verified. Permission was requested for
two clearly labeled test requests to the existing info and sales inboxes, but
no answer had arrived at closeout, so those messages were not sent. The forms
and delivery service are deployed; this optional live-mail check remains open.
Transport authentication and a healthy empty worker do not establish inbox delivery.

No account was created and no purchase was made. Existing plan destinations
and $39/$49/$79/$119 prices were checked, without changing billing behavior.
Actual conversion lift and field Core Web Vitals require visitor data after
launch. Reduced-motion styles were reviewed and the visible pause control was
tested; OS-level reduced-motion emulation and every browser/device combination
are not claimed as tested.
