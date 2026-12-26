"""Generate crisp, compact, seamless PBR textures and architectural signage for CIT Chennai v6 upgrade.

Run with project venv Python (has Pillow & numpy):
    D:\downloads in D\CIT_3D_CAMPUS-RESTART\.venv\Scripts\python.exe generate_pbr_upgrade_v6.py
"""
from __future__ import annotations

import math
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

TEX_DIR = r"D:\downloads in D\CIT_3D_CAMPUS-RESTART\Anti Gravity\06_blender_3d\v6_clean_build\textures"
os.makedirs(TEX_DIR, exist_ok=True)


def _get_font(size: int, bold: bool = True):
    cands = [
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\calibrib.ttf",
    ]
    for c in cands:
        if os.path.exists(c):
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def _seamless_noise(h: int, w: int, seed: int, blur: float = 2.0) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = rng.random((h, w), dtype=np.float32)
    img = Image.fromarray((n * 255).astype(np.uint8), mode="L")
    # Wrap-friendly blur via tiling 3x3
    big = Image.new("L", (w * 3, h * 3))
    for oy in (0, h, h * 2):
        for ox in (0, w, w * 2):
            big.paste(img, (ox, oy))
    big = big.filter(ImageFilter.GaussianBlur(blur))
    crop = big.crop((w, h, w * 2, h * 2))
    arr = np.asarray(crop, dtype=np.float32) / 255.0
    mn, mx = arr.min(), arr.max()
    return (arr - mn) / max(mx - mn, 1e-5)


def _height_to_normal(height: np.ndarray, strength: float = 2.5) -> Image.Image:
    dy = np.roll(height, -1, axis=0) - np.roll(height, 1, axis=0)
    dx = np.roll(height, -1, axis=1) - np.roll(height, 1, axis=1)
    nx = -dx * strength
    ny = dy * strength
    nz = np.ones_like(height)
    norm = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-6
    rgb = np.stack([
        (nx / norm * 0.5 + 0.5) * 255.0,
        (ny / norm * 0.5 + 0.5) * 255.0,
        (nz / norm * 0.5 + 0.5) * 255.0,
    ], axis=-1).clip(0, 255).astype(np.uint8)
    return Image.fromarray(rgb, mode="RGB")


def make_solar_clean() -> None:
    """Crisp orthographic photovoltaic solar panel array (replaces skewed 802 KB photo)."""
    w, h = 512, 256
    img = Image.new("RGB", (w, h), (168, 174, 180))  # aluminum outer frame
    dr = ImageDraw.Draw(img)
    n_cols, n_rows = 8, 4
    pad = 4
    cw = (w - pad * (n_cols + 1)) / n_cols
    rh = (h - pad * (n_rows + 1)) / n_rows
    for r in range(n_rows):
        for c in range(n_cols):
            x0 = int(pad + c * (cw + pad))
            y0 = int(pad + r * (rh + pad))
            x1 = int(x0 + cw)
            y1 = int(y0 + rh)
            # Deep monocrystalline navy-indigo silicon cells with subtle sheen
            dr.rectangle((x0, y0, x1, y1), fill=(18, 34, 68))
            # Sub-cell busbars (fine silver lines)
            for sc in range(1, 3):
                sx = int(x0 + (x1 - x0) * sc / 3)
                dr.line((sx, y0, sx, y1), fill=(58, 86, 128), width=1)
            for sr in range(1, 3):
                sy = int(y0 + (y1 - y0) * sr / 3)
                dr.line((x0, sy, x1, sy), fill=(140, 152, 172), width=1)
            # Subtle specular cell variation
            if (r + c) % 2 == 0:
                dr.rectangle((x0 + 2, y0 + 2, x1 - 2, y1 - 2), outline=(36, 62, 108), width=1)
    img.save(os.path.join(TEX_DIR, "pbr_solar_clean.png"), optimize=True)


def make_corrugated_metal() -> None:
    """Standing-seam / ribbed corrugated galvanized steel roof texture + normal map."""
    w, h = 256, 256
    x = np.linspace(0, 1, w, endpoint=False)[None, :]
    ribs = 0.5 + 0.5 * np.sin(2.0 * math.pi * x * 16.0)
    ribs = np.broadcast_to(ribs, (h, w)).copy()
    fine = _seamless_noise(h, w, seed=41, blur=1.2)
    streak = _seamless_noise(h, w, seed=42, blur=5.0)
    # Slight vertical weathering streaks
    streak = np.repeat(streak[:1, :], h, axis=0) * 0.4 + streak * 0.6
    ht = np.clip(ribs * 0.78 + fine * 0.14 + streak * 0.08, 0.0, 1.0)

    # Neutral bright grey so material color tint controls silver vs blue metal cleanly!
    base = 0.62 + 0.24 * ribs + 0.08 * (fine - 0.5) - 0.07 * streak
    rgb = np.stack([base * 0.99, base * 1.0, base * 1.02], axis=-1)
    Image.fromarray((rgb * 255).clip(0, 255).astype(np.uint8)).save(
        os.path.join(TEX_DIR, "pbr_corrugated_metal_albedo.png"), optimize=True
    )
    _height_to_normal(ht, strength=4.2).save(
        os.path.join(TEX_DIR, "pbr_corrugated_metal_nrm.png"), optimize=True
    )


def make_cricket_turf_striped() -> None:
    """Mowed alternating lawn stripes with rich grass micro-grain & subtle dry soil wear."""
    w, h = 512, 512
    y_idx = np.linspace(0, 1, h, endpoint=False)[:, None]
    stripe = (np.floor(y_idx * 10.0) % 2 == 0).astype(np.float32)
    stripe = np.broadcast_to(stripe, (h, w))
    n_lo = _seamless_noise(h, w, seed=101, blur=6.0)
    n_hi = _seamless_noise(h, w, seed=102, blur=0.9)

    r = 0.15 + 0.045 * stripe + 0.06 * n_lo + 0.04 * (n_hi - 0.5)
    g = 0.34 + 0.075 * stripe + 0.05 * n_lo + 0.05 * (n_hi - 0.5)
    b = 0.11 + 0.018 * stripe + 0.03 * n_lo + 0.025 * (n_hi - 0.5)
    rgb = np.stack([r, g, b], axis=-1)
    Image.fromarray((rgb * 255).clip(0, 255).astype(np.uint8)).save(
        os.path.join(TEX_DIR, "pbr_cricket_turf_striped.png"), optimize=True
    )


def make_window_cit_glass() -> None:
    """Architectural 2x2 green-tinted glass window with sky reflection gradient & dark interior depth."""
    w, h = 256, 256
    img = Image.new("RGB", (w, h), (18, 32, 34))
    arr = np.zeros((h, w, 3), dtype=np.float32)
    yy = np.linspace(0, 1, h)[:, None]
    xx = np.linspace(0, 1, w)[None, :]
    # Upper sky reflection + soft diagonal specular band + dark room depth at bottom
    refl = np.clip(1.0 - yy * 1.15, 0.0, 1.0)
    diag = np.exp(-((xx * 0.8 + yy * 0.55 - 0.55) / 0.18) ** 2) * 0.32
    # Subtle venetian/curtain vertical variation inside
    curt = 0.04 * np.sin(xx * math.pi * 10.0)
    arr[:, :, 0] = 0.08 + 0.22 * refl + 0.38 * diag + curt
    arr[:, :, 1] = 0.20 + 0.32 * refl + 0.42 * diag + curt
    arr[:, :, 2] = 0.22 + 0.36 * refl + 0.44 * diag + curt
    img = Image.fromarray((arr * 255).clip(0, 255).astype(np.uint8))
    dr = ImageDraw.Draw(img)
    # Dark aluminum outer frame + 2x2 transom/mullion crossbars
    fc = (24, 28, 32)
    dr.rectangle((0, 0, w - 1, h - 1), outline=fc, width=10)
    dr.line((w // 2, 0, w // 2, h), fill=fc, width=7)
    dr.line((0, int(h * 0.38), w, int(h * 0.38)), fill=fc, width=6)
    img.save(os.path.join(TEX_DIR, "pbr_window_cit_glass.png"), optimize=True)


def make_thatch_albedo() -> None:
    """Warm layered woven palm-leaf thatch texture for Student Huts."""
    w, h = 256, 256
    n1 = _seamless_noise(h, w, seed=77, blur=0.8)
    n2 = _seamless_noise(h, w, seed=78, blur=3.5)
    # Vertical fiber streaking
    y = np.linspace(0, 1, h, endpoint=False)[:, None]
    tiers = 0.5 + 0.5 * np.sin(2.0 * math.pi * y * 6.0)
    streaks = np.repeat(_seamless_noise(16, w, seed=79, blur=0.5), h // 16, axis=0)
    val = 0.65 * streaks + 0.25 * n1 + 0.10 * tiers
    r = 0.42 + 0.26 * val + 0.06 * (n2 - 0.5)
    g = 0.30 + 0.20 * val + 0.05 * (n2 - 0.5)
    b = 0.15 + 0.10 * val
    rgb = np.stack([r, g, b], axis=-1)
    Image.fromarray((rgb * 255).clip(0, 255).astype(np.uint8)).save(
        os.path.join(TEX_DIR, "pbr_thatch_albedo.png"), optimize=True
    )


def make_oat_granite() -> None:
    """Speckled architectural granite texture for OAT steps & plinths."""
    w, h = 256, 256
    n1 = _seamless_noise(h, w, seed=91, blur=0.6)
    n2 = _seamless_noise(h, w, seed=92, blur=2.2)
    base = 0.32 + 0.18 * n1 + 0.09 * n2
    rgb = np.stack([base * 1.0, base * 1.02, base * 1.05], axis=-1)
    Image.fromarray((rgb * 255).clip(0, 255).astype(np.uint8)).save(
        os.path.join(TEX_DIR, "pbr_oat_granite.png"), optimize=True
    )


def make_parking_asphalt() -> None:
    """Dark weathered parking lot asphalt with fine mineral aggregate & subtle oil variation."""
    w, h = 256, 256
    n1 = _seamless_noise(h, w, seed=55, blur=0.6)
    n2 = _seamless_noise(h, w, seed=56, blur=5.5)
    base = 0.20 + 0.10 * n1 + 0.06 * (n2 - 0.5)
    rgb = np.stack([base * 0.98, base * 0.99, base * 1.02], axis=-1)
    Image.fromarray((rgb * 255).clip(0, 255).astype(np.uint8)).save(
        os.path.join(TEX_DIR, "pbr_parking_asphalt.png"), optimize=True
    )


def make_clean_sign(
    fname: str,
    title: str,
    subtitle: str,
    bg_rgb=(18, 52, 108),
    accent_rgb=(234, 182, 32),
    text_rgb=(255, 255, 255),
    size=(768, 160),
) -> None:
    w, h = size
    img = Image.new("RGB", (w, h), bg_rgb)
    dr = ImageDraw.Draw(img)
    # Crisp outer frame & top/bottom accent stripes
    dr.rectangle((4, 4, w - 5, h - 5), outline=accent_rgb, width=4)
    dr.rectangle((0, h - 10, w, h), fill=accent_rgb)
    f_title = _get_font(int(h * 0.34), bold=True)
    f_sub = _get_font(int(h * 0.17), bold=False)

    tb = dr.textbbox((0, 0), title, font=f_title)
    tw, th = tb[2] - tb[0], tb[3] - tb[1]
    dr.text(((w - tw) / 2, h * 0.22 - th * 0.12), title, fill=text_rgb, font=f_title)

    sb = dr.textbbox((0, 0), subtitle, font=f_sub)
    sw = sb[2] - sb[0]
    dr.text(((w - sw) / 2, h * 0.64), subtitle, fill=accent_rgb, font=f_sub)
    img.save(os.path.join(TEX_DIR, fname), optimize=True)


def main() -> None:
    make_solar_clean()
    make_corrugated_metal()
    make_cricket_turf_striped()
    make_window_cit_glass()
    make_thatch_albedo()
    make_oat_granite()
    make_parking_asphalt()

    make_clean_sign("sign_gate_west_side.png", "CIT CHENNAI - WEST GATE", "SECONDARY CAMPUS ENTRANCE", (16, 48, 98), (235, 185, 36))
    make_clean_sign("sign_oat_header.png", "OPEN AIR THEATRE", "CIT CAMPUS AMPHITHEATRE", (38, 44, 54), (242, 166, 36))
    make_clean_sign("sign_flame_gym_ext.png", "FLAME FITNESS STUDIO", "CAMPUS GYMNASIUM  |  2,128 SQ.FT", (24, 26, 30), (144, 218, 28))
    make_clean_sign("sign_arusuvai_food.png", "ARUSUVAI FOOD COURT", "MAIN CAMPUS CANTEEN & DINING", (148, 28, 28), (250, 198, 42))
    make_clean_sign("sign_canteen_apoorva.png", "APOORVA & C2C CANTEEN", "REFRESHMENTS & SNACKS", (22, 92, 68), (246, 206, 62))
    make_clean_sign("sign_park_mini.png", "CIT MINI PARK", "GREEN RESTING & SHADE PLAZA", (24, 84, 48), (242, 224, 152))
    print("Generated upgraded PBR textures & clean signs in", TEX_DIR)


if __name__ == "__main__":
    main()
