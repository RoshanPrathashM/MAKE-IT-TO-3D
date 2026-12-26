"""Generate self-contained offline side-by-side comparison HTML (Real CIT Photo vs v6 Blender Render)."""
import base64
import io
import os
from PIL import Image

ROOT = r"D:\downloads in D\CIT_3D_CAMPUS-RESTART\Anti Gravity"
OUT_HTML = os.path.join(ROOT, "06_blender_3d", "v6_clean_build", "renders", "v6_side_by_side_review.html")

PAIRS = [
    {
        "id": "01",
        "title": "Campus Overview vs Google Maps Satellite",
        "note": "Check overall boundary, SH 113 road clarity, Mini Park, construction area, and building positions.",
        "real": "04_user_inputs/sketches/source_citimages/Screenshot 2026-12-20 003528.png",
        "v6": "06_blender_3d/v6_clean_build/renders/stills/01_overview_campus_drone.png",
    },
    {
        "id": "02",
        "title": "Main Gate & SH 113 Setback",
        "note": "Compare dual-bay ACP arch, right charcoal granite wall, blue CIT sign, palms, barricades, and road setback.",
        "real": "04_user_inputs/sketches/source_citimages/Screenshot 2026-12-20 002634.png",
        "v6": "06_blender_3d/v6_clean_build/renders/stills/02_main_gate_sh113_setback.png",
    },
    {
        "id": "03",
        "title": "Central Fountain (1 m radius x 15 ft) & Connected Path",
        "note": "Check fountain scale, grass ring, striped curb, and connecting roads/walkways.",
        "real": "04_user_inputs/sketches/source_citimages/Screenshot 2026-12-20 002555.png",
        "v6": "06_blender_3d/v6_clean_build/renders/stills/03_fountain_and_walkway.png",
    },
    {
        "id": "04",
        "title": "Main Block M Front, Mini Garden, Pond, Bridge & Statue",
        "note": "Flagged: front side detailing & Mini Garden before Main Block M need improvement.",
        "real": "02_social_2025_2026_clean/youtube_frames_2025_2026/yt_0236_campus_tour.jpg",
        "v6": "06_blender_3d/v6_clean_build/renders/stills/04_main_block_m_statue_pond.png",
    },
    {
        "id": "05",
        "title": "M-C Central Staircase & Twin Araucaria Trees",
        "note": "Compare 16 granite steps, cream/mustard C wing vs white M wing, landing canopy, AC units, and 2 conifers.",
        "real": "04_user_inputs/sketches/source_citimages/Screenshot 2026-12-20 002610.png",
        "v6": "06_blender_3d/v6_clean_build/renders/stills/05_mc_central_staircase.png",
    },
    {
        "id": "06",
        "title": "Mini Park (Red Brick Pavers, Granite Benches & Planters)",
        "note": "Flagged: Mini Park looks missing/hidden in overview. Compare layout with Screenshot 002657.",
        "real": "04_user_inputs/sketches/source_citimages/Screenshot 2026-12-20 002657.png",
        "v6": "06_blender_3d/v6_clean_build/renders/stills/01_overview_campus_drone.png",
    },
    {
        "id": "07",
        "title": "Main Canteen (Arusuvai), OAT Steps & Attached Gym Exterior",
        "note": "Flagged: outside structure of Main Canteen, OAT, and Gym needs stronger detailing.",
        "real": "02_social_2025_2026_clean/youtube_frames_2025_2026/yt_0337_campus_tour_coe.jpg",
        "v6": "06_blender_3d/v6_clean_build/renders/stills/07_canteen_oat_gym_g1_huts.png",
    },
    {
        "id": "08",
        "title": "Food Court, G4 Basketball & 2 Volleyball Courts, Aud",
        "note": "Flagged: Volleyball/Basketball courts & surrounding detailing need refinement.",
        "real": "04_user_inputs/sketches/source_citimages/Screenshot 2026-12-20 003626.png",
        "v6": "06_blender_3d/v6_clean_build/renders/stills/08_food_court_g4_aud_clearance.png",
    },
    {
        "id": "09",
        "title": "Ground Perimeter Fence, Shelters & Rear Lab Sheds",
        "note": "Compare granite-capped parapet chain-link fence, shade trees, blue lab sheds, and rebar construction frame.",
        "real": "02_social_2025_2026_clean/youtube_frames_2025_2026/yt_0334_campus_tour_coe.jpg",
        "v6": "06_blender_3d/v6_clean_build/renders/stills/09_ground_fence_shelters_labs.png",
    },
    {
        "id": "10",
        "title": "Zone A-D (Pickleball Court), New Mess & Bus Yard",
        "note": "Flagged: Pickleball court inside Zone A-D, construction site look, and small canteen opposite KUKA near Tea Time.",
        "real": "04_user_inputs/sketches/source_citimages/Screenshot 2026-12-20 003804.png",
        "v6": "06_blender_3d/v6_clean_build/renders/stills/11_zone_ab_new_mess_busyard.png",
    },
    {
        "id": "11",
        "title": "Standard Classroom Interior Detail",
        "note": "Flagged: classroom detailing needs stronger furniture, lighting, ceiling fans, and wall textures.",
        "real": "01_website_infrastructure/classrooms_and_seminars/web_classrooms_a_0001_mini_auditorium_and_semi.jpg",
        "v6": "06_blender_3d/v6_clean_build/renders/stills/14_int_standard_classroom.png",
    },
    {
        "id": "12",
        "title": "Flame Fitness Gym Interior & Glass Partition to Canteen",
        "note": "Compare mirror wall, banners, machines, wood+rubber floor, and glass partition into Canteen.",
        "real": "01_website_infrastructure/gym_and_sports/web_gym_and_spor_0013_cit_chennai_student_usin.jpg",
        "v6": "06_blender_3d/v6_clean_build/renders/stills/17_int_flame_gym_glass_partition.png",
    },
]


def to_b64(rel: str) -> str:
    fp = os.path.join(ROOT, rel.replace("/", os.sep))
    if not os.path.exists(fp):
        return ""
    im = Image.open(fp).convert("RGB")
    im.thumbnail((680, 420))
    buf = io.BytesIO()
    im.save(buf, format="JPEG", quality=82)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def main() -> None:
    cards = []
    for p in PAIRS:
        r_uri = to_b64(p["real"])
        v_uri = to_b64(p["v6"])
        cards.append(
            f'<div class="card">'
            f'<h2>#{p["id"]} — {p["title"]}</h2>'
            f'<p class="note">{p["note"]}</p>'
            f'<div class="row">'
            f'<div class="col"><div class="tag real">REAL REFERENCE</div>'
            f'<img src="{r_uri}" alt="Real {p["id"]}" />'
            f'<div class="path">{p["real"]}</div></div>'
            f'<div class="col"><div class="tag v6">v6 BLENDER RENDER</div>'
            f'<img src="{v_uri}" alt="v6 {p["id"]}" />'
            f'<div class="path">{p["v6"]}</div></div>'
            f'</div></div>'
        )

    html = (
        '<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8" />'
        '<title>CIT Chennai — Real Photo vs v6 Blender Side-by-Side Review</title>'
        '<style>'
        '*{box-sizing:border-box;}body{margin:0;font-family:system-ui,sans-serif;background:#0b1220;color:#f1f5f9;padding-bottom:50px;}'
        'header{position:sticky;top:0;z-index:10;background:#162032;border-bottom:1px solid #334155;padding:14px 22px;}'
        'header h1{margin:0 0 4px;font-size:18px;color:#fde047;}'
        'header p{margin:0;font-size:12.5px;color:#94a3b8;}'
        '.card{margin:18px 22px;background:#162032;border:1px solid #334155;border-radius:10px;padding:16px;}'
        '.card h2{margin:0 0 6px;font-size:15.5px;color:#e2e8f0;}'
        '.note{margin:0 0 12px;font-size:12.5px;color:#fcd34d;}'
        '.row{display:grid;grid-template-columns:1fr 1fr;gap:14px;}'
        '.col{background:#0b1220;border:1px solid #293548;border-radius:8px;overflow:hidden;}'
        '.col img{width:100%;height:290px;object-fit:cover;display:block;}'
        '.tag{font-size:11px;font-weight:700;padding:5px 10px;letter-spacing:.4px;}'
        '.tag.real{background:#065f46;color:#d1fae5;}.tag.v6{background:#1d4ed8;color:#dbeafe;}'
        '.path{font-size:10.5px;color:#94a3b8;padding:5px 8px;word-break:break-all;}'
        '</style></head><body>'
        '<header><h1>CIT Chennai — Side-by-Side Comparison (Real Reference vs v6 Blender Render)</h1>'
        '<p>Offline self-contained review sheet (12 pairs, inline base64 images). Tell me any fixes by number (#01–#12).</p></header>'
        + "".join(cards)
        + '</body></html>'
    )
    os.makedirs(os.path.dirname(OUT_HTML), exist_ok=True)
    with open(OUT_HTML, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"WROTE: {OUT_HTML} ({os.path.getsize(OUT_HTML)/1024:.1f} KB)")


if __name__ == "__main__":
    main()
