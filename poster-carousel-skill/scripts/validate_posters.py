"""Validate exported posters: exact size, forbidden terms in source HTML,
plus a contact sheet for human review.

Usage:
    python scripts/validate_posters.py --config poster.config.json
"""
import argparse
import json
import re
from pathlib import Path

from PIL import Image


def build_contact_sheet(pngs, out_path, cols=4, thumb_w=270):
    if not pngs:
        return
    thumbs = []
    for p in pngs:
        im = Image.open(p)
        ratio = thumb_w / im.width
        thumbs.append(im.resize((thumb_w, int(im.height * ratio))))
    thumb_h = max(t.height for t in thumbs)
    rows = (len(thumbs) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * thumb_w, rows * thumb_h), "#EEEEEE")
    for i, t in enumerate(thumbs):
        sheet.paste(t, ((i % cols) * thumb_w, (i // cols) * thumb_h))
    sheet.save(out_path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="poster.config.json")
    args = ap.parse_args()

    cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
    out_dir = Path(cfg["paths"]["outDir"])
    png_dir = out_dir / "png"
    qa_dir = out_dir / "qa"
    qa_dir.mkdir(parents=True, exist_ok=True)

    want_w = cfg["canvas"]["width"]
    want_h = cfg["canvas"]["height"]
    rules = cfg.get("copyRules", {})
    forbidden = rules.get("forbiddenTerms", [])

    pngs = sorted(png_dir.glob("poster-*.png"))
    results = []
    for p in pngs:
        with Image.open(p) as im:
            w, h = im.size
        # device_scale_factor=2 means the file is 2x the CSS canvas
        ok = (w, h) in {(want_w, want_h), (want_w * 2, want_h * 2)}
        results.append({"file": p.name, "size": [w, h], "sizeOk": ok})

    html_file = out_dir / "html" / "posters.html"
    html = html_file.read_text(encoding="utf-8") if html_file.exists() else ""
    hits = [t for t in forbidden if t.lower() in html.lower()]

    cjk_residue = []
    if rules.get("language") == "en" and html:
        body = re.sub(r"<style.*?</style>|<!--.*?-->", "", html, flags=re.S)
        text = re.sub(r"<[^>]+>", " ", body)
        if re.search(r"[一-鿿]", text):
            cjk_residue = re.findall(r"[一-鿿]+", text)[:20]

    report = {
        "posterCount": len(results),
        "allSizesOk": all(r["sizeOk"] for r in results),
        "forbiddenTermHits": hits,
        "unexpectedCjk": cjk_residue,
        "posters": results,
    }
    (qa_dir / "render-check.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    build_contact_sheet(pngs, qa_dir / "contact-sheet.png")

    checklist = ["# QA Checklist", "", "自动校验只挡硬错误。下面每一条必须人眼过。", ""]
    checklist += [
        "- [ ] contact sheet 扫一遍，没有哪页留白突兀",
        "- [ ] 同类页面字号、行距、边距一致",
        "- [ ] 素材图是嵌进构图的图层，不是贴在旁边的独立模块",
        "- [ ] logo 和二维码没有拉伸变形、没有被裁切",
        "- [ ] 文字没有压在照片或 logo 上",
        "- [ ] 手机上缩到实际大小仍然可读",
        "",
        f"自动结果：尺寸 {'PASS' if report['allSizesOk'] else 'FAIL'}；"
        f"禁词命中 {len(hits)}；意外中文残留 {len(cjk_residue)}",
    ]
    (qa_dir / "qa-checklist.md").write_text("\n".join(checklist), encoding="utf-8")

    print(json.dumps(report, ensure_ascii=False, indent=2))
    print(f"\nQA written to {qa_dir}. Open contact-sheet.png first.")


if __name__ == "__main__":
    main()
