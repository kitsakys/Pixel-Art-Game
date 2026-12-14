"""
Automatic Daily Pixel Art Generator for Pixel Art (D:\\pop-pixel-game).

How it works (Hybrid Mode):
1. Checks js/daily-stickers.js for today's dateKey (and optionally --days / --batch N ahead).
2. If GEMINI_API_KEY is set in environment, generates a crisp pixel-art sticker or
   full-bleed seasonal landscape matching the current month's theme via Gemini/Imagen API
   and quantizes it cleanly across varied size tiers (32/48/64 stickers, 128/200 scenes).
3. Otherwise, if any images exist in D:\\pop-pixel-game\\daily_inbox\\, converts the
   next image cleanly into a daily pixel artwork and moves the source to daily_inbox/processed/.
4. If neither is available, exits cleanly — the built-in themed generator in
   js/generators.js automatically covers the date in the browser.
"""

import argparse
import base64
import datetime as dt
import io
import json
import os
import shutil
import sys
import urllib.error
import urllib.request
from collections import Counter, deque

import numpy as np
from PIL import Image

ROOT = r"D:\pop-pixel-game"
DAILY_JS_PATH = os.path.join(ROOT, "js", "daily-stickers.js")
INBOX_DIR = os.path.join(ROOT, "daily_inbox")
PROCESSED_DIR = os.path.join(INBOX_DIR, "processed")

STICKER_SIZES = (128, 150, 176, 200)
LANDSCAPE_SIZES = (96, 112, 128)

sys.path.insert(0, os.path.join(ROOT, "scripts"))
try:
    from pixel_compiler import fix_interior_holes as _raw_fix_interior_holes
except ImportError:
    _raw_fix_interior_holes = None
try:
    from adaptive_optimize_catalog import choose_optimal_size
except ImportError:
    choose_optimal_size = None


def fix_interior_holes(art):
    """Wrapper around pixel_compiler.fix_interior_holes that always returns the art dict."""
    if _raw_fix_interior_holes is None:
        return art
    res = _raw_fix_interior_holes(art)
    return res[0] if isinstance(res, tuple) else res


# Each entry: (Russian title, Imagen prompt, is_landscape)
MONTHLY_PROMPTS = {
    1: ("Зимняя сказка", [
        ("Пушистый пингвинёнок в шарфе", "cute kawaii penguin wearing a red scarf, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
        ("Уютная кружка какао с зефирками", "cute kawaii hot cocoa mug with marshmallows, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
        ("Снегирь на заснеженной ветке", "cute kawaii bullfinch bird on snowy branch, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
        ("Вязаная зимняя варежка", "cute kawaii knitted winter mitten with snowflake pattern, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
        ("Северное сияние над горами", "detailed 16-bit pixel art landscape of aurora borealis over snowy pine mountains and frozen lake, starry night sky, full bleed scene, no border, no text", True),
        ("Заснеженная хижина в лесу", "detailed 16-bit pixel art winter scene of cozy wooden cabin with glowing warm windows in snowy pine forest under full moon, full bleed, no border, no text", True),
        ("Ледяное озеро на рассвете", "detailed 16-bit pixel art winter landscape of icy mountain lake reflecting pastel pink sunrise sky and snow-covered spruces, full bleed, no border, no text", True),
    ]),
    2: ("Романтика и уют", [
        ("Котёнок с сердечком", "cute kawaii kitten holding a pink heart, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
        ("Любовное письмо с печатью", "cute kawaii envelope with red heart seal, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
        ("Клубничный тортик", "cute kawaii strawberry shortcake slice, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
        ("Хрустальный флакон духов", "cute kawaii pink crystal perfume bottle with ribbon, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
        ("Вечерний мост огней", "detailed 16-bit pixel art romantic twilight landscape of stone bridge over calm canal with warm lantern reflections and cherry trees, full bleed, no border, no text", True),
        ("Розовый закат у маяка", "detailed 16-bit pixel art landscape of cozy coastal lighthouse at rose-gold sunset with gentle ocean waves, full bleed, no border, no text", True),
    ]),
    3: ("Весна и пробуждение", [
        ("Цыплёнок в цветочном венке", "cute kawaii yellow chick wearing flower crown, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
        ("Весенний тюльпан в горшочке", "cute kawaii pink tulip in ceramic pot, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
        ("Лягушонок на кувшинке", "cute kawaii green frog sitting on lilypad, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
        ("Скворечник на ветке", "cute kawaii painted wooden birdhouse with spring leaves, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
        ("Весенняя долина ручьёв", "detailed 16-bit pixel art spring landscape of green hills, winding stream, blooming wildflowers, and distant snow-capped peaks, full bleed, no border, no text", True),
        ("Утренний туман в лесу", "detailed 16-bit pixel art landscape of sunlit spring birch forest with mossy rocks and golden morning mist, full bleed, no border, no text", True),
    ]),
    4: ("Цветущий апрель", [
        ("Бабочка на ромашке", "cute kawaii colorful butterfly on daisy flower, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
        ("Зонтик под весенним дождиком", "cute kawaii pastel umbrella with raindrops, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
        ("Кролик с корзинкой цветов", "cute kawaii bunny holding basket of spring flowers, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
        ("Сад цветущей сакуры", "detailed 16-bit pixel art landscape of sakura cherry blossom park with wooden torii path and reflection pond, full bleed, no border, no text", True),
        ("Радуга над зелёным лугом", "detailed 16-bit pixel art landscape of vivid rainbow arcing over rolling green hills and tiny cottage after rain, full bleed, no border, no text", True),
    ]),
    5: ("Майское солнце", [
        ("Пчёлка и баночка мёда", "cute kawaii honeybee with honey jar, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
        ("Корги на прогулке", "cute kawaii happy corgi puppy, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
        ("Божья коровка на клевере", "cute kawaii ladybug on four-leaf clover, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
        ("Солнечная мельница в поле", "detailed 16-bit pixel art landscape of wooden windmill in golden-green meadow under fluffy cumulus clouds, full bleed, no border, no text", True),
        ("Горный луг на рассвете", "detailed 16-bit pixel art landscape of alpine meadow with wildflowers, pine silhouettes, and warm sunrise peaks, full bleed, no border, no text", True),
    ]),
    6: ("Лето и море", [
        ("Мороженое в вафельном рожке", "cute kawaii double scoop ice cream cone, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
        ("Краб с ракушкой", "cute kawaii red crab holding seashell, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
        ("Парусник на волне", "cute kawaii miniature sailboat on blue wave, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
        ("Тропическая бухта", "detailed 16-bit pixel art summer seascape of turquoise lagoon, palm trees, sandy beach, and distant sailboat, full bleed, no border, no text", True),
        ("Коралловый риф на закате", "detailed 16-bit pixel art landscape of calm ocean bay at golden hour with rocky cliffs and glowing sun reflection, full bleed, no border, no text", True),
    ]),
    7: ("Жаркий июль", [
        ("Сочный кусочек арбуза", "cute kawaii watermelon slice with smiling face, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
        ("Ананас в солнечных очках", "cute kawaii pineapple wearing sunglasses, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
        ("Освежающий лимонад", "cute kawaii iced lemonade glass with lemon slice and straw, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
        ("Закат над подсолнухами", "detailed 16-bit pixel art landscape of endless sunflower field under warm orange-violet summer sunset sky, full bleed, no border, no text", True),
        ("Островной причал ночью", "detailed 16-bit pixel art summer night scene of wooden pier with glowing lanterns over calm starry sea, full bleed, no border, no text", True),
    ]),
    8: ("Звёздный август", [
        ("Маленькая комета в космосе", "cute kawaii smiling shooting star comet, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
        ("Котик-астронавт", "cute kawaii cat in astronaut helmet, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
        ("Светящийся телескоп", "cute kawaii brass telescope with sparkles, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
        ("Млечный Путь над каньоном", "detailed 16-bit pixel art night landscape of Milky Way galaxy and shooting stars above desert mesa silhouettes, full bleed, no border, no text", True),
        ("Звездопад над горным озером", "detailed 16-bit pixel art night scene of meteor shower reflecting in calm alpine lake with campfire on shore, full bleed, no border, no text", True),
    ]),
    9: ("Золотая осень", [
        ("Рыжий лисёнок с листиком", "cute kawaii red fox holding autumn maple leaf, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
        ("Уютный грибочек-мухомор", "cute kawaii red spotted mushroom, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
        ("Белочка с жёлудем", "cute kawaii squirrel holding golden acorn, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
        ("Осенний лес у реки", "detailed 16-bit pixel art autumn landscape of amber and crimson trees along winding river with wooden dock, full bleed, no border, no text", True),
        ("Золотая роща на холме", "detailed 16-bit pixel art landscape of rolling autumn hills, maple trees, and cozy farmhouse at golden sunset, full bleed, no border, no text", True),
    ]),
    10: ("Хэллоуин и мистика", [
        ("Добрая тыква с улыбкой", "cute kawaii smiling halloween pumpkin, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
        ("Котик в шляпе волшебника", "cute kawaii black cat wearing wizard hat, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
        ("Зелье в хрустальной колбе", "cute kawaii glowing purple magic potion bottle, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
        ("Замок в лунном свете", "detailed 16-bit pixel art night landscape of gothic hilltop castle silhouetted against giant full moon and purple mist, full bleed, no border, no text", True),
        ("Волшебный лес светлячков", "detailed 16-bit pixel art mystical autumn night forest with glowing lanterns and violet sky, full bleed, no border, no text", True),
    ]),
    11: ("Уютный ноябрь", [
        ("Ёжик с яблочком", "cute kawaii hedgehog carrying red apple, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
        ("Тёплый фонарик", "cute kawaii cozy glowing lantern, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
        ("Шерстяной шарфик и книга", "cute kawaii stack of cozy books with plaid scarf and teacup, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
        ("Туманный фьорд и маяк", "detailed 16-bit pixel art landscape of misty northern fjord, dark pine cliffs, and warm glowing cabin window, full bleed, no border, no text", True),
        ("Первый иней в долине", "detailed 16-bit pixel art late autumn landscape of frosted hills, bare birches, and amber twilight sky, full bleed, no border, no text", True),
    ]),
    12: ("Новогоднее чудо", [
        ("Пряничный человечек", "cute kawaii gingerbread man cookie with icing, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
        ("Новогодний носок с подарком", "cute kawaii Christmas stocking with candy cane, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
        ("Снеговик в красной шапке", "cute kawaii smiling snowman in red beanie, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
        ("Оленёнок в праздничном венке", "cute kawaii baby reindeer with red nose, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
        ("Новогодняя площадь со звёздами", "detailed 16-bit pixel art winter night scene of festive village square with decorated pine tree and glowing windows, full bleed, no border, no text", True),
        ("Рождественская ночь в горах", "detailed 16-bit pixel art landscape of snowy mountain valley under starry sky, crescent moon, and aurora glow, full bleed, no border, no text", True),
    ]),
}


def load_daily_stickers():
    if not os.path.exists(DAILY_JS_PATH):
        return []
    with open(DAILY_JS_PATH, "r", encoding="utf-8") as f:
        text = f.read().strip()
    prefix = "export const DAILY_STICKERS ="
    if not text.startswith(prefix):
        raise ValueError("Unexpected daily-stickers.js format")
    json_part = text[len(prefix):].strip().rstrip(";")
    return json.loads(json_part)


def save_daily_stickers(items):
    with open(DAILY_JS_PATH, "w", encoding="utf-8") as f:
        f.write("export const DAILY_STICKERS = ")
        json.dump(items, f, ensure_ascii=False)
        f.write(";\n")


def _hex_to_rgb(hx: str) -> tuple[int, int, int]:
    h = hx.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def _rgb_dist_sq(a: tuple[int, int, int], b: tuple[int, int, int]) -> int:
    return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2


def compact_palette_and_grid(palette: list[str], grid: list[list[int]]) -> tuple[list[str], list[list[int]]]:
    """Remove unused palette entries and reindex grid cleanly."""
    used = sorted({v for row in grid for v in row if v >= 0})
    remap = {old: new for new, old in enumerate(used)}
    new_palette = [palette[old] for old in used]
    new_grid = [[-1 if v < 0 else remap[v] for v in row] for row in grid]
    return new_palette, new_grid


def merge_near_duplicate_colors(
    palette: list[str],
    grid: list[list[int]],
    dist_sq_threshold: int = 320,
    max_colors: int | None = None,
) -> tuple[list[str], list[list[int]]]:
    """Merge near-duplicate RGB colors (< dist_sq_threshold) and cap at max_colors."""
    palette, grid = compact_palette_and_grid(palette, grid)
    if len(palette) <= 1:
        return palette, grid

    counts = Counter(v for row in grid for v in row if v >= 0)
    rgbs = [_hex_to_rgb(hx) for hx in palette]

    while len(palette) > 1:
        best_pair = None
        best_dist = float("inf")
        for i in range(len(palette)):
            for j in range(i + 1, len(palette)):
                d = _rgb_dist_sq(rgbs[i], rgbs[j])
                if d < best_dist:
                    best_dist = d
                    best_pair = (i, j)

        if best_pair is None:
            break
        need_cap = max_colors is not None and len(palette) > max_colors
        if best_dist >= dist_sq_threshold and not need_cap:
            break

        i, j = best_pair
        keep, drop = (i, j) if counts[i] >= counts[j] else (j, i)
        new_keep = keep - 1 if drop < keep else keep

        for r in range(len(grid)):
            row = grid[r]
            for c in range(len(row)):
                v = row[c]
                if v == drop:
                    row[c] = new_keep
                elif v > drop:
                    row[c] = v - 1

        counts[keep] += counts[drop]
        del counts[drop]
        # Reindex counts keys > drop
        counts = Counter({(k - 1 if k > drop else k): cnt for k, cnt in counts.items()})
        palette.pop(drop)
        rgbs.pop(drop)

    return palette, grid


def despeckle_grid(grid: list[list[int]]) -> list[list[int]]:
    """
    Remove isolated 1px noise: if a foreground pixel has 0 same-color 4-neighbors
    and >=3 4-neighbors share another foreground color, snap it to that majority color.
    """
    h = len(grid)
    w = len(grid[0]) if h > 0 else 0
    out = [row[:] for row in grid]

    for r in range(h):
        for c in range(w):
            cur = grid[r][c]
            if cur < 0:
                continue
            neigh = []
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < h and 0 <= nc < w:
                    neigh.append(grid[nr][nc])
            if cur in neigh:
                continue
            fg_neigh = [n for n in neigh if n >= 0]
            if len(fg_neigh) < 3:
                continue
            top_color, top_cnt = Counter(fg_neigh).most_common(1)[0]
            if top_cnt >= 3:
                out[r][c] = top_color

    return out


def quantize_image_to_art(
    img: Image.Image,
    art_id: str,
    title: str,
    category: str,
    date_key: str,
    target_size: int | None = None,
    max_colors: int | None = None,
    is_landscape: bool = False,
):
    """
    Quantize a PIL Image into either:
    - a crisp outlined sticker (is_landscape=False) with outer bg=-1 and interior holes fixed
    - a full-bleed pixel-art landscape (is_landscape=True) with zero -1 holes and 16-24 colors
    """
    if max_colors is None:
        max_colors = 20 if is_landscape else 18

    if target_size is None:
        pool = LANDSCAPE_SIZES if is_landscape else STICKER_SIZES
        if choose_optimal_size is not None:
            target_size = choose_optimal_size(img, candidates=pool, is_landscape=is_landscape)
        else:
            target_size = pool[-1]

    if is_landscape:
        rgba = img.convert("RGBA")
        # Composite onto deep slate if image has any transparency so zero -1 holes remain
        bg = Image.new("RGBA", rgba.size, (15, 23, 42, 255))
        rgb = Image.alpha_composite(bg, rgba).convert("RGB")
        w, h = rgb.size
        side = min(w, h)
        left = (w - side) // 2
        top = (h - side) // 2
        cropped = rgb.crop((left, top, left + side, top + side))
        small = cropped.resize((target_size, target_size), Image.Resampling.NEAREST)

        q_img = small.quantize(colors=max_colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
        pal_raw = q_img.getpalette() or []
        idx_arr = np.array(q_img)

        used_map = {}
        palette = []
        grid = []
        for r in range(target_size):
            row = []
            for c in range(target_size):
                p_idx = int(idx_arr[r, c])
                if p_idx not in used_map:
                    R = pal_raw[p_idx * 3]
                    G = pal_raw[p_idx * 3 + 1]
                    B = pal_raw[p_idx * 3 + 2]
                    used_map[p_idx] = len(palette)
                    palette.append(f"#{R:02x}{G:02x}{B:02x}")
                row.append(used_map[p_idx])
            grid.append(row)

        palette, grid = merge_near_duplicate_colors(palette, grid, dist_sq_threshold=320, max_colors=max_colors)
        grid = despeckle_grid(grid)
        palette, grid = compact_palette_and_grid(palette, grid)

        return {
            "id": art_id,
            "title": title,
            "category": category,
            "dateKey": date_key,
            "isNew": True,
            "cols": target_size,
            "rows": target_size,
            "size": target_size,
            "palette": palette,
            "grid": grid,
        }

    # Sticker mode (is_landscape=False)
    rgba = img.convert("RGBA")
    arr = np.array(rgba)
    h, w, _ = arr.shape

    # Trim transparent/white outer margin
    is_bg = (arr[:, :, 3] < 128) | ((arr[:, :, 0] > 240) & (arr[:, :, 1] > 240) & (arr[:, :, 2] > 240))
    ys, xs = np.where(~is_bg)
    if len(ys) > 0:
        pad = max(2, int(min(h, w) * 0.04))
        y0 = max(0, int(ys.min()) - pad)
        y1 = min(h, int(ys.max()) + pad + 1)
        x0 = max(0, int(xs.min()) - pad)
        x1 = min(w, int(xs.max()) + pad + 1)
        rgba = rgba.crop((x0, y0, x1, y1))

    # Fit into square canvas preserving aspect ratio
    cw, ch = rgba.size
    side = max(cw, ch)
    square = Image.new("RGBA", (side, side), (255, 255, 255, 0))
    square.paste(rgba, ((side - cw) // 2, (side - ch) // 2))

    small = square.resize((target_size, target_size), Image.Resampling.NEAREST)
    s_arr = np.array(small)

    # Flood-fill outer near-white/transparent pixels as background (-1)
    bg_mask = np.zeros((target_size, target_size), dtype=bool)
    q = deque()
    for r in range(target_size):
        for c in (0, target_size - 1):
            q.append((r, c))
    for c in range(target_size):
        for r in (0, target_size - 1):
            q.append((r, c))

    while q:
        r, c = q.popleft()
        if bg_mask[r, c]:
            continue
        R, G, B, A = [int(v) for v in s_arr[r, c]]
        if A < 128 or (R > 238 and G > 238 and B > 238):
            bg_mask[r, c] = True
            for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nr, nc = r + dr, c + dc
                if 0 <= nr < target_size and 0 <= nc < target_size and not bg_mask[nr, nc]:
                    q.append((nr, nc))

    # Quantize foreground colors cleanly without dithering
    fg_img = small.convert("RGB").quantize(colors=max_colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    pal_raw = fg_img.getpalette() or []
    idx_arr = np.array(fg_img)

    used_map = {}
    palette = []
    grid = []
    for r in range(target_size):
        row = []
        for c in range(target_size):
            if bg_mask[r, c] or s_arr[r, c, 3] < 128:
                row.append(-1)
                continue
            p_idx = int(idx_arr[r, c])
            if p_idx not in used_map:
                R = pal_raw[p_idx * 3]
                G = pal_raw[p_idx * 3 + 1]
                B = pal_raw[p_idx * 3 + 2]
                used_map[p_idx] = len(palette)
                palette.append(f"#{R:02x}{G:02x}{B:02x}")
            row.append(used_map[p_idx])
        grid.append(row)

    palette, grid = merge_near_duplicate_colors(palette, grid, dist_sq_threshold=320, max_colors=max_colors)
    art = {
        "id": art_id,
        "title": title,
        "category": category,
        "dateKey": date_key,
        "isNew": True,
        "cols": target_size,
        "rows": target_size,
        "size": target_size,
        "palette": palette,
        "grid": grid,
    }
    art = fix_interior_holes(art)
    art["grid"] = despeckle_grid(art["grid"])
    art["palette"], art["grid"] = compact_palette_and_grid(art["palette"], art["grid"])
    return art


def quantize_image_to_sticker(img: Image.Image, art_id: str, title: str, category: str, date_key: str, target_size: int = 48, max_colors: int = 18):
    """Backward-compatible alias for sticker quantization."""
    return quantize_image_to_art(
        img,
        art_id=art_id,
        title=title,
        category=category,
        date_key=date_key,
        target_size=target_size,
        max_colors=max_colors,
        is_landscape=False,
    )


def generate_via_gemini_api(prompt: str, api_key: str) -> Image.Image | None:
    # 1. Try Imagen 4 predict endpoints
    for imagen_model in ("imagen-4.0-fast-generate-001", "imagen-4.0-generate-001"):
        imagen_url = f"https://generativelanguage.googleapis.com/v1beta/models/{imagen_model}:predict?key={api_key}"
        imagen_payload = {
            "instances": [{"prompt": prompt}],
            "parameters": {"sampleCount": 1, "aspectRatio": "1:1"},
        }
        try:
            req = urllib.request.Request(
                imagen_url,
                data=json.dumps(imagen_payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=45) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            b64 = data["predictions"][0]["bytesBase64Encoded"]
            return Image.open(io.BytesIO(base64.b64decode(b64)))
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")[:300]
            print(f"[auto_daily] {imagen_model} failed ({exc.code}): {body}")
        except Exception as exc:
            print(f"[auto_daily] {imagen_model} failed: {exc}")

    # 2. Fallback to Gemini native image generation model
    for model in ("gemini-2.5-flash-image",):
        gem_url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        gem_payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"responseModalities": ["IMAGE", "TEXT"]},
        }
        try:
            req = urllib.request.Request(
                gem_url,
                data=json.dumps(gem_payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=45) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            for cand in data.get("candidates", []):
                for part in cand.get("content", {}).get("parts", []):
                    inline = part.get("inlineData") or part.get("inline_data")
                    if inline and inline.get("data"):
                        return Image.open(io.BytesIO(base64.b64decode(inline["data"])))
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")[:300]
            print(f"[auto_daily] {model} failed ({exc.code}): {body}")
        except Exception as exc:
            print(f"[auto_daily] {model} failed: {exc}")

    return None


def pop_inbox_image():
    if not os.path.isdir(INBOX_DIR):
        return None, None
    exts = (".png", ".jpg", ".jpeg", ".webp")
    files = sorted(
        f for f in os.listdir(INBOX_DIR)
        if f.lower().endswith(exts) and os.path.isfile(os.path.join(INBOX_DIR, f))
    )
    if not files:
        return None, None
    fname = files[0]
    fpath = os.path.join(INBOX_DIR, fname)
    img = Image.open(fpath)
    img.load()
    os.makedirs(PROCESSED_DIR, exist_ok=True)
    shutil.move(fpath, os.path.join(PROCESSED_DIR, fname))
    title = os.path.splitext(fname)[0].replace("_", " ").replace("-", " ").strip()[:32] or "Картинка дня"
    return img, title


def pick_prompt_for_date(prompts: list[tuple[str, str, bool]], target_date: dt.date, used_titles: set[str]):
    """Select a prompt deterministically without repeating titles already in daily-stickers.js."""
    start_idx = target_date.toordinal() % len(prompts)
    for offset in range(len(prompts)):
        entry = prompts[(start_idx + offset) % len(prompts)]
        if entry[0].strip().lower() not in used_titles:
            return entry
    return prompts[start_idx]


def choose_target_size(target_date: dt.date, is_landscape: bool, explicit_size: int | None = None) -> int:
    if explicit_size is not None:
        return explicit_size
    pool = LANDSCAPE_SIZES if is_landscape else STICKER_SIZES
    return pool[target_date.toordinal() % len(pool)]


CARDS_JS_PATH = os.path.join(ROOT, "js", "cards-art.js")
LIBRARY_INBOX_DIR = os.path.join(ROOT, "library_inbox")
LIBRARY_PROCESSED_DIR = os.path.join(LIBRARY_INBOX_DIR, "processed")

LIBRARY_PROMPTS = [
    ("Пушистый хомячок с семечкой", "Животные", 48, "cute kawaii hamster holding a sunflower seed, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
    ("Морская выдра с ракушкой", "Животные", 64, "cute kawaii sea otter holding a pastel shell, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
    ("Кролик с морковкой", "Животные", 48, "cute kawaii bunny hugging an orange carrot, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
    ("Сонный ленивец на ветке", "Животные", 96, "cute kawaii baby sloth hanging on a leafy branch, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
    ("Маленький утёнок в панамке", "Животные", 48, "cute kawaii yellow duckling wearing a pastel sun hat, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
    ("Тайяки с красной фасолью", "Еда", 48, "cute kawaii smiling fish-shaped taiyaki waffle pastry, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
    ("Матча-латте со льдом", "Еда", 64, "cute kawaii iced matcha green tea latte cup with smiling face, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
    ("Блины с кленовым сиропом", "Еда", 64, "cute kawaii stack of fluffy pancakes with butter and berries, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
    ("Онигири с нори", "Еда", 36, "cute kawaii smiling rice ball onigiri with seaweed wrap, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
    ("Яблочный пирог", "Еда", 96, "cute kawaii warm apple pie slice with vanilla ice cream scoop, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
    ("Бонсай в керамическом горшке", "Природа", 96, "cute kawaii miniature bonsai tree in blue ceramic pot, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
    ("Светлячок в стеклянной банке", "Природа", 64, "cute kawaii glowing glass jar with golden fireflies inside, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
    ("Подсолнух с улыбкой", "Природа", 48, "cute kawaii smiling sunflower in terracotta pot, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
    ("Лотос на воде", "Природа", 64, "cute kawaii pink lotus flower floating on lilypad, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
    ("Планета Сатурн с кольцами", "Космос", 64, "cute kawaii smiling pastel planet saturn with sparkles, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
    ("Инопланетянин в шлеме", "Космос", 48, "cute kawaii friendly mint alien waving in space helmet, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
    ("Луноход на кратере", "Космос", 96, "cute kawaii mini pixel art space rover with antenna and stars, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
    ("Виниловый проигрыватель", "Ретро", 96, "cute kawaii pastel pink retro vinyl record player turntable, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
    ("Аудиокассета 90-х", "Ретро", 48, "cute kawaii pastel retro cassette tape with smiling label, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
    ("Мини-телевизор с ушками", "Ретро", 64, "cute kawaii pastel retro CRT television with bunny ears antenna, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
    ("Пиксельный тостер", "Ретро", 48, "cute kawaii pastel mint retro toaster with two smiling toast slices, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
    ("Звёздочка-мечтатель", "Эмодзи", 36, "cute kawaii golden smiling star wearing tiny headphones, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
    ("Радужное сердечко", "Эмодзи", 36, "cute kawaii pastel rainbow pixel heart with tiny wings, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
    ("Сонный полумесяц", "Эмодзи", 48, "cute kawaii sleepy crescent moon wearing nightcap, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
    ("Магический компас", "Узоры", 64, "cute kawaii ornate golden and turquoise magic pixel compass, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
    ("Ловец снов с перьями", "Узоры", 96, "cute kawaii pastel dreamcatcher with feathers and beads, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
    ("Кристальный фонарик", "Узоры", 64, "cute kawaii glowing crystal lantern with magical sparkles, 16-bit pixel art sticker, crisp dark outline, centered, solid pure white #FFFFFF background, no text", False),
]


def load_library_cards():
    if not os.path.exists(CARDS_JS_PATH):
        return []
    with open(CARDS_JS_PATH, "r", encoding="utf-8") as f:
        text = f.read().strip()
    prefix = "export const CARDS_ARTWORKS ="
    if not text.startswith(prefix):
        raise ValueError("Unexpected cards-art.js format")
    return json.loads(text[len(prefix):].strip().rstrip(";"))


def save_library_cards(items):
    with open(CARDS_JS_PATH, "w", encoding="utf-8") as f:
        f.write("export const CARDS_ARTWORKS = ")
        json.dump(items, f, ensure_ascii=False)
        f.write(";\n")


def bump_cache_busters():
    import re
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d%H%M")
    targets = [
        os.path.join(ROOT, "index.html"),
        os.path.join(ROOT, "js", "app.js"),
        os.path.join(ROOT, "js", "library.js"),
        os.path.join(ROOT, "js", "generators.js"),
    ]
    for path in targets:
        if not os.path.exists(path):
            continue
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
        updated = re.sub(r"(\.(?:js|css)\?v=)[A-Za-z0-9_-]+", rf"\g<1>{stamp}", content)
        if updated != content:
            with open(path, "w", encoding="utf-8") as f:
                f.write(updated)


def pop_library_inbox_image():
    if not os.path.isdir(LIBRARY_INBOX_DIR):
        return None, None
    exts = (".png", ".jpg", ".jpeg", ".webp")
    files = sorted(
        f for f in os.listdir(LIBRARY_INBOX_DIR)
        if f.lower().endswith(exts) and os.path.isfile(os.path.join(LIBRARY_INBOX_DIR, f))
    )
    if not files:
        return None, None
    fname = files[0]
    fpath = os.path.join(LIBRARY_INBOX_DIR, fname)
    img = Image.open(fpath)
    img.load()
    os.makedirs(LIBRARY_PROCESSED_DIR, exist_ok=True)
    shutil.move(fpath, os.path.join(LIBRARY_PROCESSED_DIR, fname))
    title = os.path.splitext(fname)[0].replace("_", " ").replace("-", " ").strip()[:32] or "Новый арт"
    return img, title


def main():
    parser = argparse.ArgumentParser(description="Auto-generate daily and library Pixel Art stickers/scenes.")
    parser.add_argument("--days", "--batch", dest="days", type=int, default=1, help="Number of days starting today to check/generate.")
    parser.add_argument("--library", type=int, default=0, help="Number of new library artworks to auto-generate (e.g. 6 per day).")
    parser.add_argument("--size", type=int, default=None, help="Optional fixed pixel grid size.")
    args = parser.parse_args()

    os.makedirs(INBOX_DIR, exist_ok=True)
    stickers = load_daily_stickers()
    existing_dates = {s.get("dateKey") for s in stickers if s.get("dateKey")}
    used_titles = {s.get("title", "").strip().lower() for s in stickers if s.get("title")}
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()

    today = dt.date.today()
    added_daily = 0
    added_library = 0

    for offset in range(max(1, args.days)):
        target_date = today + dt.timedelta(days=offset)
        date_key = target_date.strftime("%Y-%m-%d")
        if date_key in existing_dates:
            print(f"[auto_daily] {date_key} already present.")
            continue

        month_theme, prompts = MONTHLY_PROMPTS.get(target_date.month, MONTHLY_PROMPTS[12])
        title, prompt, is_landscape = pick_prompt_for_date(prompts, target_date, used_titles)
        target_size = choose_target_size(target_date, is_landscape, args.size)

        img = None
        if api_key:
            kind_lbl = "landscape" if is_landscape else "sticker"
            print(f"[auto_daily] Generating {date_key} ({kind_lbl} {target_size}x{target_size}) via Gemini API: {title}")
            img = generate_via_gemini_api(prompt, api_key)

        if img is None:
            inbox_img, inbox_title = pop_inbox_image()
            if inbox_img is not None:
                img = inbox_img
                title = inbox_title
                is_landscape = (args.size is not None and args.size >= 96)
                target_size = choose_target_size(target_date, is_landscape, args.size)
                print(f"[auto_daily] Imported from daily_inbox for {date_key} ({target_size}x{target_size}): {title}")

        if img is None:
            print(f"[auto_daily] No API key / inbox image for {date_key}; browser fallback generator will handle it.")
            continue

        art = quantize_image_to_art(
            img,
            art_id=f"auto_{date_key.replace('-', '')}",
            title=title,
            category=month_theme,
            date_key=date_key,
            target_size=args.size,
            is_landscape=is_landscape,
        )
        stickers.append(art)
        existing_dates.add(date_key)
        used_titles.add(title.strip().lower())
        added_daily += 1

    if added_daily > 0:
        save_daily_stickers(stickers)
        print(f"[auto_daily] Saved {added_daily} new daily artwork(s) to daily-stickers.js.")
    else:
        print("[auto_daily] Nothing to write; daily-stickers.js unchanged.")

    if args.library > 0:
        cards = load_library_cards()
        used_lib_titles = {c.get("title", "").strip().lower() for c in cards if c.get("title")}
        used_lib_ids = {c.get("id") for c in cards if c.get("id")}
        new_lib_items = []
        candidates = [p for p in LIBRARY_PROMPTS if p[0].strip().lower() not in used_lib_titles]

        for idx in range(args.library):
            img = None
            title = ""
            cat = "Узоры"
            size = 64
            is_land = False

            if api_key and idx < len(candidates):
                title, cat, size, prompt, is_land = candidates[idx]
                print(f"[auto_library] Generating ({cat}, {size}x{size}) via Gemini API: {title}")
                img = generate_via_gemini_api(prompt, api_key)

            if img is None:
                inbox_img, inbox_title = pop_library_inbox_image()
                if inbox_img is not None:
                    img = inbox_img
                    title = inbox_title
                    size = args.size or 64

            if img is None:
                break

            art_id = f"auto_lib_{today.strftime('%Y%m%d')}_{idx + 1}"
            while art_id in used_lib_ids:
                art_id += "_x"
            art = quantize_image_to_art(
                img,
                art_id=art_id,
                title=title,
                category=cat,
                date_key="",
                target_size=args.size or size,
                is_landscape=is_land,
            )
            art.pop("dateKey", None)
            art["isNew"] = True
            new_lib_items.append(art)
            used_lib_ids.add(art_id)
            used_lib_titles.add(title.strip().lower())
            added_library += 1

        if new_lib_items:
            save_library_cards(new_lib_items + cards)
            print(f"[auto_library] Added {added_library} new artwork(s) to cards-art.js.")
        else:
            print("[auto_library] No API key / library_inbox images; cards-art.js unchanged.")

    if added_daily > 0 or added_library > 0:
        bump_cache_busters()
        print("[auto_daily] Bumped ?v= cache busters.")


if __name__ == "__main__":
    main()
