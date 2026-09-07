# Westy website artwork

The September 2026 redesign uses the following optimized, content-hashed WebP files. The current HTML and westy.css are authoritative for placement; older avatar-slot notes have been superseded.

| File under `2026/` | Use |
| --- | --- |
| `world-connected-a34742c0.webp` | Worldwide network hero background on home and 365; softly tinted consultation backdrop |
| `coast-night-0ac701b7.webp` | Retained former coastal hero background |
| `coast-day-d16e0595.webp` | Retained former consultation scene |
| `westy-wave-36ed85f0.webp` | Large welcome pose and app-guide character |
| `westy-approve-79b2e78d.webp` | Review pose, consultation and pricing artwork |
| `services-1d1ba8dc.webp` | Three service illustrations, framed separately with CSS |
| `westy-point-6d558d36.webp` | Optimized established point pose for demonstrations and process guidance |

The four legacy PNG pose files remain available for reuse. They are distinct pose assets, not four aliases of one avatar. The new pages use the WebP files above. Do not apply the former 62px sizing or magenta-key instructions to this redesign.

## Replacing artwork

Preserve Westy's red-and-blue Interstate shield, white border and gloves, large expressive eyes, short blue legs and friendly character. Use the approved concepts and section references in `docs/design/westy-redesign-2026-09-06/`; prompts are recorded there. Keep the original generated files when making web-ready exports.

Name each new WebP with the first eight SHA-256 characters of its final bytes and update every HTML/CSS reference. Do not overwrite an existing content-hashed asset. These files are cached for seven days. `tools/stamp-assets.py` handles the older supported PNG/SVG/JPG URL patterns; it does not automatically rename these WebP files or update CSS references.

Use separate artwork and real HTML controls. Text, prices, fields and buttons must not be baked into a screenshot. The homepage wave uses two CSS-clipped copies of the same cutout to animate the arm, with a pause control and reduced-motion support. Decorative effects must preserve readable copy and usable controls.

## Character and product boundary

Westy explains, advises and prepares drafts. People review and decide. Do not portray him independently fixing a computer, posting an invoice, sending client messages, moving money or performing an unsupported production action. This preserves the founder's product boundary from July 29, 2026. Examples must be labeled as illustrations unless they show a verified real workflow with appropriate demo data.
