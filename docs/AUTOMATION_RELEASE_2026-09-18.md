# IT automation website production release

Released September 18, 2026 Pacific / September 19 UTC.

- Implementation PR: https://github.com/Seckcey/8westit-website/pull/24
- Merged implementation: `6a4fc20cfbe9f67b04e90261221c586f8fa4c65f`.
- Host: `milepost-ec2`, verified hostname `ip-172-31-31-195`.
- Active release:
  `/srv/8west/www/8westit.com/releases/automation-20260919T014600Z-6a4fc20`.
- Public root: `/srv/8west/www/8westit.com/current/public`.
- Rollback release:
  `/srv/8west/www/8westit.com/releases/transparent-horizontal-20260910T025432Z`.

## Acceptance

The new release was copied from the active release, overlaid with exactly 146
manifest-listed files, verified against package SHA-256 values, and activated
with an atomic symlink replacement. Apache configuration validation passed.
No service or container was restarted.

Repeated post-release checks confirmed all 146 packaged files match on origin,
one unlisted server file survives unchanged, both private inquiry implementation
files retain their bytes and permissions, and the shared inquiry configuration
remains in place. The inquiry timer is active and the most recent worker result
is successful. The shared queue was never modified by this work.

Both neighboring website symlinks and all 13 running containers retain their
identities, start times, restart counts, status, and health. Ventures remains on
its independently accepted portfolio release.

Live browser validation passed on the public domain:

- Homepage and IT 365 at 1440, 1015, 768, 390, and 320 pixels.
- Four scenario branches, approval invalidation, failed recovery/handoff,
  back/reset, six app tabs, calculator edge cases, keyboard menus and FAQ.
- Both forms use intercepted token/POST requests during QA. Validation,
  retained-message failure, stable retry identity, and accepted state passed.
- Disabled and blocked scripts preserve navigation, explanatory content,
  static first-step content, and safe inquiry fallback.
- Supporting-page audit: 39 passing checks across services, coverage, pricing,
  sign-in, privacy, 404, Trail, blog index, and all ten published articles.
- No browser page errors, missing visible images, or horizontal overflow were
  found. No production inquiry was submitted or message delivered as a test.

The available/pilot/unproven distinctions are website descriptions. This release
did not activate MSP repairs or establish new real-incident recovery evidence.

## Rollback

Verify the host and current target above. Create a temporary symlink inside
`/srv/8west/www/8westit.com/` pointing to the recorded rollback release, then
atomically replace `current` with it. Preserve `shared/inquiries/` and its queue.
The rollback release already contains the private worker; no timer change or
web-server restart is needed. Recheck the homepage, product route, inquiry GET,
and worker result after rollback.

## Public comparison and cleanup

The final public comparison passed all 144 readable static files: 124 exact byte
matches and 20 HTML matches after narrowly accounting for the recognized
Cloudflare injection and its appended newline. The first comparison flagged
that newline; inspection confirmed no website-content difference. Redirect
comparison also treats equivalent path percent encodings as identical while
preserving path-segment boundaries and exact query strings.

All 144 `www` static requests redirect to their canonical apex destinations.
The inquiry endpoint returns HTTP 200 to GET; its token body was not read or
recorded. Legacy `/365` preserves UTM parameters through apex and `www` redirects.
`.htaccess` was checked through the exact origin manifest instead of requesting
its protected contents publicly. The PHP endpoint was checked by status instead
of comparing or exposing source.

The isolated Coastline preview process and its Windows SSH tunnel were stopped
after acceptance. No desktop container runtime was started. Release docs are a
source-only follow-up; the active website remains the implementation commit above.

## Evidence

Task artifacts live under
`C:\Users\FrankGonzalez\.codex\visualizations\2026\09\18\01a0b6ea-0a77-7090-bb06-1036dec2bb13\it-automation`.
They include `it-public-sha256.json`, the bounded release helper, primary preview
and live browser reports, native design captures, supporting-page reports, and
the read-only public comparator. Remote staging evidence is retained outside the
public root at `/tmp/it-automation-release-20260919/`.

Claims evidence and design decisions are recorded in
`AUTOMATION_CLAIMS_2026-09-18.md` and `AUTOMATION_WEBSITE_2026-09-18.md`.
