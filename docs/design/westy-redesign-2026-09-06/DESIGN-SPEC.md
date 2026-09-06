# Approved Westy direction: implementation specification

Frankie approved the two overview concepts and plan with "lets do it" on September 6. The section concepts develop that accepted direction at readable scale. Build from their common system rather than treating each generated pixel as a new design decision.

## Visual system

- Backgrounds: midnight navy #031127; warm neutral #faf8f5 for services/demo/FAQ; pale sandy #fff4e2 for contact/pricing. White foreground text on navy; #071d41 on light surfaces. Secondary navy-surface copy #d2e0f1; light-surface secondary copy #42516a.
- Accent: cyan #59d8ff for route lines, dark blue #0754b8 for links on light backgrounds, sunset gold button gradient #ffdb80 to #efa92e. Buttons use navy text, a fine pale-gold border, 10px radius, and 48px minimum height. No pill buttons.
- Type: system sans stack with Segoe UI/Inter-like proportions; headings 740–800 weight, compact line height 1.04–1.15, tracking -0.045em; desktop hero 64–86px, section heading 36–46px, mobile hero 40–44px, body 18px desktop/16px phone. Form/tab/control type explicitly set to inherit family and deliberate sizes.
- Containers: 1280px maximum, 56px desktop/24px phone gutters. Open full-width bands. Three editorial service columns with thin dividers; one deliberate framed demo; one pricing strip. No unrelated card grids.
- Icons: consistent 24px SVG viewBox, 1.8–2px strokes, rounded joins, currentColor. Real corporate logo retained in all global headers. Product route has an explicit 365 identity in page content.
- Artwork: approved coastal scene without color overlays; independently generated transparent Westy cutouts sit on it. Warm contact scene matches the surrounding sand. Preserve the original red/blue shield, white border/gloves, eyes, feet and friendly expression. Preserve original approved Trail van art.
- Motion: short character entrance, actual arm wave or aligned animation frames, slow scenery depth and illuminated routes. Main text/buttons stay still. Pause button and reduced-motion preference stop decoration. Pause background motion offscreen.

## Allowed first-viewport copy

Homepage navigation: 8 West IT corporate brand; Services; Meet Westy; 8 West IT 365; Request a consultation. H1: "Your business runs better with 8 West." Description: "Managed IT, Microsoft 365 and security support for San Diego businesses." Actions: "Request an IT consultation", "Meet Westy". Accessible motion control: "Pause animation" / "Play animation".

365 navigation: 8 West IT corporate brand; Meet Westy; The suite; Pricing; Sign in; Get started. H1: "Meet Westy. Your MSP’s new right-hand man." Description: "An AI assistant inside the tools you use to run your MSP." Actions: "See Westy in action", "View plans". Price: "From $39 per technician / month". Reassurance: "Westy drafts. You decide." Character-side labels: Explain; Draft; Review. Motion control as above.

## Order and interaction model

Homepage: hero → service illustrations → people/process with Westy → contact form → modest 365 bridge → footer. Phone: copy and primary action precede the large character; service columns become stacked rows; form remains comfortably tappable.

365: hero → interactive example → app route → founder proof → optional Trail → pricing → FAQ → walkthrough request → footer. Phone: readable full-width actions; compact tab labels; stacked demo; app choices wrap cleanly; pricing becomes a simple vertical list with a visible price and action per plan.

Example starts at Draft a reply. Each tab changes the problem, Westy output, and review controls. Review opens an editable local draft or a review checklist appropriate to that example. It never sends a message, changes a device, or performs a production action. State changes are real, examples clearly labeled. Switching examples resets the example state. Tabs support arrows, Home/End and correct ARIA relationships.

The app route has seven selectable areas with app name, benefit, and specific available Westy coverage. Sign-in is the shared front door, not an additional AI assistant. Existing legacy anchors #how, #westy, #apps, #proof, #pricing, #answers and #contact remain meaningful.

Contact forms provide real validation, pending/error/retry states and confirmation only after durable acceptance. Keep the message on failure. No storage of form contents in browser persistence or analytics. Fixed inquiry types determine the internal recipient; the visitor never chooses an arbitrary mail recipient.

## Approved-plan adjustments and fidelity notes

- Use the existing corporate logo instead of generated header lettering.
- Use Request wording until an actual calendar slot is booked; the concept's Book wording would otherwise overstate the result.
- Replace draft service promises such as "fast responses" with the verified narrower service descriptions from the section spec.
- Restore the numeric prices verified on the anonymous signup page: Founding Crew 39, Crew 49, Fleet 79, Harbor 119 USD per technician/month. Do not display the August static remaining-place counter as current availability.
- Use the existing approved white Econoline/Trail illustration instead of the accidentally modern van generated in the route detail concept.
- FAQ/status copy reflects current records without claiming the controlled Lifestyle setup is automatically available to every customer.
- The initial generated wave sprite has inconsistent pose edges; do not use it if browser animation reveals jitter or fringe. Prefer a clean asset with separately animated arm artwork.

Before final handoff inspect the actual browser screenshot and accepted concept with view_image; compare copy, hierarchy, typography, color, illustration scale/blending, spacing, controls, responsive behavior and motion. Record concrete mismatches and resolve fixable ones.

## Browser fidelity review

Compared accepted overview and hero/mobile section images with rendered local screenshots using view_image, plus direct browser inspection at 1267×712, 1440×1000, 390×844 and 320×740.

| Reference / check | Rendered result and resolution |
|---|---|
| Large Westy beside the headline on the coastal horizon | Separate optimized cutout and background reproduce the composition. The actual arm waves; text stays still. Pause stops the arm and route animations. |
| Navy, cyan and sunset gold | Matched across the pages. Restored the homepage process band to navy after comparing the overview. |
| Open service illustrations on a warm background | Removed a blend mode that darkened the image rectangles, matched the exported artwork background, and equalized image-column widths to align headings. |
| Legible hero and immediate action | Preserved the specified headline and body copy. Desktop buttons share a row; small-phone actions wrap. Actual corporate logo replaces generated lettering. |
| Explain / Draft / Review beside Westy | Kept as restrained readable labels around the figure. The underlying examples are functioning HTML controls, explicitly labeled illustrations. |
| Full character on a phone | Corrected the hero stage ratio that initially clipped Westy's feet. Verified readable 320px layout without horizontal overflow. |
| Clear section jumps | Removed duplicate anchor offsets from combined scroll padding and margins. Navigation now lands below the fixed header. |
| Readable system controls | Corrected analytics-notice contrast and removed a broad font shorthand that weakened button emphasis. |
| Warm consultation section | Form labels, fields, validation and confirmation are real controls; the beach scene and Westy remain separate imagery. |

First-viewport copy diff: no extra hero headings, badges, metrics or claims were introduced. Intentional wording changes from the initial generated overview are the documented Request wording, verified narrower service claims, restored prices, and the real corporate identity. Mobile wraps the secondary action naturally. Founder proof uses the real founder name without inventing a portrait or testimonial.

Rendered interactions checked: editable reply and completion, device checklist (incomplete and complete), keyboard example tabs, billing app selection, mobile navigation and Escape, pricing anchors, motion pause, walkthrough acceptance and consultation failure/retry with preserved content. No production email was sent during local testing. Local messages stay in an isolated queue outside the repository.

The in-app browser provided screenshot/DOM/console checks. Relevant warnings/errors were absent on normal page loads; the deliberately injected 503 form test produced the expected error. Reduced-motion CSS is included and reviewed; OS-level reduced-motion emulation, purchase completion and field Core Web Vitals are not claimed as tested. Full-page stitched screenshots showed capture artifacts, so visual acceptance uses individual viewport captures.
