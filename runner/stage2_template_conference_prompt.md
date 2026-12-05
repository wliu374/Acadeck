You are executing **Stage 2 (Template-Mounted Conference DeckDesigner + Visual Critic)** of the **Acadeck** workflow.

## Mission
Transform `outputs/manuscript.md` into **clean, calm, human-crafted, projection-ready 16:9 (`1280px × 720px`) HTML slides** (`outputs/slide_01.html` .. `outputs/slide_NN.html`) that mount **DIRECTLY onto the real official `.pptx` template master layouts** via `export_on_template.py`.

You MUST work **MODULE BY MODULE** (never generate all slides blindly in one pass!), running the automated layout & visual audit script (`runner/audit_slides.py`) and inspecting the rendered PNGs after EACH module before moving to the next.

## Required Inputs to Read First
1. `../../skills/slide-layout-design/SKILL.md` (or `<repo>/skills/slide-layout-design/SKILL.md`) — **MANDATORY general-purpose layout, 7-palette soft-tint system, symmetric margins, diagram explanation, legend separation, three-line table, native video, and module audit skill. Strictly obey every rule in it!**
2. `outputs/manuscript.md` — Conference manuscript source of truth (`<!-- module: ... -->`, `<!-- section_role: ... -->`, bound figures/tables/videos, and verbatim first-person `> Speaker Notes: ...`). Do not fabricate facts outside it; during module review you MAY merge or cleanly re-divide awkwardly fragmented adjacent HTML slides (and adjust their corresponding HTML speaker notes/numbering) when cross-slide coherence clearly improves.
3. `page_execution_plan.md` & `layout_mapping.yaml` — Per-page execution plan and bound assets.
4. `converted/extracted_images.json` — Verified **post-crop** image dimensions, real aspect ratios (`AR`), orientation classes, and layout recommendations.
5. `converted/user_media_manifest.json` *(if present)* — Preprocessed user-supplied photos and videos (with **post-crop** dimensions, `aspect_ratio`, `orientation`, and `poster_rel_from_outputs`).
6. `user_taste_context.md` *(if present)* — Active user taste profile, preferred font (e.g., `Aptos`), section hierarchy, and dislikes (**strictly obey!**).

## CRITICAL: Real Template Mounting, Confident Projection Typography & Human-Crafted Aesthetics
1. **Exact HTML Root, Symmetric Margins & `data-pptx-layout` Mapping**:
   - Wrap slide content inside `<div class="slide" data-pptx-layout="...">` (`width: 1280px; height: 720px; position: relative; overflow: hidden;`).
   - Keep all foreground content within **symmetric left/right margins** (`left: 80–88px`, `right <= 1192–1200px`) — never let long text lines creep close to the right edge! Keep the agenda slide clean (`Outline`, concise section titles only, no long subtitles, and never casual labels like `Wrap-up`).
   - Use ONLY real master layout names from the active template (e.g., Slide 1 = `Title Slide`, section dividers = `Section Slide`, all content slides **INCLUDING `Conclusion`** = `Title and Content`, final `Thank You / Questions?` ONLY = `Closing and Contact Info`).
   - Set `.slide { background: #FEFDFA url("../template_bg/<bg>.png") no-repeat center/1280px 720px; }` for preview only — `export_on_template.py` strips it so the authentic template master shows through.
   - **NEVER draw fake page numbers, bottom footers, template logos, or full-canvas background rects.**

2. **Confident Projection Typography Scale (Direct, Readable from the Back Row)**:
   - Check `user_taste_context.md` for **Preferred Fonts** with `override_template_font`. When `Aptos` (or another font) is requested, apply `font-family: 'Aptos', 'Calibri', 'Segoe UI', Arial, sans-serif;` consistently across all titles, body text, SVGs, captions, and tables.
   - **Slide title**: `38–42px` bold (plain single color; zero two-tone gimmicks, zero eyebrow kickers).
   - **Section / Column subheadings** (e.g., *Objectives*, *Limitations*, *Future Work*): **`26–30px` bold** — clearly stepped above body text (never timid `18–22px` labels!).
   - **Body & explanatory text**:
     - Standard figure-paired slides: **`22–26px`** (strict floor `>= 21px`).
     - Text-led / low-density slides (*Goal & Objectives*, *Limitations & Future Work*, *Conclusion*): **`24–28px`** with crisp, concise wording and generous line spacing.
   - **Data tables**:
     - Full-width or spacious tables (≤ 5 rows): **`22–25px`** (never cramped `16–18px` text when full width is available!).
     - Compact side-by-side tables next to a large figure: **`18–20px`** (strict floor `>= 17px`).

3. **Human-Crafted Visual Restraint, Container Consistency & Calibrated 7-Palette Soft Tints**:
   - **DO NOT stamp sharp left vertical accent bars (`border-left: 4px solid ...`) across the deck!**
   - **Parallel-Peer Consistency & Equal-Width Side-by-Side Contrasts (`50% / 50%`)**: Sibling peers in the same row or stack (2, 3, or more) MUST share the **same container treatment** — either **all clean open typography** (highlighting the focal peer via bold accent color) OR **all matching softly tinted rounded-corner panels** (`border-radius: 10–14px`, chosen from the 7-palette system in `SKILL.md`). Never wrap just 1 of 3 sibling peers in a rectangle! Whenever a slide contains **multiple rounded tinted panels (2 or 3 rectangles)** — including 2 side-by-side panels or 2 top panels + 1 bottom callout strip — **assign each rectangle on that slide a distinct complementary background tint** from the 7-palette system rather than repeating the exact same fill color twice on one slide (e.g., Soft Mist Teal + Soft Warm Amber + Soft Rose, or Soft Sage + Warm Stone + Soft Rose). When a slide contrasts **2 parallel groups of short bullets** (e.g., *Context vs. Limitations*, *Ground Sampling vs. UAV Imaging*, *Ground vs. Aerial*, *Limitations vs. Future Work*), **default to two strictly EQUAL-WIDTH (`50% / 50%`) softly tinted rounded panels** (optionally paired with a clean full-width `Research Gap:` textbox or distinct-tint callout strip below — never unequal-width pairs or hollow full-width stacked boxes).
   - **Consistent Subtle `1px` Borders & PowerPoint Overflow Buffer**: Every rounded tinted panel MUST carry its matching `1px` subtle border (`#DDD8CC`, `#EBC8C8`, `#C2D7EC`, `#BFDCC9`, `#E8D5AE`, `#D4C9EA`, `#BDDFDF`) so paired/grouped blocks stay symmetric. Use generous internal padding (`padding: 20px 26px 26px 24px`) and leave `>= 22px` bottom breathing room so PowerPoint's slightly larger `Aptos` metrics NEVER overflow the box border. Align inner text left edges cleanly when stacking a focal callout with unboxed text in the same column.
   - **Generous Paragraph Spacing, Top Anchor, Alignment & Text–Media Clearance**: Anchor the first content block or standalone table cleanly **`30–56px` below the `<h1>` title** (`top: 116–146px`, never leaving a `90px+` dead gap above tables — give wide tables generous `20–24px` vertical cell padding instead!). Keep **`18–22px`** between bullets, **`24–28px`** between stacked paragraph groups, `line-height: 1.38–1.44`, **`>= 28–32px` horizontal gutter** side-by-side AND **`>= 18–24px` vertical clearance** between stacked text/bullets and an adjacent image so PowerPoint wrapped lines NEVER get sliced by figures. For 2–3 phase/category lists (e.g., *Before fieldwork / During the season*), prefer a clean **2-column label-left / bullets-right grid** with a `1px` hairline divider; for the **`Closing and Contact Info` (`Thank You / Questions?`) slide**, ALWAYS left-align (`left: 84px`) with a full-width `1px` hairline rule and a clean 2-column aligned key-value grid below (never centered!).
   - **Vary tints naturally across slides** by semantic role (never stamp washed-out pale gray everywhere). For high-importance *Broader Impact* / *Key Takeaway* blocks, either integrate into the main open text flow OR use a visibly emphasized tint + subtle border + bold lead-in label (`Impact:` / `Takeaway:`) so it never looks washed out!

4. **Large Diagrams, Detail-Rich Figures & Cleanly Separated Legends**:
   - **Large Architecture / Model / Technical Diagrams**: Do **NOT** place 3 floating mini-heading columns above a large diagram! Use either **1 clean bulleted textbox above** (wide `AR >= 1.5` diagrams) OR a **Left–Right split placing bulleted explanations right beside the diagram** (moderate `AR < 1.55` diagrams).
   - **Conceptual Diagrams & Quantitative SVG Charts (`<!-- visual-need: ... -->`)**: Draw as clean, minimal inline `<svg>` diagrams (soft rounded fills, crisp vector arrows, accurate ticks/labels strictly from verified source numbers, `Aptos` typography).
   - **Maximize Detail-Rich Figures & Redraw Tiny Raster Legends**: Whenever a detail-rich map/plot has a wide or tiny baked-in raster legend (`< 14px` effective size), **crop the raster legend off**, allocate **`52–58%` of slide width** to the core figure, and **redraw a crisp `18–20px` native HTML legend**.
   - **Legend Spacing & Flexible Placement**: Whenever a redrawn HTML legend shares a side column with prose and/or a table, ALWAYS separate it with **`>= 22–28px` vertical clearance** and a **subtle `1px solid #DDDAD2` hairline divider** — and place the legend in whichever vertical order looks cleanest (above the text/table, below the table, or cleanly separated at the bottom)!
   - **Bullet Consistency Beside Figures**: Whenever placing 2+ takeaway statements beside a figure, use aligned bullet lists (`<ul>`).
   - **Bounded Table–Figure Vertical Spacing (`20–32px` Sweet Spot)**: Whenever a table and figure are stacked vertically, keep their gap strictly in **`20–32px`** (never `< 18px` cramped and never `> 42px` empty gulf!).

5. **Native Video Embedding (`<video>`)**:
   - Whenever `outputs/manuscript.md` binds a video from `converted/user_media_manifest.json`, embed it natively using:
     `<video src="../converted/user_media/<file>" poster="../converted/user_media/<poster>" style="width:100%;height:100%;object-fit:contain;display:block"></video>`
   - Size the video container strictly from its **post-crop** `aspect_ratio` and `orientation`.

6. **Academic Three-Line Tables & Projector-Visible Highlighting**:
   - Every `<table>` MUST explicitly include all three horizontal rules (`thead tr:first-child th` top `2px`, `thead th` bottom `1.5px`, `tbody tr:last-child td` bottom `2px`).
   - For **coded treatment/group definition tables** beside a site map or figure, allocate adequate width (`~40–46%` of slide width) with concise cell phrases so rows stay crisp without awkward multi-line wrapping. For **complementary compact 2–3 row comparison tables** paired with a timeline or figure (supplying metrics not shown in the graphic), place the table **either above or below** the figure, whichever flows best, keeping **`20–32px`** vertical separation.
   - Highlight the featured/proposed row with a **clearly visible calm tint** (**`#FADCDC`** soft rose, **`#DCEBFB`** soft academic blue, or **`#DFF1E6`** soft sage) + bold text so it reads unmistakably on a projector!
   - Attach table notes tightly below the table (`margin-top: 8–12px`) or format them cleanly (`>= 16px`), and give compact side-by-side table columns enough width so short words (`Overall`, `Test`) never wrap unexpectedly in PowerPoint and collide with text below (`table_text_overlap` audited automatically!). Leave `>= 28–32px` bottom breathing room inside multi-line tinted rounded panels so a 1-line PowerPoint wrap never overflows the panel border.

7. **Verbatim Speaker Notes**:
   - NEVER render `> Speaker Notes:` visibly on the slide; copy each slide's full first-person spoken transcript verbatim into `<script type="text/plain" id="memslides-speaker-notes">...</script>`.
   - Start every HTML file with `<!-- template-layout: {pptx_layout} -->`.

## MANDATORY EXECUTION LOOP: Module-by-Module Authoring & Visual Audit
Group the slides from `outputs/manuscript.md` by `<!-- module: ... -->` (typically 3–5 modules). For **EACH module in order**:

1. **Plan & Write ONLY That Module's Slides** (`outputs/slide_XX.html .. outputs/slide_YY.html`):
   - Check every image/video's post-crop `aspect_ratio` and `orientation` in `converted/extracted_images.json` and `converted/user_media_manifest.json`.
   - Respect the section's Text vs. Image priority (`Background` & `Methods`: Text > Image without repeating diagram labels; `Results`: Image/Table > Text).
2. **Run Per-Module Automated Audit & Render**:
   ```bash
   python "<repo>/runner/audit_slides.py" outputs --slides <XX>-<YY> --preferred-font "<PreferredFont>" --out-dir outputs/_audit/module_<k>
   ```
3. **Visually Inspect the Rendered PNGs (Per-Slide + Cross-Slide Module Review)**:
   - Open and inspect `outputs/_audit/module_<k>/module_audit_sheet.png` (and any flagged individual `slide_XX.png`).
   - **Cross-Slide Coherence & Anti-Fragmentation Review**: Inspect adjacent slides in the module as a sequence — check if strongly related content was awkwardly fragmented across separate slides (e.g., a sparse text-only spec slide + an adjacent timeline slide repeating overlapping details) or if coded treatments / complementary missing metrics should be converted into a compact three-line table (placed above or below a figure/timeline, or beside a site map with adequate width). If awkward cross-slide splitting or duplication is found, **merge or re-divide those slides cleanly** (updating slide sequence and speaker notes) rather than rubber-stamping a fragmented split.
   - **Methods Core-Element Completeness Review**: On every Methods slide, confirm a viewer can immediately tell what the step takes in, does, and how it is verified (core calibration/accuracy on acquisition slides; data split, model/tuning, **evaluation metrics**, and downstream test on modeling slides — kept cleanly inside your panels/bullets).
   - Verify visual craft: symmetric left/right margins (`<= 1200px`), visibly distinct soft rounded panels varied across slides with **distinct background tints when multiple panels appear on one slide** (zero left-stripe clutter, visibly emphasized Impact/Takeaway blocks), bold `26–30px` subheadings, `22–28px` body, `22–25px` wide tables with clear `#FADCDC`/`#DCEBFB` featured-row highlight, clean textbox+bullets or side-by-side annotations for large diagrams (no awkward 3-column floating headers), cleanly separated redrawn legends (`>= 22–28px` + hairline divider), and `20–32px` table-to-figure gap.
4. **Fix & Re-Audit Before Moving On**:
   - Fix EVERY error and legitimate visual warning, then re-run `audit_slides.py` until the module is clean (up to 2 refinement passes per module).
   - **Only after the current module passes**, begin authoring the next module.

After the final module passes, print a concise module-by-module audit summary (slide count, fill metrics, issues caught and fixed during per-module review).
