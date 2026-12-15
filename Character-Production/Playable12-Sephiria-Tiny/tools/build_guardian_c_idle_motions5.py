# -*- coding: utf-8 -*-
"""
Extract & build 5 distinct, genuinely animated 6-Frame Standing Idle Motion Proposals
(시안 1~5) for Proposal C ("3번 수호기사" · 35px on 64x64 RGBA) from NB3 1x6 strips.

Key precision features:
- Minimum-ink valley splitting around 6 even slots -> exact 6 clean frames even when
  sword tips come close to neighboring shields
- Unified scale anchored strictly to common GROUND_Y -> FOOT_Y=60 AND horizontal X
  anchored to planted foot center -> ZERO foot sliding on the stone floor!
- Zero-Blur 2x2 feature-preserving decimation + 22-color 4-C palette lock
- Pixel-locked 5번 sapphire+sclera+blush eyes tracking each frame's exact head bounce Y
  (zero eye break/flicker, unified closed-smile expression across all 30 frames!)
- Outputs under Animations/IdleMotions5/:
    Raw/ (all 5 original NB3 1x6 JPGs)
    motion_01_wind_breath/ ... motion_05_tank_guard/ (6F FR & FL strips)
    Preview-GuardianC-IdleMotions-5.png (5 rows x 6 frames at 3x NEAREST)
    index.html (< 95 KB lossless WebP live 5-way animated Idle + Boss Arena Run<->Idle viewer!)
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
OUT_DIR = os.path.join(ANIM_DIR, "IdleMotions5")
RAW_DIR = os.path.join(OUT_DIR, "Raw")

BRAIN_DIR = r"C:\Users\godki\.gemini\antigravity-cli\brain\678d6bb0-46de-46ad-af14-e94c13850cf6"
RAW_SOURCES = {
    "m1": os.path.join(BRAIN_DIR, "guardian_c_idle_p1_wind_6f_v3_1797338050977.jpg"),
    "m2": os.path.join(BRAIN_DIR, "guardian_c_idle_p2_shield_bounce_6f_v3_1797338219815.jpg"),
    "m3": os.path.join(BRAIN_DIR, "guardian_c_idle_p3_paladin_majesty_6f_1797338282815.jpg"),
    "m4": os.path.join(BRAIN_DIR, "guardian_c_idle_p4_rhythm_sway_6f_v2_1797338401193.jpg"),
    "m5": os.path.join(BRAIN_DIR, "guardian_c_idle_proposal5_6f_v3_1797338523665.jpg"),
}

RUN_MASTER = os.path.join(ANIM_DIR, "Run", "guardian_c_run_4dir_6f_sheet.png")
BOSS_S1 = os.path.join(BOSS_ROOT, r"Stage1-Guardian-Sephiria\01_normal\Native-96px\01_normal_front_right.png")
BOSS_S5 = os.path.join(BOSS_ROOT, r"Stage5-Justitia-Sephiria\01_normal\Native-96px\s5_justitia_normal_front_right.png")
BOSS_H1 = os.path.join(BOSS_ROOT, r"Stage1-Guardian-Sephiria\02_hard_gargoyle\Native-128px\02_hard_gargoyle_front_right.png")

CANVAS = 64
FOOT_Y = 60
COL_OUT = (33, 27, 43)

# Same crisp 22-color 4-C pixel-art palette as Run 6F (100% seamless transition!)
PALETTE_4C = [
    (33, 27, 43,    4),   # #211b29 dark-plum 1px outline
    (56, 46, 62,    3),   # charcoal-plum internal seam
    (34, 72, 148,  10),   # deep sapphire eye
    (68, 120, 204,  9),   # bright sapphire eye
    (28, 42, 78,    7),   # deep midnight navy
    (44, 64, 110,   6),   # royal navy mid
    (72, 96, 148,   5),   # royal navy highlight
    (118, 82, 40,   5),   # dark bronze shadow
    (168, 122, 48,  7),   # antique brass
    (216, 168, 66,  9),   # burnished antique gold
    (246, 214, 118, 9),   # bright gold glint
    (214, 172, 146, 4),   # skin shadow
    (248, 222, 198, 6),   # warm face skin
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

# Locked 5번 eye colors (exact match with Run 6F!)
LASH_DARK  = (33, 27, 43, 255)
LASH_SOFT  = (58, 44, 72, 255)
EYE_TOP    = (24, 46, 112, 255)
EYE_BOT    = (76, 148, 242, 255)
SCLERA     = (250, 248, 244, 255)
SKIN_LIGHT = (248, 222, 198, 255)
SKIN_SHADE = (224, 184, 158, 255)
BLUSH      = (240, 174, 162, 255)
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


def find_6_slots_by_valley(mask):
    """Find 5 minimum-ink vertical cuts dividing a 1x6 strip cleanly into 6 frames."""
    h, w = mask.shape
    col_sum = mask.sum(axis=0)
    cuts = [0]
    step = w / 6.0
    for k in range(1, 6):
        approx = int(round(k * step))
        lo = max(1, approx - 28)
        hi = min(w - 1, approx + 28)
        # Prefer zero-ink center if multiple zeros exist
        seg = col_sum[lo:hi]
        min_v = seg.min()
        idxs = np.where(seg == min_v)[0]
        cut = lo + int(idxs[len(idxs) // 2])
        cuts.append(cut)
    cuts.append(w)
    spans = []
    for i in range(6):
        c0, c1 = cuts[i], cuts[i + 1]
        sub_cols = np.where(col_sum[c0:c1] > 0)[0]
        if len(sub_cols) > 0:
            spans.append((c0 + int(sub_cols[0]), c0 + int(sub_cols[-1]) + 1))
        else:
            spans.append((c0, c1))
    return spans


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


def sample_native_and_reduce_grounded(rgba_raw, ground_y_raw, target_scale):
    """
    Zero-Blur 2x2 pixel-art reduction anchored strictly to planted boots (bottom 14%)
    and common ground_y -> FOOT_Y=60 so boots NEVER slide during standing idle!
    """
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
    # Lock X strictly to planted boots (bottom 4 rows of sprite!) so feet NEVER slide on the stone floor!
    foot_xs = xs[ys >= y_bot - 3]
    foot_cx = 0.5 * (float(foot_xs.min()) + float(foot_xs.max())) if len(foot_xs) > 0 else (tw / 2.0)

    oy = FOOT_Y - int(round(ground_y_raw * target_scale))
    ox = int(round((CANVAS / 2.0) - foot_cx))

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


def lock_5_eyes_on_idle_frame(im, fixed_cx=None):
    """
    Stamp rock-solid 5번 sapphire+sclera+blush eyes cleanly tracking each frame's
    exact vertical crown bounce (y_top + 10) with a locked horizontal face center cx
    so eyes NEVER jitter sideways across the 6-frame loop!
    """
    arr = np.array(im.convert("RGBA"))
    ys, _ = np.where(arr[:, :, 3] >= 128)
    y_top = int(ys.min())
    ey = y_top + 10
    cx = fixed_cx if fixed_cx is not None else 34
    xL = cx - 3
    xR = cx + 3  # 7px face: xL..xR

    # Clean warm skin canvas (unifies F6 open mouth on P1 cleanly too!)
    for y in range(ey, ey + 2):
        for x in range(xL, xR + 1):
            arr[y, x] = SKIN_LIGHT
    for x in range(xL + 1, xR):
        arr[ey + 2, x] = SKIN_LIGHT
    arr[ey + 2, xL] = SKIN_SHADE
    arr[ey + 2, xR] = SKIN_SHADE
    arr[ey,     xR + 1] = LASH_DARK
    arr[ey + 1, xR + 1] = LASH_DARK
    arr[ey + 2, xR]     = SKIN_SHADE

    # Bangs & soft plum upper lash
    for x in range(xL + 1, xR):
        arr[ey - 1, x] = HAIR_BANG
    arr[ey - 1, xL + 1] = LASH_SOFT
    arr[ey - 1, xR - 1] = LASH_SOFT

    # Exact 5번 eyes (3/4 right gaze matching Run 5번 seamlessly!)
    arr[ey,     xL]     = SCLERA
    arr[ey + 1, xL]     = SCLERA
    arr[ey,     xL + 1] = EYE_TOP
    arr[ey + 1, xL + 1] = EYE_BOT
    arr[ey,     xR - 1] = EYE_TOP
    arr[ey + 1, xR - 1] = EYE_BOT
    arr[ey,     xR]     = SCLERA

    # Warm rose cheek blush
    arr[ey + 2, xL]     = BLUSH
    arr[ey + 2, xR - 1] = BLUSH
    return Image.fromarray(arr, "RGBA"), (cx, ey)


def extract_idle_6f(jpg_path, target_h=35.5, fixed_cx=34):
    arr = np.array(Image.open(jpg_path).convert("RGB"))
    h, w, _ = arr.shape
    bg_rgb = np.median(arr[:20, :20].reshape(-1, 3), axis=0).astype(np.float32)
    rough = np.abs(arr.astype(np.float32) - bg_rgb).sum(axis=2) > 36
    spans = find_6_slots_by_valley(rough)

    raw_frames = []
    bottoms = []
    heights = []
    for x0, x1 in spans:
        px0, px1 = max(0, x0 - 2), min(w, x1 + 2)
        ys = np.where(rough[:, px0:px1].any(axis=1))[0]
        py0, py1 = max(0, int(ys.min()) - 4), min(h, int(ys.max()) + 5)
        rgba = prune_small_components(remove_bg_rgba(arr[py0:py1, px0:px1], bg_rgb), min_pixels=20)
        fys, _ = np.where(rgba[:, :, 3] >= 128)
        bottoms.append(py0 + int(fys.max()))
        heights.append(int(fys.max() - fys.min() + 1))
        raw_frames.append((rgba, py0))

    common_ground = int(max(bottoms))
    # Use frame 0 / median height for unified scale so bounce stays 100% proportional!
    scale = target_h / float(np.median(heights))

    frames = []
    anchors = []
    for rgba, py0 in raw_frames:
        im64 = sample_native_and_reduce_grounded(rgba, common_ground - py0, scale)
        im64, anc = lock_5_eyes_on_idle_frame(im64, fixed_cx=fixed_cx)
        frames.append(im64)
        anchors.append(anc)
    return frames, anchors


def make_strip(frames):
    s = Image.new("RGBA", (CANVAS * len(frames), CANVAS), (0, 0, 0, 0))
    for i, im in enumerate(frames):
        s.paste(im, (i * CANVAS, 0))
    return s


def img_to_webp_b64(im):
    buf = io.BytesIO()
    im.save(buf, format="WEBP", lossless=True, quality=100, method=6)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def build_preview_sheet(proposals):
    zoom = 3
    crop_box = (8, 18, 56, 62)  # 48x44 -> 144x132
    cw = (crop_box[2] - crop_box[0]) * zoom  # 144
    ch = (crop_box[3] - crop_box[1]) * zoom  # 132
    pad = 16
    left_w = 278
    header_h = 84
    gap = 6
    row_h = ch + 22
    W = pad * 2 + left_w + 6 * cw + 5 * gap
    H = header_h + len(proposals) * row_h + pad

    sheet = Image.new("RGBA", (W, H), (20, 18, 26, 255))
    dr = ImageDraw.Draw(sheet)
    f_title = get_font(22, bold=True)
    f_sub = get_font(13, bold=False)
    f_nm = get_font(15, bold=True)
    f_sm = get_font(12, bold=False)

    dr.text((pad, 14), "ASTELLA — 3번 수호기사 (35px) 살아있는 6프레임 대기(Idle) 모션 5종 시안", fill=(246, 238, 217, 255), font=f_title)
    dr.text((pad, 46), "NB3 6F 풀 애니메이션 + 발 위치 고정(Zero Foot-Slide) + 무평균 2×2 추출 + 5번 눈 픽셀 고정  |  3× NEAREST · 권장 7~9 FPS", fill=(182, 176, 198, 255), font=f_sub)

    for fi in range(6):
        cx = pad + left_w + fi * (cw + gap)
        dr.text((cx + 8, header_h - 20), f"F{fi}", fill=(230, 198, 120, 255), font=f_sm)

    for idx, p in enumerate(proposals):
        ry = header_h + idx * row_h
        dr.rounded_rectangle([pad, ry, W - pad, ry + row_h - 10], radius=10, fill=(31, 29, 40, 255), outline=(68, 62, 86, 255))
        ix = pad + 12
        dr.rounded_rectangle([ix, ry + 10, ix + 68, ry + 32], radius=6, fill=p["accent"])
        dr.text((ix + 10, ry + 12), p["code"], fill=(20, 18, 26, 255), font=f_nm)
        dr.text((ix, ry + 38), p["title"], fill=(246, 238, 217, 255), font=f_nm)
        dr.text((ix, ry + 60), p["spec"], fill=(230, 198, 120, 255), font=f_sm)
        for li, line in enumerate(p["desc"]):
            dr.text((ix, ry + 82 + li * 17), line, fill=(206, 202, 220, 255), font=f_sm)

        for fi, im in enumerate(p["frames_fr"]):
            cx = pad + left_w + fi * (cw + gap)
            cy = ry + 6
            dr.rounded_rectangle([cx, cy, cx + cw, cy + ch], radius=6, fill=(40, 38, 50, 255), outline=(68, 62, 86, 255))
            gy = cy + (FOOT_Y - crop_box[1]) * zoom
            dr.line([(cx + 10, gy), (cx + cw - 10, gy)], fill=(84, 78, 108, 255))
            sub = im.crop(crop_box).resize((cw, ch), Image.Resampling.NEAREST)
            sheet.alpha_composite(sub, (cx, cy))

    out_path = os.path.join(OUT_DIR, "Preview-GuardianC-IdleMotions-5.png")
    sheet.save(out_path, "PNG")
    return out_path


def build_html_viewer(proposals, run_master, bosses):
    run_front2 = run_master.crop((0, 0, CANVAS * 6, CANVAS * 2))
    p_data = []
    for p in proposals:
        s2 = Image.new("RGBA", (CANVAS * 6, CANVAS * 2), (0, 0, 0, 0))
        for fi in range(6):
            s2.paste(p["frames_fr"][fi], (fi * CANVAS, 0))
            s2.paste(p["frames_fl"][fi], (fi * CANVAS, CANVAS))
        p_data.append({
            "id": p["id"],
            "code": p["code"],
            "title": p["title"],
            "spec": p["spec"],
            "desc": " ".join(p["desc"]),
            "defaultFps": p["fps"],
            "src": img_to_webp_b64(s2),
        })

    b_data = []
    for k, lbl in [
        ("s1_normal", "Stage 1 노멀 수호석상 (62px)"),
        ("s5_normal", "Stage 5 유스티티아 (65px)"),
        ("s1_hard",   "Stage 1 하드 가고일 (89px)"),
    ]:
        im = bosses[k]
        bb = im.getbbox()
        b_data.append({
            "id": k, "label": lbl, "w": im.width, "h": im.height,
            "footY": bb[3] if bb else im.height, "src": img_to_webp_b64(im),
        })

    payload = {
        "proposals": p_data,
        "runSrc": img_to_webp_b64(run_front2),
        "bosses": b_data,
    }
    data_json = json.dumps(payload, ensure_ascii=False)

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>Astella — 3번 수호기사 살아있는 6F 대기(Idle) 모션 5종 실시간 비교 뷰어</title>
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
  .wrap {{ max-width: 1140px; margin: 0 auto; }}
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
  .lbl {{ font-size: 12px; color: var(--muted); }}
  input[type=range] {{ accent-color: var(--gold); vertical-align: middle; }}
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
  <h1>Astella — 3번 수호기사 (35px) 살아있는 6F 대기(Idle) 모션 5종 실시간 비교 뷰어</h1>
  <p class="sub">상단 5가지 6프레임 대기 모션을 실시간 동시 재생으로 비교하고, 카드를 클릭해 하단 보스 아레나에서 <strong>달리기 6F ↔ 대기 6F 전환</strong>을 자동 반복 또는 <span class="kbd">A</span><span class="kbd">D</span>/<span class="kbd">←</span><span class="kbd">→</span> 키로 직접 테스트하세요.</p>

  <div class="card">
    <div class="controls">
      <button class="btn active" id="modeIdle">대기만 감상</button>
      <button class="btn" id="modeAuto">자동 전환 (달리기 ↔ 대기)</button>
      <button class="btn" id="modeKey">키보드 직접 조작 (A/D)</button>
      <button class="btn" id="flipBtn">방향: FR 정면-우 →</button>
      <button class="btn" id="pauseBtn">일시정지</button>
      <span class="lbl">대기 FPS: <strong id="fpsVal">8</strong></span>
      <input type="range" id="fpsSlider" min="4" max="14" value="8" />
      <span class="lbl">보스:</span>
      <span id="bossBtns"></span>
    </div>
    <div class="grid5" id="grid5"></div>
  </div>

  <div class="card">
    <div class="stage">
      <canvas id="arena" width="900" height="310"></canvas>
    </div>
    <div class="info" id="infoBar"></div>
  </div>
</div>

<script>
const DATA = {data_json};
const state = {{
  sel: 0, mode: "idle", flip: 0, paused: false,
  idleFps: 8, bossIdx: 0,
  t: 0, idleF: 0, runF: 0, px: 96, scroll: 0, moving: false,
}};
const keys = {{}};
const propImgs = {{}};
const bossImgs = {{}};
let runImg = null;
let lastTs = 0, idleAcc = 0, runAcc = 0;

function loadImg(src) {{
  return new Promise((res) => {{ const im = new Image(); im.onload = () => res(im); im.src = src; }});
}}

function buildUI() {{
  const g = document.getElementById("grid5");
  g.innerHTML = "";
  DATA.proposals.forEach((p, i) => {{
    const d = document.createElement("div");
    d.className = "vcard" + (i === state.sel ? " active" : "");
    d.innerHTML =
      '<div class="tag">' + p.code + '</div>' +
      '<div class="ttl">' + p.title + '</div>' +
      '<div class="sp">' + p.spec + '</div>' +
      '<canvas id="vc_' + i + '" width="176" height="164"></canvas>';
    d.onclick = () => {{ state.sel = i; buildUI(); render(); }};
    g.appendChild(d);
  }});
  const bb = document.getElementById("bossBtns");
  bb.innerHTML = "";
  DATA.bosses.forEach((b, i) => {{
    const btn = document.createElement("button");
    btn.className = "btn" + (i === state.bossIdx ? " active" : "");
    btn.textContent = b.label.split(" (")[0];
    btn.onclick = () => {{ state.bossIdx = i; buildUI(); }};
    bb.appendChild(btn);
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
  if (state.paused) return;
  state.t += dt;
  idleAcc += dt * state.idleFps;
  if (idleAcc >= 1) {{ state.idleF = (state.idleF + Math.floor(idleAcc)) % 6; idleAcc %= 1; }}

  if (state.mode === "auto") {{
    state.moving = (state.t % 3.6) < 1.5;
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
      state.px = Math.max(24, Math.min(180, state.px + vx * 68 * dt));
    }}
  }}
  if (state.moving) {{
    runAcc += dt * 11;
    if (runAcc >= 1) {{ state.runF = (state.runF + Math.floor(runAcc)) % 6; runAcc %= 1; }}
  }}
}}

function render() {{
  // 5 live idle cards at 4x NEAREST
  DATA.proposals.forEach((p, i) => {{
    const c = document.getElementById("vc_" + i);
    if (!c) return;
    const ctx = c.getContext("2d");
    ctx.imageSmoothingEnabled = false;
    ctx.fillStyle = "#242131"; ctx.fillRect(0, 0, c.width, c.height);
    ctx.strokeStyle = "#524a6a";
    ctx.beginPath(); ctx.moveTo(16, 152); ctx.lineTo(160, 152); ctx.stroke();
    const im = propImgs[p.id];
    if (im) {{
      ctx.drawImage(im, state.idleF * 64 + 10, state.flip * 64 + 22, 44, 41, 0, 0, 176, 164);
    }}
  }});

  // Bottom Boss Arena 1:1 Scale Preview (3x)
  const ac = document.getElementById("arena");
  const actx = ac.getContext("2d");
  actx.imageSmoothingEnabled = false;
  const z = 3;
  drawStone(actx, ac.width, ac.height, z);
  const gy = 276;
  const selP = DATA.proposals[state.sel];
  const boss = DATA.bosses[state.bossIdx];
  const bImg = bossImgs[boss.id];

  if (bImg) {{
    const bx = 610;
    actx.fillStyle = "rgba(10,8,16,0.45)";
    actx.beginPath(); actx.ellipse(bx, gy, Math.floor(boss.w * z * 0.28), 14, 0, 0, Math.PI * 2); actx.fill();
    actx.save();
    actx.translate(bx + (boss.w * z) / 2, gy - boss.footY * z);
    actx.scale(-1, 1);
    actx.drawImage(bImg, 0, 0, boss.w, boss.h, 0, 0, boss.w * z, boss.h * z);
    actx.restore();
  }}

  const hpx = (state.mode === "key") ? Math.round(state.px) : 96;
  actx.fillStyle = "rgba(10,8,16,0.45)";
  actx.beginPath(); actx.ellipse(hpx * z, gy, 28, 9, 0, 0, Math.PI * 2); actx.fill();
  if (state.moving && runImg) {{
    actx.drawImage(runImg, state.runF * 64, state.flip * 64, 64, 64, (hpx - 32) * z, gy - 60 * z, 64 * z, 64 * z);
  }} else if (propImgs[selP.id]) {{
    actx.drawImage(propImgs[selP.id], state.idleF * 64, state.flip * 64, 64, 64, (hpx - 32) * z, gy - 60 * z, 64 * z, 64 * z);
  }}

  actx.fillStyle = "rgba(18,16,24,0.80)";
  actx.fillRect(10, 10, 520, 26);
  actx.fillStyle = state.moving ? "#7be0c0" : "#e6be58";
  actx.font = "12px 'Malgun Gothic', sans-serif";
  actx.fillText(
    (state.moving ? "[달리기 6F]" : "[대기 " + selP.code + " · " + selP.title + " · F" + state.idleF + "]") + "   |   vs " + boss.label + " [3x]",
    18, 27
  );
  document.getElementById("infoBar").innerHTML =
    "<strong>" + selP.code + " · " + selP.title + "</strong> (" + selP.spec + ") — " + selP.desc;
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
  ["modeIdle", "modeAuto", "modeKey"].forEach((id) => document.getElementById(id).classList.remove("active"));
  document.getElementById(m === "idle" ? "modeIdle" : (m === "auto" ? "modeAuto" : "modeKey")).classList.add("active");
}}
document.getElementById("modeIdle").onclick = () => setMode("idle");
document.getElementById("modeAuto").onclick = () => setMode("auto");
document.getElementById("modeKey").onclick = () => setMode("key");
document.getElementById("flipBtn").onclick = (e) => {{
  state.flip = state.flip ? 0 : 1;
  e.target.textContent = state.flip ? "방향: ← FL 정면-좌" : "방향: FR 정면-우 →";
}};
document.getElementById("pauseBtn").onclick = (e) => {{
  state.paused = !state.paused;
  e.target.classList.toggle("active", state.paused);
  e.target.textContent = state.paused ? "재생" : "일시정지";
}};
document.getElementById("fpsSlider").oninput = (e) => {{
  state.idleFps = Number(e.target.value);
  document.getElementById("fpsVal").textContent = state.idleFps;
}};
window.addEventListener("keydown", (e) => {{
  if (["KeyA","KeyD","ArrowLeft","ArrowRight"].includes(e.code)) {{
    keys[e.code] = true; setMode("key"); e.preventDefault();
  }}
}});
window.addEventListener("keyup", (e) => {{ keys[e.code] = false; }});

async function boot() {{
  runImg = await loadImg(DATA.runSrc);
  await Promise.all([
    ...DATA.proposals.map(async (p) => {{ propImgs[p.id] = await loadImg(p.src); }}),
    ...DATA.bosses.map(async (b) => {{ bossImgs[b.id] = await loadImg(b.src); }}),
  ]);
  buildUI();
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
    specs = [
        dict(
            id="m1", folder="motion_01_wind_breath", code="시안 1", fps=8,
            title="바람결 숨쉬기 정석 (6F)",
            spec="은발·리본·코트 바람결 + 잔잔한 호흡",
            accent=(230, 190, 88, 255),
            desc=["클래식 JRPG 정석 대기. 발은 단단히 고정하고", "긴 은발과 코트 자락이 부드럽게 물결치며", "어깨·검·방패가 자연스럽게 숨을 쉽니다."],
        ),
        dict(
            id="m2", folder="motion_02_shield_bounce", code="시안 2", fps=9,
            title="전투 경계 방패 바운스 (6F)",
            spec="무릎 탄성 굽힘 + 방패 가드 리듬",
            accent=(114, 186, 246, 255),
            desc=["액션 RPG 전투 준비 바운스. 무릎을 낮춰", "탄력 있게 오르내리며 방패를 살짝 들어올려", "달리기·회피로 이어지는 손맛이 가장 좋습니다."],
        ),
        dict(
            id="m3", folder="motion_03_paladin_majesty", code="시안 3", fps=7,
            title="성기사 위엄 대기 (성검 세움 · 6F)",
            spec="성검 직립 파지 + 묵직한 깊은 호흡",
            accent=(146, 216, 154, 255),
            desc=["성검을 위엄 있게 세워 든 고귀한 성기사 자세.", "과한 바운스 대신 묵직한 호흡과 바람결로", "4-C 거대 보스 앞에서의 위엄이 가장 뛰어납니다."],
        ),
        dict(
            id="m4", folder="motion_04_rhythm_sway", code="시안 4", fps=8,
            title="경쾌한 치비 리듬 스웨이 (6F)",
            spec="부드러운 리듬 스웨이 + 풍성한 은발",
            accent=(214, 146, 176, 255),
            desc=["메이플·라그나로크 감성의 경쾌하고 귀여운 대기.", "몸의 리듬과 지연된 은발 팔랑임이 어우러져", "생기 있고 친근한 주인공 매력을 살립니다."],
        ),
        dict(
            id="m5", folder="motion_05_tank_guard", code="시안 5", fps=8,
            title="성광 방패 탱커 태세 (6F)",
            spec="낮은 탱커 보폭 + 방패 전방 가드",
            accent=(244, 176, 152, 255),
            desc=["방패를 높고 단단하게 세우고 넓은 보폭으로", "버티는 메인 탱커 전용 보스전 경계 모션.", "수호기사 직업 정체성이 한눈에 드러납니다."],
        ),
    ]

    cx_map = {"m1": 34, "m2": 34, "m3": 32, "m4": 34, "m5": 34}
    proposals = []
    for sp in specs:
        src = RAW_SOURCES[sp["id"]]
        shutil.copy2(src, os.path.join(RAW_DIR, f"guardian_c_idle_{sp['id']}_6f_raw.jpg"))
        frames_fr, anchors = extract_idle_6f(src, target_h=35.5, fixed_cx=cx_map[sp["id"]])
        frames_fl = [ImageOps.mirror(im) for im in frames_fr]

        mdir = os.path.join(OUT_DIR, sp["folder"])
        os.makedirs(mdir, exist_ok=True)
        make_strip(frames_fr).save(os.path.join(mdir, f"guardian_c_idle_{sp['id']}_fr_6f.png"), "PNG")
        make_strip(frames_fl).save(os.path.join(mdir, f"guardian_c_idle_{sp['id']}_fl_6f.png"), "PNG")
        proposals.append({**sp, "frames_fr": frames_fr, "frames_fl": frames_fl})
        print(f"  {sp['code']} ({sp['id']}): eye_anchors={anchors}")

    sheet_path = build_preview_sheet(proposals)
    run_master = Image.open(RUN_MASTER).convert("RGBA")
    bosses = {
        "s1_normal": Image.open(BOSS_S1).convert("RGBA"),
        "s5_normal": Image.open(BOSS_S5).convert("RGBA"),
        "s1_hard":   Image.open(BOSS_H1).convert("RGBA"),
    }
    html_path = build_html_viewer(proposals, run_master, bosses)
    kb = os.path.getsize(html_path) / 1024.0

    print("\n=== BUILD COMPLETE ===")
    print(f"  Preview Sheet: {sheet_path}")
    print(f"  Live Viewer:   {html_path} ({kb:.1f} KB)")


if __name__ == "__main__":
    main()
