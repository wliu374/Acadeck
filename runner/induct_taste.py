"""Contrastive User Taste Inductor from Historical .pptx Decks (liked / disliked / pairs).

Extracts BOTH positive preferences ("what the user likes") AND negative taboos
("what the user dislikes") in a single run from:
  - reference_decks/liked/*.pptx      (or *.pptx at root of --decks-dir)
  - reference_decks/disliked/*.pptx   (optional: decks the user dislikes)
  - reference_decks/pairs/<name>/     (optional: before/draft.pptx -> after/final.pptx pairs)
  - reference_decks/notes.txt         (optional: 1-2 lines of explicit likes/dislikes)

Outputs (into --out-dir, default: memslides_upgrade/taste_profiles/default/):
  - taste_analysis_raw.json   (quantitative metrics, contrastive diffs, pair deltas)
  - user_taste_profile.json   (directly usable with prepare_workspace.py --profile)
  - TASTE_SKILL.md            (human- and agent-readable DO / DO-NOT taste skill)

Usage:
  python memslides_upgrade/runner/induct_taste.py
  python memslides_upgrade/runner/induct_taste.py --decks-dir path/to/decks --with-claude --model opus
"""
from __future__ import annotations

import argparse
import json
import re
import statistics
import subprocess
from collections import Counter
from pathlib import Path
from typing import Any

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DECKS_DIR = REPO_ROOT / "reference_decks"
DEFAULT_OUT_DIR = REPO_ROOT / "taste_profiles" / "default"
CLAUDE_EXE = Path.home() / ".local" / "bin" / "claude.exe"


def _rgb_hex(color_obj: Any) -> str:
    try:
        rgb = color_obj.rgb
        if rgb is not None:
            return f"#{rgb}"
    except Exception:
        pass
    return ""


def _is_neutral_hex(hx: str) -> bool:
    if not hx or len(hx) != 7 or not hx.startswith("#"):
        return True
    r, g, b = int(hx[1:3], 16), int(hx[3:5], 16), int(hx[5:7], 16)
    return max(r, g, b) - min(r, g, b) < 22


def _is_dark_hex(hx: str) -> bool:
    if not hx or len(hx) != 7 or not hx.startswith("#"):
        return False
    r, g, b = int(hx[1:3], 16), int(hx[3:5], 16), int(hx[5:7], 16)
    lum = 0.2126 * r + 0.7152 * g + 0.0722 * b
    return lum < 90


def _pt_to_css_px(pt: float) -> float:
    return round(pt * (96.0 / 72.0), 1)


def _classify_title_style(title: str) -> str:
    t = title.strip()
    if not t:
        return "empty"
    words = t.split()
    if re.search(r"\s[-–—:]\s", t) and len(words) <= 9:
        return "signpost_topic"
    if len(words) <= 4:
        return "signpost_topic"
    if re.search(
        r"\b(is|are|was|were|achieves?|reaches?|shows?|cuts?|reduces?|improves?|outperforms?|enables?|maintains?|exceeds?|beats?|delivers?)\b",
        t,
        flags=re.IGNORECASE,
    ):
        return "assertion_claim"
    return "signpost_topic" if len(words) <= 6 else "descriptive_phrase"


def analyze_single_deck(pptx_path: Path) -> dict[str, Any]:
    prs = Presentation(str(pptx_path))
    slide_w_in = round(prs.slide_width.inches, 3) if prs.slide_width else 13.333
    slide_h_in = round(prs.slide_height.inches, 3) if prs.slide_height else 7.5
    slide_area = max(1.0, slide_w_in * slide_h_in)

    slides_info: list[dict[str, Any]] = []
    title_fonts: Counter[str] = Counter()
    body_fonts: Counter[str] = Counter()
    title_sizes_pt: list[float] = []
    body_sizes_pt: list[float] = []
    accent_colors: Counter[str] = Counter()
    dark_bg_slides = 0
    dark_block_slides = 0
    eyebrow_candidates = 0

    for idx, slide in enumerate(prs.slides, 1):
        try:
            bg_fill = slide.background.fill
            if bg_fill and bg_fill.type is not None:
                if _is_dark_hex(_rgb_hex(bg_fill.fore_color)):
                    dark_bg_slides += 1
        except Exception:
            pass

        text_blocks: list[dict[str, Any]] = []
        img_count = 0
        media_count = 0
        table_count = 0
        box_shape_count = 0
        slide_dark_area = 0.0

        for shp in slide.shapes:
            stype = shp.shape_type
            if stype == MSO_SHAPE_TYPE.PICTURE:
                img_count += 1
            elif stype == MSO_SHAPE_TYPE.MEDIA:
                media_count += 1
            elif stype == MSO_SHAPE_TYPE.AUTO_SHAPE:
                w_in = shp.width.inches if shp.width else 0.0
                h_in = shp.height.inches if shp.height else 0.0
                if w_in >= 1.0 and h_in >= 0.5:
                    box_shape_count += 1
            if getattr(shp, "has_table", False):
                table_count += 1

            try:
                if shp.fill and shp.fill.type is not None:
                    hx = _rgb_hex(shp.fill.fore_color)
                    if hx and not _is_neutral_hex(hx):
                        accent_colors[hx.upper()] += 1
                    if hx and _is_dark_hex(hx):
                        w_in = shp.width.inches if shp.width else 0.0
                        h_in = shp.height.inches if shp.height else 0.0
                        slide_dark_area += w_in * h_in
            except Exception:
                pass

            if not getattr(shp, "has_text_frame", False):
                continue
            raw_txt = " ".join(shp.text_frame.text.split()).strip()
            if not raw_txt:
                continue

            top_pct = (shp.top.inches / slide_h_in) if (shp.top is not None and slide_h_in > 0) else 0.5
            sizes_in_shape: list[float] = []
            fonts_in_shape: list[str] = []
            for p in shp.text_frame.paragraphs:
                for run in p.runs:
                    if not run.text.strip():
                        continue
                    if run.font.size is not None:
                        sizes_in_shape.append(run.font.size.pt)
                    if run.font.name:
                        fonts_in_shape.append(run.font.name)
                    hx = _rgb_hex(run.font.color)
                    if hx and not _is_neutral_hex(hx):
                        accent_colors[hx.upper()] += 1

            max_pt = max(sizes_in_shape) if sizes_in_shape else None
            med_pt = statistics.median(sizes_in_shape) if sizes_in_shape else None
            text_blocks.append({
                "text": raw_txt,
                "words": len(raw_txt.split()),
                "top_pct": round(top_pct, 3),
                "max_pt": max_pt,
                "med_pt": med_pt,
                "fonts": fonts_in_shape,
                "is_upper": raw_txt.isupper() and len(raw_txt) >= 4,
            })

        if slide_dark_area / slide_area >= 0.14:
            dark_block_slides += 1

        content_blocks = [b for b in text_blocks if not (b["top_pct"] > 0.90 and b["words"] <= 6)]
        top_blocks = [b for b in content_blocks if b["top_pct"] <= 0.32 and b["words"] >= 1]
        top_blocks.sort(key=lambda b: (-(b["max_pt"] or 0.0), b["top_pct"]))
        title_block = top_blocks[0] if top_blocks else (content_blocks[0] if content_blocks else None)
        title_text = title_block["text"] if title_block else ""

        if title_block:
            for b in top_blocks:
                if b is title_block:
                    continue
                if b["top_pct"] < title_block["top_pct"] and b["is_upper"] and (b["max_pt"] or 12) <= 14:
                    eyebrow_candidates += 1
                    break
            if title_block["max_pt"]:
                title_sizes_pt.append(title_block["max_pt"])
            for fn in title_block["fonts"]:
                title_fonts[fn] += 1

        body_words = 0
        for b in content_blocks:
            if b is title_block:
                continue
            body_words += b["words"]
            if b["med_pt"] and b["med_pt"] >= 8:
                body_sizes_pt.append(b["med_pt"])
            for fn in b["fonts"]:
                body_fonts[fn] += 1

        notes_text = ""
        if slide.has_notes_slide:
            try:
                notes_text = " ".join(slide.notes_slide.notes_text_frame.text.split()).strip()
            except Exception:
                notes_text = ""

        slides_info.append({
            "slide_n": idx,
            "title": title_text[:120],
            "title_style": _classify_title_style(title_text),
            "on_slide_words": sum(b["words"] for b in content_blocks),
            "body_words": body_words,
            "images": img_count,
            "videos": media_count,
            "tables": table_count,
            "box_shapes": box_shape_count,
            "notes_words": len(notes_text.split()) if notes_text else 0,
        })

    return {
        "deck_name": pptx_path.name,
        "slide_count": len(slides_info),
        "aspect": f"{slide_w_in}x{slide_h_in}in",
        "dark_bg_slides": dark_bg_slides,
        "dark_block_slides": dark_block_slides,
        "eyebrow_slides": eyebrow_candidates,
        "top_title_fonts": title_fonts.most_common(3),
        "top_body_fonts": body_fonts.most_common(3),
        "top_accent_colors": accent_colors.most_common(6),
        "title_sizes_pt": title_sizes_pt,
        "body_sizes_pt": body_sizes_pt,
        "slides": slides_info,
    }


def _aggregate_group(decks: list[dict[str, Any]]) -> dict[str, Any]:
    if not decks:
        return {}
    all_slides = [s for d in decks for s in d["slides"]]
    content = [s for s in all_slides if s["slide_n"] > 1] or all_slides
    n_all = max(1, len(all_slides))
    n_c = max(1, len(content))

    body_words = [s["body_words"] for s in content]
    med_body_words = round(statistics.median(body_words), 1) if body_words else 0.0
    p75_body_words = round(sorted(body_words)[int(len(body_words) * 0.75)], 1) if body_words else 0.0
    med_boxes = round(statistics.median([s["box_shapes"] for s in content]), 1) if content else 0.0

    notes_slides = [s for s in content if s["notes_words"] > 0]
    notes_rate = round(len(notes_slides) / n_c, 2)
    med_notes_words = round(statistics.median([s["notes_words"] for s in notes_slides]), 1) if notes_slides else 0.0

    all_body_pts = [pt for d in decks for pt in d["body_sizes_pt"]]
    all_title_pts = [pt for d in decks for pt in d["title_sizes_pt"]]
    body_p25_px = round(_pt_to_css_px(sorted(all_body_pts)[max(0, int(len(all_body_pts) * 0.25) - 1)]), 1) if all_body_pts else 18.0
    med_title_px = round(_pt_to_css_px(statistics.median(all_title_pts)), 1) if all_title_pts else 36.0

    dark_rate = round(sum(max(d["dark_bg_slides"], d["dark_block_slides"]) for d in decks) / n_all, 2)
    eyebrow_rate = round(sum(d["eyebrow_slides"] for d in decks) / n_all, 2)

    title_counts = Counter(s["title_style"] for s in content)
    dominant_title = title_counts.most_common(1)[0][0] if title_counts else "signpost_topic"

    return {
        "decks": [d["deck_name"] for d in decks],
        "slide_count": len(all_slides),
        "median_body_words": med_body_words,
        "p75_body_words": p75_body_words,
        "median_box_shapes": med_boxes,
        "notes_rate": notes_rate,
        "median_notes_words": med_notes_words,
        "body_p25_px": body_p25_px,
        "median_title_px": med_title_px,
        "dark_slab_rate": dark_rate,
        "eyebrow_rate": eyebrow_rate,
        "image_rate": round(sum(1 for s in content if s["images"] > 0) / n_c, 2),
        "video_rate": round(sum(1 for s in content if s["videos"] > 0) / n_c, 2),
        "table_rate": round(sum(1 for s in content if s["tables"] > 0) / n_c, 2),
        "dominant_title_style": dominant_title,
        "title_style_distribution": dict(title_counts),
    }


def _discover_inputs(decks_dir: Path) -> tuple[list[Path], list[Path], list[tuple[str, Path, Path]], str]:
    liked: list[Path] = []
    disliked: list[Path] = []
    pairs: list[tuple[str, Path, Path]] = []

    liked_dir = decks_dir / "liked"
    disliked_dir = decks_dir / "disliked"
    pairs_dir = decks_dir / "pairs"

    if liked_dir.is_dir():
        liked.extend(sorted(p for p in liked_dir.glob("*.pptx") if not p.name.startswith("~$")))
    # Backward compatibility: any .pptx placed directly in reference_decks/ counts as liked
    liked.extend(sorted(p for p in decks_dir.glob("*.pptx") if not p.name.startswith("~$")))

    if disliked_dir.is_dir():
        disliked.extend(sorted(p for p in disliked_dir.glob("*.pptx") if not p.name.startswith("~$")))

    if pairs_dir.is_dir():
        for sub in sorted(p for p in pairs_dir.iterdir() if p.is_dir()):
            pts = sorted(p for p in sub.glob("*.pptx") if not p.name.startswith("~$"))
            if len(pts) < 2:
                continue
            before = next((p for p in pts if re.search(r"before|draft|old|v1|init", p.stem, re.I)), pts[0])
            after = next((p for p in pts if p != before and re.search(r"after|final|new|v2|revised", p.stem, re.I)), None)
            if after is None:
                after = next(p for p in pts if p != before)
            pairs.append((sub.name, before, after))

    notes_txt = ""
    notes_file = decks_dir / "notes.txt"
    if notes_file.is_file():
        notes_txt = notes_file.read_text(encoding="utf-8", errors="ignore").strip()

    return liked, disliked, pairs, notes_txt


def _compute_pair_deltas(pair_analyses: list[tuple[str, dict[str, Any], dict[str, Any]]]) -> list[dict[str, Any]]:
    deltas = []
    for name, before_d, after_d in pair_analyses:
        b = _aggregate_group([before_d])
        a = _aggregate_group([after_d])
        changes = []
        if a["median_body_words"] <= b["median_body_words"] - 10:
            changes.append(
                f"Cut median on-slide body words from {b['median_body_words']} down to {a['median_body_words']} (prefers cleaner, less text-heavy slides)."
            )
        elif a["median_body_words"] >= b["median_body_words"] + 12:
            changes.append(
                f"Increased median on-slide body words from {b['median_body_words']} to {a['median_body_words']} (prefers more self-contained slides)."
            )
        if a["notes_rate"] >= b["notes_rate"] + 0.25 or a["median_notes_words"] >= b["median_notes_words"] + 25:
            changes.append(
                f"Moved narrative detail into Speaker Notes (notes coverage {int(b['notes_rate']*100)}% -> {int(a['notes_rate']*100)}%, median {b['median_notes_words']} -> {a['median_notes_words']} words)."
            )
        if b["eyebrow_rate"] > 0.1 and a["eyebrow_rate"] == 0:
            changes.append("Removed top uppercase eyebrow/kicker labels completely.")
        if b["dark_slab_rate"] >= a["dark_slab_rate"] + 0.2:
            changes.append(
                f"Removed heavy dark backgrounds/slabs ({int(b['dark_slab_rate']*100)}% -> {int(a['dark_slab_rate']*100)}%)."
            )
        if a["body_p25_px"] >= b["body_p25_px"] + 2.0:
            changes.append(f"Increased minimum body typography from {b['body_p25_px']}px to {a['body_p25_px']}px.")
        if b["median_box_shapes"] >= a["median_box_shapes"] + 2.0:
            changes.append(
                f"Reduced rectangular box clutter ({b['median_box_shapes']} -> {a['median_box_shapes']} boxes/slide)."
            )
        if b["dominant_title_style"] != a["dominant_title_style"]:
            changes.append(
                f"Shifted dominant title style from `{b['dominant_title_style']}` to `{a['dominant_title_style']}`."
            )
        deltas.append({
            "pair": name,
            "before_deck": before_d["deck_name"],
            "after_deck": after_d["deck_name"],
            "before_metrics": b,
            "after_metrics": a,
            "inferred_revision_signals": changes,
        })
    return deltas


def synthesize_contrastive_profile(
    liked_analyses: list[dict[str, Any]],
    disliked_analyses: list[dict[str, Any]],
    pair_analyses: list[tuple[str, dict[str, Any], dict[str, Any]]],
    user_notes: str,
    user_id: str,
) -> tuple[dict[str, Any], dict[str, Any]]:
    # Include `after` decks from pairs as positive evidence, and `before` decks as negative contrast
    pos_decks = list(liked_analyses) + [a for _, _, a in pair_analyses]
    neg_decks = list(disliked_analyses) + [b for _, b, _ in pair_analyses]

    pos = _aggregate_group(pos_decks)
    neg = _aggregate_group(neg_decks)
    pair_deltas = _compute_pair_deltas(pair_analyses)

    med_body_words = pos.get("median_body_words", 30.0)
    if med_body_words <= 32:
        density = "low"
    elif med_body_words <= 65:
        density = "medium"
    else:
        density = "high"

    min_body_px = max(16, min(22, int(round(pos.get("body_p25_px", 18.0)))))
    med_title_px = int(round(pos.get("median_title_px", 36.0)))
    notes_rate = pos.get("notes_rate", 0.0)
    med_notes_words = pos.get("median_notes_words", 0.0)
    dominant_title = pos.get("dominant_title_style", "signpost_topic")

    # Interleaved objective/result detection on positive decks
    interleaved_hits = 0
    for d in pos_decks:
        seen_result = False
        for s in d["slides"]:
            tl = s["title"].lower()
            if "result" in tl:
                seen_result = True
            elif seen_result and any(k in tl for k in ("objective", "method", "system", "model", "setup", "architecture")):
                interleaved_hits += 1
                break

    # Collect positive fonts & accents
    accent_counter: Counter[str] = Counter()
    title_font_counter: Counter[str] = Counter()
    body_font_counter: Counter[str] = Counter()
    for d in pos_decks:
        for hx, cnt in d["top_accent_colors"]:
            accent_counter[hx] += cnt
        for fn, cnt in d["top_title_fonts"]:
            title_font_counter[fn] += cnt
        for fn, cnt in d["top_body_fonts"]:
            body_font_counter[fn] += cnt

    # Contrastive NEGATIVE extraction: distinguish confirmed dislikes vs. soft baseline avoids
    confirmed_dislikes: list[str] = []
    inferred_soft_avoids: list[str] = []
    avoid_boxy = False
    no_eyebrow = pos.get("eyebrow_rate", 0.0) == 0.0
    no_dark_blocks = pos.get("dark_slab_rate", 0.0) <= 0.15

    if neg:
        if neg["median_body_words"] >= pos["median_body_words"] + 14:
            confirmed_dislikes.append(
                f"Overcrowded text slides: disliked/draft decks averaged {neg['median_body_words']} body words/slide vs. {pos['median_body_words']} in liked decks."
            )
        if neg["eyebrow_rate"] > 0.1 and pos["eyebrow_rate"] == 0.0:
            no_eyebrow = True
            confirmed_dislikes.append(
                "Top uppercase eyebrow/kicker labels above titles (present in disliked/draft decks, absent in all liked decks)."
            )
        if neg["dark_slab_rate"] >= pos["dark_slab_rate"] + 0.2:
            no_dark_blocks = True
            confirmed_dislikes.append(
                f"Heavy dark backgrounds or black slab blocks ({int(neg['dark_slab_rate']*100)}% of disliked slides vs. {int(pos['dark_slab_rate']*100)}% of liked slides)."
            )
        if neg["body_p25_px"] <= pos["body_p25_px"] - 2.0:
            confirmed_dislikes.append(
                f"Undersized body text ({neg['body_p25_px']}px in disliked decks vs. >= {min_body_px}px in liked decks)."
            )
        if neg["median_box_shapes"] >= pos["median_box_shapes"] + 2.0:
            avoid_boxy = True
            confirmed_dislikes.append(
                f"Boxy card clutter ({neg['median_box_shapes']} box shapes/slide in disliked decks vs. {pos['median_box_shapes']} in liked decks)."
            )
        if neg["dominant_title_style"] != pos["dominant_title_style"]:
            confirmed_dislikes.append(
                f"Mismatched title framing: disliked decks relied on `{neg['dominant_title_style']}`, whereas liked decks prefer `{pos['dominant_title_style']}`."
            )
        if pos["notes_rate"] >= neg["notes_rate"] + 0.3:
            confirmed_dislikes.append(
                "Dumping spoken explanations onto the slide without Speaker Notes (liked decks move spoken detail into Speaker Notes)."
            )
    else:
        # Positive-only fallback: compare against common AI slide defaults as soft avoids
        if no_eyebrow:
            inferred_soft_avoids.append(
                "Small uppercase eyebrow/kicker tags above titles (0% occurrence across uploaded decks; common in generic AI slides)."
            )
        if no_dark_blocks:
            inferred_soft_avoids.append(
                "Heavy dark/black slab backgrounds (rare/absent across uploaded decks; keep palette bright and high-contrast)."
            )
        if density == "low":
            inferred_soft_avoids.append(
                f"Dense paragraph bullets (> {int(pos.get('p75_body_words', 45))} body words/slide)."
            )

    for delta in pair_deltas:
        for sig in delta["inferred_revision_signals"]:
            if sig not in confirmed_dislikes:
                confirmed_dislikes.append(f"[From pair `{delta['pair']}`] {sig}")

    if user_notes:
        for line in user_notes.splitlines():
            clean = line.strip().lstrip("-*• ").strip()
            if clean:
                confirmed_dislikes.append(f"[Explicit user note] {clean}")

    if notes_rate >= 0.45:
        on_slide_vs_notes = (
            f"Strong dual-track presenter (Speaker Notes on {int(notes_rate * 100)}% of liked slides, "
            f"median ~{int(med_notes_words)} spoken words/slide vs. ~{int(med_body_words)} body words on slide). "
            "Keep slides visual and concise; place context, caveats, and transitions in Speaker Notes."
        )
    else:
        on_slide_vs_notes = (
            f"Median ~{int(med_body_words)} body words/slide. Keep slides scannable and pair with concise complementary Speaker Notes."
        )

    if dominant_title == "signpost_topic":
        title_style_obj = {
            "method_and_workflow_slides": "clear functional/signpost title (e.g., 'Objective / Section – Specific Topic')",
            "result_and_conclusion_slides": "clear section signpost paired with the key outcome (e.g., 'Results – Key Metric')",
        }
    else:
        title_style_obj = {
            "method_and_workflow_slides": "clear functional title naming the core mechanism",
            "result_and_conclusion_slides": "assertion/takeaway headline stating the key finding directly",
        }

    narrative_pref = (
        "Interleave each Objective/Method directly with its corresponding Results for immediate payoff before moving to the next objective."
        if interleaved_hits > 0
        else "Explain motivation and working principle before listing component/implementation details, and tie Results back to opening Objectives."
    )

    aesthetic_dir = (
        "bright, high-contrast light canvas with clean open visual hierarchy and projection legibility"
        if no_dark_blocks
        else "balanced contrast palette matching historical deck polarity"
    )

    lessons = [
        f"Target {density} on-slide text density (~{int(med_body_words)} median body words per content slide).",
        f"Keep body text >= {min_body_px}px and titles around {med_title_px}px.",
    ]
    if pos.get("video_rate", 0.0) >= 0.08:
        lessons.append("Presenter uses real videos/demos on hook, workflow, and closing slides — embed user media when available.")
    if pos.get("table_rate", 0.0) >= 0.15:
        lessons.append("Presenter favors clean quantitative tables for parameters and experimental results.")

    profile = {
        "user_id": user_id,
        "source_decks": {
            "liked": [d["deck_name"] for d in liked_analyses],
            "disliked": [d["deck_name"] for d in disliked_analyses],
            "pairs": [name for name, _, _ in pair_analyses],
        },
        "density": density,
        "on_slide_vs_notes": on_slide_vs_notes,
        "title_style": title_style_obj,
        "narrative_preference": narrative_pref,
        "aesthetic_direction": aesthetic_dir,
        "preferred_palette_hints": [hx for hx, _ in accent_counter.most_common(5)],
        "preferred_fonts": {
            "title": title_font_counter.most_common(1)[0][0] if title_font_counter else "",
            "body": body_font_counter.most_common(1)[0][0] if body_font_counter else "",
        },
        "hard_rules": {
            "no_eyebrow_kicker": no_eyebrow,
            "no_heavy_dark_blocks": no_dark_blocks,
            "avoid_boxy_card_clutter": avoid_boxy,
            "min_body_font_px": min_body_px,
            "no_consecutive_layout_repeats": True,
            "never_shrink_key_result_figures": True,
        },
        "confirmed_dislikes": confirmed_dislikes,
        "inferred_soft_avoids": inferred_soft_avoids,
        "feedback_lessons": lessons,
    }

    summary = {
        "positive_summary": pos,
        "negative_summary": neg,
        "pair_deltas": pair_deltas,
        "has_explicit_negatives": bool(neg_decks or user_notes),
        "interleaved_method_result_decks": interleaved_hits,
    }
    return profile, summary


def render_taste_skill_md(profile: dict[str, Any], summary: dict[str, Any]) -> str:
    src = profile.get("source_decks", {})
    pos = summary.get("positive_summary", {})
    lines = [
        f"# Personal Presentation Taste Skill ({profile.get('user_id', 'default')})",
        "",
        f"> Inducted from liked={len(src.get('liked', []))}, disliked={len(src.get('disliked', []))}, "
        f"before->after pairs={len(src.get('pairs', []))}.",
        "",
        "## 1. DO — What the User Likes (Positive Preferences)",
        f"- **Target Density**: `{profile.get('density')}` (liked median: {pos.get('median_body_words', '?')} body words/slide)",
        f"- **On-Slide vs. Speaker Notes**: {profile.get('on_slide_vs_notes')}",
        f"- **Narrative Flow**: {profile.get('narrative_preference')}",
        f"- **Method / Workflow Titles**: {profile.get('title_style', {}).get('method_and_workflow_slides', '')}",
        f"- **Result / Conclusion Titles**: {profile.get('title_style', {}).get('result_and_conclusion_slides', '')}",
        f"- **Aesthetic Direction**: {profile.get('aesthetic_direction')}",
        f"- **Preferred Fonts**: Title `{profile.get('preferred_fonts', {}).get('title') or 'template default'}` · Body `{profile.get('preferred_fonts', {}).get('body') or 'template default'}`",
        "",
        "## 2. DO NOT — Confirmed Dislikes & Revision Taboos (Negative Signals)",
    ]
    confirmed = profile.get("confirmed_dislikes") or []
    if confirmed:
        for item in confirmed:
            lines.append(f"- **AVOID**: {item}")
    else:
        lines.append("- *(No explicit `disliked/` decks or `pairs/` uploaded yet — see Soft Avoids below.)*")

    soft = profile.get("inferred_soft_avoids") or []
    if soft:
        lines.extend(["", "## 3. Inferred Soft Avoids (Absent in Liked Decks vs. AI Baseline)"])
        for item in soft:
            lines.append(f"- {item}")

    lines.extend(["", "## 4. Hard Rules (Enforced Automatically in `inspect_slide`)"])
    for k, v in (profile.get("hard_rules") or {}).items():
        lines.append(f"- `{k}`: `{v}`")

    lines.extend(["", "## 5. Synthesized Taste Lessons"])
    for lesson in profile.get("feedback_lessons") or []:
        lines.append(f"- {lesson}")
    return "\n".join(lines) + "\n"


def refine_with_claude(raw_payload: dict[str, Any], profile: dict[str, Any], model: str) -> dict[str, Any]:
    if not CLAUDE_EXE.exists():
        print(f"Claude CLI not found at {CLAUDE_EXE}; skipping --with-claude refinement.")
        return profile
    prompt = (
        "You are analyzing contrastive presentation metrics and slide outlines from a user's liked decks, "
        "disliked decks, and before->after revision pairs.\n"
        "Refine the draft JSON taste profile below so `narrative_preference`, `title_style`, `on_slide_vs_notes`, "
        "`aesthetic_direction`, `confirmed_dislikes`, and `feedback_lessons` capture both what the user likes "
        "and what they explicitly avoid.\n"
        "Keep the exact JSON schema and return ONLY a valid JSON object (no markdown fences).\n\n"
        "=== CONTRASTIVE DECKS ANALYSIS ===\n"
        + json.dumps(raw_payload, ensure_ascii=False, indent=2)[:18000]
        + "\n\n=== DRAFT PROFILE ===\n"
        + json.dumps(profile, ensure_ascii=False, indent=2)
    )
    proc = subprocess.run(
        [str(CLAUDE_EXE), "-p", "--model", model, "--output-format", "text"],
        input=prompt,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=180,
    )
    if proc.returncode != 0 or not proc.stdout.strip():
        print("Claude refinement failed; keeping deterministic profile.")
        return profile
    m = re.search(r"\{.*\}", proc.stdout.strip(), flags=re.DOTALL)
    if not m:
        return profile
    try:
        refined = json.loads(m.group(0))
        if isinstance(refined, dict) and "hard_rules" in refined:
            return refined
    except Exception:
        pass
    return profile


def main() -> None:
    parser = argparse.ArgumentParser(description="Induct contrastive user taste profile & skill from historical .pptx decks.")
    parser.add_argument("--decks-dir", default=str(DEFAULT_DECKS_DIR), help="Root folder containing liked/, disliked/, pairs/")
    parser.add_argument("--out-dir", default=str(DEFAULT_OUT_DIR), help="Output folder for taste profile & skill")
    parser.add_argument("--user-id", default="default", help="Identifier for the user profile")
    parser.add_argument("--with-claude", action="store_true", help="Use Claude CLI to refine qualitative taste lessons")
    parser.add_argument("--model", default="opus", help="Claude model when --with-claude is set")
    args = parser.parse_args()

    decks_dir = Path(args.decks_dir).resolve()
    out_dir = Path(args.out_dir).resolve()
    liked_files, disliked_files, pair_files, user_notes = _discover_inputs(decks_dir)
    if not liked_files and not pair_files:
        raise SystemExit(
            f"No positive .pptx files found in {decks_dir} (put liked decks in liked/ or before->after pairs in pairs/<name>/)."
        )

    liked_analyses = [analyze_single_deck(p) for p in liked_files]
    disliked_analyses = [analyze_single_deck(p) for p in disliked_files]
    pair_analyses = [(name, analyze_single_deck(b), analyze_single_deck(a)) for name, b, a in pair_files]

    profile, summary = synthesize_contrastive_profile(
        liked_analyses, disliked_analyses, pair_analyses, user_notes, user_id=args.user_id
    )
    raw_payload = {
        "summary": summary,
        "liked_decks": liked_analyses,
        "disliked_decks": disliked_analyses,
        "pairs": [{"pair": n, "before": b, "after": a} for n, b, a in pair_analyses],
        "user_notes": user_notes,
    }

    if args.with_claude:
        profile = refine_with_claude(raw_payload, profile, model=args.model)

    out_dir.mkdir(parents=True, exist_ok=True)
    raw_path = out_dir / "taste_analysis_raw.json"
    prof_path = out_dir / "user_taste_profile.json"
    skill_path = out_dir / "TASTE_SKILL.md"

    raw_path.write_text(json.dumps(raw_payload, ensure_ascii=False, indent=2), encoding="utf-8")
    prof_path.write_text(json.dumps(profile, ensure_ascii=False, indent=2), encoding="utf-8")
    skill_path.write_text(render_taste_skill_md(profile, summary), encoding="utf-8")

    print(json.dumps({
        "liked_count": len(liked_files),
        "disliked_count": len(disliked_files),
        "pair_count": len(pair_files),
        "density": profile["density"],
        "confirmed_dislikes_count": len(profile.get("confirmed_dislikes", [])),
        "hard_rules": profile["hard_rules"],
        "user_taste_profile": str(prof_path),
        "taste_skill": str(skill_path),
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
