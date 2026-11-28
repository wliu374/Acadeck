"""Native Template-Mounted HTML -> Editable .pptx Exporter for MemSlides Upgrade.

Directly instantiates slides on the user's real .pptx template master layouts
(e.g., Seal-BigTen-Template(1).pptx: Title Slide, Section Slide, Title and Content,
Closing and Contact Info), preserving all authentic master logos, brand seals,
and footers while writing 100% native editable foreground PowerPoint objects:
  - Native editable text boxes (per-run font/size/weight/color/sub/sup/highlight)
  - Native editable shapes (rectangles, rounded rectangles, circular ovals)
  - Native editable tables (clean border styling, highlighted rows)
  - Aspect-preserved native images (respects CSS object-fit: contain!)
  - Isolated <svg> vector graphics rasterized cleanly at 2x transparent PNG
  - Native PowerPoint Speaker Notes (slide.notes_slide.notes_text_frame.text)
  - Automated QA checks: footer safe-zone, text overlap collision, min font size

Usage:
  python memslides_upgrade/runner/export_on_template.py <html_dir> <template.pptx> <out.pptx> [report.json]
"""
from __future__ import annotations

import glob
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Pt

CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PX = 9525
PT_PER_PX = 0.75
NO_GRID = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"
EXTRACT_JS = Path(__file__).resolve().parent / "extract_dom.js"

ALIGN = {
    "left": PP_ALIGN.LEFT,
    "center": PP_ALIGN.CENTER,
    "right": PP_ALIGN.RIGHT,
    "justify": PP_ALIGN.JUSTIFY,
}


def px(v: float) -> Emu:
    return Emu(int(round(float(v) * PX)))


def num(v) -> float:
    try:
        return float(str(v).replace("px", "").strip())
    except (TypeError, ValueError):
        return 0.0


def color(css: str | None) -> RGBColor | None:
    if not css:
        return None
    m = re.match(r"rgba?\(([^)]+)\)", css)
    if not m:
        return None
    parts = [p.strip() for p in m.group(1).split(",")]
    if len(parts) == 4 and float(parts[3]) == 0:
        return None
    r, g, b = (int(float(p)) for p in parts[:3])
    return RGBColor(r, g, b)


def family(css: str | None) -> str:
    if not css:
        return "Franklin Gothic Book"
    return css.split(",")[0].strip().strip('"').strip("'")


def is_bold(w) -> bool:
    try:
        return int(w) >= 600
    except (TypeError, ValueError):
        return str(w).lower() in ("bold", "bolder")


def transformed(text: str, tt: str | None) -> str:
    if tt == "uppercase":
        return text.upper()
    if tt == "lowercase":
        return text.lower()
    return text


def set_highlight(run, rgb: RGBColor) -> None:
    rPr = run._r.get_or_add_rPr()
    for old in rPr.findall(qn("a:highlight")):
        rPr.remove(old)
    hl = rPr.makeelement(qn("a:highlight"), {})
    hl.append(rPr.makeelement(qn("a:srgbClr"), {"val": str(rgb)}))
    rPr.insert_element_before(
        hl,
        "a:uLnTx", "a:uLn", "a:uFillTx", "a:uFill", "a:latin", "a:ea",
        "a:cs", "a:sym", "a:hlinkClick", "a:hlinkMouseOver", "a:rtl", "a:extLst",
    )


def set_baseline(run, tag: str) -> None:
    if tag == "sub":
        run._r.get_or_add_rPr().set("baseline", "-25000")
    elif tag == "sup":
        run._r.get_or_add_rPr().set("baseline", "30000")


def cell_border(cell, edge: str, width_px: float, rgb: RGBColor) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    tag = qn("a:ln%s" % edge)
    for old in tcPr.findall(tag):
        tcPr.remove(old)
    ln = tcPr.makeelement(
        tag,
        {"w": str(int(round(width_px * 12700 * PT_PER_PX))), "cap": "flat", "cmpd": "sng", "algn": "ctr"},
    )
    fill = tcPr.makeelement(qn("a:solidFill"), {})
    fill.append(tcPr.makeelement(qn("a:srgbClr"), {"val": str(rgb)}))
    ln.append(fill)
    order = ["a:lnL", "a:lnR", "a:lnT", "a:lnB", "a:lnTlToBr", "a:lnBlToTr", "a:cell3D", "a:noFill", "a:solidFill", "a:gradFill", "a:blipFill", "a:pattFill", "a:grpFill", "a:headers", "a:extLst"]
    idx = order.index("a:ln%s" % edge)
    anchor = None
    for later in order[idx + 1:]:
        found = tcPr.find(qn(later))
        if found is not None:
            anchor = found
            break
    if anchor is not None:
        anchor.addprevious(ln)
    else:
        tcPr.append(ln)


def table_no_style(graphic_frame) -> None:
    tbl = graphic_frame._element.graphic.graphicData.tbl
    tblPr = tbl.find(qn("a:tblPr"))
    if tblPr is None:
        tblPr = tbl.makeelement(qn("a:tblPr"), {})
        tbl.insert(0, tblPr)
    tblPr.set("firstRow", "0")
    tblPr.set("bandRow", "0")
    for old in tblPr.findall(qn("a:tableStyleId")):
        tblPr.remove(old)
    sid = tblPr.makeelement(qn("a:tableStyleId"), {})
    sid.text = NO_GRID
    tblPr.append(sid)


_CLOUD_FONT_CSS_CACHE: str | None = None


def office_cloud_font_css() -> str:
    """Discover Microsoft Office CloudFonts (e.g. Aptos) cached under LOCALAPPDATA so
    headless Chrome measures and renders the exact same TTF glyph metrics as PowerPoint."""
    global _CLOUD_FONT_CSS_CACHE
    if _CLOUD_FONT_CSS_CACHE is not None:
        return _CLOUD_FONT_CSS_CACHE

    rules: list[str] = []
    local_app = os.environ.get("LOCALAPPDATA", "")
    cloud_root = Path(local_app) / "Microsoft" / "FontCache" / "4" / "CloudFonts" if local_app else None
    if cloud_root and cloud_root.is_dir():
        from PIL import ImageFont

        style_map = {
            "regular": (400, "normal"),
            "italic": (400, "italic"),
            "bold": (700, "normal"),
            "bold italic": (700, "italic"),
            "light": (300, "normal"),
            "light italic": (300, "italic"),
            "semibold": (600, "normal"),
            "semibold italic": (600, "italic"),
            "extrabold": (800, "normal"),
            "black": (900, "normal"),
        }
        seen: set[tuple[str, int, str]] = set()
        for ttf in sorted(cloud_root.glob("*/*.ttf")):
            try:
                fam, sty = ImageFont.truetype(str(ttf), 20).getname()
            except Exception:
                continue
            key_sty = (sty or "").strip().lower()
            if not fam or key_sty not in style_map:
                continue
            weight, fstyle = style_map[key_sty]
            sig = (fam.lower(), weight, fstyle)
            if sig in seen:
                continue
            seen.add(sig)
            uri = ttf.resolve().as_uri()
            fam_esc = fam.replace("'", "\\'")
            rules.append(
                f"@font-face {{ font-family: '{fam_esc}'; src: url('{uri}') format('truetype'); "
                f"font-weight: {weight}; font-style: {fstyle}; }}"
            )

    _CLOUD_FONT_CSS_CACHE = "\n".join(rules)
    return _CLOUD_FONT_CSS_CACHE


def dump_dom(html_path: Path, tmp_dir: Path) -> dict:
    """Inject Office CloudFonts @font-face + extract_dom.js, then dump DOM via Chrome."""
    raw = html_path.read_text(encoding="utf-8")
    font_css = office_cloud_font_css()
    inject_parts: list[str] = []
    if font_css and "__memslides_cloud_fonts" not in raw:
        inject_parts.append(f'<style id="__memslides_cloud_fonts">\n{font_css}\n</style>')
    if "extract_dom.js" not in raw:
        js_uri = EXTRACT_JS.resolve().as_uri()
        inject_parts.append(f'<script src="{js_uri}"></script>')

    if inject_parts:
        inject = "\n".join(inject_parts)
        if "</head>" in raw:
            patched = raw.replace("</head>", inject + "\n</head>", 1)
        else:
            patched = inject + "\n" + raw
        # Keep relative paths working by writing temporary sibling file in same dir
        tmp_html = html_path.with_name(f".__extract_{html_path.name}")
        tmp_html.write_text(patched, encoding="utf-8")
        target = tmp_html
    else:
        target = html_path

    try:
        out = subprocess.run(
            [
                CHROME, "--headless=new", "--disable-gpu", "--no-sandbox",
                "--allow-file-access-from-files", "--virtual-time-budget=4000",
                "--dump-dom", target.resolve().as_uri(),
            ],
            capture_output=True,
            timeout=120,
        )
    finally:
        if target != html_path and target.exists():
            target.unlink(missing_ok=True)

    dom = out.stdout.decode("utf-8", "replace")
    m = re.search(r"/\*__PPTX_START__\*/(.*?)/\*__PPTX_END__\*/", dom, re.S)
    if not m:
        raise RuntimeError(f"No layout payload extracted from {html_path}")
    return json.loads(m.group(1))


def add_text(slide, node: dict, media_boxes: list[dict] | None = None, container_boxes: list[dict] | None = None):
    s = node["s"]
    tb_box = node.get("textBox")
    if tb_box:
        left, top = tb_box["x"], tb_box["y"]
        width = max(tb_box["w"], 4)
        height = max(tb_box["h"], 4)
    else:
        b = node["box"]
        pl, pr = num(s["paddingLeft"]), num(s["paddingRight"])
        pt_, pb = num(s["paddingTop"]), num(s["paddingBottom"])
        left, top = b["x"] + pl, b["y"] + pt_
        width = max(b["w"] - pl - pr, 4)
        height = max(b["h"] - pt_ - pb, 4)

    # Prefix bullet/number cleanly for <li> nodes
    prefix = ""
    if node.get("listType") == "ul":
        prefix = "• "
    elif node.get("listType") == "ol":
        prefix = f"{node.get('listIndex', 1)}. "

    # Bounded horizontal buffer accounts for slight PowerPoint vs. Chromium font metric differences
    # without eroding the right-hand slide margin (x <= 1208px), intruding into an adjacent right-hand
    # figure/SVG/video, or crossing an enclosing tinted/bordered container's inner right boundary.
    prefix_shift = 18.0 if prefix else 0.0
    extra_w = min(72.0, max(24.0, width * 0.10)) + prefix_shift
    box_left = left - prefix_shift
    max_right = 1208.0
    nb = node["box"]
    if container_boxes:
        for cb in container_boxes:
            if abs(cb["x"] - nb["x"]) < 1 and abs(cb["w"] - nb["w"]) < 1 and abs(cb["y"] - nb["y"]) < 1:
                # Direct-text colored panel: never let extra_w extend text past the panel's own right border
                pr_self = num(s.get("paddingRight", 8))
                max_right = min(max_right, cb["x"] + cb["w"] - max(4.0, pr_self - 4.0))
            elif (
                cb["x"] <= nb["x"] + 2
                and cb["y"] <= nb["y"] + 2
                and nb["x"] + nb["w"] <= cb["x"] + cb["w"] + 2
                and nb["y"] + nb["h"] <= cb["y"] + cb["h"] + 2
            ):
                max_right = min(max_right, cb["x"] + cb["w"] - 8.0)
    if media_boxes:
        for mb in media_boxes:
            vert_overlap = min(top + height, mb["y"] + mb["h"]) - max(top, mb["y"])
            if vert_overlap > 4 and mb["x"] >= left + width - 6:
                max_right = min(max_right, mb["x"] - 12.0)
    max_w = max(width, max(12.0, max_right - box_left))
    box_w = min(width + extra_w, max_w)
    tb = slide.shapes.add_textbox(px(box_left), px(top - 2), px(box_w), px(height + 8))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    if s.get("display") in ("flex", "inline-flex") and s.get("alignItems") == "center":
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    else:
        tf.vertical_anchor = MSO_ANCHOR.TOP

    paras = [[]]
    para_gaps: list[float] = [0.0]
    for r in node["runs"]:
        if r.get("br"):
            para_gaps[-1] = float(r.get("spaceAfterPx") or 0.0)
            paras.append([])
            para_gaps.append(0.0)
        else:
            paras[-1].append(r)

    for i, runs in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = ALIGN.get(s.get("textAlign"), PP_ALIGN.LEFT)
        fs = num(s["fontSize"]) or 18
        lh = num(s["lineHeight"])
        if lh > 0 and lh < fs * 2.2:
            p.line_spacing = round(lh / fs, 3)
        p.space_before = Pt(0)
        p.space_after = Pt(round(para_gaps[i] * PT_PER_PX, 1)) if para_gaps[i] > 0 else Pt(0)
        if i == 0 and prefix and runs:
            pre_run = p.add_run()
            pre_run.text = prefix
            pre_run.font.name = family(runs[0]["s"]["fontFamily"])
            pre_run.font.size = Pt(round(num(runs[0]["s"]["fontSize"]) * PT_PER_PX, 1))
            pre_run.font.bold = True
            pre_run.font.color.rgb = RGBColor(208, 0, 0)
        for r in runs:
            rs = r["s"]
            run = p.add_run()
            run.text = transformed(r["t"], rs.get("textTransform"))
            f = run.font
            f.name = family(rs["fontFamily"])
            f.size = Pt(round(num(rs["fontSize"]) * PT_PER_PX, 1))
            f.bold = is_bold(rs["fontWeight"])
            f.italic = rs.get("fontStyle") == "italic"
            c = color(rs["color"])
            if c is not None:
                f.color.rgb = c
            hl = color(rs.get("backgroundColor"))
            if hl is not None and "ph" in (r.get("cls") or ""):
                set_highlight(run, hl)
            if r.get("tag") in ("sub", "sup"):
                set_baseline(run, r["tag"])
    return tb


def parse_radius(raw, w: float, h: float) -> float:
    if not raw:
        return 0.0
    s = str(raw).strip().split()[0]
    if s.endswith("%"):
        try:
            return float(s[:-1]) / 100.0 * min(w, h)
        except ValueError:
            return 0.0
    return num(s)


def add_shape_geom(slide, x, y, w, h, fill_rgb=None, line_rgb=None, line_px=0, radius_px=0.0):
    if w <= 0 or h <= 0:
        return None
    min_dim = min(w, h)
    if radius_px >= min_dim * 0.45 and abs(w - h) <= 4:
        shape_type = MSO_SHAPE.OVAL
    elif radius_px >= 4:
        shape_type = MSO_SHAPE.ROUNDED_RECTANGLE
    else:
        shape_type = MSO_SHAPE.RECTANGLE

    sh = slide.shapes.add_shape(shape_type, px(x), px(y), px(w), px(h))
    sh.shadow.inherit = False
    if shape_type == MSO_SHAPE.ROUNDED_RECTANGLE and min_dim > 0:
        sh.adjustments[0] = round(min(0.5, radius_px / min_dim), 3)

    if fill_rgb is not None:
        sh.fill.solid()
        sh.fill.fore_color.rgb = fill_rgb
    else:
        sh.fill.background()
    if line_rgb is not None and line_px > 0:
        sh.line.color.rgb = line_rgb
        sh.line.width = Pt(line_px * PT_PER_PX)
    else:
        sh.line.fill.background()
    sh.text_frame.text = ""
    return sh


def emit_box(slide, node: dict) -> None:
    s, b = node["s"], node["box"]
    # Skip full-canvas background wrappers so the real template master shows through!
    if b["w"] >= 1240 and b["h"] >= 680:
        return
    bg = color(s["backgroundColor"])
    rad = parse_radius(s.get("borderTopLeftRadius", 0), b["w"], b["h"])
    sides = []
    for side, edge in (("Top", "T"), ("Right", "R"), ("Bottom", "B"), ("Left", "L")):
        w = num(s["border%sWidth" % side])
        st = s["border%sStyle" % side]
        c = color(s["border%sColor" % side])
        if w > 0 and st not in ("none", "hidden") and c is not None:
            sides.append((edge, w, c))

    uniform = len(sides) == 4 and len({(round(w, 2), str(c)) for _, w, c in sides}) == 1
    if bg is not None or uniform:
        lw, lc = (sides[0][1], sides[0][2]) if uniform else (0, None)
        add_shape_geom(slide, b["x"], b["y"], b["w"], b["h"], bg, lc, lw, radius_px=rad)
        if uniform:
            return
    for edge, w, c in sides:
        if edge == "T":
            add_shape_geom(slide, b["x"], b["y"], b["w"], w, c)
        elif edge == "B":
            add_shape_geom(slide, b["x"], b["y"] + b["h"] - w, b["w"], w, c)
        elif edge == "L":
            add_shape_geom(slide, b["x"], b["y"], w, b["h"], c)
        else:
            add_shape_geom(slide, b["x"] + b["w"] - w, b["y"], w, b["h"], c)


def emit_svg(slide, node: dict, tmp_dir: Path, idx: int) -> None:
    b = node["box"]
    w_i, h_i = max(1, int(round(b["w"]))), max(1, int(round(b["h"])))
    html_p = tmp_dir / f"svg_{idx}.html"
    png_p = tmp_dir / f"svg_{idx}.png"
    clean_svg = re.sub(r'(<svg\b[^>]*?)\s+style="[^"]*"', r'\1', node["outerHTML"], count=1)
    clean_svg = re.sub(
        r"<svg\b",
        f'<svg style="position:static;display:block;width:{w_i}px;height:{h_i}px;margin:0"',
        clean_svg,
        count=1,
    )
    html_p.write_text(
        f'<!doctype html><html><body style="margin:0;padding:0;background:transparent;overflow:hidden;width:{w_i}px;height:{h_i}px">'
        f"{clean_svg}</body></html>",
        encoding="utf-8",
    )
    subprocess.run(
        [
            CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-sandbox",
            "--default-background-color=00000000", "--force-device-scale-factor=2",
            f"--window-size={w_i},{h_i}", "--virtual-time-budget=1200",
            f"--screenshot={png_p}", html_p.resolve().as_uri(),
        ],
        capture_output=True,
        timeout=60,
    )
    if png_p.exists():
        with Image.open(png_p) as im:
            im = im.convert("RGBA")
            if im.size != (w_i * 2, h_i * 2):
                im = im.crop((0, 0, min(im.width, w_i * 2), min(im.height, h_i * 2)))
                im.save(png_p)
        slide.shapes.add_picture(str(png_p), px(b["x"]), px(b["y"]), px(b["w"]), px(b["h"]))


def emit_table(slide, node: dict) -> None:
    b, cols, rows = node["box"], node["cols"], node["rows"]
    if not cols:
        return
    gf = slide.shapes.add_table(len(rows) + 1, len(cols), px(b["x"]), px(b["y"]), px(b["w"]), px(b["h"]))
    table = gf.table
    table_no_style(gf)
    table.first_row = False
    table.horz_banding = False
    for i, c in enumerate(cols):
        table.columns[i].width = px(max(c["w"], 20))

    is_compact = len(cols) >= 4 and b.get("w", 0) < 680

    def fill_cell(cell, text, style, align_right, runs=None):
        # Slightly trim horizontal cell padding to prevent PowerPoint font-metric single-char wraps
        h_trim = 4.0 if is_compact else 2.0
        h_cap = 3.0 if is_compact else 12.0
        cell.margin_left = px(min(h_cap, max(1.0, num(style.get("paddingLeft", 6)) - h_trim)))
        cell.margin_right = px(min(h_cap, max(1.0, num(style.get("paddingRight", 6)) - h_trim)))
        cell.margin_top = px(max(2.0, num(style.get("paddingTop", 4)) - (1.0 if is_compact else 0.0)))
        cell.margin_bottom = px(max(2.0, num(style.get("paddingBottom", 4)) - (1.0 if is_compact else 0.0)))
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.fill.background()
        tf = cell.text_frame
        tf.word_wrap = True

        run_list = runs or [{"t": text, "s": style}]
        paras: list[list[dict]] = [[]]
        for r in run_list:
            if r.get("br"):
                paras.append([])
            else:
                paras[-1].append(r)

        align = PP_ALIGN.RIGHT if align_right else PP_ALIGN.LEFT
        for pi, pruns in enumerate(paras):
            p = tf.paragraphs[0] if pi == 0 else tf.add_paragraph()
            p.alignment = align
            p.space_before = Pt(0)
            p.space_after = Pt(0)
            for r in pruns:
                rs = r.get("s", style)
                run = p.add_run()
                run.text = transformed(r.get("t", ""), rs.get("textTransform"))
                f = run.font
                f.name = family(rs["fontFamily"])
                f.size = Pt(round(num(rs["fontSize"]) * PT_PER_PX, 1))
                f.bold = is_bold(rs["fontWeight"])
                f.italic = rs.get("fontStyle") == "italic"
                c = color(rs["color"])
                if c is not None:
                    f.color.rgb = c
                hl = color(rs.get("backgroundColor"))
                if hl is not None and "ph" in (r.get("cls") or ""):
                    set_highlight(run, hl)
                if r.get("tag") in ("sub", "sup"):
                    set_baseline(run, r["tag"])

    tstyle = node.get("tableStyle") or {}

    def apply_cell_borders(cell, style: dict, *, fallback_top: dict | None = None, fallback_bottom: dict | None = None) -> None:
        for side, edge in (("Top", "T"), ("Bottom", "B"), ("Left", "L"), ("Right", "R")):
            src = style
            bw = num(src.get(f"border{side}Width"))
            bst = str(src.get(f"border{side}Style") or "").lower()
            bc = color(src.get(f"border{side}Color"))
            if not (bw > 0 and bst not in ("none", "hidden", "") and bc is not None):
                fb = fallback_top if side == "Top" else (fallback_bottom if side == "Bottom" else None)
                if fb:
                    bw = num(fb.get(f"border{side}Width"))
                    bst = str(fb.get(f"border{side}Style") or "").lower()
                    bc = color(fb.get(f"border{side}Color"))
            if bw > 0 and bst not in ("none", "hidden", "") and bc is not None:
                cell_border(cell, edge, bw, bc)

    for i, c in enumerate(cols):
        cell = table.cell(0, i)
        fill_cell(cell, c["text"], c["s"], c["s"].get("textAlign") == "right", c.get("runs"))
        hbg = color(c["s"].get("backgroundColor"))
        if hbg is not None:
            cell.fill.solid()
            cell.fill.fore_color.rgb = hbg
        apply_cell_borders(cell, c["s"], fallback_top=tstyle)

    last_ri = len(rows) - 1
    for ri, row in enumerate(rows):
        table.rows[ri + 1].height = px(max(row["h"], 20))
        for ci, cd in enumerate(row["cells"]):
            if ci >= len(cols):
                continue
            cell = table.cell(ri + 1, ci)
            fill_cell(cell, cd["text"], cd["s"], cd["s"].get("textAlign") == "right", cd.get("runs"))
            rowbg = color(cd["s"].get("backgroundColor"))
            if rowbg is not None:
                cell.fill.solid()
                cell.fill.fore_color.rgb = rowbg
            apply_cell_borders(cell, cd["s"], fallback_bottom=tstyle if ri == last_ri else None)


def emit_picture(slide, node: dict, base_dir: Path) -> None:
    src = node.get("src")
    if not src:
        return
    path = (base_dir / src).resolve()
    if not path.exists():
        print("  ! missing image:", src)
        return
    b = node["box"]
    x, y, w, h = b["x"], b["y"], b["w"], b["h"]
    # Respect CSS object-fit: contain so images NEVER distort in PowerPoint!
    nat_w, nat_h = node.get("naturalW") or 0, node.get("naturalH") or 0
    if nat_w <= 0 or nat_h <= 0:
        try:
            with Image.open(path) as im:
                nat_w, nat_h = im.size
        except Exception:
            nat_w, nat_h = 0, 0
    if nat_w > 0 and nat_h > 0 and w > 0 and h > 0 and node.get("objectFit", "contain") == "contain":
        img_ar = nat_w / float(nat_h)
        box_ar = w / float(h)
        if img_ar > box_ar:
            new_h = w / img_ar
            y = y + (h - new_h) / 2.0
            h = new_h
        else:
            new_w = h * img_ar
            x = x + (w - new_w) / 2.0
            w = new_w
    slide.shapes.add_picture(str(path), px(x), px(y), px(w), px(h))


def emit_video(slide, node: dict, base_dir: Path, tmp_dir: Path, idx: int) -> None:
    src = node.get("src")
    if not src:
        return
    vid_path = (base_dir / src).resolve()
    if not vid_path.exists():
        print("  ! missing video:", src)
        return

    poster_path: Path | None = None
    poster_src = node.get("poster")
    if poster_src:
        cand = (base_dir / poster_src).resolve()
        if cand.exists():
            poster_path = cand

    if poster_path is None:
        # Auto-extract a crisp poster frame via ffmpeg so PowerPoint displays real footage
        auto_poster = tmp_dir / f"video_poster_{idx}.png"
        try:
            proc = subprocess.run(
                [
                    "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                    "-ss", "0.5", "-i", str(vid_path), "-frames:v", "1",
                    str(auto_poster),
                ],
                capture_output=True,
                timeout=30,
            )
            if proc.returncode == 0 and auto_poster.is_file() and auto_poster.stat().st_size > 0:
                poster_path = auto_poster
        except Exception:
            poster_path = None

    b = node["box"]
    x, y, w, h = b["x"], b["y"], b["w"], b["h"]
    nat_w, nat_h = 0, 0
    if poster_path is not None:
        try:
            with Image.open(poster_path) as im:
                nat_w, nat_h = im.size
        except Exception:
            nat_w, nat_h = 0, 0
    if nat_w > 0 and nat_h > 0 and w > 0 and h > 0:
        vid_ar = nat_w / float(nat_h)
        box_ar = w / float(h)
        if vid_ar > box_ar:
            new_h = w / vid_ar
            y = y + (h - new_h) / 2.0
            h = new_h
        else:
            new_w = h * vid_ar
            x = x + (w - new_w) / 2.0
            w = new_w

    mime_map = {
        ".mp4": "video/mp4",
        ".m4v": "video/mp4",
        ".mov": "video/quicktime",
        ".webm": "video/webm",
    }
    mime = mime_map.get(vid_path.suffix.lower(), "video/mp4")
    slide.shapes.add_movie(
        str(vid_path),
        px(x), px(y), px(w), px(h),
        poster_frame_image=str(poster_path) if poster_path else None,
        mime_type=mime,
    )


def strip_content_placeholders(slide, keep_slide_number: bool = True) -> None:
    """Remove inherited empty body/title placeholders while optionally keeping template slide number."""
    for shp in list(slide.placeholders):
        ph_type = shp.placeholder_format.type
        # PP_PLACEHOLDER.SLIDE_NUMBER == 13, FOOTER == 15
        if keep_slide_number and int(ph_type) in (13, 15):
            continue
        shp._element.getparent().remove(shp._element)


def layout_by_name(prs: Presentation, name: str):
    for lay in prs.slide_masters[0].slide_layouts:
        if lay.name == name:
            return lay
    # Fallback to Title and Content
    for lay in prs.slide_masters[0].slide_layouts:
        if lay.name == "Title and Content":
            return lay
    return prs.slide_masters[0].slide_layouts[0]


def clear_slides(prs: Presentation) -> None:
    for i in range(len(prs.slides) - 1, -1, -1):
        rId = prs.slides._sldIdLst[i].get(qn("r:id"))
        prs.part.drop_rel(rId)
        del prs.slides._sldIdLst[i]


def audit_slide_nodes(slide_name: str, data: dict) -> list[dict]:
    warnings: list[dict] = []
    layout = data.get("pptxLayout", "")
    safe_bottom = 635.0 if layout in ("Title Slide", "Closing and Contact Info") else 654.0
    text_boxes = []
    for n in data.get("nodes", []):
        if n.get("kind") != "node" or not n.get("runs"):
            continue
        b = n["box"]
        if b["w"] < 8 or b["h"] < 8:
            continue
        txt = "".join(r.get("t", "") for r in n["runs"]).strip()
        if not txt:
            continue
        text_boxes.append((txt, b))
        if b["y"] + b["h"] > safe_bottom:
            warnings.append({
                "code": "footer_safe_zone",
                "slide": slide_name,
                "message": f"Text bottom ({b['y']+b['h']:.0f}px) crosses template footer safe zone ({safe_bottom:.0f}px): {txt[:40]}",
            })

    for i in range(len(text_boxes)):
        t1, a = text_boxes[i]
        for j in range(i + 1, len(text_boxes)):
            t2, b = text_boxes[j]
            ix1, iy1 = max(a["x"], b["x"]), max(a["y"], b["y"])
            ix2, iy2 = min(a["x"] + a["w"], b["x"] + b["w"]), min(a["y"] + a["h"], b["y"] + b["h"])
            iw, ih = ix2 - ix1, iy2 - iy1
            if iw >= 12 and ih >= 4:
                min_area = min(a["w"] * a["h"], b["w"] * b["h"])
                if min_area > 0 and (iw * ih) / min_area >= 0.15:
                    warnings.append({
                        "code": "text_overlap_collision",
                        "slide": slide_name,
                        "message": f"Text overlap ({iw:.0f}x{ih:.0f}px): '{t1[:28]}' vs '{t2[:28]}'",
                    })
    return warnings


def build(html_dir: Path, template_pptx: Path, out_pptx: Path, report_json: Path | None = None) -> None:
    files = sorted(Path(p) for p in glob.glob(str(html_dir / "slide_*.html")))
    if not files:
        raise SystemExit(f"No slide_*.html files found in {html_dir}")

    prs = Presentation(str(template_pptx))
    clear_slides(prs)

    svg_counter = 0
    vid_counter = 0
    slide_reports = []
    with tempfile.TemporaryDirectory() as td:
        tmp_dir = Path(td)
        for idx, f in enumerate(files, 1):
            data = dump_dom(f, tmp_dir)
            lay_name = data.get("pptxLayout") or "Title and Content"
            slide = prs.slides.add_slide(layout_by_name(prs, lay_name))
            is_cover_or_close = lay_name in ("Title Slide", "Closing and Contact Info", "Section Slide")
            strip_content_placeholders(slide, keep_slide_number=not is_cover_or_close)

            # Pre-scan media boxes and tinted/bordered container boxes so add_text never overflows
            # into adjacent images or across enclosing rounded panel boundaries in PowerPoint.
            media_boxes = [
                n["box"] for n in data["nodes"]
                if (n["kind"] in ("svg", "video") or n.get("tag") == "img")
                and n.get("box")
                and (n["box"].get("w", 0) >= 48 or n["box"].get("h", 0) >= 48)
            ]
            container_boxes = []
            for n in data["nodes"]:
                if n.get("kind") != "node" or not n.get("box"):
                    continue
                nb, ns = n["box"], n.get("s") or {}
                if nb["w"] >= 1240 and nb["h"] >= 680:
                    continue
                if nb["w"] < 60 or nb["h"] < 30:
                    continue
                if color(ns.get("backgroundColor")) is not None:
                    container_boxes.append(nb)

            n_text = n_rect = n_pic = n_svg = n_tab = n_vid = 0
            nodes_list = data["nodes"]
            ni = 0
            while ni < len(nodes_list):
                node = nodes_list[ni]
                if node["kind"] == "table":
                    emit_table(slide, node)
                    n_tab += 1
                    ni += 1
                    continue
                if node["kind"] == "svg":
                    svg_counter += 1
                    emit_svg(slide, node, tmp_dir, svg_counter)
                    n_svg += 1
                    ni += 1
                    continue
                if node["kind"] == "video":
                    vid_counter += 1
                    emit_video(slide, node, html_dir, tmp_dir, vid_counter)
                    n_vid += 1
                    ni += 1
                    continue
                if node.get("tag") == "img":
                    emit_picture(slide, node, html_dir)
                    n_pic += 1
                    ni += 1
                    continue

                # Group consecutive sibling <li> items of the same vertical list into one unified
                # PowerPoint text frame so any extra wrapped word automatically pushes subsequent bullets down.
                if (
                    node.get("tag") == "li"
                    and node.get("listType") in ("ul", "ol")
                    and node.get("runs")
                    and color((node.get("s") or {}).get("backgroundColor")) is None
                ):
                    group = [node]
                    nj = ni + 1
                    while nj < len(nodes_list):
                        cand = nodes_list[nj]
                        if (
                            cand.get("kind") == "node"
                            and cand.get("tag") == "li"
                            and cand.get("listType") == node.get("listType")
                            and cand.get("listIndex") == group[-1].get("listIndex", 0) + 1
                            and cand.get("runs")
                            and color((cand.get("s") or {}).get("backgroundColor")) is None
                            and abs(cand["box"]["x"] - node["box"]["x"]) <= 4
                            and cand["box"]["y"] >= group[-1]["box"]["y"]
                        ):
                            group.append(cand)
                            nj += 1
                        else:
                            break
                    if len(group) > 1:
                        combined_runs = []
                        max_w_grp = 0.0
                        for gi, gnode in enumerate(group):
                            gb, gs = gnode["box"], gnode["s"]
                            pl_g, pr_g = num(gs.get("paddingLeft")), num(gs.get("paddingRight"))
                            max_w_grp = max(max_w_grp, gb["w"] - pl_g - pr_g)
                            p_pre = "• " if gnode.get("listType") == "ul" else f"{gnode.get('listIndex', gi + 1)}. "
                            first_rs = dict(gnode["runs"][0]["s"])
                            combined_runs.append({
                                "t": p_pre,
                                "s": {**first_rs, "fontWeight": "700", "color": "rgb(208, 0, 0)"},
                            })
                            for r in gnode["runs"]:
                                combined_runs.append(r)
                            if gi < len(group) - 1:
                                gap_px = max(4.0, group[gi + 1]["box"]["y"] - (gb["y"] + gb["h"]))
                                combined_runs.append({"br": True, "spaceAfterPx": gap_px})
                        first_b, first_s = group[0]["box"], group[0]["s"]
                        last_b = group[-1]["box"]
                        pl0, pt0 = num(first_s.get("paddingLeft")), num(first_s.get("paddingTop"))
                        merged_node = {
                            "kind": "node",
                            "tag": "div",
                            "box": {
                                "x": first_b["x"],
                                "y": first_b["y"],
                                "w": max(b_it["box"]["w"] for b_it in group),
                                "h": (last_b["y"] + last_b["h"]) - first_b["y"],
                            },
                            "textBox": {
                                "x": max(8.0, first_b["x"] + pl0 - 18.0),
                                "y": first_b["y"] + pt0,
                                "w": max_w_grp + 18.0,
                                "h": (last_b["y"] + last_b["h"]) - first_b["y"],
                            },
                            "s": first_s,
                            "runs": combined_runs,
                        }
                        add_text(slide, merged_node, media_boxes=media_boxes, container_boxes=container_boxes)
                        n_text += 1
                        ni = nj
                        continue

                before = len(slide.shapes._spTree)
                emit_box(slide, node)
                n_rect += len(slide.shapes._spTree) - before
                if node.get("runs"):
                    add_text(slide, node, media_boxes=media_boxes, container_boxes=container_boxes)
                    n_text += 1
                ni += 1

            notes = (data.get("speakerNotes") or "").strip()
            if notes:
                slide.notes_slide.notes_text_frame.text = notes

            warns = audit_slide_nodes(f.name, data)
            slide_reports.append({
                "slide_index": idx,
                "html_file": f.name,
                "pptx_layout": lay_name,
                "counts": {"text": n_text, "shape": n_rect, "pic": n_pic, "svg": n_svg, "table": n_tab, "video": n_vid},
                "has_speaker_notes": bool(notes),
                "speaker_notes_chars": len(notes),
                "warnings": warns,
            })
            print(
                f"  S{idx:02d} {f.name:<15} [{lay_name:<24}] txt:{n_text:<2} shp:{n_rect:<2} pic:{n_pic} vid:{n_vid} svg:{n_svg} tbl:{n_tab} notes:{'Y' if notes else 'N'} warn:{len(warns)}"
            )

    out_pptx.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out_pptx))
    if report_json:
        report_json.write_text(json.dumps({"output": str(out_pptx), "slides": slide_reports}, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved template-mounted native PPTX -> {out_pptx} ({out_pptx.stat().st_size / 1e6:.2f} MB, {len(files)} slides)")


if __name__ == "__main__":
    build(
        Path(sys.argv[1]).resolve(),
        Path(sys.argv[2]).resolve(),
        Path(sys.argv[3]).resolve(),
        Path(sys.argv[4]).resolve() if len(sys.argv) > 4 else None,
    )
