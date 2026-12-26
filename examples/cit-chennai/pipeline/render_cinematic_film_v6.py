"""Render a ~2-minute (120s) 1280x720 HD cinematic multi-shot drone film of CIT Chennai v6
with smooth cross-dissolves, minimal architectural lower-third titles, and soft gentle music.

Phase 1 (Blender 5.3): Render 12 distinct eased camera shots to renders/cine_shots/shot_XX/frame_XXXX.png
Phase 2 (Python/PIL + ffmpeg): Generate subtle title overlays, blend each shot smoothly to 24 fps,
                               xfade-dissolve into a 120s film, and mux cit_cinematic_gentle_music.wav!
"""
from __future__ import annotations

import math
import os
import shutil
import subprocess
import sys
import time

V6_ROOT = r"D:\downloads in D\CIT_3D_CAMPUS-RESTART\Anti Gravity\06_blender_3d\v6_clean_build"
RENDERS_DIR = os.path.join(V6_ROOT, "renders")
SHOTS_DIR = os.path.join(RENDERS_DIR, "cine_shots")
MUSIC_WAV = os.path.join(RENDERS_DIR, "cit_cinematic_gentle_music.wav")
OUT_MP4 = os.path.join(RENDERS_DIR, "cit_campus_v6_cinematic_tour.mp4")

RES_X, RES_Y = 1280, 720
SAMPLES = 8
RAW_FRAMES_PER_SHOT = 36   # 12 * 36 = 432 true 3D HD frames (fast & crisp!)
SHOT_RAW_DUR = 10.85       # after 11 x 0.85s xfade overlaps => ~120.85s (~2:00!)
XFADE_DUR = 0.85
OUT_FPS = 24

# (id, title, subtitle, loc_start, loc_end, tgt_start, tgt_end, lens)
SHOTS = [
    ("01", "CHENNAI INSTITUTE OF TECHNOLOGY", "Sarathy Nagar, Kundrathur  •  3D Campus Aerial Film",
     (245.0, 215.0, 148.0), (118.0, 142.0, 86.0), (4.0, -135.0, 8.0), (14.0, -112.0, 8.0), 26.0),
    ("02", "MAIN ENTRANCE GATE", "SH 113 Boulevard & Palm-Lined Approach",
     (-18.0, 32.0, 8.8), (4.5, 14.0, 4.6), (2.0, -4.0, 3.0), (5.0, -34.0, 3.0), 28.0),
    ("03", "CAMPUS FRONT AXIS", "Health Centre  •  Vinayagar Temple  •  Day Scholar Dining Hall",
     (24.0, -16.0, 8.2), (22.0, -64.0, 6.4), (-14.0, -24.0, 2.5), (-14.0, -52.0, 2.5), 26.0),
    ("04", "CENTRAL FOUNTAIN", "Sculpted Three-Tier Granite Roundabout",
     (18.0, -61.0, 4.6), (-7.0, -61.5, 4.2), (5.2, -70.0, 2.1), (5.2, -70.0, 2.2), 30.0),
    ("05", "MAIN BLOCK & MINI PARK", "Reflection Pond  •  Founder Statue  •  Shaded Park Shelter",
     (56.0, -40.0, 17.5), (35.5, -70.0, 6.8), (33.5, -80.0, 2.0), (34.5, -96.0, 4.0), 26.0),
    ("06", "ACADEMIC C-WINGS", "Rooftop Tilted Solar Arrays & Inner Courtyards",
     (86.0, -110.0, 24.5), (-14.0, -142.0, 28.5), (33.5, -142.0, 13.0), (33.5, -146.0, 12.0), 26.0),
    ("07", "OLD MESS & PODHIGAI HOSTELS", "Curved Barrel-Vault Roof  •  Boys & Girls Hostels",
     (94.0, -248.0, 36.0), (-24.0, -252.0, 34.0), (33.0, -206.0, 10.0), (32.0, -202.0, 10.0), 26.0),
    ("08", "BLOCKS A–D & NEW MESS HALL", "Courtyard Pickleball Court  •  2026 CoEs  •  Dining Complex",
     (-16.0, -160.0, 44.0), (-50.0, -172.0, 25.0), (-50.0, -198.0, 4.0), (-50.0, -184.0, 0.8), 24.0),
    ("09", "TRANSPORT YARD & WORKSHOPS", "CIT Bus Fleet  •  Bus Mechanic Shed  •  Parking Plaza",
     (-86.0, -280.0, 36.0), (-118.0, -196.0, 26.0), (-134.0, -228.0, 3.0), (-146.0, -246.0, 3.5), 26.0),
    ("10", "WEST HOSTELS & RESEARCH ZONE", "Bhavani  •  Amaravathi  •  KUKA  •  Library  •  CITAR",
     (-132.0, -108.0, 46.0), (-126.0, -328.0, 42.0), (-192.0, -172.0, 8.0), (-188.0, -296.0, 6.0), 24.0),
    ("11", "EAST CAMPUS & RECREATION", "Open Air Theatre  •  Flame Gym  •  Arusuvai Food Court",
     (70.0, -8.0, 21.0), (158.0, -76.0, 25.0), (116.0, -40.0, 3.5), (146.0, -34.0, 4.0), 26.0),
    ("12", "SPORTS GROUND & HORIZON", "Cricket Field  •  Courts  •  East Hostels Finale",
     (122.0, -138.0, 12.0), (288.0, 68.0, 118.0), (176.0, -86.0, 4.0), (28.0, -135.0, 8.0), 24.0),
]


def _smoothstep(t: float) -> float:
    return t * t * (3.0 - 2.0 * t)


def render_shots_in_blender() -> None:
    import bpy
    from mathutils import Vector

    sc = bpy.context.scene
    eng_enums = [e.identifier for e in sc.render.bl_rna.properties["engine"].enum_items]
    for cand in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        if cand in eng_enums:
            sc.render.engine = cand
            break
    if hasattr(sc, "eevee") and hasattr(sc.eevee, "taa_render_samples"):
        sc.eevee.taa_render_samples = SAMPLES
    sc.render.resolution_x = RES_X
    sc.render.resolution_y = RES_Y
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "JPEG"
    sc.render.image_settings.quality = 92
    try:
        sc.view_settings.view_transform = "AgX"
        sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    sc.view_settings.exposure = -1.78

    cd = bpy.data.cameras.new("Cam_CinematicTour")
    cd.clip_end = 3600.0
    cam = bpy.data.objects.new("Cam_CinematicTour", cd)
    sc.collection.objects.link(cam)
    sc.camera = cam

    os.makedirs(SHOTS_DIR, exist_ok=True)
    t_all = time.time()
    for sid, title, sub, l0, l1, t0, t1, lens in SHOTS:
        sdir = os.path.join(SHOTS_DIR, f"shot_{sid}")
        os.makedirs(sdir, exist_ok=True)
        cd.lens = lens
        v_l0, v_l1 = Vector(l0), Vector(l1)
        v_t0, v_t1 = Vector(t0), Vector(t1)
        t_shot = time.time()
        for i in range(RAW_FRAMES_PER_SHOT):
            # Subtle cinematic ease-in / ease-out across each drone move (keeping motion lively at ends)
            u = i / max(1, RAW_FRAMES_PER_SHOT - 1)
            e = 0.35 * u + 0.65 * _smoothstep(u)
            pos = v_l0.lerp(v_l1, e)
            tgt = v_t0.lerp(v_t1, e)
            # Gentle arc lift on Fountain orbit (shot 04) so it sweeps cleanly around the fountain!
            if sid == "04":
                ang = math.radians(-50.0 + u * 100.0)
                pos = Vector((5.2 + math.sin(ang) * 14.5, -70.0 + math.cos(ang) * 13.5, 4.4 - 0.5 * math.sin(u * math.pi)))
            cam.location = pos
            cam.rotation_euler = (tgt - pos).to_track_quat("-Z", "Y").to_euler()
            sc.render.filepath = os.path.join(sdir, f"frame_{i:04d}.jpg")
            bpy.ops.render.render(write_still=True)
        print(f"SHOT {sid} OK ({RAW_FRAMES_PER_SHOT} frames in {time.time() - t_shot:.1f}s) | {title}", flush=True)
    print(f"ALL_CINE_SHOTS_OK in {time.time() - t_all:.1f}s", flush=True)


def _get_font(size: int, bold: bool = True):
    from PIL import ImageFont
    cands = [
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]
    for c in cands:
        if os.path.exists(c):
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def make_title_overlay(sid: str, title: str, subtitle: str, out_png: str) -> None:
    """Create minimal luxury architectural lower-third transparent PNG (opening shot gets centered title card)."""
    from PIL import Image, ImageDraw
    img = Image.new("RGBA", (RES_X, RES_Y), (0, 0, 0, 0))
    dr = ImageDraw.Draw(img)

    if sid == "01":
        # Opening hero title softly veiled at bottom-center
        f_t = _get_font(44, bold=True)
        f_s = _get_font(22, bold=False)
        tb = dr.textbbox((0, 0), title, font=f_t)
        sb = dr.textbbox((0, 0), subtitle, font=f_s)
        tw, sw = tb[2] - tb[0], sb[2] - sb[0]
        y_base = RES_Y - 175
        dr.rounded_rectangle((RES_X // 2 - max(tw, sw) // 2 - 44, y_base - 22,
                              RES_X // 2 + max(tw, sw) // 2 + 44, y_base + 98),
                             radius=10, fill=(10, 16, 26, 138))
        dr.line((RES_X // 2 - 140, y_base + 44, RES_X // 2 + 140, y_base + 44), fill=(238, 190, 72, 225), width=2)
        dr.text(((RES_X - tw) // 2, y_base - 8), title, fill=(255, 255, 255, 248), font=f_t)
        dr.text(((RES_X - sw) // 2, y_base + 54), subtitle, fill=(224, 232, 242, 235), font=f_s)
    else:
        f_t = _get_font(30, bold=True)
        f_s = _get_font(18, bold=False)
        x0, y0 = 54, RES_Y - 118
        tb = dr.textbbox((0, 0), title, font=f_t)
        sb = dr.textbbox((0, 0), subtitle, font=f_s)
        box_w = max(tb[2] - tb[0], sb[2] - sb[0]) + 46
        dr.rounded_rectangle((x0 - 16, y0 - 12, x0 + box_w, y0 + 72), radius=7, fill=(10, 16, 26, 132))
        dr.rectangle((x0 - 16, y0 - 12, x0 - 10, y0 + 72), fill=(238, 190, 72, 240))
        dr.text((x0 + 8, y0 - 4), title, fill=(255, 255, 255, 246), font=f_t)
        dr.text((x0 + 8, y0 + 36), subtitle, fill=(216, 226, 238, 230), font=f_s)
    img.save(out_png)


def assemble_film_ffmpeg() -> None:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg not found in PATH")

    ov_dir = os.path.join(SHOTS_DIR, "overlays")
    clips_dir = os.path.join(SHOTS_DIR, "clips")
    os.makedirs(ov_dir, exist_ok=True)
    os.makedirs(clips_dir, exist_ok=True)

    raw_fps = RAW_FRAMES_PER_SHOT / SHOT_RAW_DUR
    clip_paths = []

    for sid, title, sub, *_ in SHOTS:
        sdir = os.path.join(SHOTS_DIR, f"shot_{sid}")
        ov_png = os.path.join(ov_dir, f"title_{sid}.png")
        make_title_overlay(sid, title, sub, ov_png)
        clip_mp4 = os.path.join(clips_dir, f"clip_{sid}.mp4")

        # Smooth cross-blended frame-rate interpolation (3.32 fps native -> silky 24 fps, ZERO warping!)
        # Title fades gently in (0.7s..1.4s) and out (5.8s..6.8s)
        fc = (
            f"[0:v]framerate=fps={OUT_FPS}:interp_start=215:interp_end=255:scene=100,"
            f"format=yuv420p[base];"
            f"[1:v]format=rgba,fade=t=in:st=0.7:d=0.75:alpha=1,fade=t=out:st=5.8:d=0.95:alpha=1[ov];"
            f"[base][ov]overlay=0:0:shortest=1,format=yuv420p[v]"
        )
        cmd = [
            ffmpeg, "-y",
            "-framerate", f"{raw_fps:.6f}",
            "-i", os.path.join(sdir, "frame_%04d.jpg"),
            "-loop", "1", "-t", f"{SHOT_RAW_DUR:.2f}", "-i", ov_png,
            "-filter_complex", fc,
            "-map", "[v]",
            "-t", f"{SHOT_RAW_DUR:.2f}",
            "-c:v", "libx264", "-preset", "medium", "-crf", "18",
            "-pix_fmt", "yuv420p",
            clip_mp4,
        ]
        subprocess.run(cmd, check=True)
        clip_paths.append(clip_mp4)
        print(f"CLIP {sid} OK -> {clip_mp4}", flush=True)

    # Chain 11 smooth xfade=fade cross-dissolves + opening fade-from-black & closing fade-to-black + soft music!
    inputs = []
    for cp in clip_paths:
        inputs.extend(["-i", cp])
    inputs.extend(["-i", MUSIC_WAV])

    total_est = len(clip_paths) * SHOT_RAW_DUR - (len(clip_paths) - 1) * XFADE_DUR
    parts = []
    prev = "[0:v]"
    offset = SHOT_RAW_DUR - XFADE_DUR
    for idx in range(1, len(clip_paths)):
        nxt = f"[v{idx}]"
        parts.append(f"{prev}[{idx}:v]xfade=transition=fade:duration={XFADE_DUR:.2f}:offset={offset:.3f}{nxt}")
        prev = nxt
        offset += (SHOT_RAW_DUR - XFADE_DUR)

    fade_out_st = max(1.0, total_est - 2.6)
    parts.append(
        f"{prev}fade=t=in:st=0:d=1.4,fade=t=out:st={fade_out_st:.2f}:d=2.6,"
        f"eq=contrast=1.03:saturation=1.04:gamma=1.02,format=yuv420p[vout]"
    )
    a_idx = len(clip_paths)
    parts.append(f"[{a_idx}:a]atrim=0:{total_est:.2f},asetpts=PTS-STARTPTS,volume=0.88[aout]")

    cmd_final = [
        ffmpeg, "-y",
        *inputs,
        "-filter_complex", ";".join(parts),
        "-map", "[vout]", "-map", "[aout]",
        "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k",
        "-movflags", "+faststart",
        "-shortest",
        OUT_MP4,
    ]
    subprocess.run(cmd_final, check=True)
    sz_mb = os.path.getsize(OUT_MP4) / (1024 * 1024)
    print(f"CINEMATIC_FILM_OK: {OUT_MP4} ({sz_mb:.2f} MB, ~{total_est:.1f}s)", flush=True)


if __name__ == "__main__":
    user_args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    mode = user_args[0] if user_args else "blender"
    if mode == "blender":
        render_shots_in_blender()
    elif mode == "assemble":
        assemble_film_ffmpeg()
