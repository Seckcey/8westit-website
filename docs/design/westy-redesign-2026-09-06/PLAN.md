# Westy website redesign plan

Prepared September 6, 2026. Status: live-site review and two visual concepts prepared; website implementation and publication have not started.

## Recommendation

Build both pages around Westy as a recognizable character and a useful guide. Give visitors a striking first impression, then quickly show the problem 8 West solves, believable evidence, and a clear next action. Use a consistent Pacific coast visual world: deep navy, electric blue, Westy's red stripe, warm sunset gold, dimensional illustration, and large readable type.

The pages serve different buyers. The homepage sells managed IT to San Diego businesses. The 365 page sells the operating suite to MSP owners and technicians. Westy connects the brand, while the copy and sales paths remain specific to each audience.

## What the review found

| Observation | Evidence inspected | Design implication |
|---|---|---|
| The homepage's hero centers on a large company logo; Westy is absent from its page content. | Live homepage DOM and desktop screenshot. | Replace the hero's logo panel with a distinctive Westy scene. Keep the real company logo in navigation. |
| Headlines and opening copy occupy much of the first desktop viewport. The main hero buttons and Westy's 365 introduction fall below it at the inspected 1267 x 712 browser size. | Live screenshots of both pages. | Shorten the opening copy and fit the offer, Westy, and primary action into a normal laptop viewport. |
| The main 365 Westy section appears after workflow, apps, automation, comparison, and Trail content. | Live 365 section order. | Move an interactive Westy demonstration immediately below the hero. |
| Homepage consultation and 365 walkthrough requests ultimately use email links. | Live hrefs and local analytics.js. | Provide an actual booking or request flow with a visible success state. |
| The website's walkthrough_requested event measures an email-link click. signup_started also measures a navigation click. | analytics.js, trackApprovedLink. | Distinguish clicks from completed requests, account creation, activation, and paid conversion. |
| /365 currently works and redirects to /8-west-it-365/. Both requested destinations return HTTP 200 after redirects. | Fresh browser navigation and HTTP GET. | Preserve the alias and canonical URL. No redirect repair is needed. |
| Public copy says five apps and describes several connections as unfinished. | Live 365 copy. | Reconcile against the September 4 connected-suite closeout, which documents seven apps and released features in the controlled Lifestyle workflow. Verify broader customer availability before changing claims. |
| Four Westy pose files already exist. | Local assets/westy images; wave and approval poses visually inspected. | Use the established character identity and expand it consistently. Some local artwork README statements are historical and do not match the current files. |

The signup link opened the existing signed-in operator's app launcher. This review did not validate an anonymous signup, checkout, purchase, form submission, or email delivery. Those are implementation acceptance checks. The suite's phone layout was also inspected at 390 x 844; the current image and Westy introduction stack far down the opening content.

## Homepage: turn interest into an IT consultation

1. **Westy welcomes the visitor.** A large illustrated Westy against a stylized coastal scene, a short business-focused headline, and one obvious consultation button. Proposed headline: "Your business runs better with 8 West." The service description must immediately identify managed IT, Microsoft 365, security, and San Diego.
2. **Show recognizable problems.** Three concise service stories: support, Microsoft 365, and practical security. Each uses a purposeful Westy pose instead of another text-only card.
3. **Show the people and the process.** Real founder/team imagery, permission-cleared customer quotes or case studies when available, and a simple Assess → Stabilize → Improve explanation. Westy introduces the team; the team supplies the evidence.
4. **Make contact easy.** A short request form with name, work email, and the main problem; add only fields that materially improve qualification. Confirm successful delivery and show the next step. If a real scheduler is available, offer a booking slot. If this remains a request form, use "Request a consultation" consistently rather than implying an appointment is already booked.
5. **Offer a clear MSP route.** A smaller invitation to explore 8 West IT 365 keeps that audience moving to the right page.

## 365: make Westy's usefulness tangible

1. **Lead with Westy.** Proposed headline: "Meet Westy. Your MSP's new right-hand man." Explain the operating suite in one sentence. Offer "See Westy in action" and a clear pricing/start route. Keep verified numeric pricing visible in the final design.
2. **Demonstrate value early.** A short, captioned, click-through example: explain a device, draft a response, or guide a new technician. Select the actual scenarios after verifying each app's available Westy capabilities. A simulated experience must say "Example walkthrough"; a product recording must use safe demo data. Visitors should reach a useful result in roughly 30–60 seconds without creating an account.
3. **Show the approval moment.** Westy explains and drafts. The technician reviews and decides. He should never be depicted independently fixing a computer, posting an invoice, or completing an unsupported action.
4. **Explain the suite visually.** An interactive route through devices, support, billing, documentation, Microsoft management, servers, and sign-in. Selecting an area reveals its actual app, example screen, benefit, and available features. Connections shown as live must have current acceptance evidence.
5. **Provide reasons to buy.** Real founder/product footage, specific customer proof when available, readable plans, setup expectations, and concise answers about current capability and migration. Keep the Trail as an optional lower-page attraction with a clear return to the product.
6. **Close the sale.** A clear plan/start action and a booking option for visitors who want a walkthrough. Preserve the paid-plan and approval boundaries; do not invent a free trial or new offer.

## Graphic and motion package

- One distinct Westy hero illustration per page, plus phone-specific compositions.
- A coordinated set of six to eight poses: welcome, explain, point, present a draft, guide, compare plans, reassure, and celebrate a completed user step.
- A short entrance animation followed by occasional restrained blinking/waving. Make this an actual character animation with prepared layers or frames, not simply a bouncing image.
- Slow coastal depth/parallax, subtle route-line animation, and one-time section reveals. Keep readable text and buttons still.
- Hover and tap responses that help visitors discover services or demo choices. Optional Westy guide stays collapsed until opened; never cover the main action.
- A still image loads first. Load heavier media only when useful, provide pause/reduced-motion behavior, and avoid autoplay sound or scroll hijacking.

## Conversion and quality checks

Measure a baseline before launch. Compare the homepage's completed qualified consultation requests per eligible visit and the 365 page's completed signups, first useful setup step, and paid customers. Use demo completion and CTA clicks as diagnostic measures, not proof of sales. Existing analytics requires consent; extend its categorical event contract and tests deliberately, without sending names, email addresses, or free-text questions.

QA must cover phone and laptop layouts, keyboard controls, text contrast, reduced motion, image loading, navigation, booking/request confirmation, lead delivery, anonymous signup, plan continuity, and existing login routes. Target good Core Web Vitals: LCP at most 2.5 seconds, INP at most 200 ms, and CLS at most 0.1 at the 75th percentile, following [Google's current guidance](https://web.dev/articles/vitals). These are goals, not measurements from this review. Preserve page titles, local service information, structured data, canonical paths, and campaign links.

## Implementation impact and order

| Area | Planned work |
|---|---|
| index.html and 8-west-it-365/index.html | Audience-specific content, Westy-led page structure, demos and conversion modules. |
| styles.css and script.js | Shared visual language, responsive layouts, restrained motion and actual interactive behavior. |
| assets/westy and new page artwork | Consistent, optimized character and coastal assets, cache-stamped when shipped. |
| analytics.js and analytics contract tests | Honest funnel events and consent-preserving measurement. |
| pricing.html and shared navigation | Consistent styling and verified offer continuity; no pricing-policy change. |
| Booking/request integration | Choose an existing suitable endpoint or scheduler, then verify delivery and confirmation. Keep server-owned processing outside the static site's public source boundaries. |

Work in D:/projects/8_west_it_website, verified origin Seckcey/8westit-website. Keep the existing static HTML/CSS/JavaScript architecture. Implementation does not require changes to the seven production suite applications unless a specific, separately scoped signup or measurement dependency is established.

Sequence: agree on this direction → verify claim/offer inventory and conversion destination → prepare readable section-specific desktop and phone designs → produce final Westy assets → implement both pages → test visual fidelity and sales flows → publish a bounded website release and verify the live result. Keep a rollback release and preserve server-only files according to the current deployment manifest.

## Concepts supplied

- [Homepage visual direction](homepage-concept.png)
- [365 visual direction](365-concept.png)

These built-in Image Gen outputs were the discussion overviews. Frankie approved the direction with "lets do it" on September 6. The readable section concepts and `DESIGN-SPEC.md` now guide implementation and document the intentional adjustments. They preserve Westy's recognizable identity, palette, hierarchy, section rhythm and CTA placement. Generated text is draft copy; the implemented pages use the real corporate logo and verified numeric prices. The coastal skyline is stylized artwork. Conversion improvement still requires post-launch measurement.

Source review: https://8westit.com/ ; https://8westit.com/8-west-it-365/ ; current website README, deployment manifest, Westy assets, script.js and analytics.js; D:/projects/_codex_closeout/8-west-it-365-audit-2026-09-04/8-West-IT-365-Connected-Suite-Closeout.md. The closeout describes its own acceptance date and scope; runtime availability was not independently re-audited here.
