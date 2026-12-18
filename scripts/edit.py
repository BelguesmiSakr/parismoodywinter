"""Phase 4: develop the selected photos in the 'Ardoise' look, individually adjusted.

Outputs
  edited/full/<id>.jpg          full resolution, q95, original colour profile, EXIF without GPS
  edited/web/<id>.jpg           2048 px long edge, sRGB, q86 (gallery "after")
  edited/web/<id>_before.jpg    same crop, no tone edit, sRGB (gallery "before")
  edited/thumb/<id>.jpg         800 px long edge, sRGB, q82
  edits.json                    every setting used, per photo
Originals are only read.
"""
import io, json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageCms, ImageOps
import pillow_heif
from develop import develop, DEFAULTS
from selection import CHAPTERS

pillow_heif.register_heif_opener()
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "edited"
for d in ("full", "web", "thumb"):
    (OUT / d).mkdir(parents=True, exist_ok=True)
inv = {r["n"]: r for r in json.loads((ROOT / "work/inventory.json").read_text(encoding="utf-8")) if "n" in r}

# --- the series look (approved: B Ardoise, no grain) --------------------------------------
ARDOISE = dict(
    temp=-0.06, tint=0.01, curve=[(0, 0.025), (0.22, 0.18), (0.5, 0.49), (0.78, 0.78), (1, 0.95)],
    clarity=0.15, sat=0.72, sat_green=0.6, sat_blue=0.75, sat_warm=1.08, green_shift=10,
    split_shadow=(-3, -7), split_high=(1, 2), vignette=0.12, grain=0.0)
BW = dict(bw=True, curve=[(0, 0.02), (0.22, 0.17), (0.5, 0.5), (0.78, 0.8), (1, 0.97)], clarity=0.2)


def lift(sh, mid=0.49, hi=0.78):
    """Ardoise curve with a different shadow point (0.22 -> sh)."""
    return [(0, 0.025), (0.22, sh), (0.5, mid), (0.78, hi), (1, 0.95)]


# --- per-photo adjustments (crop = left, top, right, bottom as fractions) -----------------
PER = {
    # I. Ciel d'étain - Joinville-le-Pont
    86:  dict(ev=-0.10),
    89:  dict(ev=-0.05, sat_warm=1.0),
    91:  dict(ev=-0.05),
    90:  dict(ev=-0.05, **BW),
    88:  dict(ev=0.0),
    95:  dict(ev=-0.10, sat_warm=1.0),
    41:  dict(ev=0.05, curve=lift(0.21)),             # crushed shadows: open a little
    # II. Lumière rasante
    4:   dict(ev=-0.15, crop=(0, 0, 0.94, 1)),        # cut-off passer-by on the right edge
    39:  dict(ev=-0.10),
    51:  dict(ev=0.0, **BW),
    40:  dict(ev=0.0),
    117: dict(ev=0.10, **{**BW, "curve": [(0, 0.03), (0.22, 0.2), (0.5, 0.5), (0.78, 0.8), (1, 0.97)]}),
    55:  dict(ev=-0.10),
    157: dict(ev=0.0, curve=lift(0.17), vignette=0.06, split_shadow=(-1, -2)),  # avoid navy cast in near-black arch
    # III. Visages
    52:  dict(ev=-0.05, temp=-0.04),
    123: dict(ev=0.0, temp=-0.025, sat_warm=1.12),  # keep skin from going grey
    142: dict(ev=0.15, curve=lift(0.20)),
    138: dict(ev=0.10, curve=lift(0.19)),
    13:  dict(ev=0.0, curve=lift(0.19)),
    64:  dict(ev=-0.10, temp=-0.09, sat_warm=0.92),     # tame the pink cast
    # IV. Quand les lampes s'allument
    1:   dict(ev=0.05),
    35:  dict(ev=0.0),
    60:  dict(ev=-0.05),
    63:  dict(ev=-0.05, temp=-0.07, sat_warm=0.98),
    172: dict(ev=-0.05, sat_warm=0.95),
    69:  dict(ev=-0.10, sat_warm=0.95, crop=(0, 0, 1, 0.92)),   # car roof at the bottom
    70:  dict(ev=0.0, sat_blue=0.62),
    72:  dict(ev=0.0, sat_blue=0.7),
    143: dict(ev=0.25, curve=lift(0.19)),
    162: dict(ev=0.20, curve=lift(0.20), crop=(0, 0.40, 1, 1)),  # empty black sky removed
    # added after the team's final pick (17 Dec 2026); several were already filtered on the phone
    93:  dict(ev=-0.1, crop=(0, 0, 1, 0.62), clarity=0.4, sat=1.15, sat_green=1.0, sat_blue=1.0, sat_warm=1.15,
              curve=[(0, 0.0), (0.22, 0.11), (0.5, 0.5), (0.78, 0.87), (1, 1.0)], temp=-0.02,
              split_shadow=(0, 0), split_high=(0, 0), vignette=0.15),   # reflection: read as painting, so crop the empty water, more contrast and colour (team request 18 Dec)
    92:  dict(ev=-0.05),                                             # houseboats, pair of 91
    149: dict(ev=-0.05, temp=-0.08, sat_warm=0.80, sat=0.66),       # phone filter pushed the leaves orange
    150: dict(ev=0.0, sat=0.8),                                      # already a grey edit on the phone
    152: dict(ev=0.0, temp=-0.07, sat_warm=0.88),                    # vintage phone filter, cool it gently
    154: dict(ev=0.0, **BW),                                         # already black and white on the phone
    160: dict(ev=0.05, curve=lift(0.19)),
    131: dict(ev=0.0, temp=-0.03, sat_warm=1.10),                    # keep the child's skin natural
    # second team pick (18 Dec 2026)
    2:   dict(ev=0.05, curve=lift(0.19)),                           # dusk, dark branches
    25:  dict(ev=0.05, curve=lift(0.19)),                           # shot at EV -1.19, open the bird a little
    31:  dict(ev=0.0, sat_blue=0.7),
    67:  dict(ev=0.0, sat_blue=0.62),                               # strong blue sky
    68:  dict(ev=0.0, sat_green=0.5),                               # green neon sign
    71:  dict(ev=0.05, curve=lift(0.19)),
    75:  dict(ev=-0.05, sat_warm=0.9),                              # red fountain lights
    76:  dict(ev=-0.05, sat_warm=0.9),
    77:  dict(ev=0.0, sat_warm=0.9),
    81:  dict(ev=-0.05),
    98:  dict(ev=0.0),
    122: dict(ev=0.0, temp=-0.025, sat_warm=1.12),                  # same coat as 123: keep skin from going grey
    133: dict(ev=0.0, temp=-0.03, sat_warm=1.10),                   # keep the child's skin natural
    141: dict(ev=0.10, curve=lift(0.19)),
    146: dict(ev=0.0),
    148: dict(ev=0.0, temp=-0.05, sat_warm=0.92),                   # warm phone filter
    153: dict(ev=0.0, **BW),                                         # already black and white on the phone
    155: dict(ev=0.0, temp=-0.07, sat_warm=0.88),                    # vintage phone filter, cool it gently
    158: dict(ev=-0.05, sat_warm=0.92, sat_blue=0.65),
    159: dict(ev=0.0, sat=0.65, sat_blue=0.65),
    161: dict(ev=-0.05, sat_blue=0.6),                               # very saturated blue sky
    165: dict(ev=0.0, sat_warm=0.9),                                 # red background
    170: dict(ev=-0.10, temp=-0.09, sat_warm=0.92),                  # same statue as 64: tame the orange
    176: dict(ev=0.0),
    144: dict(ev=0.0, curve=lift(0.19), sat_blue=0.75),               # Louvre pyramid at blue hour (25 Oct 2025, kept by the team)
}

EXIF_KEEP_MAIN = [271, 272, 305, 306]                         # Make, Model, Software, DateTime
EXIF_KEEP_SUB = [33434, 33437, 34855, 36867, 37380, 37386, 41989, 42036]  # exposure, f, ISO, date, EV, focal, 35mm, lens


def clean_exif(src_im):
    ex = src_im.getexif(); sub = ex.get_ifd(0x8769)
    new = Image.Exif()
    for k in EXIF_KEEP_MAIN:
        if k in ex: new[k] = ex[k]
    new[305] = "paris-light develop.py (Ardoise)"
    subd = {k: sub[k] for k in EXIF_KEEP_SUB if k in sub}
    if subd: new[0x8769] = subd
    return new  # no GPS IFD, no maker notes


def to_srgb(im, icc):
    if not icc: return im
    try:
        src = ImageCms.ImageCmsProfile(io.BytesIO(icc))
        return ImageCms.profileToProfile(im, src, ImageCms.createProfile("sRGB"), outputMode="RGB",
                                         renderingIntent=ImageCms.Intent.PERCEPTUAL)
    except Exception:
        return im


def resized(im, edge):
    im = im.copy(); im.thumbnail((edge, edge), Image.LANCZOS); return im


def main(only=None):
    log = {"look": "Ardoise", "series_params": ARDOISE, "bw_params": BW, "photos": []}
    order = [n for ch in CHAPTERS.values() for n in ch]
    for n in order:
        if only and n not in only: continue
        r = inv[n]
        pid = f"{n:03d}_{Path(r['file']).stem.replace(' ', '_').replace('(', '').replace(')', '')}"
        with Image.open(ROOT / "originals" / r["file"]) as src:
            icc = src.info.get("icc_profile")
            exif = clean_exif(src)
            img = ImageOps.exif_transpose(src).convert("RGB")
        per = dict(PER.get(n, {}))
        crop = per.pop("crop", None)
        if crop:
            w, h = img.size
            img = img.crop((int(crop[0]*w), int(crop[1]*h), int(crop[2]*w), int(crop[3]*h)))
        params = {**ARDOISE, **per}
        out = Image.fromarray(develop(np.asarray(img), params))

        out.save(OUT / "full" / f"{pid}.jpg", quality=95, subsampling=0, icc_profile=icc, exif=exif.tobytes())
        web_after, web_before = to_srgb(resized(out, 2048), icc), to_srgb(resized(img, 2048), icc)
        web_after.save(OUT / "web" / f"{pid}.jpg", quality=86, optimize=True, progressive=True)
        web_before.save(OUT / "web" / f"{pid}_before.jpg", quality=84, optimize=True, progressive=True)
        to_srgb(resized(out, 800), icc).save(OUT / "thumb" / f"{pid}.jpg", quality=82, optimize=True, progressive=True)

        chapter = next(k for k, v in CHAPTERS.items() if n in v)
        log["photos"].append({"n": n, "id": pid, "original": r["file"], "chapter": chapter,
                              "crop": crop, "rotation_deg": 0.0,
                              "adjustments": {k: v for k, v in per.items()},
                              "final_params": {k: params[k] for k in DEFAULTS if k in params},
                              "size_full": list(out.size), "gps_removed": True})
        print("done", pid, out.size, flush=True)
    if not only:
        (ROOT / "edits.json").write_text(json.dumps(log, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main([int(x) for x in sys.argv[1].split(",")] if len(sys.argv) > 1 else None)
