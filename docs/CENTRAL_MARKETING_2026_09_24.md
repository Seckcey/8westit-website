# Central preview marketing

The approved Central marketing page is generated at `/central/`. The homepage adds Central navigation and a feature directly below its managed IT hero; the existing managed services, 365 journey and contact forms retain their behavior. Shared footers link to Central.

The page uses the approved Central by 8 West IT artwork, coastal website background, navy/gold/white palette and Inter typography. Source and regeneration live in `tools/build-automation.py` and `tools/automation/central-*.html`; `central.css` scopes the new layouts. The supplied square logos are preserved in `assets/brand/central`, and the transparent horizontal exports reuse the previously accepted Central application derivatives. Original square SHA-256: `11f59f62d042ab2b60e8a6efff8997a624441147220f84e06eaba94692402db2`.

## Public claim boundary

Current Central README/release evidence at source `91d42687c830679994f0e6d60b7b87af3e59f123` supports private linked-device views, private activity history/exports and private test billing. Public signup, live commercial pricing, AI assistance, enrollment, verified protection and repairs are not advertised as available. Planned flows are labeled; the page includes no checkout, inquiry form, technician escalation or fake protection status. Product purchase/data terms remain a future product-launch gate.

## Discovery and analytics

Canonical URL is `https://8westit.com/central/`; the directory route also accepts `/central` through Apache's directory redirect. Both sitemap output and blog sitemap generator include Central. Social previews use the supplied square logo. Structured data identifies a WebPage with no Offer. Analytics retains explicit consent and sends only fixed product/source values in `central_explored`, `central_coverage_viewed` and `central_signin_clicked`.

## Verification and visual comparison

The 39 website contract/inquiry tests and 21-page metadata/internal-link check pass, as does deterministic page regeneration. Browser acceptance covers desktop, phone and tablet layout, image loading, Central FAQ/navigation, homepage service selection and the existing 365 workflow. No inquiry or transaction is submitted.

Visual ledger: approved hero hierarchy, navy/gold/white palette, three benefit columns, planned-workflow sequence, availability comparison, FAQ and homepage brand panel are retained. The accepted plan explicitly reuses the existing coastal artwork/site typography scale and original logo exports in place of the concept generator's approximations. Phone layout stacks text/CTA before branding. Header sign-in contrast was corrected during browser review. Copy follows the approved plan's narrower consent language, not the mockup's absolute safety wording.

Deployment must copy the active website release before overlaying only changed manifest-listed public files; this preserves server-only files and the existing inquiry worker. Record active/rollback paths, exact file hashes and production browser acceptance after activation.

## Production acceptance

Published from [PR 26](https://github.com/Seckcey/8westit-website/pull/26), source `e32a36abbe186cb8ecd83c525c13af402f86ef56`. PR checks and exact-main workflow [35955790372](https://github.com/Seckcey/8westit-website/actions/runs/35955790372) passed.

- Verified AWS account `406260045660`, instance `i-0aca036629e5f6ea5`, region `us-west-1`, host `ip-172-31-31-195` via `milepost-ec2`.
- Active release `/srv/8west/www/8westit.com/releases/central-20260924-e32a36a`; rollback `/srv/8west/www/8westit.com/releases/automation-20260919T014600Z-6a4fc20`.
- Only 11 public files were overlaid onto a copy of the active release. Existing server-only `metrics_history.php` remained byte-identical. No service restart or inquiry-worker change was required.
- Release archive SHA-256 `1f0f3ac459c8b6d654583c6097e450fc5f1bc1f661986ab51f60e8e0fff58554`. The release directory retains `central-source-revision` and `central-files.sha256`.
- `/central` returns 301 to `/central/`; the public Central HTML, CSS, JavaScript, sitemap and supplied branding match the merged artifact bytes. Homepage and 365 HTML retain Cloudflare's existing email-obfuscation transformation; their origin hashes match, and their production content/behavior were checked independently.
- All nine production route/viewport checks passed: homepage, Central and 365 at 390, 768 and 1440 pixels. Images loaded, no sideways overflow or application page errors occurred, mobile navigation and FAQ worked, and existing homepage service tabs/365 scenario progression remained functional. No real form submission, purchase or provider action was performed.
- A signed-in browser also opened the public Central page and confirmed its current preview copy. Browser-profile extension messages were distinct from the clean automated Chromium run, which had no application page errors.

This completes the marketing release. It does not change Central's private-preview product status or open paid enrollment.
