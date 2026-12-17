"""Offline only: compare each photo's GPS to a few known landmark coordinates. Nothing is sent online."""
import json, math
from pathlib import Path
from PIL import Image
import pillow_heif; pillow_heif.register_heif_opener()
ROOT = Path(__file__).resolve().parent.parent
L = {  # approximate public landmark coordinates
 "Saint-Eustache": (48.8634, 2.3451), "Samaritaine (Pont-Neuf)": (48.8590, 2.3429),
 "Pont Neuf": (48.8571, 2.3413), "Pont des Arts": (48.8583, 2.3375), "Louvre Cour Carrée": (48.8606, 2.3376),
 "Louvre Pyramide": (48.8611, 2.3358), "Rue de Rivoli / Pyramides (Jeanne d'Arc)": (48.8636, 2.3320),
 "Jardin des Tuileries": (48.8635, 2.3275), "Place de la Concorde": (48.8656, 2.3212),
 "Champs-Élysées": (48.8698, 2.3078), "Jardin des Halles": (48.8622, 2.3445),
}
def dms(v, ref):
    d = float(v[0]) + float(v[1])/60 + float(v[2])/3600
    return -d if ref in ("S", "W") else d
def dist(a, b):
    dy = (a[0]-b[0])*111000; dx = (a[1]-b[1])*111000*math.cos(math.radians(a[0])); return math.hypot(dx, dy)
res = {}
for r in json.loads((ROOT/"work/metrics.json").read_text(encoding="utf-8")):
    with Image.open(ROOT/"originals"/r["file"]) as im:
        ex = im.getexif(); g = ex.get_ifd(0x8825); sub = ex.get_ifd(0x8769)
    date = sub.get(36867)
    if not g or 2 not in g: print(r["n"], r["file"], date, "no GPS"); continue
    p = (dms(g[2], g[1]), dms(g[4], g[3]))
    if any(math.isnan(x) for x in p): print(r["n"], r["file"], date, "GPS NaN"); continue
    near = sorted((dist(p, c), k) for k, c in L.items())[0]
    res[r["file"]] = {"lat": round(p[0], 5), "lon": round(p[1], 5), "nearest": near[1], "m": int(near[0])}
    print(r["n"], r["file"], date, f"{p[0]:.4f},{p[1]:.4f}", near[1], int(near[0]), "m")
(ROOT/"work/gps_private.json").write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding="utf-8")
