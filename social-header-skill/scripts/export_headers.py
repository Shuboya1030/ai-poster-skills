"""Export each <main data-target="..."> node to an exact-pixel PNG.

Usage:
    python scripts/export_headers.py --config header.config.json --target all
    python scripts/export_headers.py --config header.config.json --target wechat-900
    python scripts/export_headers.py --config header.config.json --target wechat-all
"""
import argparse
import json
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright


def resolve_targets(cfg, arg):
    keys = list(cfg["targets"])
    if arg == "all":
        return keys
    if arg.endswith("-all"):
        prefix = arg[:-4]
        picked = [k for k in keys if k.startswith(prefix)]
        if not picked:
            sys.exit(f"No target starts with '{prefix}'. Known: {', '.join(keys)}")
        return picked
    if arg not in cfg["targets"]:
        sys.exit(f"Unknown target '{arg}'. Known: {', '.join(keys)}, plus 'all'.")
    return [arg]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="header.config.json")
    ap.add_argument("--target", default="all")
    ap.add_argument("--html", help="override HTML path")
    ap.add_argument("--overwrite", action="store_true")
    args = ap.parse_args()

    cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
    out_dir = Path(cfg["paths"]["outDir"])
    html_file = Path(args.html) if args.html else out_dir / "html" / "headers.html"
    png_dir = out_dir / "png"
    png_dir.mkdir(parents=True, exist_ok=True)

    targets = resolve_targets(cfg, args.target)

    clashes = [t for t in targets if (png_dir / f"{t}.png").exists()]
    if clashes and not args.overwrite:
        sys.exit(
            f"Already exists: {', '.join(clashes)}. "
            "Pass --overwrite, or export to a new version folder."
        )

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        # scale 1: these are absolute platform pixel sizes
        page = browser.new_page(viewport={"width": 1400, "height": 900}, device_scale_factor=1)
        page.goto(f"file:///{html_file.resolve().as_posix()}", wait_until="networkidle")
        page.wait_for_timeout(3000)
        page.evaluate("document.fonts.ready")

        for t in targets:
            node = page.locator(f'main[data-target="{t}"]')
            if node.count() == 0:
                print(f'SKIP {t}: no <main data-target="{t}"> in HTML')
                continue
            path = png_dir / f"{t}.png"
            node.first.screenshot(path=str(path))
            box = node.first.bounding_box()
            want = cfg["targets"][t]
            ok = round(box["width"]) == want["width"] and round(box["height"]) == want["height"]
            print(
                f"{'OK  ' if ok else 'SIZE'} {path.name} "
                f"{round(box['width'])}x{round(box['height'])} "
                f"(want {want['width']}x{want['height']})"
            )

        browser.close()


if __name__ == "__main__":
    main()
