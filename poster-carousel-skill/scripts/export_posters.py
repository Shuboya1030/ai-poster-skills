"""Export each .poster node in an HTML file to a PNG.

Usage:
    python scripts/export_posters.py --config poster.config.json
    python scripts/export_posters.py --config poster.config.json --overwrite
"""
import argparse
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="poster.config.json")
    ap.add_argument("--html", help="override HTML path from config")
    ap.add_argument("--overwrite", action="store_true")
    args = ap.parse_args()

    cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
    out_dir = Path(cfg["paths"]["outDir"])
    html_file = Path(args.html) if args.html else out_dir / "html" / "posters.html"
    png_dir = out_dir / "png"
    png_dir.mkdir(parents=True, exist_ok=True)

    existing = sorted(png_dir.glob("poster-*.png"))
    if existing and not args.overwrite:
        sys.exit(
            f"{len(existing)} PNG already in {png_dir}. "
            "Pass --overwrite to replace, or export to a new version folder."
        )

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(
            viewport={"width": cfg["canvas"]["width"] + 120, "height": 1600},
            device_scale_factor=2,
        )
        page.goto(f"file:///{html_file.resolve().as_posix()}", wait_until="networkidle")
        page.wait_for_timeout(4000)
        page.evaluate("document.fonts.ready")

        posters = page.locator(".poster")
        count = posters.count()
        if count == 0:
            sys.exit("No .poster element found. Each page needs class='poster'.")

        for i in range(count):
            path = png_dir / f"poster-{i + 1:02d}.png"
            posters.nth(i).screenshot(path=str(path))
            print(path.name)

        browser.close()

    print(f"{count} posters exported to {png_dir}")


if __name__ == "__main__":
    main()
