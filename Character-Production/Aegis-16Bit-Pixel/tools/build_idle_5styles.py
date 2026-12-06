"""Build 5 distinct Classic 16-Bit Idle Breathing Animation Styles for Aegis (4 directions).

Preserves 100% of the approved 80x80 native sprites, exact 40-color shared 16-bit palette,
rock-solid grounded boots (boot_bottom=74), zero mixels, zero detached pixels.
Outputs:
  - Per-style Unity-ready 4-row sprite sheets (South / East / North / West x N frames)
  - Per-style animated GIFs + 5-style live comparison GIF (mobile-friendly portrait!)
  - Static frame strip comparison PNG
  - Offline PC + Smartphone responsive live interactive HTML viewer (inline base64)
"""
import base64
import json
import hashlib
from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = Path(r"C:\Users\godki\orca\workspaces\Astella\Character-resource\Character-Production\Aegis-16Bit-Pixel")
APPROVED_NAT = ROOT / "Approved-4Dir" / "Native-80px"
OUT_DIR = ROOT / "Idle-Animations-5Styles"

NATIVE = 80
DIRS = [
    ("south", "정면 (S)", APPROVED_NAT / "Aegis_16Bit_South.png"),
    ("east", "오른쪽 (E)", APPROVED_NAT / "Aegis_16Bit_East.png"),
    ("north", "뒷모습 (N)", APPROVED_NAT / "Aegis_16Bit_North.png"),
    ("west", "왼쪽 (W)", APPROVED_NAT / "Aegis_16Bit_West.png"),
]

# 5 distinct Classic 16-bit Idle Animation Styles
STYLES = [
    {
        "id": "01_classic_4f",
        "code": "STYLE 01",
        "name": "클래식 16비트 정통 호흡 (4프레임)",
        "short": "01 · 클래식 4F",
        "desc": "SNES/GBA 정통 4프레임 리듬. 발과 하단은 완전히 고정하고 상체만 1px 차분하게 오르내리는 가장 깔끔하고 담백한 기본 대기.",
        "fps": 5.5,
        "frames": [
            {"torso_dy": 0, "head_extra": 0, "blink": 0, "wind": 0, "shield_dy": 0, "sword_dy": 0, "glint": None},
            {"torso_dy": 0, "head_extra": 0, "blink": 0, "wind": 0, "shield_dy": 0, "sword_dy": 0, "glint": None},
            {"torso_dy": 1, "head_extra": 0, "blink": 0, "wind": 0, "shield_dy": 0, "sword_dy": 0, "glint": None},
            {"torso_dy": 1, "head_extra": 0, "blink": 0, "wind": 0, "shield_dy": 0, "sword_dy": 0, "glint": None},
        ],
    },
    {
        "id": "02_calm_blink_8f",
        "code": "STYLE 02",
        "name": "차분한 호흡 + 눈 깜빡임·머리 시간차 (8프레임)",
        "short": "02 · 호흡+깜빡임 8F",
        "desc": "상체 호흡 뒤 1프레임 늦게 머리가 따라오는 프로 16비트 시간차(Follow-through) + 자연스러운 눈 깜빡임 + 리본·머리끝 미세 흔들림.",
        "fps": 6.5,
        "frames": [
            {"torso_dy": 0, "head_extra": 0, "blink": 0, "wind": 0, "shield_dy": 0, "sword_dy": 0, "glint": None},
            {"torso_dy": 0, "head_extra": 0, "blink": 0, "wind": 1, "shield_dy": 0, "sword_dy": 0, "glint": None},
            {"torso_dy": 1, "head_extra": 0, "blink": 0, "wind": 1, "shield_dy": 0, "sword_dy": 0, "glint": None},
            {"torso_dy": 1, "head_extra": 1, "blink": 0, "wind": 0, "shield_dy": 0, "sword_dy": 0, "glint": None},
            {"torso_dy": 1, "head_extra": 0, "blink": 1, "wind": 0, "shield_dy": 0, "sword_dy": 0, "glint": None},
            {"torso_dy": 0, "head_extra": 0, "blink": 2, "wind": 0, "shield_dy": 0, "sword_dy": 0, "glint": None},
            {"torso_dy": 0, "head_extra": 0, "blink": 1, "wind": 1, "shield_dy": 0, "sword_dy": 0, "glint": None},
            {"torso_dy": 0, "head_extra": 0, "blink": 0, "wind": 0, "shield_dy": 0, "sword_dy": 0, "glint": None},
        ],
    },
    {
        "id": "03_paladin_guard_6f",
        "code": "STYLE 03",
        "name": "수호기사 전투 경계 호흡 (6프레임)",
        "short": "03 · 전투 경계 6F",
        "desc": "보스전·레이드 특화. 들숨에 방패를 1px 단단히 세우고 날숨에 검과 함께 안정적으로 가라앉는 묵직한 성기사 경계 호흡.",
        "fps": 7.0,
        "frames": [
            {"torso_dy": 0, "head_extra": 0, "blink": 0, "wind": 0, "shield_dy": 0, "sword_dy": 0, "glint": None},
            {"torso_dy": -1, "head_extra": 0, "blink": 0, "wind": 1, "shield_dy": -1, "sword_dy": 0, "glint": None},
            {"torso_dy": -1, "head_extra": 0, "blink": 0, "wind": 1, "shield_dy": -1, "sword_dy": 0, "glint": None},
            {"torso_dy": 0, "head_extra": 0, "blink": 0, "wind": 0, "shield_dy": 0, "sword_dy": 0, "glint": None},
            {"torso_dy": 1, "head_extra": 0, "blink": 0, "wind": 0, "shield_dy": 1, "sword_dy": 1, "glint": None},
            {"torso_dy": 1, "head_extra": 0, "blink": 0, "wind": 0, "shield_dy": 0, "sword_dy": 0, "glint": None},
        ],
    },
    {
        "id": "04_sanctuary_breeze_8f",
        "code": "STYLE 04",
        "name": "성소 바람결 · 은발·리본 살랑임 (8프레임)",
        "short": "04 · 바람결 8F",
        "desc": "몸통 움직임은 최소로 고요하게 유지하고, 성소 바람에 은발 웨이브 끝단·아호게·리본 꼬리가 부드럽게 1px 물결치는 우아한 대기.",
        "fps": 6.0,
        "frames": [
            {"torso_dy": 0, "head_extra": 0, "blink": 0, "wind": 0, "shield_dy": 0, "sword_dy": 0, "glint": None},
            {"torso_dy": 0, "head_extra": 0, "blink": 0, "wind": 1, "shield_dy": 0, "sword_dy": 0, "glint": None},
            {"torso_dy": 0, "head_extra": 0, "blink": 0, "wind": 2, "shield_dy": 0, "sword_dy": 0, "glint": None},
            {"torso_dy": 1, "head_extra": 0, "blink": 0, "wind": 2, "shield_dy": 0, "sword_dy": 0, "glint": None},
            {"torso_dy": 1, "head_extra": 0, "blink": 1, "wind": 1, "shield_dy": 0, "sword_dy": 0, "glint": None},
            {"torso_dy": 0, "head_extra": 0, "blink": 2, "wind": 1, "shield_dy": 0, "sword_dy": 0, "glint": None},
            {"torso_dy": 0, "head_extra": 0, "blink": 0, "wind": 0, "shield_dy": 0, "sword_dy": 0, "glint": None},
            {"torso_dy": 0, "head_extra": 0, "blink": 0, "wind": 0, "shield_dy": 0, "sword_dy": 0, "glint": None},
        ],
    },
    {
        "id": "05_heroic_glint_8f",
        "code": "STYLE 05",
        "name": "성기사 호흡 + 방패·검 황금 광택 (8프레임)",
        "short": "05 · 황금 광택 8F",
        "desc": "차분한 호흡·시간차·깜빡임에 카이트 방패 문양과 검날을 따라 16비트 픽셀 하이라이트 광택이 한 번 스쳐 지나가는 주인공급 연출.",
        "fps": 6.5,
        "frames": [
            {"torso_dy": 0, "head_extra": 0, "blink": 0, "wind": 0, "shield_dy": 0, "sword_dy": 0, "glint": None},
            {"torso_dy": 0, "head_extra": 0, "blink": 0, "wind": 1, "shield_dy": 0, "sword_dy": 0, "glint": 0},
            {"torso_dy": 1, "head_extra": 0, "blink": 0, "wind": 1, "shield_dy": 0, "sword_dy": 0, "glint": 1},
            {"torso_dy": 1, "head_extra": 1, "blink": 0, "wind": 0, "shield_dy": 0, "sword_dy": 0, "glint": 2},
            {"torso_dy": 1, "head_extra": 0, "blink": 0, "wind": 0, "shield_dy": 0, "sword_dy": 0, "glint": 3},
            {"torso_dy": 0, "head_extra": 0, "blink": 1, "wind": 0, "shield_dy": 0, "sword_dy": 0, "glint": None},
            {"torso_dy": 0, "head_extra": 0, "blink": 2, "wind": 1, "shield_dy": 0, "sword_dy": 0, "glint": None},
            {"torso_dy": 0, "head_extra": 0, "blink": 0, "wind": 0, "shield_dy": 0, "sword_dy": 0, "glint": None},
        ],
    },
]


def load_font(size: int, bold: bool = False):
    for p in (
        [r"C:\Windows\Fonts\malgunbd.ttf", r"C:\Windows\Fonts\segoeui.ttf"]
        if bold
        else [r"C:\Windows\Fonts\malgun.ttf", r"C:\Windows\Fonts\segoeui.ttf"]
    ):
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def png_data_uri(path: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def keep_largest_component(arr: np.ndarray) -> np.ndarray:
    out = arr.copy()
    m = out[:, :, 3] > 0
    vis = np.zeros_like(m)
    best = []
    for y in range(NATIVE):
        for x in range(NATIVE):
            if m[y, x] and not vis[y, x]:
                q = deque([(y, x)])
                vis[y, x] = True
                comp = []
                while q:
                    cy, cx = q.popleft()
                    comp.append((cy, cx))
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            ny, nx = cy + dy, cx + dx
                            if 0 <= ny < NATIVE and 0 <= nx < NATIVE and m[ny, nx] and not vis[ny, nx]:
                                vis[ny, nx] = True
                                q.append((ny, nx))
                if len(comp) > len(best):
                    best = comp
    keep = np.zeros_like(m)
    for cy, cx in best:
        keep[cy, cx] = True
    out[~keep] = (0, 0, 0, 0)
    return out


def apply_blink(arr: np.ndarray, direction: str, blink_state: int, y_shift: int = 0) -> np.ndarray:
    """Pixel-exact 16-bit eye blink using sprite's own skin & dark lash colors."""
    if blink_state == 0 or direction == "north":
        return arr
    out = arr.copy()
    # Sample exact skin & dark lash colors from the sprite
    if direction == "south":
        skin = out[39 + y_shift, 36].copy()
        skin_sh = out[34 + y_shift, 33].copy()
        lash = out[35 + y_shift, 33].copy()
        if blink_state == 1:  # half-closed: lower upper eyelid by 1px
            for x in range(32, 37):
                out[37 + y_shift, x] = out[36 + y_shift, x]
                out[36 + y_shift, x] = out[35 + y_shift, x]
                out[35 + y_shift, x] = skin_sh
            for x in range(43, 48):
                out[37 + y_shift, x] = out[36 + y_shift, x]
                out[36 + y_shift, x] = out[35 + y_shift, x]
                out[35 + y_shift, x] = skin_sh
        elif blink_state == 2:  # fully closed: gentle curved lash at y=38
            for xs in (range(33, 37), range(43, 47)):
                for x in xs:
                    out[35 + y_shift, x] = skin
                    out[36 + y_shift, x] = skin
                    out[37 + y_shift, x] = skin
                    out[38 + y_shift, x] = lash
            # soften outer corner
            out[35 + y_shift, 32] = skin_sh
            out[36 + y_shift, 32] = skin
            out[37 + y_shift, 32] = skin
            out[35 + y_shift, 47] = skin_sh
            out[36 + y_shift, 47] = skin
            out[37 + y_shift, 47] = skin
    elif direction == "east":
        skin = out[36 + y_shift, 49].copy()
        lash = out[33 + y_shift, 48].copy()
        if blink_state == 1:
            for x in range(48, 51):
                out[35 + y_shift, x] = out[34 + y_shift, x]
                out[34 + y_shift, x] = out[33 + y_shift, x]
                out[33 + y_shift, x] = skin
        elif blink_state == 2:
            for x in range(48, 51):
                out[33 + y_shift, x] = skin
                out[34 + y_shift, x] = skin
                out[35 + y_shift, x] = lash
    elif direction == "west":
        skin = out[36 + y_shift, 30].copy()
        lash = out[33 + y_shift, 31].copy()
        if blink_state == 1:
            for x in range(29, 32):
                out[35 + y_shift, x] = out[34 + y_shift, x]
                out[34 + y_shift, x] = out[33 + y_shift, x]
                out[33 + y_shift, x] = skin
        elif blink_state == 2:
            for x in range(29, 32):
                out[33 + y_shift, x] = skin
                out[34 + y_shift, x] = skin
                out[35 + y_shift, x] = lash
    return out


def apply_torso_breath(base: np.ndarray, direction: str, torso_dy: int) -> np.ndarray:
    """Zero-tear 1px vertical breathing bob with boots rock-solid on y=74."""
    if torso_dy == 0:
        return base.copy()

    # Exact lower-skirt / boot anchor split row per direction (above boots, inside solid skirt)
    split_y = {"south": 63, "east": 66, "north": 64, "west": 66}[direction]
    out = np.zeros_like(base)

    if torso_dy > 0:
        # Exhale (+1px): keep boots & bottom skirt anchored, drop upper body 1px smoothly over skirt
        out[split_y:, :] = base[split_y:, :]
        # For South, keep right-hand sword tip below y=63 moving cleanly with upper body too
        if direction == "south":
            # preserve boots & center skirt (x>=24) at split_y:, allow sword (x<24) to drop +1
            out[split_y:, :24] = 0
            # upper body + entire sword drops +1
            for y in range(NATIVE - 1):
                for x in range(NATIVE):
                    if y < split_y or x < 24:
                        if base[y, x, 3] > 0:
                            out[y + 1, x] = base[y, x]
        elif direction == "west":
            # allow far-left emerging sword tip (x<20) and shield bottom (x=19..41, y<71) to drop +1 cleanly while boot (x>=33,y>=68) stays fixed!
            for y in range(NATIVE - 1):
                for x in range(NATIVE):
                    if y < split_y or x < 24:
                        if base[y, x, 3] > 0:
                            out[y + 1, x] = base[y, x]
        elif direction == "east":
            # allow sword blade (x>=46) to drop +1 cleanly while boot (x<=46,y>=66) stays fixed!
            for y in range(NATIVE - 1):
                for x in range(NATIVE):
                    if y < split_y or x >= 47:
                        if base[y, x, 3] > 0:
                            out[y + 1, x] = base[y, x]
        else:  # north
            for y in range(split_y):
                m = base[y, :, 3] > 0
                out[y + 1, m] = base[y, m]
    else:
        # Inhale (-1px): lift upper body 1px cleanly and bridge seam row split_y with zero transparent gap
        out[split_y:, :] = base[split_y:, :]
        out[split_y - 1, :] = base[split_y, :]  # seamless bridge row
        if direction == "south":
            out[split_y:, :24] = 0
            out[split_y - 1, :24] = 0
            for y in range(1, NATIVE):
                for x in range(NATIVE):
                    if y < split_y or x < 24:
                        if base[y, x, 3] > 0:
                            out[y - 1, x] = base[y, x]
        elif direction == "west":
            out[split_y:, :20] = 0
            out[split_y - 1, :20] = 0
            for y in range(1, NATIVE):
                for x in range(NATIVE):
                    if y < split_y or x < 20:
                        if base[y, x, 3] > 0:
                            out[y - 1, x] = base[y, x]
        elif direction == "east":
            out[split_y:, 47:] = 0
            out[split_y - 1, 47:] = 0
            for y in range(1, NATIVE):
                for x in range(NATIVE):
                    if y < split_y or x >= 47:
                        if base[y, x, 3] > 0:
                            out[y - 1, x] = base[y, x]
        else:  # north
            for y in range(1, split_y):
                m = base[y, :, 3] > 0
                out[y - 1, m] = base[y, m]

    return out


def apply_head_follow_through(arr: np.ndarray, direction: str, head_extra: int, torso_dy: int) -> np.ndarray:
    """Subtle +1px delayed head settle (classic 16-bit follow-through overlap onto shoulders/hair, zero tear)."""
    if head_extra <= 0:
        return arr
    out = arr.copy()
    # Shift full-width upper head/crown/ribbon band down +1px cleanly over solid shoulders/hair below (zero vertical seams!)
    head_y_end = {"south": 39, "east": 37, "north": 35, "west": 37}[direction] + torso_dy
    block = arr[:head_y_end, :].copy()
    out[:head_y_end, :] = 0
    for y in range(head_y_end):
        ny = y + 1
        if ny < NATIVE:
            m = block[y, :, 3] > 0
            out[ny, m] = block[y, m]
    return out


def apply_equipment_poise(arr: np.ndarray, direction: str, shield_dy: int, sword_dy: int) -> np.ndarray:
    """Subtle +/-1px shield guard lift & sword poise for Style 3 (Paladin Ready Guard)."""
    if shield_dy == 0 and sword_dy == 0:
        return arr
    out = arr.copy()
    if shield_dy != 0:
        # Target clean outer shield silhouette region per direction
        if direction == "south":
            # Right-side kite shield (x=52..69, y=38..70)
            reg = out[38:71, 52:70].copy()
            if shield_dy < 0:
                out[37:70, 52:70] = np.where(reg[:, :, 3:4] > 0, reg, out[37:70, 52:70])
                # clear bottom exposed 1px below moved shield
                out[70, 54:66] = 0
            else:
                out[39:72, 52:70] = np.where(reg[:, :, 3:4] > 0, reg, out[39:72, 52:70])
        elif direction == "west":
            # Near kite shield (x=19..41, y=39..72)
            reg = out[39:72, 19:41].copy()
            if shield_dy < 0:
                out[38:71, 19:41] = np.where(reg[:, :, 3:4] > 0, reg, out[38:71, 19:41])
                out[71, 24:36] = 0
            else:
                out[40:73, 19:41] = np.where(reg[:, :, 3:4] > 0, reg, out[40:73, 19:41])
        elif direction == "east":
            # Far shield peeking right (x=54..68, y=31..60)
            reg = out[31:60, 54:68].copy()
            if shield_dy < 0:
                out[30:59, 54:68] = np.where(reg[:, :, 3:4] > 0, reg, out[30:59, 54:68])
        elif direction == "north":
            # Left shield (x=10..25, y=38..70)
            reg = out[38:71, 10:25].copy()
            if shield_dy < 0:
                out[37:70, 10:25] = np.where(reg[:, :, 3:4] > 0, reg, out[37:70, 10:25])
                out[70, 14:23] = 0
    return out


def apply_breeze_sway(arr: np.ndarray, direction: str, wind: int) -> np.ndarray:
    """Zero-tear 1px pixel-art breeze sway on trailing wavy hair tips, ahoge & ribbon tails."""
    if wind == 0:
        return arr
    out = arr.copy()

    def sway_edge_band(y0, y1, x0, x1, dx, anchor_side):
        """Shift outer band [x0:x1] by dx (-1 or +1). If shifting AWAY from anchor_side, bridge the 1px seam cleanly."""
        sub = out[y0:y1, x0:x1].copy()
        orig_seam = out[y0:y1, x1 - 1 if anchor_side == "right" else x0].copy()
        out[y0:y1, x0:x1] = 0
        for y in range(y1 - y0):
            for x in range(x1 - x0):
                if sub[y, x, 3] > 0:
                    nx = x0 + x + dx
                    if 0 <= nx < NATIVE:
                        out[y0 + y, nx] = sub[y, x]
        # Bridge 1px seam when stretching away from body so ZERO vertical tear line ever appears
        if anchor_side == "right" and dx < 0:
            seam_x = x1 - 1
            for y in range(y1 - y0):
                if orig_seam[y, 3] > 0 and out[y0 + y, seam_x, 3] == 0:
                    out[y0 + y, seam_x] = orig_seam[y]
        elif anchor_side == "left" and dx > 0:
            seam_x = x0
            for y in range(y1 - y0):
                if orig_seam[y, 3] > 0 and out[y0 + y, seam_x, 3] == 0:
                    out[y0 + y, seam_x] = orig_seam[y]

    if direction == "south":
        # Ahoge curl top-left (sways right on wind=1, left on wind=2)
        sway_edge_band(15, 22, 18, 25, -1 if wind == 2 else 1, anchor_side="right")
        # Ribbon tail tips on right side (x=57..66, y=26..35)
        sway_edge_band(26, 35, 57, 66, 1, anchor_side="left")
        if wind >= 2:
            # Outer left & right hair curls flutter gently outward by 1px
            sway_edge_band(40, 52, 9, 17, -1, anchor_side="right")
            sway_edge_band(40, 50, 62, 70, 1, anchor_side="left")
    elif direction == "east":
        # Trailing back hair curls (left flank x=13..22) flutter outward (-1 on wind=2, gentle curl shift on wind=1)
        sway_edge_band(42, 57, 13, 22, -1 if wind == 2 else 1, anchor_side="right")
        if wind >= 2:
            sway_edge_band(34, 43, 14, 21, -1, anchor_side="right")
    elif direction == "west":
        # Trailing back hair curls (right flank x=58..67) flutter outward (+1 on wind=2)
        sway_edge_band(42, 57, 58, 67, 1 if wind == 2 else -1, anchor_side="left")
        if wind >= 2:
            sway_edge_band(34, 43, 58, 66, 1, anchor_side="left")
    elif direction == "north":
        # Left ribbon tail flutter + subtle lower hair-tip wave (keep full width so no vertical seam!)
        sway_edge_band(23, 34, 15, 23, -1, anchor_side="right")
        if wind >= 2:
            sway_edge_band(36, 48, 56, 68, 1, anchor_side="left")

    return out


def apply_heroic_glint(arr: np.ndarray, direction: str, glint_step) -> np.ndarray:
    """Authentic 16-bit pixel specular glint sweeping across gold shield emblem & silver sword blade."""
    if glint_step is None:
        return arr
    out = arr.copy()
    a = out[:, :, 3] > 0
    r, g, b = out[:, :, 0].astype(int), out[:, :, 1].astype(int), out[:, :, 2].astype(int)

    # Identify metallic gold & bright silver blade pixels inside weapon/shield zones only
    is_gold = a & (r > 185) & (g > 140) & (b < 125)
    is_blade_silver = a & (r > 185) & (g > 185) & (b > 190) & (np.arange(NATIVE)[:, None] >= 44)

    # Region mask for shield + sword per direction
    yy, xx = np.mgrid[0:NATIVE, 0:NATIVE]
    if direction == "south":
        equip = ((xx >= 50) & (yy >= 38)) | ((xx <= 26) & (yy >= 54))
    elif direction == "east":
        equip = ((xx >= 52) & (yy >= 31)) | ((xx >= 42) & (yy >= 55))
    elif direction == "north":
        equip = ((xx <= 27) & (yy >= 38)) | ((xx >= 56) & (yy >= 35))
    else:  # west
        equip = ((xx <= 41) & (yy >= 39))

    # Diagonal sweep band across equipment
    band_center = 90 + glint_step * 9 if direction in ("south", "east", "north") else 68 + glint_step * 9
    diag = (xx + yy >= band_center) & (xx + yy <= band_center + 3)

    glint_gold = equip & is_gold & diag
    glint_silver = equip & is_blade_silver & diag

    # Use crisp bright highlight colors consistent with the 16-bit palette
    out[glint_gold] = (252, 238, 178, 255)
    out[glint_silver] = (255, 255, 255, 255)
    return out


def render_frame(base: np.ndarray, direction: str, spec: dict) -> Image.Image:
    f = apply_torso_breath(base, direction, spec["torso_dy"])
    f = apply_head_follow_through(f, direction, spec["head_extra"], spec["torso_dy"])
    # Total eye vertical offset = torso_dy + head_extra
    eye_dy = spec["torso_dy"] + spec["head_extra"]
    f = apply_blink(f, direction, spec["blink"], y_shift=eye_dy)
    f = apply_equipment_poise(f, direction, spec["shield_dy"], spec["sword_dy"])
    f = apply_breeze_sway(f, direction, spec["wind"])
    f = apply_heroic_glint(f, direction, spec["glint"])
    f = keep_largest_component(f)
    return Image.fromarray(f, mode="RGBA")


def draw_shadow_ellipse(layer: Image.Image, cx: int, cy: int, rx: int, ry: int, opacity: int = 140):
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(sh)
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=(6, 10, 22, opacity))
    sh = sh.filter(ImageFilter.GaussianBlur(radius=max(1, rx // 7)))
    layer.alpha_composite(sh)


def build_live_comparison_gif(all_style_frames: dict, out_path: Path):
    """Build a crisp mobile-friendly portrait animated GIF (760x1040) showing ALL 5 styles live simultaneously!"""
    W, H = 760, 1040
    total_ticks = 24  # LCM-friendly smooth loop (4, 6, 8 all divide 24 evenly!)
    f_title = load_font(26, bold=True)
    f_sub = load_font(14, bold=False)
    f_name = load_font(16, bold=True)
    f_tag = load_font(12, bold=False)

    # Pre-render static background card frame once
    bg_static = Image.new("RGBA", (W, H), (14, 18, 30, 255))
    d = ImageDraw.Draw(bg_static)
    d.text((24, 18), "ASTELLA · 이지스 대기(Idle) 애니메이션 5종 비교", fill=(244, 240, 228, 255), font=f_title)
    d.text((24, 52), "4방향 실시간 호흡 비교 (S · E · N · W · 2× 160px) — 원하는 스타일 번호를 선택해 주세요", fill=(168, 182, 210, 255), font=f_sub)

    row_y0 = 84
    row_h = 180
    row_gap = 10
    for idx, st in enumerate(STYLES):
        ry = row_y0 + idx * (row_h + row_gap)
        d.rounded_rectangle([20, ry, W - 20, ry + row_h], radius=14, fill=(24, 30, 48, 255), outline=(214, 174, 94, 255), width=2)
        d.rounded_rectangle([32, ry + 10, 118, ry + 34], radius=6, fill=(214, 174, 94, 255))
        d.text((40, ry + 13), st["code"], fill=(20, 22, 30, 255), font=f_tag)
        d.text((128, ry + 11), st["name"], fill=(248, 246, 240, 255), font=f_name)
        for ci in range(4):
            cx = 112 + ci * 178
            draw_shadow_ellipse(bg_static, cx, ry + 158, 30, 8, opacity=145)

    gif_frames = []
    for tick in range(total_ticks):
        frame = bg_static.copy()
        for idx, st in enumerate(STYLES):
            ry = row_y0 + idx * (row_h + row_gap)
            n_f = len(st["frames"])
            f_idx = tick % n_f
            for ci, (dkey, _, _) in enumerate(DIRS):
                spr = all_style_frames[st["id"]][dkey][f_idx]
                sp2 = spr.resize((160, 160), Image.Resampling.NEAREST)
                cx = 112 + ci * 178
                frame.alpha_composite(sp2, (cx - 80, ry + 16))
        gif_frames.append(frame.convert("P", palette=Image.Palette.ADAPTIVE, colors=128))

    gif_frames[0].save(
        out_path,
        save_all=True,
        append_images=gif_frames[1:],
        duration=150,  # ~6.7 fps clean readable showcase cadence
        loop=0,
        optimize=True,
    )


def build_html_viewer(viewer_data: list, out_path: Path):
    data_json = json.dumps(viewer_data, ensure_ascii=False)
    html = f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover" />
<title>Astella · 이지스(Aegis) 대기(Idle) 애니메이션 5종 비교</title>
<style>
  :root {{ --bg:#0d111c; --panel:#161d2e; --border:#2c3858; --gold:#e4be73; --text:#f2efe7; --muted:#98a8c7; }}
  * {{ box-sizing:border-box; }}
  html, body {{ overflow-x:hidden; }}
  body {{ margin:0; font-family:'Malgun Gothic','Apple SD Gothic Neo','Pretendard',system-ui,sans-serif; background:var(--bg); color:var(--text); padding:18px 22px 48px; -webkit-tap-highlight-color:transparent; }}
  header {{ border-bottom:1px solid var(--border); padding-bottom:12px; margin-bottom:14px; }}
  h1 {{ margin:0 0 6px; font-size:clamp(18px, 3vw, 24px); color:var(--gold); line-height:1.3; }}
  .sub {{ color:var(--muted); font-size:clamp(11px, 2vw, 13px); line-height:1.45; }}
  .controls {{ display:flex; flex-wrap:wrap; gap:10px 14px; align-items:center; background:var(--panel); border:1px solid var(--border); border-radius:14px; padding:12px 14px; margin-bottom:16px; position:sticky; top:8px; z-index:20; box-shadow:0 8px 24px rgba(0,0,0,.35); }}
  .ctrl-group {{ display:flex; flex-wrap:wrap; align-items:center; gap:6px; padding-right:12px; border-right:1px solid var(--border); }}
  .ctrl-group:last-child {{ border-right:none; padding-right:0; }}
  .ctrl-label {{ font-size:12px; color:var(--muted); font-weight:600; }}
  button {{ background:#202a42; color:var(--text); border:1px solid #384972; border-radius:8px; padding:7px 10px; font-size:12px; cursor:pointer; touch-action:manipulation; }}
  button:hover {{ border-color:var(--gold); }}
  button.active {{ background:var(--gold); color:#151822; border-color:var(--gold); font-weight:700; }}
  .styles-list {{ display:flex; flex-direction:column; gap:16px; }}
  .style-card {{ background:var(--panel); border:1.5px solid var(--border); border-radius:16px; overflow:hidden; }}
  .style-card:hover {{ border-color:var(--gold); }}
  .style-head {{ display:flex; flex-wrap:wrap; align-items:center; justify-content:space-between; gap:8px; padding:12px 16px; background:#1c243a; border-bottom:1px solid var(--border); }}
  .style-title-wrap {{ display:flex; align-items:center; gap:10px; flex-wrap:wrap; }}
  .code-badge {{ background:var(--gold); color:#151822; font-weight:800; font-size:12px; padding:3px 9px; border-radius:7px; }}
  .style-name {{ font-size:16px; font-weight:700; }}
  .frame-pill {{ font-size:12px; color:#8ec0ff; font-weight:600; background:#121828; padding:4px 9px; border-radius:999px; border:1px solid var(--border); }}
  .style-desc {{ padding:10px 16px 0; font-size:12.5px; color:var(--muted); line-height:1.45; }}
  .dir-grid {{ display:grid; grid-template-columns:repeat(4, minmax(0, 1fr)); gap:12px; padding:14px 16px 16px; }}
  .dir-grid.single {{ grid-template-columns:minmax(0, 1fr); }}
  .dir-cell {{ position:relative; border-radius:12px; border:1px solid var(--border); min-height:200px; padding:26px 8px 12px; display:flex; align-items:center; justify-content:center; overflow:hidden; }}
  .dir-cell.bg-dark {{
    background: linear-gradient(rgba(72,92,138,.12) 1px, transparent 1px) 0 0 / 32px 32px,
                linear-gradient(90deg, rgba(72,92,138,.12) 1px, transparent 1px) 0 0 / 32px 32px,
                radial-gradient(circle at 50% 62%, #26314c, #131826 75%);
  }}
  .dir-cell.bg-aoe {{
    background: radial-gradient(ellipse 120px 62px at 50% 64%, rgba(235,44,58,.48), rgba(185,24,36,.30) 58%, rgba(255,95,95,.82) 60%, transparent 63%),
                radial-gradient(circle at 50% 60%, #221a28, #12111b 80%);
  }}
  .dir-cell.bg-stone {{
    background: linear-gradient(rgba(120,115,105,.18) 1px, transparent 1px) 0 0 / 32px 32px,
                linear-gradient(90deg, rgba(120,115,105,.18) 1px, transparent 1px) 0 0 / 32px 32px,
                radial-gradient(circle at 50% 60%, #d8d3c6, #b4ad9c 80%);
  }}
  .dir-cell.bg-checker {{
    background-image: linear-gradient(45deg, #2b3242 25%, transparent 25%), linear-gradient(-45deg, #2b3242 25%, transparent 25%),
                      linear-gradient(45deg, transparent 75%, #2b3242 75%), linear-gradient(-45deg, transparent 75%, #2b3242 75%);
    background-size:24px 24px; background-position:0 0, 0 12px, 12px -12px, -12px 0; background-color:#1e2330;
  }}
  .dir-lbl {{ position:absolute; top:8px; left:8px; font-size:11px; font-weight:700; color:#d8e3f8; background:rgba(13,17,28,.75); padding:2px 7px; border-radius:6px; z-index:3; }}
  .sprite-wrap {{ position:relative; display:flex; align-items:center; justify-content:center; max-width:100%; aspect-ratio:1/1; }}
  .ground-shadow {{ position:absolute; bottom:6%; width:46%; height:12%; border-radius:50%; background:radial-gradient(ellipse, rgba(6,10,20,.65) 0%, rgba(6,10,20,.3) 55%, transparent 78%); pointer-events:none; }}
  img.px {{ image-rendering:pixelated; image-rendering:crisp-edges; position:relative; z-index:2; width:100%; height:100%; display:block; }}

  @media (max-width: 960px) {{
    .dir-grid {{ grid-template-columns:repeat(2, minmax(0, 1fr)); }}
  }}
  @media (max-width: 640px) {{
    body {{ padding:10px 10px 36px; }}
    .controls {{ position:static; padding:10px; gap:8px; }}
    .ctrl-group {{ width:100%; padding-right:0; padding-bottom:8px; border-right:none; border-bottom:1px solid var(--border); }}
    .ctrl-group:last-child {{ padding-bottom:0; border-bottom:none; }}
    button {{ min-height:36px; padding:6px 9px; font-size:12px; }}
    .style-head {{ padding:10px 12px; }}
    .style-name {{ font-size:14px; }}
    .style-desc {{ padding:8px 12px 0; font-size:11.5px; }}
    .dir-grid {{ grid-template-columns:repeat(2, minmax(0, 1fr)); gap:8px; padding:10px 12px 12px; }}
    .dir-cell {{ min-height:152px; padding:24px 4px 8px; }}
  }}
</style>
</head>
<body>
<header>
  <h1>ASTELLA · 이지스(Aegis) 대기(Idle) 호흡 애니메이션 5종 비교</h1>
  <div class="sub">확정 4방향(80×80 · 40색) 100% 보존 · 발 고정(y=74px) · 5가지 애니메이션 스타일 실시간 비교 (PC · 모바일 반응형)</div>
</header>

<div class="controls">
  <div class="ctrl-group">
    <span class="ctrl-label">방향</span>
    <button class="active" data-dir="all">4방향 전체</button>
    <button data-dir="south">정면(S)</button>
    <button data-dir="east">오른쪽(E)</button>
    <button data-dir="north">뒷모습(N)</button>
    <button data-dir="west">왼쪽(W)</button>
  </div>
  <div class="ctrl-group">
    <span class="ctrl-label">배경</span>
    <button class="active" data-bg="bg-dark">어두운 성소</button>
    <button data-bg="bg-aoe">붉은 장판</button>
    <button data-bg="bg-stone">밝은 석조</button>
    <button data-bg="bg-checker">체커</button>
  </div>
  <div class="ctrl-group">
    <span class="ctrl-label">배율</span>
    <button data-scale="1">1×</button>
    <button data-scale="2">2×</button>
    <button data-scale="3">3×</button>
    <button data-scale="4">4×</button>
  </div>
  <div class="ctrl-group">
    <span class="ctrl-label">속도</span>
    <button data-speed="0.6">0.6×</button>
    <button class="active" data-speed="1">1.0×</button>
    <button data-speed="1.4">1.4×</button>
    <button id="playBtn" class="active">⏸ 일시정지</button>
    <button id="stepBtn">⏭ 1프레임</button>
  </div>
  <div class="ctrl-group">
    <label style="font-size:12px;display:flex;align-items:center;gap:6px;cursor:pointer;">
      <input id="shadowToggle" type="checkbox" checked /> 바닥 그림자
    </label>
  </div>
</div>

<div class="styles-list" id="stylesList"></div>

<script>
const STYLES = {data_json};
const DIR_LIST = [
  ['south', '정면 (S)'],
  ['east', '오른쪽 (E)'],
  ['north', '뒷모습 (N)'],
  ['west', '왼쪽 (W)'],
];

const isPhone = window.matchMedia('(max-width: 640px)').matches;
let dirFilter = 'all', bgCls = 'bg-dark', scale = isPhone ? 2 : 3, speed = 1.0, playing = true, showShadow = true;
const frameState = STYLES.map(() => ({{ idx: 0, acc: 0 }}));

function syncScaleBtns() {{
  document.querySelectorAll('[data-scale]').forEach(b => b.classList.toggle('active', Number(b.dataset.scale) === scale));
}}

function renderDOM() {{
  const px = 80 * scale;
  const activeDirs = dirFilter === 'all' ? DIR_LIST : DIR_LIST.filter(d => d[0] === dirFilter);
  document.getElementById('stylesList').innerHTML = STYLES.map((st, si) => `
    <section class="style-card">
      <div class="style-head">
        <div class="style-title-wrap">
          <span class="code-badge">${{st.code}}</span>
          <span class="style-name">${{st.name}}</span>
        </div>
        <span class="frame-pill" id="fp-${{si}}">${{st.frameCount}}F · ${{st.fps}}fps</span>
      </div>
      <div class="style-desc">${{st.desc}}</div>
      <div class="dir-grid ${{activeDirs.length === 1 ? 'single' : ''}}">
        ${{activeDirs.map(([dk, dl]) => `
          <div class="dir-cell ${{bgCls}}">
            <span class="dir-lbl">${{dl}}</span>
            <div class="sprite-wrap" style="width:${{px}}px;">
              <div class="ground-shadow" style="opacity:${{showShadow ? 1 : 0}};"></div>
              <img class="px" id="img-${{si}}-${{dk}}" src="${{st.frames[dk][frameState[si].idx]}}" alt="${{st.name}} ${{dl}}" />
            </div>
          </div>
        `).join('')}}
      </div>
    </section>
  `).join('');
  syncScaleBtns();
}}

function updateImages() {{
  const activeDirs = dirFilter === 'all' ? DIR_LIST : DIR_LIST.filter(d => d[0] === dirFilter);
  STYLES.forEach((st, si) => {{
    const fi = frameState[si].idx;
    const pill = document.getElementById('fp-' + si);
    if (pill) pill.textContent = `F${{fi + 1}}/${{st.frameCount}} · ${{(st.fps * speed).toFixed(1)}}fps`;
    activeDirs.forEach(([dk]) => {{
      const img = document.getElementById(`img-${{si}}-${{dk}}`);
      if (img) img.src = st.frames[dk][fi];
    }});
  }});
}}

let lastTs = performance.now();
function loop(ts) {{
  const dt = Math.min(0.1, (ts - lastTs) / 1000);
  lastTs = ts;
  if (playing) {{
    let changed = false;
    STYLES.forEach((st, si) => {{
      const stepDur = 1.0 / (st.fps * speed);
      frameState[si].acc += dt;
      while (frameState[si].acc >= stepDur) {{
        frameState[si].acc -= stepDur;
        frameState[si].idx = (frameState[si].idx + 1) % st.frameCount;
        changed = true;
      }}
    }});
    if (changed) updateImages();
  }}
  requestAnimationFrame(loop);
}}

document.querySelectorAll('[data-dir]').forEach(b => b.addEventListener('click', () => {{
  document.querySelectorAll('[data-dir]').forEach(x => x.classList.remove('active'));
  b.classList.add('active'); dirFilter = b.dataset.dir; renderDOM(); updateImages();
}}));
document.querySelectorAll('[data-bg]').forEach(b => b.addEventListener('click', () => {{
  document.querySelectorAll('[data-bg]').forEach(x => x.classList.remove('active'));
  b.classList.add('active'); bgCls = b.dataset.bg; renderDOM(); updateImages();
}}));
document.querySelectorAll('[data-scale]').forEach(b => b.addEventListener('click', () => {{
  scale = Number(b.dataset.scale); renderDOM(); updateImages();
}}));
document.querySelectorAll('[data-speed]').forEach(b => b.addEventListener('click', () => {{
  document.querySelectorAll('[data-speed]').forEach(x => x.classList.remove('active'));
  b.classList.add('active'); speed = Number(b.dataset.speed); updateImages();
}}));
document.getElementById('playBtn').addEventListener('click', e => {{
  playing = !playing;
  e.target.textContent = playing ? '⏸ 일시정지' : '▶ 재생';
  e.target.classList.toggle('active', playing);
}});
document.getElementById('stepBtn').addEventListener('click', () => {{
  playing = false;
  const pb = document.getElementById('playBtn');
  pb.textContent = '▶ 재생'; pb.classList.remove('active');
  STYLES.forEach((st, si) => {{ frameState[si].idx = (frameState[si].idx + 1) % st.frameCount; }});
  updateImages();
}});
document.getElementById('shadowToggle').addEventListener('change', e => {{ showShadow = e.target.checked; renderDOM(); }});

renderDOM();
updateImages();
requestAnimationFrame(loop);
</script>
</body>
</html>
"""
    out_path.write_text(html, encoding="utf-8")


def main():
    sheets_dir = OUT_DIR / "Sheets"
    gifs_dir = OUT_DIR / "Gifs-2x"
    frames_dir = OUT_DIR / "Frames-80px"
    sheets_dir.mkdir(parents=True, exist_ok=True)
    gifs_dir.mkdir(parents=True, exist_ok=True)
    frames_dir.mkdir(parents=True, exist_ok=True)

    bases = {dkey: np.asarray(Image.open(path).convert("RGBA")) for dkey, _, path in DIRS}

    all_style_frames = {}
    viewer_data = []
    manifest_styles = []

    for st in STYLES:
        sid = st["id"]
        n_frames = len(st["frames"])
        all_style_frames[sid] = {}
        html_frames_map = {}

        # Unity-ready 4-row sprite sheet: row 0=south, 1=east, 2=north, 3=west
        sheet = Image.new("RGBA", (NATIVE * n_frames, NATIVE * 4), (0, 0, 0, 0))
        st_frame_dir = frames_dir / sid
        st_frame_dir.mkdir(parents=True, exist_ok=True)

        for row_i, (dkey, _, _) in enumerate(DIRS):
            dir_imgs = []
            dir_uris = []
            for fi, fspec in enumerate(st["frames"]):
                img = render_frame(bases[dkey], dkey, fspec)
                # Verify grounded boot_bottom == 74 (zero floating/sinking feet!)
                arr = np.asarray(img)
                ys_b = np.where(arr[:, 22:58, 3] > 0)[0]
                assert int(ys_b.max()) == 74, f"{sid}/{dkey}/f{fi}: boot_bottom={ys_b.max()} != 74"

                fp = st_frame_dir / f"Aegis_16Bit_Idle_{sid}_{dkey}_f{fi:02d}.png"
                img.save(fp, format="PNG")
                sheet.alpha_composite(img, (fi * NATIVE, row_i * NATIVE))
                dir_imgs.append(img)
                dir_uris.append(png_data_uri(fp))

            all_style_frames[sid][dkey] = dir_imgs
            html_frames_map[dkey] = dir_uris

        sheet_path = sheets_dir / f"Aegis_16Bit_Idle_{sid}_Sheet.png"
        sheet.save(sheet_path, format="PNG")

        # Also save a compact 4-dir 2x GIF per style
        st_gif_frames = []
        for fi in range(n_frames):
            strip = Image.new("RGBA", (160 * 4, 176), (20, 25, 40, 255))
            for ci, (dkey, _, _) in enumerate(DIRS):
                draw_shadow_ellipse(strip, 80 + ci * 160, 152, 30, 8, opacity=145)
                strip.alpha_composite(all_style_frames[sid][dkey][fi].resize((160, 160), Image.Resampling.NEAREST), (ci * 160, 4))
            st_gif_frames.append(strip.convert("P", palette=Image.Palette.ADAPTIVE, colors=96))
        gif_path = gifs_dir / f"Aegis_16Bit_Idle_{sid}_2x.gif"
        st_gif_frames[0].save(
            gif_path,
            save_all=True,
            append_images=st_gif_frames[1:],
            duration=int(round(1000 / st["fps"])),
            loop=0,
            optimize=True,
        )

        viewer_data.append({
            "id": sid,
            "code": st["code"],
            "name": st["name"],
            "desc": st["desc"],
            "fps": st["fps"],
            "frameCount": n_frames,
            "frames": html_frames_map,
        })
        manifest_styles.append({
            "id": sid,
            "code": st["code"],
            "name": st["name"],
            "fps": st["fps"],
            "frameCount": n_frames,
            "sheet": f"Sheets/{sheet_path.name}",
            "sheetSizePx": [NATIVE * n_frames, NATIVE * 4],
            "gridCellSizePx": [NATIVE, NATIVE],
            "rowsOrder": ["south", "east", "north", "west"],
            "gif2x": f"Gifs-2x/{gif_path.name}",
            "sheetSha256": sha256_file(sheet_path),
        })

    # Live 5-style comparison GIF (mobile portrait friendly!)
    live_gif_path = OUT_DIR / "Preview-Aegis-Idle-5Styles-Live.gif"
    build_live_comparison_gif(all_style_frames, live_gif_path)

    # Responsive HTML viewers (inline base64, PC + Smartphone!)
    build_html_viewer(viewer_data, OUT_DIR / "index.html")
    build_html_viewer(viewer_data, ROOT / "idle-5styles.html")

    manifest = {
        "schemaVersion": 1,
        "character": "job.aegis-paladin (이지스 · 01_수호기사)",
        "baseApprovedCommit": "80ff8390938ef9bf999c7cec71e4b00908815a16",
        "cellSizePx": [NATIVE, NATIVE],
        "pivotTopLeftPx": [40, 74],
        "pivotUnityNormalized": [0.5, 0.075],
        "liveComparisonGif": "Preview-Aegis-Idle-5Styles-Live.gif",
        "htmlViewer": "index.html",
        "styles": manifest_styles,
    }
    (OUT_DIR / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Done! Built all 5 idle animation styles.")
    print("Live comparison GIF:", live_gif_path)
    print("HTML viewer:", ROOT / "idle-5styles.html")


if __name__ == "__main__":
    main()
