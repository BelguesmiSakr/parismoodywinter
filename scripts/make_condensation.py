"""Condensation mask for the opening page: fog gathers at the edges of the window,
heavier at the bottom, with an irregular organic border and a fine misty texture."""
import numpy as np
from pathlib import Path
from PIL import Image, ImageFilter

OUT = Path(__file__).resolve().parent.parent / "gallery" / "fx" / "condensation.png"
W, H = 1600, 1000
rng = np.random.default_rng(3)


def noise(beta, sx=1.0, sy=1.0):
    fy = np.fft.fftfreq(H)[:, None]; fx = np.fft.rfftfreq(W)[None, :]
    f = np.sqrt((fx * sx) ** 2 + (fy * sy) ** 2); f[0, 0] = 1
    spec = (rng.normal(size=f.shape) + 1j * rng.normal(size=f.shape)) / f ** (beta / 2); spec[0, 0] = 0
    n = np.fft.irfft2(spec, s=(H, W)); return (n - n.min()) / (n.max() - n.min())


y, x = np.mgrid[0:H, 0:W].astype(np.float32)
# distance from the frame, in "fog units": the bottom fogs most, the top least
d = np.minimum.reduce([x / W / .17, (W - x) / W / .17, y / H / .13, (H - y) / H / .32])
d += (noise(2.9) - .5) * 1.3          # irregular border, like a real fogged pane
a = np.clip(1 - d, 0, 1); a = a * a * (3 - 2 * a)
a *= .82 + .18 * noise(1.2)            # fine mottling of micro-droplets
img = Image.fromarray((a * 255).astype(np.uint8), "L").filter(ImageFilter.GaussianBlur(1.2))
rgba = Image.merge("RGBA", (Image.new("L", (W, H), 255),) * 3 + (img,))
rgba.save(OUT, optimize=True)
print("ok", OUT.stat().st_size)
