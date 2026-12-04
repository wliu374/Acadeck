# Acadeck — Architecture & Engineering Notes

**Acadeck** extends the upstream [MemSlides](https://github.com/huohua325/Memslides) framework (Apache-2.0) into a paper-to-slides generation workflow. All core workflow upgrades are domain-agnostic and work in pure neutral mode out of the box; an optional distilled low-density taste profile (`taste_profiles/user_v3/`) is also bundled for users who want clean academic styling immediately.

## Key Engineering Upgrades Over Upstream MemSlides

1. **Dynamic Modular Storytelling & Complete Results Coverage (`runner/stage1_conference_prompt.md`, `src/memslides/roles/Researcher.yaml`)**
   - Organizes source manuscripts into 4–7 dynamic narrative modules (*Context/Advantages → Limitations → Research Gap → Goal & Objectives → Methods → Results → Conclusion*) rather than copying manuscript paragraphs linearly.
   - Enforces complete coverage of every Results subsection, primary figure panel, and quantitative table so key experimental evidence is never silently dropped.
   - Matches title style to slide role (concise signpost titles for workflow/method slides; restrained declarative findings for key result/conclusion slides).

2. **On-Slide vs. Verbatim Speaker Notes Dual-Track (`stage1_conference_prompt.md`, `stage2_template_conference_prompt.md`, `runner/export_on_template.py`)**
   - Keeps slides scannable and low-density while placing spoken transitions, context, and caveats in verbatim first-person Speaker Notes (`> Speaker Notes:`) that presenters can read aloud on stage.
   - Embeds notes inside non-rendered `<script type="text/plain" id="memslides-speaker-notes">` blocks and exports them natively into PowerPoint's Speaker Notes pane.

3. **Scientific PDF Figure & Video Preprocessing (`runner/prepare_workspace.py`, `runner/preprocess_images.py`, `runner/preprocess_videos.py`)**
   - Renders PDF figures as 220-DPI composites so vector axes, tick labels, and legends stay intact instead of breaking apart during raw bitmap extraction.
   - Strips publisher vertical watermarks and conservatively crops excess white margins plus corner `(a)/(b)` sub-figure markers.
   - Auto-discovers optional field photos, GIFs, and `.mp4/.mov/.webm` videos in `--materials-dir`; runs `ffmpeg` to crop static black pillarbox/letterbox bars, generate poster PNGs, and record post-crop aspect ratios.

4. **Aspect-Ratio Routing & Anti-Repetition Rhythm (`runner/prepare_workspace.py`, `src/memslides/templates/layout_planner.py`)**
   - Probes real post-crop `(width, height)` aspect ratios (`panoramic_wide`, `landscape`, `square`, `portrait`) and injects explicit layout guidance into `page_execution_plan.md`.
   - Applies a diversity penalty so consecutive slides do not repeat the exact same visual template.

5. **Direct Native Master-Layout Mounting & Office CloudFonts Sync (`runner/export_on_template.py`, `runner/extract_dom.js`)**
   - Instantiates slides directly onto the user's real `.pptx` master layouts, keeping authentic institutional logos, seals, and footers intact while writing 100% native editable foreground text boxes, shapes, three-line tables, rasterized 2x SVGs, and playable `<video>` shapes.
   - Injects local Office CloudFonts (e.g., `Aptos`) into headless Chrome during auditing and export so line wrapping matches Microsoft PowerPoint.
   - Unifies sibling `<li>` items into multi-paragraph text frames and preserves strict OOXML cell border ordering (`lnL/lnR/lnT/lnB`) for crisp academic three-line tables.

6. **Academic Visual Craft Skill & 15+ Automated Per-Module Audit Checks (`skills/slide-layout-design/SKILL.md`, `runner/audit_slides.py`)**
   - Guides module-by-module design: equal-width (`50% / 50%`) soft-tint contrast panels with distinct tints, clean redrawn vector/HTML legends, compact `Parameter | Specification` tables, and legible wide tables (`22–25px`).
   - Enforces 15+ deterministic checks before export: symmetric safe zones, text-image/table/panel overlap, container overflow buffers, three-line table rule completeness, wide-table font floor (`>= 20.5px`), `<video>` bounds, and verbatim speaker-note validation.

7. **Optional Taste Profile Induction (`runner/induct_taste.py`, `taste_profiles/user_v3/`)**
   - Omit `--profile` for pure neutral defaults, pass `--profile taste_profiles/user_v3/user_taste_profile.json` to reuse the bundled low-density academic style, or run `python runner/induct_taste.py` on your own historical decks in `reference_decks/`.
