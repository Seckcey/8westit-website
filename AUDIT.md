# 8westit.com audit and design brief: layout and signup

Prepared 2026-10-31 for Frank (8 West IT, LLC). This is the lead reviewer's synthesis of four code maps (generator, CSS, funnel, constraints) and 312 audit findings that independent reviewers verified against screenshots, code and, in places, the live site. Merged into **74 findings: 5 high, 33 medium, 36 low.** The review was read-only; the website checkout was not changed.

- **Repository:** `D:\projects\_worktrees\claude\website-signup-layout\8westit-website`. File paths below are relative to it. `BA` means `tools/build-automation.py`.
- **Screenshots:** `C:\Users\FRANKG~1\AppData\Local\Temp\claude\C--Users-FrankGonzalez--claude-spares-spare-M42igL\172962e0-37a2-4589-8529-221c02877dd2\scratchpad\website-shots\before\`. Below, they are named by file only (for example `free-trial--phone-01.png`). Most shots have the analytics prompt already declined; the `home-first-visit--*` shots show it.
- **Widths:** D = desktop 1440x900, T = tablet 820x1180, P = phone 390x844. Positions such as "y=1466" are CSS pixels from the top of the page, taken from `report.json`.
- **Severity scale used here:** *High*: the main signup path is badly obstructed, or a page looks broken to every visitor. *Medium*: real friction, a wrong destination, a WCAG AA failure, or a page several times heavier than it needs to be. *Low*: polish, consistency or housekeeping. Nothing was rated critical: no signup path is fully blocked and no wrong price is shown. Where reviewers disagreed on severity, the finding says so.

---

## 1. Bottom line

- **Signing up works, but the main button takes the long way.** From home, the plan cards reach 8 West ID in two clicks. The big hero "Free Trial" button instead opens `/start-here/`, which repeats the same cards and has nothing to press in its first screen at any width. Its own header "Free Trial" button just reloads the page.
- **On phones the next step is hidden.** The Free Trial page, pricing and the business page show no plan or Start button in the first phone screen (the family page's first button straddles the fold). The header "Free Trial" button sits inside the closed menu on tablets and phones. On a first visit the analytics prompt covers about 40% of a phone screen, including home's Free Trial button on most phones.
- **Loops and dead ends.** The gold header "Free Trial" on the business and family pages sends people back to the plan chooser. `/start-here/` and the customer half of pricing end without a signup button. The information pages (services, service area, privacy, 404, blog) have no link to the trial at all.
- **Terms and next steps are uneven.** Family visitors press "Start free trial" while the payment-method and day-8 billing terms sit a screen below. No page says the account is created on 8 West ID. The signup pages have no identity line and no way to ask a question first.
- **Parts of the site are visibly broken right now, outside the hold.** On services, service area, privacy, the blog and all ten posts, headings, card titles, article links and secondary buttons (including privacy's "Review analytics preferences") are white on white. On `/trail/` the Founding "Claim one" link and three headings are invisible. One stylesheet (`automation-theme.css`) causes both.
- **The layout is four sites stitched together.** There are five header variants, four footers, three phone menus, five gold button styles and seven shades of navy. Inter, the brand font, loads on only 10 pages (home, 365, Plenipo and the seven app pages). "Sign in" opens the customer portal on some pages and the MSP login on others.
- **MSP self-serve signup is buried.** On 8 West IT 365 the price and plans are 5 screens down on desktop and 8 on phones; the header and hero offer a demo and "Book a walkthrough". Every MSP "Pricing" link opens the customer-first pricing page, and the 8 West ID page says there is no public signup. This matters now: while the customer pages are held, MSP signup is the site's only live self-serve purchase path.
- **Nothing can ship by script, and nothing can be measured.** `deploy/deploy.sh` refuses every commit while `deploy/PUBLICATION_HOLD` is on main, including fixes to live pages that are not held; meanwhile the live site already serves the held pages. Customer signup clicks are logged as sign-ins and the signup pages as "not_found", so no redesign result can be measured yet.

---

## 2. The signup journey today

Signup itself happens on 8 West ID. Customers go plan card → `/business-signup/` or `/family-signup/` → `https://id.8westit.com/customer-signup.php?...`. MSPs go "Get started" → `https://id.8westit.com/signup.php?plan=...`. Analytics cannot show where people actually leave (W-51), so the drop-off points below are where the friction is, not measured exits. The customer pages are on publication hold in main, but the live site already serves them (observed 2026-10-31).

### 2.1 Small business (Small Business Essentials, $29 per paid employee per month, minimum 3 = $87)

| Route | Clicks to ID | Where the next button sits (D / T / P) |
|---|---|---|
| A. Home plan card: "Choose business" → `/business-signup/` → "Start business free trial" → ID | 2 | Card button 1581 / 1674 / 2019; Start button 926 / 930 / 978 |
| B. Home hero "Free Trial" (the main button) → `/start-here/` → "Choose business" → `/business-signup/` → Start → ID | 3, across 3 site pages | Hero 529 / 560 / 528; `/start-here/` card button 1466 / 1438 / 1435 |
| C. Header "Plans & pricing" → `/pricing.html#customer-plans` → "Choose business" → `/business-signup/` → Start → ID | 3 | Pricing card button 1373 / 1356 / 1353 |
| D. From services, service area, privacy, 404 or blog | 3-4 | No trial link; only the footer "Pricing" link or the logo to home (W-22) |

Likely drop-off points:
1. **First phone visit:** the analytics prompt covers home's "Free Trial" and "Compare plans" (`home-first-visit--phone.png`) (W-02).
2. **`/start-here/`:** the first screen has nothing to press at any width, and the header button reloads the page (`free-trial--desktop-01.png`, `free-trial--phone-01.png`) (W-01).
3. **Phones and tablets:** the header "Free Trial" is in the closed menu. On a home phone visit there are about 4,000px with no signup control between the family card (y=2741) and the closing band (y=6705) (W-08).
4. **`/business-signup/`:** the only Start button is just below the first screen on desktop and phone. The only gold button in view is the header "Free Trial", which goes back to `/start-here/` (`business-signup--desktop-01.png`, `business-signup--phone-01.png`) (W-06, W-09).
5. **The hand-off:** nothing says the next screen is 8 West ID, and the page offers no identity line or help route (W-12, W-39).

What works: the business card states the $87 minimum, the payment method, first billing on day 8 and monthly renewal directly above its Start button.

### 2.2 Family (FamilyCare, $39 for 2 PCs, $69 for 5, $15 per extra PC)

| Route | Clicks to ID | Where the next button sits (D / T / P) |
|---|---|---|
| A. Home plan card: "Choose family" → `/family-signup/` → "Start 2-PC free trial" or "Start 5-PC free trial" → ID | 2 | Card button 1581 / 1674 / 2741 (on phones it is below the whole business card, `home--phone-04.png`); 2-PC button 806 / 772 / 808; 5-PC button 806 / 772 / 1187 |
| B. Home hero "Free Trial" → `/start-here/` → "Choose family" → family page → ID | 3 | `/start-here/` card button 1466 / 1438 / 2128 |
| C. Pricing "Choose family" → family page → ID | 3 | 1373 / 1356 / 2046 |

Likely drop-off points:
1. **The same first-visit and phone-menu problems as business (W-02, W-08).** At 1440x900 the first-visit prompt (y=709-880) also covers both family Start buttons (y=806).
2. **The tier choice comes late.** The home card lists both tiers but has one button, so the 2-PC or 5-PC decision is made on the next page.
3. **Terms are far from the buttons.** The family page is the only page where "payment method required, first billing on day 8" is not beside the Start buttons. It starts about 300px below them on desktop and about 830px below on phone (`family-signup--desktop-02.png`, `family-signup--phone-03.png`). The card text is filler (W-10).
4. **Readiness on the ID side.** The docs call the family offer keys "prospective" in ID. That is a backend gate, not a website defect, but it is one reason the hold exists.

### 2.3 MSP (8 West IT 365: Founding Crew $39, Crew $49, Fleet $79, Harbor $119 per technician per month)

| Route | Clicks to ID | Where the next button sits (D / T / P) |
|---|---|---|
| A. Home header "For MSPs" (in the menu on phones) → `/8-west-it-365/` → scroll to "Get started" → ID | 2 (3 taps on phones), plus a long scroll | 4648 / 4883-5193 / 6889-7178, which is 5.2 screens on desktop and 8.2 on phone (`it365--desktop-06.png`, `it365--phone-09.png`) |
| B. 365 header "Pricing" → `/pricing.html` (opens on customer plans, `pricing--desktop-01.png`) → "MSP plans" link or scroll → "Get started" → ID | 2-3, plus 3.7 screens (D) or 4.8 (P) | 3300 / 3240 / 4049-5008 |
| C. App pages (`/milepost/` and six others) | 3+ | No plan or signup link; the gold "Explore X" button scrolls down the same page; "Pricing" goes to route B (W-18) |
| D. `/trail/` founding bar "Claim one" (`signup.php?plan=founding`) | 1 | The link is invisible at every width; the header "Get started" is visible on desktop only (`trail--desktop-01.png`, `trail--phone-01.png`) (W-04, W-19) |

Likely drop-off points:
1. **365 first screen:** no price and no plan. The header and hero lead to "Book a walkthrough" and an on-page demo (W-03).
2. **Every "Pricing" link** from MSP pages lands on the small-business and family plans (W-15).
3. **At the point of choice:** the 365 plan cards show a price and one line each. What each plan includes is only on `pricing.html`, and no page states MSP billing terms or what happens after "Get started" (W-16).
4. **Mixed message:** the heading "Start with a walkthrough… then choose a plan" sits directly under the self-serve "Get started" buttons (W-03).
5. **The 8 West ID page** says "Public self-service signup for these app pages is not available" (`id--desktop-02.png`) (W-18).
6. **First phone visit:** the analytics prompt covers the app pages' hero buttons and Trail's "Hit the road" (W-02).

---
## 3. Findings

Each finding merges every reviewer report that described the same problem. "Reviewers" names the review groups that raised it: entry (home and Free Trial), decision (business, family, pricing), msp (365, app pages, Trail, Plenipo), info (services, service area, sign-in, privacy, 404, blog) and consistency (cross-site comparison). Findings are ordered by severity, then by how directly they affect signup.

### High

#### W-01 · High · Free Trial page (`/start-here/`): nothing to press in the first screen, a header button that reloads the page, and no signup button at the end
- **Pages / widths:** free-trial; all widths.
- **Evidence:**
  - Every "Free Trial" button lands here: the home header, hero and band, the header on business, family and pricing, and both "← Compare plans" links.
  - The first screen has an eyebrow, the H1 "A little less IT. A lot more everyday.", an intro and a terms note, but no button. The right half of the desktop hero is empty (`free-trial--desktop-01.png`, `free-trial--tablet-01.png`, `free-trial--phone-01.png`). In report.json the first-screen links are the header links on desktop, and only the logo and menu button on tablet and phone.
  - Below the hero, a second headline block repeats the home page word for word: eyebrow, a 54px H2 "Computer care for work. And for the people at home." and a paragraph, from the shared `tools/automation/customer-packages.html`.
  - First plan buttons: "Choose business" y=1466 / 1438 / 1435 and "Choose family" y=1466 / 1438 / 2128. Prices first appear at about y=1000 on desktop.
  - The header "Free Trial" links to `/start-here/` itself (`start-here/index.html:9`, because `signup_page()` reuses `signup_header()`), with no `aria-current`. On desktop it is the only gold control in the first screen.
  - The page ends with "Looking for something else?" exit links (Customer sign in, Tools for your MSP, Managed business services) and no plan button. Its last 1,300-1,500px offer only other routes (`free-trial--desktop-04.png`, `free-trial--phone-05.png`).
  - `.trial-intro{padding-bottom:56px}` (signup.css:2) is overridden by the later `.signup-intro{padding:68px 0 96px}` (:5), which leaves extra empty navy under the hero.
- **Problem:** The middle step of the main funnel cannot be acted on when it opens. On desktop the most visible button reloads the page; on phones nothing can be pressed. Someone who reads the FAQ to settle their doubts reaches the end of the page with only exits.
- **Fix:**
  1. In `tools/automation/free-trial.html`, add two plan buttons inside the hero, between the intro and `.trial-intro-note`: "Small business" → `/business-signup/` and "Family" → `/family-signup/` (or reuse the card labels "Choose business" and "Choose family"). Give each an approved price line: "$29 per paid employee/month · minimum 3" and "From $39 per household/month · 2 Windows PCs". Put the price lines in `<span>`/`<small>` inside the links, not `<p>`, because the hero's `p` rule would restyle them. Keep the terms note directly under the buttons, and make the buttons full width at 760px and below.
  2. Show the repeated packages heading on home only. Add a compact variant of the packages template (for example a `@@PACKAGES_COMPACT@@` token handled in `customer_template()`) that replaces `.trial-heading` with `<h2 class="au-sr-only" id="packages-title">Choose your plan</h2>`. That keeps `aria-labelledby="packages-title"` pointing at a real heading and keeps the heading order h1 → h2 → h3. Check in code that the replacement happened, because the generator's `str.replace` fails silently.
  3. In `signup_page()`, for `/start-here/` only, point the header button at `#packages` (exactly one occurrence; check it). Analytics does not track `#packages`, and the validator skips `#` links.
  4. After the FAQ, add a closing `.signup-band` with the approved line "7 days free. Payment method required. First bill on day 8 unless canceled." and the same two buttons. Wrap the buttons in `.au-actions` so the band keeps its text-and-buttons row. Give `.signup-return` top padding (see W-44).
  5. Optional: make the intended 56px hero bottom padding apply, for example `.signup-intro.trial-intro{padding-bottom:48px}`.
  6. Run `python tools/build-automation.py`, then `--check`, the unittests and the Westalytics validator. The signup.css `?v=` hash changes on home, start-here, both signup pages and pricing. No ID link is added, so the tested link counts do not change.
- **Notes:** Reviewers split between medium and high. It is high here because every trial button lands on this page and the problem shows at every width. Reaching the first button takes about 0.6-0.8 of a screen of scrolling; the "1.6 screens" in some reports are page positions, not scroll distance. Whether home's Free Trial should skip this page is an owner question (section 5).
- **Reviewers:** entry (signup, layout, content, a11y), consistency.

#### W-02 · High · The first-visit analytics prompt covers the main buttons on phones and fails keyboard and zoom accessibility
- **Pages / widths:** every page that loads `analytics.js` (all except `/central/`). Worst on phones; also tablets, zoomed desktops and phones held sideways.
- **Evidence:**
  - **Size:** about 330-360px tall on a 390x844 phone (40-43% of the screen), about 300px at 820px (25%) and 171px at 1440x900 (19%). It covers 54% at 375x667, 68% at 320x568, 81-94% at 200% zoom or in phone landscape, and 150% at 400% zoom. Causes: styles.css:3172-3186 fixes it to the bottom with no max-height or overflow; :3241-3254 stacks two full-width buttons at 520px and below; styles.css:1017 makes every button full width at 820px and below.
  - **What it covers on first view:**
    - home "Free Trial" (y=528-578) and "Compare plans" (590-640) at 390x844 (`home-first-visit--phone.png` vs `home--phone-01.png`);
    - both family Start buttons at 1440x900, and the business Start button at 820x1180;
    - at 390x844: the app pages' "Book a walkthrough" and most of "Explore X", Plenipo's "Visit Plenipo" and "See how it works", and Trail's "Hit the road";
    - the hero buttons on services, service area, privacy and the blog, on phones and at 1440x900.
    Phones wider than about 400px (412, 430) mostly clear home's buttons.
  - **Keyboard (WCAG 2.4.11 Focus Not Obscured, AA):** tabbing through home at 390px leaves 22-23 of 35 stops fully hidden behind the prompt, including the hero Free Trial, the band Free Trial, the form fields and every footer link. On the 365 page 25 of 51 stops are hidden, including "Get started with Fleet" and "Get started with Harbor". The signup and pricing buttons are hidden at 360-390px wide by 640-664px tall.
  - **Zoom (WCAG 1.4.10 Reflow):** at 320x256 (400% zoom) the box is 384px tall with its heading at y=-119. It does not scroll, so its first lines can never be read.
  - **Order and focus** (`analytics.js:463-512`):
    - It is appended last in `<body>`: stops 36-38 on home and 24-26 on `/start-here/`.
    - It is not announced on a first visit.
    - Answering it removes the focused button and drops focus to `<body>`.
    - On privacy.html, focus does not return to the "Review analytics preferences" button after the prompt closes.
  - **Looks:** it renders three different ways. On home and the signup pages it is a cyan-to-blue gradient pill with a stray black border; pricing uses the Westy styling; the legacy pages use flat gold (`home-first-visit--desktop.png`; styles.css:305, :3155-3160; automation.css:160-162; westy.css:1836-1857).
- **Problem:** Every new visitor meets a large fixed panel before the offer. On most phones it sits right over the primary button; keyboard users tab onto controls they cannot see; zoomed users cannot read the prompt itself. One tap clears it for good, so it slows signup rather than blocking it.
- **Fix:** change presentation only. Keep consent denied by default, the wording, the two equal buttons, the privacy link and the non-modal behaviour.
  1. **styles.css:**
     - add `max-height:calc(100dvh - 40px)` (with a `100vh` fallback) and `overflow-y:auto` to `.analytics-consent`;
     - at 520px and below make it compact: 14-16px padding, side-by-side buttons with `flex:1 1 0` at 44px tall;
     - use the side-by-side buttons from 820px down as well.
     Matching overrides are needed in automation.css (its rules at :160-162 outrank styles.css) and in westy.css. Editing automation.css means regenerating the pages for its `?v=` hash. Reviewers measured 177-266px at 390x844, depending on how much is trimmed. That clears home's Free Trial at 390x844 but not on 375x667 screens, so home's hero buttons should also move up on phones (W-11).
  2. **analytics.js:**
     - insert the panel right after `.skip-link` instead of using `appendChild` (fallback: make it the first child of body);
     - while it is open, set a `--consent-reserve` custom property from its height plus its bottom offset (kept current with a ResizeObserver), and use it for `scroll-padding-bottom` and the body's `padding-bottom`;
     - remove both when it closes, and return focus to whatever opened it, or to `main`.
     Keep the banned tokens (textContent, innerText, innerHTML, FormData, link.href, user_id, user_properties) out of the file. Never ship a `position:static` short-screen rule without the DOM move, or the prompt ends up below the footer.
  3. **Styling:** give both choices the site's button style and equal weight.
  4. **Placement:** whether it becomes a bottom bar, a top-of-page banner or something else is owner question 6.
- **Notes:** Reviewers rated this medium or high. It is high here because it reaches every page and the home Free Trial button, and includes two AA failures. Reported heights at 390x844 differ slightly (337px vs 361px) depending on whether Inter had loaded.
- **Reviewers:** entry (signup, layout, a11y, content), decision (signup, a11y), msp (signup, layout, a11y), info (layout, a11y), consistency.

#### W-03 · High · 8 West IT 365: no price and no way to start in the first screen; the plans are 5 screens down (8 on phones); header and hero lead only to a demo and a sales walkthrough
- **Pages / widths:** it365; all widths.
- **Evidence:**
  - **First screen:** the H1, the lead, "Try the workflow" (#westy), "Explore the suite" (#apps) and "Westy drafts. You decide.". The header reads See it work, The suite, Pricing, Sign in, Book a walkthrough (`it365--desktop-01.png`, `it365--phone-01.png`). No width shows a price, plan name or signup link, and below 900px the whole nav, including "Book a walkthrough", is inside the menu.
  - **Plan buttons:** the four "Get started" buttons (`id.8westit.com/signup.php?plan=founding|crew|fleet|harbor`) sit at y=4648 of 6466 (D), 4883-5193 of 7101 (T) and 6889-7178 of 9502 (P). They come after the demo, suite tabs, app directory, calculator, proof section and Trail promo (BA:159-163).
  - **No link to the plans on the page:** nothing points to the page's own `#pricing`. All four pricing links go to `/pricing.html`, which opens on the customer plans (W-15).
  - **Mixed button roles:**
    - gold header button "Book a walkthrough";
    - gold hero button "Try the workflow", which opens sample data but reads like a trial offer;
    - four gold "Get started" buttons;
    - a gold "Book a walkthrough" in the FAQ band, and "Request a walkthrough" on the form.
    The heading right under the plans says "Start with a walkthrough. See how the suite fits your team, then choose a plan." (BA:163). The form's success message gives no reply time.
  - **History:** the meta description has no price (BA:109). Before the Sept 18 refresh (6ed8197) the hero and meta said "From USD $39 per technician / month" and the header button was "Get started". docs/PRODUCT_STRATEGY_STATUS.md calls 365 self-serve and names the published price as this page's edge.
- **Problem:** An MSP who is ready to buy must scroll through five to eight screens of demo content, or take the "Pricing" detour to a customer page, before seeing a price. The page tells visitors to talk to sales first while also offering instant signup.
- **Fix:**
  1. **Hero (BA:159).** After the buttons, add one line built from approved wording, for example "From USD $39 per technician per month · Unlimited computers · No technician minimum · No setup fee". Keep the $39 tied to Founding Crew availability, show no place count, and do not add "cancel anytime". Replace "Explore the suite" with a link "See plans and pricing" → `#pricing`; analytics already counts that as pricing_link_clicked.
  2. **Header (`header(True)`, BA:54).** Point "Pricing" at `#pricing`. Whether the gold button says "Get started", "See plans" or "Book a walkthrough" is owner question 7. In `app_page()` (BA:88), also rewrite `#pricing` to `/8-west-it-365/#pricing`; otherwise the seven app pages get a dead link that the validator will not catch. Add that href to analytics.js:336.
  3. **Order.** Move `{plans}` earlier, for example right after the suite tabs, or at least move the Trail promo below the plans (W-53).
  4. **FAQ band.** Retitle it, for example "Questions before you start?", and offer both "Get started" and "Request a walkthrough". Use one gold action per section.
  5. **Meta.** Add a price cue to the product meta description.
  6. **Leave `header(False)` byte-identical:** `signup_header()` and the home patch at BA:218 match it exactly.
- **Notes:** Two reviewers rated this high and one medium. Some suggested a "Plans" button beside the phone menu; that would crowd the header at 375px and below, so the hero link covers the first phone screen instead.
- **Reviewers:** msp (signup, layout, content).

#### W-04 · High · Trail: the Founding "Claim one" link, three section headings and the workflow copy are invisible
- **Pages / widths:** trail; all widths. Live now.
- **Evidence:**
  - Screenshots: `trail--desktop-01.png`, `trail--tablet-01.png`, `trail--phone-01.png`, `trail--phone-02.png`, `trail--desktop-02.png`.
  - Contrast measured from pixels:
    - "Claim one →", white on the cream bar: 1.02-1.06:1;
    - "36 places left": 1.49:1;
    - the story headings "Play the game", "Spot the problem" and "See the real workflow", white on white: about 1.1:1;
    - the workflow paragraph, #314863 on the navy panel: 1.08:1;
    - the tile captions: 1.8:1;
    - the footer copyright: 3.13:1.
  - Cause: `trail/index.html:32` loads `automation-theme.css`. Its `body:not(.westy-site)` rule (lines 15-22) turns the page white and darkens `--muted-strong`, overriding the dark `.trail-page` background (styles.css:3582) that the Trail styles were written for: `.founding-bar a` is white (styles.css:1985), h2 is white (:258), and the captions use the muted colour (:3825, :3876). The link to that stylesheet was added in 6ed8197 (Sept 18).
  - report.json counts "Claim one" as visible because it only checks position. The live files are byte-identical.
- **Problem:** The campaign page's only in-body signup link cannot be seen. On tablets and phones the header "Get started" is inside the menu, so nothing visible says "sign up". The page looks half broken.
- **Fix:** pick one of two approaches.
  - **Restore the dark design** the Trail styles expect: change line 15 of automation-theme.css to `body:not(.westy-site):not(.trail-page)`. Only Trail has that class, and the theme's header, footer, focus and no-JS menu rules still apply.
  - **Keep the white page** with scoped overrides:
    - `.trail-page .trail-story-step h2{color:#10233f}`
    - `.trail-page .trail-workflow-panel{--muted-strong:#d5e2f5}`
    - `.trail-page .founding-bar a{color:#082a59;text-decoration:underline}`
    - `.trail-page .founding-count{color:#7a4f00}`

  Either way, bump `?v=` on trail/index.html:32 only (CSS is served no-cache anyway); do not change BA:243, which is pricing's link. Nothing in the generator, tests or analytics is affected. Before making "36 places left" readable, settle W-19, because the count may be wrong.
- **Notes:** Reviewers split three high and three medium. The medium votes pointed out that the desktop header "Get started" (same URL) stays visible, and that nothing on 8westit.com links to `/trail/` (the live game does). It stays high because the defect is live and hides the only visible signup link on phones.
- **Reviewers:** msp (signup, layout, a11y, content, perf), consistency.

#### W-05 · High · Services, service area, privacy and the blog: headings, card titles, article links and secondary buttons are white on white
- **Pages / widths:** services, service-area, privacy, the blog index and all 10 posts; all widths. Live now.
- **Evidence:**
  - **Headings:** every h2 and h3 in the light sections is #fff on #fff or #f5f8fb (1.00-1.07:1). That includes:
    - "Help with the things that actually break.";
    - the four service card titles (Managed IT support, Microsoft 365, Wi-Fi and networks, Security basics);
    - "When a customer sends you a security questionnaire." and the timeline steps;
    - "Ready to clean up the IT situation?";
    - every privacy section and card title.
    Screenshots: `services--desktop-02/03/04.png`, `service-area--desktop-02.png`, `privacy--desktop-02.png`, `services--phone-03.png`.
  - **Blog index:** each card's only link to its post is the white title (`blog--desktop-02.png`), and the two posts without a cover image show no title at all.
  - **Blog posts (checked on the live site):** the title area is light grey, so the white H1 is about 1.7:1. Body subheadings and the sidebar heading are white on bone, and "More practical IT notes." is about 2.2:1.
  - **Invisible buttons:**
    - "Email us" and "Email 8 West IT", at 1.06:1. This is the only action in the contact card that every "Get in touch" button leads to.
    - privacy's "Review analytics preferences", at 1.00:1: the blank gap in `privacy--desktop-02.png`. It is the site's only control for changing a stored consent choice, and the prompt's privacy link points straight at it.
    - the blog hero's "Explore Services", and "Schedule a Consultation" on every post.
  - **Contact box:** a grey slab (#99a0a9) with grey labels at 2.29:1 and pale-cyan links at 1.70:1.
  - **Cause:**
    - styles.css, written for the old dark theme, hard-codes white for h1-h3 (:250-270), `.blog-card h2 a` (:1318) and `.button-secondary` (:311-315).
    - `automation-theme.css:60-68` turns the sections white or bone but recolours only `.blog-hero h1`, and line 59 forces secondary buttons white.
    - Its comment at :69 says post headers stay navy, which is not true.
    The live CSS is identical.
- **Problem:** Four pages and ten posts look broken: blank gaps under eyebrows, cards without titles, a blog index with no visible way into any article, a contact card with an invisible button, and a privacy page whose promised consent control cannot be found.
- **Fix:** one CSS patch in `automation-theme.css`, with every rule prefixed `body:not(.westy-site)` so pricing is untouched.
  - **Headings:** set h2 and h3 inside `.services, .approach, .contact, .blog-listing, .blog-post-body, .blog-related` to `var(--auto-ink)`.
  - **Blog titles:** `.blog-card h2 a` in ink, with a #164c77 hover and focus colour.
  - **Secondary buttons:** inside `.contact-card, .services, .blog-hero, .blog-post-aside`, navy text with a border of at least 3:1 (#7a8ba0 or #53647b).
  - **Contact box:** `.contact-details` on a white background with #164c77 links.
  - **Post headers:** make `.blog-post-hero` navy, as the existing comment intends, with light chip text.
  - **Related posts:** `.blog-related` on bone or white.

  Keep line 59 as it is: the secondary buttons on the navy heroes and the consent prompt's "Decline analytics" need it, and the prompt is attached to body, outside these sections. No markup, generator, test or analytics change is needed, and CSS is served no-cache, so no `?v=` bump is required. Re-check all four pages and one post at all three widths.
- **Notes:** Some reviewers proposed scoping to `.privacy-content`; no page uses that class. The "hidden text" SEO concern is overstated: the real harm is legibility and trust.
- **Reviewers:** info (layout, a11y, content, perf), consistency.

### Medium

#### W-06 · Medium · Business signup: the only Start button is below the first screen on desktop and phone, and the hero never says "free trial"
- **Pages / widths:** business-signup (desktop, phone; on tablet the button shows at y=930); family-signup on phone (5-PC button).
- **Evidence:**
  - **Button position:** "Start business free trial", the page's one ID link, sits at y=926 against a 900px screen and y=978 against 844px.
  - **First screen:** desktop shows the header and "← Compare plans"; the phone first screen has only the logo, the menu button and "← Compare plans".
  - **Wasted space:** the hero band runs from y=96 to 582. It has about 115px of blank navy under the lead and an empty right 40% (`business-signup--desktop-01.png`, `business-signup--phone-01.png`). The button first appears in the -02 shots.
  - **Cause:**
    - `.signup-intro{padding:68px 0 96px}` (signup.css:5; 44px/72px on phones at :9) is sized for the family page's -42px card overlap, which the business page does not use;
    - `.signup-layout{padding:42px 0 64px}` (:7) adds more space;
    - the link is the last item in a card that opens with two terms paragraphs (tools/automation/business-trial.html).
  - **No trial mention:** the hero states $29 in a sentence but never says "free trial"; "7 days free" is only a small eyebrow inside the card. On a 1366x768 laptop the button is about 160-280px below the fold.
  - **Family on phone:** the 2-PC button straddles the fold (y=808-858) and the 5-PC button is at y=1187 (`family-signup--phone-02.png`).
- **Problem:** On the last on-site step, the one action needs a scroll. On a phone the only link in the first screen goes backwards.
- **Fix:**
  1. In business-trial.html, give the hero a second class (for example `signup-intro signup-intro-plan`). Then do one of two things:
     - move the single anchor into the hero after the lead, followed by the approved line "Minimum 3 paid employees ($87/month). Payment method required. First bill on day 8 unless canceled." (styled like `.trial-intro-note`, not as a bare `p`);
     - or reorder the card so the button comes right after the "$87/month" line, with the payment and renewal paragraph directly under it.
     Either way, keep exactly one `customer-signup.php` link with the URL unchanged (the test needs exactly one).
  2. Trim the padding with a two-class selector: `.signup-intro.signup-intro-plan{padding:48px 0 64px}`, and 32px/56px at 760px and below. Do not edit the shared `.signup-intro` rule: the family page's overlap, `/start-here/` and pricing depend on it. A single-class rule would lose, as `.trial-intro` already does.
  3. Put "7 days free" in the hero eyebrow.
  4. Re-render at 1440x900, 1366x768, 820x1180 and 390x844, with the prompt open and closed. Reviewers estimate the button's bottom edge at about y=530-750 depending on the option.
- **Notes:** Reviewers rated this medium; one said high. The payment terms are in the first screen only when the analytics prompt is closed.
- **Reviewers:** decision (signup, layout, content), consistency.

#### W-07 · Medium · Pricing: no price or plan button in the first screen on desktop and phone; two headline blocks come first; "Plans & pricing" lands on the hero
- **Pages / widths:** pricing (desktop and phone; tablet shows both prices but no button). `/start-here/` stacks the same heading (W-01).
- **Evidence:**
  - First-screen links: header links only on desktop; the logo and menu button on tablet and phone.
  - The hero ends at y≈482 on desktop. Then comes the shared heading block: eyebrow "One less thing to worry about", a 54px H2 against the 64px H1, and a paragraph. Cards start at y≈845 (`pricing--desktop-01.png`, `pricing--phone-01.png`).
  - First price at about y=1000 (desktop) and 941 (phone). "Choose business" and "Choose family" sit at y=1373 / 1356 / 1353, and on phones "Choose family" is at 2046 (`pricing--desktop-02.png`, `pricing--phone-02.png`).
  - Each card's button comes last, after a 4-item list (`margin-top:auto`, signup.css:2).
  - `id="customer-plans"` is on the hero (BA:247), so the customer pages' "Plans & pricing" and pricing's own "Customer plans" both land on the hero.
- **Problem:** The page the nav calls "Plans & pricing" opens with two taglines. It takes about one screen of scrolling to reach the first price and button, and on a phone the family button is 2.4 screens down.
- **Fix:**
  1. Hide the shared heading on pricing (and on `/start-here/`). Use the compact template variant from W-01, or a pricing-scoped rule that applies the `.au-sr-only` declarations to `.product-pricing .trial-heading`. Keep `#packages-title` so `aria-labelledby` still works.
  2. Cut the 88px section padding to about 40px (24px at 760px and below) using `.signup-intro + .trial-packages`. That selector matches pricing and `/start-here/` but not home.
  3. On phones (760px and below), move each card's button under its price with flex `order`. Each card has one link, so keyboard order does not change.
  4. Make "Plans & pricing" and "Customer plans" land on the cards: move `id="customer-plans"` from the hero to pricing's copy of the packages section, replacing `id="packages"` there only (nothing on pricing links to `#packages`). Analytics does not count `/pricing.html#customer-plans` today (W-51).
  5. Regenerate. The four `signup.php` links are not touched. Do not pull the cards up with a negative margin unless the section also gets `display:flow-root`, or the light background slides over the hero.
- **Notes:** "No price at any width" in some reports is wrong for tablet. The scroll to the first button is about 520-560px, not 1,000px.
- **Reviewers:** decision (signup, layout, content), consistency.

#### W-08 · Medium · Phone and tablet header: the only persistent "Free Trial" button is hidden in the menu, the open menu stays over the page, and the collapse waits for script.js
- **Pages / widths:** home, free-trial, business-signup, family-signup; pricing (menu behaviour); tablet and phone.
- **Evidence:**
  - **Hidden button:** automation.css:245-253 hides `.site-nav` at 900px and below once `.nav-ready` is set. The header is sticky (styles.css:114), so only the logo and menu button stay in view, and the menu lists "Free Trial" last (`home--phone-menu-open.png`, `free-trial--phone-menu-open.png`). At 820px there is room for it: the 154px logo plus ~470px of links fit the 764px content width (`home--tablet-01.png`).
  - **Gaps:** on a home phone visit there is no signup control between "Choose family" (y=2741) and the closing band (y=6705). On `/start-here/` there is none after y=2128.
  - **Menu stays open:** an open menu makes the header 329-353px tall and stays pinned while scrolling, because script.js closes it only on a link click, Escape, an outside click or a resize past 901px.
  - **Pricing, 700px and below:** the open menu is a 480px floating overlay. After tabbing past its last link, focus lands on "Choose business" hidden underneath it (WCAG 2.4.11; `pricing--phone-menu-open.png`).
  - **Link sizes:** menu links are 16px on home but 13.6px on the signup pages (signup.css:9 is scoped to `.business-home`).
  - **Collapse depends on script.js:** until `.nav-ready` is added, the menu shows stacked in the page and the header is 329px instead of 86px. With script.js delayed 1.5s, the simulated layout shift was 0.27-0.29; in live runs the script won the race by only 1-21ms. automation-theme.css:97-107 has the same pattern.
  - **Unused fix:** styles.css:2771-2840 still holds a phone `.action-bar` that was meant to solve this but is used nowhere (W-64).
- **Problem:** Phone and tablet visitors who decide halfway down the page have nothing to press unless they scroll back up or open the menu.
- **Fix:**
  1. **Keep Free Trial in the header row at 900px and below.** Either:
     - in `signup_header()` (BA:164-169), add a compact `au-button au-nav-cta` before the toggle and hide the menu's duplicate when `.nav-ready` is set (so no-JS visitors still see one);
     - or, CSS only, show the nav with just its `.au-button` while the menu is closed.
     Check 320, 360 and 390px for overflow, and never crop the logo. On `/start-here/`, point it at `#packages` (W-01).
  2. **Close the menu when focus leaves it:** in script.js, on `focusout` with `relatedTarget` outside the nav and toggle. Also cap its height with `max-height:calc(100vh - 86px);overflow:auto`.
  3. **Make the collapsed menu the default at 900px and below.** Either add an `html.js` class in the head from shell() and signup_page() and key the rules on it (keep the `.nav-ready` rules as fallback), or use `@media (scripting: enabled)`. Check that a no-JS load still shows the links.
  4. **Link size:** apply the 1rem menu link size to `.signup-page` too.
  5. **Regenerate:** automation.css, signup.css and script.js are hashed.
- **Reviewers:** entry (signup, layout, perf), decision (a11y).

#### W-09 · Medium · Business and family pages: the gold header "Free Trial" sends visitors back to the chooser
- **Pages / widths:** business-signup and family-signup (W-01 covers the same button on `/start-here/`). Desktop: on tablet and phone the button is inside the menu.
- **Evidence:**
  - The header link is `a.au-button href="/start-here/"`, labelled "Free Trial" (business-signup/index.html:9, family-signup/index.html:9, from `signup_header()` BA:164-169).
  - On the business page at desktop width it is the only gold button in the first screen; "Start business free trial" is at y=926 (`business-signup--desktop-01.png`).
  - `/start-here/` shows the same two cards, whose buttons lead straight back to these pages.
  - "Free Trial" and "Start business free trial" are near-identical labels with different destinations.
  - On the family page at desktop width it competes with the two Start buttons (`family-signup--desktop-01.png`).
- **Problem:** On the last page before 8 West ID, clicking the most prominent button sends the visitor in a circle.
- **Fix:**
  - **Preferred, CSS only:** draw the header button as a light outline on the signup pages: `.signup-page .site-nav .au-button{background:transparent;color:#fff;border-color:#ffffff59}` in signup.css, plus a hover state. This also tames `/start-here/`.
    - A plain `au-outline-light` class is not enough: `.automation-site .site-nav .au-button` (automation.css:45) sets navy text, which would put navy on navy.
    - Keep the label and URL, then regenerate.
  - **Alternative:** point the button at the page's own plan anchor (business `#trial`, family `#plans`) with a route-specific swap in `signup_page()`. Do not edit `signup_header()`: home matches it by exact string.
- **Reviewers:** decision (signup, layout, content).

#### W-10 · Medium · Family page: the payment-method and day-8 terms sit a screen below the "Start free trial" buttons
- **Pages / widths:** family-signup, all widths; the pricing cards to a lesser degree.
- **Evidence:**
  - **Buttons:** both Start buttons are at y=806 on desktop; on phone they are at 808 and 1187. Each card carries only a filler line: "Computer care for a smaller household setup." and "More covered computers under one household plan." (`family-signup--desktop-01.png`, `family-signup--phone-01.png`). The hero never mentions the trial or payment.
  - **Terms:** "Seven free days. Clear terms before you begin." and "Payment method required at signup. First billing is on day 8…" start at about y=1150 on desktop (`family-signup--desktop-02.png`) and y=1633-1740 on phone (`family-signup--phone-03.png`), after the "Your household. Your own accounts." section. The terms title is a 17.6px `<strong>` between two 29px H2s.
  - **Contrast with other pages:** the business page, home, `/start-here/` and pricing all keep these terms beside their buttons.
- **Problem:** Households can press "Start free trial" before learning that a card is required and billing starts on day 8.
- **Fix:**
  1. In tools/automation/family-signup.html, add the approved line "Payment method required. First bill on day 8 unless canceled." under the hero paragraph (the same string as the `/start-here/` `.trial-intro-note`), and put "7 days free" in the eyebrow.
  2. Move the `.trial-terms` block directly under the two cards, as pricing does.
  3. Replace the card filler with approved facts, such as the PC count (W-43).
  4. Keep the longer terms text, and add no totals or dates.
  5. Make the terms title a real heading (W-63), then regenerate.
- **Notes:** The pricing part of the original reports was weaker: pricing states the terms in its hero and directly under the cards.
- **Reviewers:** decision (signup, layout, content).

#### W-11 · Medium · Home hero: "Free Trial" adds a page that repeats the cards, "Compare plans" reaches the same cards, and no price is near the buttons
- **Pages / widths:** home (and free-trial as the destination); all widths.
- **Evidence:**
  - **Three entries, one chooser:** the hero "Free Trial" goes to `/start-here/` (index.html:11, BA:219), "Compare plans" goes to `#packages`, and the header "Plans & pricing" goes to `/pricing.html#customer-plans`. All three show the same packages and FAQ blocks, byte for byte.
  - **Clicks:** reaching ID takes 3 clicks through the hero but 2 through the cards (W-01 covers the destination page).
  - **No price near the buttons:** the first price is at y≈1182 on desktop and 1586 on phone (`home--desktop-02.png`, `home--phone-02.png`). The hero note "Payment method required. First bill on day 8 unless canceled." implies a 7-day trial without saying so.
  - **Many names:** the same chooser is called Free Trial, Compare plans, Plans & pricing and Pricing.
- **Problem:** Visitors cannot tell what "Free Trial" does that "Compare plans" does not, and the primary button costs a page load plus a repeated pitch.
- **Fix:** two options; how long the route should be is owner question 2.
  - **Option A, audience buttons:** make the two hero actions "Small business" → `/business-signup/` and "Family" → `/family-signup/`, each with a price line, and turn "Compare plans" into a text link. The header and band "Free Trial" still go to `/start-here/`. This makes it 2 clicks to ID and adds no ID link.
    - Edit only the replacement text of the hero patches at BA:219, 223 and 224, and change 223 and 224 together: line 224's search string is the output of line 223, so changing one alone silently drops the hero note.
    - This changes the verification path written in docs/CUSTOMER_TRIAL_LAUNCH.md.
  - **Option B, one hero button:** keep "Free Trial" and relabel "Compare plans" as "See plans & prices".
    - Add a price line built from approved phrases: "Small Business Essentials from $87/month · FamilyCare from $39/month".
    - Change the hero note to the band's line "7 days free. Payment method required. First bill on day 8 unless canceled."
    - Rely on W-01 to make `/start-here/` open on the plan choice.
  - **Either way:** on phones, move the buttons above the lead (CSS `order` at 520px and below) so they clear the analytics prompt (W-02).
- **Reviewers:** entry (signup, content).

#### W-12 · Medium · No identity line or way to ask a question on the Free Trial page, the plan pages or the customer half of pricing; pricing's customer section ends without a button
- **Pages / widths:** free-trial, business-signup, family-signup, pricing; all widths.
- **Evidence:**
  - **No contact or identity on the signup pages:** start-here, business-signup and family-signup contain no "Veteran-owned", "San Diego", mailto, tel or `#contact` link. The approved identity line appears only in the home hero (BA:221).
  - **Pricing:** its only mailto is sales@ inside the MSP walkthrough form (pricing.html:139-141).
  - **Footers and home:** footers have no Contact or About link (BA:59). Home's only contact route is the consultation form at the very bottom, and nothing on home links to `#contact` since "Talk to our team" became "Free Trial".
  - **Pricing's customer section:** the customer FAQ runs straight into the dark MSP band with no closing customer button (`pricing--desktop-03.png`, `pricing--phone-04.png`).
  - **No alternative:** the business page says "Minimum 3 paid employees" with nothing for smaller teams.
- **Problem:** Someone about to give a payment method on another subdomain sees no who-and-where and no way to ask first.
- **Fix:**
  1. Add one quiet line under the buttons or cards on the Free Trial page, both plan pages and the customer half of pricing:
     - the approved identity line "Veteran-owned · Based in San Diego / East County · Serving North America";
     - plus a contact line such as "Questions before you start? info@8westit.com". Frank must approve the wording, because the plans exclude a human helpdesk. Mailto clicks already log contact_email_clicked.
  2. On pricing, add a closing customer row with the approved short terms and the two plan buttons, pointing to the plan pages, not `/start-here/`.
  3. Do not add "Fewer than 3 employees? Email us" without owner approval: it implies an exception to the 3-seat minimum.
  4. Putting "Serving North America" on pricing touches the open question about "North America" vs "worldwide" (section 5).
- **Reviewers:** entry (signup), decision (signup, content).

#### W-13 · Medium · Home closing band: the trial-terms line is 3.41:1 and the button's focus ring is 2.30:1
- **Pages / widths:** home; all widths.
- **Evidence:**
  - **Terms line:** "7 days free. Payment method required. First bill on day 8 unless canceled." renders #536478 on #f1b94f, which is 3.41:1 at 16px; AA needs 4.5:1 (`home--desktop-05.png`, `home--phone-08.png`). The cause is `.automation-site p{color:var(--au-muted)}` (automation.css:12), which beats the band's inherited navy; `.signup-band p` (signup.css:4) sets only a margin.
  - **Focus ring:** the band's navy "Free Trial" button gets the teal focus ring #078b92, which is 2.30:1 against the gold; 3:1 is needed.
  - Every other terms text on these pages measured 5.4-6.1:1.
- **Problem:** The billing terms beside the last button on the page are the hardest text on the page to read.
- **Fix:** In signup.css line 4:
  - set `.signup-band p{margin:0;color:#071b2c}` (9.8:1), or use the selector `.automation-site .signup-band p`;
  - add `.signup-band a:focus-visible{outline-color:#071b2c}`.
  Regenerate for the signup.css hash.
- **Reviewers:** entry (signup, layout, a11y), consistency.

#### W-14 · Medium · Pricing header overflows between 821 and about 975px, cutting off the "Free Trial" button
- **Pages / widths:** pricing, between 821 and 975px wide. That covers iPad Pro 11" portrait (834px), Surface portrait (912px) and half-screen windows. With WCAG 1.4.12 text-spacing settings, the problem reaches about 1,100px.
- **Evidence:**
  - **Cause:** above 820px the seven nav items and the button stay expanded; pricing collapses its menu only at 820px (automation-theme.css:96-108, styles.css:931-975; westy.css:1346 at 700px). The row needs about 980px: a 210px logo (branding-20260907.css:4), 16px gaps (signup.css:2) and `white-space:nowrap` (westy.css:135-163).
  - **How much is lost:** at 834px only "Free T" shows (34px cut off); at 912px only "Fre"; at 960px 9px is cut.
  - **No scroll:** `body{overflow-x:hidden}` (styles.css:60) hides the overflow, so the cut-off part cannot be scrolled to. One report said it adds sideways scroll; its own check corrected that.
  - **Text spacing:** with WCAG text-spacing overrides, "Free Trial" is fully off-screen from 821 to 1000px and "MSP sign in" is clipped.
  - **Screenshots:** `pricing-header-830.png` and `pricing-textspacing-1024.png` in the scratchpad folder. The standard 820px and 1440px captures do not show it. Other pages fit at these widths.
- **Problem:** On common tablet widths, the main plan page's header button cannot be reached.
- **Fix:** In westy.css (unversioned and loaded only by pricing), choose one; reviewers tested both with nothing clipped:
  - **Collapse earlier:** copy the 700px-and-below dropdown rules into `@media(max-width:1023px)`. Use `top:100%` because this header is 84px tall, reset the floating-panel border and corner radius inherited from styles.css, and move the no-JS fallback too.
  - **Let it wrap:** `height:auto;min-height:84px` on the header, `flex-wrap:wrap` on the nav, `white-space:normal` on its links.

  Keep both sign-in links. The longer-term fix is the shared header (W-23).
- **Reviewers:** decision (a11y), consistency.

#### W-15 · Medium · Every MSP "Pricing" link opens the customer-first pricing page
- **Pages / widths:** it365, the seven app pages and trail; all widths. Plenipo's footer has the same link, but Plenipo is not an MSP page.
- **Evidence:**
  - **Where the links are:** all point to plain `/pricing.html`:
    - the 365 header and footer (BA:54, :59);
    - the app pages (BA:88-89);
    - 365's "Compare what's included" (tools/automation/plans.html:30) and "View current pricing" (BA:163);
    - trail/index.html:66 and :193;
    - the blog footer's "365 pricing" (tools/blog-admin/lib/blog-core.js:386).
  - **Where they land:** pricing.html opens with "Small businesses & families · Pick your people" and a gold Free Trial button (`pricing--desktop-01.png`). MSP plans start at `#msp-plans`, about 2,320px down on desktop and 3,320px on phone, with "Get started" at y=3300 and 4049. On desktop the pricing header shows an "MSP plans" link (one extra click); on phones it is inside the menu.
  - **Already on the page:** the 365 page has its own plan cards at `#pricing`.
  - **Analytics:** analytics.js:336 counts only the exact hrefs `/pricing.html`, `pricing.html` and `#pricing`.
- **Problem:** An MSP who clicks "Pricing" lands on a page for a different audience, whose only gold button starts the customer trial.
- **Fix:**
  1. Point each link at the MSP plans:
     - on 365, the header "Pricing" goes to `#pricing` (W-03);
     - on the app pages, Trail and the blog footer, use `/pricing.html#msp-plans` or `/8-west-it-365/#pricing`;
     - point "Compare what's included" at `/pricing.html#msp-plans`, because the MSP cards on pricing list what each plan includes.
  2. Change the footer links where each MSP page builds its footer (shell() for product pages, and app_page() including its exact-string replace at BA:89), not inside the shared `footer()`.
  3. Add the new hrefs to analytics.js:336 so pricing_link_clicked still fires. It is the same event, so no test or privacy-page change is needed.
  4. Caution: `#msp-plans` exists only because of the str.replace at BA:249. `/pricing.html#pricing` uses an id that is in the template itself, so it is the sturdier choice.
- **Notes:** Reviewers rated this medium; one said high.
- **Reviewers:** msp (signup, content), consistency.

#### W-16 · Medium · MSP plans at the point of choice: the 365 cards show no inclusions, and no page gives MSP billing terms or what happens after "Get started"
- **Pages / widths:** it365 (cards) and pricing (terms); all widths.
- **Evidence:**
  - **365 cards:** each shows a name, price, "/ tech / month", one line ("For early adopters", "For independent technicians", "For growing support teams", "For a closer working relationship") and an identical "Get started" button (tools/automation/plans.html:8-27; `it365--desktop-06.png`, `it365--phone-09.png`). The button text is 12px on phones.
  - **Inclusions:** what each plan includes exists only in tools/automation/pricing-page.html:56-90, shown on pricing.html.
  - **Terms:** the only MSP terms are "USD per technician per month. No setup fee. Cancel anytime. Plan availability is confirmed at signup.", at 12px (11px on pricing at phone widths).
  - **Dropped FAQ:** the old answer "How does setup work? Create your MSP workspace through 8 West ID, verify your email and choose a plan…" (pricing-page.html:101-104) is replaced by the generator (BA:242) and never ships.
  - **Missing facts:** no page says whether there is a trial, whether a card is needed, or when billing starts.
- **Problem:** Choosing a plan means leaving the page, and MSPs are sent to a checkout on another domain with no preview of what it will ask or charge.
- **Fix:**
  1. **Inclusions on 365:** copy the four bullet lists from pricing-page.html:56-90 into plans.html. Add scoped list styles in automation.css under `.automation-site .wy-plan ul`; that selector cannot reach pricing's MSP cards. At 650px and below, stack the plans in one column and raise the button text to about .86rem.
  2. **Terms and next step:** get the MSP terms from the ID technical lead: what signup asks for, whether there is a trial, whether payment is taken at signup, when the first charge happens, and how to cancel. Then:
     - add a "How does setup work?" FAQ in content.json, which feeds 365, pricing and both FAQPage blocks;
     - add a plain "After you click Get started" note, with no link, under both plan grids. Pricing must keep exactly four `signup.php` links, in order.
     Do not reuse the old "What is included in my plan?" answer: it lists Cloudline and the Control Panel as included, which contradicts current availability copy.
  3. **Fine print:** make it readable, for example `.wy-pricing .wy-fine-print{font-size:.88rem}`.
  4. **"Cancel anytime":** it also appears on 365; changing it is owner question 5.
- **Reviewers:** msp (signup, content), decision (signup).

#### W-17 · Medium · Pricing serves two audiences with no fork: MSP items lead the nav, half the page is MSP, and the MSP sections are not labelled
- **Pages / widths:** pricing; all widths.
- **Evidence:**
  - **Nav:** pricing.html:35 reads See it work, The suite, Customer plans, MSP plans, Customer sign in, MSP sign in, Free Trial. The first two open the 365 demo and suite (`pricing--phone-menu-open.png`).
  - **Fork:** the top of the page is customer-only. The only pointer to MSP plans is the "MSP plans" nav item, which is inside the menu on tablet and phone. MSP content starts 53-56% of the way down.
  - **Unlabelled MSP sections:**
    - the second FAQ is headed only "A few things worth knowing." and holds MSP-only answers (pilot, roadmap, Safeharbor, Coastmark);
    - the only form is "Tell us about your MSP".
  - **Mixed signals:**
    - the MSP bullets "Email support", "Priority support" and "A direct line to the team" sit on a page that tells customers their plans are not a human helpdesk;
    - "MSP plans: you pay per tech. The computers are free." sits under per-PC customer prices.
  - **Source:** the old MSP template with a customer section injected at BA:247.
- **Problem:** MSP buyers see a customer-only first screen, and customers who keep scrolling meet pilot and roadmap answers and an MSP form.
- **Fix:**
  1. **Fork line:** in the hero string at BA:247, add for example `<p>Run an MSP? <a href="#msp-plans">See per-technician plans</a></p>`. It fires no analytics event, and the validator skips `#` links.
  2. **Labels:** in pricing-page.html, label the MSP FAQ and form headings, for example "MSP questions: …" and "MSP walkthrough: …".
  3. **Nav:** trim it to Customer plans, MSP plans, For MSPs, Customer sign in, MSP sign in, Free Trial, keeping both sign-in labels. "See it work" comes from a page-wide replace at BA:243.
  4. **Check:** re-verify the exact-string patches at BA:247-251, and that the four `signup.php` links stay in order.
- **Reviewers:** decision (signup, content).

#### W-18 · Medium · App pages: no route to plans or signup, a gold hero button that only scrolls, and access copy that says signup is closed
- **Pages / widths:** milepost, safeharbor, coastmark, logbook, cloudline, control-panel, id; all widths.
- **Evidence:**
  - **Buttons** (BA:98-102; `milepost--desktop-01.png`, `milepost--phone-01.png`, `milepost--desktop-03.png`):
    - the gold hero button "Explore <App>" only scrolls to `#capabilities`, the next section;
    - the outlined "Book a walkthrough" goes to `/8-west-it-365/#contact`, and the header also has a gold "Book a walkthrough";
    - the closing band offers only "Book a walkthrough".
  - **No plans route:** none of the seven pages has a price, a plan or a `signup.php` link, and "Pricing" goes to the customer-first page (W-15). On six of the seven, the word "MSP" first appears in the closing eyebrow.
  - **Access copy:**
    - The 8 West ID card says "Access is for invited and provisioned organizations. Public self-service signup for these app pages is not available." (app-pages.json:14; `id--desktop-02.png`).
    - Under every app link it says "This link opens the application, not a public signup." (BA:100).
    - Coastmark says "public registration is not open here".
    - Yet 365's "Get started" goes to `id.8westit.com/signup.php`, a public form (checked live).
  - **Analytics:** walkthrough clicks to `/8-west-it-365/#contact` are not counted (W-51).
- **Problem:** Searchers who land on an app page see no price and no route to a plan, and the page about the signup service says nobody can sign up.
- **Fix:**
  1. **Hero:** in app_page(), make "See 8 West IT 365 plans" (→ `/8-west-it-365/#pricing`) and "Book a walkthrough" the two hero actions, and turn "Explore X" into a text link.
  2. **Closing band:** use the same pair, plus the existing proof sentence and "Prefer email? sales@8westit.com".
  3. **Per-app choice:** add optional `access_start` and `plan_cta` fields to app-pages.json, so invitation-only apps (Cloudline, Control Panel) can keep the walkthrough as the main button.
  4. **8 West ID wording:** reword the availability sentence, with the ID lead's approval, for example "New MSP teams create their 8 West IT 365 workspace in 8 West ID when they choose a plan. Each app is then enabled for your organization under its own rollout." Replace "not a public signup" with neutral wording.
  5. **Analytics:** add `/8-west-it-365/#contact` and `/8-west-it-365/#pricing` to analytics.js:296 and :336, then regenerate.
- **Notes:** The app pages were built as discovery pages on purpose, with 365 as the MSP entry point; a test removed in #39 banned "offers" and "checkout" on them. Which apps may show a plans route is owner question 8.
- **Reviewers:** msp (signup, layout, content).

#### W-19 · Medium · Trail: no visible signup on phones and tablets, no closing call to action, never says it is for MSPs, and an unverified "36 places left"
- **Pages / widths:** trail; all widths (the missing signup button matters mainly on tablet and phone).
- **Evidence:**
  - **Header and hero:** on phone and tablet the header shows "Play" and the menu button. "Sign in" and "Get started" are inside the menu (styles.css:3912-3965; report.json marks them visible:false). The hero's "HIT THE ROAD" opens the game, and "See what 8 West IT 365 does" jumps down the same page.
  - **Ending:** the workflow strip (index.html:144-179) has no link, and the footer has five links and no sign-in (`trail--phone-03.png`).
  - **Audience:** the page never says "MSP" or "technician"; the only hint is "per tech".
  - **The bar** (index.html:38-46) hard-codes "36 places left" and says "the Founding Crew price is $39 per tech, and it never goes up while you stay".
    - script.js:55-83 overwrites the count from assets/founding.json (remaining 36, updated 2026-08-10), and nothing updates that file.
    - DEPLOYMENT_MANIFEST.md:24-25 says the redesigned pages do not show this stale count.
    - A verifier saw ID's live signup page say "35 Founding Crew places left" on 2026-10-31.
    - If the file were set to 0, the bar would say "full" and still offer "Claim one".
- **Problem:** Campaign visitors on phones have no visible next step. The scarcity claim cannot be kept in step with ID, and the rule is to show no count unless it matches ID.
- **Fix:** trail/index.html is edited by hand.
  1. **Bar:** remove the count span and use approved copy: "Founding Crew: $39 per tech per month. Founding price while you stay. Unlimited endpoints, no minimum, no setup fee." Keep the one founding link, rename "Claim one" to "Get started →", and make it readable (W-04).
  2. **Audience:** add "For MSPs and IT support teams" to the kicker.
  3. **Closing band:** after the workflow strip, add "See plans and pricing" → `/8-west-it-365/#pricing` and "Request a walkthrough" → `/8-west-it-365/#contact`. Either add both hrefs to analytics.js or accept that they go uncounted.
  4. **Footer:** add "Sign in", labelled "MSP sign in".
  5. **Validator:** keep one h1, title and description.
  A live count needs ID to provide it (owner question 5).
- **Reviewers:** msp (signup, content), consistency.

#### W-20 · Medium · Home: four blocks for other audiences sit between the plans and the closing Free Trial band, two with the trial's gold buttons
- **Pages / widths:** home; all widths. The scrolling cost matters on tablet and phone; on desktop the sticky header button stays in view.
- **Evidence:**
  - **Order in index.html:** plans (12-17), FAQ (18-25), "Need a human support team?" (26), the old "Automation with people accountable" band (27), the MSP bridge (28), the Plenipo teaser (29-32), the closing band (33), then the consultation form. BA:216 and :230 insert Plenipo and the band before `#contact`.
  - **Distance:** the FAQ ends at y≈2532 (desktop) and ≈4088 (phone); the band starts at 4202-4261 (desktop) and 6520-6705 (phone).
  - **Gold:** "Explore Plenipo" (plenipo-feature.html) and the full-width "Request a consultation" (index.html:48) use the same gold as "Choose business" and "Choose family", while the band's own Free Trial button is navy (signup.css:4).
  - **Alignment:** the Plenipo block is centred in a 934px grid starting at x=253/547, while every other section starts at x=130 (plenipo.css:3; `home--desktop-05.png`).
  - **Missing caveat:** the Plenipo teaser does not say it is a separate product that needs the visitor's own AI accounts; the `/plenipo/` page does.
  - **Docs disagree** on what home is for: README.md:10 vs docs/PRODUCT_STRATEGY_STATUS.md:79-80 and ops/SUPPORT_ENROLLMENT.md:3.
- **Problem:** On a phone, a visitor who finishes the FAQ ready to start must scroll past three or four other offers to reach the next trial prompt, and gold no longer means "start the trial".
- **Fix:**
  1. In build(), insert the signup band directly after the FAQ: define `band` before the line-226 replace and drop the insertion at 229-230.
  2. Order the rest as managed services, then the MSP bridge (keep its small coastal-woody mark), then Plenipo.
  3. Make "Explore Plenipo" `au-button au-outline` or a text link, label its eyebrow "Separate product: Plenipo", and add the `/plenipo/` line about using your own AI accounts.
  4. Give the consultation submit button a non-gold style scoped to home, because contact() is shared with the 365 walkthrough form.
  5. Align the Plenipo grid left (`justify-content:start`).
  6. Keep the ids `#services`, `#platform`, `#plenipo` and `#contact`, and re-check that every home str.replace still matches.
  Whether Plenipo belongs on home at all is an owner call.
- **Reviewers:** entry (signup, layout, content).

#### W-21 · Medium · Home: leftover managed-IT content blurs what the $29 and $39 plans include
- **Pages / widths:** home; all widths.
- **Evidence:**
  - **The band:** "Automation with people accountable. … Our team reviews the next step and follows the result.", with the steps "See the issue / Review the next step / Track the outcome" (index.html:27; BA:134, never patched; `home--desktop-04.png`, `home--phone-06.png`). It comes right after "Need a human support team?" and two sections after the terms and FAQ that say "not a human helpdesk".
  - **Hero chips:** "Monitor / Review / Resolve", with the caption "Illustrative service journey" beside Westy (BA:132). This is the old managed-IT hero's wording, and Westy is meant to advise, not resolve.
  - **"Your selection" box** (index.html:26; automation.js:37 only copies the active tab's label into it): it has no action, leaves half the section empty on desktop and adds a 143px block on phones.
  - **Other links into it:** `/plenipo/`'s "How it works" link goes to `/#how`, which lands on this band. The live site shows the same content.
- **Problem:** Readers can take "our team reviews" as part of plans that the docs say include no human helpdesk.
- **Fix:**
  1. Remove the `#how` band from home() (BA:134), or keep it only inside the clearly labelled managed-services section.
  2. Move the `/start-here/` steps ("From your plan to your PCs", `id="how"`) into a shared partial and place it between the plans and the FAQ on home. Keeping the id keeps `/#how` working.
  3. Reword or remove the chips (W-46).
  4. Remove "Your selection", or give it an action; automation.js copes if it is removed.
  5. Keep the alt text "Westy welcoming your team": BA:225 replaces that exact string.
- **Notes:** It is medium, not high as one reviewer said, because the band never says the plans include a team and it sits after the no-helpdesk statement.
- **Reviewers:** entry (content, layout).

#### W-22 · Medium · Services, service area, privacy, 404 and blog have no route to the trial or plans, and the services page never says how managed IT relates to the plans
- **Pages / widths:** services, service-area, privacy, 404, blog and its posts, signin; all widths.
- **Evidence:**
  - **Links:** in report.json the only account link on these pages is "Sign in" → id.8westit.com, and none links to `/start-here/`, `/business-signup/` or `/family-signup/`.
  - **Headers:**
    - services, service-area, privacy and 404: Services, Service area, 8 West IT 365, Blog, Sign in, Get in touch (services.html:82-89 and the same lines on the others);
    - blog: the same, ending in "Get IT support" → `/#contact` instead of a sign-in link (blog-core.js:346-369).
  - **Footers:** have "Pricing" (the blog calls it "365 pricing").
  - **Services page:** the home FAQ calls managed services "a separate service arrangement" and links to `/services.html`, but services.html never mentions the plans, the trial or Westy. services.html:241 still shows the old "Start here" label above an email-only card.
  - **404 page:** offers only "Back to the homepage" (`/index.html`) and "What we do".
- **Problem:** Services and service area are search landing pages for exactly the small businesses the $29 plan targets. Their visitors reach the trial only through the footer or the logo, two or more clicks away, and never learn that the two offers are different.
- **Fix:**
  1. **Header:** give these pages the customer header: Plans & pricing → `/pricing.html`, Services, For MSPs, Blog, Customer sign in, and a gold "Free Trial" → `/start-here/` (see W-23).
  2. **Services page:** add a short two-path block under the hero:
     - "Managed IT team (arranged separately)" → Talk to us;
     - "AI computer-care plans for small businesses and families" → Free Trial / Compare plans, with the approved sentence that the plans include no human helpdesk or Microsoft 365 licenses, and the short terms line beside the trial button.
     Keep "Get in touch" as the main hero action, because the page sells managed services. Rename the "Start here" eyebrow to "Contact" or "Talk to us".
  3. **404:** add Free Trial and Plans & pricing, and point the logo at `/`.
  4. **signin.html:** leave its MSP header alone (W-68).
  5. **Blog:** regenerate it with the blog tool.
  6. **Timing:** ship with the launch, because these links advertise held pages.
- **Notes:** "No route" in some reports overstates it: the logo and the footer Pricing link reach the trial in two clicks.
- **Reviewers:** info (layout, content, perf), entry (content), consistency.

#### W-23 · Medium · No shared header or footer: five header variants, four footers and three phone-menu patterns; Plenipo still has the pre-redesign home header
- **Pages / widths:** all pages.
- **Evidence:**
  - **Headers:**

    | Page family | Links | Frame |
    |---|---|---|
    | Customer (home, start-here, business, family) | Plans & pricing, Customer sign in, For MSPs, Free Trial | 97px tall, 182px logo, 13.6px nav, flat 7px gold button |
    | Pricing | See it work, The suite, Customer plans, MSP plans, Customer sign in, MSP sign in, Free Trial | 84px, 210x78 logo at x=80 while content starts at x=130 (1280px container), gradient 10px button |
    | Legacy (services, service-area, privacy, 404) | Services, Service area, 8 West IT 365, Blog, Sign in, Get in touch | 85px, 210px logo, 15.2px bold nav, pill "Sign in", glowing 12px button |
    | Blog | same as legacy, but no Sign in, and "Get IT support" | same as legacy |
    | Sign-in page and Trail | How it works, What you get, … Get started → `signup.php?plan=founding` | legacy style |
    | 365 and app pages | See it work, The suite, Pricing, Sign in, Book a walkthrough | customer style |
    | Plenipo | Services, How it works, For MSPs, Talk to our team (BA:64 uses the old `header()`, whose links now land on home's managed-IT sections) | customer style |

    Even home and the signup pages differ: a 20px vs 24px nav gap and a 145px vs 129px button (signup.css:1 vs :7).
  - **Footers:**
    - `.au-footer`: 8 links at 12px with a divider;
    - pricing's `.wy-footer`: 6 links, no Pricing or 8 West IT 365, centred on phones;
    - legacy `.site-footer`: 7 links in one dotted line at 16px, including "San Diego IT services";
    - blog: "365 pricing";
    - Trail: 5 links and no sign-in.
  - **Phone menus:**
    - customer and app pages: an in-flow menu with a 40px toggle, 137px logo and 20px gutters;
    - pricing: an absolute full-width panel with a 46px toggle, 176px logo and 24px gutter;
    - legacy pages: a fixed floating card with 13px gutters.
    The menus collapse at 900, 820, 700 or 980px depending on the page.
  - **Trail** also puts a 1368px hero container under a 1180px header.
  - **Screenshots:** `home--desktop-01.png`, `pricing--desktop-01.png`, `services--desktop-01.png`, `trail--desktop-01.png`, `home--phone-menu-open.png`, `pricing--phone-menu-open.png`.
- **Problem:** Moving from home to pricing to services changes the header height, logo size and position, button shape, nav and footer, so the site reads as several sites. It is also why labels, sign-in links and the trial button differ from page to page (W-22, W-49, W-50).
- **Fix:**
  1. **One header and one footer** on the `.au-header`/`.au-footer` spec: 96px tall, 1180px container, 182px logo (137px at 650px and below), 20px gutters, in-flow 44px menu rows and an `.au-button` call to action.
  2. **Two link sets:**
     - customer: Plans & pricing, Customer sign in, For MSPs, Free Trial;
     - MSP: See it work, The suite, Pricing → MSP plans, MSP sign in, plus a main button chosen by the owner (question 7).
  3. **Where to change it:**
     - generate pricing's and Plenipo's headers from BA instead of their templates;
     - reuse the markup on the legacy pages, either by unscoping the `.automation-site .au-header` rules or by adding plain selectors. Do not add the `.automation-site` body class, which restyles page content;
     - change blog-core.js renderSiteHeader and renderSiteFooter.
  4. **Keep:** pricing's "MSP sign in" and an MSP plans link in its navigation. Keep `.site-header` on the header and add `site-footer` to footers, so analytics still records "primary_navigation" and "footer".
  5. **Exact-string traps:** `signup_header()` (BA:164-170), the home patch (BA:218) and `customer_signin_links()` (BA:171-174) match the `header()` and `footer()` markup exactly. Editing those strings silently drops the customer header or "Customer sign in" from home and the signup pages, and CI stays green. Re-check pricing's patches at BA:243-251 too.
- **Reviewers:** consistency (customer, msp), decision (layout), msp (layout, content), info (content).

#### W-24 · Medium · Inter loads on only 10 pages; elsewhere text falls back to the system font, and where it does load it blocks rendering and shifts the home hero
- **Pages / widths:** all widths. Inter is missing on free-trial, business-signup, family-signup, pricing, services, service-area, privacy, signin, 404, the blog and posts, trail and central. It loads on home, it365, plenipo and the seven app pages.
- **Evidence:**
  - **Where it loads:** only those 10 pages link fonts.googleapis.com (shell() BA:120, app_page() BA:93, plenipo-page.html:8). `signup_page()` (BA:191-200), pricing-page.html and the hand-written pages do not, and no CSS declares an Inter @font-face (styles.css:1-15 covers only Righteous and Barlow). Yet every stylesheet asks for Inter first (styles.css:53, automation.css:7, westy.css:9).
  - **Typeface change:** the click from home to `/start-here/` changes the font (`home--desktop-01.png` vs `free-trial--desktop-01.png`). The screenshots exaggerate how thin the fallback looks: the capture machine's fallback is light, while real visitors get bold Segoe UI, SF Pro or Roboto.
  - **Home cost:** the Google stylesheet is render-blocking and cross-origin. When Inter arrives, the H1 rewraps from 2 to 3 lines at 390px and moves the Free Trial button 69px; throttled runs on both the live site and a local copy measured a layout shift of 0.108.
  - **Consent:** the font request reaches Google before any consent choice. privacy.html does not mention fonts and says the Google tag makes no request before consent.
  - **Tracking:** letter-spacing tuned for Inter (-0.035 to -0.065em) behaves differently in the fallback fonts.
- **Problem:** The brand rule is "Inter for content and controls". Instead the funnel changes typeface at each click, and home pays for a blocking third-party request plus a layout shift.
- **Fix:**
  - **Preferred (owner question 6): self-host Inter.**
    1. Add one latin variable woff2 (SIL OFL, with its licence text beside it) under assets/ with a content-hashed name.
    2. Declare it once (`font-weight:400 800; font-display:swap`) with a metric-matched local fallback (`size-adjust`, `ascent-override`).
    3. Preload it from shell(), signup_page(), app_page(), plenipo-page.html and the pricing head; add it to the hand-written pages and blog-core.js.
    4. Remove the Google lines.
  - **Interim:** copy shell()'s preconnect and stylesheet lines into signup_page(), the pricing patch (BA:246) and the hand-written pages, and name Google Fonts in privacy.html.
  - **Either way:** re-check heading wraps and button widths once Inter loads; these pages were never captured with Inter. Regenerate.
- **Notes:** Reviewers rated this low to medium. It is medium here because it touches every funnel step and includes a measured layout shift.
- **Reviewers:** entry (signup, layout, a11y, content, perf), decision (layout, perf), msp (perf, layout), info (layout, perf), consistency.

#### W-25 · Medium · Home sends about 470 KB of first-screen images to a phone; the largest image takes about 3 s to appear on slow 4G
- **Pages / widths:** home; mainly phone and tablet.
- **Evidence:**
  - **First-screen images:** together 467 KB of about 606 KB transferred (index.html:11; BA:132):
    - the logo, 180 KB;
    - the westy-wave pose, 149 KB, a 1254px image shown at 290px on phones;
    - the coastal-road hero, 139 KB: 1915x821, cover-fitted into 390x976 at 50% opacity, so only about 17% of its width is visible.
  - **Timing:** in a cold, throttled capture (150ms round trip, 1.6 Mbps, CPU slowed 4x), the largest visible element (the hero image) finished painting at 3.0-3.1 s; with right-sized images it took 1.58 s.
  - **What is not delayed:** the offer text and Free Trial button are HTML and appear at about 1.2-1.4 s either way.
- **Problem:** On weak phone connections the hero keeps loading for about 3 seconds and competes with Inter and the menu script for bandwidth.
- **Fix:**
  1. **Phone hero:** in home(), wrap the hero image in `<picture>` with a source for 650px and below: a centre crop of the same image at its native resolution (about 640x821 and 20-26 KB, not upscaled). Replace the filename glob at BA:207 with explicit constants.
  2. **Westy pose:** give `image()` optional `srcset`/`sizes`, and give the wave 600w, 900w and 1254w candidates with sizes "(max-width: 650px) 290px, (max-width: 900px) 300px, 400px". The 900w step stops 3x phones from picking the 1254px file.
  3. **Logo:** see W-26.
  4. **Files and approval:** use new hashed filenames, and get the owner's OK that smaller exports of approved Westy poses still count as approved art.
  5. **Check:** diff index.html after regenerating; the alt-text patch at BA:225 must still apply.
- **Reviewers:** entry (perf).

#### W-26 · Medium · The logo is a 180 KB, 1726px-wide WebP shown at 117-230px, on every page
- **Pages / widths:** every page that shows the logo; all widths.
- **Evidence:**
  - **The file:** assets/automation/8westit-horizontal-f22937cb.webp is 179,894 B and 1726x594. It is offered as a single `<source srcset>` with no width descriptors (mark() BA:41, BRAND :11), and the hand-written pages hard-code it.
  - **Display sizes:** 182/154/137/117px (automation.css:42, :228, :296, :365), and 210/176/230px on pricing and the legacy pages (branding-20260907.css).
  - **Weight share:** it is the heaviest file on free-trial, both signup pages, pricing and 404, about 54-55% of a ~330 KB signup page and 79% of what live `/start-here/` transfers. It is second-heaviest on home, 365, services and the app pages.
  - **Smaller exports** of the same artwork: 364px ≈ 22-24 KB, 420px ≈ 34 KB, 520px at q90 ≈ 45 KB, 780px ≈ 77 KB.
- **Problem:** About 100-150 KB of every first page view is logo pixels nobody sees, mostly on the signup path.
- **Fix:**
  1. Export downscaled copies of the same supplied artwork: same 1726:594 ratio, transparent, uncropped (use lossless if the gold gradient shows banding), with new hashed names.
  2. Give each `<source>` a `srcset` with width descriptors and a per-slot `sizes`: header "(max-width:650px) 137px, 182px"; footer "230px"; contact card up to 390px.
  3. Keep the `<img src>` PNG filename exactly as it is: branding-20260907.css sizes the logo with `[src*="8westit-horizontal-transparent-20260909.png"]` selectors.
  4. Apply this in mark(), the hand-written pages and blog-core.js, then regenerate.
  This needs the owner's OK that resized copies still count as the unchanged logo (open question 9).
- **Reviewers:** entry (perf, layout), decision (signup, perf), msp (perf), info (perf).

#### W-27 · Medium · More contrast failures on the legacy pages: dark-grey text on navy, and cyan labels and focus ring on light sections
- **Pages / widths:** services, service-area, privacy, 404, signin, the blog and posts, and the trail footer; all widths.
- **Evidence:**
  - **Cause:** `automation-theme.css:15-22` changes `--muted` (#53647b) and `--muted-strong` (#314863) for the whole page, so components written for navy keep dark text on navy.
  - **On navy:**
    - hero chips: 1.67-1.69:1. On phones they stack into full-width outlined pills that look like disabled buttons (`services--phone-01.png`, `404--phone-01.png`);
    - status-card text: 2.73-2.88:1;
    - sign-in page: intro 1.86:1, tile descriptions 2.38:1, and the "Trouble signing in?" line and link 2.90:1 (`signin--desktop-01.png`);
    - footer copyright: 3.13:1 on six pages, because the global `p{color:var(--muted)}` beats the footer colour.
  - **On light sections:**
    - eyebrows (#18c9c4, automation-theme.css:50): 2.06:1 on white, 1.93:1 on bone;
    - blog kickers (#7ddcff, styles.css:1302): 1.55:1;
    - the keyboard focus ring (#18c9c4, automation-theme.css:86): 2.06:1 on white, 1.93:1 on bone and 1.28:1 on the contact box, where WCAG 1.4.11 asks for 3:1. Some controls also change on focus (underline or fill), so plain links are worst off.
- **Problem:** Supporting copy and labels fail WCAG AA, and keyboard users struggle to see where focus is in the contact area, the blog filters and the article list.
- **Fix:** in automation-theme.css:
  1. **Dark containers:** restore the dark-surface values with `body:not(.westy-site) :is(.hero, .signin-hero, .site-footer, .trail-workflow-panel){--muted:#aebed4;--muted-strong:#d5e2f5;--border:rgba(255,255,255,.16)}`, which gives 7:1 or better. Do not add `.blog-post-hero` or `.contact` to this rule: their backgrounds are light.
  2. **Light sections:** inside `.services, .approach, .contact, .blog-hero, .blog-listing, .blog-post-hero, .blog-post-body, .blog-related`:
     - set eyebrows and kickers to a darker teal (#0b7773, #0a7478 or #067678; all 5:1 or better);
     - set `:focus-visible{outline-color:#164c77}` (9:1).
  3. **Chips:** let the `.trust-row` chips wrap at their natural width on phones.
  Ship this with W-05.
- **Reviewers:** info (layout, a11y, content), consistency.

#### W-28 · Medium · Form field borders are 1.9-2.0:1 on the home consultation form and the 365 walkthrough form
- **Pages / widths:** home and it365 (and pricing's walkthrough form); all widths.
- **Evidence:**
  - **Contrast:** inputs use `border:1px solid #a7b9c7` on a white fill inside a #f4f7f8 section (automation.css:93, :87). That is 1.87:1 against the section and 2.02:1 against the fill. The fill itself differs from the section by only 1.08:1, so the hairline is the only cue to where a field is; WCAG 1.4.11 asks for 3:1.
  - **Screenshots:** `home--desktop-06.png`, `home--phone-09.png`, `it365--desktop-07.png`, `it365--phone-11.png`.
  - **Required fields:** all of the 365 fields are required, but nothing visible says so until the visitor submits.
- **Problem:** Low-vision visitors cannot see where the fields are on the site's only forms.
- **Fix:**
  1. Darken the border to #6b8091 or #6b7f90 (3.8-4.1:1).
  2. Optionally add "All fields required" above the first field in tools/automation/walkthrough-form.html.
  3. Regenerate, because automation.css is hashed. This also darkens inputs on 365, Plenipo and the app pages, which is harmless.
- **Reviewers:** entry (a11y), msp (a11y).

#### W-29 · Medium · The legacy page heroes belong to an older site: a 94px headline, a cyan eyebrow, the old avatar card, and a phone hero about 1,600px tall
- **Pages / widths:** services, service-area, privacy, 404, blog, signin. The type issues show at all widths; the extra height on phone and tablet.
- **Evidence:**
  - **Headline:** the H1 is 93.6px with -0.065em letter-spacing and 0.95 line height (styles.css:250-256), against 60.5px on home and 64px on the signup pages; on phones it is 54.6px against 34-40px. Letters touch in the captures (`services--desktop-01.png`, `blog--desktop-01.png`). At 1366x768 the services and service-area hero button sits below the fold.
  - **Hero card:** it uses assets/avatar-light.svg (a shield with a palm and surfboard) instead of the Westy poses home uses. The image has no width or height, so the card can grow 360px when the SVG arrives; the status card inside it jumps, and on tablet that happens inside the first screen.
  - **Phone length:**
    - four full-width trust pills plus the ~540px card push the first content section to y≈1,600 on services and service area, and y≈1,250 on privacy;
    - on tablet the card is 560px wide with an empty column beside it;
    - the hero buttons themselves are still in the first phone screen.
- **Problem:** Going from home to Services changes the headline size, letter-spacing and mascot, and on phones about one screen of decoration comes before any content.
- **Fix:**
  1. Bring the legacy H1 down to the customer scale: `clamp(2.5rem,5vw,4rem)`, -0.035em, 1.08. Scope the rule to `.hero h1` and `.signin-hero h1` so the Trail comic hero, which loads the same theme file, is untouched.
  2. Hide `.hero-card` below 820px, or replace it with an approved Westy pose.
  3. Let the trust pills wrap at their natural width, and drop them from 404.html.
  4. Add `width="640" height="640"` plus `height:auto` to `.hero-logo`.
  5. Use one eyebrow style: gold on navy, darker teal on light.
  6. Re-check the letter-spacing once Inter loads (W-24).
- **Reviewers:** info (layout, perf, content), consistency.

#### W-30 · Medium · Blog index: a 594px empty logo panel, a grey search box, filter buttons that do not report their state, and a 290px stack of filter pills on phones
- **Pages / widths:** blog; all widths (the panel and the stacking are worst on phone and tablet).
- **Evidence:**
  - **Logo panel:** the panel's logo carries width and height 1726x594 (blog-core.js:508), and CSS sets only its width (styles.css:1160). With `object-fit:contain` it becomes a 594px-tall box, so the panel is about 710px on desktop and 737px on phone, and the first article starts at y≈1,906 on phone (`blog--desktop-01.png`, `blog--phone-01.png`, `blog--phone-02.png`). This started with commit 863b761.
  - **Search box:** an rgba(3,16,34,.52) fill on white, so typed text is 4.1:1 and the placeholder about 1.2:1 (styles.css:1219-1229).
  - **Filters:**
    - nine buttons show which is selected only through a CSS class; blog.js never sets `aria-pressed`, never announces a result count, and shows nothing when no post matches (WCAG 4.1.2);
    - `aria-label` sits on a plain div;
    - unselected buttons have 1.32:1 borders;
    - hover and focus look identical to selected.
    At 820px and below the pills go full width (styles.css:1564-1567) and stack to 290px.
  - **Labels:** category names mix case, for example "modern RMM platform" next to "Field Notes".
- **Problem:** On phones the controls take more room than the ten articles, and screen-reader users cannot tell which topic is selected.
- **Fix:** in blog-core.js and styles.css:
  1. **Panel:** add `height:auto` to `.blog-feature-panel img` (about 754 → 249px), or drop the logo and keep the topic chips.
  2. **Search:** a white field with a border of at least 3:1 and a #5b6b80 placeholder.
  3. **Filters:**
     - add `role="group"` on the wrapper and `aria-pressed` on each button;
     - add a `role="status"` line: "Showing N of M articles", or "No articles match.";
     - on phones, put the filters in one horizontally scrolling row.
  4. **Labels:** normalise the category case in the post JSON.
  5. **Regenerate** with the blog tool, which also rewrites sitemap.xml, so review the diff. Run `node --check blog/blog.js` by hand; CI does not check it.
- **Reviewers:** info (layout, a11y, perf, content).

#### W-31 · Medium · Blog content: raw "CTA: Ask About Milepost — https://support.8westit.com" in 8 of 10 excerpts, and MSP posts under a small-business headline and category
- **Pages / widths:** the blog index, the posts and the RSS feed; all widths.
- **Evidence:**
  - **Promo text:**
    - eight card excerpts end with it, seven with the "CTA:" prefix (blog/index.html:122-234; `blog--desktop-02.png`);
    - the same text is the visible lede on each MSP post page and appears in posts.json, rss.xml and each card's search data;
    - the source is the excerpt field in tools/blog-admin/content/posts/*.json.
  - **Audience mismatch:**
    - the H1 says "Practical IT guidance for small business operators", but README says eight of the ten posts target MSPs;
    - six of the eight filter chips are MSP or RMM terms, and "Small Business IT" is attached to two MSP posts;
    - the two real small-business posts have the weakest visuals: flat grey placeholder cards (styles.css:1286-1292).
  - **Tablet:** a single column at 820px makes the page 9,284px tall.
  - **Freshness:** the newest post is from July 27, 2026, and none covers Westy or the plans.
- **Problem:** Small-business visitors from search meet internal marketing markers, a raw URL for another product, and MSP content filed under their own label.
- **Fix:**
  1. Delete the promo sentence from the eight stored excerpts (each post body already ends with its own call to action), then regenerate so the cards, ledes, posts.json and RSS are all clean.
  2. Move the two RMM posts to an MSP category.
  3. Name both audiences in the H1 and description (blog-core.js:495-499, :552), or add a "For MSPs" chip.
  4. Make the placeholder cards navy.
  5. Keep two columns down to about 640px.
  Whether Milepost calls to action belong on the blog at all is an owner call.
- **Reviewers:** info (layout, a11y, content, perf).

#### W-32 · Medium · The favicon, touch icon and app-manifest icon are one 1.88 MB, 1254px PNG
- **Pages / widths:** all widths, on home, free-trial, both signup pages, trail, plenipo, the app pages, services, service-area, privacy, signin, 404, and the blog and posts. Pricing and 365 use a 1.8 KB 365 icon instead.
- **Evidence:**
  - **The file:** assets/brand/corporate/8westit-square-20260907.png is 1,877,612 B at 1254x1254. It is:
    - the tab icon on most pages (BA:92, :114/118, :197; blog-core.js:413-414; the hand-written pages);
    - the touch icon on home, 404, blog and trail;
    - the only icon in site.webmanifest;
    - home's share image.
  - **Hidden cost:** headless captures do not request favicons, so the report.json totals understate a first visit by about 1.9 MB. Landing directly on a signup page downloads about 2.1 MB instead of about 213 KB.
  - **Gaps:** four pages declare no touch icon, and 365 uses a 32px icon as its touch icon.
  - **Smaller exports:** 32px is 2.5 KB, 48px 5 KB and 180px 54 KB.
- **Problem:** A tab icon is the heaviest file most first-time visitors download.
- **Fix:**
  1. From the same square artwork, make 32px and 48px icons, a 180px touch icon, and 192px and 512px manifest icons. Give them new hashed names in assets/brand/corporate/ (stamp-assets.py skips this folder) and declare their sizes and types.
  2. Point every page, the generator, blog-core.js and site.webmanifest at them.
  3. Keep the 1254px file as the master.
  The derivatives need the owner's OK (open question 9).
- **Notes:** One report said Google needs icon sizes in multiples of 48px; that was wrong. The issue is file weight only.
- **Reviewers:** entry (perf), decision (perf), msp (perf), info (perf).

#### W-33 · Medium · A 1.2 MB PNG logo is preloaded and never shown on services, service-area, privacy, signin, Trail and every blog page
- **Pages / widths:** services, service-area, privacy, signin, trail, the blog index and all 10 posts; all widths.
- **Evidence:**
  - **The line:** `<link rel="preload" href="/assets/brand/corporate/8westit-horizontal-transparent-20260909.png" as="image" type="image/png">` appears at services.html:19, service-area.html:19, privacy.html:19, signin.html:14, trail/index.html:28 and blog/index.html:21. The blog line comes from blog-core.js:424, so every post has it too.
  - **Never used:** every logo is a `<picture>` that paints the 180 KB WebP, so the 1,205,962 B PNG is pure waste.
  - **Proof:** services weighs 1.51 MB, while 404, which has the same markup without the preload, weighs 0.30 MB. Trail weighs 3.24 MB.
  - **Live:** the PNG is served uncompressed and is the first file the page requests, at low priority.
- **Problem:** About 1.2 MB extra on every first visit to the search landing pages and the campaign page.
- **Fix:**
  1. Delete the preload line from the five hand-written pages and from blog-core.js:424, then regenerate the blog (or delete line 21 by hand in the 11 generated files).
  2. Keep Trail's share-card preload on line 29.
  3. Leave every `<picture>` and the PNG `<img src>` exactly as they are: the PNG is the brand fallback, and branding-20260907.css selectors depend on its filename.
  4. Do not add a WebP preload instead.
  Expected weights afterwards: services about 0.31 MB, the blog about 1.77 MB, Trail about 2.03 MB.
- **Reviewers:** info (layout, content, perf), msp (signup, layout, perf), consistency.

#### W-34 · Medium · App pages and Plenipo use 1.1-1.3 MB PNG hero logos at high priority, although same-size WebP copies exist
- **Pages / widths:** milepost, safeharbor, coastmark, logbook, cloudline, control-panel, id, plenipo; all widths.
- **Evidence:**
  - **Weights** (report.json heaviest files): milepost 1,131,720 B of a 1,461,029 B page; safeharbor 1.30 MB; coastmark 1.34 MB; logbook 1.22 MB; cloudline 1.16 MB; control-panel 1.09 MB. That is 77-80% of each page. The ID logo is 425 KB, and plenipo-horizontal-on-dark.png is 337 KB (3000x1194).
  - **Display:** drawn at about 405x109 on desktop and about 296px wide on phones (app-pages.css:13-14), with `fetchpriority="high"` (BA:98).
  - **Existing copies:** WebP versions with the same artwork and dimensions already ship in assets/automation/ for the 365 suite tabs (152-177 KB; the ID tile is 35 KB). Cloudline has none.
  - **Share image:** the same PNG is also each page's og:image (BA:78, :92).
- **Problem:** Each app page spends about 1 MB on one logo, and on slow phones the white logo panel paints late.
- **Fix:**
  1. Add a hero-only mapping in BA that points the `<img>` at the existing WebP copies, or wrap it in a `<picture>` with the PNG as fallback.
  2. Keep the PNGs as og:image until the share-image fix (W-69).
  3. Export a hashed Cloudline WebP by hand (stamp-assets.py cannot do it).
  4. Plenipo: use a WebP of about 1200px (about 45 KB) through the DARK value in plenipo_template().
  5. Regenerate, and update DEPLOYMENT_MANIFEST.md's note about assets/brand/apps.
- **Reviewers:** msp (signup, layout, perf), consistency.

#### W-35 · Medium · Other images are 5-20 times larger than they are shown: home's Plenipo tile, 365's images, pricing's Westy, the blog covers and Trail's thumbnails
- **Pages / widths:** home, it365, pricing (desktop), blog, signin, trail.
- **Evidence:**
  - **Home:** the Plenipo tile (plenipo-square-on-light.png) is 547 KB and 2000x2000, shown at 112-193px. It is 37-42% of home's bytes, although it loads lazily below the fold.
  - **365:**
    - the trail strip (cover-01) is 291 KB, a 1024x1536 image cropped to 380x200;
    - westy-approve is 163 KB (1254px shown at 225px), and westy-wave 149 KB;
    - the suite logos are 152-177 KB each, shown at 320px or less. Tablet downloads all six, because the hidden tabs are only hidden after automation.js runs: 2.06 MB at 820px against 1.36 MB on desktop;
    - several declared sizes are wrong: the logos say 1800x600, and the cover says 1536x1024 for a 1024x1536 file.
  - **Pricing (desktop):** westy-approve, 163 KB, in a 160px column.
  - **Blog:** eight 1600x900 PNG covers (1.45 MB) with no width, height or loading attributes all download at page start (blog-core.js:455-457).
  - **Sign-in page:** the Coastmark tile is 100 KB for an 80px slot.
  - **Trail:**
    - three thumbnails totalling 1.13 MB, shown at 90-118px;
    - a 2048px paper texture (348 KB), tiled at 320-460px under an 84% overlay.
- **Problem:** Megabytes of pixels nobody sees, which hurts most on phones and data plans.
- **Fix:** export right-sized copies with new hashed names. Never overwrite a file: images are cached for 7 days.
  - **Home:** a Plenipo tile WebP of about 400-480px, referenced through the generator's url() (stamp-assets.py does not cover it).
  - **365:** a 760x400 crop for the trail strip, Westy poses at about 450px, and suite logos at about 640px with their real width and height.
  - **Pricing:** Westy at 384px.
  - **Blog:** covers as 640px and 960px WebPs with `srcset`; `loading="lazy"` beyond the first row; add `height:auto` before adding width and height attributes.
  - **Sign-in page:** a 192px Coastmark tile.
  - **Trail:** 224px thumbnails and a 512-920px paper texture.
  Get the owner's OK for resized Westy poses, and regenerate wherever the page is generated.
- **Reviewers:** entry (layout, perf), decision (perf), msp (perf, layout), info (perf).

#### W-36 · Medium · Live pages include a Cloudflare analytics script, added at the edge, that runs before the consent choice and is not in privacy.html
- **Pages / widths:** live home and `/start-here/` (checked); probably every live page.
- **Evidence:**
  - **The script:** with a browser user agent, live pages end with `<script type="module" src="https://static.cloudflareinsights.com/beacon.min.js/..." data-cf-beacon=...>` (about 10 KB). It is not in the repository.
  - **Email obfuscation:** live home also rewrites the mailto link to /cdn-cgi/l/email-protection, with email-decode.min.js.
  - **Privacy page:** privacy.html never mentions Cloudflare. Its third-party section names only Microsoft 365 and Google, and line 132 covers only the Google tag.
  - **Site rules:** analytics is opt-in, and no third-party scripts are allowed.
- **Problem:** An analytics script runs for every visitor before they answer "Your analytics choice", and no repo review or CI check can see it.
- **Fix:** owner decision.
  - **If it is unintended:** turn off Cloudflare Web Analytics auto-injection and Email Address Obfuscation for 8westit.com.
  - **If it is intended:** disclose it in privacy.html and gate it behind the consent prompt, using a manual snippet instead of auto-injection.
- **Notes:** The constraints map's "no third-party scripts (true today)" holds for the repository, not for the live site.
- **Reviewers:** entry (perf).

#### W-37 · Medium · Privacy policy: "Last updated" is earlier than the content, and "thirteen approved interactions" is a number kept by hand
- **Pages / widths:** privacy; all widths.
- **Evidence:**
  - **Date:** privacy.html:235 says "Last updated: August 10, 2026" (commit eaebff2). But the inquiry-retention periods, the keyed-hash disclosure, "thirteen approved interactions" and the signup-link sentence (privacy.html:103-122) were added on 2026-09-06 (commit b95b3b5).
  - **Count:** analytics.js and the test allow 16 event names. The three central_* events cannot fire from any current page, so 13 is correct today, but the number is maintained by hand.
- **Problem:** A policy that describes new personal-data collection carries an earlier date, and the count will drift with the next event change.
- **Fix:**
  1. Set "Last updated" to the date of the edit that ships (on or after 2026-09-06), and keep it current.
  2. Replace "thirteen approved interactions" with wording that has no count, for example "a short, fixed list of approved interactions".
  3. Keep the `[data-analytics-preferences]` and `[data-analytics-preference-status]` hooks, and the sentences about payment details and signup-link clicks.
- **Notes:** The constraints map reads the 13 vs 16 gap as a mismatch; the reviewer's check found 13 is the number of events that can actually fire.
- **Reviewers:** info (content).

#### W-38 · Medium · The pricing page's head still presents it as 8 West IT 365: icons, manifest, a share card with the 365 tagline, and MSP-only structured data
- **Pages / widths:** pricing; all widths. Affects shared links, the tab icon, the home-screen icon and search.
- **Evidence:**
  - **Head tags** (pricing.html:8-24, copied from tools/automation/pricing-page.html):
    - the 8w365 favicon and touch icon;
    - /site-365.webmanifest, whose scope is /8-west-it-365/;
    - og:site_name "8 West IT 365";
    - og:image and twitter:image 8w365-open-graph-v2.png ("Built inside our MSP. Now opening to yours."), with alt text "8 West IT 365 — Work where life takes you.";
    - theme-color #061936.
  - **Structured data** (lines 28-29): only the 365 SoftwareApplication (with pilot wording and $39-$119 per technician) and an MSP-only FAQPage.
  - **What the generator changes:** only the title, the description and og:title/og:description are rewritten (BA:252-254).
  - **Brand rule:** the 365 identity and tagline stay inside /8-west-it-365/.
- **Problem:** A shared customer-plans link previews as the MSP product, and the tab icon differs from every other customer page.
- **Fix:** in pricing-page.html:
  1. Use the corporate icons (W-32).
  2. Drop the 365 manifest, or point it at /site.webmanifest.
  3. Set og:site_name to "8 West IT, LLC".
  4. Use a corporate share image (the existing square mark until new art is approved), with matching width, height and alt text.
  5. Use the funnel's navy for theme-color.
  6. Keep the MSP SoftwareApplication and FAQPage, which match the visible MSP section, but add no customer price markup.
  `--check` passes even when a patch stops matching, so diff the regenerated head.
- **Notes:** One reviewer rated this low.
- **Reviewers:** decision (content, perf).

### Low

**W-39 · Low · Nothing says the Start buttons open 8 West ID, what the next screens are, or where customers sign in afterwards.**
- *Pages / widths:* business-signup, family-signup, pricing, free-trial, home; all widths.
- *Evidence:*
  - "8 West ID" appears on none of home, start-here, business, family or pricing, yet every Start button goes to id.8westit.com, and the footers label that same domain "MSP sign in".
  - Next steps are uneven: the family page has no setup steps beside its buttons, only a closing paragraph, and the business page lists setup after its button.
  - The "Choose" buttons on home and `/start-here/` carry no terms or next step; the terms block follows the cards.
  - The cancellation FAQ says only "Follow the subscription cancellation instructions provided at signup".
  - The business card does already say that signup shows the exact price, dates and cancellation instructions.
- *Problem:* A small surprise at the moment of leaving the site.
- *Fix:*
  1. Add one line beside each Start button, built from approved facts: "Next: you continue on 8 West ID (id.8westit.com) to create your account and review your price, billing dates and cancellation steps before you commit."
  2. Give the business and family pages the same 3-step list.
  3. Ask the ID lead for one approved sentence on where customers sign in after signup, and one on cancellation.
  4. Promise no step that ID does not perform (the family offer keys are still "prospective"). Naming 8 West ID to households, while the footers call it "MSP sign in", depends on the sign-in decision (W-49).
- *Reviewers:* entry (signup), decision (signup, content).

**W-40 · Low · The same plan chooser lives at three URLs under five labels, and pricing's own "Free Trial" button opens the duplicate.**
- *Pages / widths:* home, free-trial, pricing, business-signup, family-signup; all widths.
- *Evidence:*
  - The same customer-packages.html and customer-faq.html blocks are inserted into home (BA:226), `/start-here/` (free-trial.html:2, :4) and pricing (BA:247). 81% of `/start-here/`'s words appear verbatim on home, and 80% on pricing.
  - The labels are Free Trial, Compare plans, Plans & pricing, Customer plans and Pricing. "Compare plans" even changes meaning: on home it jumps down the page, on the signup pages it goes to `/start-here/`.
  - Pricing's header "Free Trial" (BA:251) goes to `/start-here/`, although pricing already shows the same cards.
- *Problem:* A click is spent reaching cards that are already on screen, and labels do not predict where they lead.
- *Fix:*
  1. Point pricing's header "Free Trial" at `#packages` (BA:251). No ID link is added.
  2. Make "← Compare plans" and "Plans & pricing" agree on one destination.
  3. Whether `/start-here/` and pricing's customer section should merge is owner question 2.
  4. Keep the FAQ on home and pricing, because it answers questions people have before signing up. Search engines do not penalise repeated blocks within a site.
- *Reviewers:* entry (perf), decision (signup, content).

**W-41 · Low · Westy, "licensed Windows protection" and "supported Windows PC" are not explained on the plan pages, and the setup and activation caveats sit only in a collapsed FAQ.**
- *Pages / widths:* business-signup, family-signup, pricing, home, free-trial; all widths.
- *Evidence:*
  - The plan-page heroes say "Westy AI computer care and licensed Windows protection" without saying what either is.
  - The definitions and caveats ("Connected computer actions require setup and supported tools"; "Licensed Windows protection is separate and requires installation and activation on covered PCs") exist only in the closed FAQ item "What is included in computer care?" (customer-faq.html:5). The plan pages have no FAQ at all.
  - "Supported Windows PC" is used repeatedly, but no page or doc defines which versions qualify.
  - On `/start-here/`, Westy is explained only in the FAQ.
- *Problem:* A visitor who lands directly on a plan page cannot tell what Westy is, that protection needs installing, or whether their PC qualifies.
- *Fix:*
  1. Add the two approved sentences from customer-faq.html:5, word for word, under the plan-page heroes and to the terms block on home, start-here and pricing.
  2. Ask the delivery owner for one approved definition of "supported Windows PC" and one sentence on where customers use Westy. Do not invent requirements.
- *Reviewers:* entry (content), decision (signup, content).

**W-42 · Low · The trial terms are worded five ways, the cancellation answer gives no steps, and the family meta description leaves out the card requirement.**
- *Pages / widths:* home, free-trial, business-signup, family-signup, pricing; all widths.
- *Evidence:*
  - The trial is "7 days", "seven free days" or a "seven-day trial", and billing is a "first bill" or "first billing".
  - Home's hero note leaves out the trial length (index.html:11).
  - FAQ item 6, "How do I cancel?", says only "Follow the subscription cancellation instructions provided at signup…" (customer-faq.html:7).
  - The family page's meta description says "Seven free days." with no payment method (BA:234); the other pages include it.
- *Problem:* The most sensitive wording on the site can drift, and the family search snippet promises a free trial without mentioning the card requirement.
- *Fix:*
  1. Use one short line on hero notes and bands: "7 days free. Payment method required. First bill on day 8 unless canceled." Keep one full terms block per page, and write "7 days" everywhere.
  2. Add "payment method required" to the family meta description (about 162 characters; drop "licensed" if it needs trimming).
  3. Ask the ID owner for approved cancellation wording, and do not add "cancel anytime".
- *Reviewers:* entry (content), decision (content).

**W-43 · Low · The plan cards are built unevenly: rows do not line up, the 3-seat minimum is the quietest text, the family PC count is a small eyebrow, and the business page has no large price.**
- *Pages / widths:* home, free-trial and pricing (the cards); family-signup; business-signup; all widths.
- *Evidence:*
  - **Shared cards:**
    - the FamilyCare tier box pushes its list about 70px lower than Business, leaving a gap above "Choose business";
    - "Minimum 3 paid employees · $87/month minimum" is 15px grey text (`.trial-price-detail`), while the family tier gets a highlighted box;
    - only FamilyCare has a gold top border. It tapers into the 20px corners and implies a recommendation that nobody states (signup.css:2; `pricing--desktop-01.png`);
    - neither card says "7 days free";
    - on phones each card is about 660-700px tall, with buttons only as wide as their text.
    The buttons themselves do line up, thanks to `margin-top:auto`.
  - **Family page:** the card titles are taglines ("Everyday essentials.", "Room for the family."), and the PC count is a 12.8px eyebrow. On pricing, "$69 for 5 PCs" is a small chip.
  - **Business page:** there is no `.trial-price` block. "$29" is a phrase in the hero sentence, and "$87" is in a card sentence.
- *Problem:* The decision point is harder to scan than it needs to be.
- *Fix:*
  1. Give both cards the same rows: price, unit, callout, list, button. Put the approved minimum line in the callout style, and add a small "7 days free" tag.
  2. Use the same border on both cards, or none, and add no "popular" label.
  3. On the family page, make the PC count the card title. On pricing, show $69 as a second price row.
  4. On the business page, add `<p class="trial-price">$29 <span>USD / paid employee / month</span></p>` above the minimum line. Add no totals or selectors, and keep the single `seats=3` link.
- *Reviewers:* entry (layout), decision (layout), consistency.

**W-44 · Low · The end of the Free Trial page: "Looking for something else?" has no top padding and is centred, and the steps use browser-default numbering.**
- *Pages / widths:* free-trial; all widths.
- *Evidence:*
  - `.signup-return{padding:0 0 56px;text-align:center}` (signup.css:6) leaves the heading touching the edge of the FAQ section (`free-trial--desktop-04.png`, `free-trial--phone-05.png`). It is centred on desktop and tablet but left-aligned on phone.
  - "From your plan to your PCs" is a plain `<ol>` with default "1. 2. 3." markers, laid out in three columns about 215px wide at 820px (`free-trial--tablet-02.png`). Home uses the circled `.au-three-steps` style instead. There is a gap of about 140px above it.
- *Fix:*
  1. Use `.signup-return{padding:56px 0}`, left-aligned at all widths.
  2. Reuse the `.au-three-steps` markup for the steps, in one column at 900px and below.
  3. Regenerate.
- *Reviewers:* entry (signup, layout).

**W-45 · Low · The signup pages lack a shared grid and rhythm: hero text inset 40px, four container widths, uneven padding, fine print touching a button, and lines of 130-148 characters.**
- *Pages / widths:* free-trial, business-signup, family-signup, pricing; mainly desktop.
- *Evidence:*
  - **Inset hero:** three 1100px caps (`.signup-intro .au-shell`, `.signup-layout`, `.trial-family-details`; signup.css:2, 5, 7) put the hero text at x=170 at 1440px, while the logo and the other sections start at x=130 (`free-trial--desktop-01.png`, `family-signup--desktop-01.png`).
  - **Pricing:** its 1280px container puts the logo at x=80, and the MSP table spans x=275-1360, off-centre under its centred heading (westy.css:1101).
  - **Padding:** the hero's bottom padding is 96px on business, family and start-here (the 56px rule never applies) but 56px on pricing. Family cards overlap the hero by 42px, while business adds 42px of space.
  - **Business button:** the fine print sits 6px under the button but 22px above it (`business-signup--desktop-02.png`).
  - **Line length:** the terms and family-details paragraphs run 130-148 characters per line (`family-signup--desktop-02.png`, `pricing--desktop-02.png`), and the terms divider stops at x=1130 while the cards end at 1310.
- *Fix:*
  1. Remove the three 1100px caps (the h1 and paragraphs already have their own maximum widths).
  2. Keep the MSP block inside 1180px, or give the table an empty right column so it centres.
  3. Use one hero padding on all four pages.
  4. Space the business button: `.signup-form .au-button{margin-top:6px}` and `.signup-note{margin-top:18px}`.
  5. Cap paragraphs at about 68 characters and let the divider span the grid.
  6. Regenerate.
- *Reviewers:* entry (layout, signup), decision (layout), consistency.

**W-46 · Low · The home hero chips "Monitor / Review / Resolve" look like buttons, overlap Westy's feet and carry a 10.9px caption.**
- *Pages / widths:* home; all widths.
- *Evidence:*
  - They are plain `<span>` elements, but styled with a border, 7px corners and a shadow, so they look like buttons (automation.css:55-58, 258-259, 305-306; BA:132).
  - "Review" sits on Westy's left shoe at every width (`home--desktop-01.png`, `home--phone-02.png`).
  - The caption "Illustrative service journey" is .68rem (10.9px).
  - The identity line above the H1 has no gap below it (automation.css:108).
  - The misused `aria-label` on their wrapper is covered in W-63, and the managed-IT wording in W-21.
- *Fix:*
  1. Remove the orbit block, or show it as flat, numbered text under the image (not button-shaped), with a caption of at least 12px.
  2. Add `.au-home-hero .au-hero-note:first-child{margin:0 0 14px}`.
  3. None of the home str.replace patches touch these strings, but diff the page after regenerating.
- *Reviewers:* entry (signup, layout, a11y).

**W-47 · Low · No shared colours or button style: seven navies, four golds, five gold button styles, and different button widths on phones.**
- *Pages / widths:* all.
- *Evidence:*
  - **Navies:** #07172b, #071b2c, #061936, #031126, #031127, #04152e and #020e20. The header, hero and footer vary by page family; `/start-here/` puts a #071b2c hero under a #07172b header.
  - **Golds:** #f2bc59 (`.au-button`), #f2b84b (the legacy `.button-primary` and `.nav-cta`), #f1b94f (the home band), and a #ffdb80→#efa92e gradient (`.wy-button`).
  - **Buttons:**
    - corner radius 7, 10, 12 or a full pill;
    - flat, gradient or with a blue glow;
    - text weight 700, 750 or 900.
  - **Phone widths:**
    - MSP and form buttons are full width;
    - customer plan buttons are only as wide as their text and left-aligned (174-235px in a 300px card);
    - app-page hero buttons are full width (app-pages.css:52-56), but text-width on home, Plenipo and 365 (`pricing--phone-02.png`, `pricing--phone-06.png`, `milepost--phone-01.png`, `home--phone-01.png`).
  - **Colour variables** live in four unrelated sets: `--au-*`, `--auto-*`, `--navy-*` and `--wy-*`.
- *Fix:*
  1. Define one navy and one gold set of colour variables in styles.css `:root`, which every page loads, and make the other sets refer to them. Do not put them in automation.css: legacy pages do not load it, and it scopes its variables to `.automation-site`.
  2. Standardise on `.au-button` (7px corners, flat #f2bc59, weight 700, 50px tall) with one rule for phone widths, and drop the blue glows.
  3. Keep link counts and hrefs unchanged.
  The palette choice is owner question 9; the brand notes treat #071b2c and #f1b94f as current.
- *Reviewers:* consistency, decision (signup, layout), msp (consistency).

**W-48 · Low · The heading sizes are flat around the offer, and headlines break with one word left on the last line.**
- *Pages / widths:* home, free-trial, pricing, family-signup, it365, the app pages; mainly tablet and phone.
- *Evidence:*
  - **Sizes:** the packages H2 is 54px against a 60-64px H1 (signup.css:2), while other H2s are 38px. On phones it is 32px against a 34px H1.
  - **Single-word last lines:**
    - "PCs." plus a trailing "·" (`home--phone-01.png`);
    - "work." and "home.", caused by forced line breaks (`home--phone-02.png`);
    - "together." (`family-signup--phone-01.png`);
    - "tech." (`pricing--phone-05.png`);
    - "it." (`it365--phone-07.png`);
    - "tools." (`milepost--phone-04.png`);
    - "go." (`it365--tablet-01.png`).
  - **Apostrophes:** "Let's make IT easier." uses straight apostrophes (BA:127).
- *Fix:*
  1. Remove the size override on the packages H2.
  2. Add `text-wrap:balance` to h1-h3 (under `.automation-site`, `.signup-intro` and `.wy-pricing-intro`). The 365 H1 also needs its second sentence in a block span before it will balance.
  3. Wrap the parts of the home kicker in no-wrap spans (BA:221).
  4. Check home, the signup pages and pricing afterwards.
- *Reviewers:* entry (layout), decision (layout), msp (layout).

**W-49 · Low · "Sign in" means the MSP login on most pages, while the customer pages say "Customer sign in" and "MSP sign in".**
- *Pages / widths:* services, service-area, privacy, 404, blog and posts, signin, trail, it365, the app pages, plenipo; all widths.
- *Evidence:*
  - **Plain "Sign in" → https://id.8westit.com:**
    - in the header and footer of services, service-area, privacy and 404 (services.html:87, :296 and the same lines on the others);
    - in the blog footer only (blog-core.js:390);
    - in the header and footer of 365 and the app pages (BA:54, :59);
    - in the Plenipo footer, and as the Trail header pill.
  - **Customer pages and pricing** use "Customer sign in" (safeharbor.8westit.com/portal/) plus "MSP sign in" (docs/CUSTOMER_TRIAL_LAUNCH.md:35-37).
  - **Effect today:** the portal currently redirects to the same 8 West ID sign-in form, under a different app, so customers are not locked out; they just land somewhere different after signing in.
  - **Safeharbor app page:** it links the staff app (safeharbor.8westit.com/), not the customer portal.
- *Fix:* extending the labels beyond the customer pages is owner question 7.
  1. On the legacy and info pages, use the approved pair in the footers and "Customer sign in" in the header pill.
  2. On the MSP pages, relabel it "MSP sign in".
  3. On the Safeharbor page, add "Customers: use the customer portal" → /portal/.
  4. Trap: `customer_signin_links()` (BA:171-174) matches the exact string `<a href="https://id.8westit.com/">Sign in</a>` from `footer()`. Change both together, or home and the signup pages silently lose "Customer sign in".
  Portal clicks are logged as sandbox_opened; that is existing behaviour.
- *Reviewers:* info (a11y, content), decision (content), msp (content, consistency).

**W-50 · Low · The same destinations carry three to seven names, and "Get in touch" goes to different places.**
- *Pages / widths:* all.
- *Evidence:*
  - **Names for one destination:**
    - `/8-west-it-365/`: For MSPs, 8 West IT 365, Explore 8 West IT 365, Explore IT 365, Tools for your MSP, See it work, The suite;
    - `/pricing.html`: Plans & pricing, Pricing, Customer plans, 365 pricing;
    - `/services.html`: Services, San Diego IT services, What we do, Explore Services, Explore managed IT, Managed business services.
  - **MSP actions:** Book a walkthrough, Request a walkthrough, Talk to our team, Get started, Claim one.
  - **App access:** "Open <App> sign-in", "Open 8 West ID", "Open app for authorized accounts (new tab)".
  - **"Explore"** means a scroll, an internal page or an external site, depending on the page.
  - **Contact:**
    - the header and hero "Get in touch" go to `/services.html#contact`, an email card that analytics.js:296 does not count;
    - privacy's "Contact 8 West IT" and the blog's buttons go to `/#contact`, the consultation form, which is counted;
    - service-area's buttons leave the page, because its own contact section has no id.
  - **Consultation form:** it is written for businesses only ("your team", "Work email"), and nothing on home links to it.
- *Fix:*
  1. Use one name per destination: For MSPs; Pricing; Services (or Managed IT); Get started; Request a walkthrough; "Open <App> sign-in". Keep the approved "Free Trial", "Customer sign in" and "MSP sign in".
  2. Use one contact destination: `/#contact` is counted and produces inquiry_submitted.
  3. Add a scope line to the form ("Managed IT or a question? …") and label the field "Email", not "Work email". Keep `data-inquiry-kind="consultation"`.
  Change labels only; the hrefs analytics counts stay the same.
- *Reviewers:* entry (content), decision (content), msp (signup, consistency), info (content).

**W-51 · Low · The signup funnel cannot be measured.**
- *Pages / widths:* home, free-trial, business-signup, family-signup, plenipo, the app pages, services.
- *Evidence:*
  - **Untracked clicks:** analytics.js `trackApprovedLink` (280-368) has no case for `/start-here/`, `/business-signup/`, `/family-signup/` or `#packages`.
  - **Signups logged as sign-ins:** `customer-signup.php` clicks fall into the generic id.8westit.com case and are logged as suite_signin_clicked (306-307), because signup_link_clicked only matches `/signup.php`.
  - **Pages logged as missing:** `pageContext` (115-140) returns not_found for `/start-here/`, the signup pages, `/plenipo/` and the seven app pages.
  - **Other uncounted links:**
    - `/8-west-it-365/#contact` (on the app pages) and `/services.html#contact`;
    - the Milepost login URL support.8westit.com/login.php, which misses the root-only pattern at line 331;
    - `/pricing.html#customer-plans`.
  - **What still works:** page paths still arrive with page_view for visitors who allowed analytics. The README's "signup_started" event is never sent.
- *Problem:* There is no way to see whether a redesign raises signups.
- *Fix* (owner question 4):
  1. Log customer-signup.php clicks as the approved signup_link_clicked event, with a fixed plan value (business, family_2 or family_5) chosen from an allow-list, never taken from the href.
  2. Add page categories for the signup pages, the app pages and Plenipo.
  3. Extend the exact-href matches: `/8-west-it-365/#contact`, `/8-west-it-365/#pricing`, the `#msp-plans` links, and login.php (keeping the optional trailing slash).
  The 16 event names stay the same, so the test passes; update privacy.html's wording if needed.
- *Reviewers:* entry (signup), msp (signup, content, perf).

**W-52 · Low · Undefined terms and MSP jargon on the customer and 365 pages.**
- *Pages / widths:* home, free-trial, pricing, services, it365.
- *Evidence:*
  - **Price FAQ:** "These are employee prices, separate from our MSP technician plans." (customer-faq.html:3) never explains what an MSP is.
  - **Home bridge:** it asks the same question twice: "Run an MSP? Meet 8 West IT 365." then "Running an MSP? Meet the suite built inside ours." (BA:135). The product name between them is visible only to screen readers.
  - **Services page:**
    - "See how the workflow supports your team" (services.html:147) opens the MSP demo;
    - services.html:270-273 says "the software behind this desk".
  - **365 page:**
    - the visible text never calls Westy an AI assistant;
    - "internal Spooler pilot" is never explained;
    - "customer" means an MSP's clients.
- *Fix:*
  1. Use a plain FAQ line: "IT companies that serve other businesses (MSPs) have separate per-technician plans; see For MSPs."
  2. Reword the bridge heading. Its paragraph was approved copy, so keep it or get sign-off.
  3. Drop or relabel the services workflow link. A code comment shows it was added on purpose, so this is the owner's call.
  4. Add "Westy is the AI assistant built into the suite." to the 365 hero, and explain "internal pilot".
  5. Keep "customer" on the MSP pages.
- *Reviewers:* entry (content), info (content), msp (content).

**W-53 · Low · 365 page flow: the two demos end without a next step, and a Trail game promo sits right above the plans.**
- *Pages / widths:* it365; all widths.
- *Evidence:*
  - **Workflow demo:** at its last step only "Previous step" and "Restart example" remain (automation.js:183-189).
  - **Calculator:** it ends at "Your inputs, not measured product savings" with no link (BA:155).
  - **Trail promo:** "Take the scenic route. Play the 8 West Trail…" (tools/automation/trail.html, BA:162) sits directly before "Find the right crew for your MSP.", and both its links open the external game (`it365--desktop-05.png`). Its CSS class makes analytics record the clicks as homepage_trail on this page.
- *Fix:*
  1. After the demo's final step and under the calculator, add "See plans and pricing" (`#pricing`) and "Request a walkthrough" (`#contact`). Add them only in response to user actions, so loading the page does not move keyboard focus.
  2. Move `{trail}` to after `{contact(True)}`. Do not swap lines 162-163 wholesale: that would put the plans below the form.
  3. Ask the owner for a utm_content value for this page.
- *Reviewers:* msp (signup).

**W-54 · Low · The four MSP plans are styled two different ways (365 vs pricing), and pricing mixes two sets of components.**
- *Pages / widths:* it365, pricing; mainly desktop.
- *Evidence:*
  - **Same plans, two styles:**
    - 365: one bordered four-column strip, 8px corners, no bullets, flat buttons (automation.css:198-209; `it365--desktop-06.png`);
    - pricing: centred cream cards, a highlighted Founding card, bullets and gradient buttons (westy.css:991-1110; `pricing--desktop-04.png`).
  - **Pricing mixes components:**
    - H2s of 54, 38, 54 and 46px;
    - two FAQ designs (`.au-faq` and `.wy-faq`) and two button styles;
    - left-aligned and centred sections;
    - the MSP table sits off-centre (W-45).
  - **Brand:** the MSP section carries the Righteous "8 West IT 365" wordmark, which the 8w365 brand README allows on product-marketing pages.
- *Fix:*
  1. Pick one plan-card style and the same content for both pages (bullets and the Founding highlight on 365; see W-16).
  2. Use one H2 scale and one FAQ pattern on pricing.
  3. Keep the 365 identity inside the MSP block.
  4. Do not simply widen `.automation-site` over the MSP intro: its `p` rule would turn the navy intro text grey.
  The direction is owner question 9.
- *Reviewers:* decision (layout), consistency (msp).

**W-55 · Low · MSP product claims go beyond the app pages' own wording: every suite tab says "Available", and Cloudline is labelled "Microsoft 365 licensing".**
- *Pages / widths:* it365; the cloudline, control-panel and logbook pages.
- *Evidence:*
  - **"Available" badges:** content.json sets all six apps to "Available" (one badge per open tab). Yet the Control Panel page says "controlled pilot… remote enrollment remains a controlled Linux pilot", and the Logbook page says "controlled use" (app-pages.json:77-78, :109-110).
  - **Roadmap FAQ:** it is the last item and collapsed.
  - **Cloudline label:** "Microsoft 365 licensing" (app-pages.json:84) becomes Cloudline's page title, eyebrow and directory card, while its own page says "Cloudline does not currently sell licenses" (:93).
  - **Unfinished-features list:** it has drifted from the docs. README.md:127-131 and PRODUCT_STRATEGY_STATUS.md name patch rollback, EDR and macOS/Linux agents; the FAQ names different items.
- *Fix:*
  1. Give each tab the status its own app page states: "In operational use", "Controlled pilot" or "Invited operators".
  2. Confirm which unfinished-features list is current, and keep it labelled on the page (that is required).
  3. Rename Cloudline's label to "Microsoft 365 license administration" or "tenant administration". Not "Microsoft 365 administration": that is the managed service's name.
  The content.json FAQs also feed pricing and the FAQPage schema.
- *Reviewers:* msp (content).

**W-56 · Low · The 365 suite listings disagree: three orders, two sets of names, Cloudline missing from the tabs, sidebar links that all go to the same place, and a directory with an empty cell.**
- *Pages / widths:* it365 and the app pages.
- *Evidence:*
  - **Three listings:**
    - the "Connected tools" sidebar (desktop only, BA:143): Milepost, Safeharbor, Logbook, Coastmark. All four link to `#apps`, which opens on the Milepost tab;
    - the tabs: Devices, Support, Billing, Knowledge, Identity, Servers;
    - the directory: 8 West ID, Milepost, Coastmark, Safeharbor, Logbook, Cloudline, Control Panel, with longer labels.
  - **Cloudline** is left out of the tabs on purpose, because it is not live for everyone.
  - **Directory grid:**
    - it leaves an empty cell: 4+3 on desktop, 2+2+2+1 on tablet (app-pages.css:31, :42);
    - it links to the page you are already on, with no "current page" marking (`milepost--desktop-03.png`).
- *Fix:*
  1. Use one order and one label per app.
  2. Point each sidebar link at its app page (/milepost/ and so on).
  3. Add a Cloudline note to the directory, rather than an "Available" tab.
  4. Mark the current page's card with `aria-current` and a muted style, or make the seventh card span two columns.
- *Reviewers:* msp (layout, a11y, content).

**W-57 · Low · The Plenipo page keeps the old home header, gives no cost or edition information, and its future is unclear.**
- *Pages / widths:* plenipo; all widths.
- *Evidence:*
  - **Header:** "Services, How it works, For MSPs, Talk to our team" (plenipo/index.html:14; BA:64 uses the plain `header()`). These links go to `/#services`, `/#how` and `/#contact`, which are now home's managed-IT sections and its consultation form.
  - **Two "How it works" controls:** the hero's "See how it works" goes to `#how-it-works` on the page itself, while the header's goes to home.
  - **Competing gold buttons:** the header's "Talk to our team" and the hero's "Visit Plenipo".
  - **External links:** "Visit Plenipo" (twice) and "Explore Plenipo" (once) all go to plenipo.8westit.com. The page leaves cost and edition information to that site.
  - **Footer:** a plain "Sign in" pointing to ID.
  - **Context from the reviews:** on 2026-10-13 Frank froze the Plenipo desktop app and put Pleni first on getplenipo.com, but this page still describes the Windows app.
- *Fix:*
  1. First decide the page's future (owner question 12).
  2. If it stays, give it a small header of its own through `plenipo_template()`: How it works → `#how-it-works`, the visit action, and a home link.
  3. Use one label for the external action: "Get Plenipo for Windows" or "Open the Plenipo site".
  4. Add one line on cost and edition, supplied by the owner.
- *Reviewers:* msp (signup, content), consistency.

**W-58 · Low · Text as small as 10-12px on phones: the MSP price units and fine print, the 365 demo labels and the header product name.**
- *Pages / widths:* pricing, it365, the app pages; phone.
- *Evidence:*
  - **Pricing, 700px and below:** the price unit "/ tech / month" is 10px, and the MSP fine print 11px (westy.css:1768, :1799; `pricing--phone-05.png`, `pricing--phone-07.png`).
  - **365:**
    - progress step labels are 9.9px (.62rem, automation.css:330);
    - evidence labels and workflow meta are 11.5px;
    - calculator labels are 11.4px, on tablet too;
    - the hero preview caption is 11.7px (10.7px on tablet);
    - plan button text is 12px on phones.
  - **Header product name:** 10.6-11.5px (automation.css:297, :366).
  - Contrast is otherwise fine; the faint step numbers are W-60.
- *Fix:* set a 12-13px floor (.75-.8125rem):
  1. westy.css: price unit and plan-fit line at 13px, fine print at 12px.
  2. automation.css:
     - progress labels at .75rem. This also needs a layout change: "Investigate" at 12px does not fit a five-column grid on 360-390px phones;
     - calculator labels, captions, and the product name at .75rem at 360px and below;
     - plan buttons at .875rem.
  3. Regenerate for automation.css.
- *Notes:* These measurements contradict the CSS map's "smallest text 11.5-12.2px".
- *Reviewers:* decision (signup, a11y), msp (layout, a11y).

**W-59 · Low · Several pages' titles and meta descriptions do not describe what the page offers.**
- *Pages / widths:* home, services, service-area, blog, signin, 404.
- *Evidence:*
  - **Home:** title "Veteran-Owned IT Support in San Diego | 8 West IT" and description "IT support and AI computer care for…" (BA:108-109), while the plans are "not a human helpdesk". The exact wording is still a pending owner input (docs/CUSTOMER_TRIAL_LAUNCH.md:52-56).
  - **Services and service area:** their descriptions are near-identical identity lines that name no service.
  - **Blog:** its description promises managed IT, Microsoft 365, network and security guidance, while most posts are about MSPs and RMM tools (blog-core.js:552).
  - **404:** describes the old service list (the page is noindex, so it has no search snippet).
  - **Sign-in:** titled "Tenant Login | 8 West IT Suite" (also noindex).
- *Fix:*
  1. Owner to confirm the home title. Keep "Veteran-Owned" and "San Diego", for example "Veteran-Owned AI Computer Care in San Diego".
  2. Services: name the services offered. Service area: state the coverage. Blog: name both audiences.
  3. Update the JSON-LD descriptions to match, and keep exactly one description per page (the validator checks).
- *Reviewers:* entry (content), info (content).

**W-60 · Low · 365 accessibility details: identical 19px app links, faint step numbers, focus lost in the demo, and a link name that differs from its visible text.**
- *Pages / widths:* it365.
- *Evidence:*
  - **App links:** "Open app for authorized accounts (new tab)" in the suite panels is 314x19px and starts 2px under "Discover X", which fails WCAG 2.5.8 spacing by 0.5px. All six use the same name for six different hosts (BA:153).
  - **Step numbers:** the inactive progress numbers 2-5 are #647487 on #e8eff2, which is 4.11:1 (automation.css:127-128).
  - **Lost focus:** pressing "Continue reviewed example" at step 3, "Previous step" or "Show verified sample recovery" hides the button that was just pressed, and focus drops to `<body>` (automation.js:182-189).
  - **Link name:** "Play the Trail" has the aria-label "Play the 8 West Trail (opens in a new tab)", which does not contain the visible text (WCAG 2.5.3; tools/automation/trail.html:5).
- *Fix:*
  1. Make each app link a block with 10px padding and its own name, for example "Open Milepost sign-in (new tab)".
  2. Darken the step numbers: `.au-progress li > span{color:#536478}` (5.2:1).
  3. In `render()`: if focus was inside the demo before a user action, and the focused control is now hidden or disabled, move focus to the step heading (it already has tabindex=-1).
  4. Replace the "Play the Trail" aria-label with the visible text plus a hidden "(opens in a new tab)" span (`.au-sr-only`).
  5. Regenerate.
- *Reviewers:* msp (a11y).

**W-61 · Low · Trail details: a founding bar outside any page region, a vague link name, a nav item that reloads the page, a weak focus ring on the cream panel, and clipped art and badges on phones.**
- *Pages / widths:* trail.
- *Evidence:*
  - **Founding bar:** it sits before `<header>`, outside the header, main and footer regions, and its link reads only "Claim one →" (index.html:38-46).
  - **Nav:** "Play the Trail" links to `/trail/` itself, while "Play" and "Hit the road" open the game (:54, :68, :88).
  - **Labels:** aria-label sits on plain divs (:99, :152).
  - **Focus ring:** #18c9c4 (automation-theme.css:86) is 1.89:1 on the cream hero panel and about 2:1 on the bar.
  - **Phones:**
    - the hero art (1731x909) is cropped to fill 350x256, so the Road Runner and the van's wheel hide behind the route badge (`trail--phone-02.png`);
    - the story-number badge is clipped by 1px at the screen edge (13px gutter with the badge at left:-14px);
    - the footer wraps, leaving "Blog ·" at the end of a line (`trail--phone-03.png`).
- *Fix:*
  1. Wrap the bar in `<aside aria-label="Founding Crew offer">`, or move it into the header.
  2. Rename its link (W-19), with the arrow in an aria-hidden span.
  3. Rename the nav item "The Trail", or point it at the game.
  4. Drop the div labels, or add `role="group"`.
  5. Add `.trail-page .trail-landing-copy :focus-visible{outline-color:#082a59}`.
  6. On phones, let the art keep its proportions with `height:auto` plus aspect-ratio on the image. The reviewers' first suggestion, aspect-ratio on the container, clips the badge.
  7. Use 20px gutters, and draw the footer separators with `li:not(:last-child)::after`.
- *Reviewers:* msp (layout, a11y).

**W-62 · Low · Smaller layout issues on the MSP pages: letterboxed app logo cards, a 365 preview card off the gutters, uneven tab wrapping, two breadcrumb styles, and a faint "365" wordmark.**
- *Pages / widths:* it365, the app pages, plenipo.
- *Evidence:*
  - **App logo cards:** the hero logo `<img>` lacks `height:auto`, so the 1802x487 logo renders inside a 405x245 box. The white card is 311px tall for a 109px logo; 234px on phones; a 310px square at 820px (app-pages.css:13-14, :47-48; `milepost--desktop-01.png`).
  - **365 on phones:**
    - the preview card is inset 8px and 36px from the gutters;
    - Westy overlaps its edge and sits 7.5px from the screen edge;
    - the active row has no padding (automation.css:267, :321, :324).
  - **Tabs on phones:** the suite tabs wrap 5+1, leaving "Servers" alone; the scenario tabs form a 2x2 grid with a floating underline (`it365--phone-04.png`, `it365--phone-02.png`).
  - **Breadcrumbs:** Plenipo's has dark links and a regular-weight current page, while the app pages use blue links and a bold current page (plenipo.css:8 vs app-pages.css:2-4).
  - **Plenipo buttons:** on phones they are text-width, while the app pages' are full width.
  - **Wordmark:** "365" is #7ddcff on white, 1.55:1 (styles.css:2026-2028). Logotypes are exempt from WCAG, but it is faint.
- *Fix:*
  1. Add `height:auto` to `.ad-logo-panel img` (card 311→265px on desktop, 234→190px on phone; `min-height:0` at 760px and below).
  2. Align the 365 preview card to the gutters, with Westy in the normal flow, and pad the active row.
  3. Make the phone suite tabs a 3-column grid.
  4. Use the `.ad-breadcrumb` markup on Plenipo.
  5. Recolour "365" (#0b9b9c or #0a7f84) only with Frank's OK, because it is brand art.
  6. Regenerate.
- *Reviewers:* msp (layout), consistency.

**W-63 · Low · Smaller accessibility issues across the site: misused ARIA, a terms title that is not a heading, a hamburger icon that vanishes in high-contrast mode, anchors landing under the sticky header, and 20px footer links.**
- *Pages / widths:* home, free-trial, business-signup, family-signup, pricing, services, service-area, privacy, 404, blog.
- *Evidence:*
  - **Misused ARIA and names:**
    - aria-label sits on plain divs: home's hero orbit (index.html:11), the trust rows and hero cards on services, service area, 404 and privacy, and the blog's filter wrapper;
    - aria-label sits on a `<p>`: the 365 wordmark (pricing.html:55) and home's hidden bridge name;
    - alt text repeats visible names: "8 West IT logo mark" next to the H1, and "Milepost logo" and similar on the sign-in tiles;
    - the blog's `<aside>` region wraps only decoration;
    - arrow glyphs are read as part of link names ("← Compare plans", "Choose FamilyCare →").
  - **Terms title:** it is a `<strong>`, not a heading (family-signup.html:5, customer-packages.html:6), so heading navigation skips the terms (WCAG 1.3.1).
  - **High-contrast mode:** in Windows High Contrast the hamburger's three bars, drawn as background-only spans (styles.css:188-196), disappear, leaving an empty box. The button keeps its border and its name.
  - **Anchor offset:** `html{scroll-padding-top}` resolves to 84px/76px while the header is 97px/86px, so focused or jumped-to items land 7-13px under it (styles.css:38, :47).
  - **Link heights:** footer links are 20px tall and desktop header links 22px. They pass WCAG 2.5.8 only because of their spacing.
- *Fix:*
  1. Remove or replace the misused aria-labels, using `role="group"` where a label is useful.
  2. Use `alt=""` on decorative art next to visible names, and wrap arrows in `<span aria-hidden="true">`.
  3. Make the terms titles `<h3>` with matching styles; without a style override, h3 under `.automation-site` would be 1.4rem.
  4. Add `@media (forced-colors: active){.nav-toggle span{background:ButtonText;forced-color-adjust:none}}`.
  5. Add `html:has(.automation-site){scroll-padding-top:112px}` (100px at 900px and below).
  6. Give footer links `min-height:24px;padding-block:6px`.
  7. Regenerate wherever pages are generated.
- *Reviewers:* entry (a11y), decision (a11y), info (a11y).

**W-64 · Low · A blank 78px band sits under the footer on every tablet and phone page.**
- *Pages / widths:* every page that loads styles.css; tablet and phone.
- *Evidence:*
  - **Cause:** styles.css:2830-2833 sets `body{padding-bottom:78px}` inside the 820px media block. It reserves room for a phone `.action-bar` that no page uses (styles.css:2771-2840).
  - **Measured:** exactly 78 CSS px under the footer in every tablet and phone last slice: white, light grey on the signup pages, near-navy on pricing (`home--phone-10.png`, `it365--phone-12.png`, `business-signup--phone-03.png`).
- *Fix:*
  1. Delete the unused `.action-bar` block, including the body padding. styles.css is not hashed, so nothing needs regenerating.
  2. If a sticky phone button is wanted later (W-08), build it on purpose and keep it clear of the consent prompt.
- *Reviewers:* entry (layout), decision (layout), msp (layout, perf), consistency.

**W-65 · Low · Legacy page polish: dark-theme decoration on light sections, the avatar's "WEST" lettering cut off, and long centred intro paragraphs.**
- *Pages / widths:* services, service-area, privacy, 404, blog.
- *Evidence:*
  - **Dividers:** the timeline dividers curl at their ends, because a 12px corner radius meets a top border (automation-theme.css:63-64 vs styles.css:487-491).
  - **Shadows:** heavy dark shadows (styles.css:437-446, :33) read as grey smudges on white and stop in hard lines at section edges (`blog--phone-02.png`, `blog--desktop-01.png`).
  - **Avatar:** in assets/avatar-light.svg the tops of "WEST" (60px, baseline y=112) merge into the white shield border, so at the 360px hero size the T reads as an I (`404--phone-02.png`).
  - **Intros:**
    - centred `.section-heading p` lines run up to 104 characters, and 9-10 lines on phones;
    - a link sits flush under the sentence before it;
    - `.approach` and `.contact` share one background, with about 190px of unexplained space between them.
- *Fix:*
  1. Apply the corner radius to `.service-card` only.
  2. Use the light hover shadow (automation-theme.css:65) for cards on light pages, and fix the blog hero's clipped glow.
  3. Lower and shrink the "WEST" text. It is brand art, so it needs the owner's OK; save it under a new name and update the references, including blog-core.js:457, :481 and :602.
  4. Intros: `max-width:68ch`, left-aligned at 820px and below, with 12px between consecutive paragraphs.
  5. Give `.contact` a white background or a top rule.
- *Reviewers:* info (layout).

**W-66 · Low · Privacy page: four narrow columns on desktop, jargon under a "plain language" headline, and no mention of where account and payment data go.**
- *Pages / widths:* privacy.
- *Evidence:*
  - **Layout:** four 279px cards with 225px text columns (22-35 characters per line), all 652px tall with up to 360px of empty space (`privacy--desktop-02.png`). On tablet it becomes a single 94-104 character column.
  - **Jargon:** the H1 says "Plain language about what this website collects.", but the text uses phrases like "non-reversible keyed hashes of the sender IP and email" and "bounded referring-source category" in paragraphs of 93-105 words (privacy.html:103-122, :172-175).
  - **Missing scope:** the business signup page links here as "Privacy information", but this page never names 8 West ID or says that signup, accounts and payment happen there (privacy.html:94-96, :149-151).
- *Fix:*
  1. Use one reading column of about 560-600px. 760px would bring back the long lines.
  2. Split the first card into three short parts: what is collected, where it goes, how long it is kept.
  3. Restate the analytics paragraph in plain words, with a short technical line after it.
  4. Add a short "Creating an account" card naming 8 West ID, with wording from the ID lead.
  5. Keep `id="analytics-preferences"`, the data hooks and the existing promises. Fix the invisible headings first (W-05).
- *Reviewers:* info (layout, content).

**W-67 · Low · The Service area page names no towns or on-site coverage, and largely repeats Services.**
- *Pages / widths:* service-area, services.
- *Evidence:*
  - **Cards:** "San Diego County and beyond", "Teams across time zones", "Remote support", "Small businesses".
  - **No on-site coverage:** line 147 says "Any hands-on work is scoped by location before it begins" without saying where hands-on work is offered.
  - **Repetition:** the "Who this suits" list repeats services.html:152-231, the two pages' secondary buttons point at each other, and both are top-level nav items.
  - **What it does name:** San Diego County, East County, the US, Canada, Mexico and North America.
- *Fix:*
  1. Add one owner-approved coverage statement: where on-site work is offered, and optionally the East County communities served.
  2. Consider folding the page into Services, but keep `/service-area.html` as a full page: it is one of the validator's fixed pages and has its own analytics category (service_area).
  3. Keep one nav entry.
  4. Use the approved identity line, and never "worldwide".
- *Reviewers:* info (content).

**W-68 · Low · signin.html ("Tenant Login") is linked from nowhere, uses jargon and three names, and its header sells MSP signup.**
- *Pages / widths:* signin.
- *Evidence:*
  - **Names:** the title is "Tenant Login | 8 West IT Suite", and the H1 "Your 8 West IT workspace." (signin.html:6, :50-51).
  - **Orphaned:** no page links to it. Only deploy.sh, analytics.js, the README, the validator and stamp-assets mention it, and it is noindex and not in the sitemap.
  - **Header:** "How it works, What you get, Pricing, Blog, Sign in, Get started", where "Get started" → `signup.php?plan=founding` (:35-42).
  - **Phones:** the four MSP app tiles stack one per screen (290px each, starting at y≈414).
  - **Safeharbor tile:** points at the staff app, not the customer portal (/portal/).
- *Fix:*
  1. Decide its role together with the sign-in labels (owner question 7). Either:
     - a two-button chooser ("Customer sign in" → the portal, "MSP sign in" → ID);
     - or an MSP launcher titled "MSP sign in", with the MSP header.
  2. Use compact tile rows on phones.
  3. Keep the path, noindex, canonical link and `PUBLIC_PATHS` entry; the validator and analytics depend on them.
- *Reviewers:* info (layout, content).

**W-69 · Low · Link previews are missing, oversized, cropped or in SVG.**
- *Pages / widths:*
  - free-trial, business-signup, family-signup: no og:image, twitter:card, og:site_name or theme-color;
  - home: a 1.88 MB square PNG on a large-image card;
  - services, service-area, privacy, the blog and posts: the og:image is an SVG, which most networks will not show;
  - app pages: the raw 1.1-1.3 MB logo PNGs, 3.7:1 wide, on a large-image card;
  - plenipo: a 2000px square;
  - trail: declares 1200x630 for a 1731x909 WebP.
- *Evidence:*
  - signup_page() (BA:191-199) emits only og:title, description, type and url.
  - Home's og:image is 8westit-square-20260907.png (index.html:4).
  - services.html:13-17 (and the same lines on the others) and blog-core.js:417-421 use assets/avatar-primary.svg.
  - app_page() sets the share image to the hero PNG (BA:78, :92).
  - The only existing 1200x630 corporate card says "IT support. Worldwide.", which conflicts with "Serving North America".
- *Fix:*
  1. Make one owner-approved 1200x630 corporate card (the logo on the funnel navy, 150 KB or less, no prices or claims; owner question 9) and per-app cards.
  2. Add og:image with width, height and alt, og:site_name "8 West IT, LLC", twitter:card and theme-color in signup_page(), shell(), app_page(), the hand-written pages and blog-core.js.
  3. Until the new card exists, the existing corporate square (with "summary" cards) is better than an SVG.
- *Reviewers:* entry (perf), decision (signup, perf), msp (perf), info (perf).

**W-70 · Low · Unused files slow every page: a Righteous font loaded for one hidden or small label, a dead stylesheet, and a mostly unused styles.css.**
- *Pages / widths:* home, pricing, free-trial.
- *Evidence:*
  - **Righteous:** home downloads Righteous-Regular.ttf (43 KB, about 23 KB compressed) for a 1x1px "8 West IT 365" that only screen readers get (index.html:28, styles.css:2017-2020). Pricing loads it for one 25px label in the MSP section. It is a TTF file.
  - **central.css** (8.6 KB): linked only on home, and it matches nothing (BA:115).
  - **styles.css** (87 KB raw, 16.5 KB compressed): about 90% matches nothing on home and Free Trial, but it holds the header, nav and consent-prompt styles.
- *Fix:*
  1. Add `.au-bridge .product-name{font-family:inherit}`, or drop the redundant hidden paragraph (BA:135).
  2. Load Righteous only on /8-west-it-365/. Avoid making a subset: under its open font licence a modified font may not keep the Righteous name.
  3. Remove the central.css link from shell(); make sure it emits nothing rather than `href=None`.
  4. Later, split a small base file out of styles.css. This is larger work, and no tests cover CSS.
- *Reviewers:* entry (perf), decision (perf).

**W-71 · Low · CSS and JS are rechecked with the server on every page view, even files whose names already change when their content does, and some files carry no version at all.**
- *Pages / widths:* all.
- *Evidence:*
  - **Cache rule:** .htaccess:47-49 sends "no-cache, must-revalidate" for html, css and js. Live CSS shows cf-cache-status EXPIRED and a 304 check on each view.
  - **Versions:**
    - seven of the nine CSS/JS files already carry a content hash (BA:34-39), but /styles.css and /analytics.js have none;
    - pricing references its westy and script files without a version;
    - automation-theme.css uses hand-set date stamps (?v=20260918 and ?v=20260918-1);
    - the Righteous font is sent with no Cache-Control header at all.
  - **Cost:** about one extra round trip per later page view, since the 304 checks run in parallel.
- *Fix:*
  1. In .htaccess, give URLs with a real content hash `public, max-age=31536000, immutable`, inside the existing FilesMatch block or an `<If>`. Match only 8-character hex hashes.
  2. Convert the date-stamped references to hashes first; otherwise ?v=20260909 and ?v=20260918 would be frozen in caches for a year.
  3. Hash styles.css and analytics.js through the generator (BA), not stamp-assets.py, which rewrites generated pages and would break `--check`.
  This ships only after the hold is resolved.
- *Reviewers:* entry (perf), decision (perf), msp (perf), info (perf).

**W-72 · Low · Search metadata is unreliable: stale or auto-stamped sitemap dates, impossible post dates, and scattered structured data.**
- *Pages / widths:* sitemap.xml, home, free-trial, services, service-area, the blog posts, plenipo.
- *Evidence:*
  - **Sitemap dates:**
    - home, 365, pricing, services and service-area say 2026-09-19, although they changed on 2026-10-22 (commit e48f551 edited the sitemap but not its dates);
    - /start-here/ says 10-02 instead of 10-22;
    - /plenipo/ has no date;
    - the blog tool stamps today's date on every static URL whenever a post is published (blog-core.js:750).
  - **Post dates:** 8 of 10 posts have a modified date (July 1-2) earlier than their published date (July 6-27).
  - **Structured data:**
    - home, services and service area each declare a separate ProfessionalService, with different descriptions and no shared ID, logo or image;
    - the Free Trial page has none;
    - Plenipo shows a breadcrumb without BreadcrumbList data.
- *Fix:*
  1. In blog-core.js, omit lastmod for static pages, or use git commit dates.
  2. Emit dateModified as the later of updatedAt and publishedAt.
  3. Declare one business entity with a stable `@id` (https://8westit.com/#business) plus logo and image on home, and reference it from the other pages.
  4. Optionally add BreadcrumbList data to Plenipo.
  5. Add no customer price markup while ID owns prices.
  Regenerating with the blog tool rewrites every blog file, so review the diff.
- *Reviewers:* entry (perf), decision (perf), msp (perf), info (perf).

**W-73 · Low · The held pages are live, crawlable and in the sitemap, while the hold file says they must not go live.**
- *Pages / widths:* home, free-trial, business-signup, family-signup, pricing.
- *Evidence:*
  - **The hold:** deploy/PUBLICATION_HOLD says the homepage, Free Trial, business and family signup and pricing pages "must not go live until the launch gates … are met".
  - **Live anyway:** the live site already serves them (Last-Modified Oct 17-22), matching the repository apart from Cloudflare's email obfuscation.
  - **Crawlable:** they have no robots meta tag, robots.txt allows crawling, and the sitemap lists /start-here/, /business-signup/ and /family-signup/ (blog-core.js:741-743).
- *Fix:* owner decision (open question 1). Choose one:
  - launch, deleting the hold file in the launch PR;
  - roll the live site back;
  - or noindex /start-here/, /business-signup/ and /family-signup/ only, never home or pricing, and drop them from the sitemap until launch.
- *Reviewers:* entry (perf).

**W-74 · Low · Short URLs such as /pricing return 404, but the validator treats them as valid.**
- *Pages / widths:* pricing, services, service-area, privacy, signin.
- *Evidence:*
  - **Live 404s:** /pricing, /services, /service-area, /privacy and /signin all return 404, because .htaccess has no rule for addresses without ".html".
  - **Validator gap:** validate-westalytics-surface.mjs accepts links without ".html" if the ".html" file exists. An automated edit that added `href="/pricing"` would pass CI and break on the live site.
  - **What works:** folder addresses such as /business-signup redirect correctly, and no page links to the short forms today.
- *Fix:*
  1. Add 301 redirects (for example ^pricing/?$ → /pricing.html) next to the existing redirects in .htaccess.
  2. Make the validator require ".html", or match what the server does.
  3. Keep /pricing.html as the canonical address.
- *Reviewers:* decision (perf).

### Where the maps and the findings disagree
- **Funnel map:** it says "only family Start buttons are above the fold, on desktop". On tablet, the business Start button (y=930) and both family buttons (y=772) are also in the first screen (report.json).
- **CSS map:** "Smallest text 11.5-12.2px". The findings measured 9.9px (365 step labels on phones), 10px (MSP price units on phones), 10.6px (the 365 header name at 360px and below) and 10.9px (the home hero caption) (W-58, W-46).
- **CSS map:** consent prompt "361px at 390x844 (43%)". The entry reviewers measured 337px (40%) on home. Both hold, depending on whether Inter had loaded.
- **Constraints map:** it reads privacy.html's "thirteen approved interactions" against the code's 16 as a mismatch. The three central_* events cannot fire from any current page, so 13 is correct today; the real issue is that the number is kept by hand (W-37).
- **Constraints map:** "No HTML may reference googletagmanager.com or google-analytics.com (true today); add no third-party scripts". That is true of the repository, but the live site gets an edge-injected Cloudflare analytics script and email-obfuscation script (W-36).
- **Constraints map:** "The Founding cohort is 36; show no place count unless it matches ID". Trail shows 36 from a static file, and one verifier saw ID's live signup page say "35 Founding Crew places left" on 2026-10-31 (W-19).
- **Funnel map:** it calls `/trail/` an orphan. No 8westit.com page links to it, but the live Trail game does (W-04).

---
## 4. Constraints a redesign must keep

### 4.1 Tests and CI
CI (`.github/workflows/checks.yml`) runs only on pull requests and manual runs. It has five steps:
1. **Unit tests:** `python -m unittest discover -s tests -p 'test_*.py' -v` covers privacy, signup links and the contact form. The inquiry tests need Linux with PHP mbstring.
2. **Generator check:** `python tools/build-automation.py --check` requires every generated page to match the generator's output exactly.
3. **Page validator:** `node scripts/validate-westalytics-surface.mjs` checks 15 fixed pages plus the blog posts. The fixed pages are index, start-here, business-signup, family-signup, central, plenipo, 8-west-it-365, trail, services, service-area, pricing, privacy, signin, 404 and blog/index.
   - Each page must have valid UTF-8, exactly one non-empty `<title>`, one `<h1>`, one meta description, balanced comments, and internal `href`s that resolve.
   - It skips `#` links, ignores query strings and fragments, and accepts a link without ".html" when `<name>.html` exists, although the live server returns 404 for those (W-74).
   - It does not check `src` attributes, and it does not cover the seven app pages.
4. **JavaScript syntax:** `node --check` on script.js, automation.js, automation-data.js, westy.js and analytics.js. blog/blog.js is not checked.
5. **PHP syntax:** `php -l` on api/inquiries.php, ops/inquiries.php and ops/deliver-inquiries.php.

What CI does not catch:
- No test checks CSS, copy, branding or terms; those tests were removed in #39 (2026-10-18), so docs and review hold them now.
- `--check` cannot see a `str.replace` that silently stopped matching, or an unresolved `@@TOKEN@@`. Grep the built output instead.

### 4.2 The signup link contract (`tests/test_privacy_and_signup.py`)
- **Customer links:** the test counts every `<a href>` that contains `customer-signup.php`.
  - business-signup/index.html: exactly 1 link, `https://id.8westit.com/customer-signup.php?offer=small_business_essentials&offer_version=1&seats=3`.
  - family-signup/index.html: exactly 2 links, in this order: `…?offer=home_family_care_2&offer_version=1&extra_pcs=0`, then `…?offer=home_family_care_5&offer_version=1&extra_pcs=0`.
  - The scheme, host, path and query keys must match exactly: no utm, coupon, price or other extra keys, and no fragment. A second link on these pages fails the test, so move or restyle the one link instead.
- **MSP links:** pricing.html must contain exactly 4 links containing `id.8westit.com/signup.php?`, in the order `plan=founding`, `crew`, `fleet`, `harbor`. The generator already turns the template's founding "Get started" header link into the "Free Trial" link to `/start-here/` (BA:251), so adding a fifth fails. Links on other pages (365, Trail, signin) are not counted.
- **Card route:** the plan cards on home, `/start-here/` and pricing link to `/business-signup/` and `/family-signup/`. This is the documented route (docs/CUSTOMER_TRIAL_LAUNCH.md:25-27); changing it is owner question 2.
- **No price logic on the site:** the website sends no price, currency, trial length, coupon, tenant or identity, and ID owns quantities (`seats=3` and `extra_pcs=0` are only defaults). So the site has no seat or PC selector, no total and no date helper.

### 4.3 Analytics and consent (`analytics.js`; the tests pin these)
- **Event names:** events are sent only through `trackEvent("<name>"`, and only these 16 names are allowed: central_explored, central_coverage_viewed, central_signin_clicked, consultation_button_clicked, contact_email_clicked, milepost_login_clicked, service_link_clicked, blog_link_clicked, signup_link_clicked, suite_signin_clicked, sandbox_opened, sales_email_clicked, pricing_link_clicked, trail_game_opened, westy_example_completed, inquiry_submitted. A new name fails the test, and also needs a privacy.html update and a review.
- **Consent defaults:**
  - seven consent storages default to `CONSENT_DENIED`;
  - the Google tag is requested only after "Allow analytics" (`if (googleTagRequested || consentState !== CONSENT_GRANTED) return;`);
  - `allow_google_signals: false` and `allow_ad_personalization_signals: false`;
  - no `url_passthrough`.
- **Banned strings:** analytics.js must not contain textContent, innerText, innerHTML, FormData, link.href, user_id or user_properties, not even in comments. Read links with `getAttribute("href")`.
- **Exact hrefs it recognises.** Renaming one fails no test, but the data is lost:

  | Link href | Event |
  |---|---|
  | `#contact`, `/#contact` | consultation_button_clicked |
  | `https://id.8westit.com/signup.php…` | signup_link_clicked (plan taken from `?plan=`) |
  | any other `https://id.8westit.com…`, including customer-signup.php | suite_signin_clicked |
  | `https://safeharbor.8westit.com…` | sandbox_opened |
  | `https://8wt.8westit.com/` | trail_game_opened |
  | `mailto:sales@…` | sales_email_clicked |
  | any other `mailto:` | contact_email_clicked |
  | `https://support.8westit.com/` (root only) | milepost_login_clicked |
  | `/pricing.html`, `pricing.html`, `#pricing` | pricing_link_clicked |
  | `/services.html`, `/service-area.html`, `#security` | service_link_clicked |
  | `/blog/…` | blog_link_clicked |

- **Where a click came from:** `source_area` is taken from the nearest matching container: .founding-bar, .site-header, .trail-home-section, .trail-landing-hero, .trail-story, .trail-workflow-section, .hero, #pricing or .pricing-grid, #how, #apps, #answers, #services, #milepost, #security, #contact or .contact, .site-footer, and otherwise "page". If headers or footers change, keep `.site-header` on the header and add `site-footer` to footers.
- **Page setup:** every page needs `<link rel="canonical" href="https://8westit.com/…">` and `/analytics.js`. pageContext knows home, 365, trail, pricing, services, service-area, signin, privacy, the blog, posts and central. Every other page (start-here, the signup pages, plenipo, the app pages) is logged as `not_found` (W-51).
- **Hooks to keep:**
  - `[data-analytics-preferences]` and `[data-analytics-preference-status]` on privacy.html;
  - the `.analytics-consent*` classes, and `.button-primary` and `.button-secondary`, which style the prompt analytics.js adds to the page;
  - the CustomEvents `westy:example-completed` and `westy:inquiry-accepted`;
  - the forms' `data-inquiry-form` and `data-inquiry-kind` (only `consultation` and `walkthrough` are accepted).
- **privacy.html promises:**
  - "We do not use this website to collect payment details, client portal passwords, or sensitive operational data";
  - "A signup-link click does not mean an account or purchase was completed";
  - the Google tag "makes no Google network request until you allow analytics".

  So: no payment or password fields, no new third-party scripts, embeds or pixels, and no googletagmanager.com or google-analytics.com in the HTML. The Measurement ID G-33982TC49Q stays unchanged.

### 4.4 Generated pages and how to edit them
- **What the generator writes:** `tools/build-automation.py` (BA) rewrites 16 files on every run: index.html, start-here/, business-signup/, family-signup/, pricing.html, 8-west-it-365/, plenipo/, central/ (a retirement notice), the seven app pages and automation-data.js.
- **Where to edit each page.** Edit the sources, never the output:
  - **Customer flow:** tools/automation/{free-trial, business-trial, family-signup, customer-packages, customer-faq}.html, signup.css and BA (docs/CUSTOMER_TRIAL_LAUNCH.md:122).
  - **Home:** `home()` (BA:128-136) is only a placeholder. The visible home copy lives in the replacement values of the exact-string patches at BA:215-231.
  - **Pricing:** tools/automation/pricing-page.html (the MSP half) plus the patches at BA:236-255. Its template FAQ is replaced from content.json at BA:242.
  - **365:** product() (BA:156-163), tools/automation/{plans,trail,walkthrough-form}.html and content.json.
  - **App pages:** app-pages.json and app_page() (BA:73-103).
  - **Plenipo:** plenipo-page.html, through plenipo_template().
- **After editing:** run `python tools/build-automation.py`, then `--check`. Pages embed `?v=<sha256[:8]>`, so rebuild after editing any of these:
  - the versioned CSS and JS: automation.css, signup.css, app-pages.css, plenipo.css, central.css, script.js, westy.js, automation.js, automation-data.js;
  - content.json or app-pages.json;
  - the image constants.
- **Exact-string traps.** These patches fail silently, so check in code that each replacement happened, and grep the built output:
  - the `header()` text must stay in step with `signup_header()` (BA:164-170) and the home header swap (BA:218);
  - `footer()`'s `<a href="https://id.8westit.com/">Sign in</a>` must stay in step with `customer_signin_links()` (BA:171-174);
  - BA:219 and 223-224 (line 224's search string is line 223's output);
  - `id="services"` and its h2 (226-227), and the `id="contact"` section tag (216, 230);
  - pricing's template tags (244-251);
  - `app_page()` rewrites only `href="#contact"` (BA:88) and the footer's "Pricing" link (BA:89).
- **Tokens and files:** a new `@@TOKEN@@` must be registered in `customer_template()` (BA:178-189) or `plenipo_template()` (BA:61-67). Keep exactly one `coastal-road-*.webp` in assets/automation, because BA:207 picks the first match.
- **Hand-written pages:** services.html, service-area.html, signin.html, privacy.html, 404.html and trail/index.html are edited directly. styles.css, automation-theme.css, westy.css, branding-20260907.css and analytics.js carry no version hash and are served no-cache.
- **Blog:** generated by the blog admin's `generateSite()` (tools/blog-admin/lib/blog-core.js). It rewrites blog/index.html, every post, posts.json, rss.xml, blog.js and sitemap.xml from scratch. CI never runs it.
- **stamp-assets.py:** tools/stamp-assets.py rewrites 9 pages in place, three of them generated. Its stamps survive only if the generator's own literals match.
- **New files or routes:** add them to `PUBLIC_PATHS` (deploy/deploy.sh:31-40; unlisted files silently do not ship), `staticUrls` (blog-core.js), the validator's `fixedPages` and analytics `pageContext`.
- **Images:** give new images content-hashed filenames and never overwrite an existing one; images are cached for 7 days (.htaccess:51-53).
- **Logo fallback:** do not rename `assets/brand/corporate/8westit-horizontal-transparent-20260909.png`. branding-20260907.css sizes the logo with `[src*="…"]` selectors that match its filename.

### 4.5 Approved prices, terms and wording
- **Small Business Essentials:** $29 USD per paid employee per month, minimum 3 ($87/month), with one supported Windows PC per paid employee.
- **FamilyCare:**
  - $39 per household per month with 2 supported Windows PCs, or $69 with 5;
  - an extra PC is $15/month;
  - up to 6 accounts, including the owner;
  - a family account adds no covered PC.
- **Terms:**
  - a payment method at signup, seven free days, first billing on day 8 unless canceled, then monthly renewal;
  - short forms in use: "Payment method required. First bill on day 8 unless canceled." and "7 days free. Payment method required. First bill on day 8 unless canceled.";
  - ID's signup must show the exact price, dates and cancellation steps. The website calculates no billing date and is never the authority on price.
- **What is promised:** Westy AI computer care and licensed Windows protection.
- **Never claim:** a human helpdesk, Microsoft 365 licenses, Mac or mobile support, parental controls, unlimited AI, automatic fleet installation, a live Central app, a "v2.0 live" badge, or "No payment details are required".
- **Required qualifiers:** connected actions "require setup and supported tools", and protection "requires installation and activation". Westy advises and drafts.
- **Needs owner approval:** testimonials, ratings, urgency, "cancel anytime", "no card", or security promises.
- **MSP plans (separate and unchanged):**
  - Founding Crew $39, Crew $49, Fleet $79, Harbor $119 per technician per month;
  - unlimited endpoints, no technician minimum, no setup fee;
  - the Founding cohort is 36, and the site shows no place count unless it matches ID;
  - keep "Westy drafts. You decide." and the 365 page's list of unfinished features.
- **Identity line:** "Veteran-owned · Based in San Diego / East County · Serving North America". "Worldwide" belongs to the MSP product.
- **Labels:** "Free Trial" (the URL stays `/start-here/`), "Customer sign in" → `https://safeharbor.8westit.com/portal/` and "MSP sign in" → `https://id.8westit.com/`. These are required in all five customer-page footers and in pricing's navigation.

### 4.6 The publication hold
- **The block:** `deploy/PUBLICATION_HOLD` is in main. `deploy/deploy.sh` refuses to deploy any commit that contains it (`--check` still runs), and it deploys only commits on origin/main. While main contains the hold, nothing can be shipped by the script, not even a fix to a page that is not held.
- **How it comes off:** the file is removed only in the pull request that launches the trial, or in one that takes the held pages out of main. Launch requires:
  - ID to confirm the offer keys, with passing onboarding tests;
  - the apps to deliver the trial, protection, payment, dates, cancellation and access;
  - the release owner to review the candidate, CI, docs and rollback.
- **For a redesign PR:** it can merge with green CI, but it must not delete the file. Colonel owns release sequencing, and the ID technical lead owns the release decision.
- **Already live:** on 2026-10-31 the live site was already serving the held pages (W-73).

### 4.7 Brand
- **Logo:** the supplied transparent horizontal mark (assets/automation/8westit-horizontal-f22937cb.webp, with the 2026-09-09 transparent PNG fallback and alt text "8 West IT, LLC"), unchanged and uncropped. Never place the retired boxed "IT 365" badge beside it. Resized copies of the same artwork need Frank's OK (open question 9).
- **8 West IT 365 identity:** the Righteous and Barlow Condensed fonts, and the tagline "Work where life takes you." as HTML text (never in body copy), stay inside /8-west-it-365/, the MSP product's own marketing pages. Home keeps one small coastal-woody bridge and no MSP funnel content.
- **Westy:**
  - keep the red-and-blue Interstate shield, the white border and gloves, the large eyes and the short blue legs;
  - use the approved WebP poses in assets/westy/2026;
  - text, prices and buttons are real HTML, never part of the art;
  - any animation needs a pause control and reduced-motion support;
  - he advises and drafts, and is never shown fixing a PC on his own, posting an invoice or moving money.
- **Fonts and colours:** Inter for content and controls. No current document fixes a palette, so match the current CSS, for example #071b2c navy and #f1b94f gold on the signup pages.

---

## 5. Design brief

### 5.1 Goals, in priority order
1. **Fix what is broken and live now.** Make every heading, link and button readable on services, service area, privacy, the blog and Trail (W-04, W-05, W-27). These fixes are CSS only and outside the customer funnel, and they remove the most visible defects. Shipping them still depends on the hold decision.
2. **Put the plan choice in the first screen of every signup page, at every width.** Show a price and a button on `/start-here/`, pricing and the business page, and remove the self-link and the header loop (W-01, W-06, W-07, W-09).
3. **Keep one obvious next step within reach on phones, wherever the visitor has scrolled.** Keep a persistent "Free Trial" in the header beside the menu, and make sure the analytics prompt does not cover it, within the opt-in rules (W-02, W-08).
4. **Put the terms and the next step beside every Start button:** payment method, billing on day 8 and renewal. Say that the account is created on 8 West ID, and add an identity line and a way to ask a question first (W-10, W-12, W-39).
5. **Give each audience one route from every page.**
   - Customer pages lead to the trial without detours.
   - MSP pages show the MSP price and plans, and link to MSP pricing.
   - Information pages offer both the managed-services contact and the trial.
   (W-03, W-11, W-15, W-17, W-18, W-19, W-20, W-22)
6. **One navigation system:** one header and one footer, with two link sets (customer and MSP), consistent labels and the approved sign-in labels (W-23, W-49, W-50).
7. **One visual system:** Inter everywhere, one type scale, one button style, one set of colour variables, one content width and gutter, and one phone menu (W-24, W-29, W-45, W-47, W-48).
8. **Faster pages:** right-size the logo, favicon, hero and app images, drop the unused PNG preload, and cache files whose names carry a content hash (W-25, W-26, W-32 to W-35, W-71).
9. **Meet WCAG 2.2 AA throughout:** contrast, visible focus, reflow, target size and semantics (W-13, W-27, W-28, W-60, W-63).
10. **Make the result measurable,** once the owner approves (W-51).

### 5.2 What must not change
- **The signup link contract:**
  - the exact URLs, counts and order (section 4.2);
  - the plan cards' route through `/business-signup/` and `/family-signup/`, unless Frank decides otherwise;
  - no prices, quantities, totals or dates computed on the site.
- **URLs:** `/start-here/`, `/business-signup/`, `/family-signup/`, `/pricing.html`, `/8-west-it-365/`, the app-page paths, and the validator's fixed pages (an external Westalytics tool maps them).
- **Copy:** the approved prices, terms and labels (section 4.5); the MSP prices and plan parameters; "Westy drafts. You decide."; and the 365 page's list of unfinished features.
- **Analytics:** the events, consent defaults, hooks and the hrefs analytics counts (section 4.3). The analytics prompt stays opt-in, with equal Decline and Allow buttons and the privacy link.
- **How pages are edited:** generated pages change only through BA and its templates, followed by a regenerate; the blog changes only through the blog tool.
- **The publication hold file:** no PR deletes it except the launch PR.
- **Brand and privacy rules:** section 4.7. No third-party scripts, embeds or pixels, and no payment or password fields.

### 5.3 Open questions for Frank
These are the decisions a designer should not make alone.
1. **Hold and release.**
   - May anything ship while `deploy/PUBLICATION_HOLD` is on main? The live site already serves the held pages, and the broken legacy and Trail pages are live too.
   - Who signs off? The docs name Colonel for sequencing and the ID technical lead for release.
   - If the launch is not soon: roll the live site back, or noindex the three trial pages? (W-73)
2. **Route length.**
   - May the home hero go straight to `/business-signup/` and `/family-signup/`, or should `/start-here/` stay the middle step?
   - Should `/start-here/` and pricing's customer section merge?
   - Should the cards ever link straight to 8 West ID? That changes the documented route, and until W-51 is fixed analytics would log those clicks as sign-ins. (W-01, W-11, W-40)
3. **8 West IT 365's main action.**
   - Self-serve first ("See plans", "Get started") or sales first ("Book a walkthrough")?
   - May the hero say "From USD $39 per technician per month", tied to Founding Crew availability? (W-03)
4. **The analytics prompt and the font.**
   - Where should the prompt sit: a bottom bar, a compact card or a top banner?
   - Should Inter be self-hosted instead of loaded from Google before consent? (W-02, W-24)
5. **Funnel measurement.** Log customer-signup clicks as signup_link_clicked with plan values, and add page categories, updating privacy.html to match? (W-51)
6. **Claims and copy that need approval:**
   - the Founding place count (the site says 36; ID showed 35) and "never goes up while you stay";
   - "Cancel anytime" on the MSP plans;
   - a contact line for questions before signup ("Questions before you start? info@8westit.com"), given the no-helpdesk rule;
   - "Fewer than 3 employees? Email us";
   - the home band's "Our team reviews the next step";
   - the home page title.
   (W-12, W-19, W-21, W-59)
7. **Sign-in labels and the sign-in page.**
   - Extend "Customer sign in" and "MSP sign in" to every page?
   - Keep signin.html, turn it into a chooser, or retire it? (W-49, W-68)
8. **App pages.**
   - Which apps may show a route to plans, given their invitation-only and controlled-pilot status?
   - Approved wording, from the ID lead, for how MSP signup and per-app access work, for the 8 West ID page. (W-18, W-55)
9. **Brand assets and palette.**
   - Do resized copies of the logo, favicon and Westy poses count as unchanged?
   - New share-image art?
   - Which palette and button style become the shared standard? (W-26, W-32, W-35, W-47, W-69)
10. **Information only the owners can supply:**
    - a definition of "supported Windows PC";
    - where customers use Westy;
    - cancellation wording;
    - the MSP billing terms (trial or not, card at signup, first charge);
    - where customers sign in after signup;
    - where on-site work is offered.
    (W-16, W-39, W-41, W-42, W-67)
11. **The Cloudflare analytics script and email obfuscation on the live site:** are they intended? If yes, disclose them and gate the script behind consent; if not, switch them off. (W-36)
12. **Scope of the customer site:**
    - Does Plenipo stay on home and keep its own page? The desktop app is frozen, and Pleni now leads on getplenipo.com.
    - Should the blog serve both audiences and carry Milepost calls to action?
    - Should Service area fold into Services?
    - Confirm "North America" (home) vs "worldwide" (365).
    (W-20, W-31, W-57, W-67)
