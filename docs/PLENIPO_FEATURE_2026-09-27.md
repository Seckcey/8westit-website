# Plenipo website feature — 2026-09-27

## Scope and source

Homepage feature, `/plenipo/`, `plenipo.css`, two unchanged approved PNG masters, automation generator/templates, deployment manifest and both sitemap sources.

Copy was checked against the public https://plenipo.8westit.com/ on September 27,
2026 and the Plenipo coordinator's published v1.6.0 handoff. The public product
site describes Windows 11 x64, organizing AI workers into teams/projects,
configurable permissions and approval requests, revocation, and a local activity
record. The website overview describes these capabilities without claiming
verified security isolation or that every action always needs approval. Cloud
requests use chosen providers; their accounts, subscriptions and usage limits
are separate. Current product documentation remains the source for setup details.

The CTA goes to the canonical product site for current downloads and terms.
There is no pinned installer, release number, price, enforced edition claim,
provider partnership claim or new signup/payment flow on these portfolio pages.

## Artwork

Original PNGs from `C:/it/plenipo/assets/logos/` are copied without pixel changes.
Use the matching light/dark variant, retain alpha and aspect ratio, and preserve
the approved transparent padding. The existing generators append content hashes
to image and stylesheet URLs. No new generated branding or font is introduced.

## Build and release

Run the repository generator and its `--check` mode, existing validation suite,
and desktop/mobile browser checks. Generated HTML must agree with its source.
Publish only the reviewed public files from `DEPLOYMENT_MANIFEST.md` to a new
release seeded from this site's current release on `milepost-ec2`. Preserve
server-only files and the previous release. Verify source hashes, atomically
switch only this site's `current` symlink, and verify plain public URLs.
Coordinate the two website releases serially; no Apache restart or application
backend, inquiry configuration, database or provider change is needed.

## Production release

Released on September 27, 2026 from merged `main` commit
`9d9a39d7eff17a9a3e311c0a29c053bcbb067d29` ([PR #29](https://github.com/Seckcey/8westit-website/pull/29));
the exact-main Analytics Contract run `36334674099` passed. The active release on
`milepost-ec2` is `plenipo-20260927T165146Z-9d9a39d`. Its previous release,
`central-family-20260924-87153cb`, remains available for rollback.

The six changed public files matched the merged source SHA-256 before and after
activation. The homepage hash is
`6112edfdf50ed3deea1b8d549234fe053931dfb081f9bb6ad5d58fd6afa53a82`;
the `/plenipo/` page hash is
`90ed66ffaca3ae621f35efaef11fa9c04727cede9316049d80c6a0fcabba3114`.
The origin HTTPS page matched the staged source byte for byte. The plain apex
homepage, detail page, stylesheet and sitemap, plus the `www` detail page,
returned HTTP 200. Live Chromium checks at 1440 and 390 pixels passed feature
navigation, workflow anchor, mobile menu, images, metadata and Windows 11
structured data without page errors, console errors or horizontal overflow.
The 153 retained public files were byte-identical to the previous release;
Apache configuration passed syntax validation. No rollback was needed.

An initial unactivated stage named `plenipo-20260927-9d9a39d` failed before
the live symlink changed because its generated checksum list used Windows line
endings. The worker corrected the list, built a fresh timestamped release and
verified every changed file before activating it. The failed stage is not a
rollback target. Source and hash receipts are stored outside the public
document root in the active release.

## Validation

- Existing Python suite: 39 tests passed, including analytics and PHP inquiries.
- Automation generator and asset-stamp check passed; HTML surface validation
  passed for 22 pages. JavaScript syntax and all three inquiry PHP lint checks passed.
- Chromium on isolated Coastline previews at 1440 and 390 pixels: homepage feature
  opens `/plenipo/`; the workflow anchor and mobile menu respond; page title,
  canonical and Windows 11 structured data agree. No broken images, horizontal
  overflow, page errors or console errors. Analytics was declined through its
  existing consent control during screenshot review.
- Existing Central, IT 365, pricing and demo-data outputs are unchanged.
