# Business signup and private review inbox

The homepage's **START HERE** opens `/start-here/`. Business customers continue to `/business-signup/`; MSPs continue to the existing `https://id.8westit.com/signup.php` subscription flow. Customer sign-in is `https://safeharbor.8westit.com/portal/`. The Central and Plenipo routes are unchanged.

The business form posts to `/api/support-enrollment.php`. A successful response confirms a durable request for staff review, not an account, invitation, subscription or active support contract. Provider `8west` is pinned in server code. Extra provider/tenant/role fields are refused. The browser retains retry data only in memory; no contact/message data is written to analytics or browser storage.

## Private deployment and activation

Deploy `ops/support-enrollment.php` to `<release>/private/support-enrollment.php` alongside `inquiries.php` and the updated `deliver-inquiries.php`. Never upload `ops/` into public. Publish the new routes/assets in `DEPLOYMENT_MANIFEST.md` only after Milepost's protected reviewer and ID's receipt-bound invitation action are deployed and verified.

Create `/srv/8west/www/8westit.com/shared/inquiries/enrollments/` as `www-data:www-data`, mode 0700. It is derived from the existing configured inquiry queue's parent; it is separate from the expiring consultation/walkthrough `queue/`. Reuse the existing protected `config.php` without printing or copying its secret. Records and `enrollment.lock` are mode 0600. Website PHP, Milepost PHP and the existing notification service need the same authorized Unix identity. Verify this in production before enabling Milepost `support_enrollment.enabled`; do not broaden filesystem permissions. `SUPPORT_ENROLLMENT_LIBRARY` is a process environment override for isolated tests only.

The existing timer's allowed write directory already contains this inbox. Its updated worker sends a content-free reference/link to `info@8westit.com`, never a message to the requester. Notifications claim a short lease under the inbox lock, release it for network delivery, then merge only the matching notification result into the latest record. An interrupted staff notification may retry after ten minutes and can produce a duplicate reference; this cannot create a customer or resend a customer invitation. Review/approval remains available during network delivery. At most two staff notices are attempted per worker invocation. Existing inquiry delivery behavior is unchanged.

Acceptance requires same-origin JSON, an expiring IP-bound token, strict types/limits, consent and an empty honeypot. The inbox allows six requests per IP/hour, four per email/day, 100/day, and 2,000 retained records. IP/email counters are keyed hashes. Repeating an ID with the same contents returns the same reference; changed contents are refused. Identical normalized contents under a new ID also return the original reference. The global file lock plus atomic replacement prevents concurrent duplicate creation. Temporary incomplete writes are ignored. A malformed committed record fails closed and needs protected operator inspection.

## Review, operations and rollback

Use `https://support.8westit.com/support_enrollments.php` as an `8west` administrator. Follow Milepost `docs/BUSINESS_SUPPORT_ENROLLMENT.md` for verified contact review, immutable customer creation, failure recovery and the separate ID/Safeharbor handoff. Never equate request acceptance or successful staff notification with active customer access.

Monitor failed timer runs and inbox capacity. The worker's JSON includes an `enrollments` count object when the directory exists. Enrollment records have no automatic expiry because they also contain approval/recovery evidence. Include the inbox in protected backups; confirm restore and its owner/modes. Review retention and disposal explicitly with the data owner. Do not copy submitted content into public issues/logs or test fixtures.

Rollback must coordinate the website and Milepost dependency on `current/private/support-enrollment.php`. Disable the public entry and staff feature together before restoring an older release without this library. Preserve `shared/inquiries/enrollments/`, its signing secret and every committed customer/outbox. Do not delete requests as part of a visual rollback. ID invitation rollback does not revoke an already issued invitation; use its existing operator procedure if needed.

## Validation

Run `python -B -m unittest discover -s tests`, `node --check signup.js`, `node scripts/validate-westalytics-surface.mjs`, generator currency checks and PHP lint. The file-store tests cover malformed ownership input, expiry/IP binding, consent, duplicate retries, permissions, partial writes, rate limits, notification failure and a concurrent review during delivery. Browser QA must cover homepage → choice → business form → honest receipt, repeat submission, mobile navigation/layout, and the existing MSP signup destination. Use synthetic Coastline queues with mail disabled; do not submit production QA requests without explicit authorization.
