import json
import os
import sys
import urllib.request
import numpy as np
from PIL import Image

sys.path.append(r"D:\pop-pixel-game\scripts")
from pixel_compiler import clean_and_audit

ROOT = r"D:\pop-pixel-game"
CHIBI_BASE = "https://raw.githubusercontent.com/agdal1125/chibi32-lib/main/"
BLDG_BASE = "https://raw.githubusercontent.com/HoangLong256/pixel-buildings/main/"

CHIBI_LIBRARY = [
    ("ch_cat", "Чиби-котик", "Животные", "dist/cat/cat_base.png"),
    ("ch_dog", "Чиби-щенок", "Животные", "dist/dog/dog_base.png"),
    ("ch_rabbit", "Чиби-зайка", "Животные", "dist/rabbit/rabbit_base.png"),
    ("ch_deer", "Чиби-оленёнок", "Животные", "dist/deer/deer_base.png"),
    ("ch_bird", "Синяя птичка", "Животные", "dist/bird/bird_base.png"),
    ("ch_cherry", "Цветущая вишня", "Природа", "dist/tree_cherry/tree_cherry_base.png"),
    ("ch_flowerpot", "Цветок в горшке", "Природа", "dist/flowerpot/flowerpot_base.png"),
    ("ch_birdhouse", "Уютный скворечник", "Природа", "dist/birdhouse/birdhouse_base.png"),
    ("ch_houseblue", "Синий домик", "Ретро", "dist/house_blue/house_blue_base.png"),
    ("ch_ice_slime", "Ледяной слайм", "Эмодзи", "dist/slime_ice/slime_ice_base.png"),
]

# Brand-new Daily calendar (replaces ALL previous daily drawings!)
CHIBI_DAILY = [
    ("ch_d_snowman", "Снеговик Чиби", "dist/snowman/snowman_base.png"),
    ("ch_d_pinesnow", "Заснеженная ель", "dist/pine_snowy/pine_snowy_base.png"),
    ("ch_d_treesnow", "Дерево в снегу", "dist/tree_snowy/tree_snowy_base.png"),
    ("ch_d_fireplace", "Уютный камин", "dist/fireplace/fireplace_base.png"),
    ("ch_d_campfire", "Зимний костёр", "dist/campfire/campfire_base.png"),
    ("ch_d_candle", "Свеча в подсвечнике", "dist/candle/candle_base.png"),
    ("ch_d_candelabra", "Праздничный канделябр", "dist/candelabra/candelabra_base.png"),
    ("ch_d_lantern", "Волшебный фонарик", "dist/lantern/lantern_base.png"),
    ("ch_d_bell", "Зимний колокольчик", "dist/bell/bell_base.png"),
    ("ch_d_star", "Путеводная звезда", "dist/star_item/star_item_base.png"),
    ("ch_d_pond", "Замёрзший пруд", "dist/frozen_pond/frozen_pond_base.png"),
    ("ch_d_snowpile", "Снежный сугроб", "dist/snow_pile/snow_pile_base.png"),
    ("ch_d_iceblock", "Ледяной кристалл", "dist/ice_block/ice_block_base.png"),
    ("ch_d_icebolt", "Морозная искра", "dist/ice_bolt/ice_bolt_base.png"),
    ("ch_d_bed", "Тёплая кроватка", "dist/bed/bed_base.png"),
    ("ch_d_cupboard", "Уютный буфет", "dist/cupboard/cupboard_base.png"),
    ("ch_d_shop", "Лавка чудес", "dist/shop/shop_base.png"),
    ("ch_d_house", "Лесной коттедж", "dist/house/house_base.png"),
]

BLDG_DAILY = [
    ("hb_d_thatch", "Зимняя избушка", "buildings/01-00-thatched-cottage"),
    ("hb_d_farm", "Заснеженная ферма", "buildings/02-02-two-storey-farmhouse"),
    ("hb_d_potter", "Гончарная мастерская", "buildings/04-01-potters-workshop"),
    ("hb_d_corner", "Угловая лавка с башней", "buildings/05-01-corner-shop-with-a-turret"),
    ("hb_d_market", "Зимний рынок", "buildings/05-03-market-hall-on-posts"),
    ("hb_d_cobbler", "Мастерская сапожника", "buildings/05-12-cobbler-with-a-giant-boot-sign"),
    ("hb_d_hatkiosk", "Киоск шляпок", "buildings/05-16-hat-kiosk"),
    ("hb_d_barbers", "Уютная цирюльня", "buildings/05-18-barbers"),
    ("hb_d_inn", "Зимний трактир", "buildings/06-03-twin-gabled-inn"),
    ("hb_d_library", "Снежная библиотека", "buildings/08-01-library"),
    ("hb_d_bandstand", "Праздничная беседка", "buildings/08-10-bandstand"),
    ("hb_d_popcorn", "Фургончик попкорна", "buildings/11-10-popcorn-wagon"),
]


def download_image(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=12) as resp:
        from io import BytesIO
        return Image.open(BytesIO(resp.read())).convert("RGBA")


def download_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=12) as resp:
        return json.loads(resp.read().decode("utf-8"))


def rgba_to_art(im, art_id, title, category, is_new=True, max_colors=20):
    arr = np.array(im)
    alpha = arr[:, :, 3]
    ys, xs = np.where(alpha >= 128)
    if len(ys) > 0:
        y0, y1 = max(0, int(ys.min()) - 1), min(arr.shape[0], int(ys.max()) + 2)
        x0, x1 = max(0, int(xs.min()) - 1), min(arr.shape[1], int(xs.max()) + 2)
        arr = arr[y0:y1, x0:x1]

    h, w = arr.shape[:2]
    bg_mask = arr[:, :, 3] < 128
    fg_rgb = arr[:, :, :3].copy()
    fg_rgb[bg_mask] = [255, 255, 255]

    opaque_pixels = fg_rgb[~bg_mask]
    unique_count = len(np.unique(opaque_pixels.reshape(-1, 3), axis=0)) if len(opaque_pixels) else 0
    if unique_count > max_colors:
        q = Image.fromarray(fg_rgb).quantize(
            colors=max_colors,
            method=Image.Quantize.MEDIANCUT,
            dither=Image.Dither.NONE,
        ).convert("RGB")
        q_arr = np.array(q)
    else:
        q_arr = fg_rgb

    palette = []
    cmap = {}
    grid = []
    for r in range(h):
        row = []
        for c in range(w):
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
        "isNew": is_new,
        "cols": w,
        "rows": h,
        "size": max(w, h),
        "palette": palette,
        "grid": grid,
    }
    art, ok, holes, smoothed, colors = clean_and_audit(art, max_colors=max_colors)
    return art if ok else None


def slice_first_building_frame(folder):
    meta = download_json(f"{BLDG_BASE}{folder}/winter.json")
    sheet = download_image(f"{BLDG_BASE}{folder}/winter.png")
    # Support Aseprite / SpriteSheet JSON formats
    frames = meta.get("frames")
    if isinstance(frames, list) and len(frames) > 0:
        fr = frames[0]["frame"]
    elif isinstance(frames, dict):
        first_key = next(iter(frames))
        fr = frames[first_key]["frame"]
    else:
        fw = meta.get("frameWidth") or meta.get("width") or sheet.width
        fh = meta.get("frameHeight") or meta.get("height") or sheet.width
        fr = {"x": 0, "y": 0, "w": fw, "h": fh}
    return sheet.crop((fr["x"], fr["y"], fr["x"] + fr["w"], fr["y"] + fr["h"]))


def main():
    # 1. Add chibi32-lib cute sprites to Library
    lib_path = os.path.join(ROOT, "js", "cards-art.js")
    prefix = "export const CARDS_ARTWORKS = "
    with open(lib_path, "r", encoding="utf-8") as f:
        existing_lib = json.loads(f.read()[len(prefix):].rstrip(";\n"))
    existing_lib = [x for x in existing_lib if not x["id"].startswith("ch_")]

    added_lib = []
    for aid, title, cat, rel in CHIBI_LIBRARY:
        try:
            im = download_image(CHIBI_BASE + rel)
            art = rgba_to_art(im, aid, title, cat, is_new=True, max_colors=18)
            if art:
                added_lib.append(art)
                print(f"LIB OK {aid}: {art['cols']}x{art['rows']}, colors={len(art['palette'])}")
        except Exception as e:
            print(f"LIB SKIP {aid}: {e}")

    all_lib = added_lib + existing_lib
    with open(lib_path, "w", encoding="utf-8") as f:
        f.write(prefix + json.dumps(all_lib, ensure_ascii=False) + ";\n")

    # 2. COMPLETELY REPLACE daily-stickers.js with brand-new GitHub winter/cozy/chibi artworks
    new_daily = []
    for aid, title, rel in CHIBI_DAILY:
        try:
            im = download_image(CHIBI_BASE + rel)
            art = rgba_to_art(im, aid, title, "Новогодняя сказка", is_new=True, max_colors=18)
            if art:
                new_daily.append(art)
                print(f"DAILY OK {aid}: {art['cols']}x{art['rows']}, colors={len(art['palette'])}")
        except Exception as e:
            print(f"DAILY SKIP {aid}: {e}")

    for aid, title, folder in BLDG_DAILY:
        try:
            im = slice_first_building_frame(folder)
            art = rgba_to_art(im, aid, title, "Новогодняя сказка", is_new=True, max_colors=20)
            if art:
                new_daily.append(art)
                print(f"BLDG OK {aid}: {art['cols']}x{art['rows']}, colors={len(art['palette'])}")
        except Exception as e:
            print(f"BLDG SKIP {aid}: {e}")

    with open(os.path.join(ROOT, "js", "daily-stickers.js"), "w", encoding="utf-8") as f:
        f.write("export const DAILY_STICKERS = " + json.dumps(new_daily, ensure_ascii=False) + ";\n")

    print(f"DONE: Library={len(all_lib)}, Brand-New Daily={len(new_daily)}")


if __name__ == "__main__":
    main()
