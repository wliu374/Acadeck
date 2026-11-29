# MemSlides Upgrade

**A taste-calibrated, template-mounted academic & technical slide generation workflow built on top of [MemSlides](https://github.com/huohua325/Memslides).**

This repository extends the upstream **MemSlides** framework (Apache-2.0) into an end-to-end conference presentation tool designed for turning scientific papers (and optional field photos/videos) into clean, editable, projection-ready `.pptx` decks mounted directly onto official PowerPoint templates—paired with verbatim first-person speaker notes and automated visual auditing.

> **Upstream attribution:** Core runtime, memory abstractions, and base repository structure come from [MemSlides](https://github.com/huohua325/Memslides) by Ye Jin, Yangyang Xu, Jun Zhu, and Yibo Yang ([arXiv:2606.17162](https://arxiv.org/abs/2606.17162)). See [Citation](#citation) and [License](#license) below.

---

## What's Upgraded vs. Upstream MemSlides

| Area | Upstream MemSlides | MemSlides Upgrade (This Repository) |
| --- | --- | --- |
| **Template Mounting & PowerPoint Fidelity** | Generic HTML-to-PPTX export; Chrome vs. PowerPoint font metrics can diverge and cause wrapping/overflow. | Direct native master-layout mounting via `runner/export_on_template.py` + `runner/extract_dom.js`: injects local Office CloudFonts (e.g., `Aptos`) into headless Chrome so line wrapping matches PowerPoint, unifies sibling `<li>` items into single multi-paragraph text frames, preserves strict OOXML three-line table borders (`lnL/lnR/lnT/lnB`), and embeds playable native `<video>` shapes. |
| **Scientific PDF Figure & Video Preprocessing** | Basic asset extraction that can fragment vector axes/legends or leave journal margins, watermarks, and black video bars. | `runner/prepare_workspace.py`, `runner/preprocess_images.py`, and `runner/preprocess_videos.py` perform 220-DPI composite PDF figure rendering (preserving vector axes and legends), publisher vertical-watermark stripping, automatic white-margin and `(a)/(b)` sub-label cropping, and `ffmpeg` black-bar cropping with poster-frame extraction. |
| **Academic Layout & Aesthetic Skill** | General slide generation prompts. | Dedicated general-purpose `skills/slide-layout-design/SKILL.md`: projector-calibrated 7-palette soft-tint rounded panels, strictly equal-width (`50% / 50%`) contrast panels with distinct per-panel tints on multi-panel slides, aspect-ratio-driven layout matrix, clean redrawn vector/HTML legends, selective academic three-line tables (`22–25px` wide tables, compact `Parameter \| Specification` setup tables), and natural declarative conclusions. |
| **Narrative Logic & Results Completeness** | Standard manuscript drafting. | Dual-stage conference prompts (`runner/stage1_conference_prompt.md`, `runner/stage2_template_conference_prompt.md`) enforce causal storytelling (*Context/Advantages → Limitations → Research Gap → Goal & Objectives → Methods → Results*), **complete coverage of every Results subsection, primary figure panel, and quantitative table**, and verbatim first-person read-aloud Speaker Notes on every slide. |
| **Automated Per-Module Visual Audit Gate** | Basic layout checks. | `runner/audit_slides.py` enforces 15+ deterministic checks module by module before export: symmetric page safe zones, text-image overlap & gutter width, table-text & text-container overlap, PowerPoint container overflow buffers, three-line table rules, wide-table font floor (`>= 20.5px`), and speaker-note validation. |
| **Bundled Personal Taste Profile** | Requires building preferences interactively from scratch. | Ships with a distilled, low-density academic presentation taste profile (`taste_profiles/user_v3/`, ready to use without needing the original reference decks) plus `runner/induct_taste.py` so you can customize or run in pure neutral mode by omitting `--profile`. |

For detailed engineering notes on each module, see [UPGRADE_NOTES.md](UPGRADE_NOTES.md).

---

## Example Outputs

All example slides below were exported directly to native editable `.pptx` on a real institutional master template and rendered by **Microsoft PowerPoint** (zero manual touch-ups).

### Example 1 — Precision Agriculture / UAV Remote Sensing
- **Source paper:** [Forage biomass estimation using UAV-based remote sensing and machine learning (PDF)](materials/Biquan/Forage%20biomassestimation%20using%20UAV-based%20remote%20sensing%20and%20machine%20learning.pdf)
- **Generated deck (26 slides, editable `.pptx` + Speaker Notes):** [Biquan_ForageBiomass_Conference_v3_Opus55claude_UNL.pptx](outputs/Biquan_ForageBiomass_Conference_v3_Opus55claude_UNL.pptx)

<table>
  <tr>
    <td width="50%">
      <img src="assets/examples/biquan_03_background_panels.png" alt="Biquan Slide 3: Equal-width contrast panels and conceptual pasture sampling diagram" />
      <br /><sub><strong>Background & Motivation:</strong> equal-width 50/50 rounded panels + domain-intuitive vector sampling illustration.</sub>
    </td>
    <td width="50%">
      <img src="assets/examples/biquan_21_maps_legend.png" alt="Biquan Slide 21: Vertically aligned RGB, NDVI, and forage biomass maps with redrawn legends" />
      <br /><sub><strong>Multi-Layer Spatial Results:</strong> aligned RGB, NDVI, and biomass maps with redrawn high-legibility vector legends & scale bar.</sub>
    </td>
  </tr>
  <tr>
    <td colspan="2" align="center">
      <img src="assets/examples/biquan_22_sampling_table.png" width="72%" alt="Biquan Slide 22: Enlarged NDVI map paired with full percentile three-line table" />
      <br /><sub><strong>Integrated Map + Quantitative Table:</strong> full-width NDVI map paired with a complete three-line percentile table and clean takeaways.</sub>
    </td>
  </tr>
</table>

### Example 2 — Cancer Biology / Spatial Multi-Omics
- **Source paper:** [Spatial Mapping of the Precancer-to-Cancer Transition in Breast and Prostate (PDF)](materials/Xinhao/Spatial%20Mapping%20of%20the%20Precancer-to-Cancer%20Transition%20in%20Breast%20and%20Prostate.pdf)
- **Generated deck (22 slides, editable `.pptx` + Speaker Notes):** [Xinhao_SpatialTransition_Conference_v10_UNL.pptx](outputs/Xinhao_SpatialTransition_Conference_v10_UNL.pptx)

<table>
  <tr>
    <td width="50%">
      <img src="assets/examples/xinhao_03_background_biology.png" alt="Xinhao Slide 3: Shared biology and 2D limitations with Research Gap and biological diagram" />
      <br /><sub><strong>Causal Framing:</strong> 50/50 contrast panels + full-width Research Gap callout above the biological transition schematic.</sub>
    </td>
    <td width="50%">
      <img src="assets/examples/xinhao_10_3d_lightsheet.png" alt="Xinhao Slide 10: 3D lightsheet fluorescence volumes" />
      <br /><sub><strong>Figure-Led Results:</strong> crisp composite PDF figure extraction preserving fine 3D coordinate axes and annotations.</sub>
    </td>
  </tr>
  <tr>
    <td colspan="2" align="center">
      <img src="assets/examples/xinhao_17_protein_validation.png" width="72%" alt="Xinhao Slide 17: Three-line protein validation table paired with CODEX and IF microscopy" />
      <br /><sub><strong>Side-by-Side Table + Microscopy:</strong> highlighted three-line statistical table paired cleanly with CODEX/IF fluorescence panels.</sub>
    </td>
  </tr>
</table>

---

## Quick Start

### 1. Environment Setup
Recommended: **Python 3.11+**, **Playwright Chromium**, **PyMuPDF**, **python-pptx**, **Pillow**, and **ffmpeg** (optional, for video black-bar cropping).

```bash
git clone https://github.com/wliu374/memslides-upgrade.git
cd memslides-upgrade

python -m venv .venv
# Activate your virtual environment, then install dependencies:
pip install -e ".[dev,research]"
pip install pymupdf python-pptx pillow
python -m playwright install chromium
```

### 2. Run the Upgrade Pipeline on a Paper
Place your paper (`.pdf` or `.docx`) and any optional photos/videos inside a local project folder (e.g., `materials/my_project/`), then run:

```bash
# Step 1: Preprocess paper, composite PDF figures, images, videos, and template metadata
python runner/prepare_workspace.py --stage init \
  --materials-dir materials/my_project \
  --template path/to/your_template.pptx \
  --profile taste_profiles/user_v3/user_taste_profile.json \
  --workspace .memslides/my_project

# Step 2 (Stage 1): Run your LLM coding agent in .memslides/my_project
# using runner/stage1_conference_prompt.md to produce outputs/manuscript.md

# Step 3 (Stage 1.5): Build aspect-ratio-aware layout plan
python runner/prepare_workspace.py --stage plan \
  --workspace .memslides/my_project

# Step 4 (Stage 2): Run your LLM coding agent module-by-module
# using runner/stage2_template_conference_prompt.md + skills/slide-layout-design/SKILL.md
# and verify each module with:
python runner/audit_slides.py .memslides/my_project/outputs \
  --slides 1-6 --preferred-font "Aptos" \
  --out-dir .memslides/my_project/outputs/_audit/module_1

# Step 5: Export directly onto the official .pptx template master layouts
python runner/export_on_template.py \
  .memslides/my_project/outputs \
  path/to/your_template.pptx \
  outputs/my_presentation.pptx \
  --preferred-font "Aptos"
```

> **Optional Taste Profile:** Omit `--profile` to run with pure neutral defaults, pass `taste_profiles/user_v3/user_taste_profile.json` to reuse the bundled low-density academic style, or build your own profile from favorite decks with `python runner/induct_taste.py`.

### 3. Run Regression Tests
```bash
pytest -q
```

---

## Repository Structure

```text
runner/
  prepare_workspace.py                  # PDF composite figure extraction, workspace init & plan
  preprocess_images.py                  # Margin & corner sub-label (a)/(b) cropping
  preprocess_videos.py                  # ffmpeg black-bar cropping & poster generation
  audit_slides.py                       # 15+ automated layout, overlap, table & font checks
  export_on_template.py                 # Native .pptx template mounting, CloudFonts sync & video export
  extract_dom.js                        # Chromium DOM geometry & legend/table style extractor
  induct_taste.py                       # Optional taste-profile induction from reference decks
  stage1_conference_prompt.md           # Stage 1 narrative, Results coverage & Speaker Notes prompt
  stage2_template_conference_prompt.md  # Stage 2 module-by-module design & Visual Critic prompt
skills/
  slide-layout-design/SKILL.md          # General-purpose academic slide composition & visual audit skill
taste_profiles/
  user_v3/                              # Bundled low-density academic taste profile (no source PPTX required)
materials/                              # Public example papers (local projects ignored via .gitignore)
outputs/                                # Selected showcase .pptx outputs (other local outputs ignored)
assets/examples/                        # PowerPoint-rendered preview images for README showcase
tests/test_upgrade_workflow.py          # Regression test suite for audit, export & preprocessing
src/memslides/                          # Upstream MemSlides core framework
UPGRADE_NOTES.md                        # Detailed engineering changelog
```

---

## Citation

This project builds on **MemSlides**. If you use this repository or upstream MemSlides in your work, please cite the original MemSlides paper:

```bibtex
@misc{jin2026memslides,
  title={MemSlides: A Hierarchical Memory Driven Agent Framework for Personalized Slide Generation with Multi-turn Local Revision},
  author={Ye Jin and Yangyang Xu and Jun Zhu and Yibo Yang},
  year={2026},
  eprint={2606.17162},
  archivePrefix={arXiv},
  primaryClass={cs.CL},
  doi={10.48550/arXiv.2606.17162},
  url={https://arxiv.org/abs/2606.17162},
}
```

## License

Released under the [Apache License 2.0](LICENSE), preserving upstream copyright and [third-party notices](THIRD_PARTY_NOTICES.md).
