"""Build gallery/data.js and gallery/img from gallery_selection.json.

The selection file is the only thing to edit when the final photos change.
Camera settings shown in the gallery come from work/inventory.json (read from the
originals); nothing is typed by hand. Run: .venv/Scripts/python scripts/build_gallery.py
"""
import json, shutil, sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
G = ROOT / "gallery"; IMG = G / "img"
SEL = json.loads((ROOT / "gallery_selection.json").read_text(encoding="utf-8"))
inv = {r["n"]: r for r in json.loads((ROOT / "work/inventory.json").read_text(encoding="utf-8")) if "n" in r}
edits = {p["n"]: p for p in json.loads((ROOT / "edits.json").read_text(encoding="utf-8"))["photos"]}
MONTHS = {12: "décembre"}


def fr_num(x, nd=1):
    return f"{x:.{nd}f}".rstrip("0").rstrip(".").replace(".", ",")


def exif_line(r):
    parts = [r["model"]]
    if r.get("focal_35mm"): parts.append(f"{r['focal_35mm']} mm")
    if r.get("aperture"): parts.append("f/" + fr_num(float(r["aperture"][2:])))
    if r.get("shutter"): parts.append(r["shutter"] + " s")
    if r.get("iso"): parts.append(f"ISO {r['iso']}")
    ev = r.get("ev") or 0
    if abs(ev) >= 0.01: parts.append(("+" if ev > 0 else "−") + fr_num(abs(ev), 2) + " EV")
    return ", ".join(parts)


def date_fr(r):
    d = r.get("date") or ""
    if len(d) < 16: return None
    return f"{int(d[8:10])} {MONTHS.get(int(d[5:7]), d[5:7])}, {d[11:13]} h {d[14:16]}"


def main():
    missing = [p["n"] for c in SEL["chapters"] for p in c["photos"] if p["n"] not in edits]
    if missing:
        sys.exit(f"Not edited yet (add them to scripts/edit.py and run it first): {missing}")
    IMG.mkdir(parents=True, exist_ok=True)
    for f in IMG.glob("*.jpg"): f.unlink()

    def add(p):
        e, r = edits[p["n"]], inv[p["n"]]
        pid = e["id"]
        shutil.copy2(ROOT / "edited/web" / f"{pid}.jpg", IMG / f"{pid}.jpg")
        shutil.copy2(ROOT / "edited/web" / f"{pid}_before.jpg", IMG / f"{pid}_before.jpg")
        im = Image.open(ROOT / "edited/thumb" / f"{pid}.jpg")
        w, h = Image.open(IMG / f"{pid}.jpg").size
        t = im.copy(); t.thumbnail((420, 420), Image.LANCZOS); t.save(IMG / f"{pid}_tile.jpg", quality=82)
        im.save(IMG / f"{pid}_thumb.jpg", quality=85)
        return dict(id=pid, n=p["n"], title=p["title"], place=p.get("place"), skill=p.get("skill"),
                    exif=exif_line(r), date=None if p.get("hide_date") else date_fr(r), w=w, h=h)

    chapters = [dict(key=c["key"], title=c["title"], sub=c.get("sub", ""), photos=[add(p) for p in c["photos"]])
                for c in SEL["chapters"]]
    allp = [p for c in chapters for p in c["photos"]]
    opening = next((p for p in allp if p["n"] == SEL.get("opening")), allp[0])
    data = dict(opening=opening["id"], chapters=chapters, count=len(allp))
    (G / "data.js").write_text("window.GALLERY = " + json.dumps(data, ensure_ascii=False, indent=1) + ";\n",
                               encoding="utf-8")
    print(f"{len(allp)} photos, {len(chapters)} chapters, {len(list(IMG.glob('*.jpg')))} images written")


if __name__ == "__main__":
    main()
