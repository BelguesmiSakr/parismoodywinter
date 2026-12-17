"""Supplementary metrics: orientation, software, time, clipping, sharpness (Laplacian var on 1500px centre region)."""
import json, sys
from pathlib import Path
import numpy as np, cv2
from PIL import Image
import pillow_heif; pillow_heif.register_heif_opener()
ROOT = Path(__file__).resolve().parent.parent
inv = json.loads((ROOT/"work/inventory.json").read_text(encoding="utf-8"))
out = []
for r in inv:
    if "n" not in r or r.get("dup_of"): continue
    with Image.open(ROOT/"originals"/r["file"]) as im:
        ex = im.getexif(); sub = ex.get_ifd(0x8769)
        r["orient"] = ex.get(274); r["software"] = ex.get(305); r["time"] = (sub.get(36867) or "")[11:16]
    g = cv2.imread(str(ROOT/"work"/r["work"]), cv2.IMREAD_GRAYSCALE)
    r["clip_hi"] = round(float((g >= 254).mean())*100, 2)
    r["clip_lo"] = round(float((g <= 2).mean())*100, 2)
    h, w = g.shape
    # sharpness: max Laplacian variance over a 4x4 grid of tiles (subject may be off-centre)
    tiles = [g[y:y+h//4, x:x+w//4] for y in range(0, h-h//4+1, h//4) for x in range(0, w-w//4+1, w//4)]
    r["sharp"] = int(max(cv2.Laplacian(t, cv2.CV_64F).var() for t in tiles))
    out.append(r)
    print(r["n"], r["file"], r["time"], "or", r["orient"], "sw", r["software"], "hi", r["clip_hi"], "lo", r["clip_lo"], "sh", r["sharp"])
(ROOT/"work/metrics.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
