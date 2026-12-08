"""
Build the unified Playable12-Sephiria-Tiny 8-Character Skills Hub (`skills-hub.html`)
and `Preview-Skills-Showcase-8Chars.png` linking all completed 9-Key Combat Sandboxes:
  - Tanks (2): 01_guardian, 02_lance_knight
  - Healers (2): 04_chronomancer, 05_bard
  - Dealers (2): 07_dual_blade, 09_forest_archer
  - Casters (2): 11_nebula_mage, 12_causality_mage
"""
from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw
from sephiria_skill_engine import SEPH_ROOT, load_font, to_data_uri

BUILT_CHARS = [
    ("01_guardian",       "탱커",     (248, 206, 98),  "01_key1_combo1_flash_slash",  "17_keyV_first_dawn_sanctuary", "vfx_08_first_dawn_pillar"),
    ("02_lance_knight",   "탱커",     (248, 152, 74),  "02_key1_2_flame_claw",        "17_keyV_twilight_end",         "vfx_09_twilight_end_cataclysm"),
    ("04_chronomancer",   "힐러",     (132, 236, 174), "03_key1_3_worldtree_echo",    "17_keyV_worldtree_bloom",      "vfx_08_worldtree_bloom"),
    ("05_bard",           "힐러",     (255, 206, 132), "03_key1_3_piercing_treble",   "17_keyV_heroic_march",         "vfx_08_heroic_march_pillars"),
    ("07_dual_blade",     "근접 딜러", (198, 138, 255), "03_key1_3_blackmoon_rip",     "21_keyV_eternal_demise",       "vfx_09_eternal_demise"),
    ("09_forest_archer",  "원거리 딜러",(136, 236, 148), "03_key1_3_hawkeye_pierce",    "21_keyV_four_seasons_end",     "vfx_09_four_seasons_end"),
    ("11_nebula_mage",    "캐스터",   (178, 152, 255), "15_keyR1_doom_chant",         "21_keyV_constellation_end",    "vfx_09_constellation_end"),
    ("12_causality_mage", "캐스터",   (146, 238, 255), "04_key2_phantom_scythe",      "21_keyV_kaleidoscope_end",     "vfx_09_kaleidoscope_end"),
]


def main():
    f_title = load_font(22, bold=True)
    f_sub = load_font(13, bold=False)
    f_name = load_font(15, bold=True)
    f_tag = load_font(11, bold=False)

    cols, rows = 2, 4
    cw, ch = 560, 198
    W, H = 28 + cols * cw + 14, 78 + rows * (ch + 12) + 16
    img = Image.new("RGBA", (W, H), (16, 20, 30, 255))
    dr = ImageDraw.Draw(img)
    dr.text((16, 14), "ASTELLA · 세피리아 메인라인 8캐릭터 9키 스킬 & 히트박스 최단점 VFX 쇼케이스", fill=(252, 224, 134, 255), font=f_title)
    dr.text((16, 44), "탱커 2 (수호기사·랜스 창기사) · 힐러 2 (시간술사·음유시인) · 딜러 2 (쌍검 암살자·숲의 궁수) · 캐스터 2 (성운술사·인과술사)", fill=(176, 198, 224, 255), font=f_sub)

    cards_html = []
    total_skills = 0
    total_vfx = 0

    for idx, (slug, role, acc, sig1, sigV, sigVfx) in enumerate(BUILT_CHARS):
        sroot = SEPH_ROOT / slug / "Skills"
        sm = json.loads((sroot / "skills_manifest.json").read_text(encoding="utf-8"))
        vm = json.loads((sroot / "VFX" / "vfx_manifest.json").read_text(encoding="utf-8"))
        smap = {s["slug"]: s for s in sm["skills"]}
        vmap = {v["slug"]: v for v in vm["vfx"]}
        total_skills += len(sm["skills"])
        total_vfx += len(vm["vfx"])

        s1 = smap[sig1]
        sv = smap[sigV]
        vv = vmap[sigVfx]
        im1 = Image.open(sroot / sig1 / "Frames-64px" / f"{sig1}_front_right_f{s1['peakFrame']:02d}.png").convert("RGBA")
        imv = Image.open(sroot / sigV / "Frames-64px" / f"{sigV}_front_right_f{sv['peakFrame']:02d}.png").convert("RGBA")
        v_res = vv.get("res") or (vm.get("frameSize", [64, 64])[0])
        v_peak = vv.get("peakFrame", min(2, vv["frameCount"] - 1))
        ivx = Image.open(sroot / "VFX" / sigVfx / f"Frames-{v_res}px" / f"{sigVfx}_f{v_peak:02d}.png").convert("RGBA")

        c, r = idx % cols, idx // cols
        x0, y0 = 14 + c * (cw + 14), 76 + r * (ch + 12)
        dr.rounded_rectangle([x0, y0, x0 + cw, y0 + ch], radius=10, fill=(26, 32, 46, 255), outline=(78, 92, 122, 255))
        dr.rounded_rectangle([x0 + 12, y0 + 10, x0 + 82, y0 + 30], radius=5, fill=(*acc, 255))
        dr.text((x0 + 18, y0 + 12), role, fill=(18, 16, 28, 255), font=f_tag)
        dr.text((x0 + 92, y0 + 9), f"{sm['ko']}  ({len(sm['skills'])}스킬 · VFX {len(vm['vfx'])}종)", fill=(248, 244, 236, 255), font=f_name)

        for bi, (bim, blbl) in enumerate([(im1, s1["ko"]), (imv, sv["ko"]), (ivx, vv["ko"])]):
            bx, by = x0 + 14 + bi * 178, y0 + 44
            dr.rounded_rectangle([bx, by, bx + 168, by + 142], radius=8, fill=(42, 50, 66, 255), outline=(74, 88, 114, 255))
            resamp = Image.Resampling.LANCZOS if bim.width > 64 else Image.Resampling.NEAREST
            img.alpha_composite(bim.resize((128, 128), resamp), (bx + 20, by + 2))
            dr.text((bx + 8, by + 124), blbl, fill=(232, 238, 248, 255), font=f_tag)

        acc_hex = "#{:02x}{:02x}{:02x}".format(*acc)
        cards_html.append(f"""
        <div class="card">
          <div class="hd">
            <span class="role" style="background:{acc_hex}">{role}</span>
            <span class="title">{sm['ko']}</span>
            <span class="meta">{len(sm['skills'])}스킬 · VFX {len(vm['vfx'])}종</span>
          </div>
          <div class="imgs">
            <div class="box"><img src="{to_data_uri(im1)}" width="128" height="128"/><span>{s1['ko']}</span></div>
            <div class="box"><img src="{to_data_uri(imv)}" width="128" height="128"/><span>{sv['ko']}</span></div>
            <div class="box"><img src="{to_data_uri(ivx)}" width="128" height="128"/><span>🎯 {vv['ko']}</span></div>
          </div>
          <div class="acts">
            <a class="btn" style="background:{acc_hex}" href="{slug}/Skills/index.html">▶ 9키 전투 샌드박스 열기</a>
          </div>
        </div>""")

    out_png = SEPH_ROOT / "Preview-Skills-Showcase-8Chars.png"
    img.convert("RGB").save(out_png)

    hub_html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=920"/>
<title>ASTELLA · 세피리아 메인라인 8캐릭터 9키 스킬 허브</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{ margin:0; padding:18px 20px 40px; width:920px; margin-left:auto; margin-right:auto;
    background:#121622; color:#eef1f8; font-family:"Malgun Gothic","Apple SD Gothic Neo",sans-serif; }}
  h1 {{ margin:0 0 6px; font-size:22px; color:#fce086; }}
  .sub {{ color:#9eb4d2; font-size:13px; margin-bottom:16px; line-height:1.5; }}
  .grid {{ display:grid; grid-template-columns:repeat(2,1fr); gap:12px; }}
  .card {{ background:#1b2234; border:1px solid #34415f; border-radius:12px; padding:12px; }}
  .hd {{ display:flex; align-items:center; gap:7px; margin-bottom:10px; }}
  .role {{ color:#151220; font-weight:800; font-size:11px; padding:2px 8px; border-radius:5px; }}
  .title {{ font-size:14.5px; font-weight:700; color:#f7f4ec; }}
  .meta {{ margin-left:auto; font-size:11px; color:#9db4d2; }}
  .imgs {{ display:flex; gap:8px; justify-content:space-between; margin-bottom:10px; }}
  .box {{ flex:1; background:#2b344a; border:1px solid #415172; border-radius:8px; padding:4px 2px 6px;
    display:flex; flex-direction:column; align-items:center; }}
  .box img {{ image-rendering:pixelated; }}
  .box span {{ font-size:10.5px; color:#d4e0f2; margin-top:2px; }}
  .acts {{ display:flex; gap:8px; }}
  .btn {{ flex:1; text-align:center; text-decoration:none; color:#151220; font-weight:800;
    font-size:12.5px; padding:8px; border-radius:8px; }}
  .btn:hover {{ filter:brightness(1.08); }}
</style>
</head>
<body>
  <h1>ASTELLA · 세피리아 메인라인 8캐릭터 9키 스킬 허브</h1>
  <div class="sub">
    탱커 2 · 힐러 2 · 딜러 2 · 캐스터 2 — 총 <b>{total_skills}개 스킬 4방향 시트</b> + <b>{total_vfx}종 분리형 타겟 히트박스 최단점 VFX</b> 완성.<br/>
    각 캐릭터 카드를 눌러 9키 전투 샌드박스(보스/허수아비 히트박스 드래그 &amp; ★ 최단점 VFX 스폰)를 바로 테스트하세요.
  </div>
  <div class="grid">{"".join(cards_html)}</div>
</body>
</html>"""
    (SEPH_ROOT / "skills-hub.html").write_text(hub_html, encoding="utf-8")
    print(f"BUILT 8-CHAR SKILLS HUB ({total_skills} skills, {total_vfx} VFX): {out_png}")


if __name__ == "__main__":
    main()
