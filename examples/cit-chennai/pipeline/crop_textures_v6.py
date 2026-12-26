"""Clean Texture Extractor & Procedural PBR Detail Map Generator for CIT Chennai v6_clean_build.

Self-contained in v6_clean_build/textures/ (NEVER reads v5_clean_build/textures_real/).
Crops artifact-free, person-free, watermark-free architectural textures from verified CIT media
and generates seamless PBR normal/roughness/albedo maps, chainlink RGBA, radial-feathered Esri
satellite context, and 2025-2026 CoE/ILP/Mess signage cards.
"""
from __future__ import annotations

import math
import os
import sys
from typing import Iterable, TYPE_CHECKING

if TYPE_CHECKING:
    import numpy as np
    from PIL import Image, ImageFont

ROOT = r"D:\downloads in D\CIT_3D_CAMPUS-RESTART\Anti Gravity"
V6_ROOT = os.path.join(ROOT, "06_blender_3d", "v6_clean_build")
TEX_DIR_V6 = os.path.join(V6_ROOT, "textures")


def _crop_save(
    rel_path: str,
    box_frac: tuple[float, float, float, float],
    out_name: str,
    out_dir: str,
    size: tuple[int, int] | None = None,
    enhance_color: float = 1.0,
    enhance_contrast: float = 1.0,
) -> str:
    from PIL import Image, ImageEnhance
    src = os.path.join(ROOT, rel_path)
    im = Image.open(src).convert("RGB")
    w, h = im.size
    x0, y0, x1, y1 = box_frac
    crop = im.crop((int(w * x0), int(h * y0), int(w * x1), int(h * y1)))
    if enhance_color != 1.0:
        crop = ImageEnhance.Color(crop).enhance(enhance_color)
    if enhance_contrast != 1.0:
        crop = ImageEnhance.Contrast(crop).enhance(enhance_contrast)
    if size:
        crop = crop.resize(size, Image.Resampling.LANCZOS)
    dst = os.path.join(out_dir, out_name)
    crop.save(dst, optimize=True)
    return dst


def _warp_quad_save(
    rel_path: str,
    pts_frac: list[tuple[float, float]],
    out_name: str,
    out_dir: str,
    size: tuple[int, int],
) -> str:
    import cv2
    import numpy as np
    src = os.path.join(ROOT, rel_path)
    im = cv2.imread(src)
    if im is None:
        raise FileNotFoundError(f"Missing image: {src}")
    h, w = im.shape[:2]
    pts_src = np.float32([[px * w, py * h] for px, py in pts_frac])
    tw, th = size
    pts_dst = np.float32([[0, 0], [tw, 0], [tw, th], [0, th]])
    M = cv2.getPerspectiveTransform(pts_src, pts_dst)
    warp = cv2.warpPerspective(im, M, (tw, th), flags=cv2.INTER_LANCZOS4)
    dst = os.path.join(out_dir, out_name)
    cv2.imwrite(dst, warp)
    return dst


def _load_font(size: int, bold: bool = True):
    from PIL import ImageFont
    candidates = [
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\calibrib.ttf" if bold else r"C:\Windows\Fonts\calibri.ttf",
    ]
    for fp in candidates:
        if os.path.exists(fp):
            try:
                return ImageFont.truetype(fp, size)
            except Exception:
                pass
    return ImageFont.load_default()


def _make_sign_card(
    out_dir: str,
    out_name: str,
    title: str,
    subtitle: str,
    bg_rgb: tuple[int, int, int],
    accent_rgb: tuple[int, int, int],
    text_rgb: tuple[int, int, int] = (255, 255, 255),
    badge: str = "CIT CHENNAI",
    size: tuple[int, int] = (1024, 256),
) -> str:
    import numpy as np
    from PIL import Image, ImageDraw
    w, h = size
    im = Image.new("RGB", (w, h), bg_rgb)
    dr = ImageDraw.Draw(im)

    # Subtle vertical architectural gradient
    arr = np.array(im, dtype=np.float32)
    grad = np.linspace(1.06, 0.88, h, dtype=np.float32)[:, None, None]
    arr = np.clip(arr * grad, 0, 255).astype(np.uint8)
    im = Image.fromarray(arr)
    dr = ImageDraw.Draw(im)

    # Frame & accent bar
    dr.rectangle([0, 0, w - 1, h - 1], outline=accent_rgb, width=8)
    dr.rectangle([16, 16, 38, h - 17], fill=accent_rgb)

    f_badge = _load_font(26, bold=True)
    f_title = _load_font(50, bold=True)
    f_sub = _load_font(30, bold=False)

    # Badge pill
    dr.rounded_rectangle([64, 26, 290, 68], radius=8, fill=accent_rgb)
    dr.text((80, 32), badge, fill=(18, 22, 28) if sum(accent_rgb) > 420 else (255, 255, 255), font=f_badge)

    # Fit title cleanly
    cur_sz = 50
    while cur_sz >= 26:
        f_t = _load_font(cur_sz, bold=True)
        bbox = dr.textbbox((0, 0), title, font=f_t)
        if (bbox[2] - bbox[0]) <= (w - 110):
            f_title = f_t
            break
        cur_sz -= 4

    dr.text((64, 86), title, fill=text_rgb, font=f_title)
    dr.text((64, 168), subtitle, fill=accent_rgb if sum(accent_rgb) > 300 else (225, 232, 240), font=f_sub)

    dst = os.path.join(out_dir, out_name)
    im.save(dst, optimize=True)
    return dst


def _make_clean_barricade_banner(out_dir: str, out_name: str = "real_barricade_banner_nirf.png") -> str:
    """Create crisp CIT NIRF 175th Rank barricade banner (combining clean cropped NIRF badges w/o helmet overlap)."""
    from PIL import Image, ImageDraw
    src = os.path.join(ROOT, "02_social_2025_2026_clean/youtube_frames_2025_2026/yt_0139_campus_tour.jpg")
    im = Image.open(src).convert("RGB")
    w, h = im.size
    # Clean right 60% of banner (NAAC A+ & NIRF 175th Rank badges, zero motorcycle helmet)
    right_crop = im.crop((int(w * 0.658), int(h * 0.772), int(w * 0.776), int(h * 0.928))).resize((340, 256), Image.Resampling.LANCZOS)

    canvas = Image.new("RGB", (640, 256), (14, 34, 82))
    canvas.paste(right_crop, (300, 0))
    dr = ImageDraw.Draw(canvas)
    f_h = _load_font(28, bold=True)
    f_s = _load_font(20, bold=False)
    f_b = _load_font(44, bold=True)
    dr.rectangle([0, 0, 300, 256], fill=(14, 34, 82))
    dr.rectangle([8, 8, 631, 247], outline=(235, 185, 25), width=4)
    dr.text((22, 24), "CHENNAI INSTITUTE", fill=(255, 255, 255), font=f_h)
    dr.text((22, 56), "OF TECHNOLOGY", fill=(245, 198, 34), font=f_h)
    dr.rounded_rectangle([24, 108, 128, 178], radius=10, fill=(215, 42, 36))
    dr.text((40, 120), "A+", fill=(255, 255, 255), font=f_b)
    dr.text((144, 114), "NAAC Accredited", fill=(230, 236, 245), font=f_s)
    dr.text((144, 144), "NBA Programs", fill=(230, 236, 245), font=f_s)
    dr.text((24, 202), "Autonomous | TNEA Code: 1399", fill=(210, 222, 240), font=f_s)
    dst = os.path.join(out_dir, out_name)
    canvas.save(dst, optimize=True)
    return dst


def _make_clean_hc_checker(out_dir: str, out_name: str = "real_hc_cit_checker.png") -> str:
    """Tile person-free CIT butterfly checker square from web_health_cente_0001."""
    from PIL import Image
    src = os.path.join(ROOT, "01_website_infrastructure/health_center/web_health_cente_0001_health_center.jpg")
    im = Image.open(src).convert("RGB")
    w, h = im.size
    tile_grn = im.crop((int(w * 0.328), int(h * 0.005), int(w * 0.492), int(h * 0.172))).resize((192, 192), Image.Resampling.LANCZOS)
    tile_wht = im.crop((int(w * 0.506), int(h * 0.005), int(w * 0.612), int(h * 0.145))).resize((192, 192), Image.Resampling.LANCZOS)
    cw, ch = 192 * 4, 192 * 3
    out = Image.new("RGB", (cw, ch))
    for r in range(3):
        for c in range(4):
            out.paste(tile_wht if (r + c) % 2 == 0 else tile_grn, (c * 192, r * 192))
    out = out.resize((512, 384), Image.Resampling.LANCZOS)
    dst = os.path.join(out_dir, out_name)
    out.save(dst, optimize=True)
    return dst


def _make_chainlink_alpha(out_dir: str, out_name: str = "chainlink_fence_alpha.png") -> str:
    from PIL import Image, ImageDraw
    sz = 512
    im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    step = 32
    wire = (74, 80, 86, 240)
    hi = (135, 142, 148, 220)
    for k in range(-sz, sz * 2, step):
        dr.line([(k, 0), (k + sz, sz)], fill=wire, width=3)
        dr.line([(k + 1, 0), (k + sz + 1, sz)], fill=hi, width=1)
        dr.line([(k, sz), (k + sz, 0)], fill=wire, width=3)
        dr.line([(k + 1, sz), (k + sz + 1, 0)], fill=hi, width=1)
    dst = os.path.join(out_dir, out_name)
    im.save(dst)
    return dst


def _make_feathered_satellite(out_dir: str) -> str:
    """Create radial-feathered RGBA satellite context texture (fades smoothly at edges into surrounding terrain)."""
    import numpy as np
    from PIL import Image
    src = os.path.join(ROOT, "05_blueprint", "esri_satellite_cit.jpg")
    im = Image.open(src).convert("RGBA")
    w, h = im.size
    arr = np.array(im, dtype=np.uint8)
    yy, xx = np.mgrid[0:h, 0:w]
    nx = (xx - w * 0.5) / (w * 0.5)
    ny = (yy - h * 0.5) / (h * 0.5)
    # Elliptical normalized distance so all 4 edges reach alpha=0 smoothly before boundary
    rad = np.sqrt(nx * nx + ny * ny)
    # Smoothstep fade from r=0.68 (opaque) -> r=0.98 (transparent)
    t = np.clip((rad - 0.68) / 0.30, 0.0, 1.0)
    alpha = (1.0 - (t * t * (3.0 - 2.0 * t))) * 255.0
    arr[:, :, 3] = alpha.astype(np.uint8)
    dst = os.path.join(out_dir, "esri_satellite_context.png")
    Image.fromarray(arr, mode="RGBA").save(dst, optimize=True)
    return dst


def _height_to_normal(height_f, strength: float = 2.0):
    """Convert tileable float32 [0,1] heightmap into tangent-space RGB normal map."""
    import numpy as np
    from PIL import Image
    dx = (np.roll(height_f, -1, axis=1) - np.roll(height_f, 1, axis=1)) * 0.5 * strength
    dy = (np.roll(height_f, -1, axis=0) - np.roll(height_f, 1, axis=0)) * 0.5 * strength
    dz = np.ones_like(height_f)
    ln = np.sqrt(dx * dx + dy * dy + dz * dz) + 1e-8
    nx = (-dx / ln) * 0.5 + 0.5
    ny = (-dy / ln) * 0.5 + 0.5
    nz = (dz / ln) * 0.5 + 0.5
    rgb = np.stack([nx, ny, nz], axis=-1)
    return Image.fromarray(np.clip(rgb * 255.0, 0, 255).astype(np.uint8), mode="RGB")


def _tileable_fbm(sz: int, seed: int, octaves: Iterable[tuple[int, float]]):
    """Deterministic tileable multi-octave value noise via periodic bicubic upsampling."""
    import cv2
    import numpy as np
    rng = np.random.default_rng(seed)
    acc = np.zeros((sz, sz), dtype=np.float32)
    w_sum = 0.0
    for grid, weight in octaves:
        base = rng.random((grid, grid), dtype=np.float32)
        # Pad 1 pixel periodically for seamless resize
        padded = np.pad(base, 1, mode="wrap")
        up = cv2.resize(padded, (sz + int(2 * sz / grid), sz + int(2 * sz / grid)), interpolation=cv2.INTER_CUBIC)
        off = int(sz / grid)
        crop = up[off:off + sz, off:off + sz]
        acc += crop * weight
        w_sum += weight
    acc /= max(w_sum, 1e-6)
    acc = (acc - acc.min()) / max(float(acc.max() - acc.min()), 1e-6)
    return acc


def _generate_pbr_detail_maps(out_dir: str) -> dict[str, str]:
    """Generate seamless tileable PBR maps (normal, roughness, albedo) for photorealistic campus surfaces."""
    import cv2
    import numpy as np
    from PIL import Image
    paths: dict[str, str] = {}
    sz = 512

    # 1. Architectural stucco normal & roughness
    stucco_h = _tileable_fbm(sz, 101, [(8, 0.35), (24, 0.35), (64, 0.20), (128, 0.10)])
    _height_to_normal(stucco_h, strength=1.8).save(os.path.join(out_dir, "pbr_stucco_nrm.png"))
    rough = np.clip(155.0 + (stucco_h - 0.5) * 70.0, 110, 225).astype(np.uint8)
    Image.fromarray(rough, mode="L").save(os.path.join(out_dir, "pbr_stucco_rough.png"))
    paths["pbr_stucco_nrm.png"] = os.path.join(out_dir, "pbr_stucco_nrm.png")
    paths["pbr_stucco_rough.png"] = os.path.join(out_dir, "pbr_stucco_rough.png")

    # 2. Asphalt aggregate albedo, normal, roughness
    asp_h = _tileable_fbm(sz, 202, [(12, 0.25), (48, 0.35), (128, 0.40)])
    fine = _tileable_fbm(sz, 203, [(128, 0.5), (256, 0.5)])
    asp_comb = 0.6 * asp_h + 0.4 * fine
    asp_rgb = np.stack([
        np.clip(42.0 + asp_comb * 38.0, 24, 96),
        np.clip(44.0 + asp_comb * 38.0, 25, 98),
        np.clip(48.0 + asp_comb * 40.0, 28, 105),
    ], axis=-1).astype(np.uint8)
    Image.fromarray(asp_rgb, mode="RGB").save(os.path.join(out_dir, "pbr_asphalt_albedo.png"))
    _height_to_normal(asp_comb, strength=2.6).save(os.path.join(out_dir, "pbr_asphalt_nrm.png"))
    asp_r = np.clip(175.0 + (0.5 - asp_comb) * 60.0, 130, 238).astype(np.uint8)
    Image.fromarray(asp_r, mode="L").save(os.path.join(out_dir, "pbr_asphalt_rough.png"))
    paths["pbr_asphalt_albedo.png"] = os.path.join(out_dir, "pbr_asphalt_albedo.png")
    paths["pbr_asphalt_nrm.png"] = os.path.join(out_dir, "pbr_asphalt_nrm.png")
    paths["pbr_asphalt_rough.png"] = os.path.join(out_dir, "pbr_asphalt_rough.png")

    # 3. Interlocking red/terracotta/charcoal herringbone paver (Mini Park 002657 & walkways)
    pw, ph = 512, 512
    paver_alb = np.full((ph, pw, 3), (72, 68, 66), dtype=np.float32)  # mortar joints
    paver_h = np.full((ph, pw), 0.15, dtype=np.float32)
    rng = np.random.default_rng(303)
    cell = 64  # each herringbone repeat unit
    brick_l, brick_w, gap = 58, 27, 3
    palette = [(168, 64, 48), (154, 58, 44), (176, 74, 54), (128, 124, 120)]
    for gy in range(-1, ph // cell + 2):
        for gx in range(-1, pw // cell + 2):
            for rot, ox, oy in ((0, 0, 0), (1, 32, 0), (0, 32, 32), (1, 0, 32)):
                col = palette[int(rng.integers(0, len(palette)))]
                x0 = gx * cell + ox
                y0 = gy * cell + oy
                bw, bh = (brick_l, brick_w) if rot == 0 else (brick_w, brick_l)
                for tx in range(x0 + gap, x0 + bw - gap):
                    for ty in range(y0 + gap, y0 + bh - gap):
                        mx, my = tx % pw, ty % ph
                        paver_alb[my, mx] = col
                        paver_h[my, mx] = 0.85
    stone_n = _tileable_fbm(sz, 304, [(32, 0.4), (96, 0.6)])
    paver_alb = np.clip(paver_alb * (0.88 + 0.24 * stone_n[:, :, None]), 0, 255).astype(np.uint8)
    paver_h = np.clip(paver_h * (0.85 + 0.15 * stone_n), 0, 1)
    Image.fromarray(paver_alb, mode="RGB").save(os.path.join(out_dir, "pbr_herringbone_albedo.png"))
    _height_to_normal(paver_h, strength=3.0).save(os.path.join(out_dir, "pbr_herringbone_nrm.png"))
    paths["pbr_herringbone_albedo.png"] = os.path.join(out_dir, "pbr_herringbone_albedo.png")
    paths["pbr_herringbone_nrm.png"] = os.path.join(out_dir, "pbr_herringbone_nrm.png")

    # 4. Mowed Chennai cricket/sports turf albedo & normal
    turf_n = _tileable_fbm(sz, 404, [(8, 0.30), (32, 0.35), (128, 0.35)])
    yy, xx = np.mgrid[0:sz, 0:sz]
    mow_stripe = 0.06 * np.sin((xx / sz) * 2.0 * math.pi * 4.0)
    turf_rgb = np.stack([
        np.clip((48.0 + turf_n * 38.0) * (1.0 + mow_stripe), 22, 115),
        np.clip((92.0 + turf_n * 54.0) * (1.0 + mow_stripe), 45, 165),
        np.clip((32.0 + turf_n * 24.0) * (1.0 + mow_stripe), 15, 78),
    ], axis=-1).astype(np.uint8)
    Image.fromarray(turf_rgb, mode="RGB").save(os.path.join(out_dir, "pbr_turf_albedo.png"))
    _height_to_normal(turf_n, strength=2.2).save(os.path.join(out_dir, "pbr_turf_nrm.png"))
    paths["pbr_turf_albedo.png"] = os.path.join(out_dir, "pbr_turf_albedo.png")
    paths["pbr_turf_nrm.png"] = os.path.join(out_dir, "pbr_turf_nrm.png")

    # 5. Terracotta sunshade/roof tile albedo & normal
    tc_n = _tileable_fbm(sz, 505, [(16, 0.4), (64, 0.6)])
    rib = 0.5 + 0.5 * np.sin((np.arange(sz)[None, :] / sz) * 2.0 * math.pi * 16.0)
    tc_h = 0.65 * rib + 0.35 * tc_n
    tc_rgb = np.stack([
        np.clip(142.0 + tc_h * 45.0, 95, 205),
        np.clip(62.0 + tc_h * 26.0, 40, 105),
        np.clip(38.0 + tc_h * 18.0, 22, 70),
    ], axis=-1).astype(np.uint8)
    Image.fromarray(tc_rgb, mode="RGB").save(os.path.join(out_dir, "pbr_terracotta_albedo.png"))
    _height_to_normal(tc_h, strength=2.5).save(os.path.join(out_dir, "pbr_terracotta_nrm.png"))
    paths["pbr_terracotta_albedo.png"] = os.path.join(out_dir, "pbr_terracotta_albedo.png")
    paths["pbr_terracotta_nrm.png"] = os.path.join(out_dir, "pbr_terracotta_nrm.png")

    # 6. Realistic tropical tree bark albedo & normal
    bark_n = _tileable_fbm(sz, 606, [(8, 0.3), (32, 0.4), (96, 0.3)])
    bark_v = _tileable_fbm(sz, 607, [(4, 0.2), (64, 0.8)])
    # Stretch vertically for bark fissures
    bark_fiss = cv2.resize(bark_v[:sz // 2, :], (sz, sz), interpolation=cv2.INTER_CUBIC)
    bark_h = 0.55 * bark_fiss + 0.45 * bark_n
    bark_rgb = np.stack([
        np.clip(54.0 + bark_h * 44.0, 28, 118),
        np.clip(42.0 + bark_h * 34.0, 20, 95),
        np.clip(30.0 + bark_h * 24.0, 14, 72),
    ], axis=-1).astype(np.uint8)
    Image.fromarray(bark_rgb, mode="RGB").save(os.path.join(out_dir, "pbr_bark_albedo.png"))
    _height_to_normal(bark_h, strength=3.0).save(os.path.join(out_dir, "pbr_bark_nrm.png"))
    paths["pbr_bark_albedo.png"] = os.path.join(out_dir, "pbr_bark_albedo.png")
    paths["pbr_bark_nrm.png"] = os.path.join(out_dir, "pbr_bark_nrm.png")

    return paths


def extract_all_textures(out_dir: str = TEX_DIR_V6) -> dict[str, str]:
    """Extract all clean architectural, signage, satellite, and PBR detail textures into v6_clean_build/textures/."""
    os.makedirs(out_dir, exist_ok=True)
    out: dict[str, str] = {}

    yt139 = "02_social_2025_2026_clean/youtube_frames_2025_2026/yt_0139_campus_tour.jpg"
    yt140 = "02_social_2025_2026_clean/youtube_frames_2025_2026/yt_0140_campus_tour.jpg"
    yt236 = "02_social_2025_2026_clean/youtube_frames_2025_2026/yt_0236_campus_tour.jpg"
    yt336 = "02_social_2025_2026_clean/youtube_frames_2025_2026/yt_0336_campus_tour_coe.jpg"
    yt337 = "02_social_2025_2026_clean/youtube_frames_2025_2026/yt_0337_campus_tour_coe.jpg"
    yt893 = "02_social_2025_2026_clean/youtube_frames_2025_2026/yt_0893_kuka_new_facility.jpg"
    w4k   = "02_social_2025_2026_clean/linkedin_and_web_2025_2026/web_0019_cit_strapi.jpg"
    lib5  = "01_website_infrastructure/outer_campus_roads_temple_library_auditorium/web_outer_campus_0005_digital_library_resource.jpg"
    lib6  = "01_website_infrastructure/outer_campus_roads_temple_library_auditorium/web_outer_campus_0006_digital_library_resource.jpg"
    gym6  = "01_website_infrastructure/gym_and_sports/web_gym_and_spor_0006_flame_fitness_studio_1.jpg"
    tmp17 = "01_website_infrastructure/outer_campus_roads_temple_library_auditorium/web_outer_campus_0017_temple.jpg"

    # === 1. Main Gate & Front Axis ===
    out["real_gate_cit_blue_sign.png"] = _warp_quad_save(
        yt140, [(0.506, 0.436), (0.738, 0.391), (0.738, 0.448), (0.506, 0.480)],
        "real_gate_cit_blue_sign.png", out_dir, (1024, 160)
    )
    out["real_acp_panel_clean.png"] = _crop_save(
        yt140, (0.000, 0.115, 0.135, 0.255), "real_acp_panel_clean.png", out_dir, (512, 256)
    )
    out["real_chairman_poster.png"] = _warp_quad_save(
        yt140, [(0.512, 0.502), (0.606, 0.485), (0.606, 0.665), (0.512, 0.662)],
        "real_chairman_poster.png", out_dir, (256, 320)
    )
    out["real_tcs_ion_sign.png"] = _warp_quad_save(
        yt140, [(0.625, 0.590), (0.703, 0.578), (0.703, 0.658), (0.625, 0.664)],
        "real_tcs_ion_sign.png", out_dir, (320, 200)
    )
    out["real_charcoal_granite_wall.png"] = _crop_save(
        yt139, (0.012, 0.425, 0.125, 0.650), "real_charcoal_granite_wall.png", out_dir, (512, 512)
    )
    out["real_security_wood_slats.png"] = _crop_save(
        yt139, (0.510, 0.525, 0.552, 0.690), "real_security_wood_slats.png", out_dir, (256, 512)
    )
    out["real_barricade_banner_nirf.png"] = _make_clean_barricade_banner(out_dir)

    # === 2. Main Block M, Statue, Rooftop Sign, Solar & C-Wing Facade ===
    out["real_main_m_header_sign.png"] = _crop_save(
        yt236, (0.312, 0.382, 0.668, 0.456), "real_main_m_header_sign.png", out_dir, (1024, 160), enhance_contrast=1.08
    )
    out["real_statue_plaque_tamil.png"] = _crop_save(
        yt236, (0.574, 0.735, 0.635, 0.905), "real_statue_plaque_tamil.png", out_dir, (256, 384)
    )
    out["real_rooftop_green_cit_sign.png"] = _crop_save(
        w4k, (0.494, 0.478, 0.566, 0.541), "real_rooftop_green_cit_sign.png", out_dir, (512, 320), enhance_color=1.10
    )
    out["real_solar_array_rect.png"] = _warp_quad_save(
        w4k, [(0.068, 0.252), (0.192, 0.310), (0.154, 0.352), (0.032, 0.292)],
        "real_solar_array_rect.png", out_dir, (1024, 512)
    )
    out["real_cit_c_cream_yellow_facade.png"] = _crop_save(
        w4k, (0.735, 0.305, 0.840, 0.405), "real_cit_c_cream_yellow_facade.png", out_dir, (512, 512)
    )

    # === 3. Canteen, NIRF, Restroom, Gym, Temple, Library, KUKA, HC ===
    out["real_nirf_175_board.png"] = _crop_save(
        yt337, (0.000, 0.235, 0.178, 0.560), "real_nirf_175_board.png", out_dir, (512, 420)
    )
    out["real_restroom_sign.png"] = _crop_save(
        yt336, (0.476, 0.088, 0.542, 0.165), "real_restroom_sign.png", out_dir, (256, 160)
    )
    # Cropped strictly left of "Shree Creations World" watermark (x1 <= 0.695)
    out["real_snack_kiosk_front.png"] = _crop_save(
        yt336, (0.340, 0.255, 0.695, 0.725), "real_snack_kiosk_front.png", out_dir, (768, 512)
    )
    # Cropped strictly left of athlete standing in front of right edge (x1 <= 0.455)
    out["real_gym_banner_excuses.png"] = _crop_save(
        gym6, (0.195, 0.075, 0.455, 0.335), "real_gym_banner_excuses.png", out_dir, (768, 256)
    )
    # Perspective-rectified clean yellow Flame Fitness Studio banner (zero people)
    out["real_gym_banner_flame.png"] = _warp_quad_save(
        gym6, [(0.785, 0.315), (0.896, 0.335), (0.896, 0.388), (0.785, 0.368)],
        "real_gym_banner_flame.png", out_dir, (512, 160)
    )
    out["real_temple_gopuram_colors.png"] = _crop_save(
        tmp17, (0.680, 0.120, 0.850, 0.300), "real_temple_gopuram_colors.png", out_dir, (384, 384)
    )
    out["real_library_banner.png"] = _crop_save(
        lib5, (0.060, 0.060, 0.865, 0.255), "real_library_banner.png", out_dir, (1024, 220)
    )
    out["real_library_bookshelves.png"] = _crop_save(
        lib6, (0.010, 0.200, 0.350, 0.650), "real_library_bookshelves.png", out_dir, (512, 512)
    )
    out["real_kuka_poster.png"] = _crop_save(
        yt893, (0.072, 0.160, 0.180, 0.505), "real_kuka_poster.png", out_dir, (256, 512)
    )
    out["real_hc_cit_checker.png"] = _make_clean_hc_checker(out_dir)

    # === 4. Seamless Fence RGBA & Radial-Feathered Esri Satellite Context ===
    out["chainlink_fence_alpha.png"] = _make_chainlink_alpha(out_dir)
    out["esri_satellite_context.png"] = _make_feathered_satellite(out_dir)

    # === 5. 2025-2026 CoE / ILP / Operational Signage Cards ===
    out["sign_ilp_kalam.png"] = _make_sign_card(
        out_dir, "sign_ilp_kalam.png",
        "APJ ABDUL KALAM ILP CENTRE",
        "Innovative Learning Program | Zone E 3rd Floor (2025)",
        bg_rgb=(16, 48, 92), accent_rgb=(242, 186, 32), badge="2025 CENTRE",
    )
    out["sign_hcl_coe.png"] = _make_sign_card(
        out_dir, "sign_hcl_coe.png",
        "CIT - HCL CENTRE OF EXCELLENCE",
        "Embedded Systems & Imaging Technology | Blocks A-D",
        bg_rgb=(12, 66, 124), accent_rgb=(76, 194, 240), badge="HCL CoE",
    )
    out["sign_ai_centre.png"] = _make_sign_card(
        out_dir, "sign_ai_centre.png",
        "CENTRE FOR ARTIFICIAL INTELLIGENCE",
        "AI Research, Deep Learning & Data Systems | Blocks A-D",
        bg_rgb=(24, 30, 56), accent_rgb=(0, 204, 153), badge="AI CENTRE",
    )
    out["sign_tecc_taiwan.png"] = _make_sign_card(
        out_dir, "sign_tecc_taiwan.png",
        "TAIWAN EDUCATION CENTRE (TECC)",
        "CIT - Taiwan Academic & Semiconductor Collaboration",
        bg_rgb=(118, 22, 34), accent_rgb=(245, 208, 72), badge="TECC CIT",
    )
    out["sign_kaynes_semicon.png"] = _make_sign_card(
        out_dir, "sign_kaynes_semicon.png",
        "CIT - KAYNES SEMICONDUCTOR CoE",
        "Semiconductor Packaging, OSAT & VLSI Lab | Blocks A-D",
        bg_rgb=(26, 44, 62), accent_rgb=(246, 134, 38), badge="SEMICON CoE",
    )
    out["sign_new_mess.png"] = _make_sign_card(
        out_dir, "sign_new_mess.png",
        "NEW MESS HALL & FITNESS CENTRE",
        "Operational 3-Floor Dining & Gym Complex | Zone B",
        bg_rgb=(114, 48, 24), accent_rgb=(248, 196, 48), badge="ZONE B",
    )

    # === 6. Seamless Procedural PBR Detail Maps ===
    out.update(_generate_pbr_detail_maps(out_dir))
    return out


if __name__ == "__main__":
    res = extract_all_textures()
    print(f"Generated {len(res)} textures in {TEX_DIR_V6}:")
    for k in sorted(res):
        sz = os.path.getsize(res[k])
        print(f"  {k:36s} {sz:9d} bytes")
