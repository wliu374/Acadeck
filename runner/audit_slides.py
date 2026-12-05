"""Per-Module / Per-Slide Layout & Visual Audit Gate for Acadeck.

Renders selected HTML slides via headless Chrome, extracts exact DOM geometry,
evaluates quantitative layout & typography rules, and stitches a labeled visual
audit sheet (`module_audit_sheet.png`) for visual critic inspection BEFORE
advancing to the next module or exporting `.pptx`.

Checks enforced:
  - footer_safe_zone          : foreground crosses template footer safe zone
  - text_overlap_collision    : two text boxes overlap materially
  - excessive_whitespace      : body-zone foreground fill too sparse OR large dead half-canvas void
  - table_missing_top_rule    : academic table lacks visible top horizontal rule
  - table_missing_header_rule : academic table lacks header bottom rule
  - table_missing_bottom_rule : academic table lacks bottom horizontal rule
  - table_footnote_detached   : small table footnote floats >24px below table
  - min_font_size             : body text below projection readability floor
  - font_preference_mismatch  : text does not use user preferred font (e.g., Aptos)
  - speaker_notes_missing     : missing verbatim speaker notes
  - speaker_notes_meta_style  : speaker notes look like meta-instructions instead of spoken script

Usage:
  python runner/audit_slides.py <html_dir> --slides 2-5 --preferred-font Aptos --out-dir <audit_dir>
"""
from __future__ import annotations

import argparse
import glob
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

RUNNER_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(RUNNER_DIR))

from export_on_template import CHROME, color, dump_dom, num, office_cloud_font_css  # noqa: E402

META_NOTE_RE = re.compile(
    r"^\s*(explain|walk through|highlight|present|emphasize|show the audience|discuss|mention|point out|summarize)\b",
    re.IGNORECASE,
)


def parse_slide_selection(spec: str | None) -> set[int] | None:
    if not spec:
        return None
    selected: set[int] = set()
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a, b = part.split("-", 1)
            selected.update(range(int(a.strip()), int(b.strip()) + 1))
        else:
            selected.add(int(part))
    return selected


def slide_index_from_name(path: Path) -> int:
    m = re.search(r"(\d+)", path.stem)
    return int(m.group(1)) if m else 0


def render_slide_png(html_path: Path, png_path: Path) -> bool:
    raw = html_path.read_text(encoding="utf-8")
    font_css = office_cloud_font_css()
    if font_css and "__memslides_cloud_fonts" not in raw:
        style_tag = f'<style id="__memslides_cloud_fonts">\n{font_css}\n</style>'
        patched = raw.replace("</head>", style_tag + "\n</head>", 1) if "</head>" in raw else (style_tag + "\n" + raw)
        target = html_path.with_name(f".__render_{html_path.name}")
        target.write_text(patched, encoding="utf-8")
    else:
        target = html_path
    try:
        res = subprocess.run(
            [
                CHROME,
                "--headless=new",
                "--disable-gpu",
                "--hide-scrollbars",
                "--no-sandbox",
                "--allow-file-access-from-files",
                "--window-size=1280,720",
                "--virtual-time-budget=3000",
                f"--screenshot={png_path}",
                target.resolve().as_uri(),
            ],
            capture_output=True,
            timeout=60,
        )
    finally:
        if target != html_path and target.exists():
            target.unlink(missing_ok=True)
    return res.returncode == 0 and png_path.exists()


def _has_visible_border(style: dict[str, Any] | None, side: str) -> bool:
    if not style:
        return False
    w = num(style.get(f"border{side}Width"))
    st = str(style.get(f"border{side}Style") or "").lower()
    c = color(style.get(f"border{side}Color"))
    return w > 0.25 and st not in ("none", "hidden", "") and c is not None


def _compute_body_coverage(nodes: list[dict[str, Any]], body_rect: tuple[int, int, int, int]) -> dict[str, Any]:
    """Rasterize foreground bounding boxes on a coarse 1/4-scale grid for exact union coverage & dead-void checks."""
    bx0, by0, bx1, by1 = body_rect
    scale = 4
    gw = max(1, (bx1 - bx0) // scale)
    gh = max(1, (by1 - by0) // scale)
    grid = [[False] * gw for _ in range(gh)]

    fg_boxes: list[tuple[float, float, float, float]] = []
    for n in nodes:
        kind = n.get("kind")
        b = n.get("box") or {}
        x, y, w, h = b.get("x", 0.0), b.get("y", 0.0), b.get("w", 0.0), b.get("h", 0.0)
        if w < 6 or h < 6 or (w >= 1220 and h >= 660):
            continue
        is_fg = False
        if kind in ("table", "svg", "video"):
            is_fg = True
        elif n.get("tag") == "img":
            is_fg = True
        elif n.get("runs"):
            txt = "".join(r.get("t", "") for r in n["runs"]).strip()
            if txt:
                is_fg = True
        if not is_fg:
            continue
        # Clip to body zone
        cx0 = max(bx0, x)
        cy0 = max(by0, y)
        cx1 = min(bx1, x + w)
        cy1 = min(by1, y + h)
        if cx1 <= cx0 or cy1 <= cy0:
            continue
        fg_boxes.append((cx0, cy0, cx1, cy1))
        ix0 = max(0, int((cx0 - bx0) // scale))
        iy0 = max(0, int((cy0 - by0) // scale))
        ix1 = min(gw, int((cx1 - bx0 + scale - 1) // scale))
        iy1 = min(gh, int((cy1 - by0 + scale - 1) // scale))
        for yy in range(iy0, iy1):
            row = grid[yy]
            for xx in range(ix0, ix1):
                row[xx] = True

    total_cells = gw * gh
    filled_cells = sum(sum(1 for v in row if v) for row in grid)
    coverage = round(filled_cells / float(total_cells), 3) if total_cells else 0.0

    mx, my = gw // 2, gh // 2
    def frac(x0: int, y0: int, x1: int, y1: int) -> float:
        denom = max(1, (x1 - x0) * (y1 - y0))
        cnt = sum(1 for yy in range(y0, y1) for xx in range(x0, x1) if grid[yy][xx])
        return round(cnt / float(denom), 3)

    q = {
        "top_left": frac(0, 0, mx, my),
        "top_right": frac(mx, 0, gw, my),
        "bottom_left": frac(0, my, mx, gh),
        "bottom_right": frac(mx, my, gw, gh),
    }
    left_half = round((q["top_left"] + q["bottom_left"]) / 2.0, 3)
    right_half = round((q["top_right"] + q["bottom_right"]) / 2.0, 3)
    top_half = round((q["top_left"] + q["top_right"]) / 2.0, 3)
    bottom_half = round((q["bottom_left"] + q["bottom_right"]) / 2.0, 3)

    # Bounding-box span inside body zone
    if fg_boxes:
        span_x0 = min(b[0] for b in fg_boxes)
        span_y0 = min(b[1] for b in fg_boxes)
        span_x1 = max(b[2] for b in fg_boxes)
        span_y1 = max(b[3] for b in fg_boxes)
        span_ratio = round(((span_x1 - span_x0) * (span_y1 - span_y0)) / float((bx1 - bx0) * (by1 - by0)), 3)
    else:
        span_ratio = 0.0

    return {
        "union_coverage": coverage,
        "bbox_span_ratio": span_ratio,
        "quadrants": q,
        "halves": {"left": left_half, "right": right_half, "top": top_half, "bottom": bottom_half},
    }


def audit_single_slide(
    slide_path: Path,
    data: dict[str, Any],
    *,
    preferred_font: str | None = None,
    min_coverage: float = 0.24,
    min_body_px: float = 20.0,
) -> dict[str, Any]:
    issues: list[dict[str, Any]] = []
    layout = data.get("pptxLayout") or "Title and Content"
    is_special = layout in ("Title Slide", "Closing and Contact Info", "Section Slide")
    safe_bottom = 635.0 if is_special else 654.0
    nodes = data.get("nodes") or []

    text_boxes: list[tuple[str, dict[str, Any], float]] = []
    tables: list[dict[str, Any]] = []
    media_boxes: list[dict[str, Any]] = []
    container_boxes: list[dict[str, Any]] = []
    fonts_seen: set[str] = set()
    html_dir = slide_path.parent

    for n in nodes:
        if n.get("kind") == "node" and n.get("box"):
            cb, cs = n["box"], n.get("s") or {}
            if 60 <= cb.get("w", 0) < 1240 and 30 <= cb.get("h", 0) < 680:
                if color(cs.get("backgroundColor")) is not None:
                    container_boxes.append(cb)
        if n.get("kind") == "video":
            b = n.get("box") or {}
            media_boxes.append(b)
            if b.get("y", 0) + b.get("h", 0) > safe_bottom:
                issues.append({
                    "severity": "error",
                    "code": "footer_safe_zone",
                    "message": f"Video bottom ({b['y']+b['h']:.0f}px) crosses safe zone ({safe_bottom:.0f}px).",
                })
            vsrc = n.get("src") or ""
            if not vsrc or not (html_dir / vsrc).resolve().is_file():
                issues.append({
                    "severity": "error",
                    "code": "video_asset_missing",
                    "message": f"Video src missing or unreadable: '{vsrc}'",
                })
            psrc = n.get("poster") or ""
            if psrc and not (html_dir / psrc).resolve().is_file():
                issues.append({
                    "severity": "warning",
                    "code": "video_poster_missing",
                    "message": f"Video poster image missing: '{psrc}'",
                })
            continue
        if n.get("tag") == "img":
            b = n.get("box") or {}
            if b.get("w", 0) >= 24 and b.get("h", 0) >= 24:
                media_boxes.append(b)
            continue
        if n.get("kind") == "table":
            tables.append(n)
            b = n.get("box") or {}
            if b.get("y", 0) + b.get("h", 0) > safe_bottom:
                issues.append({
                    "severity": "error",
                    "code": "footer_safe_zone",
                    "message": f"Table bottom ({b['y']+b['h']:.0f}px) crosses safe zone ({safe_bottom:.0f}px).",
                })
            # Check three-line academic table borders
            tstyle = n.get("tableStyle") or {}
            cols = n.get("cols") or []
            rows = n.get("rows") or []
            has_top = _has_visible_border(tstyle, "Top") or (
                bool(cols) and all(_has_visible_border(c.get("s"), "Top") for c in cols)
            )
            has_head_bot = bool(cols) and all(_has_visible_border(c.get("s"), "Bottom") for c in cols)
            last_cells = rows[-1].get("cells", []) if rows else []
            has_bot = _has_visible_border(tstyle, "Bottom") or (
                bool(last_cells) and all(_has_visible_border(c.get("s"), "Bottom") for c in last_cells)
            )
            if not has_top:
                issues.append({
                    "severity": "error",
                    "code": "table_missing_top_rule",
                    "message": "Academic three-line table is missing a visible top horizontal border rule.",
                })
            if not has_head_bot:
                issues.append({
                    "severity": "error",
                    "code": "table_missing_header_rule",
                    "message": "Academic three-line table is missing a visible header bottom border rule.",
                })
            if not has_bot:
                issues.append({
                    "severity": "error",
                    "code": "table_missing_bottom_rule",
                    "message": "Academic three-line table is missing a visible bottom horizontal border rule.",
                })
            for c in cols:
                ff = (c.get("s") or {}).get("fontFamily", "")
                if ff:
                    fonts_seen.add(ff)
            # Wide spacious tables (<= 5 data rows, width >= 760px) should use >= 20.5px for conference legibility
            if b.get("w", 0) >= 760 and 0 < len(rows) <= 5:
                cell_sizes = [
                    num((cell.get("s") or {}).get("fontSize"))
                    for r in rows
                    for cell in (r.get("cells") or [])
                    if num((cell.get("s") or {}).get("fontSize")) > 0
                ]
                if cell_sizes and min(cell_sizes) < 20.5:
                    issues.append({
                        "severity": "warning",
                        "code": "table_font_small",
                        "message": f"Spacious wide table ({b.get('w', 0):.0f}px, {len(rows)} rows) uses small cell font ({min(cell_sizes):.1f}px < 20.5px). Increase to 22-25px for conference projection.",
                    })
            continue

        if n.get("kind") != "node" or not n.get("runs"):
            continue
        b = n.get("box") or {}
        if b.get("w", 0) < 8 or b.get("h", 0) < 8:
            continue
        txt = "".join(r.get("t", "") for r in n["runs"]).strip()
        if not txt:
            continue
        fs = num((n.get("s") or {}).get("fontSize")) or 18.0
        ff = (n.get("s") or {}).get("fontFamily", "")
        if ff:
            fonts_seen.add(ff)
        text_boxes.append((txt, b, fs))

        if b["y"] + b["h"] > safe_bottom:
            issues.append({
                "severity": "error",
                "code": "footer_safe_zone",
                "message": f"Text bottom ({b['y']+b['h']:.0f}px) crosses safe zone ({safe_bottom:.0f}px): '{txt[:40]}'",
            })
        if not is_special and b["x"] + b["w"] > 1206.0:
            issues.append({
                "severity": "warning",
                "code": "right_safe_zone",
                "message": f"Text right edge ({b['x']+b['w']:.0f}px > 1206px) crowds the right margin: '{txt[:40]}'. Keep symmetric margins (<= 1200px).",
            })

        # Flag undersized body text (allow 13-16px captions/footnotes below tables or figures)
        is_caption_or_note = fs <= 16.5 and (b["y"] >= 500 or txt.startswith(("*", "†", "Note:", "Source:")))
        if not is_caption_or_note and fs < min_body_px:
            issues.append({
                "severity": "warning",
                "code": "min_font_size",
                "message": f"Body text font size {fs:.1f}px < {min_body_px:.0f}px floor: '{txt[:40]}'",
            })

    # Text overlap collision check
    for i in range(len(text_boxes)):
        t1, a, _ = text_boxes[i]
        for j in range(i + 1, len(text_boxes)):
            t2, b, _ = text_boxes[j]
            ix1, iy1 = max(a["x"], b["x"]), max(a["y"], b["y"])
            ix2, iy2 = min(a["x"] + a["w"], b["x"] + b["w"]), min(a["y"] + a["h"], b["y"] + b["h"])
            iw, ih = ix2 - ix1, iy2 - iy1
            if iw >= 12 and ih >= 4:
                min_area = min(a["w"] * a["h"], b["w"] * b["h"])
                if min_area > 0 and (iw * ih) / min_area >= 0.15:
                    issues.append({
                        "severity": "error",
                        "code": "text_overlap_collision",
                        "message": f"Text overlap ({iw:.0f}x{ih:.0f}px): '{t1[:28]}' vs '{t2[:28]}'",
                    })

    # Text vs. media overlap, horizontal gutter & vertical clearance check
    # (prevents PowerPoint text occlusion by adjacent or stacked images)
    for txt, tb, fs in text_boxes:
        for mb in media_boxes:
            ix1, iy1 = max(tb["x"], mb["x"]), max(tb["y"], mb["y"])
            ix2, iy2 = min(tb["x"] + tb["w"], mb["x"] + mb["w"]), min(tb["y"] + tb["h"], mb["y"] + mb["h"])
            iw, ih = ix2 - ix1, iy2 - iy1
            if iw >= 8 and ih >= 2:
                issues.append({
                    "severity": "error",
                    "code": "text_image_overlap",
                    "message": f"Text overlaps adjacent media ({iw:.0f}x{ih:.0f}px): '{txt[:36]}'",
                })
            elif iw >= 20:
                # Stacked vertically above or below a figure
                if tb["y"] + tb["h"] <= mb["y"] + 2:
                    vgap = mb["y"] - (tb["y"] + tb["h"])
                    if vgap < 8.0:
                        issues.append({
                            "severity": "error",
                            "code": "text_image_vgap_tight",
                            "message": f"Text above figure sits dangerously close ({vgap:.0f}px < 8px): '{txt[:36]}'. PowerPoint Aptos wrapping will collide with the figure; leave >= 18-24px vertical air.",
                        })
                    elif vgap < 16.0:
                        issues.append({
                            "severity": "warning",
                            "code": "text_image_vgap_tight",
                            "message": f"Text above figure has tight vertical gap ({vgap:.0f}px < 16px): '{txt[:36]}'. Leave >= 18-24px vertical air for PowerPoint safety.",
                        })
                elif mb["y"] + mb["h"] <= tb["y"] + 2 and fs > 16.5:
                    # Body takeaway text sitting below a figure (captions <= 16.5px are allowed tighter)
                    vgap = tb["y"] - (mb["y"] + mb["h"])
                    if vgap < 10.0:
                        issues.append({
                            "severity": "warning",
                            "code": "text_image_vgap_tight",
                            "message": f"Body text below figure has tight vertical gap ({vgap:.0f}px < 10px): '{txt[:36]}'. Leave >= 16-20px clear air.",
                        })
            elif ih >= 12:
                # Side-by-side horizontally: check horizontal clearance
                if tb["x"] + tb["w"] <= mb["x"] + 2:
                    hgap = mb["x"] - (tb["x"] + tb["w"])
                    if 0 <= hgap < 20.0:
                        issues.append({
                            "severity": "warning",
                            "code": "text_image_gutter_tight",
                            "message": f"Side-by-side text-to-image horizontal gutter too tight ({hgap:.0f}px < 20px): '{txt[:36]}'. Leave >= 28px clear air.",
                        })

    # Container internal safety margin check (prevents PowerPoint Aptos font-metric overflow out of rounded panels)
    # Also check direct-text tinted/bordered panels (where text is inside the panel element itself without an inner <p>)
    for n in nodes:
        if n.get("kind") != "node" or not n.get("runs") or not n.get("box"):
            continue
        nb, ns = n["box"], n.get("s") or {}
        if nb.get("w", 0) < 120 or nb.get("h", 0) < 36 or (nb.get("w", 0) >= 1220 and nb.get("h", 0) >= 660):
            continue
        bg = str(ns.get("backgroundColor") or "").strip().lower()
        has_bg = bool(bg and bg not in ("rgba(0, 0, 0, 0)", "transparent"))
        has_bdr = any(_has_visible_border(ns, side) for side in ("Top", "Right", "Bottom", "Left"))
        if not (has_bg or has_bdr):
            continue
        txt = "".join(r.get("t", "") for r in n["runs"]).strip()
        fs = num(ns.get("fontSize")) or 20.0
        pad_b = num(ns.get("paddingBottom"))
        # Multi-line text in a direct-text rounded panel needs >= 22px bottom padding for PowerPoint 1-line wrap safety
        if len(txt) >= 55 and nb["h"] >= fs * 2.2 and pad_b < 22.0:
            issues.append({
                "severity": "warning",
                "code": "container_text_tight",
                "message": f"Multi-line tinted panel has tight bottom padding ({pad_b:.0f}px < 22px): '{txt[:36]}'. Increase bottom padding/height to >= 24-28px so PowerPoint Aptos wrapping never overflows.",
            })

    for cb in container_boxes:
        inner_texts = [
            (txt, tb) for txt, tb, _ in text_boxes
            if cb["x"] <= tb["x"] + 2
            and cb["y"] <= tb["y"] + 2
            and tb["x"] + tb["w"] <= cb["x"] + cb["w"] + 2
            and tb["y"] + tb["h"] <= cb["y"] + cb["h"] + 2
            and not (abs(cb["x"] - tb["x"]) < 1 and abs(cb["w"] - tb["w"]) < 1)
        ]
        if inner_texts:
            max_bot = max(tb["y"] + tb["h"] for _, tb in inner_texts)
            bot_pad = (cb["y"] + cb["h"]) - max_bot
            if bot_pad < 18.0:
                sample_t = inner_texts[-1][0]
                issues.append({
                    "severity": "warning",
                    "code": "container_text_tight",
                    "message": f"Text inside tinted panel sits tight against bottom border ({bot_pad:.0f}px < 18px): '{sample_t[:36]}'. Increase bottom padding/height to >= 24-28px for PowerPoint safety.",
                })
        # Also verify no external unboxed text overlaps this tinted/bordered panel
        for txt, tb, _ in text_boxes:
            is_inside_or_same = (
                cb["x"] <= tb["x"] + 2
                and cb["y"] <= tb["y"] + 2
                and tb["x"] + tb["w"] <= cb["x"] + cb["w"] + 2
                and tb["y"] + tb["h"] <= cb["y"] + cb["h"] + 2
            )
            if is_inside_or_same:
                continue
            ix1, iy1 = max(cb["x"], tb["x"]), max(cb["y"], tb["y"])
            ix2, iy2 = min(cb["x"] + cb["w"], tb["x"] + tb["w"]), min(cb["y"] + cb["h"], tb["y"] + tb["h"])
            if (ix2 - ix1) >= 16 and (iy2 - iy1) >= 3:
                issues.append({
                    "severity": "error",
                    "code": "text_container_overlap",
                    "message": f"External text overlaps tinted/bordered panel ({ix2-ix1:.0f}x{iy2-iy1:.0f}px): '{txt[:38]}'",
                })

    # Detached table footnote check, table-text overlap check, & figure-table vertical breathing room check
    for tbl in tables:
        tb = tbl["box"]
        tbl_bottom = tb["y"] + tb["h"]
        is_compact_tbl = len(tbl.get("cols") or []) >= 4 and tb.get("w", 0) < 680
        for txt, b, fs in text_boxes:
            ix1, iy1 = max(tb["x"], b["x"]), max(tb["y"], b["y"])
            ix2, iy2 = min(tb["x"] + tb["w"], b["x"] + b["w"]), min(tbl_bottom, b["y"] + b["h"])
            iw, ih = ix2 - ix1, iy2 - iy1
            if iw >= 10 and ih >= 4:
                issues.append({
                    "severity": "error",
                    "code": "table_text_overlap",
                    "message": f"Table overlaps text ({iw:.0f}x{ih:.0f}px): '{txt[:38]}'",
                })
            elif iw >= 20 and b["y"] >= tbl_bottom - 2:
                # Account for PowerPoint cell wrapping pushing compact multi-column tables taller
                gap_below = b["y"] - tbl_bottom
                min_safe_gap = 14.0 if (is_compact_tbl and fs > 16.5) else 6.0
                if gap_below < min_safe_gap:
                    issues.append({
                        "severity": "warning",
                        "code": "table_text_overlap",
                        "message": f"Text sits too close below table ({gap_below:.0f}px < {min_safe_gap:.0f}px): '{txt[:38]}'. Leave extra vertical buffer for PowerPoint table row wrapping.",
                    })
        for mb in media_boxes:
            overlap_x = min(tb["x"] + tb["w"], mb["x"] + mb["w"]) - max(tb["x"], mb["x"])
            min_w = min(tb["w"], mb["w"])
            if min_w > 0 and overlap_x >= min_w * 0.35:
                # Stacked vertically (figure above table or table above figure)
                if mb["y"] < tb["y"]:
                    gap = tb["y"] - (mb["y"] + mb["h"])
                else:
                    gap = mb["y"] - tbl_bottom
                if gap < -4.0:
                    issues.append({
                        "severity": "error",
                        "code": "figure_table_overlap",
                        "message": f"Figure and table overlap vertically by {-gap:.0f}px.",
                    })
                elif gap < 18.0:
                    issues.append({
                        "severity": "warning",
                        "code": "figure_table_gap_tight",
                        "message": f"Figure and table are stacked tightly ({gap:.0f}px gap < 18px). Aim for the 20-32px sweet spot.",
                    })
                elif gap > 42.0:
                    issues.append({
                        "severity": "warning",
                        "code": "figure_table_gap_excessive",
                        "message": f"Excessive vertical void ({gap:.0f}px > 42px) between stacked figure and table. Enlarge the figure/table or tighten spacing into 20-32px.",
                    })
        for txt, b, fs in text_boxes:
            if b["y"] >= tbl_bottom and fs <= 16.5:
                gap = b["y"] - tbl_bottom
                if gap > 26.0:
                    issues.append({
                        "severity": "warning",
                        "code": "table_footnote_detached",
                        "message": f"Table note floats {gap:.0f}px below table bottom (>26px): '{txt[:42]}'. Attach tightly (<=12px) or style as larger standalone block.",
                    })

    # Preferred font check
    if preferred_font:
        pref_l = preferred_font.lower()
        mismatched = [f for f in fonts_seen if pref_l not in f.lower()]
        if mismatched:
            issues.append({
                "severity": "warning",
                "code": "font_preference_mismatch",
                "message": f"Preferred font '{preferred_font}' missing in computed fontFamily: {mismatched[:2]}",
            })

    # Speaker notes check
    notes = (data.get("speakerNotes") or "").strip()
    if not notes:
        issues.append({
            "severity": "error",
            "code": "speaker_notes_missing",
            "message": "Missing verbatim first-person transcript in <script id='memslides-speaker-notes'>.",
        })
    elif META_NOTE_RE.search(notes):
        issues.append({
            "severity": "warning",
            "code": "speaker_notes_meta_style",
            "message": f"Speaker Notes start like meta-instruction instead of spoken transcript: '{notes[:60]}'",
        })

    # Title-to-content top anchor check (content slides only): flag dead bands > 76px under <h1>
    if not is_special:
        h1_boxes = [
            n["box"] for n in nodes
            if n.get("kind") == "node" and str(n.get("tag") or "").lower() == "h1" and n.get("box")
            and n["box"].get("y", 999) < 110
        ]
        if h1_boxes:
            title_bottom = max(b["y"] + b["h"] for b in h1_boxes)
            cand_tops: list[float] = []
            for _, tb, _ in text_boxes:
                if tb["y"] > title_bottom - 2:
                    cand_tops.append(tb["y"])
            for tbl in tables:
                if tbl["box"]["y"] > title_bottom - 2:
                    cand_tops.append(tbl["box"]["y"])
            for mb in media_boxes:
                if mb["y"] > title_bottom - 2:
                    cand_tops.append(mb["y"])
            for cb in container_boxes:
                if cb["y"] > title_bottom - 2:
                    cand_tops.append(cb["y"])
            if cand_tops:
                top_gap = min(cand_tops) - title_bottom
                if top_gap > 76.0:
                    issues.append({
                        "severity": "warning",
                        "code": "title_content_gap_excessive",
                        "message": f"Excessive empty band ({top_gap:.0f}px > 76px) between slide title and first content element. Anchor body/table cleanly 30-56px below title (top: 116-146px) and use generous table row padding.",
                    })

    # Whitespace & dead-void check (content slides only)
    coverage_metrics = _compute_body_coverage(nodes, (88, 120, 1192, 646))
    if not is_special:
        cov = coverage_metrics["union_coverage"]
        span = coverage_metrics["bbox_span_ratio"]
        halves = coverage_metrics["halves"]
        if cov < min_coverage and span < 0.42:
            issues.append({
                "severity": "warning",
                "code": "excessive_whitespace",
                "message": (
                    f"Slide body looks too sparse (fill={cov*100:.1f}%, span={span*100:.1f}%, "
                    f"L={halves['left']*100:.0f}%/R={halves['right']*100:.0f}%, "
                    f"T={halves['top']*100:.0f}%/B={halves['bottom']*100:.0f}%). "
                    "Consider enlarging visuals, adding grounding figure/companion table, flipping orientation, or merging with adjacent thin slide."
                ),
            })
        elif (halves["right"] < 0.03 and halves["left"] > 0.12) or (halves["left"] < 0.03 and halves["right"] > 0.12):
            issues.append({
                "severity": "warning",
                "code": "dead_half_void",
                "message": (
                    f"One full horizontal half of the body canvas is nearly empty "
                    f"(L={halves['left']*100:.0f}%, R={halves['right']*100:.0f}%). Rebalance layout or widen content."
                ),
            })

    return {
        "slide_index": slide_index_from_name(slide_path),
        "html_file": slide_path.name,
        "pptx_layout": layout,
        "speaker_notes_words": len(notes.split()) if notes else 0,
        "coverage": coverage_metrics,
        "issue_count": len(issues),
        "error_count": sum(1 for i in issues if i["severity"] == "error"),
        "warning_count": sum(1 for i in issues if i["severity"] == "warning"),
        "issues": issues,
    }


def build_audit_sheet(items: list[tuple[dict[str, Any], Path]], sheet_path: Path) -> None:
    valid = [(rep, p) for rep, p in items if p.exists()]
    if not valid:
        return
    cols = 2 if len(valid) > 1 else 1
    rows = (len(valid) + cols - 1) // cols
    tw, th = 640, 360
    bar_h = 34
    pad = 14
    sheet = Image.new("RGB", (pad + cols * (tw + pad), pad + rows * (th + bar_h + pad)), (240, 242, 245))
    draw = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 16)
    except Exception:
        font = ImageFont.load_default()

    for idx, (rep, png_p) in enumerate(valid):
        r, c = divmod(idx, cols)
        x = pad + c * (tw + pad)
        y = pad + r * (th + bar_h + pad)
        n_err = rep["error_count"]
        n_warn = rep["warning_count"]
        bar_col = (180, 35, 35) if n_err else ((185, 120, 15) if n_warn else (35, 115, 65))
        draw.rectangle([x, y, x + tw, y + bar_h], fill=bar_col)
        codes = ", ".join(dict.fromkeys(i["code"] for i in rep["issues"]))[:52]
        status = "PASS" if (n_err == 0 and n_warn == 0) else f"E:{n_err} W:{n_warn} ({codes})"
        cov_pct = int(round(rep["coverage"]["union_coverage"] * 100))
        label = f"S{rep['slide_index']:02d} | fill {cov_pct}% | {status}"
        draw.text((x + 10, y + 7), label, fill=(255, 255, 255), font=font)
        im = Image.open(png_p).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        sheet.paste(im, (x, y + bar_h))
        draw.rectangle([x, y, x + tw, y + bar_h + th], outline=(195, 200, 208), width=2)

    sheet.save(sheet_path, optimize=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit HTML slides (per-module or full deck) and render visual inspection sheet.")
    parser.add_argument("html_dir", help="Directory containing slide_XX.html files.")
    parser.add_argument("--slides", help="Slide filter, e.g. '2-5' or '1,3,5'. Defaults to all slides.")
    parser.add_argument("--preferred-font", help="Optional preferred font family to enforce (e.g., Aptos).")
    parser.add_argument("--min-coverage", type=float, default=0.24, help="Minimum foreground union fill ratio on content slides.")
    parser.add_argument("--out-dir", help="Output directory for rendered PNGs, module_audit_sheet.png, and audit_report.json.")
    parser.add_argument("--strict", action="store_true", help="Exit with code 1 if any error is detected.")
    args = parser.parse_args()

    html_dir = Path(args.html_dir).resolve()
    wanted = parse_slide_selection(args.slides)
    files = sorted(Path(p) for p in glob.glob(str(html_dir / "slide_*.html")))
    if wanted is not None:
        files = [f for f in files if slide_index_from_name(f) in wanted]
    if not files:
        raise SystemExit(f"No matching slide_*.html files found in {html_dir}")

    out_dir = Path(args.out_dir).resolve() if args.out_dir else (html_dir / "_audit")
    out_dir.mkdir(parents=True, exist_ok=True)

    reports: list[dict[str, Any]] = []
    sheet_items: list[tuple[dict[str, Any], Path]] = []

    with tempfile.TemporaryDirectory() as td:
        tmp_dir = Path(td)
        for f in files:
            data = dump_dom(f, tmp_dir)
            rep = audit_single_slide(
                f,
                data,
                preferred_font=args.preferred_font,
                min_coverage=args.min_coverage,
            )
            png_p = out_dir / f"{f.stem}.png"
            render_slide_png(f, png_p)
            rep["rendered_png"] = str(png_p)
            reports.append(rep)
            sheet_items.append((rep, png_p))
            cov = rep["coverage"]["union_coverage"] * 100
            codes = ", ".join(i["code"] for i in rep["issues"]) or "PASS"
            print(f"  S{rep['slide_index']:02d} {f.name:<14} fill:{cov:4.1f}%  err:{rep['error_count']} warn:{rep['warning_count']}  [{codes}]")

    sheet_path = out_dir / "module_audit_sheet.png"
    build_audit_sheet(sheet_items, sheet_path)

    total_errors = sum(r["error_count"] for r in reports)
    total_warnings = sum(r["warning_count"] for r in reports)
    summary = {
        "html_dir": str(html_dir),
        "slides_audited": len(reports),
        "total_errors": total_errors,
        "total_warnings": total_warnings,
        "audit_sheet": str(sheet_path),
        "slides": reports,
    }
    report_path = out_dir / "audit_report.json"
    report_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Audit complete: {len(reports)} slides | errors={total_errors}, warnings={total_warnings} | sheet={sheet_path}")

    if args.strict and total_errors > 0:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
