"""Phase 1 - inventory: EXIF, HEIC->JPEG working copies, numbered contact sheets.
Originals are opened read-only and never modified."""
import hashlib, json, csv, sys
from pathlib import Path
from fractions import Fraction
from PIL import Image, ImageOps, ImageDraw, ImageFont
import pillow_heif

pillow_heif.register_heif_opener()
ROOT = Path(__file__).resolve().parent.parent
ORIG, WORK = ROOT / "originals", ROOT / "work"
SHEETS = WORK / "contact_sheets"
WORK.mkdir(exist_ok=True); SHEETS.mkdir(exist_ok=True)
IMG_EXT = {".heic", ".jpg", ".jpeg", ".png"}


def fmt_shutter(v):
    if v is None: return None
    v = float(v)
    if v <= 0: return None
    return f"1/{round(1/v)}" if v < 1 else f"{v:g}s"


def num(v):
    try: return float(v)
    except Exception: return None


def read_meta(im):
    ex = im.getexif()
    sub = ex.get_ifd(0x8769)
    gps = ex.get_ifd(0x8825)
    ev = num(sub.get(37380))
    return {
        "date": sub.get(36867) or ex.get(306),
        "make": (ex.get(271) or "").strip("\x00 ") or None,
        "model": (ex.get(272) or "").strip("\x00 ") or None,
        "lens": (sub.get(42036) or "").strip("\x00 ") or None,
        "iso": sub.get(34855),
        "shutter": fmt_shutter(sub.get(33434)),
        "aperture": f"f/{num(sub.get(33437)):.1f}" if num(sub.get(33437)) else None,
        "ev": None if ev is None else round(ev, 2),
        "focal_mm": num(sub.get(37386)),
        "focal_35mm": sub.get(41989),
        "has_gps": bool(gps),
    }


def main():
    files = sorted(p for p in ORIG.iterdir() if p.is_file())
    rows, hashes = [], {}
    n = 0
    for p in files:
        h = hashlib.sha1(p.read_bytes()).hexdigest()
        row = {"file": p.name, "sha1": h[:12], "dup_of": hashes.get(h)}
        hashes.setdefault(h, p.name)
        if p.suffix.lower() not in IMG_EXT:
            row["kind"] = "other"; rows.append(row); continue
        n += 1
        row["n"] = n
        with Image.open(p) as im:
            row.update(read_meta(im))
            icc = im.info.get("icc_profile")
            im2 = ImageOps.exif_transpose(im).convert("RGB")  # rotate BEFORE touching the orientation tag
            ex = im.getexif()
            for t in list(ex.get_ifd(0x8769)): pass  # force-load sub-IFD before edits
            ex[274] = 1
            if 0x8825 in ex: del ex[0x8825]  # drop GPS in working copies too
            exif_bytes = ex.tobytes()
        row["size"] = f"{im2.width}x{im2.height}"
        out = WORK / f"{n:03d}_{p.stem.replace(' ', '_')}.jpg"
        row["work"] = out.name
        if not out.exists():
            im2.save(out, "JPEG", quality=95, subsampling=0, icc_profile=icc, exif=exif_bytes)
        thumb = im2.copy(); thumb.thumbnail((480, 480), Image.LANCZOS)
        row["_thumb"] = thumb
        rows.append(row)
        print(n, p.name, row["size"], row["model"], row["iso"], row["shutter"], row["aperture"], row["ev"], file=sys.stderr)

    # contact sheets: 20 per sheet, 5 x 4
    imgs = [r for r in rows if "_thumb" in r]
    try: font = ImageFont.truetype("arial.ttf", 22); small = ImageFont.truetype("arial.ttf", 16)
    except Exception: font = small = ImageFont.load_default()
    cw, ch, cols = 500, 560, 5
    for s in range(0, len(imgs), 20):
        chunk = imgs[s:s+20]
        rws = (len(chunk) + cols - 1) // cols
        sheet = Image.new("RGB", (cw*cols, ch*rws), (30, 30, 30))
        d = ImageDraw.Draw(sheet)
        for i, r in enumerate(chunk):
            x, y = (i % cols) * cw, (i // cols) * ch
            t = r["_thumb"]
            sheet.paste(t, (x + (cw - t.width)//2, y + 10 + (480 - t.height)//2))
            d.text((x+10, y+495), f"#{r['n']}  {r['file']}", fill=(255, 220, 120), font=font)
            d.text((x+10, y+525), f"ISO {r['iso']}  {r['shutter']}  {r['aperture']}  EV {r['ev']}", fill=(200, 200, 200), font=small)
        sheet.save(SHEETS / f"sheet_{s//20+1:02d}.jpg", quality=88)

    for r in rows: r.pop("_thumb", None)
    (WORK / "inventory.json").write_text(json.dumps(rows, indent=1, ensure_ascii=False), encoding="utf-8")
    keys = ["n", "file", "work", "kind", "dup_of", "date", "make", "model", "lens", "size", "iso", "shutter", "aperture", "ev", "focal_mm", "focal_35mm", "has_gps"]
    with open(WORK / "inventory.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, keys, extrasaction="ignore"); w.writeheader(); w.writerows(rows)


if __name__ == "__main__":
    main()
