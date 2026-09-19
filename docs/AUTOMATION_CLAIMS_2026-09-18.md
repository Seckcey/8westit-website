# Automation marketing claims — 2026-09-18

This note records the source and runtime evidence used for the public automation
demo. It is a claims boundary, not an activation runbook. It contains no customer,
device, ticket, tenant, recipient, credential, or protected configuration data.

## Public claim boundary

- **Available:** device monitoring and diagnostics; support case ownership and
  human takeover; approved-time billing drafts; covered-service completion with
  zero additional charge; reviewed customer documentation; suite identity; and
  tenant-scoped server monitoring with advisory Westy context.
- **Internal pilot:** one exact Windows Spooler repair recipe is enabled inside a
  fixed internal scope. Current approval, restart hours, cooldowns, attempt caps,
  durable device ownership, duplicate prevention, and human takeover are checked
  before work proceeds.
- **Not yet proven:** a genuine eligible incident that runs that repair and then
  demonstrates sustained fresh recovery. Synthetic and activation checks prove
  abstention and guard behavior; they do not prove a live repair.
- **Separate decisions:** a support draft is not a sent email; provider acceptance
  is not inbox delivery; a covered-service receipt creates no invoice; and an
  invoice draft is not posted or sent.

## Evidence by product

### Milepost

- Repository: `D:\projects\8_west_milepost`
- Reviewed source: `origin/main` at `373733f`; repair implementation merged in
  `4672b0ea1a5e33e5d25b4818cfa57ab91f76744f`.
- Verified production application marker during this audit:
  `02596e63919ce4871baeb46c38d704642c0fca49`.
- Primary evidence:
  - `docs/WESTY_REPAIR_SLICE_2026_09_17.md`
  - `docs/WESTY_JOB_RECONCILIATION_2026_09_17.md`
  - `docs/WESTY_MSP_WORKFLOW.md`
  - `portal/lib/repair_execution.php`
  - `portal/lib/automation_dispatch.php`
  - `portal/lib/westy_repair.php`
  - `portal/lib/repair_observation.php`
  - `portal/db/migrations/2026-09-17_repair_execution.sql`
- Runtime boundary: the one-minute Westy worker was installed and returning
  successful, empty-work summaries during the audit. That is worker-health and
  abstention evidence, not repair evidence.

### Safeharbor

- Repository used for review:
  `D:\projects\worktrees\safeharbor-autonomous-service-20260914`
- Covered-service implementation:
  `d011ae0c67cf6c5fb3f418d2e70ad489c4b8c7ca`.
- Reviewed advice-email implementation:
  `3d9f080c4d7b86c90347fcf97926473484866630`; documentation closeout
  `0f2d983c9d2fb1530693e9a1f2633e028e4e5f1d`.
- Primary evidence:
  - `docs/westy-included-service-contract.md`
  - `docs/WESTY_APPROVED_EMAIL_RELEASE_2026_09_17.md`
  - `docs/westy-approved-email.md`
  - `app/lib/westy_workflow.php`
  - `app/lib/westy_billing.php`
  - `app/lib/westy_email.php`
- Claim boundary: Safeharbor can retain a reviewed advice draft and a durable
  one-attempt submission record. The audited internal draft had not been sent, so
  the public demo stops at review and does not claim provider or inbox delivery.

### Coastmark

- Repository: `D:\projects\coastmark_365`
- Verified live web and queue image revision:
  `edaca5e655c1376b48a49c7410577c5649fe7574`.
- Deployment evidence record: branch commit `86f6bf8`; implementation and main
  closeout `edaca5e`.
- Primary evidence:
  - `docs/SAFEHARBOR_INCLUDED_SERVICE.md`
  - `docs/WESTY_INTERNAL_PILOT_RELEASE_2026_09_14.md` at `86f6bf8`
  - `app/Services/SafeharborServiceCompletionService.php`
  - `app/Models/SafeharborServiceCompletion.php`
- Claim boundary: covered routine service can produce an immutable completion
  with zero additional charge and no invoice. Approved additional work can enter
  the existing draft-review path. Posting, sending, payment, and automatic time
  approval remain outside the public demo.

### Logbook

- Repository: `D:\projects\8_west_logbook`
- Verified production image revision:
  `617167a0fdf86da02cc111e93bbe83b33e7768f0`; later repository documentation
  closeout `71fe642` does not change the application image.
- Primary evidence:
  - `README.md`
  - `app/Livewire/SafeharborTickets.php`
  - `app/Knowledge/SolvedTicketDrafts.php`
  - `app/Knowledge/Knowledge.php`
  - `app/Audit/AuditAction.php`
- Claim boundary: an eligible solved ticket can become a reviewable article draft.
  Import never publishes it automatically.

### 8 West ID

- Repository: `D:\projects\8_west_id`
- Reviewed repository closeout: `f684297eb89f71ad6cf4a7758d07b3a6606421c9`.
- Primary evidence:
  - `README.md`
  - `app/config/products.php`
  - `client-kits/README.md`
- Claim boundary: 8 West ID supplies sign-in, tenant, product, role, MFA, and
  revocation context. Every destination application still owns its local session,
  permissions, tenant isolation, data, jobs, and actions.

### Control Panel

- Repository: `D:\projects\8_west_control_panel\source`
- Verified production image revision:
  `4656bc202ab995b099296f50ad108d5ef57de9c1`; documentation closeout
  `31bf19e709bb0fc2a8ba98c25add5823cd23c90f`.
- Primary evidence:
  - `web/app.js`
  - `docs/SECURITY.md`
  - `docs/PRODUCTION_RELEASE_2026-08-09.md`
- Claim boundary: Westy explains tenant-scoped server telemetry and suggests
  troubleshooting. The product explicitly tells the user that Westy cannot
  execute server actions from Control Panel.

## Content and business constraints

- `tools/automation/content.json` contains generic illustrative records only.
- Public content must not include real customer names, device hostnames, case or
  alert numbers, tenant identifiers, recipient addresses, or protected evidence.
- Cloudline is an incomplete product shell and is not represented as a live MSP
  capability in the demo.
- Existing public prices remain `$39`, `$49`, `$79`, and `$119`; this work makes
  no plan, billing, packaging, or other business change.
- Keep this exact Safeharbor support-to-billing language in public FAQ copy:
  “Every new ticket keeps the exact version of its response promise” and
  “recorded time stays pending until an owner or admin approves it”.
