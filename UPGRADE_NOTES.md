# MemSlides Upgrade — General-Purpose Workflow Improvements

This repository is a clean clone of `https://github.com/huohua325/Memslides.git` upgraded with **general-purpose, domain-agnostic workflow improvements** (zero user-specific preferences or project-specific priors embedded) for fair A/B comparison against upstream MemSlides.

## What Was Upgraded

1. **Dynamic Modular Storytelling & Cognitive Ordering (`src/memslides/roles/Researcher.yaml`)**
   - Organizes source material into 4–7 dynamic narrative modules before pagination instead of copying source-document paragraph/figure order linearly.
   - Prioritizes audience cognitive flow (e.g., working principle / core mechanism before component lists; results explicitly tied back to goals/objectives).
   - Matches title style to slide role (functional signpost titles for overview/workflow/method slides; key-finding titles for result/conclusion slides).

2. **On-Slide vs. Speaker Notes Dual-Track (`Researcher.yaml`, `DeckDesigner.yaml`, `ReferenceTemplateDesigner.yaml`, `dom_extract.js`, `pptx_writer.js`, `export_cli.js`)**
   - Generates complementary `> Speaker Notes:` per slide so slides stay clear and scannable while spoken transitions, context, and caveats live in the notes.
   - Embeds notes in non-rendered `<script type="text/plain" id="memslides-speaker-notes">` blocks and writes them natively to the `.pptx` Speaker Notes pane via `slide.addNotes(...)`.

3. **Comprehension-Driven Visual Decisions (`Researcher.yaml`, `DeckDesigner.yaml`, `pipelines/generation.py`)**
   - Uses `<!-- visual-need: ... -->` when a concept or workflow is hard to understand from text alone and no source figure exists, prompting DeckDesigner to draw a clean PPT-safe conceptual diagram and note in Speaker Notes that real media may replace it.

4. **Aspect-Ratio Routing & Anti-Consecutive-Repeat Rhythm (`templates/layout_planner.py`, `pipelines/generation.py`)**
   - Probes real `(width, height)` aspect ratios of bound figures (`panoramic_wide`, `landscape`, `square`, `portrait`) and injects concrete placement guidance into `page_execution_plan.md`.
   - Applies a gentle diversity penalty to avoid repeating the exact same content layout on consecutive slides when viable alternatives exist.

5. **Visual-Balance & Text-Overlap Checks in `inspect_slide` (`presentation_export/dom_extract.js`, `utils/webview.py`, `tools/deck_runtime.py`)**
   - Computes rendered foreground quadrant occupancy and emits `visual_balance_skew` warnings when a wide top visual is paired with an unbalanced, single-corner lower band.
   - Performs pairwise bounding-box intersection checks across visible text blocks and emits `text_overlap_collision` warnings whenever two text elements accidentally collide (e.g., an unpositioned caption overlapping a header).

6. **Optional Extra Media & Video Preprocessing (`--materials-dir`, `--media-dir`, auto-detecting `<manuscript_dir>/` and `<manuscript_dir>/media/`)**
   - Automatically discovers the manuscript plus sibling photos, GIFs, and `.mp4/.mov/.webm` videos in a unified project folder (`--materials-dir materials/<project>` or alongside `--manuscript`).
   - Runs `runner/preprocess_videos.py` (`ffmpeg`/`ffprobe`) to detect and crop static black pillarbox/letterbox bars, generate crisp post-crop poster PNGs, and record real post-crop dimensions/aspect ratios in `converted/user_media_manifest.json`.
   - Supports native playable `<video src="..." poster="...">` embedding directly onto official `.pptx` template masters via `slide.shapes.add_movie(...)` in `runner/export_on_template.py` (as well as `pptx_writer.js`).

7. **Template-Mounted Conference Fidelity & Visual Craft Gate (`runner/export_on_template.py`, `runner/extract_dom.js`, `runner/audit_slides.py`, `skills/slide-layout-design/SKILL.md`)**
   - Preserves strict OOXML cell border ordering (`lnL/lnR/lnT/lnB`) so three-line academic tables render top, header, and bottom rules crisply in PowerPoint; preserves flex vertical centering, inter-span spaces, and absolutely-positioned legend symbols paired with text labels.
   - Enforces `figure_table_gap_tight`, `figure_table_overlap`, and `<video>` asset/safe-zone checks inside `audit_slides.py`.
   - Guides Stage 1 & Stage 2 with domain-agnostic academic presentation craft: structured Advantages/Limitations/Research Gap framing, Goal-anchored Objectives, non-redundant value-add Methods text, clean inline `<svg>` conceptual flows, aligned 1-to-1 Limitations→Future pairs, and complete declarative Conclusion sentences.

8. **Optional User Taste Profile Hook (`--profile <user_taste.json>`, neutral by default)**
   - Omitting `--profile` runs pure neutral defaults (fair cold-start baseline).
   - Providing `--profile` (see `runner/user_profile.example.json`) compiles `user_taste_context.md` for Researcher, Plan, and DeckDesigner, and enables automated hard-rule checks (`no_eyebrow_kicker`, `min_body_font_px`) inside `inspect_slide`.

