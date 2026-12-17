"""Parametric photo development engine (numpy + OpenCV).

Pipeline, all in float32:
  1. exposure (linear light)          5. selective colour (Lab hue bands, warm-light protection)
  2. white balance (linear, cool)     6. split toning (slate shadows)
  3. tone curve on L* (Lab)           7. vignette (linear light)
  4. local contrast (clarity, clamped) 8. film grain (luminance, fine)

Warm lamps/windows/skin are protected by a soft mask so they stay warm
while the rest of the frame is cooled and muted. No generative edits.
"""
import numpy as np
import cv2

DEFAULTS = dict(
    ev=0.0,             # exposure, stops
    temp=0.0,           # <0 cooler, >0 warmer (linear channel gains)
    tint=0.0,           # >0 magenta, <0 green
    curve=[(0, 0), (0.25, 0.25), (0.5, 0.5), (0.75, 0.75), (1, 1)],  # L* control points (0..1)
    clarity=0.0,        # local contrast amount
    sat=1.0,            # global chroma factor
    sat_green=1.0,      # extra factor for greens
    sat_blue=1.0,       # extra factor for blues (skies)
    sat_warm=1.0,       # factor inside the warm-light mask
    green_shift=0.0,    # degrees, + pushes greens toward yellow/olive
    warm_protect=1.0,   # 0..1 how much warm lights escape cooling/desaturation
    split_shadow=(0.0, 0.0),   # (a*, b*) added in shadows
    split_high=(0.0, 0.0),     # (a*, b*) added in highlights
    vignette=0.0,       # 0..0.3, darkening at the corners (stops-ish)
    grain=0.0,          # 0..0.03
    bw=False,           # black and white conversion
    seed=7,
)


def srgb_to_lin(x):
    return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4).astype(np.float32)


def lin_to_srgb(x):
    x = np.clip(x, 0, None)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(x, 1 / 2.4) - 0.055).astype(np.float32)


def curve_lut(points, n=4096):
    """Smooth monotone LUT through control points (piecewise linear, then gaussian-smoothed)."""
    xs, ys = zip(*points)
    x = np.linspace(0, 1, n)
    y = np.interp(x, xs, ys)
    k = cv2.getGaussianKernel(n // 16 * 2 + 1, n / 40).ravel()
    pad = len(k) // 2
    yp = np.pad(y, pad, mode="reflect", reflect_type="odd")
    y = np.convolve(yp, k, mode="valid")
    y = np.maximum.accumulate(y)  # keep monotone
    y[0], y[-1] = ys[0], ys[-1]
    return x.astype(np.float32), y.astype(np.float32)


def warm_mask(lab):
    """Soft mask of warm, bright, saturated areas: lamps, lit windows, skin, gilded stone."""
    L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
    C = np.sqrt(a * a + b * b)
    h = (np.degrees(np.arctan2(b, a)) + 360) % 360
    hue_w = np.clip(1 - np.abs(h - 62) / 38, 0, 1)          # ~24°..100° (red-orange..yellow)
    chroma_w = np.clip((C - 12) / 25, 0, 1)
    light_w = np.clip((L - 45) / 25, 0, 1)
    m = hue_w * chroma_w * light_w
    r = max(3, int(0.004 * max(m.shape)))
    return cv2.GaussianBlur(m, (0, 0), r)


def develop(rgb8, p):
    """rgb8: HxWx3 uint8 RGB. Returns HxWx3 uint8 RGB."""
    q = {**DEFAULTS, **p}
    img = rgb8.astype(np.float32) / 255.0
    lin = srgb_to_lin(img)

    # mask computed on the untouched image so it tracks real warm lights
    lab0 = cv2.cvtColor(img, cv2.COLOR_RGB2Lab)
    wm = warm_mask(lab0) * q["warm_protect"]
    wm3 = wm[..., None]

    # 1. exposure
    lin = lin * (2.0 ** q["ev"])
    # 2. white balance (cool), not applied inside warm mask
    t, g = q["temp"], q["tint"]
    gains = np.array([1 + t, 1 - g * 0.5, 1 - t], np.float32)
    lin = lin * (gains * (1 - wm3) + 1.0 * wm3)

    img = lin_to_srgb(lin)
    img = np.clip(img, 0, 1)
    lab = cv2.cvtColor(img, cv2.COLOR_RGB2Lab)
    L, a, b = lab[..., 0] / 100.0, lab[..., 1], lab[..., 2]

    # 3. tone curve on L*
    xs, ys = curve_lut(q["curve"])
    L = np.interp(L, xs, ys).astype(np.float32)

    # 4. clarity: gentle local contrast, detail clamped to avoid halos
    if q["clarity"]:
        sigma = max(L.shape) * 0.012
        base = cv2.GaussianBlur(L, (0, 0), sigma)
        detail = np.clip(L - base, -0.06, 0.06)
        mid = 1 - np.abs(L - 0.5) * 1.6     # less effect in deep shadows / highlights
        L = L + q["clarity"] * detail * np.clip(mid, 0, 1)

    # 5. selective colour in Lab
    C = np.sqrt(a * a + b * b)
    h = (np.degrees(np.arctan2(b, a)) + 360) % 360
    green_w = np.clip(1 - np.abs(h - 125) / 40, 0, 1)        # yellow-green..green
    blue_w = np.clip(1 - np.abs(h - 265) / 45, 0, 1)
    f = q["sat"] * (1 + (q["sat_green"] - 1) * green_w) * (1 + (q["sat_blue"] - 1) * blue_w)
    f = f * (1 - wm) + q["sat_warm"] * wm
    h = h - q["green_shift"] * green_w                        # toward olive/yellow
    C = C * f
    hr = np.radians(h)
    a, b = C * np.cos(hr), C * np.sin(hr)

    # 6. split toning (shadows slate, highlights as given), kept off warm lights
    sw = np.clip(1 - L / 0.55, 0, 1) ** 1.5
    hw = np.clip((L - 0.6) / 0.4, 0, 1) ** 1.5
    a = a + (q["split_shadow"][0] * sw + q["split_high"][0] * hw) * (1 - wm)
    b = b + (q["split_shadow"][1] * sw + q["split_high"][1] * hw) * (1 - wm)

    if q["bw"]:
        a = a * 0; b = b * 0

    lab = np.dstack([np.clip(L, 0, 1) * 100, a, b]).astype(np.float32)
    img = np.clip(cv2.cvtColor(lab, cv2.COLOR_Lab2RGB), 0, 1)

    # 7. vignette in linear light
    if q["vignette"]:
        hh, ww = img.shape[:2]
        yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)
        d = np.sqrt(((xx - ww / 2) / (ww / 2)) ** 2 + ((yy - hh / 2) / (hh / 2)) ** 2) / np.sqrt(2)
        v = 2.0 ** (-q["vignette"] * 2.2 * np.clip(d - 0.35, 0, None) ** 2 / 0.42)
        img = lin_to_srgb(srgb_to_lin(img) * v[..., None])

    # 8. fine luminance grain (strongest in midtones), also breaks up banding
    rng = np.random.default_rng(q["seed"])
    if q["grain"]:
        n = rng.standard_normal(img.shape[:2]).astype(np.float32)
        n = cv2.GaussianBlur(n, (0, 0), 0.7 * max(img.shape[:2]) / 4000 + 0.4)
        n /= n.std() + 1e-6
        Y = img.mean(axis=2)
        amp = q["grain"] * (0.35 + 0.65 * (1 - np.abs(Y - 0.5) * 2))
        img = img + (n * amp)[..., None]
    # sub-LSB dither against banding
    img = img + rng.uniform(-0.5, 0.5, img.shape).astype(np.float32) / 255.0
    return (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)
