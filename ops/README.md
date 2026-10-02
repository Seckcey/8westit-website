# Website inquiry delivery

Business signup uses a separate durable inbox and staff approval workflow. See [Support enrollment](SUPPORT_ENROLLMENT.md) for its deployment, permissions, handoff and rollback; the consultation retention below does not apply to enrollments.

The homepage consultation form and 365/pricing walkthrough forms post to
`/api/inquiries.php`. Only this small entry point is public. The implementation
and worker are deployed as `<release>/private/inquiries.php` and
`<release>/private/deliver-inquiries.php`. Do not upload this `ops/` directory.

Production remains `milepost-ec2`, host `ip-172-31-31-195`, Apache document root
`/srv/8west/www/8westit.com/current/public`. Seed each release from the active
release, preserving server-only files such as `metrics_history.php`, then overlay
the reviewed public manifest. Flip `current` only after private files and configuration are ready.

## One-time private setup

Create `/srv/8west/www/8westit.com/shared/inquiries/` as root:www-data mode 0750.
Inside it, create `queue/` as www-data:www-data mode 0700 and `config.php` as
root:www-data mode 0640. The PHP file returns an array containing:

- `secret`: generate at least 32 random bytes on the server, e.g. `bin2hex(random_bytes(32))`.
- `queue`: the absolute path to the private `queue/` above.
- `origins`: `['https://8westit.com']`.

Never print or copy the generated secret into the repository. The default
configuration path is fixed in the private library. `INQUIRY_CONFIG_FILE` and
`INQUIRY_LIBRARY` are process environment overrides for isolated local tests,
not request parameters. No production override is required.

Install `8west-website-inquiries.service` and `.timer` in `/etc/systemd/system/`.
After reviewing them, run `systemctl daemon-reload` and enable/start the timer.
It runs every minute as www-data with a private temporary directory, no new
privileges, and write access limited to the website inquiry directory.

Delivery reuses the protected server operator mailer at
`/srv/8west/apps/ewid/current/lib/mailer.php`. It loads its existing configuration
internally. No identity app files, database, permissions or credentials are
modified or copied. This is a runtime dependency: verify that path and
`mailer_graph_config() !== null` without displaying configuration values when
changing either service. The observed host has PHP 8.3, mbstring, curl and no
SQLite; the website uses its own atomic file queue and flock locks.

Recipients are fixed in code: consultation → `info@8westit.com`, walkthrough →
`sales@8westit.com`. Visitor content is plain text in the body, never an email
header or arbitrary relay destination. No automatic reply is sent to visitors.

## Behavior and operations

- Same-origin JSON POST, signed expiring token bound to the request IP, strict
  field/size validation, honeypot, six requests/IP/hour, four/email/day, 100/day
  across the site and a 500 pending-request capacity limit.
- A request is confirmed only after an atomic durable queue write. Retry uses
  an opaque browser request ID; the same ID/content returns acceptance without
  creating a second entry. Changed content under that ID is rejected for a fresh retry.
- No names, emails, messages or raw IPs go to analytics. IP/email abuse counters
  are keyed hashes in the private queue. Analytics requires the existing opt-in.
- The worker records delivery only when the transport accepts the message.
  A Microsoft 202 response is transport acceptance, not proof of inbox placement.
  Delivery is at least once: an interrupted send whose response was lost can
  produce a duplicate. The stable request reference in each email aids recognition.
- Failures retain the request and back off from two minutes to one hour. The
  service returns failure and logs counts, never message content or credentials.
- Delivered queue records expire after seven days. Undelivered records expire
  after 30 days; expiry returns a failed service result and count. Inbox business
  correspondence has its own retention. Review failed timer runs promptly.

Inspect `systemctl status 8west-website-inquiries.timer` and
`journalctl -u 8west-website-inquiries.service`. A healthy empty run prints
`{"sent":0,"failed":0,"pending":0,"expired":0}`. Inspect request bodies only
through protected operator access when needed for support; do not paste them
into logs, public issues or agent output. Stop the timer before queue maintenance.

For rollback, restore the previously recorded `current` symlink and stop the
timer if that release has no private worker. Preserve the shared queue for
reviewed retry; never delete it as part of a visual rollback.

## Validation

`python -m unittest discover -s tests` exercises validation, token tampering and
expiry, durable acceptance, deduplication, rate limits, fixed recipients,
delivery failure/retry, already-sent handling and retention using a mock sender.
`php -l` checks the three PHP files. The public-page validator and browser QA
cover the rendered forms and interactive examples. Local test configuration
and queues stay outside the repository and are never uploaded.

Send production QA messages only when explicitly authorized. Use clearly labeled
test requests and record transport acceptance separately from inbox confirmation.
