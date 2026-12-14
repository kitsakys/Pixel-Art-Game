"""
Adaptive pixel-art size optimizer for Pop Pixel catalog (cards-art.js & daily-stickers.js).

Evaluates perceptual detail/readability across candidate sizes <= 200
(128, 150, 176, 200 for stickers; 160, 180, 200 for full-bleed landscapes)
and picks the smallest crisp size that preserves foreground structure and edges.
"""

import json
import os
import sys
from collections import Counter

import numpy as np
from PIL import Image

sys.path.insert(0, r"D:\pop-pixel-game\scripts")
from upgrade_recent_to_300px import (
    BRAIN_DIR,
    CARDS_PATH,
    CROPS_DIR,
    DAILY_PATH,
    EVERYDAY_DIR,
    GEM_META,
    POP_META,
    USER_DIR,
    USER_META,
    convert_hq,
)

FALLBACK_BRAIN_DIR = r"C:\Users\kisa\.gemini\antigravity\brain\487099ce-9c86-4f02-bd21-dcd91790b0a3"

NEW_META = [
    ("kawaii_red_panda_berries_sticker_clean_1797285383962.jpg", "new_red_panda", "Красная панда с ягодами", "Животные", True),
    ("kawaii_capybara_yuzu_pixel_sticker_1797285367550.jpg", "new_capybara", "Капибара с апельсином", "Животные", True),
    ("kawaii_hedgehog_pixel_sticker_1797285367249.jpg", "new_hedgehog", "Ёжик с яблочком", "Животные", True),
    ("kawaii_sushi_pixel_sticker_1797285372930.jpg", "new_sushi_set", "Кавайный сет суши", "Еда", True),
    ("kawaii_croissant_coffee_sticker_1797285369161.jpg", "new_croissant", "Круассан и кофе", "Еда", True),
    ("kawaii_jellyfish_pixel_art_1797285367822.jpg", "new_jellyfish", "Светящаяся медуза", "Природа", True),
    ("kawaii_kitten_ufo_sticker_1797285367366.jpg", "new_ufo_cat", "НЛО с котёнком", "Космос", True),
    ("pastel_mint_polaroid_pixel_sticker_1797285367307.jpg", "new_polaroid", "Ретро-фотоаппарат", "Ретро", True),
    ("kawaii_moon_amethyst_sticker_1797285369495.jpg", "new_crystal_moon", "Лунный кристалл", "Узоры", True),
    ("kawaii_cloud_rainbow_300.png", "new_star_cloud", "Облачко со звёздами", "Эмодзи", True),
]

# Daily items: (source_path_or_fname, art_id, title, category, dateKey, is_landscape)
DAILY_META = [
    (os.path.join(EVERYDAY_DIR, "Gemini_Generated_Image_jyf2v2jyf2v2jyf2.png"), "ed_snowglobe", "Волшебный снежный шар", "Новогодняя сказка", None, False),
    (os.path.join(EVERYDAY_DIR, "Gemini_Generated_Image_l38544l38544l385.png"), "ed_icecastle", "Ледяной замок", "Новогодняя сказка", None, False),
    (os.path.join(BRAIN_DIR, "gingerbread_man_pixel_sticker_1797149628330.jpg"), "ed_skating_penguin", "Пряничный человечек", "Новогодняя сказка", None, False),
    (os.path.join(BRAIN_DIR, "kawaii_christmas_tree_sticker_1797149598995.jpg"), "ed_xmas_express", "Пушистая ёлочка", "Новогодняя сказка", None, False),
    (os.path.join(BRAIN_DIR, "kawaii_baby_penguin_pixel_sticker_1797288646192.jpg"), "ed_snowmen_family", "Пингвинёнок в шарфике", "Новогодняя сказка", None, False),
    (os.path.join(BRAIN_DIR, "arctic_fox_pixel_sticker_1797288647599.jpg"), "ed_winter_cabin", "Песец со звёздочкой", "Новогодняя сказка", None, False),
    (os.path.join(BRAIN_DIR, "kawaii_winter_mitten_pixel_art_1797288647083.jpg"), "ed_xmas_market", "Зимняя варежка", "Новогодняя сказка", None, False),
    (os.path.join(EVERYDAY_DIR, "Gemini_Generated_Image_pq6exzpq6exzpq6e.png"), "ed_sweater_deer", "Оленёнок в свитере", "Новогодняя сказка", None, False),
    (os.path.join(EVERYDAY_DIR, "Gemini_Generated_Image_pu1tsspu1tsspu1t.png"), "ed_xmas_tree", "Новогодняя ёлочка", "Новогодняя сказка", None, False),
    (os.path.join(EVERYDAY_DIR, "Gemini_Generated_Image_qg3qveqg3qveqg3q.png"), "ed_gift_elf", "Эльф с подарком", "Новогодняя сказка", None, False),
    (os.path.join(EVERYDAY_DIR, "Gemini_Generated_Image_u4vieju4vieju4vi.png"), "ed_polar_bear", "Белый мишка с подарком", "Новогодняя сказка", None, False),
    (os.path.join(EVERYDAY_DIR, "Gemini_Generated_Image_ubk0rsubk0rsubk0.png"), "ed_snowy_owl", "Полярная сова в шарфе", "Новогодняя сказка", None, False),
    (os.path.join(EVERYDAY_DIR, "Gemini_Generated_Image_xoujucxoujucxouj.png"), "ed_cozy_cat", "Котик у ёлочки с какао", "Новогодняя сказка", None, False),
    (os.path.join(BRAIN_DIR, "kawaii_snowman_pixel_sticker_1797283415186.jpg"), "daily_20261214", "Снеговик с фонариком", "Новогоднее чудо", "2026-12-14", False),
    (os.path.join(BRAIN_DIR, "kawaii_gingerbread_cocoa_sticker_1797283416461.jpg"), "daily_20261215", "Пряник и какао", "Новогоднее чудо", "2026-12-15", False),
]


def _art_dict_to_image(art: dict) -> Image.Image:
    rows = art["rows"]
    cols = art["cols"]
    palette = art["palette"]
    grid = art["grid"]
    rgbs = []
    for hx in palette:
        h = hx.lstrip("#")
        rgbs.append((int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255))
    arr = np.full((rows, cols, 4), (255, 255, 255, 0), dtype=np.uint8)
    for r in range(rows):
        row = grid[r]
        for c in range(cols):
            v = row[c]
            if v >= 0:
                arr[r, c] = rgbs[v]
    return Image.fromarray(arr, "RGBA")


def _prepare_square(im: Image.Image, is_landscape: bool) -> Image.Image:
    im = im.convert("RGBA")
    arr = np.array(im)
    has_alpha = (not is_landscape) and bool(np.any(arr[:, :, 3] < 128))

    if has_alpha:
        ys, xs = np.where(arr[:, :, 3] >= 128)
        if len(ys) > 0:
            pad = max(12, int(min(arr.shape[0], arr.shape[1]) * 0.03))
            y0, y1 = max(0, int(ys.min()) - pad), min(arr.shape[0], int(ys.max()) + pad + 1)
            x0, x1 = max(0, int(xs.min()) - pad), min(arr.shape[1], int(xs.max()) + pad + 1)
            im = im.crop((x0, y0, x1, y1))
    elif not is_landscape:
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

    cw, ch = im.size
    if is_landscape:
        side = min(cw, ch)
        left = (cw - side) // 2
        top = (ch - side) // 2
        square = im.crop((left, top, left + side, top + side))
        bg = Image.new("RGBA", (side, side), (255, 255, 255, 255))
        bg.paste(square, (0, 0), square)
        return bg
    side = max(cw, ch)
    square = Image.new("RGBA", (side, side), (255, 255, 255, 0 if has_alpha else 255))
    square.paste(im, ((side - cw) // 2, (side - ch) // 2), im)
    return square


def _sobel_mag(lum: np.ndarray) -> np.ndarray:
    gx = (
        -1.0 * lum[:-2, :-2] + 1.0 * lum[:-2, 2:]
        - 2.0 * lum[1:-1, :-2] + 2.0 * lum[1:-1, 2:]
        - 1.0 * lum[2:, :-2] + 1.0 * lum[2:, 2:]
    ) / 4.0
    gy = (
        -1.0 * lum[:-2, :-2] - 2.0 * lum[:-2, 1:-1] - 1.0 * lum[:-2, 2:]
        + 1.0 * lum[2:, :-2] + 2.0 * lum[2:, 1:-1] + 1.0 * lum[2:, 2:]
    ) / 4.0
    return np.hypot(gx, gy)


def _dilate_3x3(mask: np.ndarray) -> np.ndarray:
    h, w = mask.shape
    padded = np.pad(mask, 1, mode="constant", constant_values=False)
    out = np.zeros_like(mask, dtype=bool)
    for dr in range(3):
        for dc in range(3):
            out |= padded[dr:dr + h, dc:dc + w]
    return out


def _to_white_rgb(rgba_arr: np.ndarray) -> np.ndarray:
    alpha = rgba_arr[:, :, 3:4].astype(np.float32) / 255.0
    rgb = rgba_arr[:, :, :3].astype(np.float32)
    return rgb * alpha + 255.0 * (1.0 - alpha)


def choose_optimal_size(
    img_or_art,
    candidates=(128, 150, 176, 200),
    is_landscape: bool = False,
) -> int:
    """
    Pick the smallest crisp candidate size (<= 200) that preserves foreground
    structure (fg_mae) and Sobel luminance edges (edge_recall) relative to a 200x200 reference.
    """
    if isinstance(img_or_art, dict):
        im = _art_dict_to_image(img_or_art)
    else:
        im = img_or_art

    if is_landscape and candidates == (128, 150, 176, 200):
        candidates = (160, 180, 200)

    ordered = sorted(c for c in candidates if c <= 200)
    if not ordered:
        return 200

    edge_thresh = 18.0
    min_recall = 0.88 if is_landscape else 0.86
    max_mae = 12.0 if is_landscape else 14.0
    ref_size = 200

    square = _prepare_square(im, is_landscape=is_landscape)
    ref_img = square.resize((ref_size, ref_size), Image.Resampling.BOX)
    ref_rgba = np.array(ref_img)
    ref_rgb = _to_white_rgb(ref_rgba)
    ref_lum = 0.299 * ref_rgb[:, :, 0] + 0.587 * ref_rgb[:, :, 1] + 0.114 * ref_rgb[:, :, 2]

    if is_landscape:
        fg_mask = np.ones((ref_size, ref_size), dtype=bool)
    else:
        fg_mask = (ref_rgba[:, :, 3] >= 128) & ~(
            (ref_rgba[:, :, 0] > 236) & (ref_rgba[:, :, 1] > 236) & (ref_rgba[:, :, 2] > 236)
        )
        if not np.any(fg_mask):
            fg_mask = np.ones((ref_size, ref_size), dtype=bool)

    edge_region = _dilate_3x3(fg_mask)[1:-1, 1:-1]
    ref_grad = _sobel_mag(ref_lum)
    ref_edges = (ref_grad > edge_thresh) & edge_region
    ref_edge_count = int(np.sum(ref_edges))

    for s in ordered:
        if s >= ref_size:
            return s
        cand_small = square.resize((s, s), Image.Resampling.BOX)
        cand_up = cand_small.resize((ref_size, ref_size), Image.Resampling.NEAREST)
        cand_rgb = _to_white_rgb(np.array(cand_up))
        fg_mae = float(np.mean(np.abs(cand_rgb[fg_mask] - ref_rgb[fg_mask])))

        cand_lum = 0.299 * cand_rgb[:, :, 0] + 0.587 * cand_rgb[:, :, 1] + 0.114 * cand_rgb[:, :, 2]
        cand_grad = _sobel_mag(cand_lum)
        cand_edges = _dilate_3x3(cand_grad > (edge_thresh * 0.85))
        edge_recall = (
            float(np.sum(ref_edges & cand_edges)) / ref_edge_count
            if ref_edge_count > 0
            else 1.0
        )

        if edge_recall >= min_recall and fg_mae <= max_mae:
            return s

    return min(200, ordered[-1])


def _resolve_brain_file(fname: str) -> str:
    p = os.path.join(BRAIN_DIR, fname)
    if os.path.exists(p):
        return p
    fb = os.path.join(FALLBACK_BRAIN_DIR, fname)
    if os.path.exists(fb):
        import shutil
        os.makedirs(BRAIN_DIR, exist_ok=True)
        shutil.move(fb, p)
        print(f"Moved missing source {fname} -> {BRAIN_DIR}")
        return p
    raise FileNotFoundError(f"Source file not found in {BRAIN_DIR} or {FALLBACK_BRAIN_DIR}: {fname}")


def _validate_art(art: dict):
    cols, rows = art["cols"], art["rows"]
    assert 1 <= cols <= 200 and 1 <= rows <= 200, f"{art['id']} invalid size {cols}x{rows}"
    assert len(art["grid"]) == rows, f"{art['id']} grid rows mismatch"
    assert all(len(r) == cols for r in art["grid"]), f"{art['id']} grid cols mismatch"
    pal_len = len(art["palette"])
    assert pal_len >= 2, f"{art['id']} palette too small: {pal_len}"
    for r in art["grid"]:
        for v in r:
            assert -1 <= v < pal_len, f"{art['id']} invalid palette index {v}"


def main():
    before_cards_mb = os.path.getsize(CARDS_PATH) / (1024 * 1024)
    before_daily_mb = os.path.getsize(DAILY_PATH) / (1024 * 1024)

    with open(CARDS_PATH, "r", encoding="utf-8") as f:
        existing_cards = json.loads(f.read().split("=", 1)[1].strip().rstrip(";"))
    exact_cards = [
        c for c in existing_cards
        if c["id"] in ("usr_exact_chef", "usr_exact_bakery", "usr_exact_calico")
    ]
    assert len(exact_cards) == 3, f"Expected 3 exact cards, got {len(exact_cards)}"

    new_cards = list(exact_cards)
    card_sizes = Counter()

    print("=== Optimizing cards-art.js ===")
    for fname, art_id, title, cat, is_new in NEW_META:
        path = _resolve_brain_file(fname)
        im = Image.open(path)
        sz = choose_optimal_size(im, candidates=(128, 150, 176, 200), is_landscape=False)
        art = convert_hq(path, art_id, title, cat, sz, max_colors=24, force_full_scene=False)
        art["isNew"] = is_new
        _validate_art(art)
        new_cards.append(art)
        card_sizes[sz] += 1
        print(f"  {art_id:<22} -> {sz}x{sz} ({len(art['palette'])} colors)")

    for path, art_id, title, cat, _old_sz in GEM_META:
        im = Image.open(path)
        sz = choose_optimal_size(im, candidates=(128, 150, 176, 200), is_landscape=False)
        art = convert_hq(path, art_id, title, cat, sz, max_colors=24, force_full_scene=False)
        _validate_art(art)
        new_cards.append(art)
        card_sizes[sz] += 1
        print(f"  {art_id:<22} -> {sz}x{sz} ({len(art['palette'])} colors)")

    for fname, art_id, title, cat, _old_sz, full_scene in USER_META:
        path = os.path.join(USER_DIR, fname)
        im = Image.open(path)
        cands = (160, 180, 200) if full_scene else (128, 150, 176, 200)
        sz = choose_optimal_size(im, candidates=cands, is_landscape=full_scene)
        art = convert_hq(path, art_id, title, cat, sz, max_colors=24, force_full_scene=full_scene)
        _validate_art(art)
        new_cards.append(art)
        card_sizes[sz] += 1
        print(f"  {art_id:<22} -> {sz}x{sz} ({len(art['palette'])} colors, landscape={full_scene})")

    for fname, art_id, title, cat, _old_sz, is_new in POP_META:
        path = _resolve_brain_file(fname)
        im = Image.open(path)
        sz = choose_optimal_size(im, candidates=(128, 150, 176, 200), is_landscape=False)
        art = convert_hq(path, art_id, title, cat, sz, max_colors=24, force_full_scene=False)
        art["isNew"] = is_new
        _validate_art(art)
        new_cards.append(art)
        card_sizes[sz] += 1
        print(f"  {art_id:<22} -> {sz}x{sz} ({len(art['palette'])} colors)")

    with open(CARDS_PATH, "w", encoding="utf-8") as f:
        f.write("export const CARDS_ARTWORKS = ")
        json.dump(new_cards, f, ensure_ascii=False)
        f.write(";\n")

    print("\n=== Optimizing daily-stickers.js ===")
    new_daily = []
    daily_sizes = Counter()
    for path, art_id, title, cat, date_key, is_landscape in DAILY_META:
        im = Image.open(path)
        cands = (160, 180, 200) if is_landscape else (128, 150, 176, 200)
        sz = choose_optimal_size(im, candidates=cands, is_landscape=is_landscape)
        art = convert_hq(path, art_id, title, cat, sz, max_colors=24, force_full_scene=is_landscape)
        if date_key:
            art["dateKey"] = date_key
        _validate_art(art)
        new_daily.append(art)
        daily_sizes[sz] += 1
        print(f"  {art_id:<22} -> {sz}x{sz} ({len(art['palette'])} colors, dateKey={date_key})")

    with open(DAILY_PATH, "w", encoding="utf-8") as f:
        f.write("export const DAILY_STICKERS = ")
        json.dump(new_daily, f, ensure_ascii=False)
        f.write(";\n")

    after_cards_mb = os.path.getsize(CARDS_PATH) / (1024 * 1024)
    after_daily_mb = os.path.getsize(DAILY_PATH) / (1024 * 1024)

    print("\n=== Summary ===")
    print(f"cards-art.js:      {before_cards_mb:.2f} MB -> {after_cards_mb:.2f} MB ({len(new_cards)} items, incl. 3 exact-grid)")
    print(f"  Optimized sizes: {dict(sorted(card_sizes.items()))}")
    print(f"daily-stickers.js: {before_daily_mb:.2f} MB -> {after_daily_mb:.2f} MB ({len(new_daily)} items)")
    print(f"  Optimized sizes: {dict(sorted(daily_sizes.items()))}")
    print(f"Total:             {before_cards_mb + before_daily_mb:.2f} MB -> {after_cards_mb + after_daily_mb:.2f} MB")


if __name__ == "__main__":
    main()
