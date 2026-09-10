# Transparent horizontal branding — September 9, 2026

The active horizontal branding uses Frankie's supplied `8westit-horizontal-transparent-20260909.png`.
The source PNG is copied unchanged, with real alpha transparency and dimensions
1726 x 594. Display rules preserve the complete artwork without cropping.

Source SHA-256: `a53752671b6fdc52bf9476545aba7bd6d8459712d317ae3b74e39e3bab1b68f7`.

Square app icons, avatars, historical assets and product workflows are unchanged.
Dated asset URLs avoid reuse of the earlier opaque image from browser/CDN caches.
This is a presentation-only release with no database or dependency changes.

## Production acceptance — September 10, 2026 UTC

Frankie requested the supplied transparent horizontal logos across the suite and confirmed implementation with `begin`. The existing safe-release authorization covered deployment to Milepost EC2.

- Live source: `a231734c88b83866e9cf3683ddc17d939a1d86ee`; [implementation PR](https://github.com/Seckcey/8westit-website/pull/22).
- Exact release validation: [successful CI](https://github.com/Seckcey/8westit-website/actions/runs/34430779469).
- Retained rollback: `/srv/8west/www/8westit.com/releases/corporate-branding-20260907T071746Z`.

The site-only release copied the previous physical release and replaced 22 allowlisted public files. All replacement hashes and all untouched file bytes were verified before the atomic symlink switch. The 35 local tests, Westalytics surface validation and local desktop/phone checks passed. No Apache restart was needed.

The public logo returned HTTP 200 and its SHA-256 matched the supplied source PNG above. The rendered logo retained its full artwork with no page-width overflow in the checked desktop and 390px layouts. This verification covers branding and the existing signed-in navigation; it does not certify unrelated product workflows.
