# Corporate branding refresh - 7 September 2026

## Artwork and placement

Two original PNG masters, generated with the built-in image generation tool:
`assets/brand/corporate/8westit-horizontal-20260907.png` (1942 x 809) and
`assets/brand/corporate/8westit-square-20260907.png` (1254 x 1254).
The dated CSS preserves readable aspect ratios in desktop and mobile headers.
The square master is referenced by the site favicon, touch icon and web manifest.
Older assets remain available for existing links and rollback.

## Prompt set and references

Reference: the original 8 West flowing script and Interstate 8 identity, plus the
approved September 2026 Milepost ivory script, blue dimensional edges and gold flourishes.
Horizontal prompt: a single polished corporate logo on navy, with the Interstate 8
shield beside large flowing ivory West calligraphy and the exact gold secondary
wording IT, LLC. Preserve restrained blue circuit traces.
No 365, product name, additional tagline or mockup. Wide 2.4:1 layout with safe margins.
Square prompt: recompose the horizontal into a cohesive square, shield in the upper
half, large West across the lower middle and company suffix beneath, preserving
palette, lettering and identifying motif. Fill 88% of the square with safe margins.

## Validation and release method

35 IT contract tests and its 20-page validator pass. Ventures local references and
portfolio checks pass. Playwright desktop 1440 x 950 and phone 390 x 844 cover
page identity, loaded logo, no overflow, navigation and portfolio filters; the IT
365 route and blog retain the corporate header. Browser plugin was not available;
bundled Playwright was used. Evidence is retained outside the repository.

Production is verified on milepost-ec2 (ip-172-31-31-195), under
`/srv/8west/www/8westit.com/current/public`. Apply only the reviewed branding patch
and three dated assets to a copy of the existing release, verify SHA-256, and
atomically change only this site's current symlink. Do not restart services.
The previous release remains the rollback target.

## Completed production release

- Source merge: `2df3b92a491d09ae4d131a5c5803e315be182012`.
- Active release: `/srv/8west/www/8westit.com/releases/corporate-branding-20260907T071746Z`.
- Rollback: `/srv/8west/www/8westit.com/releases/worldwide-20260907T0443Z`.
- Deployed homepage SHA-256: `b9bd494b63ad012a57f5535cbf36e3beb4bd0622d57815d3dc4ebf306ad44e66`.
- 24 public files applied and hash-verified. Existing private/server-only
  files were compared against the previous release and remained unchanged.
- Apache configuration test passed and Apache remained active. Every running
  container retained its identity, restart count and health state. No service restart.
- Public apex and www homepages serve the new branding. Across both sites, all
  29 changed public responses were checked; PNG, CSS and manifest hashes match.
- Live Playwright checks passed at 1440 x 950 and 390 x 844: nonblank intended
  pages, loaded logos, no overflow or page errors, mobile menu open/close,
  Ventures Live/All filter transitions, IT 365 and blog corporate headers.
  No contact message was submitted.
