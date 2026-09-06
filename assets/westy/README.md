# Westy avatar slots on 8westit.com

Four slots on the homepage. All four currently point at the same shipped avatar
from `Seckcey/8_west_westy` (`westy/assets/westy-avatar.png`), which is already a
wave — so the live page looks finished today, and each pose can be dropped in as
the art arrives with no code change.

**To swap one in:** replace the file, keep the filename, redeploy. Nothing else
to edit.

| File | Where it appears | What Westy should be doing | Why |
|---|---|---|---|
| `westy-wave.png` | Hero, beside his speech bubble — and again large in the Westy section | **Waving hello**, friendly, facing the viewer | First time anyone meets him. The shipped avatar already does this, so this slot is genuinely done. |
| `westy-point.png` | Westy section, first bullet | **Pointing at something off to one side**, as if gesturing at a screen | The point is that he knows which screen you are on. A pointing pose says "this thing here", which is the whole claim. |
| `westy-approve.png` | Westy section, second bullet | **Holding out a card, clipboard or tray** toward the viewer, offering it | This is his hard boundary: he drafts, you approve. A pose that *offers* rather than *does* is the visual version of the sentence. If only one new pose gets drawn, make it this one. |
| `westy-heal.png` | Westy section, third bullet | **Tour-guide pose** — beckoning, or showing the way | Onboarding a new hire. Currently named for an earlier idea; the filename is kept so the markup does not need changing, but the pose wanted is "come with me". |

## Generating a new pose

Ask for a **solid magenta `#FF00FF` background**, never a transparent one. An
image model cannot output alpha, so "transparent background" makes it paint a
picture *of* a checkerboard — fully opaque, and within two levels of Westy's
white sticker outline, which makes it impossible to key out without eating the
outline. Magenta appears nowhere on him, so it lifts perfectly.

Also ask for **no drop shadow on the background**; the page adds one in CSS.

Send the magenta original and it gets keyed and normalised with
`key_westy.py` (in the session scratchpad). Two things that script has to get
right, both learned the hard way:

- **Magenta needs red and blue to be roughly equal**, not just "red high, green
  low". Westy's red band is `RGB(249, 3, 33)` and a looser test destroys it.
- **Normalise on standing height, not the longer side.** Scale by the longer
  side and the waving pose — arm fully out, wider than tall — shrinks to fit,
  so Westy visibly changes size between poses.

## Specs

- **Square**, transparent PNG. The shipped avatar is 274×274 and that is fine.
- Rendered at **240px** in the hero stage and **62px** in the bullets, so it has
  to stay legible small — keep him large in frame, avoid thin details.
- A soft drop-shadow is applied in CSS; the file itself should have none baked in.
- Keep the interstate-shield silhouette recognisable at 62px. That shape is what
  ties him to the 8 West mark.

## Ideas worth drawing later

Not wired up, but each has an obvious home if the art exists:

- **Westy with a wrench, beside a healed ticket** — the self-healing section
  currently has no character in it at all, deliberately, because that section is
  about unattended machinery. A small Westy at the end of the log, approving,
  would soften it without undermining it.
- **Westy asleep / off-duty** — for the 2am framing in the self-healing copy.
- **Westy holding a price tag** — for the pricing section.
- **A worried Westy** — for the 404 page.

## The one rule for his copy

Westy **advises and never acts**. Every line he speaks on the site has to stay
inside that, because it is the product's actual boundary
(`westy/westy.php`, founder directive 2026-07-29) and it is the strongest thing
we can say to a buyer who has been sold AI before. Do not write him saying he
fixed, changed, deployed, or decided anything.
# September 2026 frontdoor artwork

The redesigned homepage and 365/pricing pages use the six content-hashed WebP
assets under `2026/`. The two coastal scenes, large waving/approval poses and
three-service illustration follow the approved Westy concepts; the point pose
is an optimized version of the established asset. See
`docs/design/westy-redesign-2026-09-06/` for references and prompts. Update the
filename hash and every HTML/CSS reference when replacing an asset. These new
files do not use the historical magenta-key workflow described below.
