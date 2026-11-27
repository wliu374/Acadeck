"""General-purpose user video preprocessor for MemSlides Upgrade.

Prepares user-supplied .mp4/.mov/.webm/.m4v clips before layout planning & PPTX export:
  1. Probes dimensions, codec, and duration via ffprobe (graceful no-op if unavailable).
  2. Detects static black letterbox/pillarbox bars via ffmpeg `cropdetect` and crops
     them cleanly into a PowerPoint-compatible H.264 MP4 (`yuv420p`, `+faststart`),
     backing up the untouched original to `<dir>/raw/`.
  3. Extracts a crisp post-crop poster PNG frame (`<stem>_poster.png`) so both HTML
     previews/audits and PowerPoint native `add_movie()` render cleanly without distortion.
  4. Computes post-crop dimensions, real aspect ratio, orientation class, and layout hint.
"""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from collections import Counter
from pathlib import Path
from typing import Any

from preprocess_images import classify_aspect

VIDEO_EXTS = {".mp4", ".mov", ".webm", ".m4v"}
CROP_RE = re.compile(r"crop=(\d+):(\d+):(\d+):(\d+)")


def _tool_available(name: str) -> bool:
    return shutil.which(name) is not None


def probe_video(video_path: Path) -> dict[str, Any]:
    if not _tool_available("ffprobe") or not video_path.is_file():
        return {}
    try:
        proc = subprocess.run(
            [
                "ffprobe",
                "-v", "error",
                "-select_streams", "v:0",
                "-show_entries", "stream=width,height,codec_name,duration",
                "-show_entries", "format=duration",
                "-of", "json",
                str(video_path),
            ],
            capture_output=True,
            text=True,
            timeout=20,
        )
        if proc.returncode != 0 or not proc.stdout.strip():
            return {}
        data = json.loads(proc.stdout)
        streams = data.get("streams") or []
        if not streams:
            return {}
        s0 = streams[0]
        w = int(s0.get("width") or 0)
        h = int(s0.get("height") or 0)
        dur_raw = s0.get("duration") or (data.get("format") or {}).get("duration")
        dur = round(float(dur_raw), 2) if dur_raw is not None else None
        return {
            "width": w or None,
            "height": h or None,
            "codec": s0.get("codec_name") or "",
            "duration_sec": dur,
        }
    except Exception:
        return {}


def detect_black_bars(
    video_path: Path,
    orig_w: int,
    orig_h: int,
    duration_sec: float | None = None,
) -> tuple[int, int, int, int] | None:
    """Detect static black pillarbox/letterbox bars using ffmpeg cropdetect."""
    if not _tool_available("ffmpeg") or orig_w < 200 or orig_h < 200:
        return None
    sample_dur = min(4.0, max(1.0, (duration_sec or 4.0) * 0.6))
    try:
        proc = subprocess.run(
            [
                "ffmpeg",
                "-hide_banner",
                "-ss", "0.2",
                "-t", f"{sample_dur:.2f}",
                "-i", str(video_path),
                "-vf", "cropdetect=limit=24:round=2:reset=0",
                "-f", "null",
                "-",
            ],
            capture_output=True,
            text=True,
            timeout=30,
        )
    except Exception:
        return None

    matches = CROP_RE.findall(proc.stderr or "")
    if not matches:
        return None
    counts = Counter(tuple(int(v) for v in m) for m in matches)
    cw, ch, cx, cy = counts.most_common(1)[0][0]

    # Ensure even dimensions and valid bounds
    cw = cw - (cw % 2)
    ch = ch - (ch % 2)
    if cw < max(160, int(orig_w * 0.25)) or ch < max(160, int(orig_h * 0.25)):
        return None
    if cx < 0 or cy < 0 or cx + cw > orig_w or cy + ch > orig_h:
        return None

    # Only crop when static black bars occupy >= 6% of width or height
    w_trim_ratio = (orig_w - cw) / float(orig_w)
    h_trim_ratio = (orig_h - ch) / float(orig_h)
    if w_trim_ratio < 0.06 and h_trim_ratio < 0.06:
        return None
    return (cw, ch, cx, cy)


def extract_poster_frame(
    video_path: Path,
    poster_path: Path,
    duration_sec: float | None = None,
) -> bool:
    if not _tool_available("ffmpeg") or not video_path.is_file():
        return False
    ts = min(2.0, max(0.1, (duration_sec or 2.0) * 0.25))
    try:
        proc = subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-hide_banner",
                "-loglevel", "error",
                "-ss", f"{ts:.2f}",
                "-i", str(video_path),
                "-frames:v", "1",
                str(poster_path),
            ],
            capture_output=True,
            text=True,
            timeout=30,
        )
        return proc.returncode == 0 and poster_path.is_file() and poster_path.stat().st_size > 0
    except Exception:
        return False


def preprocess_video_file(
    src_path: Path,
    dst_path: Path,
    *,
    poster_path: Path | None = None,
) -> dict[str, Any]:
    """Copy/crop a video for slide embedding and extract a matching poster frame."""
    dst_path.parent.mkdir(parents=True, exist_ok=True)
    raw_dir = dst_path.parent / "raw"
    raw_dir.mkdir(exist_ok=True)
    raw_copy = raw_dir / src_path.name
    if not raw_copy.exists():
        shutil.copy2(src_path, raw_copy)

    meta = probe_video(raw_copy)
    orig_w = meta.get("width")
    orig_h = meta.get("height")
    duration = meta.get("duration_sec")

    cropped = False
    crop_box = None
    if orig_w and orig_h:
        crop_box = detect_black_bars(raw_copy, orig_w, orig_h, duration_sec=duration)

    if crop_box and _tool_available("ffmpeg"):
        cw, ch, cx, cy = crop_box
        # Output .mp4 for broad PowerPoint compatibility
        if dst_path.suffix.lower() != ".mp4":
            dst_path = dst_path.with_suffix(".mp4")
        proc = subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-hide_banner",
                "-loglevel", "error",
                "-i", str(raw_copy),
                "-vf", f"crop={cw}:{ch}:{cx}:{cy}",
                "-c:v", "libx264",
                "-crf", "20",
                "-preset", "fast",
                "-pix_fmt", "yuv420p",
                "-c:a", "aac",
                "-b:a", "128k",
                "-movflags", "+faststart",
                str(dst_path),
            ],
            capture_output=True,
            text=True,
            timeout=120,
        )
        if proc.returncode == 0 and dst_path.is_file() and dst_path.stat().st_size > 0:
            cropped = True
        else:
            shutil.copy2(raw_copy, dst_path)
    else:
        if raw_copy.resolve() != dst_path.resolve():
            shutil.copy2(raw_copy, dst_path)

    final_meta = probe_video(dst_path) if cropped else meta
    final_w = final_meta.get("width") or orig_w
    final_h = final_meta.get("height") or orig_h
    final_dur = final_meta.get("duration_sec") or duration

    resolved_poster = poster_path or dst_path.with_name(f"{dst_path.stem}_poster.png")
    has_poster = extract_poster_frame(dst_path, resolved_poster, duration_sec=final_dur)

    ar, orientation, rec_layout = (
        classify_aspect(final_w, final_h) if (final_w and final_h) else (None, "unknown", "adaptive")
    )
    return {
        "filename": dst_path.name,
        "orig_width": orig_w,
        "orig_height": orig_h,
        "width": final_w,
        "height": final_h,
        "aspect_ratio": ar,
        "orientation": orientation,
        "recommended_layout": rec_layout,
        "duration_sec": final_dur,
        "cropped_black_bars": cropped,
        "crop_box": list(crop_box) if (cropped and crop_box) else None,
        "poster_filename": resolved_poster.name if has_poster else None,
    }
