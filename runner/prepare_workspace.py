"""Generic deterministic workspace preparation for MemSlides Upgrade.

Stage 0 (--stage init):
  - Converts input manuscript (.docx/.pdf/.md) via memslides.tools.document_conversion
  - Runs TemplateAnalyzer + StyleExtractor + ContentPatternExtractor on the user template
  - Writes .template_profile.json, .template_runtime_state.json, design_plan.md,
    research_prompt.md, design_prompt.md

Stage 1.5 (--stage plan):
  - Reads outputs/manuscript.md produced by Stage 1 Researcher
  - Runs upgraded TemplateLayoutPlanner (module tags, speaker notes extraction,
    real image aspect-ratio probing, anti-consecutive-repeat rhythm)
  - Writes asset_manifest.json, page_asset_plan.json, layout_mapping.yaml,
    canonical_layouts.json, page_execution_plan.md, deck_execution_state.json
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import shutil
import sys
from collections import Counter
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))

from memslides.memory.core.template_models import TemplateProfile, TemplateSemanticModel
from memslides.memory.extract.template_analyzer import TemplateAnalyzer
from memslides.memory.extract.template_extractors import ContentPatternExtractor, StyleExtractor
from memslides.memory.inject.template_guide_builder import TemplateGuideBuilder
from memslides.pipelines.generation import (
    _build_page_execution_plan,
    _write_content_asset_manifest,
)
from memslides.runtime.deck_execution_state import initialize_deck_execution_state
from memslides.templates.layout_planner import TemplateLayoutPlanner
from memslides.templates.quality import (
    ADAPTIVE_STRUCTURAL_TEMPLATE,
    STRUCTURAL_TEMPLATE,
    STYLE_REFERENCE,
    assess_template_quality,
)
from memslides.templates.runtime_state import (
    TemplateRuntimeState,
    canonical_layout_names_from_profile,
    save_template_runtime_state,
)
from memslides.tools.deck_runtime import (
    initialize_control_document_tracking,
    initialize_design_plan_tracking,
)
from memslides.tools.document_conversion import _convert_document_to_markdown


def _compile_user_taste_markdown(profile: dict) -> str:
    lines = ["# Active User Taste Profile", ""]
    lines.append("Follow these user preferences in addition to the template design plan:")
    pref_fonts = profile.get("preferred_fonts")
    if isinstance(pref_fonts, dict) and pref_fonts:
        title_f = pref_fonts.get("title") or ""
        body_f = pref_fonts.get("body") or title_f
        override = bool(pref_fonts.get("override_template_font"))
        note = " (OVERRIDE template font — use this font consistently for headings, body, and tables)" if override else ""
        if title_f or body_f:
            lines.append(f"- **Preferred Fonts**: Title=`{title_f}`, Body=`{body_f}`{note}")
    for key, label in (
        ("density", "Content density"),
        ("on_slide_vs_notes", "On-slide vs. Speaker Notes balance"),
        ("narrative_preference", "Narrative preference"),
        ("aesthetic_direction", "Aesthetic direction"),
    ):
        val = profile.get(key)
        if val:
            lines.append(f"- **{label}**: {val}")
    section_hier = profile.get("section_media_hierarchy")
    if isinstance(section_hier, dict) and section_hier:
        lines.append("- **Section-Aware Text vs. Visual Hierarchy**:")
        for k, v in section_hier.items():
            lines.append(f"  - `{k}`: {v}")
    title_style = profile.get("title_style")
    if isinstance(title_style, dict) and title_style:
        lines.append("- **Title style**:")
        for k, v in title_style.items():
            lines.append(f"  - `{k}`: {v}")
    hard_rules = profile.get("hard_rules")
    if isinstance(hard_rules, dict) and hard_rules:
        lines.append("- **Hard rules (enforced during design & audit)**:")
        for k, v in hard_rules.items():
            lines.append(f"  - `{k}`: `{v}`")
    confirmed_dislikes = profile.get("confirmed_dislikes")
    if isinstance(confirmed_dislikes, list) and confirmed_dislikes:
        lines.append("- **DO NOT / Confirmed Dislikes (strictly avoid)**:")
        for item in confirmed_dislikes:
            lines.append(f"  - {item}")
    soft_avoids = profile.get("inferred_soft_avoids")
    if isinstance(soft_avoids, list) and soft_avoids:
        lines.append("- **Soft Avoids (absent from user's liked decks)**:")
        for item in soft_avoids:
            lines.append(f"  - {item}")
    lessons = profile.get("feedback_lessons")
    if isinstance(lessons, list) and lessons:
        lines.append("- **Learned user feedback lessons**:")
        for item in lessons:
            lines.append(f"  - {item}")
    return "\n".join(lines) + "\n"


def _discover_manuscript_in_dir(materials_dir: Path) -> Path:
    doc_exts = (".docx", ".pdf", ".md", ".txt")
    candidates = [
        p
        for p in sorted(materials_dir.iterdir())
        if p.is_file()
        and not p.name.startswith("~$")
        and p.name.lower() != "readme.md"
        and p.suffix.lower() in doc_exts
    ]
    if not candidates:
        raise FileNotFoundError(f"No manuscript document ({', '.join(doc_exts)}) found in {materials_dir}")
    # Prefer .docx/.pdf over .md/.txt if multiple exist
    priority = {".docx": 0, ".pdf": 1, ".md": 2, ".txt": 3}
    candidates.sort(key=lambda p: (priority.get(p.suffix.lower(), 9), p.name.lower()))
    return candidates[0]


def _ingest_user_media(workspace: Path, media_dir: Path | list[Path] | None) -> list[dict]:
    if not media_dir:
        return []
    dirs = [media_dir] if isinstance(media_dir, Path) else list(media_dir)
    valid_dirs = [d.resolve() for d in dirs if d and d.exists() and d.is_dir()]
    if not valid_dirs:
        return []

    dest_dir = workspace / "converted" / "user_media"
    dest_dir.mkdir(parents=True, exist_ok=True)
    captions_map: dict[str, str] = {}
    for d in valid_dirs:
        captions_json = d / "captions.json"
        if captions_json.is_file():
            try:
                loaded = json.loads(captions_json.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    captions_map.update({str(k): str(v) for k, v in loaded.items()})
            except Exception:
                pass

    img_exts = {".png", ".jpg", ".jpeg", ".webp"}
    gif_exts = {".gif"}
    vid_exts = {".mp4", ".mov", ".webm", ".m4v"}
    items: list[dict] = []
    seen_files: set[Path] = set()
    from PIL import Image

    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from preprocess_images import classify_aspect
    from preprocess_videos import preprocess_video_file

    for d in valid_dirs:
        for src in sorted(d.iterdir()):
            if not src.is_file() or src.name.startswith("~$"):
                continue
            rsrc = src.resolve()
            if rsrc in seen_files:
                continue
            ext = src.suffix.lower()
            if ext not in img_exts | gif_exts | vid_exts:
                continue
            seen_files.add(rsrc)
            kind = "video" if ext in vid_exts else ("gif" if ext in gif_exts else "image")
            human_hint = src.stem.replace("_", " ").replace("-", " ").strip()

            if kind == "video":
                dst = dest_dir / src.name
                vinfo = preprocess_video_file(src, dst)
                out_name = vinfo["filename"]
                poster_name = vinfo.get("poster_filename")
                items.append({
                    "filename": out_name,
                    "kind": "video",
                    "source": "user_media",
                    "rel_from_outputs": f"../converted/user_media/{out_name}",
                    "poster_filename": poster_name,
                    "poster_rel_from_outputs": f"../converted/user_media/{poster_name}" if poster_name else None,
                    "orig_width": vinfo.get("orig_width"),
                    "orig_height": vinfo.get("orig_height"),
                    "width": vinfo.get("width"),
                    "height": vinfo.get("height"),
                    "aspect_ratio": vinfo.get("aspect_ratio"),
                    "orientation": vinfo.get("orientation"),
                    "recommended_layout": vinfo.get("recommended_layout"),
                    "duration_sec": vinfo.get("duration_sec"),
                    "cropped_black_bars": vinfo.get("cropped_black_bars", False),
                    "caption_hint": captions_map.get(src.name) or captions_map.get(out_name) or captions_map.get(src.stem) or human_hint,
                })
            else:
                dst = dest_dir / src.name
                shutil.copy2(src, dst)
                w, h = None, None
                try:
                    with Image.open(dst) as im:
                        w, h = im.size
                except Exception:
                    w, h = None, None
                ar, orient, rec_layout = classify_aspect(w, h) if (w and h) else (None, "unknown", "adaptive")
                items.append({
                    "filename": dst.name,
                    "kind": kind,
                    "source": "user_media",
                    "rel_from_outputs": f"../converted/user_media/{dst.name}",
                    "width": w,
                    "height": h,
                    "aspect_ratio": ar,
                    "orientation": orient,
                    "recommended_layout": rec_layout,
                    "caption_hint": captions_map.get(dst.name) or captions_map.get(src.stem) or human_hint,
                })

    (workspace / "converted" / "user_media_manifest.json").write_text(
        json.dumps({"media": items}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return items


def _convert_pdf_with_pymupdf(pdf_path: Path, output_folder: Path) -> dict:
    """General-purpose PyMuPDF fallback when markitdown[pdf] is unavailable.

    On scientific PDFs where multi-panel figures combine tiled raster XObjects
    with vector axes/labels and a `Figure N.` caption, renders the clean cropped
    figure region at 220 DPI (filtering rotated outer-margin publisher download
    watermarks) instead of exploding the figure into unlabeled fragments.
    """
    import re
    import pymupdf

    output_folder.mkdir(parents=True, exist_ok=True)
    images_dir = output_folder / "images"
    images_dir.mkdir(parents=True, exist_ok=True)

    doc = pymupdf.open(str(pdf_path))
    pages_md: list[str] = []
    img_lines: list[str] = []
    seen_xrefs: set[int] = set()
    fig_cap_re = re.compile(r"^(?:Figure|Fig\.?)\s+(\d+)\s*[.:\-–—]?\s+(?!\(Continued\))", re.IGNORECASE)
    try:
        for pno, page in enumerate(doc, 1):
            txt = page.get_text("text").strip()
            if txt:
                pages_md.append(f"<!-- Page {pno} -->\n\n{txt}")

            page_rect = page.rect
            blocks = page.get_text("blocks")
            cap_blocks = []
            header_y1 = 0.0
            for b in blocks:
                bx0, by0, bx1, by1, btxt = b[0], b[1], b[2], b[3], (b[4] or "").strip().replace("\n", " ")
                if by1 <= page_rect.height * 0.075 and len(btxt) < 140:
                    header_y1 = max(header_y1, by1)
                m = fig_cap_re.match(btxt)
                if m and by0 > page_rect.height * 0.25:
                    cap_blocks.append((int(m.group(1)), by0, by1, btxt))

            xobjs = page.get_images(full=True)
            drawings = page.get_drawings()
            rendered_composite = False

            if cap_blocks and (len(xobjs) >= 4 or len(drawings) >= 20):
                cap_blocks.sort(key=lambda c: c[1])
                fig_num, cap_y0, _, _ = cap_blocks[0]
                top_lim = max(header_y1 + 4.0, page_rect.height * 0.055)
                bot_lim = cap_y0 - 4.0
                if bot_lim - top_lim >= 120.0:
                    ux0, uy0, ux1, uy1 = page_rect.width, bot_lim, 0.0, top_lim
                    found_any = False
                    for info in xobjs:
                        for r in page.get_image_rects(info[0]):
                            if r.y1 > top_lim and r.y0 < bot_lim and r.width > 5 and r.height > 5:
                                ux0 = min(ux0, max(0.0, r.x0))
                                uy0 = min(uy0, max(top_lim, r.y0))
                                ux1 = max(ux1, min(page_rect.width, r.x1))
                                uy1 = max(uy1, min(bot_lim, r.y1))
                                found_any = True
                    for b in blocks:
                        bx0, by0, bx1, by1 = b[0], b[1], b[2], b[3]
                        btxt_l = (b[4] or "").strip().lower()
                        if "downloaded from" in btxt_l or (
                            (bx1 - bx0) < 22.0 and (by1 - by0) > 140.0 and (bx0 > page_rect.width * 0.90 or bx1 < page_rect.width * 0.10)
                        ):
                            continue
                        if by0 >= top_lim and by1 <= bot_lim + 2.0:
                            ux0 = min(ux0, max(0.0, bx0))
                            uy0 = min(uy0, max(top_lim, by0))
                            ux1 = max(ux1, min(page_rect.width, bx1))
                            uy1 = max(uy1, min(bot_lim, by1))
                            found_any = True
                    if found_any and (ux1 - ux0) >= 180.0 and (uy1 - uy0) >= 120.0:
                        pad = 6.0
                        clip = pymupdf.Rect(
                            max(0.0, ux0 - pad),
                            max(top_lim, uy0 - pad),
                            min(page_rect.width, ux1 + pad),
                            min(bot_lim, uy1 + pad),
                        )
                        pix = page.get_pixmap(clip=clip, dpi=220, alpha=False)
                        out_img = images_dir / f"pdf_p{pno:02d}_figure{fig_num}.png"
                        pix.save(str(out_img))
                        img_lines.append(f"- {out_img}: {pix.width}x{pix.height}")
                        rendered_composite = True

            if not rendered_composite:
                for info in xobjs:
                    xref = info[0]
                    if xref in seen_xrefs:
                        continue
                    seen_xrefs.add(xref)
                    try:
                        base_img = doc.extract_image(xref)
                        w, h = int(base_img.get("width") or 0), int(base_img.get("height") or 0)
                        if w < 80 or h < 80:
                            continue
                        ext = base_img.get("ext") or "png"
                        out_img = images_dir / f"pdf_p{pno:02d}_{xref}.{ext}"
                        out_img.write_bytes(base_img["image"])
                        img_lines.append(f"- {out_img}: {w}x{h}")
                    except Exception:
                        continue
    finally:
        doc.close()

    md_path = output_folder / f"{pdf_path.stem}.md"
    md_path.write_text("\n\n---\n\n".join(pages_md) + "\n", encoding="utf-8")
    return {
        "success": True,
        "markdown_file": str(md_path),
        "images": f"Found {len(img_lines)} images" + (("\n" + "\n".join(img_lines)) if img_lines else ""),
        "backend_requested": "auto",
        "backend_used": "pymupdf_fallback",
        "fallback_used": True,
        "warnings": [],
    }


async def run_init(
    workspace: Path,
    template_path: Path,
    manuscript_path: Path,
    *,
    media_dir: Path | None = None,
    profile_path_arg: Path | None = None,
) -> None:
    workspace = workspace.resolve()
    workspace.mkdir(parents=True, exist_ok=True)
    (workspace / "outputs").mkdir(parents=True, exist_ok=True)
    (workspace / ".history").mkdir(parents=True, exist_ok=True)
    os.environ["MEMSLIDES_WORKSPACE"] = str(workspace)

    # 0. Optional user taste profile (only active when explicitly provided; neutral otherwise)
    taste_active = False
    if profile_path_arg and profile_path_arg.is_file():
        taste_data = json.loads(profile_path_arg.read_text(encoding="utf-8"))
        (workspace / "user_taste_profile.json").write_text(
            json.dumps(taste_data, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        (workspace / "user_taste_context.md").write_text(
            _compile_user_taste_markdown(taste_data),
            encoding="utf-8",
        )
        taste_active = True

    # 1. Convert manuscript document to Markdown + extracted images
    converted_dir = workspace / "converted" / "source_doc"
    conv_result = await _convert_document_to_markdown(
        file_path=str(manuscript_path.resolve()),
        output_folder=str(converted_dir),
    )
    if (not isinstance(conv_result, dict) or not conv_result.get("success")) and manuscript_path.suffix.lower() == ".pdf":
        conv_result = _convert_pdf_with_pymupdf(manuscript_path.resolve(), converted_dir)
    # Preprocess extracted manuscript images (trim white margins & corner sub-figure labels)
    # and record real post-crop dimensions, aspect ratios, and layout recommendations.
    images_dir = converted_dir / "images"
    extracted_images = []
    if images_dir.exists():
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from preprocess_images import preprocess_directory

        extracted_images = preprocess_directory(
            images_dir,
            rel_prefix="../converted/source_doc/images",
        )

    # Auto-detect sibling media in <manuscript_dir>/ AND <manuscript_dir>/media/ when --media-dir is omitted
    if media_dir:
        media_dirs = [media_dir]
    else:
        mdir = manuscript_path.resolve().parent
        media_dirs = [mdir]
        if (mdir / "media").is_dir():
            media_dirs.append(mdir / "media")
    user_media_items = _ingest_user_media(workspace, media_dirs)
    for item in user_media_items:
        if item["kind"] in {"image", "gif"}:
            extracted_images.append(item)

    (workspace / "converted" / "extracted_images.json").write_text(
        json.dumps({"images": extracted_images}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    # 2. Analyze template via MemSlides official extractors
    template_dir = workspace / ".template_data"
    template_dir.mkdir(parents=True, exist_ok=True)
    dest_pptx = template_dir / "source.pptx"
    shutil.copy2(template_path.resolve(), dest_pptx)

    analyzer = TemplateAnalyzer(workspace=workspace)
    analysis = await analyzer.analyze(str(dest_pptx), output_dir=str(template_dir))

    style_extractor = StyleExtractor()
    design_constraints = await style_extractor.extract(analysis.slides_html, pptx_path=dest_pptx)
    font_names = analysis.font_names or []
    if font_names and design_constraints:
        common_fonts = Counter(font_names).most_common(2)
        if common_fonts and not design_constraints.typography.title_font:
            design_constraints.typography.title_font = common_fonts[0][0]
        if len(common_fonts) > 1 and not design_constraints.typography.body_font:
            design_constraints.typography.body_font = common_fonts[1][0]
        elif common_fonts and not design_constraints.typography.body_font:
            design_constraints.typography.body_font = common_fonts[0][0]

    content_extractor = ContentPatternExtractor(llm=None)
    content_patterns = await content_extractor.extract(
        analysis.slides_html,
        analysis.slides_text,
        analysis.layout_induction,
        pptx_filename=template_path.stem,
    )

    slide_induction = analysis.layout_induction or {}
    layout_count = len([k for k in slide_induction.keys() if k not in ("functional_keys", "language", "layout_capabilities")])

    profile = TemplateProfile(
        name=template_path.stem,
        description=f"Extracted {layout_count} layout patterns from {template_path.stem}",
        template_source=str(dest_pptx),
        slide_count=analysis.slide_count,
        aspect_ratio=analysis.aspect_ratio,
        slide_induction=slide_induction,
        semantic_model=TemplateSemanticModel.from_dict(analysis.semantic_model or {}),
        template_dir=str(template_dir),
        image_stats=analysis.image_stats or {},
        design_constraints=design_constraints,
        content_patterns=content_patterns,
        confidence=0.85,
        user_id="anonymous",
    )
    profile_path = workspace / ".template_profile.json"
    profile_path.write_text(profile.to_json(), encoding="utf-8")

    quality = assess_template_quality(profile)
    quality_path = workspace / ".template_quality.json"
    quality_dict = quality.to_dict() if hasattr(quality, "to_dict") else dict(quality)
    quality_path.write_text(json.dumps(quality_dict, ensure_ascii=False, indent=2), encoding="utf-8")

    mode = str(quality_dict.get("recommended_mode") or ADAPTIVE_STRUCTURAL_TEMPLATE)
    if mode not in {STRUCTURAL_TEMPLATE, ADAPTIVE_STRUCTURAL_TEMPLATE, STYLE_REFERENCE}:
        mode = ADAPTIVE_STRUCTURAL_TEMPLATE

    canonical_names = canonical_layout_names_from_profile(profile)
    runtime_state = TemplateRuntimeState(
        active=True,
        mode=mode,
        selected_template_id=profile.id,
        selected_template_name=profile.name,
        profile_path=str(profile_path),
        quality_path=str(quality_path),
        structure_score=quality_dict.get("structure_score"),
        visual_safety_score=quality_dict.get("visual_safety_score"),
        canonical_layout_names=canonical_names,
        selection_source="explicit_user_template",
    )
    save_template_runtime_state(workspace, runtime_state)

    guide_builder = TemplateGuideBuilder(profile, workspace=workspace)
    design_plan_path = workspace / "design_plan.md"
    guide_builder.generate_design_plan(design_plan_path, mode=mode)
    (workspace / "research_prompt.md").write_text(guide_builder.build_for_research(), encoding="utf-8")
    (workspace / "design_prompt.md").write_text(guide_builder.build_for_design(), encoding="utf-8")

    print(json.dumps({
        "workspace": str(workspace),
        "converted": conv_result,
        "extracted_image_count": len(extracted_images),
        "user_media_count": len(user_media_items),
        "taste_profile_active": taste_active,
        "template_name": profile.name,
        "mode": mode,
        "canonical_layout_count": len(canonical_names),
    }, ensure_ascii=False, indent=2))


def run_plan(workspace: Path, num_pages: int | None) -> None:
    workspace = workspace.resolve()
    os.environ["MEMSLIDES_WORKSPACE"] = str(workspace)
    manuscript_path = workspace / "outputs" / "manuscript.md"
    if not manuscript_path.exists():
        raise FileNotFoundError(f"Missing manuscript: {manuscript_path}")

    profile = TemplateProfile.from_json((workspace / ".template_profile.json").read_text(encoding="utf-8"))
    guide_builder = TemplateGuideBuilder(profile, workspace=workspace)

    class _DummyRuntime:
        def __init__(self, ws: Path):
            self.workspace = ws

    asset_manifest_path = _write_content_asset_manifest(_DummyRuntime(workspace), manuscript_path)
    asset_manifest_payload = json.loads(asset_manifest_path.read_text(encoding="utf-8"))

    manuscript_text = TemplateLayoutPlanner.strip_legacy_layout_mapping(
        manuscript_path.read_text(encoding="utf-8")
    )
    layout_mapping = guide_builder.build_layout_mapping(
        manuscript_content=manuscript_text,
        asset_manifest=asset_manifest_payload,
        page_count_hint=num_pages,
    )

    page_asset_plan_path = workspace / "page_asset_plan.json"
    page_execution_plan_path = workspace / "page_execution_plan.md"
    template_reference_profile_path = workspace / "template_reference_profile.json"
    layout_mapping_path = workspace / "layout_mapping.yaml"

    page_asset_plan_path.write_text(
        json.dumps(layout_mapping.get("page_asset_plan", {}), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    template_reference_profile_path.write_text(
        json.dumps(layout_mapping.get("template_reference_profile", {}), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    TemplateLayoutPlanner(profile).dump_layout_mapping(layout_mapping, layout_mapping_path)
    exec_plan_text = _build_page_execution_plan(layout_mapping, None)
    taste_ctx_path = workspace / "user_taste_context.md"
    if taste_ctx_path.is_file():
        exec_plan_text = taste_ctx_path.read_text(encoding="utf-8").strip() + "\n\n---\n\n" + exec_plan_text
    page_execution_plan_path.write_text(exec_plan_text, encoding="utf-8")

    # Dump canonical layout details for every selected layout
    canonical_details = {}
    from memslides.templates.semantic_access import canonical_layout_views

    views = {v.name: v for v in canonical_layout_views(profile)}
    for s in layout_mapping.get("slides", []) or []:
        lname = s.get("selected_layout", "")
        if lname and lname not in canonical_details and lname in views:
            v = views[lname]
            canonical_details[lname] = {
                "name": v.name,
                "layout_archetype": v.layout_archetype,
                "visual_pattern": v.visual_pattern,
                "slots": [
                    {"name": sl.name, "role": sl.role, "type": sl.type, "geometry": sl.geometry, "capacity_hint": sl.capacity_hint}
                    for sl in getattr(v, "slots", []) or []
                ],
            }
    (workspace / "canonical_layouts.json").write_text(
        json.dumps(canonical_details, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    design_plan_path = workspace / "design_plan.md"
    initialize_design_plan_tracking(
        workspace,
        design_plan_path,
        design_plan_path.read_text(encoding="utf-8"),
        source="template_generated",
        requires_refinement=False,
    )
    initialize_control_document_tracking(
        workspace,
        page_execution_plan_path,
        page_execution_plan_path.read_text(encoding="utf-8"),
        source="template_generated",
        required_for_html_prewrite=True,
    )
    state_path = initialize_deck_execution_state(
        workspace,
        layout_mapping_path,
        expected_slide_count=len(layout_mapping.get("slides", []) or []),
        slide_dir="outputs",
        profile_execution_plan=None,
    )
    print(json.dumps({
        "mapped_slide_count": len(layout_mapping.get("slides", []) or []),
        "layout_mapping": str(layout_mapping_path),
        "page_execution_plan": str(page_execution_plan_path),
        "deck_execution_state": str(state_path),
    }, ensure_ascii=False, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--stage", choices=["init", "plan"], required=True)
    parser.add_argument("--workspace", required=True)
    parser.add_argument("--template", help="Path to template .pptx (required for init)")
    parser.add_argument("--manuscript", help="Path to manuscript file (or omit if --materials-dir is provided)")
    parser.add_argument("--materials-dir", help="Project folder containing the manuscript and optional sibling media/videos (e.g., materials/<project>)")
    parser.add_argument("--media-dir", help="Optional folder of extra user photos/GIFs/videos (auto-detects <manuscript_dir>/ and <manuscript_dir>/media/)")
    parser.add_argument("--profile", help="Optional path to user_taste_profile.json (omitted = neutral baseline)")
    parser.add_argument("--num-pages", type=int, default=None)
    args = parser.parse_args()

    if args.stage == "init":
        if not args.template:
            parser.error("--template is required for --stage init")
        manuscript_p = Path(args.manuscript) if args.manuscript else None
        media_p = Path(args.media_dir) if args.media_dir else None
        if args.materials_dir:
            mat_dir = Path(args.materials_dir).resolve()
            if not mat_dir.is_dir():
                parser.error(f"--materials-dir does not exist: {mat_dir}")
            if manuscript_p is None:
                manuscript_p = _discover_manuscript_in_dir(mat_dir)
        if manuscript_p is None:
            parser.error("Provide --manuscript or --materials-dir for --stage init")
        asyncio.run(
            run_init(
                Path(args.workspace),
                Path(args.template),
                manuscript_p,
                media_dir=media_p,
                profile_path_arg=Path(args.profile) if args.profile else None,
            )
        )
    else:
        run_plan(Path(args.workspace), args.num_pages)


if __name__ == "__main__":
    main()
