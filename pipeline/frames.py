"""Render single frames of a map Reel at full size, to check them before the full render.

Usage (from the repo root):
  python3 pipeline/frames.py specs/D-reel.json work/check.jpg 1@3.6 3@5.0 [more ...]
Each item is <scene number>@<seconds into that scene>. One item gives a 1080x1920 picture; several are put side
by side at half size. Look at the result with the Read tool: is every country name on land, does every route stay
on water, does every pin sit where the story says, is anything crowded? reel.py's LAYOUT CHECK cannot see these.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
import reel


def main(spec_path, out_path, items):
    sb = json.load(open(spec_path))
    ims = []
    for item in items:
        n, t = item.split("@")
        sc = reel.Scene(sb["scenes"][int(n) - 1])
        ims.append(sc.render(min(float(t), sc.dur - 0.05)))
    w = sum(im.size[0] for im in ims)
    sheet = Image.new("RGB", (w, reel.RH))
    x = 0
    for im in ims:
        sheet.paste(im, (x, 0))
        x += im.size[0]
    if len(ims) > 1:
        sheet = sheet.resize((w // 2, reel.RH // 2), Image.LANCZOS)
    sheet.save(out_path, quality=88)
    print("wrote", out_path, sheet.size)


if __name__ == "__main__":
    if len(sys.argv) < 4:
        raise SystemExit(__doc__)
    main(sys.argv[1], sys.argv[2], sys.argv[3:])
