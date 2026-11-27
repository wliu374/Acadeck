# Personal Presentation Taste Skill (user_v3)

> Inducted from liked=3, disliked=0, before->after pairs=0.

## 1. DO — What the User Likes (Positive Preferences)
- **Target Density**: `low` (liked median: 16.0 body words/slide)
- **On-Slide vs. Speaker Notes**: Slides carry only the scannable skeleton: median ~16 body words per slide, p75 ~27, and about 55 words at most on rare concept-explanation slides. Section-divider and figure-led slides can have zero body text. Background and Methods slides use short, precise bullets or one or two definitional sentences that state exactly how the system works. Results slides let the figure or table carry the content, with text only for non-obvious findings. Everything else (transitions, secondary details, minor caveats, worked-through reasoning, why it matters) goes into Speaker Notes. Notes must be a verbatim first-person transcript the presenter reads aloud, about 40-130 words per content slide (liked median ~109). Notes are never meta-instructions like 'explain X here' and never repeat the slide's bullets word for word.
- **Narrative Flow**: Teaching-style, logically scaffolded flow: (1) title, then a brief recap or context link and an explicit plan or learning-goal slide; (2) each module opens with a title-only signpost section divider; (3) inside a module, start with motivation or the problem (why the naive approach fails, e.g., linear regression for pass/fail), then the working principle or mechanism, then variants or extensions, then practical use (tool, package, or field application); (4) results come after methods are fully explained and are figure- or table-led; (5) the conclusion ties back to the opening goals or objectives. A dense concept can continue over two consecutive slides with the same title. Closely related background points should be merged rather than spread across many sparse slides. Tangential details are cut from slides and mentioned briefly in the spoken notes. Interactive or task prompts (e.g., 'Task: mark the zones…') are welcome where they help the audience engage.
- **Method / Workflow Titles**: Short signpost topic noun phrases of 2-6 words naming the concept, with the acronym in parentheses on first use (e.g., 'Variable Rate Application (VRA)', 'Sensor-Based VRA', 'Kernel Tricks in Non-linear SVMs', 'Hard Margin vs. Soft Margin Classification'). Use an en-dash qualifier for context or recap ('Last Week – Linear Regression', 'Linear Regression for Exam Pass/Fail – Study Hour Problem'). A guiding question is allowed occasionally to set up a comparison ('Linear Classifiers: Which One Is Optimal?'). Section dividers use the bare topic name alone ('Logistic Regression', 'Support Vector Machine'). Single color, no two-tone words, no eyebrow tags.
- **Result / Conclusion Titles**: Keep the default as a clear signpost ('Results – <Specific Measure/Experiment>', 'Conclusion'). Use a calm, full-sentence takeaway title only for a key insight the figure can't state by itself (e.g., 'A smaller C value leads to a wider street but more margin violations'). Keep it to one restrained sentence with no hype words and no hero numbers. The Conclusion uses the standard Title and Content layout, and the closing 'Thank You / Questions?' is a separate final slide.
- **Aesthetic Direction**: Calm, restrained, clarity-first academic look on a bright white or light canvas with no dark slabs. Aptos is used throughout. Titles are about 32pt (~43px), body text 20-24pt, never under ~16pt (~21px), with captions or footnotes only allowed smaller. Hierarchy is simple: a title plus open bullets or a large figure, with almost no boxed cards (median 0 box shapes). Accent color is sparing, one emphasis color for key terms (deep red #C00000 first, blue #0070C0/#00B0F0 second), and never colored words in titles. Images appear on ~65% of slides and are large, cropped tightly, and placed according to their aspect ratio (wide figures go top text / bottom figure; tall or square ones go in a left-right split). Tables are clean three-line academic tables. No decorative badges, icons-for-decoration, gradients, KPI hero numbers, or AI-style ornamentation.
- **Preferred Fonts (`override_template_font: true`)**: Title `Aptos` · Body `Aptos`
- **Section-Aware Text vs. Visual Hierarchy**:
  - **Background / Motivation (`Text > Image`)**: Text conveys precise context; images/diagrams clarify text or provide visual grounding and balance empty space (text inside figures is fine).
  - **Materials & Methods (`Text > Image`)**: Explaining clearly how the study/system was built and how it works is the priority; figures clarify the mechanism.
  - **Results (`Image / Table > Text`)**: Let clear figures and three-line tables carry the slide; use text to explain non-obvious findings or complex visuals, and omit extra text when already self-explanatory.

## 2. DO NOT — Confirmed Dislikes & Revision Taboos (Negative Signals)
- **AVOID**: Fragmenting closely related background points across multiple sparse slides instead of merging them naturally.
- **AVOID**: Leaving tangential/secondary details on slides instead of pruning them to the spoken transcript.
- **AVOID**: Meta-instruction Speaker Notes instead of a verbatim first-person spoken transcript.
- **AVOID**: Leaving raw paper sub-figure labels `(a)/(b)` or thick white margins uncropped on figures.
- **AVOID**: Academic tables missing any of the three horizontal rules (top rule, header bottom rule, bottom rule) or detached tiny footnotes.
- **AVOID**: Oversized advertising-style KPI hero numbers, flashy AI ornamentation, two-tone colored title words, or decorative badges.
- **AVOID**: Shrinking detail-rich experimental figures or separating a result figure from its directly companion summary table.
- **AVOID**: Putting `Conclusion` on `Closing and Contact Info` (must use `Title and Content`; reserve `Closing and Contact Info` strictly for `Thank You / Questions?`).
- **AVOID**: Authoring all slides blindly in one pass without module-by-module visual audit for whitespace, balance, and clarity.

## 3. Inferred Soft Avoids (Absent in Liked Decks vs. AI Baseline)
- Small uppercase eyebrow/kicker tags above titles (0% occurrence across liked decks; common in generic AI slides).
- Heavy dark/black slab backgrounds or dark header bands (0% dark-background and 0% dark-block slides in liked decks).
- Boxed card grids / multi-panel tile layouts (median 0 box shapes; boxes appear only as a single highlight around a key equation or definition).
- Dense paragraph bullets (> ~27 body words/slide) on Results slides; save longer text for occasional concept-definition slides only.
- Punchy marketing-style assertion titles on every slide (only ~5% of liked titles are claims; signpost topics dominate at ~80%).
- Multiple competing accent colors on one slide; prefer one emphasis color (deep red) for key terms.
- Small, uncropped figures floating in whitespace.

## 4. Hard Rules (Enforced Automatically in `inspect_slide`)
- `no_eyebrow_kicker`: `True`
- `no_heavy_dark_blocks`: `True`
- `avoid_boxy_card_clutter`: `True`
- `min_body_font_px`: `21`
- `no_consecutive_layout_repeats`: `True`
- `never_shrink_key_result_figures`: `True`

## 5. Synthesized Taste Lessons
- Target low on-slide text density: ~16 median body words per content slide, ~27 at p75; title-only section dividers and figure-only slides are fine.
- Default to signpost topic titles (2-6 words, acronym in parentheses); use a full-sentence takeaway title only for a genuinely key insight.
- Open each major module with a bare-topic section divider, and start the deck with a recap/context slide plus a plan or learning-goal slide.
- Build each concept as motivation/problem -> principle/mechanism -> variants -> practical application before showing results.
- Put an image or figure on most slides (~65% of liked slides) and size it large; let figures and tables lead Results slides.
- Move elaboration into first-person, read-aloud Speaker Notes (~40-130 words per content slide) rather than adding bullets.
- Keep body text >= 21px (~16-24pt) and titles around 43px (~32pt) in Aptos, on a bright canvas with sparing deep-red emphasis.
