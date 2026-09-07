# Worldwide website update — September 7, 2026

The homepage and 8 West IT 365 landing page are live with worldwide positioning
and connected-world graphics. The homepage serves businesses looking for managed
IT support; 365 serves MSPs and IT support businesses worldwide. The linked
Services and Service Area pages now agree with that coverage.

- Source: [PR 18](https://github.com/Seckcey/8westit-website/pull/18), merged as
  `46eb44a26205e6b2d67948f91d027816bd0ccf8d`.
- Host: `milepost-ec2`, verified hostname `ip-172-31-31-195`.
- Active release: `/srv/8west/www/8westit.com/releases/worldwide-20260907T0443Z`.
- Previous release and rollback: `westy-redesign-20260906-2`.
- Public document root: `/srv/8west/www/8westit.com/current/public`.

## What changed

The homepage now says “Managed IT, Microsoft 365 and security support for
businesses worldwide.” Its service descriptions, consultation copy, search/social
metadata and structured service-area data agree. The linked service pages explain
remote support and planning around team locations and time zones. Hands-on work
is scoped by location; no new universal onsite or round-the-clock promise is made.

The 365 hero explicitly welcomes MSPs and IT teams worldwide. The page includes
an international-use FAQ, matching FAQ structured data, USD beside the starting
price, and walkthrough copy asking about the team's time zone. Prices, signup
destinations, product capability disclosures, consent and inquiry handling are
unchanged.

Both hero sections retain the established Westy poses and layout, with a new
1792 x 1024 connected-world background (176,048 bytes). The homepage consultation
section uses a light treatment of the same image. Separate 1200 x 630 worldwide
sharing cards identify the corporate and product audiences. All three new assets
have content hashes in their names; JPG references are also cache-stamped.
Original image-generation outputs remain in the local generated-images folder;
web-ready versions are in the repository's public asset folders.

## Verification

- All 35 existing tests and the 20-page metadata/internal-link validator pass.
- GitHub CI passed on the implementation PR; asset stamps and diff checks pass.
- In-app browser QA at 1280 x 720 and 390 x 844 covered both main pages, loaded
  images, readable copy, absence of horizontal overflow, and no relevant console
  warnings/errors or page overlays. Screenshots were inspected in the task.
- Mobile navigation opened and closed when following the consultation link;
  the form reached its ready state. A missing space in the mobile contact heading
  was corrected during QA.
- The worldwide FAQ expanded to show the correct answer. Westy's draft-review
  example completed through its visible controls; the pause control toggled.
- The eight-file public archive was hash-verified before activation. A copy of
  the prior release preserved the private worker, server-only metrics file,
  inquiry entry point, analytics, pricing, JavaScript and Apache configuration.
- Public HTML has the updated titles/copy and new asset references. The new
  hero, both social cards and `westy.css` match the deployed source byte for byte
  through ordinary public URLs. No cache-buster was used to establish freshness.
- `/365` returns 301 to the canonical product page and preserves query parameters.
  Home, canonical 365, services, service area, pricing, privacy, blog and Trail
  returned 200. The inquiry GET endpoint is ready with `Cache-Control: no-store`.
- Apache and the existing inquiry timer remain active.

No production form message or purchase was submitted. The earlier live-inbox
placement check remains outside this copy/graphics release; backend delivery was
not modified. Browser checks do not establish performance across all countries
or all browser/device combinations.

## Rollback

Point `current` back to
`/srv/8west/www/8westit.com/releases/westy-redesign-20260906-2` using the existing
deployment procedure. That release includes the corrected inquiry worker;
preserve the shared inquiry configuration and queue.
