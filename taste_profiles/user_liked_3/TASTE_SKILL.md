# Personal Presentation Taste Skill (user_liked_3 · Updated from Conference Review)

## 1. DO — What the User Likes
- **Clarity-First Academic Restraint (De-AI'd)**: Calm, honest, unadorned academic presentation style. Plain single-color titles, concise natural text, clean tables, and generous whitespace without flashy ornamentation.
- **Strict Causal Narrative & Editorial Pruning**:
  - Open gradually: **Domain Background (Advantages & Current Limitations) → Research Gap → System Goal & Objectives** (never derive Objectives from generic "why it's hard" engineering constraints).
  - Actively prune secondary/tangential items for story flow — keep only what advances the core narrative on screen, and mention minor points briefly in the spoken transcript.
- **One Core Idea Per Slide**: Keep each slide focused on one clear topic. Only pair two tightly related items when necessary, and arrange co-equal pairs **left-to-right** rather than top-to-bottom.
- **Large, Readable Detail Figures**: Give detail-heavy field/detection figures (e.g., plots with small target markers) their own large uncramped canvas so back-row viewers can actually read fine markers.
- **Speaker Notes = Real Spoken Transcript**: Write every slide's notes as a natural, first-person spoken transcript the presenter can deliver directly on stage (NOT meta-instructions).
- **Template Layout Discipline**: `Conclusion` uses standard `Title and Content` (never `Closing and Contact Info`; reserve `Closing and Contact Info` strictly for `Thank You / Questions?`).

## 2. DO NOT — Confirmed Dislikes (Hard Taboos)
- **NO oversized ad-style KPI numbers**: Never display giant marketing-style callout numbers (`136.3 FPS`, `86.5%`, `63 ms`); express results cleanly in concise text and tables.
- **NO flashy AI aesthetics**: No gimmicky two-tone colored phrases in titles, no decorative badges/pills, no heavy dark/black slabs, no boxy card grids, no eyebrow kickers.
- **NO squeezing two major figures onto one slide**: Never shrink a detail-rich field figure to stack it with a confusion matrix on the same page.
- **NO filler cartoon diagrams**: Stick to real manuscript figures and clean native tables (at most 1 clean conceptual workflow diagram if truly essential).

## 3. Hard Rules
- `no_eyebrow_kicker`: `true`
- `no_heavy_dark_blocks`: `true`
- `avoid_boxy_card_clutter`: `true`
- `no_oversized_kpi_callouts`: `true`
- `anti_ai_ornamentation`: `true`
- `one_core_idea_per_slide`: `true`
- `prefer_left_right_over_top_bottom_for_pairs`: `true`
- `conclusion_uses_content_layout_not_closing`: `true`
- `speaker_notes_as_spoken_transcript`: `true`
- `min_body_font_px`: `20`
