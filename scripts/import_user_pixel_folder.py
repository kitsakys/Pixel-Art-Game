import json
import os
import sys
import numpy as np
from PIL import Image

sys.path.append(r"D:\pop-pixel-game\scripts")
from pixel_compiler import clean_and_audit

ROOT = r"D:\pop-pixel-game"
USER_DIR = r"C:\Users\kisa\Downloads\pixel"

USER_META = [
    ("Gemini_Generated_Image_54xwu154xwu154xw (1).jpeg", "usr_mushroom_forest", "Волшебный грибной лес", "Природа", False, 64),
    ("Gemini_Generated_Image_54xwu154xwu154xw (2).jpeg", "usr_sakura_station", "Станция у моря и сакура", "Природа", False, 64),
    ("Gemini_Generated_Image_54xwu154xwu154xw (3).jpeg", "usr_floating_island", "Парящий остров с радугой", "Природа", False, 64),
    ("Gemini_Generated_Image_54xwu154xwu154xw.jpeg", "usr_creek_cottage", "Уютный домик у ручья", "Природа", False, 64),
    ("Gemini_Generated_Image_5m137y5m137y5m13.jpeg", "usr_gold_dragon", "Дракончик на золоте", "Животные", True, 56),
    ("Gemini_Generated_Image_l30w4pl30w4pl30w (1).jpeg", "usr_cute_console", "Милая консоль", "Ретро", True, 48),
    ("Gemini_Generated_Image_l30w4pl30w4pl30w (2).jpeg", "usr_kawaii_mushroom", "Кавайный мухоморчик", "Природа", True, 48),
    ("Gemini_Generated_Image_l30w4pl30w4pl30w (3).jpeg", "usr_blue_axolotl", "Голубой аксолотль", "Животные", True, 52),
    ("Gemini_Generated_Image_l30w4pl30w4pl30w (4).jpeg", "usr_acorn_fox", "Лисичка с жёлудем", "Животные", True, 52),
    ("Gemini_Generated_Image_l30w4pl30w4pl30w (5).jpeg", "usr_cake_slice", "Клубничный кусочек торта", "Еда", True, 48),
    ("Gemini_Generated_Image_l30w4pl30w4pl30w (6).jpeg", "usr_witch_cat", "Котёнок-волшебник", "Животные", True, 52),
    ("Gemini_Generated_Image_l30w4pl30w4pl30w (7).jpeg", "usr_cocoa_penguin", "Пингвинчик с какао", "Животные", True, 52),
    ("Gemini_Generated_Image_l30w4pl30w4pl30w.jpeg", "usr_astro_bunny", "Зайка-космонавт", "Космос", True, 56),
    ("Gemini_Generated_Image_t18nait18nait18n.jpeg", "usr_autumn_girl", "Осенняя прогулка", "Эмодзи", True, 60),
    ("Gemini_Generated_Image_zhv6mrzhv6mrzhv6.jpeg", "usr_guinea_pig", "Морская свинка", "Животные", True, 52),
]

KEEP_OLD_IDS = {
    # 9 new stickers kept per user request ("с веселый грибочек по пончик с посыпкой")
    "pop_mushroom", "pop_axolotl", "pop_cocoa", "pop_dino", "pop_wizowl",
    "pop_bee", "pop_sleepfox", "pop_shortcake", "pop_donut2",
    # Old core stickers
    "pop_cat", "pop_shiba", "pop_sakura", "pop_boba",
    "pop_astrocat", "pop_tamagotchi", "pop_unicorn", "pop_crown",
    "hc_mushroom", "hc_strawberry", "hc_donut", "hc_rocket", "hc_heart", "hc_gem",
}


def detect_best_grid_size(arr, min_n=36, max_n=72):
    """Find grid size N whose cell centers sit cleanest inside flat pixel blocks (lowest gradient energy)."""
    h, w = arr.shape[:2]
    gray = arr.mean(axis=2)
    best_n = 56
    best_score = float("inf")
    for n in range(min_n, max_n + 1, 2):
        step = w / n
        # Sample 3x3 patch around each cell center and measure variance
        xs = np.clip((np.arange(n) + 0.5) * step, 2, w - 3).astype(int)
        ys = np.clip((np.arange(n) + 0.5) * step, 2, h - 3).astype(int)
        patch_center = gray[np.ix_(ys, xs)]
        patch_dx = np.abs(gray[np.ix_(ys, xs + 1)] - patch_center) + np.abs(gray[np.ix_(ys, xs - 1)] - patch_center)
        patch_dy = np.abs(gray[np.ix_(ys + 1, xs)] - patch_center) + np.abs(gray[np.ix_(ys - 1, xs)] - patch_center)
        score = float((patch_dx + patch_dy).mean())
        if score < best_score:
            best_score = score
            best_n = n
    return best_n


def sample_native_grid(im, target_n):
    """Sample exact cell centers to preserve crisp 1:1 pixel edges without blurring."""
    arr = np.array(im)
    h, w = arr.shape[:2]
    xs = np.clip(((np.arange(target_n) + 0.5) * (w / target_n)).astype(int), 0, w - 1)
    ys = np.clip(((np.arange(target_n) + 0.5) * (h / target_n)).astype(int), 0, h - 1)
    return arr[np.ix_(ys, xs)]


def convert_user_image(filename, art_id, title, category, remove_white_bg, fallback_size):
    path = os.path.join(USER_DIR, filename)
    im = Image.open(path).convert("RGB")
    arr = np.array(im)

    if remove_white_bg:
        # Tight square crop around non-white foreground with small padding
        mask = np.any(arr < 242, axis=2)
        ys, xs = np.where(mask)
        if len(ys) > 0:
            y0, y1 = max(0, int(ys.min()) - 24), min(arr.shape[0], int(ys.max()) + 25)
            x0, x1 = max(0, int(xs.min()) - 24), min(arr.shape[1], int(xs.max()) + 25)
            side = max(y1 - y0, x1 - x0)
            cy, cx = (y0 + y1) // 2, (x0 + x1) // 2
            sy0 = max(0, min(arr.shape[0] - side, cy - side // 2))
            sx0 = max(0, min(arr.shape[1] - side, cx - side // 2))
            crop = Image.fromarray(arr[sy0:sy0 + side, sx0:sx0 + side])
        else:
            crop = im
        c_arr = np.array(crop)
        n = detect_best_grid_size(c_arr, min_n=36, max_n=68)
        s_arr = sample_native_grid(crop, n)

        # Border flood-fill white background -> -1
        bg_mask = np.zeros((n, n), dtype=bool)
        is_near_white = np.all(s_arr > 235, axis=2)
        stack = []
        for r in range(n):
            for c in (0, n - 1):
                if is_near_white[r, c]:
                    stack.append((r, c))
        for c in range(n):
            for r in (0, n - 1):
                if is_near_white[r, c]:
                    stack.append((r, c))
        while stack:
            r, c = stack.pop()
            if bg_mask[r, c] or not is_near_white[r, c]:
                continue
            bg_mask[r, c] = True
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < n and 0 <= nc < n and not bg_mask[nr, nc]:
                    stack.append((nr, nc))
    else:
        n = detect_best_grid_size(arr, min_n=56, max_n=72)
        s_arr = sample_native_grid(im, n)
        bg_mask = np.zeros((n, n), dtype=bool)

    fg_rgb = s_arr.copy()
    fg_rgb[bg_mask] = [255, 255, 255]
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
        "category": category,
        "isNew": True,
        "cols": n,
        "rows": n,
        "size": n,
        "palette": palette,
        "grid": grid,
    }
    art, ok, holes, smoothed, colors = clean_and_audit(art, max_colors=20)
    print(f"USER {art_id} ({title}): {n}x{n}, colors={colors}, holes_fixed={holes}, smoothed={smoothed}, ok={ok}")
    return art


def main():
    lib_path = os.path.join(ROOT, "js", "cards-art.js")
    prefix = "export const CARDS_ARTWORKS = "
    with open(lib_path, "r", encoding="utf-8") as f:
        existing = json.loads(f.read()[len(prefix):].rstrip(";\n"))

    # Keep only old core + 9 stickers (pop_mushroom..pop_donut2)
    kept_old = [x for x in existing if x["id"] in KEEP_OLD_IDS]
    for x in kept_old:
        if x["id"] in {
            "pop_mushroom", "pop_axolotl", "pop_cocoa", "pop_dino", "pop_wizowl",
            "pop_bee", "pop_sleepfox", "pop_shortcake", "pop_donut2",
        }:
            x["isNew"] = True
        else:
            x["isNew"] = False

    user_arts = []
    for fn, aid, title, cat, rm_bg, fsz in USER_META:
        user_arts.append(convert_user_image(fn, aid, title, cat, rm_bg, fsz))

    # 1. Library = 15 user images + 9 kept new + 14 old core
    all_lib = user_arts + kept_old
    with open(lib_path, "w", encoding="utf-8") as f:
        f.write(prefix + json.dumps(all_lib, ensure_ascii=False) + ";\n")

    # 2. Daily = ONLY the 15 user images (replaced completely!)
    daily_list = []
    for art in user_arts:
        d_art = dict(art)
        d_art["id"] = art["id"].replace("usr_", "usr_d_")
        d_art["category"] = "Новогодняя сказка"
        daily_list.append(d_art)

    with open(os.path.join(ROOT, "js", "daily-stickers.js"), "w", encoding="utf-8") as f:
        f.write("export const DAILY_STICKERS = " + json.dumps(daily_list, ensure_ascii=False) + ";\n")

    print(f"DONE: Library={len(all_lib)} (user=15, kept={len(kept_old)}), Daily={len(daily_list)}")


if __name__ == "__main__":
    main()
