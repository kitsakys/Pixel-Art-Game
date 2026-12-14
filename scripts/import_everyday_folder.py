import json
import os
import sys
import numpy as np
from PIL import Image

sys.path.append(r"D:\pop-pixel-game\scripts")
from pixel_compiler import clean_and_audit
from import_user_pixel_folder import detect_best_grid_size, sample_native_grid

ROOT = r"D:\pop-pixel-game"
EVERYDAY_DIR = r"C:\Users\kisa\Downloads\pixel everyday"

EVERYDAY_META = [
    ("Gemini_Generated_Image_jyf2v2jyf2v2jyf2.png", "ed_snowglobe", "Волшебный снежный шар"),
    ("Gemini_Generated_Image_l38544l38544l385.png", "ed_icecastle", "Ледяной замок"),
    ("Gemini_Generated_Image_ox8mpzox8mpzox8m (1).jpeg", "ed_skating_penguin", "Пингвин на катке"),
    ("Gemini_Generated_Image_ox8mpzox8mpzox8m (2).jpeg", "ed_xmas_express", "Рождественский экспресс"),
    ("Gemini_Generated_Image_ox8mpzox8mpzox8m (4).jpeg", "ed_snowmen_family", "Семья снеговиков"),
    ("Gemini_Generated_Image_ox8mpzox8mpzox8m.jpeg", "ed_winter_cabin", "Уютный домик в снегу"),
    ("Gemini_Generated_Image_oxm.jpeg", "ed_xmas_market", "Рождественская ярмарка"),
    ("Gemini_Generated_Image_pq6exzpq6exzpq6e.png", "ed_sweater_deer", "Оленёнок в свитере"),
    ("Gemini_Generated_Image_pu1tsspu1tsspu1t.png", "ed_xmas_tree", "Новогодняя ёлочка"),
    ("Gemini_Generated_Image_qg3qveqg3qveqg3q.png", "ed_gift_elf", "Эльф с подарком"),
    ("Gemini_Generated_Image_u4vieju4vieju4vi.png", "ed_polar_bear", "Белый мишка с подарком"),
    ("Gemini_Generated_Image_ubk0rsubk0rsubk0.png", "ed_snowy_owl", "Полярная сова в шарфе"),
    ("Gemini_Generated_Image_xoujucxoujucxouj.png", "ed_cozy_cat", "Котик у ёлочки с какао"),
]


def convert_everyday_image(filename, art_id, title):
    path = os.path.join(EVERYDAY_DIR, filename)
    im = Image.open(path).convert("RGBA")
    arr = np.array(im)
    has_alpha = bool(np.any(arr[:, :, 3] < 128))

    if has_alpha:
        ys, xs = np.where(arr[:, :, 3] >= 128)
        if len(ys) > 0:
            y0, y1 = max(0, int(ys.min()) - 24), min(arr.shape[0], int(ys.max()) + 25)
            x0, x1 = max(0, int(xs.min()) - 24), min(arr.shape[1], int(xs.max()) + 25)
            side = max(y1 - y0, x1 - x0)
            cy, cx = (y0 + y1) // 2, (x0 + x1) // 2
            sy0 = max(0, min(arr.shape[0] - side, cy - side // 2))
            sx0 = max(0, min(arr.shape[1] - side, cx - side // 2))
            arr = arr[sy0:sy0 + side, sx0:sx0 + side]

        rgb_for_detect = arr[:, :, :3].copy()
        rgb_for_detect[arr[:, :, 3] < 128] = [255, 255, 255]
        n = detect_best_grid_size(rgb_for_detect, min_n=44, max_n=68)
        s_rgba = sample_native_grid(Image.fromarray(arr, "RGBA"), n)
        bg_mask = s_rgba[:, :, 3] < 128
        fg_rgb = s_rgba[:, :, :3].copy()
        fg_rgb[bg_mask] = [255, 255, 255]
    else:
        rgb_arr = arr[:, :, :3]
        n = detect_best_grid_size(rgb_arr, min_n=56, max_n=72)
        fg_rgb = sample_native_grid(Image.fromarray(rgb_arr, "RGB"), n)
        bg_mask = np.zeros((n, n), dtype=bool)

    q = Image.fromarray(fg_rgb).quantize(
        colors=20,
        method=Image.Quantize.MEDIANCUT,
        dither=Image.Dither.NONE,
    ).convert("RGB")
    q_arr = np.array(q)

    palette = []
    cmap = {}
    grid = []
    for r in range(n):
        row = []
        for c in range(n):
            if bg_mask[r, c]:
                row.append(-1)
            else:
                rgb = tuple(int(v) for v in q_arr[r, c])
                hx = "#{:02x}{:02x}{:02x}".format(*rgb)
                if hx not in cmap:
                    cmap[hx] = len(palette)
                    palette.append(hx)
                row.append(cmap[hx])
        grid.append(row)

    art = {
        "id": art_id,
        "title": title,
        "category": "Новогодняя сказка",
        "isNew": True,
        "cols": n,
        "rows": n,
        "size": n,
        "palette": palette,
        "grid": grid,
    }
    art, ok, holes, smoothed, colors = clean_and_audit(art, max_colors=20)
    print(f"EVERYDAY {art_id} ({title}): {n}x{n}, colors={colors}, holes={holes}, smoothed={smoothed}, ok={ok}")
    return art


def main():
    daily_list = [convert_everyday_image(fn, aid, title) for fn, aid, title in EVERYDAY_META]
    with open(os.path.join(ROOT, "js", "daily-stickers.js"), "w", encoding="utf-8") as f:
        f.write("export const DAILY_STICKERS = " + json.dumps(daily_list, ensure_ascii=False) + ";\n")
    print(f"Replaced daily-stickers.js with {len(daily_list)} everyday artworks!")


if __name__ == "__main__":
    main()
