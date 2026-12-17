"""QC sheets: thumbnail with clipping overlay (red >=254, blue <=2) + 100% crop of the sharpest region."""
import json, sys
from pathlib import Path
import numpy as np, cv2
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT/"work/qc"; OUT.mkdir(exist_ok=True)
inv = {r["n"]: r for r in json.loads((ROOT/"work/inventory.json").read_text(encoding="utf-8")) if "n" in r}
cands = [int(x) for x in sys.argv[1].split(",")]
tag = sys.argv[2]
panels = []
for n in cands:
    img = cv2.imread(str(ROOT/"work"/inv[n]["work"]))
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    h, w = g.shape
    th = img.copy(); th[g >= 254] = (0, 0, 255); th[g <= 2] = (255, 0, 0)
    s = 600 / max(h, w); th = cv2.resize(th, (int(w*s), int(h*s)), interpolation=cv2.INTER_AREA)
    # sharpest 600x600 window, searched on a coarse grid
    best, bx, by = -1, 0, 0
    for y in range(0, h-600, 300):
        for x in range(0, w-600, 300):
            v = cv2.Laplacian(g[y:y+600, x:x+600], cv2.CV_64F).var()
            if v > best: best, bx, by = v, x, y
    crop = img[by:by+600, bx:bx+600].copy()
    cv2.rectangle(th, (int(bx*s), int(by*s)), (int((bx+600)*s), int((by+600)*s)), (0, 255, 255), 2)
    p = np.full((640, 1060, 3), 30, np.uint8)
    p[0:th.shape[0], 0:th.shape[1]] = th
    p[0:600, 455:1055] = crop
    cv2.putText(p, f"#{n} {inv[n]['file']}  lap={int(best)}", (5, 630), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (120, 220, 255), 2)
    panels.append(p)
for i in range(0, len(panels), 6):
    chunk = panels[i:i+6]
    while len(chunk) % 2: chunk.append(np.full_like(panels[0], 30))
    rows = [np.hstack(chunk[j:j+2]) for j in range(0, len(chunk), 2)]
    cv2.imwrite(str(OUT/f"qc_{tag}_{i//6+1}.jpg"), np.vstack(rows), [cv2.IMWRITE_JPEG_QUALITY, 90])
print("done", len(panels))
