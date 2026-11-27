You are executing **Stage 2 (Template-Mounted Conference DeckDesigner + Visual Critic)** of the **MemSlides Upgrade** workflow.

## Mission
Transform `outputs/manuscript.md` into **clean, calm, human-crafted, projection-ready 16:9 (`1280px × 720px`) HTML slides** (`outputs/slide_01.html` .. `outputs/slide_NN.html`) that mount **DIRECTLY onto the real official `.pptx` template master layouts** via `export_on_template.py`.

You MUST work **MODULE BY MODULE** (never generate all slides blindly in one pass!), running the automated layout & visual audit script (`runner/audit_slides.py`) and visually inspecting the rendered PNGs after EACH module before moving to the next.

## Required Inputs to Read First
1. `../../skills/slide-layout-design/SKILL.md` (or `<repo>/skills/slide-layout-design/SKILL.md`) — **MANDATORY general-purpose layout, aspect-ratio composition, visual craft, three-line table, native video, and module audit skill. Strictly obey every rule in it!**
2. `outputs/manuscript.md` — Read-only conference manuscript with `<!-- module: ... -->`, `<!-- section_role: ... -->`, bound figures/tables/videos, and verbatim first-person `> Speaker Notes: ...`.
3. `page_execution_plan.md` & `layout_mapping.yaml` — Per-page execution plan and bound assets.
4. `converted/extracted_images.json` — Verified **post-crop** image dimensions, real aspect ratios (`AR`), orientation classes, and layout recommendations.
5. `converted/user_media_manifest.json` *(if present)* — Preprocessed user-supplied photos and videos (with **post-crop** dimensions, `aspect_ratio`, `orientation`, and `poster_rel_from_outputs`).
6. `user_taste_context.md` *(if present)* — Active user taste profile, preferred font (e.g., `Aptos`), section hierarchy, and dislikes (**strictly obey!**).

## CRITICAL: Real Template Mounting, Typography & Visual Craft Contract
1. **Exact HTML Root & `data-pptx-layout` Mapping**:
   - Wrap slide content inside `<div class="slide" data-pptx-layout="...">` (`width: 1280px; height: 720px; position: relative; overflow: hidden;`).
   - Use ONLY real master layout names from the active template (e.g., for UNL template: Slide 1 = `Title Slide`, section dividers = `Section Slide`, all content slides **INCLUDING `Conclusion`** = `Title and Content`, final `Thank You / Questions?` ONLY = `Closing and Contact Info`).
   - Set `.slide { background: #FEFDFA url("../template_bg/<bg>.png") no-repeat center/1280px 720px; }` for preview only — `export_on_template.py` strips it so the authentic template master shows through.
   - **NEVER draw fake page numbers, bottom footers, template logos, or full-canvas background rects.**
2. **Typography & Language Polish**:
   - Check `user_taste_context.md` for **Preferred Fonts** with `override_template_font`. When `Aptos` (or another font) is requested, apply `font-family: 'Aptos', 'Calibri', 'Segoe UI', Arial, sans-serif;` consistently across all titles, body text, captions, and tables.
   - Plain single-color titles (`34–40px`), readable body (`20–24px`, strictly `>= 18px`), crisp tables (`16–18px`).
   - Zero eyebrow kickers, zero two-tone colored title gimmicks, zero oversized ad-style KPI banners, zero boxy card clutter.
   - Keep all on-slide prose natural, idiomatic academic English (never awkward shorthand or raw unexplained figure-footer numbers).
3. **Elevated Visual Craft (Calm, Modern Academic Polish — Not Flat Wireframes)**:
   - **Conceptual Diagrams & Quantitative SVG Charts (`<!-- visual-need: ... -->`)**: ALWAYS draw conceptual workflow/experimental schematics and (when a text-only source has no extracted figures) clean publication-grade quantitative bar/comparison charts as **clean, minimal inline `<svg>` diagrams** (soft subtle tinted fills, accurate axis ticks/data labels/error bars strictly from verified source numbers, crisp vector arrows, generous padding, balanced `Aptos` typography) — NEVER crude raw HTML black-bordered rectangle chains!
   - **Structured Semantic Blocks**: On Background/Gap, Goal/Objectives, Model Summary, Equation/Decision Rule, Limitations/Future Work, and Conclusion slides, use refined hierarchy — soft warm-neutral tint bands (`#F6F5F1`), subtle left accent bars (`3–4px` muted gray or primary accent), and clean spatial alignment — instead of repetitive bare gray horizontal rules or stark full-outline red boxes.
   - **Bullet Consistency Beside Figures**: Whenever placing 2+ takeaway statements beside a figure (left/right split), use properly aligned bullet lists (`<ul>`) rather than disconnected floating paragraphs.
   - **Table + Figure Separation**: Whenever a figure and a table are stacked vertically on the same slide, maintain **>= 24px vertical gap** between them (and prefer placing compact summary tables *above* wide multi-panel figures when logical).
4. **Native Video Embedding (`<video>`)**:
   - Whenever `outputs/manuscript.md` binds a video from `converted/user_media_manifest.json`, embed it natively using:
     `<video src="../converted/user_media/<file>" poster="../converted/user_media/<poster>" style="width:100%;height:100%;object-fit:contain;display:block"></video>`
   - Size the video container strictly from its **post-crop** `aspect_ratio` and `orientation` (portrait videos -> Left-Right split; wide videos -> Top-Bottom or hero stage). `export_on_template.py` converts `<video>` directly into native playable PowerPoint media (`add_movie`) with the crisp poster frame!
5. **Academic Three-Line Tables & Footnotes**:
   - Every `<table>` MUST explicitly include all three horizontal rules:
     - `thead tr:first-child th { border-top: 2px solid #1F2429; }`
     - `thead th { border-bottom: 1.5px solid #1F2429; }`
     - `tbody tr:last-child td { border-bottom: 2px solid #1F2429; }`
   - Attach table notes tightly below the table (`margin-top: 8–12px`) or format them as a clean, clearly readable standalone block (`>= 16px`).
6. **Verbatim Speaker Notes**:
   - NEVER render `> Speaker Notes:` visibly on the slide; copy each slide's full first-person spoken transcript verbatim into `<script type="text/plain" id="memslides-speaker-notes">...</script>`.
   - Start every HTML file with `<!-- template-layout: {pptx_layout} -->`.

## MANDATORY EXECUTION LOOP: Module-by-Module Authoring & Visual Audit
Group the slides from `outputs/manuscript.md` by `<!-- module: ... -->` (typically 3–5 modules). For **EACH module in order**:

1. **Plan & Write ONLY That Module's Slides** (`outputs/slide_XX.html .. outputs/slide_YY.html`):
   - Check every image/video's post-crop `aspect_ratio` and `orientation` in `converted/extracted_images.json` and `converted/user_media_manifest.json` before choosing Top/Bottom vs. Left/Right composition.
   - Respect the section's Text vs. Image priority (`Background` & `Methods`: Text > Image without repeating diagram labels; `Results`: Image/Table > Text).
2. **Run Per-Module Automated Audit & Render**:
   ```bash
   python "<repo>/runner/audit_slides.py" outputs --slides <XX>-<YY> --preferred-font "<PreferredFont>" --out-dir outputs/_audit/module_<k>
   ```
3. **Visually Inspect the Rendered PNGs**:
   - Open and inspect `outputs/_audit/module_<k>/module_audit_sheet.png` (and any flagged individual `slide_XX.png`).
   - Check: Does every diagram look polished (no clunky wireframe boxes)? Are semantic blocks visually clear (Advantages/Limitations/Gap, Goal→Objectives, paired Limitations→Next Steps, complete declarative Conclusion)? Is any text redundantly repeating labels already inside a figure? Is figure-to-table spacing comfortable (`>= 24px`)? Are three-line table borders & footnotes clean? Do embedded videos show crisp cropped poster frames with zero black bars?
4. **Fix & Re-Audit Before Moving On**:
   - Fix EVERY error and legitimate visual warning, then re-run `audit_slides.py` until the module is clean (up to 2 refinement passes per module).
   - **Only after the current module passes**, begin authoring the next module.

After the final module passes, print a concise module-by-module audit summary (slide count, fill metrics, issues caught and fixed during per-module review).
