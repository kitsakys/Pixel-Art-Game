import json
import os
import urllib.request
import numpy as np
from PIL import Image

ROOT = r"D:\pop-pixel-game"
PIXELFOOD_BASE = "https://cdn.jsdelivr.net/gh/frangeris/pixelfood@main/src/assets/icons/"
CACHE_DIR = os.path.join(ROOT, "assets_pixelfood_cache")
os.makedirs(CACHE_DIR, exist_ok=True)

PIXELFOOD_ITEMS = [
    ("pf_apple", "Спелое яблочко", "Еда", "apple"),
    ("pf_strawberry", "Сочная клубника", "Еда", "strawberry"),
    ("pf_banana", "Банан", "Еда", "banana"),
    ("pf_avocado", "Авокадо", "Еда", "avocado"),
    ("pf_pineapple", "Ананас", "Еда", "pineapple"),
    ("pf_orange", "Апельсин", "Еда", "orange"),
    ("pf_lemon", "Лимончик", "Еда", "lemon"),
    ("pf_pear", "Груша", "Еда", "pear"),
    ("pf_mango", "Манго", "Еда", "mango"),
    ("pf_grape", "Виноград", "Еда", "grape"),
    ("pf_blueberry", "Черника", "Еда", "blueberry"),
    ("pf_raspberry", "Малинка", "Еда", "raspberry"),
    ("pf_carrot", "Морковка", "Природа", "carrot"),
    ("pf_broccoli", "Брокколи", "Природа", "broccoli"),
    ("pf_corn", "Кукуруза", "Природа", "corn"),
    ("pf_pumpkin", "Тыква", "Природа", "pumpkin"),
    ("pf_mushroom", "Лесной гриб", "Природа", "mushroom"),
    ("pf_tomato", "Помидорка", "Природа", "tomato"),
    ("pf_eggplant", "Баклажан", "Природа", "eggplant"),
    ("pf_red_pepper", "Красный перчик", "Природа", "red_pepper"),
    ("pf_bread", "Свежий хлеб", "Еда", "bread"),
    ("pf_baguette", "Багет", "Еда", "baguette"),
    ("pf_cheddar", "Сыр Чеддер", "Еда", "cheddar"),
    ("pf_egg", "Яичница", "Еда", "egg"),
    ("pf_chocolate", "Шоколадка", "Еда", "chocolate"),
    ("pf_honey", "Баночка мёда", "Еда", "honey"),
    ("pf_milkshake", "Молочный коктейль", "Еда", "milkshake"),
    ("pf_coffee", "Чашка кофе", "Еда", "coffee"),
    ("pf_tea", "Чашка чая", "Еда", "tea"),
    ("pf_juice", "Апельсиновый сок", "Еда", "juice"),
    ("pf_lemonade", "Лимонад", "Еда", "lemonade"),
    ("pf_milk", "Бутылка молока", "Еда", "milk"),
    ("pf_cocktail", "Тропический коктейль", "Еда", "cocktail"),
    ("pf_shrimp", "Креветка", "Животные", "shrimp"),
    ("pf_squid", "Осьминожка", "Животные", "squid"),
    ("pf_star_anise", "Звёздочка аниса", "Узоры", "star_anise"),
]


def fetch_pixelfood(name):
    cache_path = os.path.join(CACHE_DIR, f"{name}.png")
    if os.path.exists(cache_path):
        return Image.open(cache_path).convert("RGBA")
    url = f"{PIXELFOOD_BASE}{name}.png"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = resp.read()
    with open(cache_path, "wb") as f:
        f.write(data)
    return Image.open(cache_path).convert("RGBA")


def convert_native_pixelart(im, max_colors=16):
    # Preserve native pixel grid without blurry resampling!
    w, h = im.size
    arr = np.array(im)
    bg_mask = arr[:, :, 3] < 128

    fg_rgb = arr[:, :, :3].copy()
    fg_rgb[bg_mask] = [255, 255, 255]

    # Only quantize if unique opaque colors > max_colors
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
    return w, h, palette, grid


def main():
    with open(os.path.join(ROOT, "js", "cards-art.js"), "r", encoding="utf-8") as f:
        txt = f.read()
    prefix = "export const CARDS_ARTWORKS = "
    existing = json.loads(txt[len(prefix):].rstrip(";\n"))
    existing = [x for x in existing if x["id"].startswith("pop_") or x["id"].startswith("hc_")]

    added = []
    for art_id, title, cat, name in PIXELFOOD_ITEMS:
        try:
            im = fetch_pixelfood(name)
            w, h, pal, grd = convert_native_pixelart(im, max_colors=16)
            added.append({
                "id": art_id,
                "title": title,
                "category": cat,
                "isNew": len(added) < 6,
                "cols": w,
                "rows": h,
                "size": max(w, h),
                "palette": pal,
                "grid": grd,
            })
        except Exception as e:
            print(f"Skip {art_id}: {e}")

    all_lib = existing + added
    with open(os.path.join(ROOT, "js", "cards-art.js"), "w", encoding="utf-8") as f:
        f.write(prefix + json.dumps(all_lib, ensure_ascii=False) + ";\n")

    print(f"Total clean Library artworks: {len(all_lib)} (pop/hc={len(existing)}, pixelfood={len(added)})")


if __name__ == "__main__":
    main()
