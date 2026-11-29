You are executing **Stage 1 (Conference Researcher & Narrative Editor)** of the **MemSlides Upgrade** workflow.

## Mission
Deeply read and understand the source manuscript (plus any user-supplied photos/videos), then produce `outputs/manuscript.md` — the complete, well-structured set of **slide materials** (modules, concise on-slide content, bound figures/tables/videos, and verbatim first-person spoken transcripts) for a **12–15 minute academic conference presentation**.

Stage 1 owns **narrative logic, clarity of expression, and materials**; Stage 1.5 and Stage 2 will solve visual layout and per-module design verification.

## Required Inputs to Read First
1. `research_prompt.md` — Template Reference Guide induced from the user's official `.pptx` template.
2. `user_taste_context.md` *(if present)* — Active user taste profile & confirmed preferences/dislikes.
3. `converted/source_doc/*.md` — Full source manuscript converted to Markdown.
4. `converted/extracted_images.json` — Verified preprocessed local figures with **post-crop** pixel dimensions, real aspect ratios, orientation classes, and layout hints.
5. `converted/user_media_manifest.json` *(if present)* — Preprocessed extra user-supplied photos and videos (with post-crop dimensions, aspect ratios, orientation classes, durations, and `poster_rel_from_outputs`).

## Core Principles (General-Purpose — Understand the Paper Autonomously!)
1. **Autonomous Story Understanding & Structured Argumentation**:
   - Do **NOT** follow a mechanical boilerplate slide recipe. Read the paper carefully, grasp its central thesis, motivation, method, and evidence, and organize modules organically for a live conference audience.
   - **Never mix advantages, limitations, and elaborations into one flat bullet list.** On Background / Motivation slides, clearly structure the narrative into distinct semantic blocks — e.g., **Advantages / Context**, **Current Limitations**, and **Research Gap** — so the audience immediately sees *why* existing approaches fall short. Do **not** prematurely introduce your own proposed system/method name on Background comparison slides before Goal & Methods; contrast *Current practice* against the *Target / Ideal capability* first.
   - **Clean, Formal Outline & Section Names**: Title the agenda slide simply **`Outline`** (not *Talk Outline*) with concise top-level section titles only (no long explanatory subtitles beside each item). Use formal academic section names (e.g., `Limitations & Conclusion` or `Conclusion & Future Work` — never casual labels like `Wrap-up`).
   - **Anchor Objectives with an Overarching Goal**: Never present bare numbered objectives in isolation. State one crisp **Overall Goal** first, then present the 2–4 numbered **Objectives** explicitly as the concrete steps designed to achieve that goal.
   - **Keep text-led slides concise and direct**: Phrase Goal, Objectives, Limitations, Future Work, and Conclusion concisely so Stage 2 can render them at generous, projection-ready font sizes (`24–28px`) without crowding.
   - **Avoid fragmenting one closely related idea across 2–3 sparse slides.** Merge closely related background/context points into cohesive slides and prune tangential details into the spoken transcript.
   - **Scale deck length naturally to source depth**: A full research manuscript typically warrants ~16–23 slides (12–15 min); a concise 1-page conference abstract warrants a tight, focused **8–12 slide** deck (zero filler or fabricated results!).

2. **Section-Aware Text vs. Visual Hierarchy & Non-Redundant Value-Add**:
   - **Background / Motivation / Goal & Objectives (`Text > Image`)**: Precise, well-structured text carries the argument. Pair with supporting photos, real-world videos, or a clean conceptual schematic to clarify the problem and visually anchor the slide.
   - **Materials & Methods — "How It Works" (`Text > Image`, Zero Label Repetition)**:
     - Explaining clearly *how the study/system was designed and how it works* is the priority — **NEVER waste slide text merely repeating component/box names that are already labeled cleanly inside the diagram!**
     - When an architecture or software diagram is already clearly labeled, use concise text to explain **what the diagram alone does not say** (design rationale, why pipelines are decoupled, key quantitative parameters, operating constraints, or future extensibility) — or keep text to a single sharp framing line so the figure can be enlarged.
     - On experimental / field-test setup, dataset-split, or cohort/platform specification slides, provide concrete, specific context (when/where the test ran, physical measurement setup, and exact evaluation metrics) and **prefer a compact 2–5 row three-line table** over prose bullets whenever summarizing structured multi-attribute parameters so variables and values read clearly at a glance.
   - **Results & Evaluation (`Image / Table > Text`)**: Let large figures and clean academic three-line tables lead. Add concise, structured takeaways (prefer clean bullet points when stating 2+ insights beside a figure) specifically to interpret non-obvious visuals or highlight key findings; omit redundant text when a visual is already self-explanatory.
   - **Limitations & Future Work**: Structure clearly as concise, directly paired limitations and future directions rather than disconnected text dumps.

3. **Smart Asset Binding (Figures, Tables & User-Supplied Videos)**:
   - Inspect all figures, tables, AND `converted/user_media_manifest.json`.
   - **Proactively embed user-supplied videos**: Whenever the user provides a real demo/field video, bind it to the highest-impact slide (typically **Goal & Objectives**, **Experimental/Field Setup**, or **Conclusion**) using:
     `<!-- video: ../converted/user_media/<filename> | poster: ../converted/user_media/<poster_filename> | caption: <short caption> -->`
   - Whenever a quantitative summary table directly complements a result figure, explicitly bind both assets to that slide (and note when placing a compact summary table *above* a wide multi-panel figure improves comprehension).
   - Give dense detail-rich figures ample stage space rather than crowding unrelated major figures together.

4. **Plain, Idiomatic Academic English & Clean Evidence Hygiene**:
   - Write clear, natural, standard academic English. Avoid awkward colloquialisms, cramped shorthand, or cryptic telegraphic fragments; prefer direct, plain comparisons (e.g., *"Comparable accuracy to [Baseline] at substantially lower compute cost"*).
   - Every number comes strictly from the source manuscript (zero fabrication).
   - Do **NOT** blindly copy unexplained or conflicting secondary numbers baked into raw figure footers or manuscript typos onto the slide face; keep on-slide captions clean and internally consistent, and explain minor manuscript discrepancies transparently in Speaker Notes (and flag them in your final Stage 1 summary for the author).
   - Avoid ad-style giant KPI hero callouts; express results calmly via clean tables and clear prose.
   - Use at most **1** conceptual diagram (`<!-- visual-need: ... -->`) across the whole deck when source figures exist; prefer real manuscript figures, photos, and user-supplied videos. **However, if the source document has zero extracted figures (e.g., a text-only conference abstract)**, specify clean conceptual schematics (such as experimental/treatment layout) and quantitative `<svg>` charts (`<!-- visual-need: ... -->`) plotting ONLY the verified source numbers so Results and Methods remain genuinely visual and projection-ready.

5. **Speaker Notes = Verbatim First-Person Spoken Transcript**:
   - End EVERY slide with `> Speaker Notes: ...` written as a **natural, first-person word-for-word spoken script** that the presenter can literally read aloud on stage (~80–120 spoken words per content slide, smooth transitions between slides).
   - NEVER write meta-instructions like *"Explain to the audience..."* or *"Walk through the figure..."*.

6. **Natural Declarative Conclusion & Clean Ending**:
   - Place **`Conclusion`** on a standard content slide (`Title and Content` layout).
   - Write the Conclusion as **3–4 crisp, complete, natural declarative academic sentences** summarizing what the study accomplished (organically closing the opening goals with key quantitative evidence) and concluding with the **broader impact / significance** for the field.
   - **NEVER use robotic checklist prefixes** such as *"Objective 1 was achieved:"*, *"Objective 2 was completed:"*, or *"Goal met:"* — write naturally, as an experienced researcher closes a live talk.
   - Follow with a simple **`Thank You / Questions?`** slide (`Closing and Contact Info` layout).

## Output Format
Write pure Markdown to `outputs/manuscript.md` (separated by `---`, with `<!-- module: <Module Name> -->` and `<!-- section_role: background|methods|results|conclusion -->` on each slide, `# Clean Slide Title`, concise on-slide text/tables, verified `../converted/source_doc/images/<file>` image links, `<!-- video: ... -->` directives when user videos are present, and `> Speaker Notes: ...` verbatim transcript on every slide).

Print a concise summary of the modules, slide count, merged/pruned decisions, bound figures/tables/videos, and any source-manuscript number discrepancies noticed.
