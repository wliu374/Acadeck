# Installation Guide

[English](../README.md) | [简体中文](../README_zh.md)

## Requirements for Acadeck (Paper → Slides Pipeline)

- **Python 3.11+**
- **Playwright Chromium** (used for DOM geometry extraction and visual auditing)
- **PyMuPDF (`pymupdf`)**, **python-pptx**, and **Pillow**
- **ffmpeg / ffprobe** *(optional — only needed if your project includes `.mp4/.mov/.webm` field videos for black-bar cropping and poster extraction)*

## Quick Setup (Windows / macOS / Linux)

```bash
git clone https://github.com/wliu374/acadeck.git
cd acadeck

python -m venv .venv
# Windows (PowerShell): .\.venv\Scripts\Activate.ps1
# macOS / Linux:        source .venv/bin/activate

pip install -e ".[dev,research]"
pip install pymupdf python-pptx pillow
python -m playwright install chromium
```

### Verify Your Installation

```bash
pytest -q
```

### Optional: Install `ffmpeg` (for Video Preprocessing)

- **Windows**: `winget install Gyan.FFmpeg`
- **macOS**: `brew install ffmpeg`
- **Ubuntu / Debian**: `sudo apt-get update && sudo apt-get install -y ffmpeg`

---

## Optional: Upstream MemSlides Experiment Mode

Acadeck preserves the upstream [MemSlides](https://github.com/huohua325/Memslides) core package under `src/memslides/`. If you also want to run upstream MemSlides benchmark experiments (`python -m memslides.experiment`), install the additional upstream runtime tools:

- **Node.js 20+** (`npm ci`)
- **LibreOffice** and **Poppler** (`pdftoppm`) on `PATH`
- Configure API credentials via `.env` (see `.env.example`) or `MEMSLIDES_CONFIG_FILE`.

```bash
python -m memslides.experiment --help
```
