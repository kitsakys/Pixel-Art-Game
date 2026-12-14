import json
import os
import urllib.request
from collections import Counter
from pixel_compiler import clean_and_audit

ROOT = r"D:\pop-pixel-game"
BASE = "https://raw.githubusercontent.com/SoCalled-Panda/pixelhaven/main/public/artwork/"

SCENES = [
    ("ph_sakura_temple", "Храм в сакуре", "Природа", "sakura-temple", 64),
    ("ph_aurora_fjord", "Северный фьорд", "Природа", "aurora-fjord", 64),
    ("ph_turquoise_cove", "Бирюзовая бухта", "Природа", "turquoise-cove", 64),
    ("ph_floating_tree", "Парящее дерево", "Природа", "floating-tree", 64),
    ("ph_sunset_sail", "Парус на закате", "Природа", "hd-sunset-sail", 64),
    ("ph_mountain_dawn", "Рассвет в горах", "Природа", "hd-mountain-dawn", 64),
    ("ph_aurora_night", "Северное сияние", "Космос", "hd-aurora-night", 64),
    ("ph_rose_glow", "Сияющая роза", "Узоры", "hd-rose-glow", 48),
    ("ph_city_night", "Ночной мегаполис", "Ретро", "hd-city-night", 64),
    ("ph_desert_dusk", "Закат в пустыне", "Природа", "hd-desert-dusk", 64),
    ("ph_forest_light", "Свет в лесу", "Природа", "hd-forest-light", 64),
    ("ph_lily_pond", "Пруд с лилиями", "Природа", "hd-lily-pond", 64),
]


def decode_pixelhaven(slug, target_size):
    url = f"{BASE}{slug}/manifest.json"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    data = json.loads(urllib.request.urlopen(req, timeout=12).read().decode("utf-8"))
    w = int(data["width"])
    h = int(data["height"])
    palette = [c.lower() for c in data["palette"]]
    rle_rows = data["rle"]

    full = []
    for y, row_str in enumerate(rle_rows):
        row = []
        for pos in range(0, len(row_str), 4):
            idx = int(row_str[pos:pos + 2], 36)
            run = int(row_str[pos + 2:pos + 4], 36)
            row.extend([idx] * run)
        full.append(row[:w])

    # Clean block-mode downsampling from 128x128 to target_size (64 or 48)
    step_y = h / target_size
    step_x = w / target_size
    down = []
    for r in range(target_size):
        r0 = int(r * step_y)
        r1 = max(r0 + 1, int((r + 1) * step_y))
        out_row = []
        for c in range(target_size):
            c0 = int(c * step_x)
            c1 = max(c0 + 1, int((c + 1) * step_x))
            block = [full[rr][cc] for rr in range(r0, min(h, r1)) for cc in range(c0, min(w, c1))]
            most_common = Counter(block).most_common(1)[0][0]
            out_row.append(most_common)
        down.append(out_row)

    return palette, down


def main():
    lib_path = os.path.join(ROOT, "js", "cards-art.js")
    prefix = "export const CARDS_ARTWORKS = "
    with open(lib_path, "r", encoding="utf-8") as f:
        existing = json.loads(f.read()[len(prefix):].rstrip(";\n"))

    # Remove old ph_* before re-importing
    existing = [x for x in existing if not x["id"].startswith("ph_")]

    added = []
    for art_id, title, cat, slug, sz in SCENES:
        try:
            pal, grd = decode_pixelhaven(slug, sz)
            art = {
                "id": art_id,
                "title": title,
                "category": cat,
                "isNew": len(added) < 4,
                "cols": sz,
                "rows": sz,
                "size": sz,
                "palette": pal,
                "grid": grd,
            }
            art, ok, holes, smoothed, colors = clean_and_audit(art, max_colors=20)
            if ok:
                added.append(art)
                print(f"OK {art_id} ({sz}x{sz}): colors={colors}, holes_fixed={holes}, smoothed={smoothed}")
            else:
                print(f"REJECTED {art_id}")
        except Exception as e:
            print(f"ERROR {art_id}: {e}")

    all_lib = existing + added
    with open(lib_path, "w", encoding="utf-8") as f:
        f.write(prefix + json.dumps(all_lib, ensure_ascii=False) + ";\n")

    print(f"Total Library artworks: {len(all_lib)} (existing={len(existing)}, pixelhaven={len(added)})")


if __name__ == "__main__":
    main()
