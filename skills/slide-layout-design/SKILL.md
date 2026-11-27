---
name: slide-layout-design
description: General-purpose academic & technical slide composition, aspect-ratio layout selection, figure & video preprocessing, refined visual craft, three-line table formatting, and module-by-module visual audit workflow for fixed 16:9 HTML-to-PPTX decks.
---

# Slide Layout Design & Visual Audit Skill

Use this skill during **Stage 1.5 (Layout Planning)** and **Stage 2 (Deck Design)** whenever turning a structured slide manuscript (`manuscript.md`) into fixed `1280×720` HTML slides mounted on a presentation template.

---

## 1. Core Role Split: Materials vs. Layout
- **Stage 1 (`manuscript.md`)** determines the story, modules, key arguments, bound figures/tables/videos, and verbatim first-person spoken transcripts.
- **Stage 1.5 + Stage 2 (this skill)** solve **spatial composition, visual hierarchy, visual craft, media preparation, and per-module quality verification** — turning those materials into projection-ready, visually balanced slides.

---

## 2. Section-Aware Text vs. Visual Hierarchy & Structural Clarity
Do NOT apply one uniform layout or text-to-image ratio across the whole deck. Adapt composition to the communicative role of each section:

1. **Background / Motivation / Research Gap (`Text > Image`)**:
   - Never mix advantages, limitations, and elaborations into one flat undifferentiated bullet list. Visually separate semantic roles (**Advantages / Strengths**, **Current Limitations**, and **Research Gap**) using clean spatial zones, subtle tinted bands, or left accent bars so the logical arc is unmistakable at a glance.
   - Supporting photos, real-world videos, or a refined conceptual `<svg>` diagram clarify the gap and prevent bare text-only walls.
2. **Goal & Objectives (`Text > Image`)**:
   - Explicitly separate an overarching **Research Goal** statement at the top from the numbered **Objectives** beneath it so the audience sees how each objective serves the overarching goal.
   - Pair with a grounded real-world photo or cropped demo `<video>` on the opposite side when available.
3. **Materials & Methods — "How It Works" (`Text > Image`, Zero Label Repetition)**:
   - Explaining clearly **how the system or study was constructed and how it works** is the primary goal — **never repeat component labels that already appear clearly inside the figure!**
   - Use accompanying text to explain *design rationale, decoupling logic, operating parameters, or extensibility* that the schematic alone does not convey. If an architecture diagram is already fully labeled, keep top framing to a single sharp sentence and enlarge the figure.
   - For multi-part model/architecture summaries (e.g., Encoder / Decoder / Deployment), use a refined **aligned specification band** (soft tinted segments or left-accented columns spatially aligned above the matching parts of the diagram) instead of repetitive bare gray horizontal lines.
   - For key mathematical formulas or decision rules, use a clean **left-accented tinted equation strip** (soft warm-neutral fill + crisp left accent bar + concise parameter meaning) instead of a stark full-outline wireframe rectangle.
4. **Results & Evaluation (`Image / Table > Text`)**:
   - Let **large, crisp figures and academic three-line tables** carry the slide.
   - Accompanying text serves specifically to **interpret non-obvious findings, guide the viewer's eye, or synthesize the takeaway** in plain, idiomatic academic English (avoid awkward shorthand like *"on par with"*).
   - Whenever placing **2+ takeaway points beside a figure** (left/right split), format them as clean, aligned **bullet points** rather than disconnected floating paragraphs.
   - When pairing a **compact summary table with a wide multi-panel figure**, placing the **table above the figure** (numbers first, visual evidence below) often reads most clearly; regardless of top/bottom order, always keep **`>= 24px` vertical breathing room** between figure and table.
5. **Limitations & Future Work**:
   - Present as **aligned 1-to-1 pairs** (each limitation cleanly paired with its corresponding future direction, contrasting a muted neutral marker for *Limitations* with the primary accent for *Future Work*) rather than two bare, visually disconnected bullet columns.
6. **Conclusion (`Title and Content` layout)**:
   - Write in **complete, calm declarative sentences** (never telegraphic fragments!) that explicitly confirm whether and how each opening objective was met, followed by a visually distinct **Broader Impact** band at the bottom summarizing why the work matters.

---

## 3. Figure & Video Preprocessing (Before Any Layout Calculation)
Never place raw paper screenshots or uncropped letterboxed videos blindly onto a slide:
1. **Figures (`runner/preprocess_images.py`)**:
   - Trim excessive uniform white/near-white borders;
   - Detect and crop isolated corner sub-figure markers like `(a)`, `(b)`, `(c)`, `(d)` left over from journal layouts;
   - Crop redundant built-in chart titles or tiny unreadable legends when replacing them with clean native HTML titles/legends;
   - Record each image's **post-crop pixel width, height, real aspect ratio (`AR = W / H`), and orientation class**.
2. **User Videos (`runner/preprocess_videos.py`)**:
   - Detect and crop static black pillarbox/letterbox bars via `ffmpeg` so portrait or widescreen footage never displays ugly black slabs on a light slide canvas;
   - Extract a crisp post-crop poster PNG frame (`<stem>_poster.png`) and record post-crop `width`, `height`, `aspect_ratio`, `orientation`, and `recommended_layout` in `converted/user_media_manifest.json`;
   - Embed via `<video src="..." poster="..." style="width:100%;height:100%;object-fit:contain;display:block"></video>` — `export_on_template.py` converts this directly into a native playable PowerPoint video (`slide.shapes.add_movie`) with preserved aspect ratio.
3. Always place images and videos with `object-fit: contain` (never distort aspect ratio) and size containers directly from the **post-crop** `AR`.

---

## 4. Aspect-Ratio-Driven Composition Matrix (1280×720 Canvas)
Let the **cropped image/video's actual geometry** + **section priority** determine whether text and media stack **Top/Bottom** or sit **Left/Right**:

| Post-Crop Media Shape | Aspect Ratio (`W / H`) | Default Composition | Layout Rules |
|---|---|---|---|
| **Panoramic / Wide Flat** | `AR >= 1.55` | **Top Text (or Table) / Bottom Figure** | Place concise framing text or a compact three-line table directly under the title (`x: 88..1192`), then span the figure wide underneath (`w: 900–1104px`, `h: 340–440px`) with `>= 24px` separation. Never cram a wide figure into a narrow left/right half. |
| **Moderate Landscape** | `1.35 <= AR < 1.55` | **Adaptive** (Top-Bottom when `Text > Image` needs a full-width narrative strip; Left-Right when `Image > Text` or paired with 3–4 short points) | Verify neither column/band looks pinched or leaves >35% dead whitespace on one side. |
| **Square / Portrait / Tall** | `AR < 1.35` | **Left–Right Split** | Put image or portrait video on one side (`w: 420–660px`, `h: 440–520px`) and well-structured text or companion table on the opposite side (`w: 420–620px`), vertically aligned to match visual gravity. Never stack a tall/portrait asset under text and leave giant blank flanks. |
| **Two Co-Equal Figures or Parallel Concepts** | Any paired items | **Balanced Left–Right Columns** | Align top edges, captions, and visual weights across both columns; scale denser diagrams larger than simple photos so fine text remains readable. |
| **Dense Detail Figure (Maps / Multi-Panel Plots)** | Any | **Hero Stage (`>= 65–75%` body area)** | Maximize rendered size so fine markers and labels remain readable from the back row; replace cramped raster legends with crisp native HTML legends when helpful. |

### Conceptual Workflow Diagram Rule (Zero Crude Wireframe Boxes)
- When drawing a conceptual comparison diagram (e.g., *Current Multi-Step Practice* vs. *Proposed Single-Loop Method*), **NEVER** build it from raw black-bordered HTML `<div>` rectangles and unicode arrows!
- Always author a **clean, refined inline `<svg>`** with:
  - Soft subtle tinted step pills (`rx="6"`), muted neutral fills for baseline steps (`#F3F2EE`, subtle `#C8C6BE` stroke), and light accent tint (`#FDF2F2`, crisp `#C00000` stroke) for the proposed approach;
  - Clean vector arrows with proper arrowheads (`<polygon>` or `<marker>`) centered cleanly between nodes;
  - Generous internal padding and crisp `Aptos` labels (`>= 15px`) so `export_on_template.py` rasterizes it at 2× transparent retina resolution cleanly onto the template canvas.

---

## 5. Academic Three-Line Table & Footnote Standard (Hard Rules)
1. **Mandatory Three-Line Structure**:
   - Every data table MUST explicitly style all three horizontal rules:
     - **Top rule**: `thead tr:first-child th { border-top: 2px solid #1F2429; }`
     - **Header bottom rule**: `thead th { border-bottom: 1.5px solid #1F2429; }`
     - **Table bottom rule**: `tbody tr:last-child td { border-bottom: 2px solid #1F2429; }`
   - Inner body rows may use light hairlines (`1px solid #E2E0D8`) or subtle row shading for the highlighted row; avoid heavy vertical gridlines.
2. **Table–Figure Separation**:
   - Always maintain at least **`22–28px`** vertical space between a figure and a stacked table (enforced by `figure_table_gap_tight` in `audit_slides.py`).
3. **Footnote / Table Note Placement**:
   - Either attach notes **tightly** directly below the table (`margin-top: 8px` to `12px`, `font-size: 14–15px`), OR present the note as a **clearly formatted standalone explanation block** (`>= 16px`) when it carries key experimental context. Never leave tiny footnotes floating `40px+` away from the table in empty space.
   - Keep on-slide captions consistent with main-text tables; move minor manuscript typos or unexplained raw-figure frame counts to Speaker Notes.

---

## 6. Typography & Visual Restraint
- **Font Resolution Order**:
  1. If `user_taste_context.md` / `user_taste_profile.json` specifies `preferred_fonts` with `override_template_font: true` (e.g., **`Aptos`**), use that font consistently for all titles, body text, SVGs, and tables (`font-family: 'Aptos', 'Calibri', 'Segoe UI', Arial, sans-serif;`).
  2. Otherwise, use the template's official title/body font from `design_plan.md`.
- **Readability Floors**: Slide title `34–40px` (single color, zero two-tone gimmicks, zero uppercase eyebrow kickers), body `20–24px` (strictly `>= 18px`), tables `16–18px`, tight footnotes `>= 14px`.
- **Zero AI Clutter**: No oversized advertising KPI billboards (`56–72px` shouty numbers), no rounded-box card walls, no decorative pills/badges, no heavy dark slabs on light templates.

---

## 7. Mandatory Workflow: Module-by-Module Authoring & Visual Audit Gate
**NEVER generate all slides (`slide_01.html .. slide_NN.html`) blindly in one pass.**

Execute Stage 2 strictly **one module at a time**:

1. **Author Module Slides**: Write only the HTML slides belonging to the current module.
2. **Run Automated Layout & Render Audit**:
   ```bash
   python runner/audit_slides.py <outputs_dir> --slides <start>-<end> --preferred-font "<font>" --out-dir <audit_dir>
   ```
   Hard metrics enforced automatically:
   - `footer_safe_zone` (text, tables, images, and videos clear template footer safe zone)
   - `text_overlap_collision` (zero overlapping text)
   - `figure_table_overlap` / `figure_table_gap_tight` (`>= 18px` vertical breathing room between stacked figures and tables)
   - `video_asset_missing` / `video_poster_missing` (verified video and poster files)
   - `excessive_whitespace` & `dead_half_void`
   - `table_missing_top_rule` / `table_missing_header_rule` / `table_missing_bottom_rule` (enforces three-line tables)
   - `table_footnote_detached`
   - `min_font_size` & `font_preference_mismatch`
   - `speaker_notes_missing` & `speaker_notes_meta_style`
3. **Visual Critic Inspection (Look at the Rendered PNGs!)**:
   Inspect every rendered slide image in the module against this 7-point checklist:
   - [ ] **Visual Craft & Hierarchy**: Do conceptual diagrams use clean `<svg>` (no crude HTML box chains)? Are equations, model strips, Background/Gap blocks, Limitations/Future pairs, and Conclusion visually refined rather than plain gray lines or wireframe boxes?
   - [ ] **Whitespace, Balance & Separation**: Any dead void? Is stacked figure-to-table spacing `>= 24px`? Are figure/video sizes maximized for projection?
   - [ ] **Cropping & Media Cleanliness**: Are white borders, `(a)/(b)` labels, redundant chart titles, and black video pillarboxes cleanly gone?
   - [ ] **Non-Redundant Methods & Clean English**: Does text on Methods slides add real explanation beyond diagram labels? Are multi-point takeaways beside figures formatted as aligned bullets in natural academic English?
   - [ ] **Goal → Objectives & Declarative Conclusion**: Is there an explicit overarching Goal above Objectives? Is Conclusion written in complete declarative sentences addressing objective completion + broader impact?
   - [ ] **Tables & Notes**: Does every table visibly show top + header + bottom rules, with notes tightly attached and internally consistent?
   - [ ] **Template & Taste Integrity**: Clean single-color title, preferred font applied, `Conclusion` on `Title and Content`, verbatim spoken transcript in `memslides-speaker-notes`.
4. **Fix & Re-Audit Before Advancing**: If ANY automated error or visual issue is found, revise the slide(s) and re-run `audit_slides.py` until the module passes cleanly (up to 2 repair rounds per module), **then** move on to the next module.
