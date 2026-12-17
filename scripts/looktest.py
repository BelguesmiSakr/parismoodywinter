"""Phase 3 look test: 3 photos x 3 style variants, side-by-side with the original."""
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from develop import develop

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "work/looktest"; OUT.mkdir(parents=True, exist_ok=True)

LOOKS = {
    "A_Brume": dict(   # soft, airy, low contrast, gently cool
        temp=-0.03, curve=[(0, 0.05), (0.25, 0.28), (0.5, 0.52), (0.75, 0.74), (1, 0.95)],
        clarity=0.05, sat=0.80, sat_green=0.75, sat_blue=0.80, sat_warm=1.0, green_shift=6,
        split_shadow=(-1, -4), split_high=(0, 1), vignette=0.05),
    "B_Ardoise": dict(  # cinematic slate: deeper shadows, muted greens/yellows, warm lamps kept
        temp=-0.06, tint=0.01, curve=[(0, 0.025), (0.22, 0.18), (0.5, 0.49), (0.78, 0.78), (1, 0.95)],
        clarity=0.15, sat=0.72, sat_green=0.6, sat_blue=0.75, sat_warm=1.08, green_shift=10,
        split_shadow=(-3, -7), split_high=(1, 2), vignette=0.12),
    "C_Argentique": dict(  # B + faded blacks, grain, stronger vignette: film feel
        temp=-0.05, tint=0.01, curve=[(0, 0.06), (0.22, 0.2), (0.5, 0.49), (0.78, 0.77), (1, 0.93)],
        clarity=0.12, sat=0.68, sat_green=0.55, sat_blue=0.7, sat_warm=1.05, green_shift=12,
        split_shadow=(-3, -8), split_high=(2, 4), vignette=0.18, grain=0.011),
}

# per-photo base corrections, applied under every look
PHOTOS = {
    "086_IMG_1433.jpg": dict(ev=-0.15),                 # bright white sky: hold it
    "143_IMG_5935.jpg": dict(ev=0.25),                  # blue hour shot at EV -1.37: open shadows a little
    "123_IMG_5869.jpg": dict(ev=0.0, warm_protect=1.0), # portrait: skin protected by warm mask
}


def label(im, text):
    d = ImageDraw.Draw(im)
    try: f = ImageFont.truetype("arial.ttf", 30)
    except Exception: f = ImageFont.load_default()
    d.rectangle([0, im.height - 48, im.width, im.height], fill=(20, 20, 20))
    d.text((12, im.height - 42), text, fill=(240, 220, 160), font=f)
    return im


for name, base in PHOTOS.items():
    src = Image.open(ROOT / "work" / name).convert("RGB")
    icc = Image.open(ROOT / "work" / name).info.get("icc_profile")
    src.thumbnail((1800, 1800), Image.LANCZOS)
    rgb = np.asarray(src)
    panels = [label(src.copy(), "Original")]
    for look, params in LOOKS.items():
        out = develop(rgb, {**params, **base})
        im = Image.fromarray(out)
        im.save(OUT / f"{Path(name).stem}__{look}.jpg", quality=92, icc_profile=icc)
        panels.append(label(im.copy(), look.replace("_", " ")))
    h = 900
    panels = [p.resize((int(p.width * h / p.height), h), Image.LANCZOS) for p in panels]
    sheet = Image.new("RGB", (sum(p.width for p in panels) + 10 * 3, h), (20, 20, 20))
    x = 0
    for p in panels:
        sheet.paste(p, (x, 0)); x += p.width + 10
    sheet.save(OUT / f"compare_{Path(name).stem}.jpg", quality=90, icc_profile=icc)
    print("done", name)
