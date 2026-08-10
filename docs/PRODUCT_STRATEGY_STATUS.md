# Product strategy status — 8 West IT 365

**Last reviewed: 2026-08-10**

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
- Safeharbor, Coastmark, Mission Control, 8 West ID, and the 365 Control Panel are all
  private, first-party, commercial applications behind suite SSO.

**Sections 1–7 and 9–10 of that roadmap remain useful** — the market analysis, the MSP pain
points, the architectural foundations, and the phase sequencing are all still the plan. Only
the licensing and monetization posture in §8 is void.

## Current

8 West IT 365 is a **commercial, closed-source, self-serve SaaS suite** sold to MSPs, priced
per technician with unlimited endpoints, no seat minimums, and no onboarding fee.

Monetization posture approved 2026-08-10:

1. **Founding Crew** — the first 50 MSPs at $39/tech/mo, locked for the life of the account,
   in exchange for a reference logo and roadmap input.
2. **Standard tiers** — Crew $49 / Fleet $79 / Harbor $119 per technician per month, published
   alongside the founding rate so the discount is legible.
3. **Free tier** — added after the founding cohort proves the support process. Not at launch.
4. **Hybrid base-plus-usage** — deferred to 2027. It is the better long-term structure, but it
   needs metering, spend caps, and invoice preview in Coastmark first.

Subscription state is owned by **8 West ID**, beside the product grants, so entitlement is
derived from subscription status rather than copied from it. See
`Seckcey/8_west_helpdesk` → `docs/open-decision-entitlement-and-subscription.md` for the
reasoning, and `Seckcey/8_west_id` for the implementation.

## Audience split for this website

- `/` — 8 West IT 365, the software product, sold to MSPs.
- `/services.html`, `/service-area.html` — 8 West IT the San Diego managed service provider.
  This is the origin business and the first 365 tenant; it stays, but it no longer owns the
  homepage. The `ProfessionalService` and `areaServed` schema lives on those pages.
