import json
import os
import urllib.request

ROOT = r"D:\pop-pixel-game"
RAW_NBC = "https://raw.githubusercontent.com/loptienm/NumberByColor/main/ColoringPages/"

NBC_LIBRARY = [
    ("cutie_frog.colorpop.json", "nbc_frog", "Милый лягушонок", "Животные"),
    ("butterfly.colorpop.json", "nbc_butterfly", "Волшебная бабочка", "Природа"),
    ("cat3.colorpop.json", "nbc_cat3", "Пушистый котёнок", "Животные"),
    ("licking_cat.colorpop.json", "nbc_lickcat", "Котик с лапкой", "Животные"),
    ("unicorn3.colorpop.json", "nbc_unicorn3", "Единорожка", "Эмодзи"),
    ("red_panda.colorpop.json", "nbc_redpanda", "Красная панда", "Животные"),
    ("narwhal.colorpop.json", "nbc_narwhal", "Нарвал", "Животные"),
    ("axocutol.colorpop.json", "nbc_axolotl", "Аксолотль", "Животные"),
    ("pink_flamingo.colorpop.json", "nbc_flamingo", "Розовый фламинго", "Животные"),
    ("pikachu.colorpop.json", "nbc_pikachu", "Пикачу", "Ретро"),
    ("tulatu.colorpop.json", "nbc_tulatu", "Волшебный зверёк", "Ретро"),
    ("palm_tree.colorpop.json", "nbc_palm", "Пальма на острове", "Природа"),
    ("rainbow.colorpop.json", "nbc_rainbow", "Яркая радуга", "Природа"),
    ("super_sunset.colorpop.json", "nbc_sunset", "Закат над морем", "Природа"),
    ("the_beach.colorpop.json", "nbc_beach", "Солнечный пляж", "Природа"),
    ("lollipop.colorpop.json", "nbc_lollipop", "Сладкий леденец", "Еда"),
    ("yummy_lollipop.colorpop.json", "nbc_yummypop", "Радужный чупа-чупс", "Еда"),
    ("smore_s.colorpop.json", "nbc_smores", "Зефирка сморс", "Еда"),
    ("jackolantern.colorpop.json", "nbc_pumpkin", "Весёлая тыква", "Эмодзи"),
    ("silly_toilet_paper.colorpop.json", "nbc_silly", "Весёлый рулончик", "Эмодзи"),
]

NBC_DAILY = [
    ("christmas_elf.colorpop.json", "nbc_d_elf1", "Новогодний эльф", "Новогодняя сказка"),
    ("jolly_elf.colorpop.json", "nbc_d_elf2", "Весёлый эльф", "Новогодняя сказка"),
    ("elf_on_the_shelf.colorpop.json", "nbc_d_elf3", "Эльф на полке", "Новогодняя сказка"),
    ("santa.colorpop.json", "nbc_d_santa1", "Дед Мороз", "Новогодняя сказка"),
    ("chubby_santa.colorpop.json", "nbc_d_santa2", "Добрый Санта", "Новогодняя сказка"),
    ("santas_sleigh.colorpop.json", "nbc_d_sleigh", "Новогодние сани", "Новогодняя сказка"),
    ("reindeer.colorpop.json", "nbc_d_reindeer", "Северный олень", "Новогодняя сказка"),
    ("rudolph.colorpop.json", "nbc_d_rudolph1", "Оленёнок Рудольф", "Новогодняя сказка"),
    ("rudolph_standing.colorpop.json", "nbc_d_rudolph2", "Снежный оленёнок", "Новогодняя сказка"),
    ("cold_penguin.colorpop.json", "nbc_d_peng1", "Пингвин в шапке", "Новогодняя сказка"),
    ("mega_penguin.colorpop.json", "nbc_d_peng2", "Пушистый пингвин", "Новогодняя сказка"),
    ("waddling_penguin.colorpop.json", "nbc_d_peng3", "Весёлый пингвинёнок", "Новогодняя сказка"),
    ("igloo.colorpop.json", "nbc_d_igloo", "Снежное иглу", "Новогодняя сказка"),
    ("red_present.colorpop.json", "nbc_d_present", "Красный подарок", "Новогодняя сказка"),
    ("snowman.colorpop.json", "nbc_d_snowman", "Зимний снеговик", "Новогодняя сказка"),
    ("squished_tree.colorpop.json", "nbc_d_tree1", "Пушистая ёлочка", "Новогодняя сказка"),
    ("xmastree.colorpop.json", "nbc_d_tree2", "Нарядная ёлка", "Новогодняя сказка"),
    ("stocking.colorpop.json", "nbc_d_stocking", "Праздничный носочек", "Новогодняя сказка"),
    ("toboggan.colorpop.json", "nbc_d_toboggan", "Зимние санки", "Новогодняя сказка"),
]


def parse_number_by_color(filename, art_id, title, category, is_new=True):
    url = RAW_NBC + filename
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    data = json.loads(urllib.request.urlopen(req, timeout=10).read().decode("utf-8"))
    w = int(data["gridWidth"])
    h = int(data["gridHeight"])
    if w > 72 or h > 72:
        return None
    pal_dict = data["palette"]
    rows_raw = data["grid"]

    palette = []
    idx_map = {}
    grid = []
    for r in range(h):
        row_str = rows_raw[r]
        row = []
        for c in range(w):
            ch = row_str[c]
            if ch == "." or ch == " " or ch not in pal_dict:
                row.append(-1)
            else:
                hx = pal_dict[ch].lower()
                if hx not in idx_map:
                    idx_map[hx] = len(palette)
                    palette.append(hx)
                row.append(idx_map[hx])
        grid.append(row)

    return {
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


def load_existing_js(path, prefix):
    with open(path, "r", encoding="utf-8") as f:
        txt = f.read()
    return json.loads(txt[len(prefix):].rstrip(";\n"))


def main():
    lib = load_existing_js(os.path.join(ROOT, "js", "cards-art.js"), "export const CARDS_ARTWORKS = ")
    lib = [x for x in lib if x["id"].startswith("pop_") or x["id"].startswith("hc_")]

    nbc_lib_ok = 0
    for fn, aid, title, cat in NBC_LIBRARY:
        try:
            item = parse_number_by_color(fn, aid, title, cat, is_new=nbc_lib_ok < 8)
            if item:
                lib.append(item)
                nbc_lib_ok += 1
        except Exception as e:
            print(f"Skip lib {fn}: {e}")

    daily = load_existing_js(os.path.join(ROOT, "js", "daily-stickers.js"), "export const DAILY_STICKERS = ")
    daily = [x for x in daily if x["id"].startswith("daily_") or x["id"].startswith("hc_d_")]

    nbc_daily_ok = 0
    for fn, aid, title, cat in NBC_DAILY:
        try:
            item = parse_number_by_color(fn, aid, title, cat, is_new=True)
            if item:
                daily.append(item)
                nbc_daily_ok += 1
        except Exception as e:
            print(f"Skip daily {fn}: {e}")

    with open(os.path.join(ROOT, "js", "cards-art.js"), "w", encoding="utf-8") as f:
        f.write("export const CARDS_ARTWORKS = " + json.dumps(lib, ensure_ascii=False) + ";\n")

    with open(os.path.join(ROOT, "js", "daily-stickers.js"), "w", encoding="utf-8") as f:
        f.write("export const DAILY_STICKERS = " + json.dumps(daily, ensure_ascii=False) + ";\n")

    print(f"Clean Library: {len(lib)} (pop/hc={len(lib)-nbc_lib_ok}, NumberByColor={nbc_lib_ok})")
    print(f"Clean Daily: {len(daily)} (pop/hc={len(daily)-nbc_daily_ok}, NumberByColor={nbc_daily_ok})")


if __name__ == "__main__":
    main()
