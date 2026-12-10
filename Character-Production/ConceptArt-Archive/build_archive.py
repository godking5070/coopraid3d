#!/usr/bin/env python3
"""
ASTELLA 캐릭터 컨셉아트 통합 아카이브 빌더
- 6개 Git 브랜치에 흩어진 모든 캐릭터 컨셉아트·화풍·도트·턴어라운드를 한곳으로 통합
- 외부 브랜치 이미지는 Character-Production/ConceptArt-Archive/assets/ 로 추출
- 현재 워크트리 이미지는 중복 복사 없이 상대 경로로 직접 참조
- 대형 이미지는 카드 고속 로딩용 썸네일을 thumbs/ 에 생성 (픽셀아트/GIF는 무손실 유지)
- 루트 경로에 오프라인 통합 갤러리(캐릭터_컨셉아트_통합갤러리.html) 생성
"""

from __future__ import annotations

import base64
import io
import json
import os
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path
from typing import Any

from PIL import Image

REPO = Path(r"C:\Users\godki\orca\workspaces\Astella\Character-resource")
ARCHIVE_DIR = REPO / "Character-Production" / "ConceptArt-Archive"
ASSETS_DIR = ARCHIVE_DIR / "assets"
THUMBS_DIR = ARCHIVE_DIR / "thumbs"
CATALOG_PATH = ARCHIVE_DIR / "catalog.json"
HTML_PATH = REPO / "캐릭터_컨셉아트_통합갤러리.html"

BOX_DIR = ARCHIVE_DIR / "기록상자"
BOX_ASSETS_DIR = BOX_DIR / "assets"
BOX_THUMBS_DIR = BOX_DIR / "thumbs"
BOX_CATALOG_PATH = BOX_DIR / "catalog.json"
BOX_HTML_PATH = BOX_DIR / "기록상자_갤러리.html"

MAIN_SECTION_IDS = {"official-12", "sephiria-12"}

BR_CONCEPT = "origin/godking5070/캐릭터-컨셉아트"
BR_RES2 = "origin/godking5070/캐릭터-리소스-제작-2"
BR_MAKER = "origin/godking5070/캐릭터-스프라이트-리소스-메이커"
BR_SKILL = "origin/godking5070/캐릭터-스킬-제작"
BR_ANIM = "origin/godking5070/캐릭터-애니메이션-시트-제작"
BR_CUR = "godking5070/Character-resource"


def git_show_bytes(branch: str, rel_path: str) -> bytes:
    cmd = ["git", "-C", str(REPO), "show", f"{branch}:{rel_path}"]
    return subprocess.check_output(cmd)


def git_show_json(branch: str, rel_path: str) -> Any:
    return json.loads(git_show_bytes(branch, rel_path).decode("utf-8"))


def extract_git_file(branch: str, git_path: str, dest_rel: str, to_box: bool = False) -> Path:
    base_dir = BOX_ASSETS_DIR if to_box else ASSETS_DIR
    dest = base_dir / dest_rel
    dest.parent.mkdir(parents=True, exist_ok=True)
    data = git_show_bytes(branch, git_path)
    if not dest.exists() or dest.stat().st_size != len(data):
        dest.write_bytes(data)
    return dest


def rel_posix(path: Path) -> str:
    return path.relative_to(REPO).as_posix()


def image_meta(path: Path) -> tuple[int, int, int]:
    size_bytes = path.stat().st_size
    with Image.open(path) as im:
        w, h = im.size
    return w, h, size_bytes


def make_thumb(src_path: Path, thumb_rel: str, is_pixel: bool, max_dim: int = 720, to_box: bool = False) -> str:
    ext = src_path.suffix.lower()
    if is_pixel or ext == ".gif":
        return rel_posix(src_path)
    w, h, sz = image_meta(src_path)
    if max(w, h) <= max_dim and sz <= 260_000:
        return rel_posix(src_path)

    base_thumbs = BOX_THUMBS_DIR if to_box else THUMBS_DIR
    with Image.open(src_path) as im:
        has_alpha = im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)
        if has_alpha:
            out_path = base_thumbs / (thumb_rel + ".webp")
            out_path.parent.mkdir(parents=True, exist_ok=True)
            im_rgba = im.convert("RGBA")
            im_rgba.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)
            im_rgba.save(out_path, "WEBP", quality=86, method=4)
        else:
            out_path = base_thumbs / (thumb_rel + ".jpg")
            out_path.parent.mkdir(parents=True, exist_ok=True)
            im_rgb = im.convert("RGB")
            im_rgb.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)
            im_rgb.save(out_path, "JPEG", quality=86, optimize=True, progressive=True)
    return rel_posix(out_path)


def make_embed_data_uri(src_path: Path, is_pixel: bool, max_dim: int = 920) -> str:
    ext = src_path.suffix.lower()
    raw = src_path.read_bytes()
    if ext == ".gif":
        b64 = base64.b64encode(raw).decode("ascii")
        return f"data:image/gif;base64,{b64}"

    if is_pixel:
        if len(raw) <= 120_000 and ext == ".png":
            b64 = base64.b64encode(raw).decode("ascii")
            return f"data:image/png;base64,{b64}"
        with Image.open(src_path) as im:
            buf = io.BytesIO()
            im.convert("RGBA").save(buf, "WEBP", lossless=True, method=4)
            webp_bytes = buf.getvalue()
            if len(webp_bytes) < len(raw):
                b64 = base64.b64encode(webp_bytes).decode("ascii")
                return f"data:image/webp;base64,{b64}"
        mime = "image/png" if ext == ".png" else "image/jpeg"
        b64 = base64.b64encode(raw).decode("ascii")
        return f"data:{mime};base64,{b64}"

    with Image.open(src_path) as im:
        has_alpha = im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)
        buf = io.BytesIO()
        im2 = im.convert("RGBA" if has_alpha else "RGB")
        im2.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)
        if has_alpha:
            im2.save(buf, "WEBP", quality=82, method=4)
            mime = "image/webp"
        else:
            im2.save(buf, "JPEG", quality=82, optimize=True, progressive=True)
            mime = "image/jpeg"
        b64 = base64.b64encode(buf.getvalue()).decode("ascii")
        return f"data:{mime};base64,{b64}"


def make_item(
    *,
    item_id: str,
    section: str,
    subgroup: str,
    title: str,
    subtitle: str,
    desc: str,
    branch_label: str,
    source_path: str,
    local_file: Path,
    tags: list[str],
    is_pixel: bool = False,
    is_gif: bool = False,
    badge: str = "",
    viewer_href: str = "",
) -> dict[str, Any]:
    w, h, sz = image_meta(local_file)
    to_box = section not in MAIN_SECTION_IDS
    thumb = make_thumb(local_file, f"{section}/{item_id}", is_pixel=is_pixel, to_box=to_box)
    return {
        "id": item_id,
        "section": section,
        "subgroup": subgroup,
        "title": title,
        "subtitle": subtitle,
        "desc": desc,
        "branch": branch_label,
        "sourcePath": source_path,
        "src": rel_posix(local_file),
        "thumb": thumb,
        "width": w,
        "height": h,
        "bytes": sz,
        "isPixel": is_pixel,
        "isGif": is_gif or local_file.suffix.lower() == ".gif",
        "badge": badge,
        "tags": tags,
        "viewerHref": viewer_href,
    }


OFFICIAL_12 = [
    ("01", "01_guardian", "수호기사", "GUARDIAN KNIGHT", "탱커 · 직검 & 성문 방패",
     "은발과 푸른 눈의 기사. 방패를 몸 앞에 내밀고 검끝을 바깥쪽으로 낮춘 경계 자세. 흰 갑옷과 남색 드레스에 기사단 문장.",
     "ConceptArt/CharacterOverview/originals/일러스트/01_수호기사.png"),
    ("02", "02_lance_knight", "랜스 창기사", "LANCE KNIGHT", "탱커 · 원뿔형 중창 & 대형 방패",
     "금발 단발의 창기사. 원뿔형 중창을 곧게 세우고 대형 방패의 아래끝을 땅에 받친 안정적인 수비 태세.",
     "ConceptArt/CharacterOverview/originals/일러스트/02_랜스 창기사.png"),
    ("03", "03_hammer_knight", "성전 망치 기사", "HAMMER KNIGHT", "탱커 · 대형 워해머",
     "여린 체격에 흰색과 남색 중갑을 입은 기사. 조금 겁먹은 표정으로 커다란 워해머를 몸 가까이 붙든 모습.",
     "ConceptArt/CharacterOverview/originals/일러스트/03_성전 망치 기사.png"),
    ("04", "04_chronomancer", "시간술사", "TIME MAGE", "지원 · 회중시계 & 시계판",
     "연보라색 머리의 마법사. 한 손에는 열린 회중시계를 들고, 반대쪽 손 위에는 빛나는 시계판을 띄운다.",
     "ConceptArt/CharacterOverview/originals/일러스트/04_시간술사.png"),
    ("05", "05_bard", "음유시인", "BARD", "치유/지원 · 꽃 장식 하프",
     "꽃으로 꾸민 분홍색 단발의 연주자. 꽃 장식 하프를 몸 옆에 안고 노래하며 현을 튕긴다.",
     "ConceptArt/CharacterOverview/originals/일러스트/05_음유시인.png"),
    ("06", "06_alchemist", "연금술사", "ALCHEMIST", "지원 · 둥근 플라스크 & 약병",
     "짙은 올리브색 머리에 고글을 올린 약제사. 가죽 가방에 약병을 꽂고 두 손으로 호박빛 약제를 젓는다.",
     "ConceptArt/CharacterOverview/originals/일러스트/06_연금술사.png"),
    ("07", "07_dual_blade", "쌍검 암살자", "DUAL BLADE ASSASSIN", "근접 딜러 · 나비 장식 쌍검",
     "긴 은발과 보라색 눈, 검은색과 자주색의 나비 장식이 특징. 쌍검을 몸 양옆으로 낮게 쥔다.",
     "ConceptArt/CharacterOverview/originals/일러스트/07_쌍검 암살자.png"),
    ("08", "08_dragon_lancer", "용창사", "DRAGON LANCER", "근접 딜러 · 용창",
     "남보라색 하이 롱 웨이브 양갈래 머리와 용뿔 장식을 한 창술사. 가벼운 갑옷 차림으로 날렵한 창을 한 손에 세운다.",
     "ConceptArt/CharacterOverview/originals/일러스트/08_용창사.png"),
    ("09", "09_forest_archer", "숲의 궁수", "FOREST ARCHER", "원거리 딜러 · 고대 목재 장궁",
     "깃털 모자를 쓴 금발 궁수. 초록색 망토와 갈색 가죽 장비를 걸치고 활을 가로로 잡고 화살을 낮춘다.",
     "ConceptArt/CharacterOverview/originals/일러스트/09_숲의 궁수.png"),
    ("10", "10_machinist", "기공사", "MACHINIST", "원거리 딜러 · 마도 총기 & 장치",
     "은빛 단발에 고글을 올린 마도 기계 기술자. 붉고 검은 제복을 입고 장식 총을 들어 올린다.",
     "ConceptArt/CharacterOverview/originals/일러스트/10_기공사.png"),
    ("11", "11_nebula_mage", "성운술사", "NEBULA MAGE", "마법 딜러 · 금빛 천구의 & 성운 구체",
     "짙은 보라색 긴 머리의 별 마법사. 금빛 천구의 안에 빛나는 구체를 띄우고 별의 궤도를 짚는다.",
     "ConceptArt/CharacterOverview/originals/일러스트/11_성운술사.png"),
    ("12", "12_causality_mage", "인과술사", "CAUSALITY MAGE", "마법 딜러 · 마도 장갑 & 시간 고리",
     "은보라색 긴 머리의 마법사. 마도 장갑으로 서로 다른 높이의 시간 고리를 다루며 등 뒤에 큰 금빛 고리가 떠 있다.",
     "ConceptArt/CharacterOverview/originals/일러스트/12_인과술사.png"),
]


def build_catalog() -> dict[str, Any]:
    items: list[dict[str, Any]] = []

    # ------------------------------------------------------------------
    # 1. 공식 플레이어블 12캐릭터 원화 일러스트
    # ------------------------------------------------------------------
    official_overrides = {
        "08_dragon_lancer": (
            REPO / "Character-Production" / "08-DragonLancer-Twintail-5Concepts" / "01_high_long_wavy.png",
            "Character-resource (확정본)",
            "Character-Production/08-DragonLancer-Twintail-5Concepts/01_high_long_wavy.png",
        ),
    }

    overview_path = extract_git_file(
        BR_CONCEPT,
        "ConceptArt/CharacterOverview/originals/00_전체 미리보기.jpg",
        "official-12/00_all_preview.jpg",
    )

    official_files: dict[str, Path] = {}
    for num, slug, ko, en, role, desc, git_p in OFFICIAL_12:
        if slug in official_overrides:
            ov_src, _, _ = official_overrides[slug]
            fp = ASSETS_DIR / f"official-12/{slug}.png"
            fp.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ov_src, fp)
        else:
            fp = extract_git_file(BR_CONCEPT, git_p, f"official-12/{slug}.png")
        official_files[slug] = fp

    # Patch updated override slots directly onto 00_all_preview.jpg (4x3 grid of 309x464 cards)
    overview_slot_coords = {
        "08_dragon_lancer": (1057, 581, 309, 464),
    }
    if any(slug in official_overrides for slug in overview_slot_coords):
        with Image.open(overview_path) as ov_im:
            ov_rgb = ov_im.convert("RGB")
            for slug, (sx, sy, sw, sh) in overview_slot_coords.items():
                if slug in official_overrides:
                    with Image.open(official_files[slug]) as char_im:
                        tile = char_im.convert("RGB").resize((sw, sh), Image.Resampling.LANCZOS)
                    ov_rgb.paste(tile, (sx, sy))
            ov_rgb.save(overview_path, "JPEG", quality=93, optimize=True, progressive=True)

    items.append(make_item(
        item_id="off-00-overview",
        section="official-12",
        subgroup="전체 로스터 미리보기",
        title="00 · 플레이어블 12캐릭터 전체 미리보기",
        subtitle="OFFICIAL 12 ROSTER OVERVIEW",
        desc="아스텔라 플레이어블 12종(수호·지원·근접·원거리·마법)의 최종 원화 일러스트 한눈에 보기 보드 (08 용창사 양갈래 확정본 반영).",
        branch_label="캐릭터-컨셉아트 + Character-resource",
        source_path="ConceptArt/CharacterOverview/originals/00_전체 미리보기.jpg",
        local_file=overview_path,
        tags=["공식원화", "12캐릭터", "전체보기", "로스터", "일러스트"],
        badge="전체 시트",
    ))

    for num, slug, ko, en, role, desc, git_p in OFFICIAL_12:
        fp = official_files[slug]
        if slug in official_overrides:
            _, br_lbl, src_p = official_overrides[slug]
        else:
            br_lbl, src_p = "캐릭터-컨셉아트", git_p
        items.append(make_item(
            item_id=f"off-{slug}",
            section="official-12",
            subgroup="개별 원화 일러스트 (1024×1536)",
            title=f"{num} · {ko}",
            subtitle=f"{en} · {role}",
            desc=desc,
            branch_label=br_lbl,
            source_path=src_p,
            local_file=fp,
            tags=["공식원화", "12캐릭터", "일러스트", ko, en.lower(), role.split(" · ")[0]],
            badge=role.split(" · ")[0],
        ))

    # ------------------------------------------------------------------
    # 2. 화풍 방향성 비교 컨셉 (S01~S10 / 이지스 6종 / 이지스 A~D / 5인 5화풍)
    # ------------------------------------------------------------------
    # 2A. ArtStyle-10Concepts (S01~S10)
    m_art10 = git_show_json(BR_MAKER, "Character-Production/ArtStyle-10Concepts/manifest.json")
    p_board = extract_git_file(
        BR_MAKER,
        f"Character-Production/ArtStyle-10Concepts/{m_art10['board']}",
        "art-styles/artstyle10/00_board.png",
        to_box=True,
    )
    items.append(make_item(
        item_id="style10-board",
        section="art-styles",
        subgroup="화풍 방향성 10종 (이지스 수호기사 통일 비교)",
        title="화풍 방향성 10종 종합 비교 보드 (S01~S10)",
        subtitle="10 DISTINCT 2D ART STYLES · AEGIS KNIGHT",
        desc="동일 캐릭터(수호기사)를 할로우 고딕·플랫 벡터·림버스 시크 SD·페이퍼 컷아웃·카툰·지브리·수묵화·에픽세븐 애니메 등 10개 화풍으로 비교.",
        branch_label="캐릭터-스프라이트-리소스-메이커",
        source_path=f"Character-Production/ArtStyle-10Concepts/{m_art10['board']}",
        local_file=p_board,
        tags=["화풍비교", "10종", "수호기사", "종합보드"],
        badge="10종 보드",
    ))
    for st in m_art10["styles"]:
        gp = f"Character-Production/ArtStyle-10Concepts/{st['file']}"
        fp = extract_git_file(BR_MAKER, gp, f"art-styles/artstyle10/{st['file']}", to_box=True)
        items.append(make_item(
            item_id=f"style10-{st['id'].lower()}",
            section="art-styles",
            subgroup="화풍 방향성 10종 (이지스 수호기사 통일 비교)",
            title=st["title"],
            subtitle=st.get("ref", ""),
            desc=st.get("desc", ""),
            branch_label="캐릭터-스프라이트-리소스-메이커",
            source_path=gp,
            local_file=fp,
            tags=["화풍비교", "10종", "수호기사", st["id"], st["slug"], st.get("ref", "")],
            badge=st["id"],
        ))

    # 2B. 이지스 45° 탑다운 순수 2D 화풍 6종 (현재 워크트리)
    aegis6_dir = REPO / "Character-Production" / "Aegis-TopDown45-Concepts"
    m_aegis6 = json.loads((aegis6_dir / "manifest.json").read_text(encoding="utf-8"))
    items.append(make_item(
        item_id="aegis6-sheet",
        section="art-styles",
        subgroup="이지스 45° 탑다운 순수 2D 화풍 6종",
        title="이지스 45° 탑다운 순수 2D 6종 비교 시트",
        subtitle="AEGIS TOP-DOWN 45° PURE 2D · 6 STYLES",
        desc="45° 하이앵글 탑다운·2.6등신 컴팩트 SD 기준 순수 2D 화풍 6종 및 전장/붉은 보스 장판 시인성 테스트 시트.",
        branch_label="Character-resource (현재)",
        source_path="Character-Production/Aegis-TopDown45-Concepts/Preview-Aegis-6Styles-Pure2D-Sheet.png",
        local_file=aegis6_dir / "Preview-Aegis-6Styles-Pure2D-Sheet.png",
        tags=["화풍비교", "이지스", "수호기사", "탑다운45", "순수2D"],
        badge="6종 시트",
        viewer_href="Character-Production/Aegis-TopDown45-Concepts/index.html",
    ))
    for c in m_aegis6["concepts"]:
        fp = aegis6_dir / c["sprite"]
        items.append(make_item(
            item_id=f"aegis6-{c['id']}",
            section="art-styles",
            subgroup="이지스 45° 탑다운 순수 2D 화풍 6종",
            title=f"{c['num']} · {c['title_ko']}",
            subtitle=f"{c['title_en']} · {c['tag']}",
            desc=c["summary"],
            branch_label="Character-resource (현재)",
            source_path=f"Character-Production/Aegis-TopDown45-Concepts/{c['sprite']}",
            local_file=fp,
            tags=["화풍비교", "이지스", "수호기사", "탑다운45", c["title_ko"], c["tag"]],
            is_pixel=bool(c.get("pixel_mode")),
            badge="픽셀" if c.get("pixel_mode") else f"2D #{c['num']}",
            viewer_href="Character-Production/Aegis-TopDown45-Concepts/index.html",
        ))

    # 2C. 이지스 팔라딘 2D 컨셉 4종 (A/B/C/D) - 캐릭터-스킬-제작
    skill_concepts = [
        ("skill-grid", "comparison_grid.png", "이지스 2D 컨셉 4종 비교 그리드 (A/B/C/D)", "AEGIS PALADIN 4 CONCEPTS GRID",
         "쿼터뷰 치비(A)·쿼터뷰 애니메(B)·탑다운 택티컬(C)·HD-2D 픽셀(D) 4종 한눈에 비교.", False, "4종 그리드"),
        ("skill-a", "concept_a_quarter_chibi.png", "컨셉 A · 쿼터뷰 치비 (Quarter Chibi)", "CONCEPT A",
         "둥글고 친근한 쿼터뷰 SD 치비 비율의 이지스 팔라딘 컨셉.", False, "A안"),
        ("skill-b", "concept_b_quarter_anime.png", "컨셉 B · 쿼터뷰 애니메 (Quarter Anime)", "CONCEPT B",
         "선명한 애니메 비율과 갑주 디테일이 강조된 쿼터뷰 이지스 컨셉.", False, "B안"),
        ("skill-c", "concept_c_topdown_tactical.png", "컨셉 C · 탑다운 택티컬 (Top-Down Tactical)", "CONCEPT C",
         "전술 탑다운 시점에 맞춘 방패·검 실루엣 강조 이지스 컨셉.", False, "C안"),
        ("skill-d", "concept_d_aegis_canonical_hd2d.png", "컨셉 D · HD-2D 픽셀 정준안 (Canonical HD-2D)", "CONCEPT D · APPROVED",
         "01_수호기사 원화 기반으로 확정된 HD-2D 픽셀아트 정준 레퍼런스.", True, "D안 확정"),
    ]
    for cid, fname, title, sub, desc, is_px, badge in skill_concepts:
        gp = f"SkillAnimationOutput/aegis-paladin/character-concepts/{fname}"
        fp = extract_git_file(BR_SKILL, gp, f"art-styles/aegis-skill/{fname}", to_box=True)
        items.append(make_item(
            item_id=cid,
            section="art-styles",
            subgroup="이지스 팔라딘 2D 컨셉 4종 (A/B/C/D)",
            title=title,
            subtitle=sub,
            desc=desc,
            branch_label="캐릭터-스킬-제작",
            source_path=gp,
            local_file=fp,
            tags=["화풍비교", "이지스", "수호기사", "HD-2D", badge],
            is_pixel=is_px,
            badge=badge,
        ))

    # 2D. 5인 대표 영웅 × 5화풍 컨셉 (Roster-5Style-Concepts)
    m_r5s = git_show_json(BR_MAKER, "Character-Production/Roster-5Style-Concepts/manifest.json")
    fp = extract_git_file(
        BR_MAKER,
        f"Character-Production/Roster-5Style-Concepts/{m_r5s['board']}",
        "art-styles/roster-5styles/00_board.png",
        to_box=True,
    )
    items.append(make_item(
        item_id="roster5s-board",
        section="art-styles",
        subgroup="신규 영웅 5인 × 5화풍 탐색",
        title="영웅 5인 × 5화풍 탐색 종합 보드",
        subtitle="ROSTER 5-STYLE CONCEPTS BOARD",
        desc="아스트로맨서·나이트블레이드·건슬링거·실반오라클·버서커 각 영웅에 서로 다른 5가지 2D 화풍을 적용한 비교 보드.",
        branch_label="캐릭터-스프라이트-리소스-메이커",
        source_path=f"Character-Production/Roster-5Style-Concepts/{m_r5s['board']}",
        local_file=fp,
        tags=["화풍비교", "5인영웅", "종합보드"],
        badge="5화풍 보드",
    ))
    for st in m_r5s["styles"]:
        gp = f"Character-Production/Roster-5Style-Concepts/{st['file']}"
        fp = extract_git_file(BR_MAKER, gp, f"art-styles/roster-5styles/{st['file']}", to_box=True)
        items.append(make_item(
            item_id=f"roster5s-{st['id']}",
            section="art-styles",
            subgroup="신규 영웅 5인 × 5화풍 탐색",
            title=f"{st['style_name']} — {st['hero_name']}",
            subtitle=st.get("ref_tag", ""),
            desc=f"{st.get('desc1', '')} · {st.get('desc2', '')}".strip(" ·"),
            branch_label="캐릭터-스프라이트-리소스-메이커",
            source_path=gp,
            local_file=fp,
            tags=["화풍비교", "5인영웅", st["hero_name"], st.get("ref_tag", "")],
            is_pixel=bool(st.get("is_pixel")),
            badge="픽셀" if st.get("is_pixel") else f"{st['id']}안",
        ))

    # ------------------------------------------------------------------
    # 3. 플레이어블 5인 × 2D 게임플레이 & 하이엔드 SD (캐릭터-리소스-제작-2)
    # ------------------------------------------------------------------
    m_p5 = git_show_json(BR_RES2, "Character-Production/Playable5-2D-Concepts/manifest.json")
    fp = extract_git_file(
        BR_RES2,
        "Character-Production/Playable5-2D-Concepts/Preview-Playable5-2D-Concepts-Sheet.jpg",
        "playable5-2d/00_concepts_sheet.jpg",
        to_box=True,
    )
    items.append(make_item(
        item_id="p5-concepts-sheet",
        section="playable5-2d",
        subgroup="1차 5화풍 (수호기사·음유시인·쌍검·궁수·성운술사)",
        title="플레이어블 5인 × 1차 5화풍 종합 시트",
        subtitle="PLAYABLE 5 HEROES × 5 ART STYLES",
        desc="5개 역할군 대표(수호기사·음유시인·쌍검 암살자·숲의 궁수·성운술사)를 0° 수평 인게임 시점으로 5가지 2D 화풍 비교.",
        branch_label="캐릭터-리소스-제작-2",
        source_path="Character-Production/Playable5-2D-Concepts/Preview-Playable5-2D-Concepts-Sheet.jpg",
        local_file=fp,
        tags=["플레이어블5인", "화풍비교", "2D컨셉", "종합시트"],
        badge="5화풍 시트",
    ))
    for c in m_p5["concepts"]:
        gp = f"Character-Production/Playable5-2D-Concepts/{c['file']}"
        fname = Path(c["file"]).name
        fp = extract_git_file(BR_RES2, gp, f"playable5-2d/{fname}", to_box=True)
        items.append(make_item(
            item_id=f"p5-c-{c['id']}",
            section="playable5-2d",
            subgroup="1차 5화풍 (수호기사·음유시인·쌍검·궁수·성운술사)",
            title=c["titleKo"],
            subtitle=f"{c.get('titleEn', '')} · {c.get('proportions', '')}".strip(" ·"),
            desc=f"{c.get('subtitleKo', '')} — {c.get('readabilityNote', '')}".strip(" —"),
            branch_label="캐릭터-리소스-제작-2",
            source_path=gp,
            local_file=fp,
            tags=["플레이어블5인", "화풍비교", "2D컨셉", c.get("titleKo", "")],
            badge=f"화풍 0{c.get('order', '')}".strip(),
        ))

    fp = extract_git_file(
        BR_RES2,
        "Character-Production/Playable5-2D-Concepts/SD-Variations/Preview-SD-5Variations-Sheet.jpg",
        "playable5-2d/05_sd_variations_sheet.jpg",
        to_box=True,
    )
    items.append(make_item(
        item_id="p5-sd-sheet",
        section="playable5-2d",
        subgroup="5번 하이엔드 SD 스파인 베리에이션 5종 (5-1 ~ 5-5)",
        title="하이엔드 SD 스파인 6분할 비교 시트 (기준 05 + 5-1~5-5)",
        subtitle="HIGH-END SD SPINE 2D · 5 VARIATIONS",
        desc="05번 하이엔드 SD 스파인(2.7등신) 그림체 고정 상태에서 전투 VFX·표정·야간 림라이트·주간 글로시·질주 대시 5종 비교.",
        branch_label="캐릭터-리소스-제작-2",
        source_path="Character-Production/Playable5-2D-Concepts/SD-Variations/Preview-SD-5Variations-Sheet.jpg",
        local_file=fp,
        tags=["플레이어블5인", "하이엔드SD", "스파인", "베리에이션", "종합시트"],
        badge="SD 6분할",
    ))
    for v in m_p5["sdVariations"]:
        gp = f"Character-Production/Playable5-2D-Concepts/{v['file']}"
        fname = Path(v["file"]).name
        fp = extract_git_file(BR_RES2, gp, f"playable5-2d/{fname}", to_box=True)
        items.append(make_item(
            item_id=f"p5-sd-{v['id']}",
            section="playable5-2d",
            subgroup="5번 하이엔드 SD 스파인 베리에이션 5종 (5-1 ~ 5-5)",
            title=v["titleKo"],
            subtitle=f"{v.get('titleEn', '')} · {v.get('proportions', '')}".strip(" ·"),
            desc=f"{v.get('subtitleKo', '')} — {v.get('readabilityNote', '')}".strip(" —"),
            branch_label="캐릭터-리소스-제작-2",
            source_path=gp,
            local_file=fp,
            tags=["플레이어블5인", "하이엔드SD", "스파인", "베리에이션", v.get("titleKo", "")],
            badge=f"5-{v.get('order', '')}",
        ))

    # ------------------------------------------------------------------
    # 4. 5인 영웅 로스터 스타일 컨셉 (서브컬처 SD 정면 + 세피리아 도트 5인)
    # ------------------------------------------------------------------
    m_sd5 = git_show_json(BR_MAKER, "Character-Production/Roster-Style1-SD-Front5/manifest.json")
    fp = extract_git_file(
        BR_MAKER,
        "Character-Production/Roster-Style1-SD-Front5/Preview-Style1-Front-5Heroes.png",
        "roster-heroes/sd-front5/00_preview.png",
        to_box=True,
    )
    items.append(make_item(
        item_id="sd5-preview",
        section="roster-heroes",
        subgroup="서브컬처 말랑 SD 정면 5인 (2.0등신 Spine 2D)",
        title="서브컬처 말랑 SD 정면 5인 프리뷰 보드",
        subtitle="STYLE 1 · SQUISHY SD FRONT 5 HEROES",
        desc="트릭컬·블루아카 계열 2.0등신 말랑 SD 화풍으로 통일한 5인 영웅 정면 라인업.",
        branch_label="캐릭터-스프라이트-리소스-메이커",
        source_path="Character-Production/Roster-Style1-SD-Front5/Preview-Style1-Front-5Heroes.png",
        local_file=fp,
        tags=["5인영웅", "말랑SD", "서브컬처", "정면", "프리뷰"],
        badge="5인 보드",
    ))
    for h in m_sd5["heroes"]:
        gp = f"Character-Production/Roster-Style1-SD-Front5/{h['file']}"
        fp = extract_git_file(BR_MAKER, gp, f"roster-heroes/sd-front5/{h['file']}", to_box=True)
        items.append(make_item(
            item_id=f"sd5-{h['slug'].lower()}",
            section="roster-heroes",
            subgroup="서브컬처 말랑 SD 정면 5인 (2.0등신 Spine 2D)",
            title=h["title"],
            subtitle=f"{h.get('role', '')} · {h.get('sub', '')}".strip(" ·"),
            desc=h.get("desc", ""),
            branch_label="캐릭터-스프라이트-리소스-메이커",
            source_path=gp,
            local_file=fp,
            tags=["5인영웅", "말랑SD", "서브컬처", h["title"], h.get("role", "")],
            badge=h.get("role", "").split(" · ")[0],
        ))

    m_px5 = git_show_json(BR_MAKER, "Character-Production/Roster-Concepts-5Heroes/manifest.json")
    fp = extract_git_file(
        BR_MAKER,
        "Character-Production/Roster-Concepts-5Heroes/Preview-Astella-Roster-5Heroes.png",
        "roster-heroes/pixel-5heroes/00_preview.png",
        to_box=True,
    )
    items.append(make_item(
        item_id="px5-preview",
        section="roster-heroes",
        subgroup="세피리아 2-E 스타일 도트 영웅 5인 (1× Pixel)",
        title="세피리아풍 도트 영웅 5인 프리뷰 보드",
        subtitle="SEPHIRIA 2-E STYLE PIXEL · 5 HEROES",
        desc="이리스 세피리아 2-E 도트 규격에 맞춘 버서커·나이트블레이드·건슬링거·아스트로맨서·실반오라클 5인 도트 시트.",
        branch_label="캐릭터-스프라이트-리소스-메이커",
        source_path="Character-Production/Roster-Concepts-5Heroes/Preview-Astella-Roster-5Heroes.png",
        local_file=fp,
        tags=["5인영웅", "도트", "픽셀", "세피리아", "프리뷰"],
        is_pixel=True,
        badge="도트 보드",
    ))
    for h in m_px5["heroes"]:
        fname = h.get("file") or h["file_1x"]
        gp = f"Character-Production/Roster-Concepts-5Heroes/{fname}"
        fp = extract_git_file(BR_MAKER, gp, f"roster-heroes/pixel-5heroes/{fname}", to_box=True)
        items.append(make_item(
            item_id=f"px5-{h['slug'].lower()}",
            section="roster-heroes",
            subgroup="세피리아 2-E 스타일 도트 영웅 5인 (1× Pixel)",
            title=h["title"],
            subtitle=f"{h.get('role', '')} · {h.get('sub', '')}".strip(" ·"),
            desc=h.get("desc", ""),
            branch_label="캐릭터-스프라이트-리소스-메이커",
            source_path=gp,
            local_file=fp,
            tags=["5인영웅", "도트", "픽셀", "세피리아", h["title"], h.get("role", "")],
            is_pixel=True,
            badge="1× 도트",
        ))

    # ------------------------------------------------------------------
    # 5. 플레이어블 12인 세피리아(Sephiria) 타이니 도트 (현재 최신 메인 작업물)
    # ------------------------------------------------------------------
    seph_dir = REPO / "Character-Production" / "Playable12-Sephiria-Tiny"
    seph_overviews = [
        ("seph-eq-4dir", "Weapons/Preview-Sephiria12-Equipped-4Dir.png", "세피리아 12인 무기 장착 4방향 전체 시트",
         "SEPHIRIA TINY · EQUIPPED 4-DIR ALL 12", "헤어·뒷머리·의상 퀄리티 5 및 분리형 무기 12세트가 적용된 최신 통합 4방향 시트.", True, False, "최신 통합",
         "Character-Production/Playable12-Sephiria-Tiny/index.html"),
        ("seph-eq-walk", "Weapons/Preview-Sephiria12-Equipped-Walk.gif", "세피리아 12인 무기 장착 걷기 라이브 (GIF)",
         "SEPHIRIA TINY · EQUIPPED WALK LIVE", "12캐릭터가 각자 전용 무기를 장착한 채 대각 4방향으로 걷는 라이브 프리뷰.", True, True, "LIVE GIF",
         "Character-Production/Playable12-Sephiria-Tiny/index.html"),
        ("seph-weapons", "Weapons/Preview-Sephiria12-Weapons-Catalog.png", "별도 무기 도트 12세트 카탈로그",
         "SEPHIRIA SEPARATE WEAPONS 12 SETS", "주무기/보조무기 분리형 24px 네이티브 도트 무기 12종 전체 카탈로그.", True, False, "무기 12종",
         "Character-Production/Playable12-Sephiria-Tiny/index.html"),
        ("seph-diorama", "Preview-Sephiria12-Village-Diorama.gif", "세피리아 12인 마을 디오라마 (GIF)",
         "VILLAGE DIORAMA LIVE", "인게임 배경 스케일과 시인성을 확인하는 12캐릭터 마을 디오라마 애니메이션.", True, True, "디오라마",
         "Character-Production/Playable12-Sephiria-Tiny/index.html"),
        ("seph-all4dir", "Preview-Sephiria12-All4Dir-Sheet.png", "세피리아 12인 본체 4방향 시트 (무기 미장착)",
         "BODY ONLY 4-DIR SHEET", "무기 소켓 분리형 본체 12인의 대각 4방향 전체 비교 시트.", True, False, "본체 시트",
         "Character-Production/Playable12-Sephiria-Tiny/index.html"),
        ("seph-skills-17", "01_guardian/Skills/Preview-Guardian-Skills-All17.png", "01 수호기사 9키 스킬 17종 애니메이션 시트",
         "01 GUARDIAN · 17 SKILL ANIMATIONS", "기본 3타·방패 강타·수호 결계·궁극기 등 9키 전투 액션 17종 스프라이트 프리뷰.", True, False, "스킬 17종",
         "Character-Production/Playable12-Sephiria-Tiny/01_guardian/Skills/index.html"),
        ("seph-skills-4dir", "01_guardian/Skills/Preview-Guardian-Skills-4Dir.png", "01 수호기사 스킬 4방향 비교 시트",
         "01 GUARDIAN · SKILLS 4-DIR", "수호기사 대표 스킬들의 대각 4방향 연출 정렬 비교 시트.", True, False, "4방향 스킬",
         "Character-Production/Playable12-Sephiria-Tiny/01_guardian/Skills/index.html"),
    ]
    for sid, rel, title, sub, desc, is_px, is_g, badge, vhref in seph_overviews:
        items.append(make_item(
            item_id=sid,
            section="sephiria-12",
            subgroup="전체 시트 · 무기 · 스킬 · 디오라마",
            title=title,
            subtitle=sub,
            desc=desc,
            branch_label="Character-resource (현재)",
            source_path=f"Character-Production/Playable12-Sephiria-Tiny/{rel}",
            local_file=seph_dir / rel,
            tags=["세피리아", "도트", "12캐릭터", "최신", badge],
            is_pixel=is_px,
            is_gif=is_g,
            badge=badge,
            viewer_href=vhref,
        ))

    # 세피리아 퀄리티 진화 비교 4종
    seph_exps = [
        ("seph-exp-styles", "Concept-5Styles/Preview-5Concepts-Comparison.png", "Concept-5Styles/index.html",
         "세피리아 5스타일 컨셉 진화 비교", "CONCEPT 5 STYLES", "헤어 실루엣·눈 표정·의상 문장·스탠스 모션·종합 밸런스 5개 제안 비교 시트."),
        ("seph-exp-hair", "Hair-5Qualities/Preview-5HairQualities-Comparison.png", "Hair-5Qualities/index.html",
         "앞머리 렌더링 5단계 퀄리티 비교", "HAIR 5 QUALITIES (FRONT)", "클린 3톤부터 마스터 풀 디테일(5단계)까지 앞머리 렌더링 밀도 비교."),
        ("seph-exp-backhair", "Hair-Back-5Qualities/Preview-5BackHairQualities-Comparison.png", "Hair-Back-5Qualities/index.html",
         "뒷머리 렌더링 5단계 퀄리티 비교", "BACK-HAIR 5 QUALITIES", "실루엣 고정 상태에서 3D 볼륨·엔젤링·파스텔 그라데이션·실크 웨이브 5단계 비교."),
        ("seph-exp-outfit", "Outfit-5Qualities/Preview-5OutfitQualities-Comparison.png", "Outfit-5Qualities/index.html",
         "의상 렌더링 5단계 퀄리티 비교", "OUTFIT 5 QUALITIES", "원단 볼륨·칼라 주름·금속 문장·프릴 커프스·마스터 코스튬 5단계 비교."),
    ]
    for eid, rel, vrel, title, sub, desc in seph_exps:
        items.append(make_item(
            item_id=eid,
            section="sephiria-12",
            subgroup="세피리아 퀄리티 진화 실험 비교 (4종)",
            title=title,
            subtitle=sub,
            desc=desc,
            branch_label="Character-resource (현재)",
            source_path=f"Character-Production/Playable12-Sephiria-Tiny/{rel}",
            local_file=seph_dir / rel,
            tags=["세피리아", "도트", "퀄리티비교", "12캐릭터"],
            is_pixel=True,
            badge="5단계 비교",
            viewer_href=f"Character-Production/Playable12-Sephiria-Tiny/{vrel}",
        ))

    # 세피리아 12캐릭터 개별 4방향 네이티브 시트
    for num, slug, ko, en, role, desc, _ in OFFICIAL_12:
        fp = seph_dir / slug / "Native-24px" / f"{slug}_4Dir_Sheet.png"
        if fp.exists():
            items.append(make_item(
                item_id=f"seph-char-{slug}",
                section="sephiria-12",
                subgroup="12캐릭터 개별 4방향 네이티브 도트",
                title=f"{num} · {ko} (세피리아 4방향)",
                subtitle=f"{en} · Native 24px 4-Dir Sheet",
                desc=desc,
                branch_label="Character-resource (현재)",
                source_path=f"Character-Production/Playable12-Sephiria-Tiny/{slug}/Native-24px/{slug}_4Dir_Sheet.png",
                local_file=fp,
                tags=["세피리아", "도트", "12캐릭터", ko, en.lower()],
                is_pixel=True,
                badge="24px 도트",
                viewer_href="Character-Production/Playable12-Sephiria-Tiny/index.html",
            ))

    # ------------------------------------------------------------------
    # 6. 플레이어블 12인 & 이지스 클래식 16비트 도트 (80px)
    # ------------------------------------------------------------------
    px16_dir = REPO / "Character-Production" / "Playable12-16Bit-Pixel"
    aegis16_dir = REPO / "Character-Production" / "Aegis-16Bit-Pixel"
    px16_overviews = [
        ("px16-all4dir", px16_dir / "Preview-Playable12-All4Dir-Sheet.png",
         "플레이어블 12인 클래식 16비트 4방향 시트", "PLAYABLE 12 · 16-BIT 80PX 4-DIR",
         "80×80px 무손실 16비트 도트 화풍으로 제작한 플레이어블 12캐릭터 4방향(남·동·북·서) 통합 시트.", True, False, "12인 시트",
         "Character-Production/Playable12-16Bit-Pixel/index.html"),
        ("px16-idle-gif", px16_dir / "Preview-Playable12-Idle-Live.gif",
         "플레이어블 12인 16비트 대기(Idle) 라이브 (GIF)", "PLAYABLE 12 · IDLE 6F LIVE",
         "12캐릭터 전체의 6프레임 대기 모션을 한 화면에서 확인하는 라이브 GIF.", True, True, "IDLE GIF",
         "Character-Production/Playable12-16Bit-Pixel/index.html"),
        ("px16-walk-gif", px16_dir / "Preview-Playable12-Walk-Live.gif",
         "플레이어블 12인 16비트 걷기(Walk) 라이브 (GIF)", "PLAYABLE 12 · WALK 6F LIVE",
         "12캐릭터 전체의 6프레임 걷기 사이클을 한 화면에서 확인하는 라이브 GIF.", True, True, "WALK GIF",
         "Character-Production/Playable12-16Bit-Pixel/index.html"),
        ("px16-aegis-fb", aegis16_dir / "Preview-Aegis-16Bit-FrontBack.png",
         "이지스 16비트 도트 앞/뒤 & 전장 AoE 시인성 QA", "AEGIS 16-BIT · FRONT/BACK QA",
         "이지스 80×80px 앞/뒤 5배 쇼케이스, 픽셀 정렬선, 인게임 1×/2×/3× 및 붉은 장판 AoE 테스트.", True, False, "이지스 QA",
         "Character-Production/Aegis-16Bit-Pixel/index.html"),
    ]
    for pid, fp, title, sub, desc, is_px, is_g, badge, vhref in px16_overviews:
        items.append(make_item(
            item_id=pid,
            section="pixel16-12",
            subgroup="16비트 도트 전체 시트 & 라이브 애니메이션",
            title=title,
            subtitle=sub,
            desc=desc,
            branch_label="Character-resource (현재)",
            source_path=rel_posix(fp),
            local_file=fp,
            tags=["16비트", "도트", "12캐릭터", "80px", badge],
            is_pixel=is_px,
            is_gif=is_g,
            badge=badge,
            viewer_href=vhref,
        ))

    for num, slug, ko, en, role, desc, _ in OFFICIAL_12:
        gif_fp = px16_dir / slug / "Idle-Style3-6F" / f"{slug}_Idle_Style3_2x.gif"
        sheet_fp = px16_dir / slug / "Native-80px" / f"{slug}_4Dir_Sheet.png"
        fp = gif_fp if gif_fp.exists() else sheet_fp
        if fp.exists():
            items.append(make_item(
                item_id=f"px16-char-{slug}",
                section="pixel16-12",
                subgroup="12캐릭터 개별 16비트 대기 애니메이션 (2× GIF)",
                title=f"{num} · {ko} (16비트 대기 모션)",
                subtitle=f"{en} · 80px 6F Idle GIF",
                desc=desc,
                branch_label="Character-resource (현재)",
                source_path=rel_posix(fp),
                local_file=fp,
                tags=["16비트", "도트", "12캐릭터", "GIF", ko, en.lower()],
                is_pixel=True,
                is_gif=(fp.suffix.lower() == ".gif"),
                badge="16비트 GIF",
                viewer_href="Character-Production/Playable12-16Bit-Pixel/index.html",
            ))

    # ------------------------------------------------------------------
    # 7. 이리스(Eris / Iris) 2D·쿼터뷰·턴어라운드 컨셉
    # ------------------------------------------------------------------
    iris_style_entries = [
        # Reference & Master collection
        (BR_MAKER, "Character-Production/Iris/Reference/Iris_Concept_UserReference.png",
         "iris-styles/00_reference.png", "iris-ref", "기준 원화 & 종합 컬렉션",
         "이리스(Eris) 기준 원화 레퍼런스", "ERIS CONCEPT USER REFERENCE",
         "이리스 2D 스타일·픽셀·턴어라운드 작업의 기준이 된 공식 레퍼런스 원화.", False, "기준 원화"),
        (BR_MAKER, "Character-Production/Iris/All-Concepts-Collection/Preview-All-Concepts-Master.png",
         "iris-styles/01_all_concepts_master.png", "iris-all-master", "기준 원화 & 종합 컬렉션",
         "이리스 전체 컨셉 마스터 컬렉션", "ERIS ALL CONCEPTS MASTER",
         "이리스로 실험한 주요 화풍·등신·픽셀 컨셉들을 한 장에 모아 비교한 마스터 보드.", False, "마스터 보드"),

        # FrontView 0deg 5Concepts
        (BR_CONCEPT, "Character-Production/Eris/2D-Styles/FrontView-0deg-5Concepts/Preview-Front0deg-5Concepts-Sheet.jpg",
         "iris-styles/02_front0deg_sheet.jpg", "iris-f0-sheet", "0° 정면 5컨셉 (캐릭터-컨셉아트)",
         "이리스 0° 정면 5화풍 시트", "FRONT-VIEW 0° · 5 CONCEPTS SHEET",
         "0° 완전 정면 시점의 하이비트 픽셀·바닐라웨어 회화·볼드 잉크·클래식 SD·스파인 모던 셀 5종 비교.", False, "0° 5종 시트"),
        (BR_CONCEPT, "Character-Production/Eris/2D-Styles/FrontView-0deg-5Concepts/Preview-Front0deg-5Concepts-Arena.jpg",
         "iris-styles/03_front0deg_arena.jpg", "iris-f0-arena", "0° 정면 5컨셉 (캐릭터-컨셉아트)",
         "이리스 0° 정면 5화풍 아레나 인게임 테스트", "FRONT-VIEW 0° · ARENA TEST",
         "실제 레이드 아레나 배경 위에서 0° 정면 5화풍의 시인성과 스케일을 비교한 테스트 컷.", False, "아레나 테스트"),

        # True 45deg 5Concepts
        (BR_CONCEPT, "Character-Production/Eris/2D-Styles/True-45deg-View-5Concepts/Preview-45deg-5Concepts-Sheet.jpg",
         "iris-styles/04_true45_sheet.jpg", "iris-45-sheet", "45° 탑다운 & 인게임 5스타일 (캐릭터-컨셉아트)",
         "이리스 45° 탑다운 5컨셉 시트", "TRUE 45° TOP-DOWN · 5 CONCEPTS",
         "45° 하이앵글 탑다운 시점 기준 HD픽셀·아이소메트릭 ARPG·구아슈 회화·애니메 셀·택티컬 픽셀 5종.", False, "45° 5종"),
        (BR_CONCEPT, "Character-Production/Eris/2D-Styles/Ingame-Concepts-5Styles/Preview-5Styles-Sheet.jpg",
         "iris-styles/05_ingame5_sheet.jpg", "iris-ing5-sheet", "45° 탑다운 & 인게임 5스타일 (캐릭터-컨셉아트)",
         "이리스 인게임 5스타일 비교 시트", "INGAME CONCEPTS · 5 STYLES",
         "핸드페인팅 판타지·크리스프 액션 셀·HD 픽셀·스토리북 구아슈·스파인 모듈러 플랫 5화풍 시트.", False, "인게임 5종"),
        (BR_MAKER, "Character-Production/Iris/StyleConcepts-StarlightSoftCel/Preview-StarlightSoftCel-5Concepts-Sheet.jpg",
         "iris-styles/06_starlight_softcel_sheet.jpg", "iris-softcel-sheet", "45° 탑다운 & 인게임 5스타일 (캐릭터-컨셉아트)",
         "이리스 스타라이트 소프트 셀 5컨셉", "STARLIGHT SOFT CEL · 5 CONCEPTS",
         "벨벳 파스텔 SD·치비 스타라이트 셀·아레나 팝 액션·클린 리그 모던·에어리 일러스트 파스텔 5종.", False, "소프트셀 5종"),

        # Quarter45 render & pixel (캐릭터-애니메이션-시트-제작)
        (BR_ANIM, "Character-Production/Eris/2D-Styles/2026-11-23-quarter45-render-styles/contact-sheet.png",
         "iris-styles/07_quarter45_render_sheet.png", "iris-q45-render", "45° 쿼터뷰 렌더 & 픽셀 5종 (캐릭터-애니메이션-시트-제작)",
         "이리스 45° 쿼터뷰 렌더 스타일 5종 시트", "QUARTER-45 RENDER 5 STYLES",
         "3D 리그 기반으로 추출한 애니메 셀·16비트 픽셀·수채화·망가 스크린톤·플랫 벡터 5종 비교.", False, "렌더 5종"),
        (BR_ANIM, "Character-Production/Eris/2D-Styles/2026-11-23-pixel-quarter45/sheet.png",
         "iris-styles/08_quarter45_pixel_sheet.png", "iris-q45-pixel", "45° 쿼터뷰 렌더 & 픽셀 5종 (캐릭터-애니메이션-시트-제작)",
         "이리스 45° 쿼터뷰 수작업 픽셀 5종 시트", "QUARTER-45 HAND-BUILT PIXEL 5 STYLES",
         "클래식 MMO·HD 디테일·타이니 SD·파스텔 라인리스·레트로 디더 5종 쿼터뷰 도트 시트.", True, "쿼터 픽셀 5종"),

        # 8-Direction turnaround sheets
        (BR_CONCEPT, "Character-Production/Eris/2D-Styles/EyeLevel-8Dir-FrontView/Preview-EyeLevel-8Dir-Sheet.jpg",
         "iris-styles/10_eyelevel_8dir.jpg", "iris-8dir-eye", "이리스 8방향 턴어라운드 시트 (7화풍)",
         "이리스 아이레벨(0°) 8방향 시트", "EYE-LEVEL 8-DIRECTION SHEET",
         "수평 0° 카메라 시점의 8방향(S/SW/W/NW/N/NE/E/SE) 턴어라운드 시트.", False, "8방향"),
        (BR_CONCEPT, "Character-Production/Eris/2D-Styles/HD-Pixel-Art-8Dir-45deg/Preview-HDPixel-8Dir-Sheet.jpg",
         "iris-styles/11_hdpixel_8dir.jpg", "iris-8dir-hdpx", "이리스 8방향 턴어라운드 시트 (7화풍)",
         "이리스 HD 픽셀아트 45° 8방향 시트", "HD PIXEL ART 45° · 8-DIR",
         "45° 하이앵글 HD 픽셀아트 화풍의 8방향 전체 턴어라운드 시트.", False, "HD픽셀 8방향"),
        (BR_CONCEPT, "Character-Production/Eris/2D-Styles/Isometric-ARPG-8Dir-45deg/Preview-IsoARPG-8Dir-Sheet.jpg",
         "iris-styles/12_isoarpg_8dir.jpg", "iris-8dir-iso", "이리스 8방향 턴어라운드 시트 (7화풍)",
         "이리스 아이소메트릭 ARPG 45° 8방향 시트", "ISOMETRIC ARPG 45° · 8-DIR",
         "4등신 아이소메트릭 ARPG 스타일 8방향 턴어라운드 시트.", False, "ARPG 8방향"),
        (BR_CONCEPT, "Character-Production/Eris/2D-Styles/Handpainted-Fantasy-8Dir-45deg/Preview-Handpainted-8Dir-Sheet.jpg",
         "iris-styles/13_handpainted_8dir.jpg", "iris-8dir-hp", "이리스 8방향 턴어라운드 시트 (7화풍)",
         "이리스 핸드페인팅 판타지 45° 8방향 시트", "HANDPAINTED FANTASY 45° · 8-DIR",
         "회화풍 핸드페인팅 판타지 스타일의 8방향 턴어라운드 시트.", False, "회화 8방향"),
        (BR_CONCEPT, "Character-Production/Eris/2D-Styles/Storybook-Gouache-8Dir-45deg/Preview-Gouache-8Dir-Sheet.jpg",
         "iris-styles/14_gouache_8dir.jpg", "iris-8dir-gouache", "이리스 8방향 턴어라운드 시트 (7화풍)",
         "이리스 스토리북 구아슈 45° 8방향 시트", "STORYBOOK GOUACHE 45° · 8-DIR",
         "따뜻한 동화책 구아슈 질감으로 제작한 8방향 턴어라운드 시트.", False, "구아슈 8방향"),
        (BR_MAKER, "Character-Production/Iris/Concept03-ArenaPop-8Dir/Preview-Concept03-ArenaPop-8Dir-Sheet.jpg",
         "iris-styles/15_arenapop_8dir.jpg", "iris-8dir-arenapop", "이리스 8방향 턴어라운드 시트 (7화풍)",
         "이리스 아레나 팝 액션 8방향 시트", "CONCEPT 03 ARENA POP · 8-DIR",
         "전장 팝 컬러와 명쾌한 실루엣 중심의 아레나 팝 8방향 턴어라운드.", False, "팝액션 8방향"),
        (BR_MAKER, "Character-Production/Iris/Concept04-CleanRig-8Dir/Preview-Concept04-CleanRig-8Dir-Sheet.jpg",
         "iris-styles/16_cleanrig_8dir.jpg", "iris-8dir-cleanrig", "이리스 8방향 턴어라운드 시트 (7화풍)",
         "이리스 클린 리그 모던 8방향 시트", "CONCEPT 04 CLEAN RIG · 8-DIR",
         "2D 리깅/스파인 분할에 최적화된 깔끔한 클린 리그 8방향 시트.", False, "클린리그 8방향"),
    ]
    branch_name_map = {
        BR_CONCEPT: "캐릭터-컨셉아트",
        BR_MAKER: "캐릭터-스프라이트-리소스-메이커",
        BR_ANIM: "캐릭터-애니메이션-시트-제작",
    }
    for br, gp, dest, iid, sg, title, sub, desc, is_px, badge in iris_style_entries:
        fp = extract_git_file(br, gp, dest, to_box=True)
        items.append(make_item(
            item_id=iid,
            section="iris-styles",
            subgroup=sg,
            title=title,
            subtitle=sub,
            desc=desc,
            branch_label=branch_name_map[br],
            source_path=gp,
            local_file=fp,
            tags=["이리스", "Eris", "2D컨셉", sg, badge],
            is_pixel=is_px,
            badge=badge,
        ))

    # ------------------------------------------------------------------
    # 8. 이리스 픽셀·세피리아 진화 아카이브 (캐릭터-스프라이트-리소스-메이커)
    # ------------------------------------------------------------------
    iris_pixel_entries = [
        ("Character-Production/Iris/Pixel-Front-5Concepts-v2/Preview-Front-5-Concepts-v2.png",
         "iris-pixel/01_front5_v2.png", "iris-px-front5",
         "이리스 정면 픽셀 5컨셉 v2", "PIXEL FRONT 5 CONCEPTS V2",
         "정면 시점 기준 다양한 도트 비율과 셰이딩을 비교한 5컨셉 v2 시트.", True, False, "정면 5종"),
        ("Character-Production/Iris/Pixel-GT-CQ-5Concepts/Preview-GT-CQ-5Concepts.png",
         "iris-pixel/02_gt_cq_5.png", "iris-px-gtcq",
         "이리스 가테/크퀘 계열 픽셀 5컨셉", "PIXEL GT / CQ 5 CONCEPTS",
         "가디언 테일즈·크루세이더 퀘스트 감성의 컴팩트 도트 5컨셉 비교.", True, False, "GT/CQ 5종"),
        ("Character-Production/Iris/Pixel-Mini-Concepts/Preview-Mini-5-Concepts.png",
         "iris-pixel/03_mini5.png", "iris-px-mini5",
         "이리스 미니 픽셀 5컨셉", "PIXEL MINI 5 CONCEPTS",
         "초소형 미니 도트 비율 5종의 얼굴·실루엣 가독성 비교 시트.", True, False, "미니 5종"),
        ("Character-Production/Iris/Pixel-Sephiria-5Concepts/Preview-Sephiria-5Concepts.png",
         "iris-pixel/04_sephiria5.png", "iris-px-seph5",
         "이리스 세피리아풍 픽셀 5컨셉", "PIXEL SEPHIRIA 5 CONCEPTS",
         "클래식 닷아이·바운시 미니·마이크로 세피리아·동화 웜·크리스프 로그라이크 5종.", True, False, "세피리아 5종"),
        ("Character-Production/Iris/Pixel-Sephiria-2-Family5/Preview-Sephiria2-Family5.png",
         "iris-pixel/05_sephiria2_family5.png", "iris-px-seph2f",
         "이리스 세피리아 2번 계열 심화 5종 (2-A ~ 2-E)", "SEPHIRIA 2 FAMILY 5",
         "세피리아 2번 방향을 5가지 세밀한 스타일(2-A~2-E 아케이드 액션)로 발전시킨 비교.", True, False, "2계열 5종"),
        ("Character-Production/Iris/Pixel-Sephiria-2E-Turnaround4/Preview-Sephiria2E-Turnaround4.png",
         "iris-pixel/06_sephiria2e_4dir.png", "iris-px-seph2e4",
         "이리스 세피리아 2-E 4방향 턴어라운드", "SEPHIRIA 2-E · 4-DIR TURNAROUND",
         "최종 선정된 세피리아 2-E 롱헤어 버전의 남·서·동·북 4방향 턴어라운드 시트.", True, False, "2-E 4방향"),
        ("Character-Production/Iris/Pixel-Sephiria-2E-Turnaround4/Iris-Sephiria2E-Turnaround-Spin.gif",
         "iris-pixel/07_sephiria2e_spin.gif", "iris-px-seph2espin",
         "이리스 세피리아 2-E 4방향 회전 (GIF)", "SEPHIRIA 2-E · TURNAROUND SPIN GIF",
         "세피리아 2-E 4방향 스프라이트의 실루엣 일관성을 확인하는 회전 애니메이션.", True, True, "회전 GIF"),
        ("Character-Production/Iris/Pixel-Sephiria/Preview-Sephiria-Pixel-Sheet.png",
         "iris-pixel/08_sephiria_sheet.png", "iris-px-sephsheet",
         "이리스 세피리아 픽셀 모션 시트", "SEPHIRIA PIXEL MOTION SHEET",
         "세피리아 스타일 이리스의 대기/달리기 스프라이트 종합 시트.", True, False, "모션 시트"),
    ]
    for gp, dest, iid, title, sub, desc, is_px, is_g, badge in iris_pixel_entries:
        fp = extract_git_file(BR_MAKER, gp, dest, to_box=True)
        items.append(make_item(
            item_id=iid,
            section="iris-pixel",
            subgroup="이리스 픽셀 · 세피리아 진화 히스토리",
            title=title,
            subtitle=sub,
            desc=desc,
            branch_label="캐릭터-스프라이트-리소스-메이커",
            source_path=gp,
            local_file=fp,
            tags=["이리스", "Eris", "도트", "픽셀", "세피리아", badge],
            is_pixel=is_px,
            is_gif=is_g,
            badge=badge,
        ))

    all_sections = [
        {"id": "official-12", "title": "공식 12인 원화", "en": "Official 12 Roster", "desc": "플레이어블 12캐릭터의 기준이 되는 최종 수정 고해상도 원화 일러스트 (1024×1536)"},
        {"id": "sephiria-12", "title": "세피리아 12인 도트", "en": "Sephiria Tiny 12 (Latest)", "desc": "현재 최신 메인 작업물: 12인 본체+별도 무기 12세트, 퀄리티 5단계 진화, 수호기사 9키 스킬 17종"},
        {"id": "art-styles", "title": "화풍 방향성 비교", "en": "Art Style Exploration", "desc": "화풍 10종(S01~S10), 이지스 45° 순수 2D 6종, 이지스 A~D 4종, 신규 영웅 5인 × 5화풍"},
        {"id": "playable5-2d", "title": "플레이어블 5인 2D/SD", "en": "Playable 5 × 2D & SD", "desc": "역할군 대표 5인의 0° 수평 1차 5화풍 및 하이엔드 SD 스파인 베리에이션 5-1~5-5"},
        {"id": "roster-heroes", "title": "영웅 5인 로스터 컨셉", "en": "5 Heroes Roster Concepts", "desc": "서브컬처 말랑 SD 정면 5인 및 세피리아 2-E 스타일 1× 도트 영웅 5인"},
        {"id": "pixel16-12", "title": "16비트 12인 도트", "en": "Classic 16-Bit 80px", "desc": "80×80px 클래식 16비트 도트 12캐릭터 4방향, 대기/걷기 6프레임 애니메이션, 이지스 QA"},
        {"id": "iris-styles", "title": "이리스 2D·8방향", "en": "Eris 2D & 8-Dir", "desc": "이리스 기준 원화, 0°/45°/인게임/소프트셀/쿼터뷰 화풍 컨셉 및 8방향 턴어라운드 7화풍"},
        {"id": "iris-pixel", "title": "이리스 픽셀 진화", "en": "Eris Pixel Evolution", "desc": "정면·GT/CQ·미니·세피리아 5종에서 세피리아 2-E 4방향까지 이어진 픽셀 화풍 진화 기록"},
    ]

    main_viewers = [
        {"title": "세피리아 12인 본체 + 별도 무기 뷰어", "badge": "최신 메인", "desc": "12캐릭터 대각 4방향 무기 장착 ON/OFF, 애니메이션 재생 및 확대 비교", "href": "Character-Production/Playable12-Sephiria-Tiny/index.html"},
        {"title": "01 수호기사 9키 스킬 17종 샌드박스", "badge": "인터랙티브", "desc": "키보드로 직접 17개 스킬 애니메이션과 VFX를 재생해 보는 인터랙티브 샌드박스", "href": "Character-Production/Playable12-Sephiria-Tiny/01_guardian/Skills/index.html"},
        {"title": "세피리아 5스타일 컨셉 비교 뷰어", "badge": "비교 뷰어", "desc": "헤어·표정·의상·스탠스·종합 5개 제안 실시간 전환 비교", "href": "Character-Production/Playable12-Sephiria-Tiny/Concept-5Styles/index.html"},
        {"title": "세피리아 앞머리 / 뒷머리 / 의상 5퀄리티", "badge": "3종 링크", "desc": "앞머리 5단계 퀄리티 비교 뷰어 (뒷머리/의상도 바로 이동 가능)", "href": "Character-Production/Playable12-Sephiria-Tiny/Hair-5Qualities/index.html"},
        {"title": "세피리아 뒷머리 5퀄리티 뷰어", "badge": "비교 뷰어", "desc": "실루엣 고정 뒷머리 렌더링 5단계 밀도 비교", "href": "Character-Production/Playable12-Sephiria-Tiny/Hair-Back-5Qualities/index.html"},
        {"title": "세피리아 의상 5퀄리티 뷰어", "badge": "비교 뷰어", "desc": "앞/뒤 의상 원단·주름·금속 문장·프릴 5단계 퀄리티 비교", "href": "Character-Production/Playable12-Sephiria-Tiny/Outfit-5Qualities/index.html"},
    ]

    box_viewers = [
        {"title": "플레이어블 12인 16비트 도트 뷰어", "badge": "16비트", "desc": "80px 12캐릭터 4방향 + 대기/걷기 6F 라이브 뷰어", "href": "Character-Production/Playable12-16Bit-Pixel/index.html"},
        {"title": "이지스 45° 탑다운 순수 2D 6종 뷰어", "badge": "화풍 비교", "desc": "배경 4종·크기 슬라이더·인게임 128px·바닥 그림자 토글 뷰어", "href": "Character-Production/Aegis-TopDown45-Concepts/index.html"},
        {"title": "이지스 16비트 4방향 & 대기 5스타일", "badge": "이지스 QA", "desc": "이지스 16비트 확정 4방향 및 대기 모션 5스타일 비교 뷰어", "href": "Character-Production/Aegis-16Bit-Pixel/index.html"},
    ]

    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    main_items = [it for it in items if it["section"] in MAIN_SECTION_IDS]
    box_items = [it for it in items if it["section"] not in MAIN_SECTION_IDS]
    main_sections = [s for s in all_sections if s["id"] in MAIN_SECTION_IDS]
    box_sections = [s for s in all_sections if s["id"] not in MAIN_SECTION_IDS]

    main_catalog = {
        "generatedAt": now,
        "project": "ASTELLA",
        "kind": "main",
        "branches": sorted({it["branch"] for it in main_items}),
        "sections": main_sections,
        "interactiveViewers": main_viewers,
        "items": main_items,
        "archiveBoxCount": len(box_items),
    }
    box_catalog = {
        "generatedAt": now,
        "project": "ASTELLA",
        "kind": "archive-box",
        "branches": sorted({it["branch"] for it in box_items}),
        "sections": box_sections,
        "interactiveViewers": box_viewers,
        "items": box_items,
        "mainCount": len(main_items),
    }

    ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)
    BOX_DIR.mkdir(parents=True, exist_ok=True)
    CATALOG_PATH.write_text(json.dumps(main_catalog, ensure_ascii=False, indent=2), encoding="utf-8")
    BOX_CATALOG_PATH.write_text(json.dumps(box_catalog, ensure_ascii=False, indent=2), encoding="utf-8")
    return main_catalog, box_catalog


def render_html(
    catalog: dict[str, Any],
    *,
    page_title: str,
    eyebrow: str,
    hero_h1_html: str,
    hero_desc: str,
    search_placeholder: str,
    hub_title: str,
    rel_prefix: str = "",
    companion_link_href: str = "",
    companion_link_label: str = "",
    companion_link_count: str = "",
) -> str:
    # Build an inline-embedded copy of catalog so the HTML is 100% self-contained
    # even when opened inside preview panes, copied standalone, or moved out of repo.
    embedded_items = []
    for it in catalog["items"]:
        it_copy = dict(it)
        it_copy["embed"] = make_embed_data_uri(REPO / it["src"], is_pixel=bool(it["isPixel"]))
        if rel_prefix:
            it_copy["src"] = rel_prefix + it_copy["src"]
            it_copy["thumb"] = rel_prefix + it_copy["thumb"]
            if it_copy.get("viewerHref"):
                it_copy["viewerHref"] = rel_prefix + it_copy["viewerHref"]
        embedded_items.append(it_copy)

    embedded_viewers = []
    for v in catalog["interactiveViewers"]:
        v_copy = dict(v)
        if rel_prefix and v_copy.get("href"):
            v_copy["href"] = rel_prefix + v_copy["href"]
        embedded_viewers.append(v_copy)

    embedded_catalog = dict(catalog)
    embedded_catalog["items"] = embedded_items
    embedded_catalog["interactiveViewers"] = embedded_viewers
    data_json = json.dumps(embedded_catalog, ensure_ascii=False).replace("</", "<\\/")
    total_items = len(catalog["items"])
    total_sections = len(catalog["sections"])
    generated_at = catalog["generatedAt"]

    companion_pill = ""
    if companion_link_href:
        companion_pill = (
            f'<a class="stat-pill stat-link" href="{companion_link_href}" title="{companion_link_label}">'
            f'<strong>{companion_link_count}</strong><span>{companion_link_label} ↗</span></a>'
        )

    return f"""<!doctype html>
<html lang="ko" data-theme="dark">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{page_title}</title>
  <style>
    :root {{
      --bg: #0c1220;
      --bg-elev: #121b2e;
      --bg-card: #162238;
      --bg-hover: #1c2c48;
      --ink: #eef2f9;
      --muted: #98a7c2;
      --gold: #d6bc84;
      --gold-dim: rgba(214, 188, 132, 0.22);
      --accent: #6da8ff;
      --border: rgba(255, 255, 255, 0.09);
      --shadow: 0 14px 36px rgba(0, 0, 0, 0.35);
      --stage-checker: repeating-conic-gradient(#1f2b42 0% 25%, #162033 0% 50%) 50% / 18px 18px;
      --stage-dark: radial-gradient(circle at 50% 42%, #243354 0%, #101726 78%);
      --stage-light: linear-gradient(180deg, #f7f4ec 0%, #ebe5d6 100%);
      --stage-boss: radial-gradient(circle at 50% 62%, rgba(210, 46, 62, 0.45) 0%, rgba(118, 22, 34, 0.55) 42%, #17121f 85%);
      --radius: 14px;
      --font-sans: 'Pretendard', 'Malgun Gothic', 'Apple SD Gothic Neo', system-ui, sans-serif;
      --font-serif: Georgia, 'Batang', serif;
    }}
    html[data-theme="light"] {{
      --bg: #f4f1ea;
      --bg-elev: #fbf9f4;
      --bg-card: #ffffff;
      --bg-hover: #f3eee2;
      --ink: #1d293d;
      --muted: #616d80;
      --gold: #9a7a3a;
      --gold-dim: rgba(154, 122, 58, 0.16);
      --accent: #2c62c9;
      --border: rgba(29, 41, 61, 0.12);
      --shadow: 0 10px 28px rgba(25, 36, 56, 0.08);
      --stage-checker: repeating-conic-gradient(#e7e3d8 0% 25%, #f6f4ee 0% 50%) 50% / 18px 18px;
    }}
    * {{ box-sizing: border-box; }}
    html {{ scroll-behavior: smooth; }}
    body {{
      margin: 0;
      background: var(--bg);
      color: var(--ink);
      font-family: var(--font-sans);
      font-size: 14px;
      line-height: 1.55;
      -webkit-font-smoothing: antialiased;
    }}
    a {{ color: inherit; text-decoration: none; }}
    button, input, select {{ font: inherit; color: inherit; }}
    button {{ cursor: pointer; }}

    .wrap {{
      max-width: 1640px;
      margin: 0 auto;
      padding: 0 28px;
    }}

    /* Hero Header */
    .hero {{
      background: linear-gradient(135deg, #101b33 0%, #172746 58%, #1d2d4e 100%);
      color: #f3efe4;
      border-bottom: 1px solid rgba(214, 188, 132, 0.28);
      position: relative;
      overflow: hidden;
    }}
    .hero::after {{
      content: "";
      position: absolute;
      width: 520px; height: 520px;
      right: -80px; top: -180px;
      border-radius: 50%;
      border: 1px solid rgba(214, 188, 132, 0.16);
      box-shadow: inset 0 0 90px rgba(214, 188, 132, 0.08);
      pointer-events: none;
    }}
    .hero-inner {{
      padding: 28px 0 26px;
      display: flex;
      flex-wrap: wrap;
      align-items: flex-end;
      justify-content: space-between;
      gap: 20px;
      position: relative;
      z-index: 1;
    }}
    .eyebrow {{
      font-size: 11px;
      letter-spacing: 0.22em;
      text-transform: uppercase;
      color: #d6bc84;
      margin-bottom: 8px;
    }}
    .hero h1 {{
      margin: 0;
      font-family: var(--font-serif);
      font-weight: 400;
      font-size: clamp(24px, 3vw, 36px);
      letter-spacing: -0.02em;
    }}
    .hero h1 span {{ color: #e6cf9b; }}
    .hero-desc {{
      margin: 8px 0 0;
      color: #c2cde0;
      max-width: 720px;
      font-size: 13px;
    }}
    .hero-stats {{
      display: flex;
      gap: 12px;
      flex-wrap: wrap;
    }}
    .stat-pill {{
      background: rgba(12, 18, 32, 0.45);
      border: 1px solid rgba(214, 188, 132, 0.25);
      border-radius: 12px;
      padding: 10px 16px;
      min-width: 110px;
      text-align: center;
    }}
    .stat-pill strong {{
      display: block;
      font-size: 22px;
      font-family: var(--font-serif);
      color: #eedab0;
      line-height: 1.1;
    }}
    .stat-pill span {{
      font-size: 11px;
      color: #b7c4da;
    }}
    .stat-link {{
      transition: transform 0.14s ease, border-color 0.14s ease, background 0.14s ease;
    }}
    .stat-link:hover {{
      transform: translateY(-2px);
      border-color: #eedab0;
      background: rgba(214, 188, 132, 0.18);
    }}

    /* Sticky Toolbar */
    .toolbar-wrap {{
      position: sticky;
      top: 0;
      z-index: 40;
      background: color-mix(in srgb, var(--bg-elev) 92%, transparent);
      backdrop-filter: blur(12px);
      border-bottom: 1px solid var(--border);
    }}
    .tabs {{
      display: flex;
      gap: 6px;
      overflow-x: auto;
      padding: 12px 0 10px;
      scrollbar-width: thin;
    }}
    .tab-btn {{
      flex: 0 0 auto;
      border: 1px solid var(--border);
      background: var(--bg-card);
      color: var(--muted);
      padding: 7px 13px;
      border-radius: 999px;
      font-size: 12.5px;
      font-weight: 600;
      display: inline-flex;
      align-items: center;
      gap: 6px;
      transition: all 0.15s ease;
    }}
    .tab-btn:hover {{ background: var(--bg-hover); color: var(--ink); }}
    .tab-btn.active {{
      background: var(--gold);
      color: #121826;
      border-color: var(--gold);
    }}
    .tab-btn .cnt {{
      font-size: 11px;
      opacity: 0.78;
      font-weight: 700;
    }}

    .controls {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 10px;
      padding: 0 0 12px;
    }}
    .search-box {{
      flex: 1 1 260px;
      position: relative;
    }}
    .search-box input {{
      width: 100%;
      padding: 8px 34px 8px 13px;
      border-radius: 10px;
      border: 1px solid var(--border);
      background: var(--bg-card);
      outline: none;
    }}
    .search-box input:focus {{
      border-color: var(--gold);
      box-shadow: 0 0 0 3px var(--gold-dim);
    }}
    .search-clear {{
      position: absolute;
      right: 8px; top: 50%;
      transform: translateY(-50%);
      border: none;
      background: transparent;
      color: var(--muted);
      font-size: 15px;
      padding: 2px 6px;
      display: none;
    }}
    .ctrl-group {{
      display: inline-flex;
      align-items: center;
      gap: 4px;
      background: var(--bg-card);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 3px;
    }}
    .ctrl-group label {{
      font-size: 11px;
      color: var(--muted);
      padding: 0 6px;
    }}
    .seg-btn {{
      border: none;
      background: transparent;
      color: var(--muted);
      padding: 5px 9px;
      border-radius: 7px;
      font-size: 12px;
      font-weight: 600;
    }}
    .seg-btn:hover {{ color: var(--ink); }}
    .seg-btn.active {{
      background: var(--gold-dim);
      color: var(--gold);
    }}
    .select-filter {{
      padding: 7px 10px;
      border-radius: 10px;
      border: 1px solid var(--border);
      background: var(--bg-card);
      font-size: 12.5px;
    }}
    .theme-btn {{
      padding: 7px 12px;
      border-radius: 10px;
      border: 1px solid var(--border);
      background: var(--bg-card);
      font-size: 12.5px;
      font-weight: 600;
    }}
    .theme-btn:hover {{ background: var(--bg-hover); }}

    /* Interactive Viewers Hub */
    .hub-panel {{
      margin: 22px 0 8px;
      background: var(--bg-elev);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 16px 18px;
    }}
    .hub-head {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      cursor: pointer;
      user-select: none;
    }}
    .hub-head h2 {{
      margin: 0;
      font-size: 15px;
      display: flex;
      align-items: center;
      gap: 8px;
    }}
    .hub-head h2 .dot {{
      width: 8px; height: 8px;
      border-radius: 50%;
      background: var(--gold);
      display: inline-block;
    }}
    .hub-grid {{
      margin-top: 14px;
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
      gap: 10px;
    }}
    .hub-card {{
      display: flex;
      flex-direction: column;
      gap: 4px;
      padding: 12px 14px;
      border-radius: 11px;
      border: 1px solid var(--border);
      background: var(--bg-card);
      transition: transform 0.14s ease, border-color 0.14s ease;
    }}
    .hub-card:hover {{
      transform: translateY(-2px);
      border-color: var(--gold);
    }}
    .hub-card-top {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 8px;
    }}
    .hub-card strong {{ font-size: 13px; }}
    .hub-badge {{
      font-size: 10.5px;
      padding: 2px 7px;
      border-radius: 999px;
      background: var(--gold-dim);
      color: var(--gold);
      font-weight: 700;
      white-space: nowrap;
    }}
    .hub-card p {{
      margin: 0;
      font-size: 12px;
      color: var(--muted);
    }}
    .hub-panel.collapsed .hub-grid {{ display: none; }}

    /* Gallery Sections */
    .result-bar {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      margin: 18px 0 8px;
      color: var(--muted);
      font-size: 12.5px;
    }}
    .section-block {{
      margin: 26px 0 40px;
    }}
    .section-header {{
      display: flex;
      flex-wrap: wrap;
      align-items: baseline;
      justify-content: space-between;
      gap: 10px;
      padding-bottom: 10px;
      margin-bottom: 16px;
      border-bottom: 1px solid var(--border);
    }}
    .section-header h2 {{
      margin: 0;
      font-size: 20px;
      letter-spacing: -0.02em;
    }}
    .section-header h2 .en {{
      font-family: var(--font-serif);
      font-style: italic;
      color: var(--gold);
      font-size: 14px;
      margin-left: 10px;
      font-weight: 400;
    }}
    .section-header p {{
      margin: 0;
      color: var(--muted);
      font-size: 12.5px;
    }}

    .subgroup-title {{
      margin: 22px 0 12px;
      font-size: 13.5px;
      font-weight: 700;
      color: var(--gold);
      display: flex;
      align-items: center;
      gap: 10px;
    }}
    .subgroup-title::after {{
      content: "";
      flex: 1;
      height: 1px;
      background: var(--border);
    }}

    .grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(var(--card-min, 275px), 1fr));
      gap: 16px;
    }}
    body[data-size="sm"] .grid {{ --card-min: 210px; }}
    body[data-size="md"] .grid {{ --card-min: 280px; }}
    body[data-size="lg"] .grid {{ --card-min: 390px; }}

    .card {{
      background: var(--bg-card);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      overflow: hidden;
      display: flex;
      flex-direction: column;
      box-shadow: var(--shadow);
      transition: transform 0.16s ease, border-color 0.16s ease;
    }}
    .card:hover {{
      transform: translateY(-3px);
      border-color: rgba(214, 188, 132, 0.55);
    }}
    .card-stage {{
      position: relative;
      aspect-ratio: 4 / 3;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 12px;
      overflow: hidden;
      cursor: zoom-in;
      background: var(--stage-checker);
    }}
    .card.tall .card-stage {{ aspect-ratio: 2 / 3; padding: 0; }}
    .card.wide {{ grid-column: span 2; }}
    .card.wide .card-stage {{ aspect-ratio: 16 / 9; }}
    @media (max-width: 720px) {{ .card.wide {{ grid-column: span 1; }} }}
    body[data-stage="checker"] .card-stage {{ background: var(--stage-checker); }}
    body[data-stage="dark"] .card-stage {{ background: var(--stage-dark); }}
    body[data-stage="light"] .card-stage {{ background: var(--stage-light); }}
    body[data-stage="boss"] .card-stage {{ background: var(--stage-boss); }}

    .card-stage img {{
      max-width: 100%;
      max-height: 100%;
      width: auto;
      height: auto;
      object-fit: contain;
      display: block;
      transition: transform 0.2s ease;
    }}
    .card.tall .card-stage img {{
      width: 100%;
      height: 100%;
      object-fit: cover;
      object-position: top center;
    }}
    .card:hover .card-stage img {{ transform: scale(1.03); }}
    .card-stage img.pixel {{
      image-rendering: pixelated;
      image-rendering: crisp-edges;
      min-width: 52%;
      min-height: 52%;
    }}
    .card-badge {{
      position: absolute;
      top: 9px; left: 9px;
      font-size: 10.5px;
      font-weight: 700;
      padding: 3px 8px;
      border-radius: 999px;
      background: rgba(12, 18, 32, 0.78);
      color: #f2dfb3;
      border: 1px solid rgba(214, 188, 132, 0.36);
      backdrop-filter: blur(4px);
    }}
    .card-zoom-hint {{
      position: absolute;
      right: 9px; bottom: 9px;
      font-size: 11px;
      padding: 3px 8px;
      border-radius: 8px;
      background: rgba(12, 18, 32, 0.72);
      color: #eef2f9;
      opacity: 0;
      transition: opacity 0.15s ease;
    }}
    .card:hover .card-zoom-hint {{ opacity: 1; }}
    .img-fallback {{
      font-size: 12px;
      color: #ff9e9e;
      text-align: center;
      padding: 16px;
    }}

    .card-body {{
      padding: 13px 15px 14px;
      display: flex;
      flex-direction: column;
      gap: 5px;
      flex: 1;
    }}
    .card-title {{
      margin: 0;
      font-size: 14.5px;
      font-weight: 700;
      line-height: 1.35;
    }}
    .card-sub {{
      font-size: 11.5px;
      color: var(--gold);
      font-weight: 600;
    }}
    .card-desc {{
      margin: 2px 0 0;
      font-size: 12.2px;
      color: var(--muted);
      display: -webkit-box;
      -webkit-line-clamp: 3;
      -webkit-box-orient: vertical;
      overflow: hidden;
    }}
    .card-foot {{
      margin-top: auto;
      padding-top: 9px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      border-top: 1px solid var(--border);
      font-size: 11px;
      color: var(--muted);
    }}
    .branch-chip {{
      max-width: 64%;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
      padding: 2px 7px;
      border-radius: 6px;
      background: rgba(127, 148, 184, 0.12);
    }}
    .card-actions {{
      display: inline-flex;
      gap: 6px;
      align-items: center;
    }}
    .mini-link {{
      color: var(--accent);
      font-weight: 600;
    }}
    .mini-link:hover {{ text-decoration: underline; }}

    /* Empty state */
    .empty {{
      text-align: center;
      padding: 64px 20px;
      color: var(--muted);
      border: 1px dashed var(--border);
      border-radius: var(--radius);
      margin: 24px 0;
    }}

    /* Lightbox Modal */
    .lightbox {{
      position: fixed;
      inset: 0;
      z-index: 100;
      background: rgba(7, 11, 20, 0.92);
      backdrop-filter: blur(8px);
      display: none;
      flex-direction: column;
      color: #eef2f9;
    }}
    .lightbox.open {{ display: flex; }}
    .lb-top {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 14px;
      padding: 12px 20px;
      border-bottom: 1px solid rgba(255, 255, 255, 0.12);
      background: rgba(14, 21, 36, 0.92);
      flex-wrap: wrap;
    }}
    .lb-title-group h3 {{ margin: 0; font-size: 16px; }}
    .lb-title-group p {{ margin: 2px 0 0; font-size: 12px; color: #b7c4da; }}
    .lb-tools {{
      display: flex;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;
    }}
    .lb-btn {{
      border: 1px solid rgba(255, 255, 255, 0.18);
      background: rgba(255, 255, 255, 0.08);
      color: #eef2f9;
      padding: 6px 11px;
      border-radius: 8px;
      font-size: 12px;
      font-weight: 600;
    }}
    .lb-btn:hover {{ background: rgba(255, 255, 255, 0.16); }}
    .lb-btn.active {{ background: #d6bc84; color: #121826; border-color: #d6bc84; }}

    .lb-main {{
      flex: 1;
      position: relative;
      overflow: auto;
      display: flex;
      align-items: center;
      justify-content: center;
      padding: 24px 64px;
    }}
    .lb-main[data-stage="checker"] {{ background: repeating-conic-gradient(#1f2b42 0% 25%, #162033 0% 50%) 50% / 22px 22px; }}
    .lb-main[data-stage="dark"] {{ background: radial-gradient(circle at 50% 42%, #243354 0%, #0d1322 80%); }}
    .lb-main[data-stage="light"] {{ background: linear-gradient(180deg, #f7f4ec 0%, #e9e2d2 100%); }}
    .lb-main[data-stage="boss"] {{ background: radial-gradient(circle at 50% 60%, rgba(210, 46, 62, 0.45) 0%, rgba(118, 22, 34, 0.55) 42%, #17121f 85%); }}

    .lb-img {{
      max-width: 92vw;
      max-height: 76vh;
      object-fit: contain;
      border-radius: 6px;
      box-shadow: 0 18px 50px rgba(0, 0, 0, 0.45);
      transition: transform 0.12s ease;
    }}
    .lb-img.zoomed {{
      max-width: none;
      max-height: none;
    }}
    .lb-img.pixel {{
      image-rendering: pixelated;
      image-rendering: crisp-edges;
    }}
    .lb-nav {{
      position: fixed;
      top: 50%;
      transform: translateY(-50%);
      width: 44px; height: 56px;
      border-radius: 12px;
      border: 1px solid rgba(255, 255, 255, 0.22);
      background: rgba(12, 18, 32, 0.72);
      color: #fff;
      font-size: 22px;
      z-index: 105;
    }}
    .lb-nav:hover {{ background: rgba(214, 188, 132, 0.35); }}
    .lb-prev {{ left: 14px; }}
    .lb-next {{ right: 14px; }}

    .lb-bottom {{
      padding: 11px 20px;
      border-top: 1px solid rgba(255, 255, 255, 0.12);
      background: rgba(14, 21, 36, 0.94);
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      font-size: 12.5px;
    }}
    .lb-desc {{ color: #d4deef; max-width: 820px; }}
    .lb-meta {{ color: #9eb0cf; font-size: 11.5px; }}

    footer {{
      margin-top: 48px;
      padding: 24px 0 42px;
      border-top: 1px solid var(--border);
      color: var(--muted);
      font-size: 12px;
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      gap: 12px;
    }}

    /* Mobile responsive adjustments */
    @media (max-width: 720px) {{
      .wrap {{ padding: 0 12px; }}
      .hero-inner {{ padding: 18px 0 16px; gap: 12px; }}
      .hero-desc {{ font-size: 12px; }}
      .stat-pill {{ padding: 7px 11px; min-width: 84px; flex: 1 1 0; }}
      .stat-pill strong {{ font-size: 18px; }}
      .toolbar-wrap {{ position: static; }}
      .tabs {{ padding: 10px 0 8px; gap: 6px; }}
      .tab-btn {{ padding: 6px 10px; font-size: 12px; }}
      .controls {{ gap: 7px; padding-bottom: 10px; }}
      .search-box {{ flex: 1 1 100%; }}
      .select-filter, .theme-btn {{ flex: 1 1 auto; font-size: 12px; padding: 6px 8px; }}
      .ctrl-group {{ flex: 1 1 auto; justify-content: center; }}
      .grid {{ grid-template-columns: repeat(2, minmax(0, 1fr)) !important; gap: 10px; }}
      body[data-size="lg"] .grid {{ grid-template-columns: 1fr !important; }}
      .card-body {{ padding: 9px 10px 11px; }}
      .card-title {{ font-size: 13px; }}
      .card-desc {{ -webkit-line-clamp: 2; font-size: 11.5px; }}
      .card-foot {{ font-size: 10.5px; }}
      .lb-top {{ padding: 8px 12px; gap: 8px; }}
      .lb-title-group h3 {{ font-size: 14px; }}
      .lb-btn {{ padding: 5px 8px; font-size: 11px; }}
      .lb-main {{ padding: 12px 10px; }}
      .lb-img {{ max-width: 96vw; max-height: 70vh; }}
      .lb-nav {{ width: 34px; height: 44px; font-size: 18px; }}
      .lb-prev {{ left: 6px; }}
      .lb-next {{ right: 6px; }}
      .lb-bottom {{ padding: 8px 12px; font-size: 11.5px; }}
    }}
  </style>
</head>
<body data-stage="checker" data-size="md">
  <header class="hero">
    <div class="wrap hero-inner">
      <div>
        <div class="eyebrow">{eyebrow}</div>
        <h1>{hero_h1_html}</h1>
        <p class="hero-desc">{hero_desc}</p>
      </div>
      <div class="hero-stats">
        <div class="stat-pill"><strong>{total_items}</strong><span>수록 컨셉</span></div>
        <div class="stat-pill"><strong>{total_sections}</strong><span>카테고리</span></div>
        {companion_pill}
      </div>
    </div>
  </header>

  <div class="toolbar-wrap">
    <div class="wrap">
      <nav class="tabs" id="sectionTabs" aria-label="카테고리 필터"></nav>
      <div class="controls">
        <div class="search-box">
          <input id="searchInput" type="search" placeholder="{search_placeholder}">
          <button class="search-clear" id="searchClear" title="검색어 지우기">×</button>
        </div>

        <select id="typeFilter" class="select-filter" aria-label="유형 필터">
          <option value="all">전체 유형</option>
          <option value="illust">원화 · 일러스트 / 2D</option>
          <option value="pixel">픽셀 · 도트만</option>
          <option value="gif">애니메이션 GIF만</option>
        </select>

        <select id="branchFilter" class="select-filter" aria-label="브랜치 필터">
          <option value="all">전체 출처 브랜치</option>
        </select>

        <div class="ctrl-group" role="group" aria-label="배경 전환">
          <label>배경</label>
          <button class="seg-btn active" data-stage-btn="checker">체커</button>
          <button class="seg-btn" data-stage-btn="dark">성소</button>
          <button class="seg-btn" data-stage-btn="light">밝게</button>
          <button class="seg-btn" data-stage-btn="boss">장판</button>
        </div>

        <div class="ctrl-group" role="group" aria-label="카드 크기">
          <label>크기</label>
          <button class="seg-btn" data-size-btn="sm">소</button>
          <button class="seg-btn active" data-size-btn="md">중</button>
          <button class="seg-btn" data-size-btn="lg">대</button>
        </div>

        <button class="theme-btn" id="themeToggle">라이트 모드</button>
      </div>
    </div>
  </div>

  <main class="wrap">
    <section class="hub-panel collapsed" id="hubPanel">
      <div class="hub-head" id="hubToggle">
        <h2><span class="dot"></span>{hub_title}</h2>
        <span id="hubArrow" style="font-size:12px;color:var(--muted);">펼치기 ▼</span>
      </div>
      <div class="hub-grid" id="hubGrid"></div>
    </section>

    <div class="result-bar">
      <span id="resultCount">불러오는 중...</span>
      <span>카드 클릭 → 크게 보기 (←/→ 탐색 · 1×/2×/4× 확대 · ESC 닫기)</span>
    </div>

    <div id="galleryRoot"></div>

    <footer>
      <div>ASTELLA Character Concept Art Unified Archive · Generated {generated_at}</div>
      <div>재생성 도구: <code>Character-Production/ConceptArt-Archive/build_archive.py</code></div>
    </footer>
  </main>

  <div class="lightbox" id="lightbox" role="dialog" aria-modal="true" aria-label="이미지 크게 보기">
    <div class="lb-top">
      <div class="lb-title-group">
        <h3 id="lbTitle">제목</h3>
        <p id="lbSub">부제</p>
      </div>
      <div class="lb-tools">
        <button class="lb-btn" data-lb-zoom="fit">화면 맞춤</button>
        <button class="lb-btn" data-lb-zoom="1">1×</button>
        <button class="lb-btn" data-lb-zoom="2">2×</button>
        <button class="lb-btn" data-lb-zoom="4">4×</button>
        <button class="lb-btn" id="lbPixelToggle">픽셀 또렷하게</button>
        <button class="lb-btn" data-lb-stage="checker">체커</button>
        <button class="lb-btn" data-lb-stage="dark">성소</button>
        <button class="lb-btn" data-lb-stage="light">밝게</button>
        <button class="lb-btn" data-lb-stage="boss">장판</button>
        <a class="lb-btn" id="lbOpenRaw" href="#" target="_blank" rel="noopener">원본 열기 ↗</a>
        <a class="lb-btn" id="lbOpenViewer" href="#" target="_blank" rel="noopener" style="display:none;">상세 뷰어 ↗</a>
        <button class="lb-btn" id="lbClose">닫기 (ESC)</button>
      </div>
    </div>
    <button class="lb-nav lb-prev" id="lbPrev" aria-label="이전">‹</button>
    <button class="lb-nav lb-next" id="lbNext" aria-label="다음">›</button>
    <div class="lb-main" id="lbMain" data-stage="checker">
      <img class="lb-img" id="lbImg" alt="">
    </div>
    <div class="lb-bottom">
      <div class="lb-desc" id="lbDesc"></div>
      <div class="lb-meta" id="lbMeta"></div>
    </div>
  </div>

  <script>
    const CATALOG = {data_json};

    const state = {{
      section: "all",
      query: "",
      type: "all",
      branch: "all",
      stage: "checker",
      size: "md",
      filtered: [],
      lbIndex: -1,
      lbZoom: "fit",
      lbPixel: false,
      lbStage: "checker",
    }};

    const $ = (s) => document.querySelector(s);
    const $$ = (s) => Array.from(document.querySelectorAll(s));

    function esc(str) {{
      return String(str || "")
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;");
    }}

    function fmtBytes(b) {{
      if (b >= 1048576) return (b / 1048576).toFixed(2) + " MB";
      return Math.max(1, Math.round(b / 1024)) + " KB";
    }}

    function initControls() {{
      // Interactive viewers hub
      $("#hubGrid").innerHTML = CATALOG.interactiveViewers.map(v => `
        <a class="hub-card" href="${{esc(v.href)}}" target="_blank" rel="noopener">
          <div class="hub-card-top">
            <strong>${{esc(v.title)}}</strong>
            <span class="hub-badge">${{esc(v.badge)}}</span>
          </div>
          <p>${{esc(v.desc)}}</p>
        </a>
      `).join("");

      $("#hubToggle").addEventListener("click", () => {{
        const p = $("#hubPanel");
        p.classList.toggle("collapsed");
        $("#hubArrow").textContent = p.classList.contains("collapsed") ? "펼치기 ▼" : "접기 ▲";
      }});

      // Branch dropdown
      const branches = Array.from(new Set(CATALOG.items.map(i => i.branch)));
      const bf = $("#branchFilter");
      branches.forEach(b => {{
        const opt = document.createElement("option");
        opt.value = b;
        opt.textContent = b;
        bf.appendChild(opt);
      }});

      // Section tabs
      const tabsEl = $("#sectionTabs");
      const allCounts = CATALOG.items.length;
      const tabData = [{{ id: "all", title: "전체 보기", count: allCounts }}].concat(
        CATALOG.sections.map(s => ({{
          id: s.id,
          title: s.title,
          count: CATALOG.items.filter(i => i.section === s.id).length,
        }}))
      );
      tabsEl.innerHTML = tabData.map(t => `
        <button class="tab-btn ${{t.id === state.section ? "active" : ""}}" data-sec="${{esc(t.id)}}">
          <span>${{esc(t.title)}}</span>
          <span class="cnt">${{t.count}}</span>
        </button>
      `).join("");
      tabsEl.addEventListener("click", (e) => {{
        const btn = e.target.closest(".tab-btn");
        if (!btn) return;
        state.section = btn.dataset.sec;
        $$(".tab-btn").forEach(b => b.classList.toggle("active", b.dataset.sec === state.section));
        renderGallery();
      }});

      // Search
      const si = $("#searchInput");
      const sc = $("#searchClear");
      si.addEventListener("input", () => {{
        state.query = si.value.trim().toLowerCase();
        sc.style.display = state.query ? "block" : "none";
        renderGallery();
      }});
      sc.addEventListener("click", () => {{
        si.value = "";
        state.query = "";
        sc.style.display = "none";
        renderGallery();
      }});

      // Type & Branch filters
      $("#typeFilter").addEventListener("change", (e) => {{
        state.type = e.target.value;
        renderGallery();
      }});
      bf.addEventListener("change", (e) => {{
        state.branch = e.target.value;
        renderGallery();
      }});

      // Stage buttons
      $$("[data-stage-btn]").forEach(btn => {{
        btn.addEventListener("click", () => {{
          state.stage = btn.dataset.stageBtn;
          document.body.dataset.stage = state.stage;
          $$("[data-stage-btn]").forEach(b => b.classList.toggle("active", b === btn));
        }});
      }});

      // Card size buttons
      $$("[data-size-btn]").forEach(btn => {{
        btn.addEventListener("click", () => {{
          state.size = btn.dataset.sizeBtn;
          document.body.dataset.size = state.size;
          $$("[data-size-btn]").forEach(b => b.classList.toggle("active", b === btn));
        }});
      }});

      // Theme toggle
      $("#themeToggle").addEventListener("click", () => {{
        const html = document.documentElement;
        const next = html.dataset.theme === "dark" ? "light" : "dark";
        html.dataset.theme = next;
        $("#themeToggle").textContent = next === "dark" ? "라이트 모드" : "다크 모드";
      }});
    }}

    function filterItems() {{
      return CATALOG.items.filter(item => {{
        if (state.section !== "all" && item.section !== state.section) return false;
        if (state.branch !== "all" && item.branch !== state.branch) return false;
        if (state.type === "pixel" && !item.isPixel) return false;
        if (state.type === "gif" && !item.isGif) return false;
        if (state.type === "illust" && item.isPixel) return false;
        if (state.query) {{
          const hay = [item.title, item.subtitle, item.desc, item.branch, item.subgroup, ...(item.tags || [])]
            .join(" ")
            .toLowerCase();
          if (!hay.includes(state.query)) return false;
        }}
        return true;
      }});
    }}

    function renderGallery() {{
      const list = filterItems();
      state.filtered = list;
      $("#resultCount").textContent = `표시 중: ${{list.length}}점 / 전체 ${{CATALOG.items.length}}점`;

      const root = $("#galleryRoot");
      if (!list.length) {{
        root.innerHTML = `<div class="empty">조건에 맞는 컨셉아트가 없습니다. 검색어나 필터를 초기화해 보세요.</div>`;
        return;
      }}

      const idxMap = new Map();
      list.forEach((it, idx) => idxMap.set(it.id, idx));

      const sectionsToShow = CATALOG.sections.filter(s => list.some(i => i.section === s.id));
      let html = "";
      for (const sec of sectionsToShow) {{
        const secItems = list.filter(i => i.section === sec.id);
        const subgroups = [];
        for (const it of secItems) {{
          if (!subgroups.includes(it.subgroup)) subgroups.push(it.subgroup);
        }}
        html += `<section class="section-block" id="sec-${{esc(sec.id)}}">
          <div class="section-header">
            <h2>${{esc(sec.title)}} <span class="en">${{esc(sec.en)}}</span></h2>
            <p>${{esc(sec.desc)}} (${{secItems.length}}점)</p>
          </div>`;

        for (const sg of subgroups) {{
          const sgItems = secItems.filter(i => i.subgroup === sg);
          if (subgroups.length > 1 || state.section !== "all") {{
            html += `<div class="subgroup-title">${{esc(sg)}} <span>(${{sgItems.length}})</span></div>`;
          }}
          html += `<div class="grid">`;
          for (const it of sgItems) {{
            const gIdx = idxMap.get(it.id);
            const isTall = it.section === "official-12" && it.id !== "off-00-overview" && it.height > it.width;
            const isWide = it.id === "off-00-overview";
            html += `
              <article class="card ${{isTall ? "tall" : ""}} ${{isWide ? "wide" : ""}}" data-idx="${{gIdx}}">
                <div class="card-stage" data-open="${{gIdx}}">
                  <img
                    src="${{it.embed || esc(it.thumb)}}"
                    data-fallback="${{esc(it.src)}}"
                    alt="${{esc(it.title)}}"
                    class="${{it.isPixel ? "pixel" : ""}}"
                    loading="lazy"
                    decoding="async"
                    onerror="if(this.dataset.fallback && this.src !== this.dataset.fallback){{this.src=this.dataset.fallback;this.dataset.fallback='';}}else{{this.outerHTML='<div class=img-fallback>이미지를 불러올 수 없습니다<br>'+this.alt+'</div>';}}"
                  >
                  ${{it.badge ? `<span class="card-badge">${{esc(it.badge)}}</span>` : ""}}
                  <span class="card-zoom-hint">크게 보기 ⤢</span>
                </div>
                <div class="card-body">
                  <h3 class="card-title">${{esc(it.title)}}</h3>
                  <div class="card-sub">${{esc(it.subtitle)}}</div>
                  <p class="card-desc">${{esc(it.desc)}}</p>
                  <div class="card-foot">
                    <span class="branch-chip" title="${{esc(it.branch)}}">${{esc(it.branch)}}</span>
                    <span class="card-actions">
                      <span>${{it.width}}×${{it.height}}</span>
                      ${{it.viewerHref ? `<a class="mini-link" href="${{esc(it.viewerHref)}}" target="_blank" rel="noopener">뷰어↗</a>` : ""}}
                    </span>
                  </div>
                </div>
              </article>`;
          }}
          html += `</div>`;
        }}
        html += `</section>`;
      }}
      root.innerHTML = html;
    }}

    // Lightbox logic
    function openLightbox(idx) {{
      if (idx < 0 || idx >= state.filtered.length) return;
      state.lbIndex = idx;
      const it = state.filtered[idx];
      state.lbPixel = !!it.isPixel;
      state.lbStage = state.stage;
      state.lbZoom = it.isPixel && Math.max(it.width, it.height) <= 220 ? "4" : "fit";

      $("#lbTitle").textContent = it.title;
      $("#lbSub").textContent = `${{it.subtitle}} · ${{it.subgroup}}`;
      $("#lbDesc").textContent = it.desc;
      $("#lbMeta").textContent = `출처: ${{it.branch}} | ${{it.width}}×${{it.height}}px | ${{fmtBytes(it.bytes)}} | ${{it.sourcePath}} (${{idx + 1}}/${{state.filtered.length}})`;
      $("#lbOpenRaw").href = it.src;
      const ov = $("#lbOpenViewer");
      if (it.viewerHref) {{
        ov.href = it.viewerHref;
        ov.style.display = "inline-block";
      }} else {{
        ov.style.display = "none";
      }}

      const img = $("#lbImg");
      img.src = it.embed || it.src;
      img.alt = it.title;
      applyLightboxView(it);

      $("#lightbox").classList.add("open");
      document.body.style.overflow = "hidden";
    }}

    function applyLightboxView(it) {{
      const img = $("#lbImg");
      const main = $("#lbMain");
      main.dataset.stage = state.lbStage;
      img.classList.toggle("pixel", state.lbPixel);
      $("#lbPixelToggle").classList.toggle("active", state.lbPixel);

      $$("[data-lb-stage]").forEach(b => b.classList.toggle("active", b.dataset.lbStage === state.lbStage));
      $$("[data-lb-zoom]").forEach(b => b.classList.toggle("active", b.dataset.lbZoom === state.lbZoom));

      if (state.lbZoom === "fit") {{
        img.classList.remove("zoomed");
        img.style.width = "";
        img.style.height = "";
      }} else {{
        const scale = Number(state.lbZoom);
        img.classList.add("zoomed");
        const baseW = it.isPixel ? it.width : (img.naturalWidth || it.width);
        const baseH = it.isPixel ? it.height : (img.naturalHeight || it.height);
        img.style.width = Math.round(baseW * scale) + "px";
        img.style.height = Math.round(baseH * scale) + "px";
      }}
    }}

    function closeLightbox() {{
      $("#lightbox").classList.remove("open");
      document.body.style.overflow = "";
      state.lbIndex = -1;
    }}

    function initLightbox() {{
      $("#galleryRoot").addEventListener("click", (e) => {{
        const st = e.target.closest("[data-open]");
        if (!st) return;
        openLightbox(Number(st.dataset.open));
      }});
      $("#lbClose").addEventListener("click", closeLightbox);
      $("#lbPrev").addEventListener("click", () => {{
        if (state.lbIndex < 0) return;
        openLightbox((state.lbIndex - 1 + state.filtered.length) % state.filtered.length);
      }});
      $("#lbNext").addEventListener("click", () => {{
        if (state.lbIndex < 0) return;
        openLightbox((state.lbIndex + 1) % state.filtered.length);
      }});
      $("#lbMain").addEventListener("click", (e) => {{
        if (e.target === $("#lbMain")) closeLightbox();
      }});
      $("#lbPixelToggle").addEventListener("click", () => {{
        if (state.lbIndex < 0) return;
        state.lbPixel = !state.lbPixel;
        applyLightboxView(state.filtered[state.lbIndex]);
      }});
      $$("[data-lb-zoom]").forEach(btn => {{
        btn.addEventListener("click", () => {{
          if (state.lbIndex < 0) return;
          state.lbZoom = btn.dataset.lbZoom;
          applyLightboxView(state.filtered[state.lbIndex]);
        }});
      }});
      $$("[data-lb-stage]").forEach(btn => {{
        btn.addEventListener("click", () => {{
          if (state.lbIndex < 0) return;
          state.lbStage = btn.dataset.lbStage;
          applyLightboxView(state.filtered[state.lbIndex]);
        }});
      }});
      document.addEventListener("keydown", (e) => {{
        if (state.lbIndex < 0) return;
        if (e.key === "Escape") closeLightbox();
        else if (e.key === "ArrowLeft") openLightbox((state.lbIndex - 1 + state.filtered.length) % state.filtered.length);
        else if (e.key === "ArrowRight") openLightbox((state.lbIndex + 1) % state.filtered.length);
      }});
    }}

    initControls();
    initLightbox();
    renderGallery();
  </script>
</body>
</html>
"""


def cleanup_moved_dirs() -> None:
    """Remove legacy non-main asset/thumb subfolders from main archive root now that they live in 기록상자/."""
    for base in (ASSETS_DIR, THUMBS_DIR):
        if not base.exists():
            continue
        for child in list(base.iterdir()):
            if child.is_dir() and child.name not in MAIN_SECTION_IDS:
                shutil.rmtree(child)


def main() -> int:
    print("[1/4] Extracting concept art & splitting main gallery vs 기록상자...")
    main_catalog, box_catalog = build_catalog()
    cleanup_moved_dirs()
    print(f"      -> Main: {len(main_catalog['items'])} items ({len(main_catalog['sections'])} sections)")
    print(f"      -> 기록상자: {len(box_catalog['items'])} items ({len(box_catalog['sections'])} sections)")

    print("[2/4] Rendering main HTML gallery (공식 12인 원화 + 세피리아 12인 도트)...")
    main_html = render_html(
        main_catalog,
        page_title="ASTELLA — 캐릭터 컨셉아트 갤러리 (공식 12인 · 세피리아 도트)",
        eyebrow="ASTELLA · CHARACTER CONCEPT ART GALLERY",
        hero_h1_html="아스텔라 <span>캐릭터 컨셉아트</span> 갤러리",
        hero_desc="플레이어블 공식 12인 원화 일러스트와 현재 메인 작업물인 세피리아(Sephiria) 12인 도트·무기·스킬만 깔끔하게 모아 보는 오프라인 아트북입니다. 이전 화풍·16비트·이리스 컨셉은 기록상자에 보관되어 있습니다.",
        search_placeholder="캐릭터명, 직업, 키워드 검색 (예: 수호기사, 음유시인, 무기, 스킬, 디오라마, GIF)",
        hub_title=f"세피리아 전문 인터랙티브 뷰어 바로가기 {len(main_catalog['interactiveViewers'])}종 (무기 장착 · 9키 스킬 샌드박스 · 5퀄리티)",
        rel_prefix="",
        companion_link_href="Character-Production/ConceptArt-Archive/기록상자/기록상자_갤러리.html",
        companion_link_label="기록상자 보관",
        companion_link_count=str(len(box_catalog["items"])),
    )
    HTML_PATH.write_text(main_html, encoding="utf-8")
    print(f"      -> Written: {HTML_PATH} ({HTML_PATH.stat().st_size / 1024:.1f} KB)")

    print("[3/4] Rendering 기록상자 HTML gallery (나머지 6개 카테고리 93점)...")
    box_html = render_html(
        box_catalog,
        page_title="ASTELLA — 캐릭터 컨셉아트 기록상자",
        eyebrow="ASTELLA · ARCHIVE BOX (HISTORICAL CONCEPTS)",
        hero_h1_html="아스텔라 캐릭터 컨셉 <span>기록상자</span>",
        hero_desc="화풍 방향성 비교(S01~S10·이지스 6종/4종), 플레이어블 5인 2D/SD, 영웅 5인 로스터, 16비트 12인 도트, 이리스 2D·8방향·픽셀 진화 기록을 보관한 아카이브입니다.",
        search_placeholder="기록상자 검색 (예: 이리스, 수채화, S03, 하이엔드SD, 16비트, 8방향, GIF)",
        hub_title=f"기록상자 관련 인터랙티브 뷰어 바로가기 {len(box_catalog['interactiveViewers'])}종 (16비트 · 이지스 6화풍)",
        rel_prefix="../../../",
        companion_link_href="../../../캐릭터_컨셉아트_통합갤러리.html",
        companion_link_label="메인 갤러리",
        companion_link_count=str(len(main_catalog["items"])),
    )
    BOX_HTML_PATH.write_text(box_html, encoding="utf-8")
    print(f"      -> Written: {BOX_HTML_PATH} ({BOX_HTML_PATH.stat().st_size / 1024:.1f} KB)")

    print("[4/4] Verifying all referenced asset and thumbnail paths exist...")
    missing = []
    for cat in (main_catalog, box_catalog):
        for it in cat["items"]:
            for key in ("src", "thumb", "viewerHref"):
                val = it.get(key)
                if val and not (REPO / val).exists():
                    missing.append((it["id"], key, val))
        for v in cat["interactiveViewers"]:
            if not (REPO / v["href"]).exists():
                missing.append(("viewer", v["title"], v["href"]))

    if missing:
        print("ERROR: Missing referenced files:", missing)
        return 1

    total_assets = sum(f.stat().st_size for f in ARCHIVE_DIR.rglob("*") if f.is_file())
    print(f"      -> OK! 0 missing paths. Archive folder size: {total_assets / 1024 / 1024:.2f} MB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
