import json
import os
import urllib.request
import numpy as np
from PIL import Image

ROOT = r"D:\pop-pixel-game"
TWEMOJI_BASE = "https://cdn.jsdelivr.net/gh/jdecked/twemoji@latest/assets/72x72/"
CACHE_DIR = os.path.join(ROOT, "assets_twemoji_cache")
os.makedirs(CACHE_DIR, exist_ok=True)

# 44 curated Twemoji Library stickers (combined with 8 existing = 52 Library stickers)
LIBRARY_TWEMOJI = [
    # Животные (10)
    ("tw_fox", "Хитрый лисёнок", "Животные", "1f98a", 32, 12),
    ("tw_panda", "Панда", "Животные", "1f43c", 32, 10),
    ("tw_koala", "Коала", "Животные", "1f428", 32, 11),
    ("tw_frog", "Лягушонок", "Животные", "1f438", 28, 10),
    ("tw_owl", "Совушка", "Животные", "1f989", 36, 13),
    ("tw_duck", "Утёнок", "Животные", "1f986", 32, 12),
    ("tw_butterfly", "Голубая бабочка", "Животные", "1f98b", 32, 11),
    ("tw_whale", "Китёнок", "Животные", "1f433", 32, 11),
    ("tw_dino", "Динозаврик", "Животные", "1f995", 32, 11),
    ("tw_bunny", "Зайка", "Животные", "1f430", 32, 11),

    # Природа (8)
    ("tw_sunflower", "Подсолнух", "Природа", "1f33b", 32, 12),
    ("tw_tulip", "Тюльпан", "Природа", "1f337", 28, 11),
    ("tw_mushroom", "Мухомор", "Природа", "1f344", 28, 11),
    ("tw_cactus", "Кактус", "Природа", "1f335", 32, 11),
    ("tw_rainbow", "Радуга", "Природа", "1f308", 32, 12),
    ("tw_palm", "Пальма", "Природа", "1f334", 32, 11),
    ("tw_maple", "Кленовый лист", "Природа", "1f341", 28, 10),
    ("tw_hibiscus", "Гибискус", "Природа", "1f33a", 32, 12),

    # Еда (10)
    ("tw_pizza", "Пицца", "Еда", "1f355", 32, 12),
    ("tw_burger", "Бургер", "Еда", "1f354", 32, 13),
    ("tw_donut", "Пончик", "Еда", "1f369", 28, 12),
    ("tw_cupcake", "Кексик", "Еда", "1f9c1", 32, 13),
    ("tw_icecream", "Мороженое", "Еда", "1f366", 28, 11),
    ("tw_strawberry", "Клубничка", "Еда", "1f353", 28, 11),
    ("tw_watermelon", "Арбузик", "Еда", "1f349", 28, 11),
    ("tw_sushi", "Суши", "Еда", "1f363", 32, 12),
    ("tw_avocado", "Авокадо", "Еда", "1f951", 28, 11),
    ("tw_croissant", "Круассан", "Еда", "1f950", 28, 10),

    # Космос (6)
    ("tw_rocket", "Космо-ракета", "Космос", "1f680", 36, 13),
    ("tw_ufo", "Летающая тарелка", "Космос", "1f6f8", 32, 12),
    ("tw_saturn", "Сатурн", "Космос", "1fa90", 32, 12),
    ("tw_earth", "Планета Земля", "Космос", "1f30d", 32, 12),
    ("tw_moon", "Полумесяц", "Космос", "1f319", 28, 10),
    ("tw_comet", "Комета", "Космос", "2604", 32, 12),

    # Ретро (5)
    ("tw_gamepad", "Геймпад", "Ретро", "1f3ae", 32, 12),
    ("tw_floppy", "Дискета", "Ретро", "1f4be", 28, 11),
    ("tw_camera", "Ретро-камера", "Ретро", "1f4f7", 32, 12),
    ("tw_tv", "Телевизор", "Ретро", "1f4fa", 32, 12),
    ("tw_cassette", "Аудиокассета", "Ретро", "1f4fc", 32, 12),

    # Эмодзи и Узоры (5)
    ("tw_heart", "Сердечко", "Эмодзи", "1f496", 28, 10),
    ("tw_cool", "Крутой смайл", "Эмодзи", "1f60e", 28, 11),
    ("tw_ghost", "Доброе привидение", "Эмодзи", "1f47b", 28, 11),
    ("tw_gem", "Алмаз", "Узоры", "1f48e", 28, 11),
    ("tw_compass", "Звезда-компас", "Узоры", "2734", 28, 10),
]

# 28 unique December/Winter Twemoji stickers (combined with 3 existing = 31 unique daily stickers!)
DAILY_TWEMOJI = [
    ("d_santa", "Дед Мороз", "1f385", 36, 14),
    ("d_mrsclaus", "Снегурочка", "1f936", 36, 14),
    ("d_gift", "Новогодний подарок", "1f381", 32, 12),
    ("d_deer", "Северный олень", "1f98c", 36, 13),
    ("d_snowflake", "Хрустальная снежинка", "2744", 32, 10),
    ("d_penguin", "Зимний пингвин", "1f427", 32, 12),
    ("d_polarbear", "Белый мишка", "1f43b-200d-2744-fe0f", 32, 11),
    ("d_bell", "Золотой колокольчик", "1f514", 32, 12),
    ("d_candle", "Праздничная свеча", "1f56f", 32, 12),
    ("d_scarf", "Тёплый шарф", "1f9e3", 32, 12),
    ("d_gloves", "Зимние варежки", "1f9e4", 32, 12),
    ("d_socks", "Новогодние носочки", "1f9e6", 32, 12),
    ("d_coat", "Зимняя парка", "1f9e5", 32, 12),
    ("d_cocoa", "Горячий какао", "2615", 32, 11),
    ("d_cookie", "Праздничное печенье", "1f36a", 28, 11),
    ("d_candy", "Сладкий леденец", "1f36c", 28, 11),
    ("d_pie", "Яблочный пирог", "1f967", 32, 12),
    ("d_sparkles", "Новогодние искры", "2728", 28, 10),
    ("d_fireworks", "Праздничный салют", "1f386", 36, 13),
    ("d_sparkler", "Бенгальский огонь", "1f387", 32, 12),
    ("d_popper", "Хлопушка", "1f389", 32, 13),
    ("d_star", "Рождественская звезда", "1f31f", 32, 11),
    ("d_evergreen", "Зимняя ель", "1f332", 32, 11),
    ("d_cabin", "Домик в снегу", "1f3e1", 36, 14),
    ("d_mountain", "Заснеженная вершина", "1f3d4", 36, 13),
    ("d_sled", "Зимние сани", "1f6f7", 32, 12),
    ("d_iceskate", "Коньки", "26f8", 32, 12),
    ("d_crown", "Зимняя корона", "1f451", 32, 12),
]


def fetch_twemoji(code):
    cache_path = os.path.join(CACHE_DIR, f"{code}.png")
    if os.path.exists(cache_path):
        return Image.open(cache_path).convert("RGBA")
    url = f"{TWEMOJI_BASE}{code}.png"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = resp.read()
    with open(cache_path, "wb") as f:
        f.write(data)
    return Image.open(cache_path).convert("RGBA")


def process_rgba_sticker(im, target_size, max_colors):
    arr = np.array(im)
    alpha = arr[:, :, 3]
    ys, xs = np.where(alpha > 40)
    if len(ys) > 0:
        y0, y1 = max(0, ys.min() - 1), min(arr.shape[0], ys.max() + 2)
        x0, x1 = max(0, xs.min() - 1), min(arr.shape[1], xs.max() + 2)
        h, w = y1 - y0, x1 - x0
        side = max(h, w)
        padded = np.zeros((side, side, 4), dtype=np.uint8)
        dy = (side - h) // 2
        dx = (side - w) // 2
        padded[dy:dy + h, dx:dx + w] = arr[y0:y1, x0:x1]
        crop = Image.fromarray(padded, "RGBA")
    else:
        crop = im

    # Downsample with BOX for clean pixel blocks
    small = crop.resize((target_size, target_size), Image.Resampling.BOX)
    s_arr = np.array(small)
    bg_mask = s_arr[:, :, 3] < 110

    # Composite foreground over white for clean RGB quantization
    fg_rgb = s_arr[:, :, :3].copy()
    fg_rgb[bg_mask] = [255, 255, 255]

    q = Image.fromarray(fg_rgb).quantize(
        colors=max_colors,
        method=Image.Quantize.MEDIANCUT,
        dither=Image.Dither.NONE,
    ).convert("RGB")
    q_arr = np.array(q)

    palette = []
    cmap = {}
    grid = []
    for r in range(target_size):
        row = []
        for c in range(target_size):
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
    return palette, grid


def load_existing_js(path, prefix):
    with open(path, "r", encoding="utf-8") as f:
        txt = f.read()
    return json.loads(txt[len(prefix):].rstrip(";\n"))


def main():
    existing_lib = load_existing_js(
        os.path.join(ROOT, "js", "cards-art.js"),
        "export const CARDS_ARTWORKS = ",
    )
    # Keep only the 8 high-craft image-generator stickers
    existing_lib = [x for x in existing_lib if x["id"].startswith("pop_")]

    existing_daily = load_existing_js(
        os.path.join(ROOT, "js", "daily-stickers.js"),
        "export const DAILY_STICKERS = ",
    )
    existing_daily = [x for x in existing_daily if x["id"].startswith("daily_")]

    new_lib = []
    for art_id, title, cat, code, sz, mc in LIBRARY_TWEMOJI:
        try:
            im = fetch_twemoji(code)
            pal, grd = process_rgba_sticker(im, sz, mc)
            new_lib.append({
                "id": art_id,
                "title": title,
                "category": cat,
                "isNew": len(new_lib) < 8,
                "cols": sz,
                "rows": sz,
                "size": sz,
                "palette": pal,
                "grid": grd,
            })
        except Exception as e:
            print(f"Skip library {art_id} ({code}): {e}")

    new_daily = []
    for art_id, title, code, sz, mc in DAILY_TWEMOJI:
        try:
            im = fetch_twemoji(code)
            pal, grd = process_rgba_sticker(im, sz, mc)
            new_daily.append({
                "id": art_id,
                "title": title,
                "category": "Новогодняя сказка",
                "isNew": True,
                "cols": sz,
                "rows": sz,
                "size": sz,
                "palette": pal,
                "grid": grd,
            })
        except Exception as e:
            print(f"Skip daily {art_id} ({code}): {e}")

    all_lib = existing_lib + new_lib
    all_daily = existing_daily + new_daily

    with open(os.path.join(ROOT, "js", "cards-art.js"), "w", encoding="utf-8") as f:
        f.write("export const CARDS_ARTWORKS = " + json.dumps(all_lib, ensure_ascii=False) + ";\n")

    with open(os.path.join(ROOT, "js", "daily-stickers.js"), "w", encoding="utf-8") as f:
        f.write("export const DAILY_STICKERS = " + json.dumps(all_daily, ensure_ascii=False) + ";\n")

    print(f"Library artworks: {len(all_lib)} (existing={len(existing_lib)}, twemoji={len(new_lib)})")
    print(f"Daily artworks: {len(all_daily)} (existing={len(existing_daily)}, twemoji={len(new_daily)})")


if __name__ == "__main__":
    main()
