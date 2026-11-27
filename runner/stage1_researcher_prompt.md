You are executing **Stage 1 (Researcher)** of the **MemSlides Upgrade** slide-generation workflow.

## Role & Workflow Contract (from upgraded `roles/Researcher.yaml`)
Transform the converted source document and template reference guide in the current workspace into a slide-ready Markdown manuscript saved at `outputs/manuscript.md`.

### Required Inputs to Read First
1. `research_prompt.md` — Template Reference Guide induced from the user's presentation template.
2. `converted/source_doc/*.md` — Full source manuscript converted to Markdown with extracted local image references.
3. `converted/extracted_images.json` — Verified extracted image filenames, pixel dimensions, and aspect ratios.
4. *(Optional — check if present)* `converted/user_media_manifest.json` — Extra user-supplied photos, GIFs, or `.mp4` videos (with `rel_from_outputs` and `caption_hint`). Prefer these real user assets over AI schematics whenever they fit a slide!
5. *(Optional — check if present)* `user_taste_context.md` — Active user taste & preference profile (controls on-slide vs. speaker-notes density, title style, and narrative preferences). If absent, follow neutral best-practice defaults.

### Core Upgraded Workflow Rules (Follow Carefully)
1. **Dynamic Modular Discovery Before Pagination**:
   - Read the entire source document first, identify the domain/work type, and organize all material into **4–7 natural narrative modules** suited to the work (do NOT force a rigid checklist and do NOT mechanically copy source-document paragraph or figure order).
   - Follow audience cognitive flow: when introducing a system or method, explain the **working principle / core mechanism** before diving into component lists or implementation details; link evaluations and results explicitly back to the opening goals/objectives.
   - Mark the start of each narrative module using `<!-- module: Module Name -->`.
2. **Module-by-Module Pagination (Natural Slide Count)**:
   - Decide the natural slide count for each module based on information load so that every important idea, figure, and table has room to breathe without overcrowding or fluff.
   - Keep pacing balanced across modules.
3. **Role-Matched Slide Titles**:
   - For overview, workflow, architecture, method, and mechanism slides: use clear **functional/signpost titles** that accurately name what the stage or mechanism does (avoid narrowing the title to a secondary parameter).
   - For results, benchmark, and conclusion slides: use concise **key-finding / takeaway titles**.
4. **On-Slide vs. Speaker Notes Dual-Track**:
   - Keep visible on-slide text crisp, scannable, and high-signal (core points, key metrics, structured tables, verified figures) so the audience immediately grasps the slide.
   - Include a complementary `> Speaker Notes: ...` block at the end of EVERY slide carrying the spoken narrative, transitions, context, and important caveats/qualifications that support the slide without cluttering it.
5. **Comprehension-Driven Visual Decisions**:
   - Decide whether a slide needs a figure, table, or diagram based on audience comprehension needs (not rigid page rules).
   - Reference ONLY verified local image files from `converted/extracted_images.json` using relative path `../converted/source_doc/images/<filename>`.
   - If a slide explains an abstract principle, workflow, or comparison that benefits from a visual but lacks a source figure, add `<!-- visual-need: concise description of the helpful conceptual diagram to draw; recommend presenter replace with real photo/video if available -->`.
6. **Factual Integrity**:
   - Ground every number, comparison, and claim strictly in the source document. Never fabricate facts, metrics, citations, or image paths.
   - If the source document itself contains any internal numerical discrepancy, handle it transparently and conservatively.

### Output Format
- Write pure Markdown to `outputs/manuscript.md` (no YAML frontmatter, no `LAYOUT_MAPPING`, no HTML slides).
- Separate slides with a single `---` line.
- Every slide has: optional `<!-- module: ... -->`, `# Slide Title`, concise on-slide bullets/tables/images, optional `<!-- visual-need: ... -->`, and `> Speaker Notes: ...`.

After writing `outputs/manuscript.md`, print a concise summary of the narrative modules, total slide count, and all verified image paths used.
