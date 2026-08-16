# Product strategy status — 8 West IT 365

**Last reviewed: 2026-08-15**

This note records which strategy documents in this repository are current and which are
historical. It exists because the roadmap in `Milepost-Product-Roadmap.docx` describes a
strategy the business no longer follows, and that document is otherwise the only written
strategy artifact here.

## Superseded

`Milepost-Product-Roadmap.docx` (v1.0, 2026-06-29), **§8 "Open-Source Strategy & Licensing"**
is **historical, not current policy.** It recommends releasing the platform under AGPLv3,
building adoption before revenue, and explicitly states: *"We will not build pricing or payment
functionality now."*

That is no longer the plan. The products shipped closed-source and commercial:

- `Seckcey/8westit_webapp` (Milepost) — *"proprietary, commercial RMM … Closed source, all
  rights reserved."*
- Safeharbor, Coastmark, 8 West ID, and the 365 Control Panel are all private,
  first-party, commercial applications behind suite SSO.

**Sections 1–7 and 9–10 of that roadmap remain useful** — the market analysis, the MSP pain
points, the architectural foundations, and the phase sequencing are all still the plan. Only
the licensing and monetization posture in §8 is void.

## Current

8 West IT 365 is a **commercial, closed-source, self-serve SaaS suite** sold to MSPs, priced
per technician with unlimited endpoints, no seat minimums, and no onboarding fee.

Monetization posture approved 2026-08-10, and **live** as of the same day:

| Plan | Price | Stripe price id | State |
|---|---|---|---|
| Founding Crew | $39 / tech / mo | `price_1U31Jw…tZ9H9` | Live, capped at 36 |
| Crew | $49 / tech / mo | `price_1U31Jw…2DjFL` | Live |
| Fleet | $79 / tech / mo | `price_1U31Jx…2O5l` | Live |
| Harbor | $119 / tech / mo | `price_1U31Jx…lgAGA` | Live |

Deferred, deliberately:

- **Free tier** — after the founding cohort proves the support process. Not at launch.
- **Hybrid base-plus-usage** — 2027. The better long-term structure, but it needs metering,
  spend caps, and invoice preview in Coastmark first.

### The Founding Crew number is real

The cohort is **36**, not 50-displayed-as-36. The badge on the site, the number
`assets/founding.json` serves, and the count `signup.php` will actually accept are the same
figure, and it is a live count of tenants holding the plan — so it can go back up if somebody
leaves.

This matters more here than it would on most sites. The whole argument of the page is that we
publish a price while two of the seven competitors in the comparison table will not. A
countdown that does not survive a customer counting is the cheapest imaginable way to throw
that away, and it is the sort of thing that ends up quoted in an r/msp thread.

Keep these three in step: `assets/founding.json`, the copy on `/` and `/pricing.html`, and
`stripe.founding_seats_total` in the 8 West ID server config.

### Where billing lives

Subscription state is owned by **8 West ID**, beside the product grants, so entitlement is
derived from subscription status rather than copied from it. Signup, Checkout, the webhook,
seat enforcement and dunning are all there — **none of it is in this repository**, which only
links to `id.8westit.com/signup.php`. See `Seckcey/8_west_id` →
`docs/entitlement-and-subscription.md`.

## Audience split for this website

- `/` — 8 West IT 365, the software product, sold to MSPs.
- `/services.html`, `/service-area.html` — 8 West IT the San Diego managed service provider.
  This is the origin business and the first 365 tenant; it stays, but it no longer owns the
  homepage. The `ProfessionalService` and `areaServed` schema lives on those pages.

## What the page claims, and why that is a constraint

The homepage names what is **not** finished — automatic patch rollout and rollback, native
EDR, full macOS feature parity, and a Linux agent — in the FAQ, rather than leaving a buyer
to discover it in month two. It also says what has shipped: Windows update scanning,
operator-approved patch and software installs, and a limited macOS inventory agent. The
self-healing section says the playbook library is still small.

That is not modesty, it is the same argument as the published pricing. The page attacks
competitors for hidden prices and overpromised AI; every unsupported claim added here costs
more than the feature is worth, because it hands back the only ground the page actually holds.

Two specific claims are load-bearing and both are true of the shipped product:

- **Westy advises, he never acts.** Nothing changes without a human clicking Approve, and the
  server re-validates the proposal at that moment. This is a founder directive in
  `Seckcey/8_west_westy` → `westy/westy.php`, not marketing.
- **Self-healing only runs approved playbooks**, bound to that exact script revision. Milepost's
  own roadmap records Phase 4/4A as partial, with a small number of enabled automations, which
  is why the copy says the library is growing rather than implying it is finished.

## Positioning summary

The wedge, in one line: **transparent price, no minimum, no onboarding fee, unlimited
endpoints, every app on every plan** — against a market where the cheapest unified platforms
start around $129/tech with minimums, and two of the seven biggest will not quote at all until
you have sat through a call.

The buyer is a **1–3 technician MSP**, often brand new, cash-flow constrained before revenue.
HaloPSA waitlists teams under five agents and charges a four-figure onboarding fee; Pulseway
retired its free tier; NinjaOne meters per device with a 50-device minimum. That is the hole
this product drops into, and the page is written for the person standing in it.
