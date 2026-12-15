# -*- coding: utf-8 -*-
"""
Extract & polish 5 Concept-Art-Faithful Standing Idle Proposals (1~5) for
Proposal C ("3번 수호기사" · 35px on 64x64 RGBA) directly from NB3 1x5 strip
referencing official 01_guardian.png + finalized 35px Run FR 6F.

Outputs under:
  Character-Production/Playable12-Sephiria-Tiny/BossMatched-5Concepts/03_compact_chunky_34px/Animations/ConceptIdle5/
    Raw/guardian_c_concept_idle_5_raw.jpg
    concept_01_gentle_smile/     (idle_fr.png + idle_fr_4f.png + idle_fl_4f.png)
    concept_02_starry_eyes/
    concept_03_run_synced_34/
    concept_04_calm_paladin/
    concept_05_cheerful_ready/
    Preview-GuardianC-ConceptIdle-5.png
    index.html  (< 65 KB lossless WebP live Run <-> Idle seamless transition viewer)
"""

import os
import io
import json
import shutil
import base64
from collections import deque
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = r"C:\Users\godki\orca\workspaces\Astella\Character-resource"
BOSS_ROOT = r"C:\Users\godki\orca\workspaces\Astella\boss-reasource\Boss-Production"
PROP_C_DIR = os.path.join(
    ROOT,
    "Character-Production",
    "Playable12-Sephiria-Tiny",
    "BossMatched-5Concepts",
    "03_compact_chunky_34px",
)
ANIM_DIR = os.path.join(PROP_C_DIR, "Animations")
OUT_DIR = os.path.join(ANIM_DIR, "ConceptIdle5")
RAW_DIR = os.path.join(OUT_DIR, "Raw")

BRAIN_DIR = r"C:\Users\godki\.gemini\antigravity-cli\brain\678d6bb0-46de-46ad-af14-e94c13850cf6"
RAW_SRC = os.path.join(BRAIN_DIR, "guardian_c_idle_5proposals_1797335383072.jpg")
CONCEPT_ART = os.path.join(ROOT, r"Character-Production\ConceptArt-Archive\assets\official-12\01_guardian.png")
RUN_MASTER = os.path.join(ANIM_DIR, "Run", "guardian_c_run_4dir_6f_sheet.png")
BOSS_S1 = os.path.join(BOSS_ROOT, r"Stage1-Guardian-Sephiria\01_normal\Native-96px\01_normal_front_right.png")

CANVAS = 64
FOOT_Y = 60
COL_OUT = (33, 27, 43)

# 24-Color High-Contrast 4-C Pixel-Art Palette (includes star-gold & warm smile!)
PALETTE_4C = [
    (33, 27, 43,    4),   # #211b29 dark-plum 1px outline
    (56, 46, 62,    3),   # charcoal-plum internal seam
    (34, 72, 148,  10),   # deep sapphire eye
    (68, 128, 224,  9),   # bright sapphire eye
    (255, 226, 116,10),   # #ffe274 concept-art golden star eye sparkle!
    (28, 42, 78,    7),   # deep midnight navy
    (44, 64, 110,   6),   # royal navy mid
    (72, 96, 148,   5),   # royal navy highlight
    (118, 82, 40,   5),   # dark bronze shadow
    (168, 122, 48,  7),   # antique brass
    (216, 168, 66,  9),   # burnished antique gold
    (246, 214, 118, 9),   # bright gold glint
    (214, 172, 146, 4),   # skin shadow
    (248, 222, 198, 6),   # warm face skin
    (234, 148, 138, 7),   # warm smile / rosy blush
    (108, 100, 116, 3),   # lavender-slate deep shadow
    (152, 144, 152, 2),   # lavender-grey armor/hair shadow
    (198, 190, 180, 3),   # antique ivory mid
    (232, 224, 208, 6),   # bright ivory light
    (250, 246, 236, 7),   # pure silver-ivory specular
    (138, 148, 168, 4),   # steel shade
    (204, 212, 226, 6),   # steel mid
    (248, 250, 255, 8),   # steel highlight
    (128, 38, 48,   5),   # crimson accent
]
PAL_RGB = np.array([[c[0], c[1], c[2]] for c in PALETTE_4C], dtype=np.float32)
PAL_PRI = np.array([c[3] for c in PALETTE_4C], dtype=np.int32)
PAL_U8 = PAL_RGB.astype(np.uint8)

# Crisp face/eye pixel colors
LASH_DARK  = (33, 27, 43, 255)
LASH_SOFT  = (56, 44, 74, 255)
EYE_DEEP   = (24, 46, 116, 255)
EYE_MID    = (46, 98, 196, 255)
EYE_BRIGHT = (76, 148, 242, 255)
EYE_STAR   = (255, 228, 120, 255)  # Concept-art signature golden star sparkle!
EYE_GLINT  = (238, 248, 255, 255)
SCLERA     = (250, 248, 244, 255)
SKIN_LIGHT = (248, 222, 198, 255)
SKIN_SHADE = (224, 184, 158, 255)
BLUSH      = (242, 176, 166, 255)
SMILE_SOFT = (204, 134, 124, 255)
SMILE_OPEN = (228, 118, 114, 255)
HAIR_BANG  = (246, 242, 230, 255)


def get_font(size=14, bold=False):
    candidates = [
        r"C:\Windows\Fonts\malgunbd.ttf" if bold else r"C:\Windows\Fonts\malgun.ttf",
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
    ]
    for p in candidates:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def remove_bg_rgba(rgb_arr, bg_rgb, bg_tol=28, pocket_tol=24):
    h, w, _ = rgb_arr.shape
    diff = np.abs(rgb_arr.astype(np.float32) - bg_rgb).sum(axis=2)
    is_bg = diff <= bg_tol * 3

    visited = np.zeros((h, w), dtype=bool)
    bg_mask = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if is_bg[y, x] and not visited[y, x]:
                visited[y, x] = True; bg_mask[y, x] = True; q.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if is_bg[y, x] and not visited[y, x]:
                visited[y, x] = True; bg_mask[y, x] = True; q.append((y, x))

    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and is_bg[ny, nx]:
                visited[ny, nx] = True; bg_mask[ny, nx] = True; q.append((ny, nx))

    strict = diff <= pocket_tol * 3
    rem = strict & (~bg_mask)
    ys, xs = np.where(rem)
    seen = np.zeros((h, w), dtype=bool)
    for sy, sx in zip(ys, xs):
        if seen[sy, sx]:
            continue
        comp = []
        dq = deque([(sy, sx)])
        seen[sy, sx] = True
        while dq:
            cy, cx = dq.popleft()
            comp.append((cy, cx))
            for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
                if 0 <= ny < h and 0 <= nx < w and rem[ny, nx] and not seen[ny, nx]:
                    seen[ny, nx] = True; dq.append((ny, nx))
        if len(comp) >= 8:
            for cy, cx in comp:
                bg_mask[cy, cx] = True

    padded = np.pad(bg_mask, 1, constant_values=True)
    adj_bg = padded[:-2, 1:-1] | padded[2:, 1:-1] | padded[1:-1, :-2] | padded[1:-1, 2:]
    lum = rgb_arr.astype(np.float32).mean(axis=2)
    bg_mask |= (~bg_mask) & adj_bg & (diff <= bg_tol * 3 + 26) & (lum > 52)
    return np.dstack([rgb_arr, np.where(bg_mask, 0, 255).astype(np.uint8)])


def prune_small_components(rgba, min_pixels=8):
    h, w, _ = rgba.shape
    mask = rgba[:, :, 3] >= 128
    seen = np.zeros((h, w), dtype=bool)
    for sy in range(h):
        for sx in range(w):
            if not mask[sy, sx] or seen[sy, sx]:
                continue
            comp = []
            q = deque([(sy, sx)])
            seen[sy, sx] = True
            while q:
                cy, cx = q.popleft()
                comp.append((cy, cx))
                for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1),
                               (cy - 1, cx - 1), (cy - 1, cx + 1), (cy + 1, cx - 1), (cy + 1, cx + 1)):
                    if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True; q.append((ny, nx))
            if len(comp) < min_pixels:
                for cy, cx in comp:
                    rgba[cy, cx] = (0, 0, 0, 0)
    return rgba


def snap_to_4c_palette(rgb_arr):
    h, w, _ = rgb_arr.shape
    flat = rgb_arr.reshape(-1, 3).astype(np.float32)
    weights = np.array([0.299, 0.587, 0.114], dtype=np.float32)
    diff = flat[:, None, :] - PAL_RGB[None, :, :]
    d_rgb = (diff ** 2 * weights).sum(axis=2)
    flat_c = flat - flat.mean(axis=1, keepdims=True)
    pal_c = PAL_RGB - PAL_RGB.mean(axis=1, keepdims=True)
    d_chr = ((flat_c[:, None, :] - pal_c[None, :, :]) ** 2).sum(axis=2) * 0.35
    return np.argmin(d_rgb + d_chr, axis=1).reshape(h, w)


def sample_native_and_reduce(rgba_raw, ground_y_raw, target_scale):
    h, w, _ = rgba_raw.shape
    tw = max(1, int(round(w * target_scale)))
    th = max(1, int(round(h * target_scale)))
    nw, nh = tw * 2, th * 2
    step_x = w / float(nw)
    step_y = h / float(nh)

    nat_rgb = np.zeros((nh, nw, 3), dtype=np.uint8)
    nat_a = np.zeros((nh, nw), dtype=bool)
    for ny in range(nh):
        cy = (ny + 0.5) * step_y
        y0, y1 = max(0, int(round(cy)) - 1), min(h, int(round(cy)) + 2)
        for nx in range(nw):
            cx = (nx + 0.5) * step_x
            x0, x1 = max(0, int(round(cx)) - 1), min(w, int(round(cx)) + 2)
            pa = rgba_raw[y0:y1, x0:x1, 3] >= 128
            if pa.mean() >= 0.45:
                nat_a[ny, nx] = True
                nat_rgb[ny, nx] = np.median(rgba_raw[y0:y1, x0:x1, :3][pa], axis=0).astype(np.uint8)

    nat_idx = np.full((nh, nw), -1, dtype=np.int32)
    if nat_a.any():
        q_idx = snap_to_4c_palette(nat_rgb)
        nat_idx[nat_a] = q_idx[nat_a]

    out_rgb = np.zeros((th, tw, 3), dtype=np.uint8)
    out_a = np.zeros((th, tw), dtype=np.uint8)
    for ty in range(th):
        y2 = ty * 2
        for tx in range(tw):
            x2 = tx * 2
            vis = [int(v) for v in (nat_idx[y2, x2], nat_idx[y2, x2 + 1], nat_idx[y2 + 1, x2], nat_idx[y2 + 1, x2 + 1]) if v >= 0]
            if len(vis) < 2:
                continue
            out_a[ty, tx] = 255
            counts = {}
            for v in vis:
                counts[v] = counts.get(v, 0) + 1
            if max(counts.values()) >= 3:
                best = max(counts.items(), key=lambda kv: (kv[1], PAL_PRI[kv[0]]))[0]
            else:
                best = max(counts.items(), key=lambda kv: (kv[1] * 5 + PAL_PRI[kv[0]], PAL_PRI[kv[0]]))[0]
            out_rgb[ty, tx] = PAL_U8[best]

    small_rgba = prune_small_components(np.dstack([out_rgb, out_a]), min_pixels=8)
    ys, xs = np.where(small_rgba[:, :, 3] >= 128)
    y_top, y_bot = int(ys.min()), int(ys.max())
    ux = xs[ys <= y_top + int((y_bot - y_top) * 0.42)]
    head_cx = float(np.median(ux)) if len(ux) > 0 else (tw / 2.0)

    oy = FOOT_Y - int(round(ground_y_raw * target_scale))
    ox = int(round((CANVAS / 2.0) - head_cx))

    canvas = np.zeros((CANVAS, CANVAS, 4), dtype=np.uint8)
    for y in range(th):
        ty = oy + y
        if 0 <= ty < CANVAS:
            for x in range(tw):
                tx = ox + x
                if 0 <= tx < CANVAS and small_rgba[y, x, 3] >= 128:
                    canvas[ty, tx] = small_rgba[y, x]

    a = canvas[:, :, 3] >= 128
    clum = 0.3 * canvas[:, :, 0] + 0.59 * canvas[:, :, 1] + 0.11 * canvas[:, :, 2]
    bright = a & (clum > 76)
    pb = np.pad(bright, 1, constant_values=False)
    adj_b = pb[:-2, 1:-1] | pb[2:, 1:-1] | pb[1:-1, :-2] | pb[1:-1, 2:]
    canvas[(~a) & adj_b] = (*COL_OUT, 255)
    return Image.fromarray(canvas, "RGBA")


def detect_face_anchor(im):
    """Find the exact warm skin face rectangle (fx0, fx1, ey) on a 64x64 extracted sprite."""
    arr = np.array(im.convert("RGBA"), dtype=np.int32)
    # Scan head zone y=31..40, x=26..42 for warm skin pixels
    skin = (
        (arr[31:40, 26:42, 3] >= 128)
        & (arr[31:40, 26:42, 0] > 210)
        & (arr[31:40, 26:42, 1] > 165)
        & (arr[31:40, 26:42, 0] - arr[31:40, 26:42, 2] > 26)
    )
    ys, xs = np.where(skin)
    if len(xs) == 0:
        return 30, 36, 34
    fx0 = 26 + int(np.percentile(xs, 10))
    fx1 = 26 + int(np.percentile(xs, 92))
    ey = 31 + int(np.percentile(ys, 20))
    return fx0, fx1, ey


# Exact verified face anchors (cx, ey) matching each NB3 sprite's true eye row!
CONCEPT_FACE_ANCHORS = {
    "c1": (33, 34),
    "c2": (32, 35),
    "c3": (34, 34),
    "c4": (34, 34),
    "c5": (34, 34),
}


def refine_concept_face(im, pid, blink=False):
    """
    Pixel-lock crystal-clear concept-art eyes & expression on each of the 5 extracted
    35px sprites at its exact verified (cx, ey) eye row!
    """
    arr = np.array(im.convert("RGBA"))
    cx, ey = CONCEPT_FACE_ANCHORS[pid]
    xL = cx - 3
    xR = cx + 3  # 7px face: xL..xR

    # Clean face skin canvas (y=ey..ey+2) — leaves bangs at y <= ey-1 intact!
    for y in range(ey, ey + 2):
        for x in range(xL, xR + 1):
            arr[y, x] = SKIN_LIGHT
    for x in range(xL + 1, xR):
        arr[ey + 2, x] = SKIN_LIGHT
    arr[ey + 2, xL] = SKIN_SHADE
    arr[ey + 2, xR] = SKIN_SHADE
    # Clean bottom jaw outline row if needed on 3/4 right faces
    if pid in ("c3", "c4", "c5"):
        arr[ey,     xR + 1] = LASH_DARK
        arr[ey + 1, xR + 1] = LASH_DARK

    # Clean wispy center-parted silver bangs directly above eyes (y=ey-1)
    for x in range(xL + 1, xR):
        arr[ey - 1, x] = HAIR_BANG

    if blink:
        lash = LASH_DARK if pid == "c4" else LASH_SOFT
        arr[ey + 1, xL] = lash
        arr[ey + 1, xL + 1] = lash
        arr[ey + 1, xR - 1] = lash
        arr[ey + 1, xR] = lash
        if pid in ("c1", "c2", "c3", "c5"):
            arr[ey + 2, xL] = BLUSH
            arr[ey + 2, xR] = BLUSH
        if pid == "c5":
            arr[ey + 2, cx] = SMILE_OPEN
        elif pid in ("c1", "c2"):
            arr[ey + 2, cx] = SMILE_SOFT
        return Image.fromarray(arr, "RGBA")

    if pid == "c1":
        # 1번: 컨셉아트 정석 온화한 미소 (부드러운 둥근 속눈썹 + 깊은 사파이어 + 금빛 별점 + 작은 미소)
        arr[ey - 1, xL + 1] = LASH_SOFT
        arr[ey - 1, xR - 1] = LASH_SOFT
        # Left eye (2x2: outer sclera + deep sapphire, lower bright sapphire + warm star glint)
        arr[ey,     xL]     = SCLERA
        arr[ey,     xL + 1] = EYE_DEEP
        arr[ey + 1, xL]     = EYE_BRIGHT
        arr[ey + 1, xL + 1] = EYE_STAR
        # Right eye (symmetric)
        arr[ey,     xR - 1] = EYE_DEEP
        arr[ey,     xR]     = SCLERA
        arr[ey + 1, xR - 1] = EYE_STAR
        arr[ey + 1, xR]     = EYE_BRIGHT
        # Rosy cheek blush + tiny serene smile
        arr[ey + 2, xL]     = BLUSH
        arr[ey + 2, xR]     = BLUSH
        arr[ey + 2, cx]     = SMILE_SOFT

    elif pid == "c2":
        # 2번: 별빛 눈망울 특화 (01_guardian.png 금빛 별동공 극대화 + 사랑스러운 치비 표정)
        arr[ey - 1, xL]     = LASH_SOFT
        arr[ey - 1, xL + 1] = LASH_SOFT
        arr[ey - 1, xR - 1] = LASH_SOFT
        arr[ey - 1, xR]     = LASH_SOFT
        # Luminous starry sapphire eyes (deep navy top + golden star sparkle + glowing azure)
        arr[ey,     xL]     = EYE_DEEP
        arr[ey,     xL + 1] = EYE_STAR
        arr[ey + 1, xL]     = EYE_BRIGHT
        arr[ey + 1, xL + 1] = EYE_MID
        arr[ey,     xR - 1] = EYE_STAR
        arr[ey,     xR]     = EYE_DEEP
        arr[ey + 1, xR - 1] = EYE_MID
        arr[ey + 1, xR]     = EYE_BRIGHT
        arr[ey + 2, xL]     = BLUSH
        arr[ey + 2, xR]     = BLUSH
        arr[ey + 2, cx]     = SMILE_SOFT

    elif pid == "c3":
        # 3번: 3/4 우측 응시 · 달리기 5번 100% 직결 (흰자 좌측 통일 + 사파이어 + 볼터치)
        arr[ey - 1, xL + 1] = LASH_SOFT
        arr[ey - 1, xR - 1] = LASH_SOFT
        # Left eye (left sclera + vivid sapphire) -> looking right!
        arr[ey,     xL]     = SCLERA
        arr[ey + 1, xL]     = SCLERA
        arr[ey,     xL + 1] = EYE_DEEP
        arr[ey + 1, xL + 1] = EYE_BRIGHT
        # Right eye (vivid sapphire + subtle outer sclera glint -> exact Run 5번 formula!)
        arr[ey,     xR - 1] = EYE_DEEP
        arr[ey + 1, xR - 1] = EYE_BRIGHT
        arr[ey,     xR]     = SCLERA
        arr[ey + 2, xL]     = BLUSH
        arr[ey + 2, xR - 1] = BLUSH

    elif pid == "c4":
        # 4번: 차분·고귀한 보스전 성기사 (절제된 4-C 다크 속눈썹 + 침착한 딥 사파이어 시선)
        arr[ey - 1, xL]     = LASH_DARK
        arr[ey - 1, xL + 1] = LASH_DARK
        arr[ey - 1, xR - 1] = LASH_DARK
        arr[ey - 1, xR]     = LASH_DARK
        # Composed 1x2 deep-to-royal sapphire eyes with subtle eye-corner shading (no pink blush)
        arr[ey,     xL + 1] = EYE_DEEP
        arr[ey + 1, xL + 1] = EYE_MID
        arr[ey,     xR - 1] = EYE_DEEP
        arr[ey + 1, xR - 1] = EYE_MID
        arr[ey,     xL]     = SKIN_SHADE
        arr[ey,     xR]     = SKIN_SHADE

    elif pid == "c5":
        # 5번: 생기발랄 환한 미소 (반짝이는 흰 하이라이트 눈 + 환하게 웃는 입매 + 볼터치)
        arr[ey - 1, xL + 1] = LASH_SOFT
        arr[ey - 1, xR - 1] = LASH_SOFT
        # Sparkling bright anime eyes
        arr[ey,     xL]     = EYE_GLINT
        arr[ey,     xL + 1] = EYE_DEEP
        arr[ey + 1, xL]     = EYE_BRIGHT
        arr[ey + 1, xL + 1] = EYE_MID
        arr[ey,     xR - 1] = EYE_GLINT
        arr[ey,     xR]     = EYE_DEEP
        arr[ey + 1, xR - 1] = EYE_BRIGHT
        arr[ey + 1, xR]     = EYE_MID
        # Rosy blush + cheerful open smile!
        arr[ey + 2, xL]     = BLUSH
        arr[ey + 2, xR]     = BLUSH
        arr[ey + 2, cx]     = SMILE_OPEN

    return Image.fromarray(arr, "RGBA")


def build_4f_idle_from_base(base_im, pid):
    """Build smooth 4F Idle (F0 neutral, F1 gentle 1px exhale bob, F2 neutral, F3 blink)."""
    f0 = refine_concept_face(base_im, pid, blink=False)
    f3 = refine_concept_face(base_im, pid, blink=True)

    # F1: shift upper body (y < 52) down by 1px cleanly while keeping boots firmly grounded!
    arr = np.array(f0.convert("RGBA"))
    f1_arr = np.zeros_like(arr)
    f1_arr[52:, :] = arr[52:, :]  # grounded legs/boots stay locked on ground!
    upper = arr[:53, :]
    mask = upper[:, :, 3] >= 128
    f1_arr[1:54, :][mask] = upper[mask]
    # Seal any exposed bright seam with 1px dark outline
    a = f1_arr[:, :, 3] >= 128
    lum = 0.3 * f1_arr[:, :, 0] + 0.59 * f1_arr[:, :, 1] + 0.11 * f1_arr[:, :, 2]
    pb = np.pad(a & (lum > 76), 1, constant_values=False)
    adj_b = pb[:-2, 1:-1] | pb[2:, 1:-1] | pb[1:-1, :-2] | pb[1:-1, 2:]
    f1_arr[(~a) & adj_b] = (*COL_OUT, 255)
    f1 = Image.fromarray(f1_arr, "RGBA")

    return [f0, f1, f0.copy(), f3]


def make_strip(frames):
    s = Image.new("RGBA", (CANVAS * len(frames), CANVAS), (0, 0, 0, 0))
    for i, im in enumerate(frames):
        s.paste(im, (i * CANVAS, 0))
    return s


def img_to_webp_b64(im):
    buf = io.BytesIO()
    im.save(buf, format="WEBP", lossless=True, quality=100, method=6)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def build_comparison_sheet(variants, run_f0_ref, concept_im):
    pad = 16
    left_w = 292
    box = 160
    gap = 10
    header_h = 124
    row_h = 176
    W = pad * 2 + left_w + 5 * box + 4 * gap
    H = header_h + len(variants) * row_h + pad

    sheet = Image.new("RGBA", (W, H), (20, 18, 26, 255))
    dr = ImageDraw.Draw(sheet)
    f_title = get_font(22, bold=True)
    f_sub = get_font(13, bold=False)
    f_nm = get_font(15, bold=True)
    f_sm = get_font(12, bold=False)

    # Paste official concept art face thumbnail cleanly in header!
    ca_w, ca_h = concept_im.size
    ca_face = concept_im.crop((int(ca_w * 0.34), int(ca_h * 0.04), int(ca_w * 0.68), int(ca_h * 0.27))).resize((84, 84), Image.Resampling.LANCZOS)
    dr.rounded_rectangle([pad, 12, pad + 88, 100], radius=8, fill=(36, 46, 78, 255), outline=(230, 190, 88, 255), width=2)
    sheet.paste(ca_face, (pad + 2, 14))

    dr.text((pad + 102, 16), "ASTELLA — 공식 컨셉아트(01_guardian) 기반 3번 수호기사 대기(Idle) 5종 시안", fill=(246, 238, 217, 255), font=f_title)
    dr.text((pad + 102, 48), "공식 일러스트의 별빛 사파이어 눈·온화한 미소·리본 방향을 35px 도트에 반영 (NB3 신규 생성 + Zero-Blur 추출 + 눈 픽셀 고정)", fill=(182, 176, 198, 255), font=f_sub)
    dr.text((pad + 102, 70), "우측 [달리기 5번]과 나란히 비교해, 달리다 멈췄을 때 가장 자연스러운 대기 시안을 선택하세요!", fill=(130, 224, 192, 255), font=f_sub)

    headers = ["대기 얼굴 8× 확대", "[비교] 달리기 5번 8×", "대기 Idle F0 (4×)", "대기 깜빡임 F3 (4×)", "달리기 F0 연결 (4×)"]
    for ci, ch in enumerate(headers):
        cx = pad + left_w + ci * (box + gap)
        col = (120, 224, 184, 255) if ci in (1, 4) else (230, 198, 120, 255)
        dr.text((cx + 6, header_h - 20), ch, fill=col, font=f_sm)

    run_face_8x = run_f0_ref.crop((25, 25, 45, 45)).resize((box, box), Image.Resampling.NEAREST)
    run_body_4x = run_f0_ref.crop((12, 22, 52, 62)).resize((box, box), Image.Resampling.NEAREST)

    for idx, v in enumerate(variants):
        ry = header_h + idx * row_h
        dr.rounded_rectangle([pad, ry, W - pad, ry + row_h - 10], radius=10, fill=(31, 29, 40, 255), outline=(68, 62, 86, 255))
        ix = pad + 12
        dr.rounded_rectangle([ix, ry + 12, ix + 68, ry + 36], radius=6, fill=v["accent"])
        dr.text((ix + 10, ry + 15), v["code"], fill=(20, 18, 26, 255), font=f_nm)
        dr.text((ix, ry + 44), v["title"], fill=(246, 238, 217, 255), font=f_nm)
        dr.text((ix, ry + 68), v["spec"], fill=(230, 198, 120, 255), font=f_sm)
        for li, line in enumerate(v["desc"]):
            dr.text((ix, ry + 94 + li * 19), line, fill=(206, 202, 220, 255), font=f_sm)

        fcx, ey = CONCEPT_FACE_ANCHORS[v["id"]]
        idle_face_8x = v["idle_4f"][0].crop((fcx - 10, ey - 10, fcx + 10, ey + 10)).resize((box, box), Image.Resampling.NEAREST)

        cells = [
            (idle_face_8x, False),
            (run_face_8x, True),
            (v["idle_4f"][0].crop((12, 22, 52, 62)).resize((box, box), Image.Resampling.NEAREST), False),
            (v["idle_4f"][3].crop((12, 22, 52, 62)).resize((box, box), Image.Resampling.NEAREST), False),
            (run_body_4x, True),
        ]
        for ci, (cim, is_run_ref) in enumerate(cells):
            bx = pad + left_w + ci * (box + gap)
            by = ry + 3
            bg = (34, 46, 48, 255) if is_run_ref else (40, 38, 50, 255)
            oc = (82, 152, 134, 255) if is_run_ref else (68, 62, 86, 255)
            dr.rounded_rectangle([bx, by, bx + box, by + box], radius=6, fill=bg, outline=oc)
            if ci >= 2:
                dr.line([(bx + 10, by + 152), (bx + box - 10, by + 152)], fill=(80, 74, 102, 255))
            sheet.alpha_composite(cim, (bx, by))

    out_path = os.path.join(OUT_DIR, "Preview-GuardianC-ConceptIdle-5.png")
    sheet.save(out_path, "PNG")
    return out_path


def build_html_viewer(variants, run_master, boss_s1):
    run_front2 = run_master.crop((0, 0, CANVAS * 6, CANVAS * 2))
    v_data = []
    for v in variants:
        idle_2dir = Image.new("RGBA", (CANVAS * 4, CANVAS * 2), (0, 0, 0, 0))
        for fi in range(4):
            idle_2dir.paste(v["idle_4f"][fi], (fi * CANVAS, 0))
            idle_2dir.paste(ImageOps.mirror(v["idle_4f"][fi]), (fi * CANVAS, CANVAS))
        v_data.append({
            "id": v["id"],
            "code": v["code"],
            "title": v["title"],
            "spec": v["spec"],
            "desc": " ".join(v["desc"]),
            "idleSrc": img_to_webp_b64(idle_2dir),
        })

    bb = boss_s1.getbbox()
    payload = {
        "variants": v_data,
        "runSrc": img_to_webp_b64(run_front2),
        "boss": {
            "w": boss_s1.width,
            "h": boss_s1.height,
            "footY": bb[3] if bb else boss_s1.height,
            "src": img_to_webp_b64(boss_s1),
        },
    }
    data_json = json.dumps(payload, ensure_ascii=False)

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Astella — 컨셉아트 기반 3번 수호기사 대기(Idle) 5종 실시간 비교 뷰어</title>
<style>
  :root {{
    --bg: #14131b; --panel: #1e1c28; --panel2: #272434;
    --border: #3c374e; --gold: #e6be58; --ivory: #f6eed9; --muted: #a6a0bc;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; padding: 18px;
    background: var(--bg); color: var(--ivory);
    font-family: "Malgun Gothic", "Segoe UI", sans-serif;
  }}
  .wrap {{ max-width: 1120px; margin: 0 auto; }}
  h1 {{ margin: 0 0 6px; font-size: 20px; }}
  .sub {{ margin: 0 0 14px; font-size: 13px; color: var(--muted); }}
  .card {{
    background: var(--panel); border: 1px solid var(--border);
    border-radius: 10px; padding: 12px; margin-bottom: 14px;
  }}
  .controls {{ display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-bottom: 10px; }}
  .btn {{
    background: var(--panel2); color: var(--ivory); border: 1px solid var(--border);
    border-radius: 6px; padding: 5px 10px; font-size: 12px; cursor: pointer;
  }}
  .btn.active {{ border-color: var(--gold); color: var(--gold); background: #312c42; }}
  .grid5 {{ display: grid; grid-template-columns: repeat(5, 1fr); gap: 10px; }}
  @media (max-width: 900px) {{ .grid5 {{ grid-template-columns: repeat(2, 1fr); }} }}
  .vcard {{
    background: var(--panel2); border: 2px solid var(--border); border-radius: 8px;
    padding: 8px; text-align: center; cursor: pointer;
  }}
  .vcard.active {{ border-color: var(--gold); background: #302b40; }}
  .vcard .tag {{ display: inline-block; font-size: 11px; font-weight: 700; padding: 1px 7px; border-radius: 99px; background: var(--gold); color: #191620; margin-bottom: 4px; }}
  .vcard .ttl {{ font-size: 13px; font-weight: 700; margin-bottom: 2px; }}
  .vcard .sp {{ font-size: 11px; color: var(--muted); margin-bottom: 6px; }}
  canvas {{ image-rendering: pixelated; display: block; margin: 0 auto; max-width: 100%; height: auto; }}
  .stage {{ border: 1px solid var(--border); border-radius: 8px; overflow: hidden; background: #181622; }}
  .info {{ margin-top: 8px; font-size: 12px; color: #d6d0e8; }}
  .kbd {{
    display: inline-block; padding: 1px 6px; border-radius: 4px;
    background: #312d42; border: 1px solid #524b6b; font-size: 11px; color: var(--gold);
  }}
</style>
</head>
<body>
<div class="wrap">
  <h1>Astella — 공식 컨셉아트 기반 3번 수호기사 대기(Idle) 5종 실시간 비교 뷰어</h1>
  <p class="sub">공식 일러스트(별빛 사파이어 눈·온화한 미소·리본 방향)를 반영한 5가지 대기 시안을 비교하고, 하단에서 <strong>달리기 5번 ↔ 대기 전환</strong>을 자동 반복 또는 <span class="kbd">A</span><span class="kbd">D</span>/<span class="kbd">←</span><span class="kbd">→</span> 키로 직접 테스트하세요.</p>

  <div class="card">
    <div class="controls">
      <button class="btn active" id="modeAuto">자동 전환 (달리기 ↔ 멈춤)</button>
      <button class="btn" id="modeIdle">대기만 보기</button>
      <button class="btn" id="modeKey">키보드 직접 조작 (A/D)</button>
      <button class="btn" id="flipBtn">방향: FR 정면-우 →</button>
      <button class="btn active" data-z="4">4x 전신</button>
      <button class="btn" data-z="6">6x 얼굴</button>
    </div>
    <div class="grid5" id="grid5"></div>
  </div>

  <div class="card">
    <div class="stage">
      <canvas id="arena" width="900" height="270"></canvas>
    </div>
    <div class="info" id="infoBar"></div>
  </div>
</div>

<script>
const DATA = {data_json};
const state = {{
  sel: 0, mode: "auto", flip: 0, cardZoom: 4,
  t: 0, runFrame: 0, idleFrame: 0, px: 88, scroll: 0, moving: false,
}};
const keys = {{}};
const idleImgs = {{}};
let runImg = null, bossImg = null;
let lastTs = 0, runAcc = 0, idleAcc = 0;

function loadImg(src) {{
  return new Promise((res) => {{ const im = new Image(); im.onload = () => res(im); im.src = src; }});
}}

function buildCards() {{
  const g = document.getElementById("grid5");
  g.innerHTML = "";
  DATA.variants.forEach((v, i) => {{
    const div = document.createElement("div");
    div.className = "vcard" + (i === state.sel ? " active" : "");
    div.innerHTML =
      '<div class="tag">' + v.code + '</div>' +
      '<div class="ttl">' + v.title + '</div>' +
      '<div class="sp">' + v.spec + '</div>' +
      '<canvas id="vc_' + i + '" width="168" height="168"></canvas>';
    div.onclick = () => {{ state.sel = i; buildCards(); render(); }};
    g.appendChild(div);
  }});
}}

function drawStone(ctx, w, h, z) {{
  const wallH = Math.floor(h * 0.28 / z) * z;
  ctx.fillStyle = "#1c1a26"; ctx.fillRect(0, 0, w, wallH);
  ctx.fillStyle = "#3a3546"; ctx.fillRect(0, wallH - 2 * z, w, 2 * z);
  const ts = 16 * z;
  const sx = (((Math.round(state.scroll) * z) % ts) + ts) % ts;
  for (let gy = 0, y = wallH; y < h; gy++, y += ts) {{
    const xOff = ((gy % 2) ? (ts / 2) : 0) + sx;
    for (let gx = -2, x = -xOff; x < w + ts * 2; gx++, x += ts) {{
      const v = ((Math.abs(gx) * 7 + gy * 13) % 7) - 3;
      ctx.fillStyle = "rgb(" + (46 + v) + "," + (43 + v) + "," + (54 + v) + ")";
      ctx.fillRect(x, y, ts, ts);
      ctx.fillStyle = "#1f1d28";
      ctx.fillRect(x, y + ts - z, ts, z);
      ctx.fillRect(x + ts - z, y, z, ts);
    }}
  }}
}}

function update(dt) {{
  state.t += dt;
  idleAcc += dt;
  const idleDur = [0.65, 0.45, 0.70, 0.14][state.idleFrame];
  if (idleAcc >= idleDur) {{ idleAcc = 0; state.idleFrame = (state.idleFrame + 1) % 4; }}

  if (state.mode === "auto") {{
    state.moving = (state.t % 3.3) < 1.5;
    if (state.moving) state.scroll += (state.flip ? -1 : 1) * 64 * dt;
  }} else if (state.mode === "idle") {{
    state.moving = false;
  }} else {{
    let vx = 0;
    if (keys["KeyA"] || keys["ArrowLeft"]) vx -= 1;
    if (keys["KeyD"] || keys["ArrowRight"]) vx += 1;
    state.moving = (vx !== 0);
    if (vx !== 0) {{
      state.flip = (vx < 0) ? 1 : 0;
      state.px = Math.max(24, Math.min(170, state.px + vx * 68 * dt));
    }}
  }}
  if (state.moving) {{
    runAcc += dt * 11;
    if (runAcc >= 1) {{ state.runFrame = (state.runFrame + Math.floor(runAcc)) % 6; runAcc %= 1; }}
  }}
}}

function render() {{
  DATA.variants.forEach((v, i) => {{
    const c = document.getElementById("vc_" + i);
    if (!c) return;
    const ctx = c.getContext("2d");
    ctx.imageSmoothingEnabled = false;
    ctx.fillStyle = "#242131"; ctx.fillRect(0, 0, c.width, c.height);
    const im = idleImgs[v.id];
    if (!im) return;
    const f = state.idleFrame;
    if (state.cardZoom === 6) {{
      const sx = f * 64 + (state.flip ? 20 : 22);
      ctx.drawImage(im, sx, state.flip * 64 + 22, 22, 22, 18, 18, 132, 132);
    }} else {{
      ctx.strokeStyle = "#524a6a";
      ctx.beginPath(); ctx.moveTo(16, 152); ctx.lineTo(152, 152); ctx.stroke();
      ctx.drawImage(im, f * 64 + 12, state.flip * 64 + 22, 40, 40, 4, 0, 160, 160);
    }}
  }});

  const ac = document.getElementById("arena");
  const actx = ac.getContext("2d");
  actx.imageSmoothingEnabled = false;
  const z = 3;
  drawStone(actx, ac.width, ac.height, z);
  const gy = 234;
  const selV = DATA.variants[state.sel];

  if (bossImg) {{
    const bx = 610;
    actx.save();
    actx.translate(bx + (DATA.boss.w * z) / 2, gy - DATA.boss.footY * z);
    actx.scale(-1, 1);
    actx.drawImage(bossImg, 0, 0, DATA.boss.w, DATA.boss.h, 0, 0, DATA.boss.w * z, DATA.boss.h * z);
    actx.restore();
  }}

  const hpx = (state.mode === "key") ? Math.round(state.px) : 96;
  actx.fillStyle = "rgba(10,8,16,0.45)";
  actx.beginPath(); actx.ellipse(hpx * z, gy, 28, 9, 0, 0, Math.PI * 2); actx.fill();
  if (state.moving && runImg) {{
    actx.drawImage(runImg, state.runFrame * 64, state.flip * 64, 64, 64, (hpx - 32) * z, gy - 60 * z, 64 * z, 64 * z);
  }} else if (idleImgs[selV.id]) {{
    actx.drawImage(idleImgs[selV.id], state.idleFrame * 64, state.flip * 64, 64, 64, (hpx - 32) * z, gy - 60 * z, 64 * z, 64 * z);
  }}

  actx.fillStyle = "rgba(18,16,24,0.80)";
  actx.fillRect(10, 10, 490, 26);
  actx.fillStyle = state.moving ? "#7be0c0" : "#e6be58";
  actx.font = "12px 'Malgun Gothic', sans-serif";
  actx.fillText(
    (state.moving ? "[달리기 5번]" : "[대기 " + selV.code + " · " + selV.title + "]") + "   |   컨셉아트 기반 대기 vs S1 노멀 보스 [3x]",
    18, 27
  );
  document.getElementById("infoBar").innerHTML =
    "<strong>" + selV.code + " · " + selV.title + "</strong> (" + selV.spec + ") — " + selV.desc;
}}

function loop(ts) {{
  if (!lastTs) lastTs = ts;
  const dt = Math.min(0.05, (ts - lastTs) / 1000);
  lastTs = ts;
  update(dt);
  render();
  requestAnimationFrame(loop);
}}

function setMode(m) {{
  state.mode = m;
  ["modeAuto", "modeIdle", "modeKey"].forEach((id) => document.getElementById(id).classList.remove("active"));
  document.getElementById(m === "auto" ? "modeAuto" : (m === "idle" ? "modeIdle" : "modeKey")).classList.add("active");
}}
document.getElementById("modeAuto").onclick = () => setMode("auto");
document.getElementById("modeIdle").onclick = () => setMode("idle");
document.getElementById("modeKey").onclick = () => setMode("key");
document.getElementById("flipBtn").onclick = (e) => {{
  state.flip = state.flip ? 0 : 1;
  e.target.textContent = state.flip ? "방향: ← FL 정면-좌" : "방향: FR 정면-우 →";
}};
document.querySelectorAll("[data-z]").forEach((b) => {{
  b.onclick = () => {{
    state.cardZoom = Number(b.dataset.z);
    document.querySelectorAll("[data-z]").forEach((x) => x.classList.remove("active"));
    b.classList.add("active");
  }};
}});
window.addEventListener("keydown", (e) => {{
  if (["KeyA","KeyD","ArrowLeft","ArrowRight"].includes(e.code)) {{
    keys[e.code] = true; setMode("key"); e.preventDefault();
  }}
}});
window.addEventListener("keyup", (e) => {{ keys[e.code] = false; }});

async function boot() {{
  bossImg = await loadImg(DATA.boss.src);
  runImg = await loadImg(DATA.runSrc);
  await Promise.all(DATA.variants.map(async (v) => {{ idleImgs[v.id] = await loadImg(v.idleSrc); }}));
  buildCards();
  requestAnimationFrame(loop);
}}
boot();
</script>
</body>
</html>
"""
    html_path = os.path.join(OUT_DIR, "index.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html)
    return html_path


def main():
    os.makedirs(RAW_DIR, exist_ok=True)
    shutil.copy2(RAW_SRC, os.path.join(RAW_DIR, "guardian_c_concept_idle_5_raw.jpg"))

    arr = np.array(Image.open(RAW_SRC).convert("RGB"))
    h, w, _ = arr.shape
    bg_rgb = np.median(arr[:20, :20].reshape(-1, 3), axis=0).astype(np.float32)
    rough = np.abs(arr.astype(np.float32) - bg_rgb).sum(axis=2) > 36
    col_has = rough.any(axis=0)
    spans = []
    in_s = False
    for x in range(w):
        if col_has[x] and not in_s:
            s0 = x; in_s = True
        elif not col_has[x] and in_s:
            if x - s0 > 20: spans.append((s0, x))
            in_s = False
    if in_s and w - s0 > 20:
        spans.append((s0, w))
    assert len(spans) == 5, f"Expected 5 sprites, found {len(spans)}"

    raw_items = []
    bottoms = []
    heights = []
    for x0, x1 in spans:
        px0, px1 = max(0, x0 - 4), min(w, x1 + 4)
        ys = np.where(rough[:, px0:px1].any(axis=1))[0]
        py0, py1 = max(0, int(ys.min()) - 4), min(h, int(ys.max()) + 5)
        rgba = prune_small_components(remove_bg_rgba(arr[py0:py1, px0:px1], bg_rgb), min_pixels=20)
        fys, _ = np.where(rgba[:, :, 3] >= 128)
        bottoms.append(py0 + int(fys.max()))
        heights.append(int(fys.max() - fys.min() + 1))
        raw_items.append((rgba, py0))

    common_ground = int(max(bottoms))
    scale = 35.0 / float(np.mean(heights))

    specs = [
        dict(
            id="c1", folder="concept_01_gentle_smile", code="시안 1",
            title="컨셉아트 정석 미소",
            spec="정면 스탠스 · 사파이어+별빛 · 미소",
            accent=(230, 190, 88, 255),
            desc=["공식 일러스트 정면 스탠스·온화한 미소 직결.", "사파이어 눈 안쪽 금빛 별빛 점과 부드러운", "앞머리·양옆 웨이브 은발이 가장 균형 잡힙니다."],
        ),
        dict(
            id="c2", folder="concept_02_starry_eyes", code="시안 2",
            title="별빛 눈망울 (일러스트 직결)",
            spec="2×2 금빛 별동공 · 단정한 수호 자세",
            accent=(114, 186, 246, 255),
            desc=["01_guardian.png의 시그니처 금빛 별동공을", "가장 또렷하게 살린 사랑스러운 치비 대기.", "발을 모은 단정한 수호기사 실루엣이 특징."],
        ),
        dict(
            id="c3", folder="concept_03_run_synced_34", code="시안 3",
            title="3/4 우측 응시 (달리기 5번 직결)",
            spec="3/4 자세 · 달리기 5번 눈 100% 통일",
            accent=(146, 216, 154, 255),
            desc=["달리기 5번과 리본·머리결·3/4 시선이 완전 일치.", "달리다 멈출 때 얼굴·자세 전환 이질감이", "전혀 없는 가장 매끄러운 인게임 연결형."],
        ),
        dict(
            id="c4", folder="concept_04_calm_paladin", code="시안 4",
            title="차분·고귀한 성기사",
            spec="3/4 전투 자세 · 4-C 절제된 눈매",
            accent=(214, 146, 176, 255),
            desc=["볼터치·과한 반짝임을 절제한 진중한 표정.", "거대한 4-C 보스 앞에 선 성기사의 침착함과", "고딕 다크판타지 분위기에 가장 잘 어울립니다."],
        ),
        dict(
            id="c5", folder="concept_05_cheerful_ready", code="시안 5",
            title="생기발랄 환한 미소",
            spec="활짝 웃는 입매 · 반짝 눈 · 활기 자세",
            accent=(244, 176, 152, 255),
            desc=["활짝 웃는 밝은 미소와 반짝이는 큰 눈,", "역동적으로 흩날리는 은발·전투 준비 보폭으로", "가장 생동감 넘치는 주인공 느낌을 줍니다."],
        ),
    ]

    variants = []
    for sp, (rgba, py0) in zip(specs, raw_items):
        base64_im = sample_native_and_reduce(rgba, common_ground - py0, scale)
        idle_4f = build_4f_idle_from_base(base64_im, sp["id"])
        vdir = os.path.join(OUT_DIR, sp["folder"])
        os.makedirs(vdir, exist_ok=True)
        idle_4f[0].save(os.path.join(vdir, f"guardian_c_{sp['id']}_idle_fr.png"), "PNG")
        make_strip(idle_4f).save(os.path.join(vdir, f"guardian_c_{sp['id']}_idle_fr_4f.png"), "PNG")
        make_strip([ImageOps.mirror(im) for im in idle_4f]).save(os.path.join(vdir, f"guardian_c_{sp['id']}_idle_fl_4f.png"), "PNG")
        variants.append({**sp, "idle_4f": idle_4f})
        bb = idle_4f[0].getbbox()
        print(f"  {sp['code']} ({sp['id']}): bbox={bb} h={bb[3]-bb[1]} face={detect_face_anchor(base64_im)}")

    run_master = Image.open(RUN_MASTER).convert("RGBA")
    run_f0_ref = run_master.crop((0, 0, CANVAS, CANVAS))
    concept_im = Image.open(CONCEPT_ART).convert("RGBA")
    boss_s1 = Image.open(BOSS_S1).convert("RGBA")

    sheet_path = build_comparison_sheet(variants, run_f0_ref, concept_im)
    html_path = build_html_viewer(variants, run_master, boss_s1)
    kb = os.path.getsize(html_path) / 1024.0

    print("\n=== BUILD COMPLETE ===")
    print(f"  Preview Sheet: {sheet_path}")
    print(f"  Live Viewer:   {html_path} ({kb:.1f} KB)")


if __name__ == "__main__":
    main()
