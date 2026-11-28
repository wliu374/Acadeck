from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

from PIL import Image

from memslides.pipelines.generation import _build_page_execution_plan
from memslides.templates.layout_planner import PageBrief, TemplateLayoutPlanner


def test_speaker_notes_and_module_extraction_clean_body() -> None:
    sample = """<!-- module: Working Principle -->
<!-- visual-need: conceptual pipeline diagram showing input to action -->
# Decision Making Mechanism

- Processes live sensor frames in real time
- Triggers output when confidence crosses threshold

> Speaker Notes: Walk the audience through the closed-loop trigger flow before showing component specs.
> Emphasize how latency affects downstream accuracy.
"""
    notes, clean = TemplateLayoutPlanner._extract_speaker_notes_and_clean(sample)
    module_name = TemplateLayoutPlanner._extract_comment_tag(sample, "module")
    visual_need = TemplateLayoutPlanner._extract_comment_tag(sample, "visual-need")

    assert module_name == "Working Principle"
    assert "conceptual pipeline diagram" in visual_need
    assert "Walk the audience through" in notes
    assert "Emphasize how latency" in notes
    assert "Speaker Notes" not in clean
    assert "Processes live sensor frames" in clean


def test_probe_asset_aspect_orientation(tmp_path: Path) -> None:
    wide_img = tmp_path / "wide.png"
    square_img = tmp_path / "square.png"
    Image.new("RGB", (1200, 400), (240, 240, 240)).save(wide_img)
    Image.new("RGB", (600, 600), (240, 240, 240)).save(square_img)

    wide_ratio, wide_orient = TemplateLayoutPlanner._probe_asset_aspect(str(wide_img))
    sq_ratio, sq_orient = TemplateLayoutPlanner._probe_asset_aspect(str(square_img))

    assert wide_ratio == 3.0
    assert wide_orient == "panoramic_wide"
    assert sq_ratio == 1.0
    assert sq_orient == "square"


def test_page_execution_plan_includes_module_aspect_visual_need_and_notes() -> None:
    mapping = {
        "slides": [
            {
                "page": 3,
                "title": "Decision Making Mechanism",
                "module_name": "Working Principle",
                "selected_layout": "content_with_image",
                "previous_slide_layout": "two_column",
                "reference_archetype": "title_content_visual",
                "reference_use": "layout+density+style",
                "density_hint": "medium",
                "visual_requirement": "required",
                "bound_asset_kind": "figure",
                "bound_asset_path": "/tmp/wide.png",
                "bound_asset_aspect_ratio": 3.0,
                "bound_asset_orientation": "panoramic_wide",
                "visual_need": "schematic of decision trigger",
                "speaker_notes": "Explain how the decision trigger works before showing metrics.",
                "surface_mode": "figure_panel",
                "safe_surface_policy": "light_visual_panel_required",
                "slot_fill_plan": {"title": "page_title", "image": "figure_asset"},
            }
        ]
    }
    plan_md = _build_page_execution_plan(mapping, None)
    assert "Narrative module: `Working Principle`" in plan_md
    assert "previous slide used `two_column`" in plan_md
    assert "aspect=3.0:1, panoramic_wide" in plan_md
    assert "Visual need (AI schematic fallback): schematic of decision trigger" in plan_md
    assert "memslides-speaker-notes" in plan_md
    assert "Explain how the decision trigger works" in plan_md
    assert "panoramic wide" in plan_md


def test_user_media_ingest_and_taste_profile_compilation(tmp_path: Path) -> None:
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "prepare_workspace",
        Path(__file__).resolve().parent.parent / "runner" / "prepare_workspace.py",
    )
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)

    media_dir = tmp_path / "media"
    media_dir.mkdir()
    Image.new("RGB", (800, 400), (100, 150, 200)).save(media_dir / "field_demo.png")
    (media_dir / "demo_clip.mp4").write_bytes(b"\x00\x00\x00\x18ftypmp42")
    (media_dir / "captions.json").write_text(
        json.dumps({"demo_clip.mp4": "Live system demonstration clip"}),
        encoding="utf-8",
    )

    ws = tmp_path / "ws"
    (ws / "converted").mkdir(parents=True)
    items = mod._ingest_user_media(ws, media_dir)
    assert len(items) == 2
    by_name = {i["filename"]: i for i in items}
    assert by_name["field_demo.png"]["kind"] == "image"
    assert by_name["field_demo.png"]["aspect_ratio"] == 2.0
    assert by_name["demo_clip.mp4"]["kind"] == "video"
    assert by_name["demo_clip.mp4"]["caption_hint"] == "Live system demonstration clip"

    md = mod._compile_user_taste_markdown({
        "density": "low",
        "hard_rules": {"min_body_font_px": 18, "no_eyebrow_kicker": True},
        "feedback_lessons": ["Keep plots large and readable."],
    })
    assert "Content density" in md
    assert "`min_body_font_px`: `18`" in md
    assert "Keep plots large and readable." in md


def test_induct_taste_from_multiple_historical_decks(tmp_path: Path) -> None:
    import importlib.util
    from pptx import Presentation
    from pptx.util import Inches, Pt

    spec = importlib.util.spec_from_file_location(
        "induct_taste",
        Path(__file__).resolve().parent.parent / "runner" / "induct_taste.py",
    )
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)

    # Create 2 synthetic historical decks with concise slides + speaker notes + signpost titles
    decks_dir = tmp_path / "decks"
    decks_dir.mkdir()
    for d_idx in (1, 2):
        prs = Presentation()
        prs.slide_width = Inches(13.333)
        prs.slide_height = Inches(7.5)
        blank = prs.slide_layouts[6]
        for title_txt, body_txt, note_txt in [
            ("Project Title", "Author Name", ""),
            ("Objective 1 - Core Model", "Compact architecture for real-time inference.", "Walk through the encoder design and why we kept parameter count low."),
            ("Results - Model Accuracy", "Matches baseline accuracy at much higher throughput.", "Explain the accuracy-speed trade-off clearly to the audience."),
            ("Objective 2 - System Control", "Parallel software loop separates logging from actuation.", "Highlight how decoupling prevents blocking."),
        ]:
            s = prs.slides.add_slide(blank)
            tb1 = s.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(11), Inches(0.8))
            r1 = tb1.text_frame.paragraphs[0].add_run()
            r1.text = title_txt
            r1.font.size = Pt(30)
            tb2 = s.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(11), Inches(2.0))
            r2 = tb2.text_frame.paragraphs[0].add_run()
            r2.text = body_txt
            r2.font.size = Pt(18)
            if note_txt:
                s.notes_slide.notes_text_frame.text = note_txt
        prs.save(str(decks_dir / f"deck_{d_idx}.pptx"))

    analyses = [mod.analyze_single_deck(p) for p in sorted(decks_dir.glob("*.pptx"))]
    profile, summary = mod.synthesize_contrastive_profile(analyses, [], [], "", user_id="tester")
    skill_md = mod.render_taste_skill_md(profile, summary)

    assert len(profile["source_decks"]["liked"]) == 2
    assert profile["density"] == "low"
    assert summary["positive_summary"]["notes_rate"] == 1.0
    assert profile["hard_rules"]["no_eyebrow_kicker"] is True
    assert profile["hard_rules"]["min_body_font_px"] >= 18
    assert "Interleave each Objective/Method" in profile["narrative_preference"]
    assert "Personal Presentation Taste Skill" in skill_md


def test_contrastive_liked_vs_disliked_and_pairs_extracts_negatives(tmp_path: Path) -> None:
    import importlib.util
    from pptx import Presentation
    from pptx.dml.color import RGBColor
    from pptx.enum.shapes import MSO_SHAPE
    from pptx.util import Inches, Pt

    spec = importlib.util.spec_from_file_location(
        "induct_taste",
        Path(__file__).resolve().parent.parent / "runner" / "induct_taste.py",
    )
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)

    def make_deck(path: Path, *, dense: bool, eyebrow: bool, dark: bool, notes: bool, boxes: int) -> None:
        prs = Presentation()
        prs.slide_width = Inches(13.333)
        prs.slide_height = Inches(7.5)
        blank = prs.slide_layouts[6]
        for idx in range(3):
            s = prs.slides.add_slide(blank)
            if dark:
                bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
                bg.fill.solid()
                bg.fill.fore_color.rgb = RGBColor(20, 20, 24)
            if eyebrow and idx > 0:
                eb = s.shapes.add_textbox(Inches(0.8), Inches(0.15), Inches(5), Inches(0.3))
                r = eb.text_frame.paragraphs[0].add_run()
                r.text = "SECTION KICKER"
                r.font.size = Pt(10)
            tb1 = s.shapes.add_textbox(Inches(0.8), Inches(0.55), Inches(11), Inches(0.7))
            r1 = tb1.text_frame.paragraphs[0].add_run()
            r1.text = "System Overview" if not dense else "This Long Sentence Explains How The System Achieves High Performance"
            r1.font.size = Pt(28)
            tb2 = s.shapes.add_textbox(Inches(0.8), Inches(1.6), Inches(11), Inches(3.0))
            r2 = tb2.text_frame.paragraphs[0].add_run()
            r2.text = ("Detailed paragraph text repeated many times to simulate cluttered dense slides. " * 8) if dense else "Short clear takeaway."
            r2.font.size = Pt(11 if dense else 16)
            for b in range(boxes):
                sh = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8 + b * 2.0), Inches(4.8), Inches(1.8), Inches(1.0))
                sh.fill.solid()
                sh.fill.fore_color.rgb = RGBColor(240, 240, 240)
            if notes and idx > 0:
                s.notes_slide.notes_text_frame.text = "Detailed spoken explanation placed in speaker notes to keep slides clean."
        prs.save(str(path))

    root = tmp_path / "ref"
    (root / "liked").mkdir(parents=True)
    (root / "disliked").mkdir(parents=True)
    (root / "pairs" / "talk1").mkdir(parents=True)

    make_deck(root / "liked" / "good.pptx", dense=False, eyebrow=False, dark=False, notes=True, boxes=1)
    make_deck(root / "disliked" / "bad.pptx", dense=True, eyebrow=True, dark=True, notes=False, boxes=5)
    make_deck(root / "pairs" / "talk1" / "before.pptx", dense=True, eyebrow=True, dark=False, notes=False, boxes=4)
    make_deck(root / "pairs" / "talk1" / "after.pptx", dense=False, eyebrow=False, dark=False, notes=True, boxes=1)
    (root / "notes.txt").write_text("- Never use heavy dark slabs\n", encoding="utf-8")

    liked_f, disliked_f, pair_f, notes_txt = mod._discover_inputs(root)
    assert len(liked_f) == 1 and len(disliked_f) == 1 and len(pair_f) == 1
    profile, summary = mod.synthesize_contrastive_profile(
        [mod.analyze_single_deck(p) for p in liked_f],
        [mod.analyze_single_deck(p) for p in disliked_f],
        [(n, mod.analyze_single_deck(b), mod.analyze_single_deck(a)) for n, b, a in pair_f],
        notes_txt,
        user_id="contrast_user",
    )
    dislikes_blob = "\n".join(profile["confirmed_dislikes"])
    assert profile["hard_rules"]["no_eyebrow_kicker"] is True
    assert profile["hard_rules"]["no_heavy_dark_blocks"] is True
    assert profile["hard_rules"]["avoid_boxy_card_clutter"] is True
    assert "Overcrowded text slides" in dislikes_blob
    assert "eyebrow" in dislikes_blob.lower()
    assert "From pair `talk1`" in dislikes_blob
    assert "Never use heavy dark slabs" in dislikes_blob


def test_materials_dir_discovery_and_video_pillarbox_crop(tmp_path: Path) -> None:
    import importlib.util
    import shutil

    spec = importlib.util.spec_from_file_location(
        "prepare_workspace",
        Path(__file__).resolve().parent.parent / "runner" / "prepare_workspace.py",
    )
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)

    mat_dir = tmp_path / "materials" / "sample_project"
    mat_dir.mkdir(parents=True)
    (mat_dir / "paper_draft.md").write_text("# Title\nBody text.", encoding="utf-8")
    (mat_dir / "README.md").write_text("ignored readme", encoding="utf-8")
    assert mod._discover_manuscript_in_dir(mat_dir).name == "paper_draft.md"

    if shutil.which("ffmpeg") and shutil.which("ffprobe"):
        # Synthesize a 1s 640x360 video with wide black side pillarboxes around a 240x360 bright frame
        vid = mat_dir / "demo_pillarboxed.mp4"
        proc = subprocess.run(
            [
                "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                "-f", "lavfi", "-i", "color=c=0x44AA55:s=240x360:d=1.0",
                "-vf", "pad=640:360:200:0:black",
                "-c:v", "libx264", "-pix_fmt", "yuv420p",
                str(vid),
            ],
            capture_output=True,
            timeout=30,
        )
        assert proc.returncode == 0
        ws = tmp_path / "ws"
        (ws / "converted").mkdir(parents=True)
        items = mod._ingest_user_media(ws, [mat_dir])
        assert len(items) == 1
        item = items[0]
        assert item["kind"] == "video"
        assert item["cropped_black_bars"] is True
        assert item["width"] <= 260 and item["height"] >= 350
        assert item["orientation"] == "portrait"
        assert item["poster_filename"] is not None
        assert (ws / "converted" / "user_media" / item["poster_filename"]).is_file()


def test_export_on_template_three_line_table_video_and_mixed_legend(tmp_path: Path) -> None:
    import importlib.util
    import shutil
    from pptx import Presentation
    from pptx.enum.shapes import MSO_SHAPE_TYPE
    from pptx.oxml.ns import qn
    from pptx.util import Inches

    runner_dir = Path(__file__).resolve().parent.parent / "runner"
    sys.path.insert(0, str(runner_dir))
    spec = importlib.util.spec_from_file_location("export_on_template", runner_dir / "export_on_template.py")
    exp = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(exp)

    if not Path(exp.CHROME).is_file():
        return

    tpl_path = tmp_path / "tpl.pptx"
    prs_tpl = Presentation()
    prs_tpl.slide_width = Inches(13.333)
    prs_tpl.slide_height = Inches(7.5)
    prs_tpl.save(str(tpl_path))

    html_dir = tmp_path / "outputs"
    html_dir.mkdir()
    vid_tag = ""
    if shutil.which("ffmpeg"):
        vid_p = html_dir / "clip.mp4"
        poster_p = html_dir / "clip_poster.png"
        subprocess.run(
            [
                "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
                "-f", "lavfi", "-i", "color=c=0x336699:s=240x320:d=0.6",
                "-c:v", "libx264", "-pix_fmt", "yuv420p", str(vid_p),
            ],
            capture_output=True,
            timeout=30,
            check=True,
        )
        Image.new("RGB", (240, 320), (51, 102, 153)).save(poster_p)
        vid_tag = '<video src="clip.mp4" poster="clip_poster.png" style="position:absolute;left:860px;top:140px;width:300px;height:400px;object-fit:contain;display:block"></video>'

    (html_dir / "slide_01.html").write_text(
        f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box;margin:0;padding:0}}
.slide{{width:1280px;height:720px;position:relative;font-family:'Aptos',Arial,sans-serif;color:#1F2429}}
table{{position:absolute;left:88px;top:140px;width:680px;border-collapse:collapse}}
th{{font-size:18px;padding:8px;border-top:2px solid #1F2429;border-bottom:1.5px solid #1F2429}}
td{{font-size:18px;padding:8px;border-bottom:1px solid #E2E0D8}}
tbody tr:last-child td{{border-bottom:2px solid #1F2429}}
.lg{{position:absolute;left:88px;top:340px;width:400px;font-size:20px}}
.lg div{{position:relative;padding-left:36px}}
.sym{{position:absolute;left:4px;top:4px;width:14px;height:14px;border-radius:50%;background:#C00000}}
</style></head><body>
<div class="slide" data-pptx-layout="Title and Content">
  <div style="position:absolute;left:88px;top:40px;width:1000px;font-size:36px">Test Slide</div>
  <table><thead><tr><th>Method</th><th>F1</th></tr></thead><tbody><tr><td>Ours</td><td>0.85</td></tr></tbody></table>
  <div class="lg"><div><span class="sym"></span>Detected item</div></div>
  <div style="position:absolute;left:88px;top:420px;width:500px;font-size:22px">Peak <span style="font-weight:600">0.85</span> <span style="font-weight:600">at threshold 1</span></div>
  {vid_tag}
</div>
<script type="text/plain" id="memslides-speaker-notes">Good morning everyone, here is a test transcript.</script>
</body></html>""",
        encoding="utf-8",
    )

    out_pptx = tmp_path / "out.pptx"
    exp.build(html_dir, tpl_path, out_pptx)
    prs_out = Presentation(str(out_pptx))
    assert len(prs_out.slides) == 1
    sl = prs_out.slides[0]

    # Verify three-line table top + bottom border OOXML order on header cell
    tbl_shapes = [s for s in sl.shapes if getattr(s, "has_table", False)]
    assert len(tbl_shapes) == 1
    hdr_tcPr = tbl_shapes[0].table.cell(0, 0)._tc.tcPr
    tags = [el.tag for el in hdr_tcPr]
    assert qn("a:lnT") in tags and qn("a:lnB") in tags
    assert tags.index(qn("a:lnT")) < tags.index(qn("a:lnB"))

    # Verify mixed legend label + preserved inter-span space
    all_text = "\n".join(s.text_frame.text for s in sl.shapes if getattr(s, "has_text_frame", False))
    assert "Detected item" in all_text
    assert "0.85 at threshold 1" in all_text

    # Verify native embedded video if ffmpeg created one
    if vid_tag:
        assert any(s.shape_type == MSO_SHAPE_TYPE.MEDIA for s in sl.shapes)


def test_audit_slides_catches_tight_figure_table_gap_and_missing_video(tmp_path: Path) -> None:
    import importlib.util

    runner_dir = Path(__file__).resolve().parent.parent / "runner"
    sys.path.insert(0, str(runner_dir))
    spec = importlib.util.spec_from_file_location("audit_slides", runner_dir / "audit_slides.py")
    aud = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(aud)

    slide_path = tmp_path / "slide_05.html"
    slide_path.write_text("<html></html>", encoding="utf-8")
    fake_data = {
        "pptxLayout": "Title and Content",
        "speakerNotes": "Here are the results from our evaluation.",
        "nodes": [
            {"kind": "node", "tag": "img", "box": {"x": 100, "y": 140, "w": 900, "h": 240}, "s": {}},
            {
                "kind": "table",
                "box": {"x": 100, "y": 386, "w": 900, "h": 160},
                "tableStyle": {},
                "cols": [{"w": 450, "text": "A", "s": {"borderTopWidth": "2px", "borderTopStyle": "solid", "borderTopColor": "rgb(0,0,0)", "borderBottomWidth": "1.5px", "borderBottomStyle": "solid", "borderBottomColor": "rgb(0,0,0)", "fontFamily": "Aptos"}}],
                "rows": [{"h": 40, "cells": [{"text": "1", "s": {"borderBottomWidth": "2px", "borderBottomStyle": "solid", "borderBottomColor": "rgb(0,0,0)"}}]}],
            },
            {"kind": "video", "tag": "video", "src": "missing.mp4", "poster": "", "box": {"x": 100, "y": 560, "w": 200, "h": 110}, "s": {}},
        ],
    }
    rep = aud.audit_single_slide(slide_path, fake_data, preferred_font="Aptos")
    codes = {i["code"] for i in rep["issues"]}
    assert "figure_table_gap_tight" in codes
    assert "video_asset_missing" in codes
    assert "footer_safe_zone" in codes

    # Also verify excessive figure-table gap (>42px) and small font on a wide spacious table
    wide_data = {
        "pptxLayout": "Title and Content",
        "speakerNotes": "Here are the results from our evaluation.",
        "nodes": [
            {
                "kind": "table",
                "box": {"x": 88, "y": 130, "w": 1000, "h": 120},
                "tableStyle": {},
                "cols": [{"w": 500, "text": "A", "s": {"fontSize": "16px", "borderTopWidth": "2px", "borderTopStyle": "solid", "borderTopColor": "rgb(0,0,0)", "borderBottomWidth": "1.5px", "borderBottomStyle": "solid", "borderBottomColor": "rgb(0,0,0)", "fontFamily": "Aptos"}}],
                "rows": [{"h": 40, "cells": [{"text": "1", "s": {"fontSize": "16px", "borderBottomWidth": "2px", "borderBottomStyle": "solid", "borderBottomColor": "rgb(0,0,0)"}}]}],
            },
            {"kind": "node", "tag": "img", "box": {"x": 88, "y": 310, "w": 1000, "h": 280}, "s": {}},
            {"kind": "node", "tag": "div", "box": {"x": 80, "y": 600, "w": 1160, "h": 32}, "s": {"fontSize": "22px", "fontFamily": "Aptos"}, "runs": [{"t": "Text crowding right margin", "s": {"fontSize": "22px"}}]},
        ],
    }
    rep2 = aud.audit_single_slide(slide_path, wide_data, preferred_font="Aptos")
    codes2 = {i["code"] for i in rep2["issues"]}
    assert "figure_table_gap_excessive" in codes2
    assert "table_font_small" in codes2
    assert "right_safe_zone" in codes2

    # Verify table-text overlap and direct-text tinted panel bottom-padding guard
    overflow_data = {
        "pptxLayout": "Title and Content",
        "speakerNotes": "Here we summarize the final impact and validation.",
        "nodes": [
            {
                "kind": "table",
                "box": {"x": 660, "y": 140, "w": 520, "h": 180},
                "tableStyle": {},
                "cols": [{"w": 130, "text": "A", "s": {"fontSize": "18px", "borderTopWidth": "2px", "borderTopStyle": "solid", "borderTopColor": "rgb(0,0,0)", "borderBottomWidth": "1.5px", "borderBottomStyle": "solid", "borderBottomColor": "rgb(0,0,0)", "fontFamily": "Aptos"}} for _ in range(4)],
                "rows": [{"h": 40, "cells": [{"text": "1", "s": {"fontSize": "18px", "borderBottomWidth": "2px", "borderBottomStyle": "solid", "borderBottomColor": "rgb(0,0,0)"}} for _ in range(4)]}],
            },
            {"kind": "node", "tag": "p", "box": {"x": 660, "y": 310, "w": 500, "h": 24}, "s": {"fontSize": "18px", "fontFamily": "Aptos"}, "runs": [{"t": "Overlapping table footnote text", "s": {"fontSize": "18px"}}]},
            {"kind": "node", "tag": "div", "box": {"x": 88, "y": 460, "w": 1080, "h": 92}, "s": {"fontSize": "22px", "fontFamily": "Aptos", "backgroundColor": "rgb(232, 241, 250)", "paddingBottom": "14px"}, "runs": [{"t": "Impact: Defining where invasion begins offers a framework for studying spatially defined mechanisms of progression and therapeutic targets.", "s": {"fontSize": "22px"}}]},
        ],
    }
    rep3 = aud.audit_single_slide(slide_path, overflow_data, preferred_font="Aptos")
    codes3 = {i["code"] for i in rep3["issues"]}
    assert "table_text_overlap" in codes3
    assert "container_text_tight" in codes3




