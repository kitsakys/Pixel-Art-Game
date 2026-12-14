import json
import os
import sys
import numpy as np
from PIL import Image

sys.path.append(r"D:\pop-pixel-game\scripts")
from pixel_compiler import fix_interior_holes

ROOT = r"D:\pop-pixel-game"
USER_DIR = r"C:\Users\kisa\Downloads\pixel"
EVERYDAY_DIR = r"C:\Users\kisa\Downloads\pixel everyday"

USER_META = [
    ("Gemini_Generated_Image_54xwu154xwu154xw (1).jpeg", "usr_mushroom_forest", "Волшебный грибной лес", "Природа", 108, True),
    ("Gemini_Generated_Image_54xwu154xwu154xw (2).jpeg", "usr_sakura_station", "Станция у моря и сакура", "Природа", 108, True),
    ("Gemini_Generated_Image_54xwu154xwu154xw (3).jpeg", "usr_floating_island", "Парящий остров с радугой", "Природа", 108, True),
    ("Gemini_Generated_Image_54xwu154xwu154xw.jpeg", "usr_creek_cottage", "Уютный домик у ручья", "Природа", 108, True),
    ("Gemini_Generated_Image_5m137y5m137y5m13.jpeg", "usr_gold_dragon", "Дракончик на золоте", "Животные", 96, False),
    ("Gemini_Generated_Image_l30w4pl30w4pl30w (1).jpeg", "usr_cute_console", "Милая консоль", "Ретро", 96, False),
    ("Gemini_Generated_Image_l30w4pl30w4pl30w (2).jpeg", "usr_kawaii_mushroom", "Кавайный мухоморчик", "Природа", 96, False),
    ("Gemini_Generated_Image_l30w4pl30w4pl30w (3).jpeg", "usr_blue_axolotl", "Голубой аксолотль", "Животные", 96, False),
    ("Gemini_Generated_Image_l30w4pl30w4pl30w (4).jpeg", "usr_acorn_fox", "Лисичка с жёлудем", "Животные", 96, False),
    ("Gemini_Generated_Image_l30w4pl30w4pl30w (5).jpeg", "usr_cake_slice", "Клубничный кусочек торта", "Еда", 96, False),
    ("Gemini_Generated_Image_l30w4pl30w4pl30w (6).jpeg", "usr_witch_cat", "Котёнок-волшебник", "Животные", 96, False),
    ("Gemini_Generated_Image_l30w4pl30w4pl30w (7).jpeg", "usr_cocoa_penguin", "Пингвинчик с какао", "Животные", 96, False),
    ("Gemini_Generated_Image_l30w4pl30w4pl30w.jpeg", "usr_astro_bunny", "Зайка-космонавт", "Космос", 96, False),
    ("Gemini_Generated_Image_t18nait18nait18n.jpeg", "usr_autumn_girl", "Осенняя прогулка", "Эмодзи", 96, False),
    ("Gemini_Generated_Image_zhv6mrzhv6mrzhv6.jpeg", "usr_guinea_pig", "Морская свинка", "Животные", 96, False),
]

EVERYDAY_META = [
    ("Gemini_Generated_Image_jyf2v2jyf2v2jyf2.png", "ed_snowglobe", "Волшебный снежный шар", 96, False),
    ("Gemini_Generated_Image_l38544l38544l385.png", "ed_icecastle", "Ледяной замок", 96, False),
    ("Gemini_Generated_Image_ox8mpzox8mpzox8m (1).jpeg", "ed_skating_penguin", "Пингвин на катке", 108, True),
    ("Gemini_Generated_Image_ox8mpzox8mpzox8m (2).jpeg", "ed_xmas_express", "Рождественский экспресс", 108, True),
    ("Gemini_Generated_Image_ox8mpzox8mpzox8m (4).jpeg", "ed_snowmen_family", "Семья снеговиков", 108, True),
    ("Gemini_Generated_Image_ox8mpzox8mpzox8m.jpeg", "ed_winter_cabin", "Уютный домик в снегу", 108, True),
    ("Gemini_Generated_Image_oxm.jpeg", "ed_xmas_market", "Рождественская ярмарка", 108, True),
    ("Gemini_Generated_Image_pq6exzpq6exzpq6e.png", "ed_sweater_deer", "Оленёнок в свитере", 96, False),
    ("Gemini_Generated_Image_pu1tsspu1tsspu1t.png", "ed_xmas_tree", "Новогодняя ёлочка", 96, False),
    ("Gemini_Generated_Image_qg3qveqg3qveqg3q.png", "ed_gift_elf", "Эльф с подарком", 96, False),
    ("Gemini_Generated_Image_u4vieju4vieju4vi.png", "ed_polar_bear", "Белый мишка с подарком", 96, False),
    ("Gemini_Generated_Image_ubk0rsubk0rsubk0.png", "ed_snowy_owl", "Полярная сова в шарфе", 96, False),
    ("Gemini_Generated_Image_xoujucxoujucxouj.png", "ed_cozy_cat", "Котик у ёлочки с какао", 96, False),
]


def convert_high_quality(path, art_id, title, category, target_n, max_colors=26, force_full_scene=False):
    im = Image.open(path).convert("RGBA")
    arr = np.array(im)
    has_alpha = (not force_full_scene) and bool(np.any(arr[:, :, 3] < 128))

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
        small = Image.fromarray(arr, "RGBA").resize((target_n, target_n), Image.Resampling.BOX)
        s_rgba = np.array(small)
        bg_mask = s_rgba[:, :, 3] < 110
        fg_rgb = s_rgba[:, :, :3].copy()
        fg_rgb[bg_mask] = [255, 255, 255]
    else:
        rgb = arr[:, :, :3]
        is_white_bg = False
        if not force_full_scene:
            corners = [rgb[5, 5], rgb[5, -6], rgb[-6, 5], rgb[-6, -6]]
            if all(np.all(c > 240) for c in corners):
                is_white_bg = True
                mask = np.any(rgb < 242, axis=2)
                ys, xs = np.where(mask)
                if len(ys) > 0:
                    y0, y1 = max(0, int(ys.min()) - 24), min(rgb.shape[0], int(ys.max()) + 25)
                    x0, x1 = max(0, int(xs.min()) - 24), min(rgb.shape[1], int(xs.max()) + 25)
                    side = max(y1 - y0, x1 - x0)
                    cy, cx = (y0 + y1) // 2, (x0 + x1) // 2
                    sy0 = max(0, min(rgb.shape[0] - side, cy - side // 2))
                    sx0 = max(0, min(rgb.shape[1] - side, cx - side // 2))
                    rgb = rgb[sy0:sy0 + side, sx0:sx0 + side]
        small = Image.fromarray(rgb, "RGB").resize((target_n, target_n), Image.Resampling.BOX)
        fg_rgb = np.array(small)
        bg_mask = np.zeros((target_n, target_n), dtype=bool)
        if is_white_bg:
            is_nw = np.all(fg_rgb > 235, axis=2)
            stack = [(r, c) for r in range(target_n) for c in (0, target_n - 1) if is_nw[r, c]]
            stack += [(r, c) for c in range(target_n) for r in (0, target_n - 1) if is_nw[r, c]]
            while stack:
                r, c = stack.pop()
                if bg_mask[r, c] or not is_nw[r, c]:
                    continue
                bg_mask[r, c] = True
                for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < target_n and 0 <= nc < target_n and not bg_mask[nr, nc]:
                        stack.append((nr, nc))
            fg_rgb[bg_mask] = [255, 255, 255]

    q = Image.fromarray(fg_rgb).quantize(
        colors=max_colors,
        method=Image.Quantize.MEDIANCUT,
        dither=Image.Dither.NONE,
    ).convert("RGB")
    q_arr = np.array(q)
    palette, cmap, grid = [], {}, []
    for r in range(target_n):
        row = []
        for c in range(target_n):
            if bg_mask[r, c]:
                row.append(-1)
            else:
                hx = "#{:02x}{:02x}{:02x}".format(*tuple(int(v) for v in q_arr[r, c]))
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
        "cols": target_n,
        "rows": target_n,
        "size": target_n,
        "palette": palette,
        "grid": grid,
    }
    art, holes = fix_interior_holes(art)
    print(f"HQ {art_id} ({title}): {target_n}x{target_n}, colors={len(art['palette'])}, holes_fixed={holes}")
    return art


def main():
    lib_path = os.path.join(ROOT, "js", "cards-art.js")
    prefix = "export const CARDS_ARTWORKS = "
    with open(lib_path, "r", encoding="utf-8") as f:
        existing = json.loads(f.read()[len(prefix):].rstrip(";\n"))

    # Keep the 9 kept + 14 old core cards untouched
    kept_old = [x for x in existing if not x["id"].startswith("usr_")]
    user_arts = [
        convert_high_quality(os.path.join(USER_DIR, fn), aid, title, cat, sz, 26, full_scene)
        for fn, aid, title, cat, sz, full_scene in USER_META
    ]

    all_lib = user_arts + kept_old
    with open(lib_path, "w", encoding="utf-8") as f:
        f.write(prefix + json.dumps(all_lib, ensure_ascii=False) + ";\n")

    daily_arts = [
        convert_high_quality(os.path.join(EVERYDAY_DIR, fn), aid, title, "Новогодняя сказка", sz, 26, full_scene)
        for fn, aid, title, sz, full_scene in EVERYDAY_META
    ]
    with open(os.path.join(ROOT, "js", "daily-stickers.js"), "w", encoding="utf-8") as f:
        f.write("export const DAILY_STICKERS = " + json.dumps(daily_arts, ensure_ascii=False) + ";\n")

    print(f"DONE: Library={len(all_lib)} (user_hq=15, kept={len(kept_old)}), Daily_hq={len(daily_arts)}")


if __name__ == "__main__":
    main()
