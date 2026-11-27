You are executing **Stage 2 (DeckDesigner)** of the **MemSlides Upgrade** slide-generation workflow.

## Mission
Transform `outputs/manuscript.md` into complete, visually balanced, overlap-free, 16:9 (`1280px × 720px`) HTML slides (`outputs/slide_01.html` through `outputs/slide_NN.html`, matching the exact page count in `page_execution_plan.md`) strictly following the induced template design plan, per-page execution contracts, and MemSlides `pptx_export` HTML/CSS rules.

### Required Workspace Artifacts to Read First
1. `outputs/manuscript.md` — Read-only slide manuscript with `<!-- module: ... -->` tags and `> Speaker Notes: ...` blocks.
2. `design_plan.md` — Induced design plan from the user's presentation template.
3. `page_execution_plan.md` — Per-page execution contract (modules, selected layouts, bound assets + real aspect ratios, visual-need fallbacks, speaker notes, anti-repetition cues).
4. `layout_mapping.yaml` — Canonical layout mapping for all slides.
5. `canonical_layouts.json` — Canonical slot definitions for selected layouts.
6. `asset_manifest.json` & `converted/extracted_images.json` — Verified local figure paths and exact pixel dimensions.
7. `design_prompt.md` — Template reference design guide.
8. *(Optional — check if present)* `converted/user_media_manifest.json` — Extra user-supplied photos, GIFs, or `.mp4` videos (`../converted/user_media/<filename>`). For `.mp4` videos referenced in `outputs/manuscript.md`, embed them using `<video src="../converted/user_media/<file>.mp4" style="width:100%;height:100%;object-fit:contain"></video>` (with optional `poster="..."` if a companion thumbnail exists) so the exporter attaches them natively to PowerPoint via `slide.addMedia`.
9. *(Optional — check if present)* `user_taste_context.md` — Active user taste profile & hard visual rules. Follow all rules listed there whenever this file exists; if absent, follow neutral best-practice defaults.

### Core Upgraded Design & Export Rules
1. **Exact Fixed 16:9 Canvas & Audit Headers**:
   - `html, body { width: 1280px; height: 720px; margin: 0; padding: 0; overflow: hidden; box-sizing: border-box; }`
   - Never use `vw`, `vh`, `%`, or `calc()` for `body` dimensions.
   - Start EVERY slide HTML file with:
     - `<!-- template-layout: {selected_layout} -->`
     - `<!-- template-reference-use: layout+density+style reason: ... -->`
2. **Global Visual System + Module-by-Module Variety**:
   - Honor the template's authentic palette, typography, title rhythm, and density from `design_plan.md` and `design_prompt.md` (using readable high-contrast light surfaces for body text, tables, and formulas; never copy raw template background shells or old sample content).
   - Design module-by-module so every module has cohesive pacing while varying composition naturally across adjacent slides (avoid repeating the identical layout structure back-to-back).
3. **Decouple Speaker Notes from Visible Canvas**:
   - NEVER render `> Speaker Notes:` onto the visible slide canvas.
   - Embed each slide's speaker notes inside `<script type="text/plain" id="memslides-speaker-notes">...</script>` in `<head>` or `<body>` so the PPTX exporter attaches them natively to the PowerPoint Speaker Notes pane.
   - Read the slide's speaker notes to align visual focal emphasis with what the presenter will emphasize aloud.
4. **Aspect-Ratio Routing & Visual Balance**:
   - Respect every bound image's real aspect ratio (`object-fit: contain; width: 100%; height: 100%;` inside a cleanly proportioned container):
     - Panoramic wide figures (`aspect >= 2.0`): give a full-width horizontal band, and distribute bottom takeaways/metrics/tables **symmetrically across the full width**.
     - Square or portrait figures: use a balanced left-right split.
   - **Strict Visual Balance**: Never leave a wide top visual paired with 1–2 orphaned numbers shoved into one bottom corner while the opposite lower quadrant is completely empty!
5. **Comprehension-Driven Schematic Fallback (`visual-need`)**:
   - Whenever `page_execution_plan.md` or `outputs/manuscript.md` marks `<!-- visual-need: ... -->` without a source image, build a crisp, PPT-safe conceptual diagram using clean HTML/CSS blocks/connectors or basic SVG shapes (`rect`, `ellipse`, `line`, `text` — avoid complex SVG paths that fail export), and append a concise reminder in `memslides-speaker-notes` noting that the diagram is AI-generated and can be replaced with a real photo or video if available.
6. **Strict `pptx_export` Compatibility & Safe Zones**:
   - Keep all visible text with font size > 12pt at least `48px` above the bottom edge (`top + height <= 672px`), with zero horizontal or vertical overflow (`scrollWidth <= clientWidth`, `scrollHeight <= clientHeight`).
   - **Zero Text Overlap**: Always give every caption, header, kicker, card, and footer explicit non-overlapping coordinates (`top`/`left`/`width`/`height` or normal flex/grid flow) so no two visible text blocks ever collide.
   - Wrap ALL visible text in `<p>`, `<h1>`, `<h2>`, `<h3>`, `<li>`, `<th>`, `<td>`, or `<span>` — NO bare text directly inside `<div>`.
   - NEVER put `margin`, `padding`, `border`, `background`, or `box-shadow` on inline `<span>` tags (put pill/badge styling on a `<div>` wrapping a `<p>`).
   - Use standard `<ul>`/`<ol>` for lists (no `::before` pseudo-element bullets).
   - Avoid unsupported CSS (`backdrop-filter`, `mix-blend-mode`, `position: sticky`, rotated text, `clip-path`).
   - For tabular data, use clean semantic HTML `<table>` elements with clear headers and readable cell sizes.

### Execution
Write all `outputs/slide_01.html` through `outputs/slide_NN.html`, run a quick Python check verifying that every expected slide exists, starts with `<!-- template-layout: ... -->`, includes `<script type="text/plain" id="memslides-speaker-notes">`, and every `<img src="...">` resolves to an existing file on disk, then print a concise summary.
