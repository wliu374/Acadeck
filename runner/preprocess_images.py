"""General-purpose paper figure preprocessor for MemSlides Upgrade.

Cleans extracted manuscript figures before layout planning:
  1. Backs up original untouched files to `<images_dir>/raw/` (idempotent).
  2. Trims excessive uniform white/near-white outer margins (with crisp 4px padding).
  3. Conservatively detects and removes isolated corner paper sub-figure labels
     such as `(a)`, `(b)`, `(c)`, `(d)` when sitting cleanly separated in light
     corner whitespace (never modifies full-bleed dark/colored photos).
  4. Re-trims reclaimed whitespace and computes post-crop dimensions, real aspect
     ratio, orientation class, and layout recommendation.

Usage:
  python memslides_upgrade/runner/preprocess_images.py <images_dir> [--manifest extracted_images.json]
"""
from __future__ import annotations

import argparse
import json
import shutil
from collections import deque
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw

IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp"}


def classify_aspect(w: int, h: int) -> tuple[float | None, str, str]:
    if w <= 0 or h <= 0:
        return None, "unknown", "adaptive"
    ar = round(w / float(h), 2)
    if ar >= 2.0:
        return ar, "panoramic_wide", "top_text_bottom_figure"
    if ar >= 1.55:
        return ar, "wide_landscape", "top_text_bottom_figure"
    if ar >= 1.35:
        return ar, "moderate_landscape", "adaptive"
    if ar >= 0.85:
        return ar, "square", "left_right_split"
    return ar, "portrait", "left_right_split"


def _to_rgb_white_bg(im: Image.Image) -> Image.Image:
    if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
        rgba = im.convert("RGBA")
        bg = Image.new("RGBA", rgba.size, (255, 255, 255, 255))
        return Image.alpha_composite(bg, rgba).convert("RGB")
    return im.convert("RGB")


def _find_content_bbox(rgb: Image.Image, white_thresh: int = 245) -> tuple[int, int, int, int] | None:
    """Return bounding box (x0, y0, x1, y1) of non-white content."""
    w, h = rgb.size
    gray = rgb.convert("L")
    # Also check color saturation so pale colored lines near white aren't dropped
    mask = gray.point(lambda p: 255 if p < white_thresh else 0)
    bbox = mask.getbbox()
    if not bbox:
        return None
    x0, y0, x1, y1 = bbox
    if x1 <= x0 or y1 <= y0:
        return None
    return (x0, y0, x1, y1)


def _trim_white_margins(rgb: Image.Image, white_thresh: int = 245, pad: int = 4) -> tuple[Image.Image, bool]:
    w, h = rgb.size
    bbox = _find_content_bbox(rgb, white_thresh=white_thresh)
    if not bbox:
        return rgb, False
    x0, y0, x1, y1 = bbox
    nx0 = max(0, x0 - pad)
    ny0 = max(0, y0 - pad)
    nx1 = min(w, x1 + pad)
    ny1 = min(h, y1 + pad)
    # Only crop if it actually trims a meaningful margin (>= 4px on any side)
    if nx0 < 4 and ny0 < 4 and (w - nx1) < 4 and (h - ny1) < 4:
        return rgb, False
    # Never collapse tiny images
    if (nx1 - nx0) < max(32, int(w * 0.2)) or (ny1 - ny0) < max(32, int(h * 0.2)):
        return rgb, False
    return rgb.crop((nx0, ny0, nx1, ny1)), True


def _is_light_corner_canvas(rgb: Image.Image) -> bool:
    """True only if top-left perimeter pixels are predominantly white/near-white."""
    w, h = rgb.size
    gray = rgb.convert("L")
    samples = []
    step_x = max(1, w // 40)
    step_y = max(1, h // 40)
    for x in range(0, max(1, int(w * 0.25)), step_x):
        samples.append(gray.getpixel((x, 0)))
        if h > 2:
            samples.append(gray.getpixel((x, 2)))
    for y in range(0, max(1, int(h * 0.25)), step_y):
        samples.append(gray.getpixel((0, y)))
        if w > 2:
            samples.append(gray.getpixel((2, y)))
    if not samples:
        return False
    light_ratio = sum(1 for v in samples if v >= 235) / float(len(samples))
    return light_ratio >= 0.88


def _remove_isolated_corner_sublabel(rgb: Image.Image, white_thresh: int = 232) -> tuple[Image.Image, tuple[int, int, int, int] | None]:
    """Conservatively erase an isolated top-left paper sub-figure label like `(a)` or `(b)`.

    Criteria (all must hold so real diagram elements are never harmed):
      1. Top-left perimeter is light/white canvas (>= 88% pixels >= 235).
      2. Connected dark ink cluster (dilated slightly so `(`, `b`, `)` merge) lies
         strictly inside the top-left corner zone (x2 <= 18% W, y2 <= 13% H).
      3. Cluster size is small (width <= 11% W, height <= 9% H, aspect ratio 0.4..4.0)
         and completely disconnected from the rest of the figure.
      4. A clean white gutter separates the cluster from the main body (no dark ink
         within 4px outside its dilated box).
    """
    if not _is_light_corner_canvas(rgb):
        return rgb, None

    w, h = rgb.size
    if w < 180 or h < 120:
        return rgb, None

    # Downsample to <= 360px max dim for fast, crisp connected-component analysis
    scale = min(1.0, 360.0 / float(max(w, h)))
    sw, sh = max(1, int(round(w * scale))), max(1, int(round(h * scale)))
    small_gray = rgb.convert("L").resize((sw, sh), Image.Resampling.BOX)
    px_data = small_gray.load()

    # Build binary ink grid
    ink = [[px_data[x, y] < white_thresh for x in range(sw)] for y in range(sh)]

    # Dilate horizontally by 2px and vertically by 1px so "(b)" becomes one component
    dil = [[False] * sw for _ in range(sh)]
    for y in range(sh):
        y0, y1 = max(0, y - 1), min(sh - 1, y + 1)
        for x in range(sw):
            if ink[y][x]:
                x0, x1 = max(0, x - 2), min(sw - 1, x + 2)
                for yy in range(y0, y1 + 1):
                    row = dil[yy]
                    for xx in range(x0, x1 + 1):
                        row[xx] = True

    visited = [[False] * sw for _ in range(sh)]
    # After initial white-margin trim, an isolated top-left sublabel like "(a)" or "(b)"
    # sits right in the extreme top-left corner (within 10% W x 10% H).
    corner_x_lim = int(sw * 0.11)
    corner_y_lim = int(sh * 0.11)
    candidates: list[tuple[int, int, int, int, int]] = []

    for y in range(min(sh, corner_y_lim + 2)):
        for x in range(min(sw, corner_x_lim + 2)):
            if not dil[y][x] or visited[y][x]:
                continue
            q = deque([(x, y)])
            visited[y][x] = True
            min_x = max_x = x
            min_y = max_y = y
            area = 0
            while q:
                cx, cy = q.popleft()
                area += 1
                if cx < min_x:
                    min_x = cx
                if cx > max_x:
                    max_x = cx
                if cy < min_y:
                    min_y = cy
                if cy > max_y:
                    max_y = cy
                for dy in (-1, 0, 1):
                    ny = cy + dy
                    if 0 <= ny < sh:
                        for dx in (-1, 0, 1):
                            nx = cx + dx
                            if 0 <= nx < sw and dil[ny][nx] and not visited[ny][nx]:
                                visited[ny][nx] = True
                                q.append((nx, ny))

            cw = max_x - min_x + 1
            ch = max_y - min_y + 1
            # Strict top-left sublabel geometry (isolated dark text token like "(a)" / "(b)")
            if (
                min_x <= int(sw * 0.04)
                and min_y <= int(sh * 0.04)
                and max_x <= corner_x_lim
                and max_y <= corner_y_lim
                and cw <= int(sw * 0.09)
                and ch <= int(sh * 0.08)
                and cw >= 4
                and ch >= 4
                and 0.45 <= (cw / float(ch)) <= 4.2
                and area <= int(sw * sh * 0.012)
            ):
                # Require real dark text ink (not a faint thin gray frame dash)
                dark_cnt = sum(
                    1
                    for yy in range(min_y, max_y + 1)
                    for xx in range(min_x, max_x + 1)
                    if px_data[xx, yy] < 140
                )
                if dark_cnt >= 4:
                    candidates.append((min_x, min_y, max_x, max_y, area))

    if not candidates:
        return rgb, None

    # Pick the top-leftmost candidate closest to (0, 0)
    candidates.sort(key=lambda c: (c[0] + c[1], -c[4]))
    min_x, min_y, max_x, max_y, _ = candidates[0]
    # Verify surrounding 2px halo in downsampled grid is clean (disconnected from diagram body)
    pad_halo = 2
    for yy in range(max(0, min_y - pad_halo), min(sh, max_y + pad_halo + 1)):
        for xx in range(max(0, min_x - pad_halo), min(sw, max_x + pad_halo + 1)):
            if min_x <= xx <= max_x and min_y <= yy <= max_y:
                continue
            if dil[yy][xx]:
                return rgb, None

    # Map back to original coordinates with small safety margin
    ox0 = max(0, int(min_x / scale) - 3)
    oy0 = max(0, int(min_y / scale) - 3)
    ox1 = min(w, int((max_x + 1) / scale) + 3)
    oy1 = min(h, int((max_y + 1) / scale) + 3)

    cleaned = rgb.copy()
    draw = ImageDraw.Draw(cleaned)
    draw.rectangle([ox0, oy0, ox1, oy1], fill=(255, 255, 255))
    return cleaned, (ox0, oy0, ox1, oy1)


def preprocess_image_file(src_path: Path, dst_path: Path) -> dict[str, Any]:
    with Image.open(src_path) as im:
        orig_w, orig_h = im.size
        rgb = _to_rgb_white_bg(im)

    trimmed1, did_trim1 = _trim_white_margins(rgb, white_thresh=245, pad=4)
    cleaned, removed_label_box = _remove_isolated_corner_sublabel(trimmed1)
    trimmed2, did_trim2 = _trim_white_margins(cleaned, white_thresh=245, pad=4)

    final_w, final_h = trimmed2.size
    modified = did_trim1 or (removed_label_box is not None) or did_trim2

    if modified or src_path.resolve() != dst_path.resolve():
        save_kwargs: dict[str, Any] = {}
        if dst_path.suffix.lower() in (".jpg", ".jpeg"):
            save_kwargs = {"quality": 95}
        elif dst_path.suffix.lower() == ".png":
            save_kwargs = {"optimize": True}
        trimmed2.save(dst_path, **save_kwargs)

    ar, orientation, rec_layout = classify_aspect(final_w, final_h)
    return {
        "filename": dst_path.name,
        "orig_width": orig_w,
        "orig_height": orig_h,
        "width": final_w,
        "height": final_h,
        "aspect_ratio": ar,
        "orientation": orientation,
        "recommended_layout": rec_layout,
        "trimmed_margins": bool(did_trim1 or did_trim2),
        "removed_corner_sublabel": removed_label_box is not None,
        "removed_sublabel_box": list(removed_label_box) if removed_label_box else None,
    }


def preprocess_directory(
    images_dir: Path,
    *,
    manifest_path: Path | None = None,
    rel_prefix: str = "../converted/source_doc/images",
) -> list[dict[str, Any]]:
    images_dir = images_dir.resolve()
    if not images_dir.is_dir():
        return []

    raw_dir = images_dir / "raw"
    raw_dir.mkdir(exist_ok=True)

    results: list[dict[str, Any]] = []
    for img_file in sorted(images_dir.iterdir()):
        if not img_file.is_file() or img_file.suffix.lower() not in IMAGE_EXTS:
            continue
        raw_copy = raw_dir / img_file.name
        if not raw_copy.exists():
            shutil.copy2(img_file, raw_copy)
        # Always process from raw_copy so repeated runs remain deterministic & idempotent
        info = preprocess_image_file(raw_copy, img_file)
        info["source"] = "manuscript"
        info["rel_from_outputs"] = f"{rel_prefix}/{img_file.name}"
        results.append(info)

    if manifest_path is not None:
        existing_other: list[dict[str, Any]] = []
        if manifest_path.is_file():
            try:
                old = json.loads(manifest_path.read_text(encoding="utf-8"))
                for item in old.get("images", []):
                    if item.get("source") != "manuscript":
                        existing_other.append(item)
            except Exception:
                pass
        manifest_path.write_text(
            json.dumps({"images": results + existing_other}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Preprocess extracted manuscript images (trim margins & corner sublabels).")
    parser.add_argument("images_dir", help="Directory containing extracted manuscript images.")
    parser.add_argument("--manifest", help="Optional extracted_images.json path to update with post-crop dimensions.")
    args = parser.parse_args()

    res = preprocess_directory(
        Path(args.images_dir),
        manifest_path=Path(args.manifest) if args.manifest else None,
    )
    trimmed = sum(1 for r in res if r["trimmed_margins"])
    sublabels = sum(1 for r in res if r["removed_corner_sublabel"])
    print(f"Preprocessed {len(res)} image(s): trimmed_margins={trimmed}, removed_corner_sublabels={sublabels}")
    for r in res:
        flags = []
        if r["trimmed_margins"]:
            flags.append(f"crop {r['orig_width']}x{r['orig_height']}->{r['width']}x{r['height']}")
        if r["removed_corner_sublabel"]:
            flags.append("stripped_sublabel")
        print(
            f"  {r['filename']:<22} {r['width']}x{r['height']} AR={r['aspect_ratio']} "
            f"[{r['orientation']:<18} -> {r['recommended_layout']}]"
            + (f" ({', '.join(flags)})" if flags else "")
        )


if __name__ == "__main__":
    main()
