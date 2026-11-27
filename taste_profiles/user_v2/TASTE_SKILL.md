# Personal Presentation Taste Skill (user_v2)

> Inducted from liked=6 reference decks + explicit user preferences & design principles.

## 1. DO — What the User Likes (Positive Preferences)
- **Preferred Font (`override_template_font: true`)**: **`Aptos`** for both slide headings and body text (clean, modern academic sans-serif).
- **Section-Aware Text vs. Visual Hierarchy**:
  - **Background / Motivation**: **Text > Image** — concise, accurate text communicates domain context and limitations better than standalone pictures; visuals/diagrams help clarify the text or provide real-world visual grounding and fill empty canvas gracefully (figures containing text are fine).
  - **Materials & Methods ("How it works")**: **Text > Image** — clearly explaining *how* the study/system was built and *how it works* is paramount; schematics, photos, and diagrams clarify the mechanism described by the text.
  - **Results / Evaluation**: **Image / Table > Text** — because methods were already explained, let clear figures and three-line tables carry the slide. Use concise text to explain non-obvious findings or help the audience read complex plots/maps; if a figure or table is already completely self-explanatory, do not force unnecessary text beside it.
- **Content Density & On-Slide vs. Speaker Notes**:
  - Present on two tracks: clean, visually balanced slides on screen + a **verbatim, first-person spoken transcript** (~80–120 spoken words per content slide) in PowerPoint Speaker Notes (`"Today I want to share..."`, NEVER meta-instructions).
  - *Note on classroom vs. conference density*: the 6 liked decks include step-by-step lecture animations (pulling raw median down to ~9 words/slide). For conference talks, keep slides concise **without leaving sparse, half-empty pages** — merge closely related ideas naturally and pair figures with helpful explanations or companion tables where appropriate.
- **Narrative Flow**: Understand the manuscript's actual thesis and organize modules autonomously (no rigid per-paper recipes). Dynamically merge closely related context/background points instead of scattering one concept across multiple sparse slides. Cut tangents to Speaker Notes. Tie Results back to the study's goals/objectives, put `Conclusion` on `Title and Content`, and end with a simple `Thank You / Questions?` slide.
- **Layout Geometry & Figure Craft**:
  - **Preprocess paper figures** before placement: crop excess white margins and remove corner paper sub-figure labels like `(a)`, `(b)`.
  - **Aspect-ratio-driven layout**: choose top-bottom vs. left-right dynamically from the cropped image's actual shape (wide/flat figures → text above & large figure below; tall/square figures → balanced left-right split).
  - Pair closely related items (or a result figure + its companion summary table) cleanly with balanced visual weight.
- **Academic Three-Line Tables**: Always render full three-line academic tables (**top rule + header bottom rule + bottom rule**). Place footnotes either **tightly attached** immediately below the table or as a clearly readable standalone block.
- **Title Style & Aesthetics**: Short, calm signpost or topic titles (32–42pt, single color, no two-tone words, no eyebrow kickers). Light canvas, sparing functional accent color (e.g., deep red `#D00000` / `#C00000` or blue `#0070C0`), zero boxy card clutter, zero gradients/badges/giant KPI ad banners.

## 2. DO NOT — Confirmed Dislikes & Revision Taboos
- **AVOID**: Rigidly scripting paper-specific slide sequences instead of letting the model understand the manuscript and merge fragmented slides naturally.
- **AVOID**: Large dead voids / excessive whitespace left unchecked (always audit module-by-module and adjust layout, figure scale, or companion visuals).
- **AVOID**: Leaving raw paper sub-figure labels `(a)/(b)` or wide white margins uncropped on figures.
- **AVOID**: Tables missing their top border line, or tiny footnotes floating far below the table.
- **AVOID**: Meta-instruction Speaker Notes (`"Explain X to the audience"`).
- **AVOID**: Oversized ad-style KPI hero numbers (`136.3 FPS`, `86.5%` billboards), flashy AI ornamentation, two-tone title gimmicks, eyebrow kickers, dark slab slides, and boxy card grids.
- **AVOID**: Putting `Conclusion` on `Closing and Contact Info` (use `Title and Content`).

## 3. Hard Rules (Enforced Automatically in `audit_slides.py` & `export_on_template.py`)
- `preferred_font_family`: `"Aptos"`
- `three_line_table_required`: `True`
- `crop_figure_margins_and_sublabels`: `True`
- `module_by_module_visual_audit`: `True`
- `no_eyebrow_kicker`: `True`
- `no_heavy_dark_blocks`: `True`
- `avoid_boxy_card_clutter`: `True`
- `min_body_font_px`: `20`
- `never_shrink_key_result_figures`: `True`
