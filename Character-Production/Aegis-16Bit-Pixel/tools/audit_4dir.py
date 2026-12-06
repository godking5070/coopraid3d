"""Automated quantitative QA audit for Aegis 4-direction 80x80 16-bit sprites."""
import json
import sys
from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(r"C:\Users\godki\orca\workspaces\Astella\Character-resource\Character-Production\Aegis-16Bit-Pixel")
APPROVED_DIR = ROOT / "Approved-4Dir"
NAT_DIR = APPROVED_DIR / "Native-80px"

FILES = {
    "south": NAT_DIR / "Aegis_16Bit_South.png",
    "east": NAT_DIR / "Aegis_16Bit_East.png",
    "north": NAT_DIR / "Aegis_16Bit_North.png",
    "west": NAT_DIR / "Aegis_16Bit_West.png",
}


def count_extra_components(mask: np.ndarray) -> int:
    vis = np.zeros_like(mask)
    comps = []
    for y in range(mask.shape[0]):
        for x in range(mask.shape[1]):
            if mask[y, x] and not vis[y, x]:
                q = deque([(y, x)])
                vis[y, x] = True
                size = 0
                while q:
                    cy, cx = q.popleft()
                    size += 1
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            ny, nx = cy + dy, cx + dx
                            if 0 <= ny < mask.shape[0] and 0 <= nx < mask.shape[1] and mask[ny, nx] and not vis[ny, nx]:
                                vis[ny, nx] = True
                                q.append((ny, nx))
                comps.append(size)
    return max(0, len(comps) - 1)


def main() -> int:
    failures = []
    stats = {}
    all_fg_colors = []

    for key, path in FILES.items():
        im = Image.open(path)
        if im.size != (80, 80) or im.mode != "RGBA":
            failures.append(f"{key}: invalid size/mode {im.size} {im.mode}")
        arr = np.asarray(im.convert("RGBA"))
        a = arr[:, :, 3] > 0
        r, g, b = arr[:, :, 0].astype(int), arr[:, :, 1].astype(int), arr[:, :, 2].astype(int)

        extra_comps = count_extra_components(a)
        green_res = int((((g - np.maximum(r, b)) > 10) & a).sum())
        silver = a & (np.minimum(np.minimum(r, g), b) > 155)
        eye = a & (b > 120) & ((b - r) > 35) & (np.arange(80)[:, None] < 45)
        ys_s = np.where(silver)[0]
        ys_e = np.where(eye)[0]
        ys_b = np.where(a[:, 22:58])[0]
        bxs = np.where(a[ys_b.max() - 2 : ys_b.max() + 1, 22:58].any(axis=0))[0] + 22
        hxs = np.where(a[14:27].any(axis=0))[0]
        fg_rgb = arr[a][:, :3]
        all_fg_colors.append(fg_rgb)
        uniq = len(np.unique(fg_rgb, axis=0))

        st = {
            "fg_px": int(a.sum()),
            "uniq_colors": uniq,
            "extra_comps": extra_comps,
            "green_res": green_res,
            "silver_top": int(ys_s.min()),
            "boot_bottom": int(ys_b.max()),
            "eye_y": (int(ys_e.min()), int(ys_e.max())) if len(ys_e) else None,
            "head_x": (int(hxs.min()), int(hxs.max())),
            "head_mid": (hxs.min() + hxs.max()) / 2.0,
            "boot_x": (int(bxs.min()), int(bxs.max())),
            "boot_mid": (bxs.min() + bxs.max()) / 2.0,
        }
        stats[key] = st
        print(
            f"{key.upper():5s} | px={st['fg_px']:4d} | colors={uniq:2d} | top={st['silver_top']:2d} | "
            f"boot_y={st['boot_bottom']:2d} | eye={str(st['eye_y']):8s} | "
            f"head_mid={st['head_mid']:4.1f} | boot_mid={st['boot_mid']:4.1f} | "
            f"specks={extra_comps} | green={green_res}"
        )

        if extra_comps > 0:
            failures.append(f"{key}: has {extra_comps} detached speck component(s)")
        if green_res > 0:
            failures.append(f"{key}: has {green_res} green residue pixels")
        if abs(st["silver_top"] - 10) > 1:
            failures.append(f"{key}: silver_top={st['silver_top']} (expected 10±1)")
        if st["boot_bottom"] != 74:
            failures.append(f"{key}: boot_bottom={st['boot_bottom']} (expected 74)")

    # Shared palette check
    shared_colors = len(np.unique(np.vstack(all_fg_colors), axis=0))
    print(f"SHARED PALETTE COLORS: {shared_colors}")
    if shared_colors > 48:
        failures.append(f"shared palette too large: {shared_colors} > 48")

    # 45-50deg overhead pitch gates on East/West:
    # 1) Prevent 0-15deg flat side-scroller shoes (side boot span must stay compact <= 13px, not wide 16-18px flat twin shoes)
    # 2) Prevent 0-15deg high eye-level side-scroller face (natural 45-50deg overhead side eye sits at y=32..36, East==West within 1.5px)
    if stats["east"]["eye_y"] is None or stats["west"]["eye_y"] is None:
        failures.append("east/west eye pixels not detected")
    else:
        e_eye_mid = sum(stats["east"]["eye_y"]) / 2.0
        w_eye_mid = sum(stats["west"]["eye_y"]) / 2.0
        if abs(e_eye_mid - w_eye_mid) > 1.5:
            failures.append(f"east/west eye_y mismatch: east={stats['east']['eye_y']} vs west={stats['west']['eye_y']}")
        for side, emid in (("east", e_eye_mid), ("west", w_eye_mid)):
            if emid < 32.0:
                failures.append(f"{side}: eye_y={stats[side]['eye_y']} too high (<32) -> indicates 0-15deg side-scroller camera!")
    for side in ("east", "west"):
        bw = stats[side]["boot_x"][1] - stats[side]["boot_x"][0] + 1
        if bw > 13:
            failures.append(f"{side}: boot_width={bw}px (>13px) -> indicates flat 0-15deg side-scroller shoes!")

    # Volume balance
    s_px = stats["south"]["fg_px"]
    for side in ("east", "west"):
        ratio = stats[side]["fg_px"] / s_px
        print(f"{side.upper()} volume vs SOUTH: {ratio * 100:.1f}%")
        if ratio < 0.72 or ratio > 0.95:
            failures.append(f"{side}: volume ratio {ratio:.2f} outside [0.72, 0.95]")

    # East/West mirror symmetry around x=39.5
    e_head_mirror = (79 - stats["east"]["head_x"][1], 79 - stats["east"]["head_x"][0])
    e_boot_mirror = (79 - stats["east"]["boot_x"][1], 79 - stats["east"]["boot_x"][0])
    if max(abs(e_head_mirror[0] - stats["west"]["head_x"][0]), abs(e_head_mirror[1] - stats["west"]["head_x"][1])) > 1:
        failures.append(f"head mirror mismatch: east_mirrored={e_head_mirror} vs west={stats['west']['head_x']}")
    if max(abs(e_boot_mirror[0] - stats["west"]["boot_x"][0]), abs(e_boot_mirror[1] - stats["west"]["boot_x"][1])) > 1:
        failures.append(f"boot mirror mismatch: east_mirrored={e_boot_mirror} vs west={stats['west']['boot_x']}")

    # West shield placement & back-hair visibility gate (shield must sit on left flank x<=44, NOT behind her back!)
    w_arr = np.asarray(Image.open(FILES["west"]).convert("RGBA"))
    wa = w_arr[:, :, 3] > 0
    wr, wg, wb = w_arr[:, :, 0].astype(int), w_arr[:, :, 1].astype(int), w_arr[:, :, 2].astype(int)
    w_silver = wa & (np.minimum(np.minimum(wr, wg), wb) > 155)
    w_gold = wa & (wr > 180) & (wg > 140) & (wb < 115)
    w_back_hair = int(w_silver[34:57, 50:70].sum())
    w_sh_xs = np.where(w_gold[40:66, 26:65])[1] + 26
    w_sh_mid = float(w_sh_xs.mean()) if len(w_sh_xs) else 99.0
    print(f"WEST shield_x_mid={w_sh_mid:.1f}, back_hair_px={w_back_hair}")
    if w_back_hair < 40:
        failures.append(f"west: back_hair_px={w_back_hair} (<40) -> shield is likely blocking back hair behind her back!")
    if w_sh_mid > 44.0:
        failures.append(f"west: shield_x_mid={w_sh_mid:.1f} (>44.0) -> shield sits too far behind her back!")

    # Sheet, manifest & HTML integrity
    sheet = Image.open(NAT_DIR / "Aegis_16Bit_4Dir_Sheet.png")
    if sheet.size != (320, 80) or sheet.mode != "RGBA":
        failures.append(f"sheet invalid: {sheet.size} {sheet.mode}")
    manifest = json.loads((APPROVED_DIR / "manifest.json").read_text(encoding="utf-8"))
    if len(manifest.get("directions", [])) != 4:
        failures.append("manifest directions != 4")
    for hp in (APPROVED_DIR / "index.html", ROOT / "approved-4dir.html"):
        cnt = hp.read_text(encoding="utf-8").count("data:image/png;base64,")
        if cnt != 4:
            failures.append(f"{hp.name}: base64 count={cnt} != 4")

    if failures:
        print("\nAUDIT FAILED:")
        for f in failures:
            print("  -", f)
        return 1

    print("\nALL 4-DIRECTION QA CHECKS PASSED!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
