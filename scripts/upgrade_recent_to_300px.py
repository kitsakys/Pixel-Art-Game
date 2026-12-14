"""
Upgrade all 44 artworks (12 gem_*, 15 usr_*, 17 pop_*) and 13 ed_* daily artworks
to crisp 300x300 / 320x320 using their original high-resolution source images.
"""

import json
import os
import sys
from collections import Counter, deque

import numpy as np
from PIL import Image

sys.path.insert(0, r"D:\pop-pixel-game\scripts")
from pixel_compiler import fix_interior_holes

ROOT = r"D:\pop-pixel-game"
CARDS_PATH = os.path.join(ROOT, "js", "cards-art.js")
DAILY_PATH = os.path.join(ROOT, "js", "daily-stickers.js")

BRAIN_DIR = r"C:\Users\kisa\.gemini\antigravity\brain\487099ce-9c86-4f02-bd21-dcd91790b0a3"
CROPS_DIR = os.path.join(BRAIN_DIR, "scratch", "gem_crops")
USER_DIR = r"C:\Users\kisa\Downloads\pixel"
EVERYDAY_DIR = r"C:\Users\kisa\Downloads\pixel everyday"

GEM_META = [
    (os.path.join(BRAIN_DIR, "kawaii_strawberry_milk_pixel_1797188570942.jpg"), "gem_strawmilk", "Клубничное молоко", "Еда", 300),
    (os.path.join(CROPS_DIR, "gem_potion.png"), "gem_potion", "Волшебное зелье", "Узоры", 300),
    (os.path.join(CROPS_DIR, "gem_turtle.png"), "gem_turtle", "Морская черепашка", "Животные", 300),
    (os.path.join(CROPS_DIR, "gem_koala.png"), "gem_koala", "Сонная коала", "Животные", 300),
    (os.path.join(CROPS_DIR, "gem_boombox.png"), "gem_boombox", "Ретро-бумбокс", "Ретро", 300),
    (os.path.join(CROPS_DIR, "gem_lantern.png"), "gem_lantern", "Фонарик сакуры", "Природа", 300),
    (os.path.join(CROPS_DIR, "gem_watermelon.png"), "gem_watermelon", "Долька арбуза", "Еда", 300),
    (os.path.join(CROPS_DIR, "gem_crowncat.png"), "gem_crowncat", "Котик в короне", "Животные", 300),
    (os.path.join(BRAIN_DIR, "kawaii_panda_pixel_sticker_1797188531050.jpg"), "gem_panda", "Панда с бамбуком", "Животные", 300),
    (os.path.join(BRAIN_DIR, "corgi_pixel_sticker_1797188534603.jpg"), "gem_corgi", "Щенок Корги", "Животные", 300),
    (os.path.join(BRAIN_DIR, "kawaii_ramen_pixel_sticker_1797188534609.jpg"), "gem_ramen", "Кавайный рамен", "Еда", 300),
    (os.path.join(BRAIN_DIR, "kawaii_frog_lilypad_sticker_1797188533171.jpg"), "gem_frog", "Лягушонок на листе", "Животные", 300),
]

USER_META = [
    ("Gemini_Generated_Image_54xwu154xwu154xw (1).jpeg", "usr_mushroom_forest", "Волшебный грибной лес", "Природа", 320, True),
    ("Gemini_Generated_Image_54xwu154xwu154xw (2).jpeg", "usr_sakura_station", "Станция у моря и сакура", "Природа", 320, True),
    ("Gemini_Generated_Image_54xwu154xwu154xw (3).jpeg", "usr_floating_island", "Парящий остров с радугой", "Природа", 320, True),
    ("Gemini_Generated_Image_54xwu154xwu154xw.jpeg", "usr_creek_cottage", "Уютный домик у ручья", "Природа", 320, True),
    ("Gemini_Generated_Image_5m137y5m137y5m13.jpeg", "usr_gold_dragon", "Дракончик на золоте", "Животные", 300, False),
    ("Gemini_Generated_Image_l30w4pl30w4pl30w (1).jpeg", "usr_cute_console", "Милая консоль", "Ретро", 300, False),
    ("Gemini_Generated_Image_l30w4pl30w4pl30w (2).jpeg", "usr_kawaii_mushroom", "Кавайный мухоморчик", "Природа", 300, False),
    ("Gemini_Generated_Image_l30w4pl30w4pl30w (3).jpeg", "usr_blue_axolotl", "Голубой аксолотль", "Животные", 300, False),
    ("Gemini_Generated_Image_l30w4pl30w4pl30w (4).jpeg", "usr_acorn_fox", "Лисичка с жёлудем", "Животные", 300, False),
    ("Gemini_Generated_Image_l30w4pl30w4pl30w (5).jpeg", "usr_cake_slice", "Клубничный кусочек торта", "Еда", 300, False),
    ("Gemini_Generated_Image_l30w4pl30w4pl30w (6).jpeg", "usr_witch_cat", "Котёнок-волшебник", "Животные", 300, False),
    ("Gemini_Generated_Image_l30w4pl30w4pl30w (7).jpeg", "usr_cocoa_penguin", "Пингвинчик с какао", "Животные", 300, False),
    ("Gemini_Generated_Image_l30w4pl30w4pl30w.jpeg", "usr_astro_bunny", "Зайка-космонавт", "Космос", 300, False),
    ("Gemini_Generated_Image_t18nait18nait18n.jpeg", "usr_autumn_girl", "Осенняя прогулка", "Эмодзи", 300, False),
    ("Gemini_Generated_Image_zhv6mrzhv6mrzhv6.jpeg", "usr_guinea_pig", "Морская свинка", "Животные", 300, False),
]

EVERYDAY_META = [
    ("Gemini_Generated_Image_jyf2v2jyf2v2jyf2.png", "ed_snowglobe", "Волшебный снежный шар", 300, False),
    ("Gemini_Generated_Image_l38544l38544l385.png", "ed_icecastle", "Ледяной замок", 300, False),
    ("Gemini_Generated_Image_ox8mpzox8mpzox8m (1).jpeg", "ed_skating_penguin", "Пингвин на катке", 320, True),
    ("Gemini_Generated_Image_ox8mpzox8mpzox8m (2).jpeg", "ed_xmas_express", "Рождественский экспресс", 320, True),
    ("Gemini_Generated_Image_ox8mpzox8mpzox8m (4).jpeg", "ed_snowmen_family", "Семья снеговиков", 320, True),
    ("Gemini_Generated_Image_ox8mpzox8mpzox8m.jpeg", "ed_winter_cabin", "Уютный домик в снегу", 320, True),
    ("Gemini_Generated_Image_oxm.jpeg", "ed_xmas_market", "Рождественская ярмарка", 320, True),
    ("Gemini_Generated_Image_pq6exzpq6exzpq6e.png", "ed_sweater_deer", "Оленёнок в свитере", 300, False),
    ("Gemini_Generated_Image_pu1tsspu1tsspu1t.png", "ed_xmas_tree", "Новогодняя ёлочка", 300, False),
    ("Gemini_Generated_Image_qg3qveqg3qveqg3q.png", "ed_gift_elf", "Эльф с подарком", 300, False),
    ("Gemini_Generated_Image_u4vieju4vieju4vi.png", "ed_polar_bear", "Белый мишка с подарком", 300, False),
    ("Gemini_Generated_Image_ubk0rsubk0rsubk0.png", "ed_snowy_owl", "Полярная сова в шарфе", 300, False),
    ("Gemini_Generated_Image_xoujucxoujucxouj.png", "ed_cozy_cat", "Котик у ёлочки с какао", 300, False),
]

POP_META = [
    ("kawaii_mushroom_pixel_sticker_1797180055821.jpg", "pop_mushroom", "Весёлый грибочек", "Природа", 300, True),
    ("kawaii_pixel_axolotl_sticker_1797180060024.jpg", "pop_axolotl", "Розовый аксолотль", "Животные", 300, True),
    ("hot_chocolate_mug_pixel_sticker_v2_1797180075688.jpg", "pop_cocoa", "Кружка какао", "Еда", 300, True),
    ("cute_green_dino_sticker_1797180091057.jpg", "pop_dino", "Зелёный динозаврик", "Животные", 300, True),
    ("kawaii_wizard_owl_sticker_1797180092249.jpg", "pop_wizowl", "Сова-волшебница", "Животные", 300, True),
    ("kawaii_honeybee_pixel_sticker_1797180092955.jpg", "pop_bee", "Пчёлка с мёдом", "Животные", 300, True),
    ("kawaii_sleeping_red_fox_pixel_sticker_1797180093863.jpg", "pop_sleepfox", "Спящая лисичка", "Животные", 300, True),
    ("kawaii_strawberry_shortcake_pixel_art_1797180096546.jpg", "pop_shortcake", "Клубничный тортик", "Еда", 300, True),
    ("kawaii_strawberry_donut_pixel_sticker_clean_1797180118229.jpg", "pop_donut2", "Пончик с посыпкой", "Еда", 300, True),
    ("orange_tabby_pixel_sticker_1797149597860.jpg", "pop_cat", "Рыжий котик", "Животные", 300, False),
    ("shiba_inu_pixel_sticker_1797149598226.jpg", "pop_shiba", "Щенок Сиба-ину", "Животные", 300, False),
    ("kawaii_sakura_bee_pixel_sticker_1797149627793.jpg", "pop_sakura", "Сакура и пчёлка", "Природа", 300, False),
    ("kawaii_strawberry_boba_pixel_art_1797149597919.jpg", "pop_boba", "Клубничный бабл-ти", "Еда", 300, False),
    ("astronaut_cat_pixel_sticker_1797149596293.jpg", "pop_astrocat", "Котик-космонавт", "Космос", 300, False),
    ("pastel_pink_tamagotchi_sticker_v2_1797149613147.jpg", "pop_tamagotchi", "Тамагочи", "Ретро", 300, False),
    ("pastel_rainbow_unicorn_pixel_sticker_1797149596816.jpg", "pop_unicorn", "Радужный единорог", "Эмодзи", 300, False),
    ("pixel_art_golden_crown_sticker_1797149639583.jpg", "pop_crown", "Золотая корона", "Эмодзи", 300, False),
]


def despeckle_grid(grid):
    h = len(grid)
    w = len(grid[0])
    out = [row[:] for row in grid]
    for r in range(h):
        for c in range(w):
            cur = grid[r][c]
            if cur == -1:
                continue
            neighbors = []
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < h and 0 <= nc < w and grid[nr][nc] != -1:
                    neighbors.append(grid[nr][nc])
            if not neighbors or cur in neighbors:
                continue
            counts = Counter(neighbors)
            top_color, top_count = counts.most_common(1)[0]
            if top_count >= 3:
                out[r][c] = top_color
    return out


def convert_hq(path, art_id, title, category, target_n, max_colors=24, force_full_scene=False):
    im = Image.open(path).convert("RGBA")
    arr = np.array(im)

    # Check if image has meaningful transparency (e.g. PNG sticker)
    has_alpha = (not force_full_scene) and bool(np.any(arr[:, :, 3] < 128))

    if has_alpha:
        ys, xs = np.where(arr[:, :, 3] >= 128)
        if len(ys) > 0:
            pad = max(12, int(min(arr.shape[0], arr.shape[1]) * 0.03))
            y0, y1 = max(0, int(ys.min()) - pad), min(arr.shape[0], int(ys.max()) + pad + 1)
            x0, x1 = max(0, int(xs.min()) - pad), min(arr.shape[1], int(xs.max()) + pad + 1)
            im = im.crop((x0, y0, x1, y1))
    elif not force_full_scene:
        # Trim outer near-white margin if corners are white
        rgb = arr[:, :, :3]
        corners = [rgb[4, 4], rgb[4, -5], rgb[-5, 4], rgb[-5, -5]]
        if all(np.all(c > 236) for c in corners):
            mask = np.any(rgb < 238, axis=2)
            ys, xs = np.where(mask)
            if len(ys) > 0:
                pad = max(12, int(min(arr.shape[0], arr.shape[1]) * 0.03))
                y0, y1 = max(0, int(ys.min()) - pad), min(arr.shape[0], int(ys.max()) + pad + 1)
                x0, x1 = max(0, int(xs.min()) - pad), min(arr.shape[1], int(xs.max()) + pad + 1)
                im = im.crop((x0, y0, x1, y1))

    # Fit into square canvas preserving aspect ratio
    cw, ch = im.size
    if force_full_scene:
        side = min(cw, ch)
        left = (cw - side) // 2
        top = (ch - side) // 2
        square = im.crop((left, top, left + side, top + side))
        # Composite onto white if any alpha
        bg = Image.new("RGBA", (side, side), (255, 255, 255, 255))
        bg.paste(square, (0, 0), square)
        square = bg
    else:
        side = max(cw, ch)
        square = Image.new("RGBA", (side, side), (255, 255, 255, 0 if has_alpha else 255))
        square.paste(im, ((side - cw) // 2, (side - ch) // 2), im)

    small = square.resize((target_n, target_n), Image.Resampling.BOX)
    s_arr = np.array(small)

    bg_mask = np.zeros((target_n, target_n), dtype=bool)
    if not force_full_scene:
        q = deque()
        for r in range(target_n):
            for c in (0, target_n - 1):
                q.append((r, c))
        for c in range(target_n):
            for r in (0, target_n - 1):
                q.append((r, c))

        while q:
            r, c = q.popleft()
            if bg_mask[r, c]:
                continue
            R, G, B, A = [int(v) for v in s_arr[r, c]]
            if A < 128 or (R > 236 and G > 236 and B > 236):
                bg_mask[r, c] = True
                for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < target_n and 0 <= nc < target_n and not bg_mask[nr, nc]:
                        q.append((nr, nc))

    # Composite foreground onto white for RGB quantization
    fg_rgb = s_arr[:, :, :3].copy()
    fg_rgb[bg_mask] = [255, 255, 255]
    q_img = Image.fromarray(fg_rgb, "RGB").quantize(
        colors=max_colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE
    )
    pal_raw = q_img.getpalette() or []
    idx_arr = np.array(q_img)

    used_map = {}
    palette = []
    grid = []
    for r in range(target_n):
        row = []
        for c in range(target_n):
            if bg_mask[r, c]:
                row.append(-1)
                continue
            p_idx = int(idx_arr[r, c])
            if p_idx not in used_map:
                R, G, B = pal_raw[p_idx * 3], pal_raw[p_idx * 3 + 1], pal_raw[p_idx * 3 + 2]
                used_map[p_idx] = len(palette)
                palette.append(f"#{R:02x}{G:02x}{B:02x}")
            row.append(used_map[p_idx])
        grid.append(row)

    grid = despeckle_grid(grid)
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
    if not force_full_scene:
        art, _ = fix_interior_holes(art)
    return art


def main():
    new_cards = []

    for path, art_id, title, cat, sz in GEM_META:
        print(f"Building {art_id} ({sz}x{sz})...")
        new_cards.append(convert_hq(path, art_id, title, cat, sz, max_colors=24, force_full_scene=False))

    for fname, art_id, title, cat, sz, full_scene in USER_META:
        path = os.path.join(USER_DIR, fname)
        print(f"Building {art_id} ({sz}x{sz})...")
        new_cards.append(convert_hq(path, art_id, title, cat, sz, max_colors=24, force_full_scene=full_scene))

    for fname, art_id, title, cat, sz, is_new in POP_META:
        path = os.path.join(BRAIN_DIR, fname)
        print(f"Building {art_id} ({sz}x{sz})...")
        art = convert_hq(path, art_id, title, cat, sz, max_colors=24, force_full_scene=False)
        art["isNew"] = is_new
        new_cards.append(art)

    with open(CARDS_PATH, "w", encoding="utf-8") as f:
        f.write("export const CARDS_ARTWORKS = ")
        json.dump(new_cards, f, ensure_ascii=False)
        f.write(";\n")

    new_daily = []
    for fname, art_id, title, sz, full_scene in EVERYDAY_META:
        path = os.path.join(EVERYDAY_DIR, fname)
        print(f"Building daily {art_id} ({sz}x{sz})...")
        new_daily.append(convert_hq(path, art_id, title, "Новогодняя сказка", sz, max_colors=24, force_full_scene=full_scene))

    with open(DAILY_PATH, "w", encoding="utf-8") as f:
        f.write("export const DAILY_STICKERS = ")
        json.dump(new_daily, f, ensure_ascii=False)
        f.write(";\n")

    cards_mb = os.path.getsize(CARDS_PATH) / (1024 * 1024)
    daily_mb = os.path.getsize(DAILY_PATH) / (1024 * 1024)
    print(f"Done! cards-art.js={cards_mb:.2f} MB ({len(new_cards)} items), daily-stickers.js={daily_mb:.2f} MB ({len(new_daily)} items)")


if __name__ == "__main__":
    main()
