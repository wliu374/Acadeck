<div align="center">

# Acadeck

**Turn research papers into 100% natively editable, template-mounted `.pptx` slides — paired with verbatim speaker notes and automated visual auditing.**

[English](README.md) | [简体中文](README_zh.md)

[![License: Apache-2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)

</div>

---

## Overview

Most AI slide generators export flat, uneditable screenshots, ignore institutional PowerPoint master templates, fragment scientific figures, and clutter slides with decorative boxes.

**Acadeck** is a slide-generation workflow extended from [MemSlides](https://github.com/huohua325/Memslides) ([arXiv:2606.17162](https://arxiv.org/abs/2606.17162), Apache-2.0). It mounts every slide directly onto your real `.pptx` master template, syncs local Office CloudFonts so PowerPoint wrapping matches Chrome, cleans paper figures and field videos, writes verbatim first-person Speaker Notes, and gates every module through 15+ deterministic visual checks before export.

> **Current scope:** Acadeck currently focuses on converting structured papers (`.pdf` / `.docx`, plus optional photos/videos) into editable `.pptx` decks. Support for broader inputs (research notes, outlines, repositories) and a lighter interface is planned next. A quick 5–10 minute human review of scientific claims before presenting is still recommended.

---

## Workflow Architecture

<p align="center">
  <img src="assets/workflow_en.png" alt="Acadeck 5-step workflow architecture: deterministic Python preprocessing, layout planning, visual audit, and CloudFonts export orchestrated by any AI Coding Agent" width="100%" />
</p>

> **Why keep deterministic scripts alongside your Coding Agent?** You do **not** have to run these 5 steps manually—you can hand the entire pipeline to any Coding Agent (Claude Code, Codex CLI, Cursor, Antigravity, Gemini CLI, etc.) in a single prompt. The scripts and skills (`runner/*.py` + `runner/stage*.md` + `skills/slide-layout-design/SKILL.md`) act as guardrails that prevent broken PDF axes, Chrome-vs-PowerPoint font drift, missing Results figures, and uneditable layouts.

---

## What's Upgraded vs. Upstream MemSlides

| Area | Upstream MemSlides | Acadeck (This Repository) |
| --- | --- | --- |
| **Template Mounting & PowerPoint Fidelity** | Generic HTML-to-PPTX export; Chrome vs. PowerPoint font metrics can diverge and cause wrapping/overflow. | Direct master-layout mounting with local Office CloudFonts injection (`Aptos`, etc.), unified sibling `<li>` frames, strict OOXML three-line table borders (`lnL/lnR/lnT/lnB`), and native playable `<video>` embedding. |
| **Scientific PDF Figure & Video Preprocessing** | Basic asset extraction that can break vector axes/legends or leave margins, watermarks, and black video bars. | 220-DPI composite PDF figure rendering, vertical watermark stripping, automatic margin & `(a)/(b)` cropping, and `ffmpeg` video black-bar cropping with poster frames. |
| **Layout Skill & LLM-Synthesized Visuals** | General slide generation prompts. | Dedicated `skills/slide-layout-design/SKILL.md`: equal-width 50/50 soft-tint contrast panels, aspect-ratio routing, clean LLM-generated SVG schematics & redrawn legends, and projection-legible three-line tables (`22–25px`). |
| **Narrative Logic & Results Completeness** | Standard manuscript drafting. | Causal storytelling, enforced coverage of every Results subsection, figure panel, and table, plus verbatim first-person read-aloud Speaker Notes on every slide. |
| **Per-Module Visual Audit Gate** | Basic layout checks. | `runner/audit_slides.py` enforces 15+ deterministic checks module by module before export. |
| **Optional Taste Profile** | Built interactively from scratch. | Ships with a distilled low-density taste profile (`taste_profiles/user_v3/`, median ~16 words/slide) plus `runner/induct_taste.py`, or omit `--profile` for neutral mode. |

For detailed engineering notes, see [UPGRADE_NOTES.md](UPGRADE_NOTES.md).

---

## Example Outputs

All slides below were **generated with Claude Opus 5.5** using this workflow (the pipeline itself is model-agnostic), exported directly onto a real institutional `.pptx` master template, and rendered by **Microsoft PowerPoint** with zero manual touch-ups. When a source paper lacks a conceptual figure or has microscopic legends, **the model automatically generates clean PPT-safe vector SVG schematics, workflow diagrams, and redrawn high-legibility legends**. *(Full `.pptx` files are kept out of git history to keep `git clone` fast.)*

### Example 1 — Precision Agriculture / UAV Remote Sensing
*Paper: Forage biomass estimation using UAV-based remote sensing and machine learning (26-slide editable `.pptx` + verbatim Speaker Notes)*

<table>
  <tr>
    <td width="50%">
      <img src="assets/examples/biquan_03_background_panels.png" alt="Slide 3: Equal-width contrast panels and LLM-generated pasture sampling schematic" />
      <br /><sub><strong>Background &amp; LLM-Generated Schematic:</strong> equal-width 50/50 rounded panels + <em>LLM-generated vector SVG illustration</em> contrasting random vs. transect pasture sampling (explicitly labeled as conceptual).</sub>
    </td>
    <td width="50%">
      <img src="assets/examples/biquan_19_anova_table.png" alt="Slide 19: Wide projection-legible three-line ANOVA table" />
      <br /><sub><strong>Projection-Grade Three-Line Table:</strong> wide <code>22–25px</code> native PowerPoint ANOVA table with strict OOXML three-line borders, highlighted significant row, and attached footnote.</sub>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <img src="assets/examples/biquan_21_maps_legend.png" alt="Slide 21: Vertically aligned RGB, NDVI, and forage biomass maps with LLM-redrawn legends" />
      <br /><sub><strong>Multi-Layer Maps + LLM-Redrawn Legends:</strong> aligned RGB, NDVI, and biomass maps paired with <em>LLM-redrawn vector colorbars, scale bar, and North arrow</em> replacing tiny paper legends.</sub>
    </td>
    <td width="50%">
      <img src="assets/examples/biquan_22_sampling_table.png" alt="Slide 22: Enlarged NDVI map paired with full percentile three-line table" />
      <br /><sub><strong>Integrated Map + Quantitative Table:</strong> full-width NDVI map paired with a complete three-line percentile table and clean takeaways.</sub>
    </td>
  </tr>
</table>

### Example 2 — Cancer Biology / Spatial Multi-Omics
*Paper: Spatial Mapping of the Precancer-to-Cancer Transition in Breast and Prostate (22-slide editable `.pptx` + verbatim Speaker Notes)*

<table>
  <tr>
    <td width="50%">
      <img src="assets/examples/xinhao_07_workflow_diagram.png" alt="Slide 7: LLM-generated dual-arm volumetric lightsheet and serial-section workflow" />
      <br /><sub><strong>LLM-Generated Workflow Diagram:</strong> dual-arm experimental pipeline (FLSM vs. 3D serial-section reconstruction) synthesized directly from manuscript methods into native editable shapes and contrast rationale panels.</sub>
    </td>
    <td width="50%">
      <img src="assets/examples/xinhao_10_3d_lightsheet.png" alt="Slide 10: 3D lightsheet fluorescence volumes" />
      <br /><sub><strong>Figure-Led Results:</strong> crisp 220-DPI composite PDF extraction preserving fine 3D coordinate axes and annotations.</sub>
    </td>
  </tr>
  <tr>
    <td width="50%">
      <img src="assets/examples/xinhao_12_serial_sections.png" alt="Slide 12: 3D breast serial sections paired with compact platform summary table" />
      <br /><sub><strong>Table + Panoramic 3D Figure:</strong> aspect-ratio-routed layout pairing concise findings and a three-line platform summary table above a panoramic 3D histology reconstruction.</sub>
    </td>
    <td width="50%">
      <img src="assets/examples/xinhao_17_protein_validation.png" alt="Slide 17: Three-line protein validation table paired with CODEX and IF microscopy" />
      <br /><sub><strong>Side-by-Side Table + Microscopy:</strong> highlighted three-line statistical table paired cleanly with CODEX/IF fluorescence panels.</sub>
    </td>
  </tr>
</table>

---

## Quick Start

### 1. Environment Setup
Recommended: **Python 3.11+**, **Playwright Chromium**, **PyMuPDF**, **python-pptx**, **Pillow**, and **ffmpeg** *(optional, for video black-bar cropping)*. See [docs/INSTALL.md](docs/INSTALL.md) for OS-specific instructions.

```bash
git clone https://github.com/wliu374/acadeck.git
cd acadeck

python -m venv .venv
# Activate your virtual environment, then install dependencies:
pip install -e ".[dev,research]"
pip install pymupdf python-pptx pillow
python -m playwright install chromium
```

### 2. Run the Pipeline on Your Paper
Place your paper (`.pdf` or `.docx`) and any optional photos/videos inside a local project folder (e.g., `materials/my_paper/`).

#### Option A — One-Prompt End-to-End via Any AI Coding Agent *(Recommended)*
Open this repository in your Coding Agent (**Claude Code**, **Codex CLI**, **Cursor**, **Antigravity**, **Gemini CLI**, etc.) and send one prompt:

```text
Run the full Acadeck workflow on materials/my_paper/ using path/to/your_template.pptx
(optional: --profile taste_profiles/user_v3/user_taste_profile.json) and export to
outputs/my_presentation.pptx:
1. Run `python runner/prepare_workspace.py --stage init ...`
2. Follow `runner/stage1_conference_prompt.md` to write `outputs/manuscript.md`
3. Run `python runner/prepare_workspace.py --stage plan ...`
4. Follow `runner/stage2_template_conference_prompt.md` and `skills/slide-layout-design/SKILL.md`
   to author slides module-by-module, running `runner/audit_slides.py` after each module until clean
5. Export via `python runner/export_on_template.py ... --preferred-font "Aptos"`
```

<details>
<summary><strong>Option B — Manual Step-by-Step Commands</strong></summary>

```bash
# Step 1 (Local Python): Preprocess paper, PDF figures, images, videos & template metadata
python runner/prepare_workspace.py --stage init \
  --materials-dir materials/my_paper \
  --template path/to/your_template.pptx \
  --profile taste_profiles/user_v3/user_taste_profile.json \
  --workspace .memslides/my_paper

# Step 2 (Coding Agent): Follow runner/stage1_conference_prompt.md -> outputs/manuscript.md

# Step 3 (Local Python): Build aspect-ratio-aware layout plan
python runner/prepare_workspace.py --stage plan \
  --workspace .memslides/my_paper

# Step 4 (Coding Agent + Local Audit): Follow runner/stage2_template_conference_prompt.md
# + skills/slide-layout-design/SKILL.md module-by-module, verifying each module:
python runner/audit_slides.py .memslides/my_paper/outputs \
  --slides 1-6 --preferred-font "Aptos" \
  --out-dir .memslides/my_paper/outputs/_audit/module_1

# Step 5 (Local Python + Chrome): Export directly onto your official .pptx template
python runner/export_on_template.py \
  .memslides/my_paper/outputs \
  path/to/your_template.pptx \
  outputs/my_presentation.pptx \
  --preferred-font "Aptos"
```

</details>

> **Optional Taste Profile:** Omit `--profile` for pure neutral defaults, pass `taste_profiles/user_v3/user_taste_profile.json` to reuse the bundled low-density style, or build your own from favorite `.pptx` decks via `python runner/induct_taste.py` (see [reference_decks/README.md](reference_decks/README.md)).

### 3. Run Regression Tests
```bash
pytest -q
```

---

## Repository Structure

```text
runner/
  prepare_workspace.py                  # PDF composite figure extraction, workspace init & layout plan
  preprocess_images.py                  # Margin & corner sub-label (a)/(b) cropping
  preprocess_videos.py                  # ffmpeg black-bar cropping & poster generation
  audit_slides.py                       # 15+ automated layout, overlap, table & font checks
  export_on_template.py                 # Native .pptx template mounting, CloudFonts sync & video export
  extract_dom.js                        # Chromium DOM geometry & legend/table style extractor
  induct_taste.py                       # Optional taste-profile induction from reference decks
  stage1_conference_prompt.md           # Stage 1 narrative, Results coverage & Speaker Notes prompt
  stage2_template_conference_prompt.md  # Stage 2 module-by-module design & Visual Critic prompt
skills/
  slide-layout-design/SKILL.md          # General-purpose slide composition & visual audit skill
taste_profiles/
  user_v3/                              # Bundled low-density taste profile (ready to use)
reference_decks/                        # Drop your own liked/disliked .pptx decks to induct custom taste
assets/examples/                        # PowerPoint-rendered preview images for showcase
docs/INSTALL.md                         # Setup guide
tests/test_upgrade_workflow.py          # Regression test suite for audit, export & preprocessing
src/memslides/                          # Upstream MemSlides core framework
UPGRADE_NOTES.md                        # Detailed engineering notes
```

---

## Citation & License

Acadeck builds on [MemSlides](https://github.com/huohua325/Memslides) and is released under the [Apache License 2.0](LICENSE) (preserving upstream copyright and [third-party notices](THIRD_PARTY_NOTICES.md)). If you use this repository in your work, please cite the MemSlides paper:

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
