"""Generate two seamless overcast-cloud textures (PNG with alpha) for the opening page.
Spectral 1/f noise is periodic by construction, so the textures tile without seams."""
import numpy as np
from pathlib import Path
from PIL import Image, ImageFilter

OUT = Path(__file__).resolve().parent.parent / "gallery" / "fx"
OUT.mkdir(parents=True, exist_ok=True)


def noise(rng, w, h, beta):
    fy = np.fft.fftfreq(h)[:, None]; fx = np.fft.rfftfreq(w)[None, :]
    f = np.sqrt((fx * 1.9) ** 2 + (fy * 0.75) ** 2); f[0, 0] = 1   # long horizontal banks
    spec = (rng.normal(size=f.shape) + 1j * rng.normal(size=f.shape)) / f ** (beta / 2)
    spec[0, 0] = 0
    n = np.fft.irfft2(spec, s=(h, w))
    return (n - n.min()) / (n.max() - n.min())


def clouds(seed, w=1024, h=512, lo=0.42, hi=0.9, tint=(176, 190, 204), amax=0.55):
    rng = np.random.default_rng(seed)
    n = 0.72 * noise(rng, w, h, 3.4) + 0.28 * noise(rng, w, h, 2.3)
    n = (n - n.min()) / (n.max() - n.min())
    a = np.clip((n - lo) / (hi - lo), 0, 1); a = a * a * (3 - 2 * a) * amax
    shade = 0.74 + 0.26 * n            # thicker cloud reads a little brighter, like lit undersides
    rgb = np.stack([np.clip(t * shade, 0, 255) for t in tint], -1)
    img = np.dstack([rgb, a * 255]).astype(np.uint8)
    return Image.fromarray(img, "RGBA").filter(ImageFilter.GaussianBlur(2))


clouds(7).save(OUT / "clouds_far.png", optimize=True)
clouds(21, lo=0.5, hi=0.94, tint=(150, 166, 182), amax=0.5).save(OUT / "clouds_near.png", optimize=True)
print("ok")
