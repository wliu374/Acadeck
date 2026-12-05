---
name: slide-layout-design
description: General-purpose academic & technical slide composition, aspect-ratio layout selection, figure & video preprocessing, projector-calibrated soft-tint palettes, human-crafted visual restraint, projection typography, three-line table formatting, and module-by-module visual audit workflow for fixed 16:9 HTML-to-PPTX decks.
---

# Slide Layout Design & Visual Audit Skill

Use this skill during **Stage 1.5 (Layout Planning)** and **Stage 2 (Deck Design)** whenever turning a structured slide manuscript (`manuscript.md`) into fixed `1280×720` HTML slides mounted on a presentation template.

---

## 1. Core Role Split: Materials vs. Layout
- **Stage 1 (`manuscript.md`)** determines the story, modules, key arguments, bound figures/tables/videos, and verbatim first-person spoken transcripts.
- **Stage 1.5 + Stage 2 (this skill)** solve **spatial composition, visual hierarchy, visual craft, media preparation, and per-module quality verification** — turning those materials into projection-ready, visually balanced slides.

---

## 2. Section-Aware Text vs. Visual Hierarchy & Visual Container Discipline
Do NOT apply one uniform layout or text-to-image ratio across the whole deck. Adapt composition to the communicative role of each section — while maintaining **calm, human-crafted restraint**:

### Visual Container Discipline & Projector-Calibrated Soft-Tint Palette
- **Avoid Repetitive Left Vertical Accent Bars**: NEVER stamp sharp colored left vertical stripes (`border-left: 4px solid ...`) across multiple slides, parallel columns, Limitations/Next Steps rows, or Conclusion points. Overusing left vertical stripes immediately looks mechanical and "AI-generated".
- **Open Typography, Strict Left-Edge Alignment & Equal-Width Rounded Panels**:
  - Use **unboxed open typography** for single-column narrative slides and figure-paired prose — confident bold subheadings (`26–30px`), generous body type (`22–28px`), crisp alignment, symmetric margins (`left >= 80–88px`, `right <= 1192–1200px`), and calm whitespace.
  - **2-Column Phase/Category Alignment**: Whenever an open-typography slide organizes bullets into **2–3 named phases or categories** (e.g., *Before fieldwork / During the grazing season*), prefer a clean **2-column horizontal grid** — bold category headings left-aligned on the left column (`84px`), bullets aligned cleanly along one shared vertical axis on the right column, separated by a subtle `1px` horizontal hairline divider — rather than stacking headings and differently indented `<ul>` bullets with jagged left edges. If using single-column headings + bullets, keep bullet alignment crisp and consistent along a clean vertical edge.
  - **Equal-Width Rounded Panels**: Whenever a slide presents **2 parallel or contrasting groups side-by-side** (e.g., *Context vs. Current Limitations*, *Ground Sampling vs. UAV Imaging*, *Ground vs. Aerial*, *Limitations vs. Future Work*), **default to two strictly equal-width (`50% / 50%`) softly tinted rounded-corner panels** with complementary tints from the 7-palette system so both groups read cleanly and symmetrically at a glance.
- **Soft Rounded-Corner Color Panels (`border-radius: 10–14px`) & Parallel-Peer Consistency**:
  - **Sibling Peer Consistency (Mandatory)**: Parallel peer items in the same row or stack (whether 2, 3, or more columns/blocks) MUST share the **same container treatment** — **NEVER mix unboxed peers with a single boxed peer** (e.g., never leave 2 columns bare and wrap only the 3rd column in a rectangle, or wrap only 1 item in a 3-item vertical list). Depending on slide density and visual weight, choose ONE consistent treatment for all peers:
    - **All Open Typography**: Confident bold subheadings, generous body type, crisp alignment, optional ultra-light hairline dividers; highlight the focal peer with bold accent color rather than a lone box.
    - **All Matching Soft Rounded-Corner Panels**: Wrap **every** sibling peer in a matching rounded rectangle (`border-radius: 10–14px`), distinguishing the focal peer through tint choice (e.g., Warm Stone `#EFECE4` for baseline peers + Soft Rose `#FCEAEA` or Soft Academic Blue `#E8F1FA` for the focal peer).
  - **Single Standalone Focal Block & Text-Edge Alignment**: Reserve a lone rounded-corner panel strictly for a **structurally distinct focal band** outside a peer list (e.g., full-width *Overall Goal*, *Key Equation*, *Broader Impact*, or a standalone summary callout below bullets). Whenever a tinted panel stacks in the same column as unboxed text, align the **inner text left edges** cleanly so vertical reading lines never zig-zag.
  - **Consistent Subtle Borders (`1px`)**: Every tinted rounded panel MUST include its matching `1px` subtle border so paired or grouped panels always have crisp, consistent edges (never one bordered and one borderless).
  - **PowerPoint Container Overflow Buffer**: Because PowerPoint renders `Aptos` ~10–12% wider/taller than headless Chrome, always give rounded tinted containers generous padding (`padding: 20px 26px 26px 24px`), keep text concise (`<= 4` lines in narrow columns), avoid locking a tight fixed `height` on multi-line panels, and leave **at least 1 extra line of vertical breathing room (`>= 28–32px`)** inside the container bottom so a 1-line wrap in PowerPoint NEVER pushes text past the bottom border.
- **Projector-Calibrated 7-Palette Soft-Tint System** *(distinct enough to read clearly on a bright projector — never washed-out near-white `#F5F4F0`! — while staying calm and academic)*:

  | Palette Role | Fill | Matching Subtle Border (`1px`, required) | Matching Heading / Accent | Typical Semantic Use |
  |---|---|---|---|---|
  | **Warm Stone** | `#EFECE4` | `#DDD8CC` | `#2B3036` | Baseline, current practice, limitations, neutral context |
  | **Soft Rose** | `#FCEAEA` | `#EBC8C8` | `#B80000` | Pain point, research gap, challenge, primary takeaway |
  | **Soft Academic Blue** | `#E8F1FA` | `#C2D7EC` | `#1D4F7A` | Overall goal, technical blueprint, broader impact, method highlight |
  | **Soft Sage Green** | `#E8F4EC` | `#BFDCC9` | `#245C3A` | Advantages, positive outcomes, field/biological context, solution |
  | **Soft Warm Amber** | `#FAF2E1` | `#E8D5AE` | `#8A5A10` | Decision rule / formula, trade-off, key parameter, caution |
  | **Soft Slate Violet** | `#F0ECF8` | `#D4C9EA` | `#4C3A78` | Model / algorithm highlight, statistical design, architecture note |
  | **Soft Mist Teal** | `#E6F4F4` | `#BDDFDF` | `#185E63` | Workflow comparison, cross-disciplinary bridge, future direction |

  - **Harmony & Distinct-Panel Rule**: Vary tints thoughtfully across the deck so different semantic roles feel visually fresh and intentional (do NOT repeat the exact same gray box on every slide!). **Whenever a single slide contains multiple rounded tinted panels (2 or 3 rectangles — e.g., two side-by-side panels, or two top panels + a bottom callout strip), give each rectangle on that slide a distinct complementary tint from the 7-palette system** rather than repeating the exact same background color twice on one slide (e.g., Soft Sage + Warm Stone + Soft Rose, or Soft Mist Teal + Soft Warm Amber + Soft Rose for *Ground Sprayers / Drone Challenges / Research Gap*; Warm Stone + Soft Academic Blue or Soft Mist Teal for *Limitations vs. Future Work*; Soft Warm Amber for a *Decision Rule*; Soft Academic Blue or Soft Rose for *Broader Impact*). Keep the palette calm (at most 3 complementary tints on a 3-panel slide).
  - Still NEVER create cluttered 4–6 small boxed card grids, dark thick outlines, drop shadows, or gradients.

### Section Composition Rules
1. **Background / Motivation / Research Gap (`Text > Image`)**:
   - Never mix advantages, limitations, and elaborations into one flat undifferentiated bullet list. Clearly separate **Advantages / Context**, **Current Limitations**, and **Research Gap** using either clean open columns or 1–2 complementary softly tinted rounded-corner panels (e.g., Soft Sage vs. Soft Rose), paired with supporting photos, real-world videos, or a refined conceptual `<svg>` flow.
   - **Equal-Width Side-by-Side Contrasts (`50% / 50%`) + Bottom Gap Callout**: Whenever a slide contrasts **2 parallel groups of short bullets** (e.g., *Advantages vs. Limitations*, *Ground vs. Aerial*, *Limitations vs. Future Work*), place them **side-by-side in strictly EQUAL-WIDTH (`50% / 50%`) Left–Right columns** (NEVER unequal widths like `35% / 62%`, and never two hollow full-width stacked rectangles!). A proven, clean Background contrast layout is **two equal-width softly tinted rounded panels on top + one clean full-width `Research Gap:` textbox/band underneath**.
2. **Goal & Objectives (`Text > Image`)**:
   - Highlight the overarching **Goal** cleanly in a visibly distinct rounded-corner panel (e.g., Soft Academic Blue `#E8F1FA` or Soft Rose `#FCEAEA` with subtle border) and present the numbered **Objectives** beneath a prominent bold `26–30px` heading (`Objectives`) with generous `24–26px` body text. Pair with a grounded photo or cropped demo `<video>` on the right when available.
3. **Materials & Methods — "How It Works" (`Text > Image`, Zero Label Repetition)**:
   - Explaining clearly **how the study or system was constructed and how it works** is the primary goal — **never repeat component labels that already appear clearly inside the figure!**
   - Use accompanying text to explain *design rationale, decoupling logic, operating parameters, or extensibility* that the schematic alone does not convey.
   - **Large Architecture / Model / Technical Diagrams (NO Awkward 3-Column Mini-Headers Above Diagrams!)**:
     - Do **NOT** float 3 disconnected mini-heading paragraphs in a row above a large technical diagram!
     - Instead, choose cleanly by diagram aspect ratio:
       - **Wide Diagram (`AR >= 1.5`)**: Place **1 crisp textbox with 2–3 concise bullet points** directly above the diagram, then let the diagram span wide underneath.
       - **Moderate / Compact Diagram (`AR < 1.55`)**: Use a **Left–Right split** with the large diagram on one side (`~60–66%` width) and **concise bullet points positioned right beside the diagram** explaining its key mechanisms directly.
   - For key mathematical formulas or decision rules, display the equation cleanly in a **single visibly tinted rounded-corner strip** (e.g., Soft Warm Amber `#FAF2E1` or Soft Academic Blue `#E8F1FA` with `1px` subtle border, `border-radius: 12px`, proper math typography, concise parameter meaning).
4. **Results & Evaluation (`Image / Table > Text`)**:
   - Let **large, crisp figures and academic three-line tables** carry the slide.
   - Accompanying text serves specifically to **interpret non-obvious findings, guide the viewer's eye, or synthesize the takeaway** in plain, idiomatic academic English.
   - Whenever placing **2+ takeaway points beside a figure** (left/right split), format them as clean, aligned **bullet points** (`22–24px`) rather than disconnected floating paragraphs.
   - When pairing a **compact summary table with a wide multi-panel figure**, placing the **table above the figure** (numbers first, visual evidence below) often reads most clearly; regardless of top/bottom order, keep their vertical separation strictly in the **`20–32px` sweet-spot range** (never `< 18px` cramped and never `> 42px` empty gap!).
5. **Limitations & Future Work**:
   - Separate the two parts cleanly using **two balanced, softly tinted rounded-corner panels** with complementary semantic tints (e.g., Warm Stone `#EFECE4` for *Limitations* + Soft Academic Blue `#E8F1FA` or Soft Mist Teal `#E6F4F4` or Soft Rose `#FCEAEA` for *Future Work*), bold `26–28px` headings, and concise **`23–25px`** bullets — zero repetitive per-row left stripes!
6. **Conclusion (`Title and Content` layout)** & **Closing (`Closing and Contact Info` layout)**:
   - Respect generous **symmetric left & right page margins** (`left: 80–88px`, `right <= 1192–1200px`) — never let long sentences run close to the right edge!
   - Write **3–4 crisp, complete, natural declarative academic sentences** at generous **`24–26px`** body text in clean **open typography** (no left vertical bars, and **NEVER robotic prefixes like `"Objective 1 was achieved:"`**!).
   - For the concluding **Broader Impact / Significance** sentence: either integrate it cleanly into the main open text block as a bold-led closing statement, OR place it in a **visibly emphasized rounded-corner panel** (e.g., Soft Academic Blue `#E8F1FA` with `#C2D7EC` border or Soft Rose `#FCEAEA` with `#EBC8C8` border, plus a bold lead-in label like `Impact:`) so its importance unmistakably stands out (NEVER a washed-out near-white box!).
   - **Closing Slide (`Closing and Contact Info` — ALWAYS Left-Aligned, Never Centered)**: Place bold **`Thank You / Questions?`** flush-left at the left margin (`left: 84px`), draw a subtle full-width `1px` horizontal hairline rule underneath, and format contact/repository/funding metadata below as a **clean 2-column left-aligned grid** (bold labels column at `84px` + cleanly aligned values column starting on one vertical axis, e.g., `left: 360px`).

---

## 3. Figure & Video Preprocessing (Before Any Layout Calculation)
Never place raw paper screenshots or uncropped letterboxed videos blindly onto a slide:
1. **Figures (`runner/preprocess_images.py`)**:
   - Trim excessive uniform white/near-white borders;
   - Detect and crop isolated corner sub-figure markers like `(a)`, `(b)`, `(c)`, `(d)` left over from journal layouts;
   - Crop redundant built-in chart titles when they merely repeat the slide title;
   - **Mandatory Tiny Raster Legend Check & Clean Legend Integration**:
     - Whenever a detail-rich plot or spatial map has a wide or tiny built-in raster legend (projected text `< 14px` equivalent) sitting off to the side/bottom that forces the core visual to shrink, **crop that raster legend off the figure**, expand the core figure cleanly (`52–58%` of slide width in a left-right split), and **redraw the legend in crisp native HTML (`18–20px`)**!
     - **Clean Visual Separation & Flexible Legend Placement**: Whenever a redrawn HTML legend shares a side column with prose takeaways and/or a companion table, **ALWAYS separate the legend from adjacent text/table with `>= 22–28px` vertical clearance** and a **subtle `1px solid #DDDAD2` horizontal divider** (never let prose crowd directly into legend icons!). Place the legend wherever it looks cleanest and reads most intuitively — whether **below the table, above the takeaway text, at the top of the side panel beside the figure, or neatly separated at the bottom**!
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
| **Panoramic / Wide Flat** | `AR >= 1.55` | **Top Text (or Table) / Bottom Figure** | Place 1 crisp bulleted textbox or a compact three-line table directly under the title (`x: 80..1192`), then span the figure wide underneath (`w: 900–1104px`, `h: 340–440px`) with **`20–32px`** separation. Never cram a wide figure into a narrow left/right half. |
| **Moderate Landscape** | `1.35 <= AR < 1.55` | **Adaptive** (Top-Bottom with 1 clean bulleted textbox when `Text > Image`; Left-Right with diagram `60–66%` + side explanation bullets when explaining diagram parts directly) | Verify neither column/band looks pinched or leaves >35% dead whitespace on one side. |
| **Square / Portrait / Tall** | `AR < 1.35` | **Left–Right Split** | Put image or portrait video on one side (`w: 420–680px`, `h: 450–520px`) and well-structured text or companion table on the opposite side (`w: 400–620px`), vertically aligned to match visual gravity. For detail-rich maps/plots, give the figure **`52–58%` of slide width** (cropping tiny raster legends and redrawing them cleanly in HTML with `>= 22–28px` separation + hairline divider). |
| **Two Co-Equal Figures or Parallel Concepts** | Any paired items | **Balanced Left–Right Columns** | Align top edges, captions, and visual weights across both columns; scale denser diagrams larger than simple photos so fine text remains readable. |
| **Dense Detail Figure (Maps / Multi-Panel Plots)** | Any | **Hero Stage (`>= 60–75%` body area)** | Maximize rendered size so fine markers and labels remain readable from the back row; replace cramped raster legends with crisp `18–20px` native HTML legends cleanly separated from adjacent text/tables. |

### Conceptual Workflow Diagram Rule (Intuitive & Refined — Zero Crude Wireframes or Bare Arrow-Text Lines)
- When drawing a conceptual comparison diagram (e.g., *Current Multi-Step Practice* vs. *Proposed Single-Loop Method*), **NEVER** build it from raw black-bordered HTML `<div>` rectangles, abstract unlabeled geometric boxes, or bare text strings connected by thin arrows!
- Always author a **concrete, domain-intuitive inline `<svg>`** with:
  - Soft subtle tinted rounded step pills (`rx="10"`), muted neutral fills for baseline steps (`#EFECE4`, subtle `#C8C4BA` stroke), and light accent tint (`#FCEAEA` or `#E8F1FA`, crisp `#C00000` or `#1D4F7A` stroke) for the focal concept — or concrete domain silhouettes/slices that an audience understands in 1 second;
  - Clean vector arrows with proper arrowheads (`<polygon>` or `<marker>`) centered cleanly between nodes;
  - Generous internal padding and crisp `Aptos` labels (`>= 16px`) so `export_on_template.py` rasterizes it at 2× transparent retina resolution cleanly onto the template canvas.

---

## 5. Academic Three-Line Table & Footnote Standard (Hard Rules)
- **Use Tables Selectively (Structured Specs & Complementary Summaries Yes, Redundant Copies No)**:
  - Use a crisp three-line table (with concise short phrases in cells, never long prose sentences) for:
    (a) quantitative comparison tables or multi-attribute specs;
    (b) **experimental / field-test / apparatus setup slides with 3+ structured `Parameter: Value` specs** paired with a photo or site map (where those values are not printed inside the image);
    (c) **3+ experimental treatments, groups, or coded categories** (e.g., `CONT / SUPP / FERT / NAN`) whose full definitions are **not printed inside the accompanying map/figure** (even if the short code labels appear on the map) — allocate adequate table column width (`~40–46%` of slide width when paired beside a site map) so cells stay compact without awkward wrapping; and
    (d) **complementary compact summary tables (2–3 rows)** paired with a timeline or figure when the table adds key cross-season or cross-group metrics **missing** from the graphic (e.g., mean precipitation, total days, total sample counts) — place the compact table **either above or below** the figure, whichever reads most naturally, keeping `20–32px` vertical separation.
  - **Never** stack a *redundant* summary table onto a slide whose quantitative figure (e.g., latency timeline, scatter plot, boxplot, or trend plot) already prints those same numbers clearly — a concise 1–2 line takeaway textbox is cleaner and less cluttered.
1. **Mandatory Three-Line Structure**:
   - Every data table MUST explicitly style all three horizontal rules:
     - **Top rule**: `thead tr:first-child th { border-top: 2px solid #1F2429; }`
     - **Header bottom rule**: `thead th { border-bottom: 1.5px solid #1F2429; }`
     - **Table bottom rule**: `tbody tr:last-child td { border-bottom: 2px solid #1F2429; }`
   - Inner body rows may use light hairlines (`1px solid #E2E0D8`); avoid heavy vertical gridlines.
2. **Projector-Visible Featured Row Highlight**:
   - Whenever highlighting the proposed method or summary row (`tr.ours` / `tr.total`), use a **clearly visible, calm soft tint** — **`#FADCDC`** (soft rose-red), **`#DCEBFB`** (soft academic blue), or **`#DFF1E6`** (soft sage) — paired with bold text so the highlighted row stands out unmistakably on a projector (never faint `#FDF5F5`!).
3. **Table Typography & PowerPoint Column Headroom**:
   - **Wide / Full-Width Tables (≤ 5 rows)**: Use generous **`22–25px`** header and cell font sizes so every number reads effortlessly from the back row!
   - **Compact Side-by-Side Tables**: Use **`18–20px`** (never under `17px`), give short label columns (e.g., `Test`, `Overall`) enough width so single words do not break mid-word in PowerPoint, and leave a comfortable vertical buffer below the table before any footnote or bullet text (checked by `table_text_overlap`).
4. **Table–Figure Separation (Bounded Sweet Spot)**:
   - Keep vertical separation between a stacked table and figure strictly inside **`20–32px`** (enforced automatically by `figure_table_gap_tight` `< 18px` and `figure_table_gap_excessive` `> 42px` in `audit_slides.py`).
5. **Footnote / Table Note Placement**:
   - Either attach notes **tightly** directly below the table (`margin-top: 8px` to `12px`, `font-size: 14–16px`), OR present the note as a **clearly formatted standalone explanation block** (`>= 17px`) when it carries key experimental context. Never leave tiny footnotes floating `40px+` away from the table in empty space.
   - Keep on-slide captions consistent with main-text tables; move minor manuscript typos or unexplained secondary footer counts to Speaker Notes.

---

## 6. Confident Projection Typography & Symmetric Margins
- **Symmetric Page Safe Zone**: Keep all foreground content cleanly inside `x: 80..1200` (giving `>= 80px` breathing room on BOTH left and right edges, enforced by `right_safe_zone` in `audit_slides.py`) and `y: 38..650`.
- **Font Resolution Order**:
  1. If `user_taste_context.md` / `user_taste_profile.json` specifies `preferred_fonts` with `override_template_font: true` (e.g., **`Aptos`**), use that font consistently for all titles, body text, SVGs, and tables (`font-family: 'Aptos', 'Calibri', 'Segoe UI', Arial, sans-serif;`).
  2. Otherwise, use the template's official title/body font from `design_plan.md`.
- **Projection Size Ladder (Never Timid or Undersized!)**:
  - **Slide Title**: `38–42px` bold (single color, zero two-tone gimmicks, zero uppercase eyebrow kickers).
  - **Subheadings / Column Headers** (*Objectives*, *Limitations*, *Future Work*, section headings): **`26–30px` bold**.
  - **Body Text (Figure-Paired Slides)**: **`22–26px`** (strict floor `>= 21px`).
  - **Body Text (Text-Led Slides: Goal & Objectives, Limitations & Future Work, Conclusion)**: **`24–28px`** — keep phrasing tight so large type fits effortlessly within symmetric margins!
  - **Tables**: **`22–25px`** for full-width/spacious tables (≤ 5 rows); **`18–20px`** for compact side-by-side tables.
  - **Legends & Captions**: **`18–20px`** for redrawn HTML figure legends; **`14–16px`** for tight table/photo notes.
- **Title-to-Content Top Anchor (`30–56px` Below Title)**: On `Title and Content` slides, start the first content block (lead-in sentence, standalone table, or top panel) cleanly **`30–56px` below the `<h1>` title bottom** (`top: 116–146px` when `h1` sits at `top: 38px; line-height: 48px`). **Never** push a short standalone table halfway down the canvas leaving a `90–120px` dead band under the title (enforced automatically by `title_content_gap_excessive` `> 76px` in `audit_slides.py`); instead anchor cleanly near the top and give tables generous vertical row padding (`20–24px`).
- **Generous Paragraph Spacing, Horizontal & Vertical Text–Media Clearance**:
  - Bullet-to-bullet spacing (`li` margin-bottom): **`18–22px`** (strictly `>= 16px`) with comfortable `line-height: 1.38–1.44`.
  - Stacked section/paragraph-group spacing: **`24–28px`** vertical gap; subheading-to-body spacing: **`8–10px`**.
  - Horizontal gutter between side-by-side text and images/SVGs: **`>= 28–32px`** clear air (enforced automatically by `text_image_gutter_tight` & `text_image_overlap` so images never occlude text in PowerPoint).
  - **Vertical clearance between stacked text/bullets and an image/SVG**: **`>= 18–24px`** clear air above or below the figure (enforced automatically by `text_image_vgap_tight` `< 16px` warning / `< 8px` error and `text_image_overlap` `>= 2px` error) so wrapped last lines in PowerPoint NEVER get sliced by the top of an image!
- **Zero AI Clutter**: No oversized advertising KPI billboards (`56–72px` shouty numbers), no repetitive sharp left-vertical-stripe containers on every slide, no mixed boxed/unboxed peer rows, no 4–6 small card grids, no decorative pills/badges, no heavy dark slabs on light templates.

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
   - `footer_safe_zone` & `right_safe_zone` (symmetric left/right margins `<= 1205px`, clear template footer)
   - `text_overlap_collision` (zero overlapping text)
   - `text_image_overlap` (`>= 2px` hard error), `text_image_vgap_tight` (`< 8px` error / `< 16px` warning above figures), & `text_image_gutter_tight` (`< 20px` horizontal gutter)
   - `title_content_gap_excessive` (flags dead bands `> 76px` between slide `<h1>` title and first content element/table)
   - `container_text_tight` (flags text inside rounded/tinted containers that lacks sufficient right/bottom safety padding for PowerPoint rendering)
   - `figure_table_overlap`, `table_text_overlap`, `figure_table_gap_tight` (`< 18px`), & `figure_table_gap_excessive` (`> 42px`)
   - `table_font_small` (flags wide spacious tables with undersized `< 20.5px` text)
   - `video_asset_missing` / `video_poster_missing`
   - `excessive_whitespace` & `dead_half_void`
   - `table_missing_top_rule` / `table_missing_header_rule` / `table_missing_bottom_rule`
   - `table_footnote_detached`
   - `min_font_size` (`>= 20px` floor) & `font_preference_mismatch`
   - `speaker_notes_missing` & `speaker_notes_meta_style`
3. **Visual Critic Inspection (Look at the Rendered PNGs!)**:
   Inspect every rendered slide image in the module against this 9-point checklist (reviewing **both individual slides AND cross-slide flow across the module**):
   - [ ] **Cross-Slide Coherence & Anti-Fragmentation Check**: Look across adjacent slides in `module_audit_sheet.png` as a sequence. Check whether strongly related content has been awkwardly fragmented across separate slides (e.g., a sparse text-only acquisition/spec slide + an adjacent timeline/data-collection slide repeating overlapping details like GPS recording or sample counts) or whether a list of coded treatments / complementary missing metrics would read much more clearly as a compact three-line table (placed above or below a timeline/figure, or beside a site map with adequate width). If awkward cross-slide fragmentation or overlap is spotted, **revise the module's slide structure/split** (merge or cleanly re-divide with zero cross-slide duplication, updating speaker notes and slide numbering) before advancing.
   - [ ] **Methods Core-Element Completeness Check**: On every Methods slide, check whether a viewer can understand at a glance what the step takes in, does, and how it is verified (e.g., core calibration/accuracy on acquisition slides; data split, model/tuning, **evaluation metrics**, and downstream analysis on modeling slides — cleanly inside existing panels/bullets). Fill any omitted essential pillar before advancing.
   - [ ] **Human-Crafted Restraint, Container Consistency & Palette Variety**: Zero repetitive left vertical stripes; all sibling peers in a row/stack share the same container treatment (either all open typography OR all matching softly tinted rounded panels with consistent `1px` borders — never 2 unboxed + 1 boxed); aligned text left edges across stacked blocks; generous inner padding so zero text touches or overflows panel borders in PowerPoint; when a slide has multiple rounded panels (2–3), each panel uses a distinct complementary projector-calibrated tint from the 7-palette system rather than repeating the exact same fill twice on one slide.
   - [ ] **Symmetric Margins, Top Anchor, Alignment & Confident Typography**: Equal breathing room on left and right (`<= 1200px`), first content/table anchored cleanly `30–56px` below title (zero dead `90px+` gap above standalone tables; generous `20–24px` table row padding), clean vertical alignment on multi-phase open-typography slides (2-column label-left / bullets-right grid with hairline divider) and **left-aligned 2-column Closing slide** (`Thank You / Questions?` + full-width hairline rule + aligned key-value grid), `18–22px` bullet spacing, bold `26–30px` subheadings, `22–28px` body, `22–25px` wide tables with clear `#FADCDC` / `#DCEBFB` highlight row.
   - [ ] **Large Diagrams Explained Cleanly**: No awkward 3-column mini-header rows floating over a large diagram — use either 1 clean bulleted textbox above or side-by-side bullet annotations beside the diagram!
   - [ ] **Detail-Rich Figures, Clear Horizontal/Vertical Gutters & Cleanly Separated Legends**: Zero text occluded or sliced by adjacent/stacked images (`>= 28–32px` horizontal gutter AND `>= 18–24px` vertical clearance below wrapped lines above any figure!); tiny baked-in raster legends cropped & redrawn at `18–20px` separated from adjacent text/table by `>= 22–28px` + hairline divider!
   - [ ] **Balanced Separation & Whitespace**: Stacked table-to-figure spacing comfortably inside `20–32px`; zero dead void.
   - [ ] **Non-Redundant Methods & Clean English**: Methods text adds genuine explanation beyond diagram labels; multi-point takeaways beside figures use aligned bullets in natural academic English.
   - [ ] **Goal → Objectives & Natural Conclusion**: Explicit overarching Goal above prominent Objectives; Conclusion written in natural complete declarative sentences (zero `"Objective X was achieved:"`) at generous `24–26px` type with visibly emphasized closing impact.
   - [ ] **Tables, Media & Template Integrity**: Three-line tables intact, cropped video posters clean with zero black bars, preferred font applied, `Conclusion` on `Title and Content`, verbatim spoken transcript in `memslides-speaker-notes`.
4. **Fix & Re-Audit Before Advancing**: If ANY automated error or visual issue is found, revise the slide(s) and re-run `audit_slides.py` until the module passes cleanly (up to 2 repair rounds per module), **then** move on to the next module.
