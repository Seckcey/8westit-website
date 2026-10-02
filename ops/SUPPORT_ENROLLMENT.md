# Business and MSP signup

The homepage START HERE opens `/start-here/` with two paths:

- Business IT support: `https://id.8westit.com/customer-signup.php`. Email verification automatically creates one client under the existing `8west` provider and connects the customer portal. `/business-signup/` explains the steps and links to this flow.
- Run an MSP: the existing `https://id.8westit.com/signup.php` flow creates the MSP's own IT 365 workspace and presents its subscription terms.

Existing customers sign in at `https://safeharbor.8westit.com/portal/`. A business account does not purchase services, establish an agreement or enable endpoint management. Central and Plenipo retain their existing destinations.

The website stores no signup request and sends no signup notification. ID owns consent, email proof, rate limits, password and account. Normal business signup has no staff review, per-customer allowlist edit or manual invitation step.

## Release and rollback

Verify ID, Milepost and Safeharbor dependencies before advertising signup. ID needs the additive signup schema, local worker and working verification mail. Milepost admits only immutable new-signup provenance to its existing directory/identity outboxes. Safeharbor confirms the exact active portal binding. Preserve historical holds and report settings.

Follow `DEPLOYMENT_MANIFEST.md`. New static assets are `signup.css`, `/start-here/index.html` and `/business-signup/index.html`; generator sources live in `tools/automation/`. No new website PHP endpoint, private inbox, timer or mail configuration is needed. Publish an exact reviewed Git archive so obsolete draft files cannot persist in a reused directory.

Rollback restores the prior static release and coordinates disabling new ID signup. Preserve verified signups, clients, identity accounts and receipts. Restoring website files never revokes existing customer access.

## Acceptance

Run `python -B -m unittest discover -s tests`, `node scripts/validate-westalytics-surface.mjs` and generator currency checks. Check desktop/phone navigation, keyboard access, homepage → choice → business signup, customer sign-in and the separate MSP destination. Application acceptance must prove email verification → exactly one `8west` client → password → the correct customer portal. Account rows and mail transport acceptance alone do not prove completion.

Container tests/previews run in isolated Coastline task copies. Live acceptance uses approved owned identities and traceable records; report submission and inbox delivery separately.
