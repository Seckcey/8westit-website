# Website inquiry delivery

The homepage consultation form and 365/pricing walkthrough forms post to
`/api/inquiries.php`. Only this small entry point is public. The implementation
and worker are deployed as `<release>/private/inquiries.php`,
`<release>/private/inquiry-transport.php` and
`<release>/private/deliver-inquiries.php`. Do not upload this `ops/` directory.

Production remains `milepost-ec2`, host `ip-172-31-31-195`, Apache document root
`/srv/8west/www/8westit.com/current/public`. Seed each release from the active
release, preserving server-only files such as `metrics_history.php`, then overlay
the reviewed public manifest. Flip `current` only after private files and configuration are ready.

## Runtime identities and private setup (W-a)

The public form/API runs as `eightwest-website` (its dedicated PHP runtime);
delivery runs as `eightwest-inquiry-mail`. Each has its own primary group; their
only shared group is `eightwest-inquiry-queue`. Neither belongs to www-data, an
ID/app group or a signing/DB group. The producer cannot read the mail
credential, and the worker cannot read the producer's HMAC configuration.
`private/` contains `inquiries.php`, `inquiry-transport.php` and
`deliver-inquiries.php`, readable by both runtimes and never by the frontend.

These paths are created, or moved from the old www-data layout, only as exact
selected entries of the root cold maintenance window, after every old worker
and launcher has finished and with the queue data preserved in place:

| Path | Owner:group | Mode |
| --- | --- | --- |
| `/srv/8west/www/8westit.com/shared/inquiries/` | root:eightwest-inquiry-queue | 0750 |
| its `config.php` (HMAC `secret`, absolute `queue`, `origins`) | root:eightwest-website | 0640 |
| its `queue/` | root:eightwest-inquiry-queue | 2770 (setgid) |
| queue records and `accept.lock` | producer or worker:eightwest-inquiry-queue | 0660 |
| `/var/lib/8west-inquiry-mail/` | root:eightwest-inquiry-mail | 0750 |
| its preprovisioned empty `worker.lock` | root:eightwest-inquiry-mail | 0640 |
| `/etc/8west/inquiry-mail/` | root:eightwest-inquiry-mail | 0750 |
| its `config.json` (`transport`: tenant_id, client_id, client_secret, sender) | root:eightwest-inquiry-mail | 0640 |

Generate the HMAC `secret` (at least 32 random bytes) on the server. Never print
or copy it or the mail credential into the repository. Root and the source owner
provide `config.json` after reviewing the application permission and mailbox
scope; no credential is copied from ID and none is in this source. The default
producer configuration path is fixed in the private library.
`INQUIRY_CONFIG_FILE` is a process environment override for isolated local tests,
not a request parameter. No production override is required.

`accept.lock` keeps its existing blocking producer exclusion inside the queue.
The worker's nonblocking exclusion now uses the root-owned, preprovisioned
`/var/lib/8west-inquiry-mail/worker.lock`: it is opened without creation or
truncation and its inode is checked, so neither runtime can replace it. The
selection moves only under cold proof that no old worker still holds the old
`queue/worker.lock`. Existing records keep their bytes; their move to
eightwest-inquiry-queue 0660 is an exact selected metadata entry, never a
record rewrite, deletion or state reset.

Install `8west-website-inquiries.service` and `.timer` in `/etc/systemd/system/`
through that same reviewed operation. The timer schedule is unchanged. The
service runs as `eightwest-inquiry-mail` with the queue as its only writable
path, a private temporary directory, no new privileges, and `/srv/8west/apps`,
`/srv/8west/secrets` and the producer config inaccessible.

Delivery no longer imports the ID operator mailer. `inquiry-transport.php`
talks only to the fixed Microsoft token and Graph `sendMail` HTTPS origins with
verified TLS, no redirects and bounded time/response size. The observed host has
PHP 8.3, mbstring, curl and no SQLite; the website uses its own atomic file queue
and flock locks.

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
- The worker records delivery only when the transport accepts the message: the
  transport outcome `accepted` is the only `true`; `not_sent` and `uncertain`
  are `false` and keep the existing retry. No truthy string is ever treated as
  sent. A Microsoft 202 response is transport acceptance, not proof of inbox
  placement. Delivery is at least once: an interrupted send whose response was
  lost can produce a duplicate; there is no receipt ledger, content-ID digest
  or uncertain-send hold. The stable request reference in each email aids
  recognition. The four counters `sent`, `failed`, `pending` and `expired` and
  the failure exit are unchanged.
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

For a release rollback, restore the previously recorded `current` symlink and
stop the timer if that release has no private worker. Preserve the shared queue
for reviewed retry; never delete it as part of a visual rollback. Release seeding
is unchanged: each release is seeded from the active release so server-only
files survive, including `metrics_history.php` (its constant 301 redirect to
`https://support.8westit.com/metrics_history.php`, positive-integer `id` and
6h/24h/7d range filtering stay exactly as installed); absence from Git is never
removal authority.

The runtime identity change itself is inverted only by the root cold window's
independent inverse (its selected metadata/unit entries reversed with
before/after conditions, after the new worker is idle). It preserves the queue,
every record and the HMAC secret, keeps new principals, and never resets
records to `queued` or resends on the assumption that a lost response meant no
delivery.

## Validation

`python -m unittest discover -s tests` exercises validation, token tampering and
expiry, durable acceptance, deduplication, rate limits, fixed recipients,
delivery failure/retry, already-sent handling and retention using a mock sender,
plus the W-a cases: shared-queue record mode, the preprovisioned worker lock
(never created, held lock skips the run), the accepted-only boolean (a truthy
`uncertain` string, `false` and an exception all retry), and synthetic
transport outcomes through an injected request function. It never sends mail
or reads a credential. `php -l` checks the four PHP files. The public-page
validator and browser QA cover the rendered forms and interactive examples.
Local test configuration and queues stay outside the repository and are never
uploaded. Actual producer/worker UIDs, systemd confinement and the cold-window
migration are runtime acceptance gates, not source tests.

Send production QA messages only when explicitly authorized. Use clearly labeled
test requests and record transport acceptance separately from inbox confirmation.
