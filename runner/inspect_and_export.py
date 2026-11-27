"""Inspect every generated HTML slide via MemSlides Upgrade inspect_slide, then export PPTX."""
from __future__ import annotations

import asyncio
import json
import os
import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "src"))


async def main() -> None:
    workspace = Path(sys.argv[1]).resolve()
    out_pptx = Path(sys.argv[2]).resolve()
    node_modules = Path(sys.argv[3]).resolve() if len(sys.argv) > 3 else (REPO_ROOT / "node_modules")
    slides_dir = workspace / "outputs"

    os.environ["MEMSLIDES_WORKSPACE"] = str(workspace)
    os.environ["MEMSLIDES_CHROMIUM_EXECUTABLE"] = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    os.environ["PLAYWRIGHT_CHROMIUM_EXECUTABLE_PATH"] = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    os.environ["MEMSLIDES_PLAYWRIGHT_AUTO_INSTALL"] = "0"
    os.environ["MEMSLIDES_PPTX_EXPORT_NODE_MODULES"] = str(node_modules)
    os.environ["NODE_PATH"] = str(node_modules)
    os.environ["MEMSLIDES_PPTX_EXPORT_AUTO_INSTALL"] = "0"
    os.environ["MEMSLIDES_PPTX_EXPORT_VISUAL_MODE"] = "auto"
    os.chdir(workspace)

    from memslides.tools.deck_runtime import inspect_slide

    inspect_fn = inspect_slide.fn if hasattr(inspect_slide, "fn") else inspect_slide
    html_files = sorted(slides_dir.glob("slide_*.html"))
    if not html_files:
        raise SystemExit(f"No slide_*.html files found in {slides_dir}")

    inspect_results = []
    for html_file in html_files:
        res = await inspect_fn(str(html_file), aspect_ratio="16:9")
        text_parts = []
        if isinstance(res, list):
            for item in res:
                txt = getattr(item, "text", None)
                if txt:
                    text_parts.append(txt)
        else:
            text_parts.append(str(res))
        summary = "\n".join(text_parts)
        inspect_results.append({"slide": html_file.name, "summary": summary})
        status = "WARN/FAIL" if ("❌" in summary or "visual_balance_skew" in summary or "Visual quality warnings" in summary) else "OK"
        print(f"Inspected {html_file.name}: {status}")

    inspect_path = slides_dir / "inspect_report.json"
    inspect_path.write_text(json.dumps(inspect_results, ensure_ascii=False, indent=2), encoding="utf-8")

    export_cli = REPO_ROOT / "src" / "memslides" / "presentation_export" / "export_cli.js"
    report_path = slides_dir / "export_report.json"
    out_pptx.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "node",
        str(export_cli),
        "--html_dir",
        str(slides_dir),
        "--output",
        str(out_pptx),
        "--report",
        str(report_path),
        "--layout",
        "16:9",
    ]
    proc = subprocess.run(cmd, cwd=str(REPO_ROOT), capture_output=True, text=True)
    print("export_cli returncode:", proc.returncode)
    if proc.stdout:
        print(proc.stdout)
    if proc.stderr:
        print(proc.stderr[:4000])
    if proc.returncode != 0:
        raise SystemExit(proc.returncode)

    # Sanitize pptxgenjs OOXML quirks so Microsoft PowerPoint opens the file cleanly
    import shutil
    import zipfile
    from lxml import etree

    fixed = out_pptx.with_name(out_pptx.stem + "_fixed.pptx")
    with zipfile.ZipFile(out_pptx, "r") as zin:
        names = {"/" + n for n in zin.namelist()}
        ct = etree.fromstring(zin.read("[Content_Types].xml"))
        for el in list(ct):
            if el.tag.endswith("Override") and el.get("PartName") not in names:
                ct.remove(el)
        with zipfile.ZipFile(fixed, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                data = zin.read(item.filename)
                if item.filename == "[Content_Types].xml":
                    data = etree.tostring(ct, xml_declaration=True, encoding="UTF-8", standalone=True)
                elif item.filename.endswith(".xml"):
                    data = data.replace(b'anchor="mid"', b'anchor="ctr"')
                zout.writestr(item, data)
    shutil.move(str(fixed), str(out_pptx))

    print(f"Exported PPTX -> {out_pptx}")
    print(f"Export report -> {report_path}")


if __name__ == "__main__":
    asyncio.run(main())
