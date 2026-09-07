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
