import json
import os
import urllib.request

ROOT = r"D:\pop-pixel-game"
RAW_APP = "https://raw.githubusercontent.com/tenheadx99/pixel_art_app/main/"
RAW_NBC = "https://raw.githubusercontent.com/loptienm/NumberByColor/main/ColoringPages/"


def argb_int_to_hex(val):
    if isinstance(val, str):
        return val.lower() if val.startswith("#") else f"#{val.lower()}"
    r = (val >> 16) & 0xFF
    g = (val >> 8) & 0xFF
    b = val & 0xFF
    return f"#{r:02x}{g:02x}{b:02x}"


def parse_pixel_art_app(rel_path, art_id, title, category, is_new=False):
    url = RAW_APP + rel_path
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    data = json.loads(urllib.request.urlopen(req, timeout=10).read().decode("utf-8"))
    w = int(data["gridWidth"])
    h = int(data["gridHeight"])
    if w > 64 or h > 64:
        return None
    flat = data["grid"]
    cmap_raw = data["colorMap"]

    # Check if 2D or 1D
    if len(flat) == h and isinstance(flat[0], list):
        rows_raw = flat
    else:
        rows_raw = [flat[r * w:(r + 1) * w] for r in range(h)]

    palette = []
    idx_map = {}
    grid = []
    for r in range(h):
        row = []
        for c in range(w):
            v = rows_raw[r][c]
            if v == 0 or v is None:
                row.append(-1)
            else:
                key = str(v)
                if key not in cmap_raw:
                    row.append(-1)
                    continue
                hx = argb_int_to_hex(cmap_raw[key])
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


def parse_number_by_color(filename, art_id, title, category, is_new=True):
    url = RAW_NBC + filename
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    data = json.loads(urllib.request.urlopen(req, timeout=10).read().decode("utf-8"))
    w = int(data["gridWidth"])
    h = int(data["gridHeight"])
    if w > 64 or h > 64:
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


NBC_LIBRARY = [
    ("cutie_frog.colorpop.json", "nbc_frog", "Милый лягушонок", "Животные"),
    ("butterfly.colorpop.json", "nbc_butterfly", "Волшебная бабочка", "Природа"),
    ("cat3.colorpop.json", "nbc_cat3", "Пушистый котёнок", "Животные"),
    ("unicorn3.colorpop.json", "nbc_unicorn3", "Единорожка", "Эмодзи"),
    ("red_panda.colorpop.json", "nbc_redpanda", "Красная панда", "Животные"),
    ("narwhal.colorpop.json", "nbc_narwhal", "Нарвал", "Животные"),
    ("axocutol.colorpop.json", "nbc_axolotl", "Аксолотль", "Животные"),
    ("pikachu.colorpop.json", "nbc_pikachu", "Пикачу", "Ретро"),
]

APP_LIBRARY = [
    # Stickers & Anime
    ("assets/pixel_art_anime/onigiri.json", "app_onigiri", "Онигири", "Еда"),
    ("assets/pixel_art_anime/sparkle_heart.json", "app_sparkleheart", "Сияющее сердце", "Эмодзи"),
    ("assets/pixel_art_anime/fox.json", "app_animefox", "Аниме-лисичка", "Животные"),
    ("assets/pixel_art_sticker/sushi_roll.json", "app_sushi", "Ролл суши", "Еда"),
    ("assets/pixel_art_sticker/pizza_01.json", "app_pizza", "Пицца пепперони", "Еда"),
    ("assets/pixel_art_sticker/burger.json", "app_burger", "Чизбургер", "Еда"),
    ("assets/pixel_art_sticker/cupcake.json", "app_cupcake", "Кексик с кремом", "Еда"),
    ("assets/pixel_art_sticker/donut_sprinkles.json", "app_donut", "Пончик с посыпкой", "Еда"),
    ("assets/pixel_art_sticker/choc_chip_cookie.json", "app_cookie", "Печенье с шоколадом", "Еда"),
    ("assets/pixel_art_sticker/taco.json", "app_taco", "Тако", "Еда"),
    ("assets/pixel_art_sticker/watermelon_slice.json", "app_watermelon", "Долька арбуза", "Еда"),
    ("assets/pixel_art_sticker/avocado.json", "app_avocado", "Авокадо", "Еда"),
    ("assets/pixel_art_sticker/game_controller.json", "app_gamepad", "Геймпад", "Ретро"),
    # Animals
    ("assets/pixel_art/panda_01.json", "app_panda", "Панда с бамбуком", "Животные"),
    ("assets/pixel_art/koala_face.json", "app_koala", "Коала", "Животные"),
    ("assets/pixel_art/hedgehog.json", "app_hedgehog", "Ёжик", "Животные"),
    ("assets/pixel_art/owl_branch.json", "app_owl", "Сова на ветке", "Животные"),
    ("assets/pixel_art/bunny_face.json", "app_bunny", "Зайка", "Животные"),
    ("assets/pixel_art/duckling.json", "app_duck", "Утёнок", "Животные"),
    ("assets/pixel_art/happy_whale.json", "app_whale", "Китёнок", "Животные"),
    ("assets/pixel_art/dolphin.json", "app_dolphin", "Дельфин", "Животные"),
    # Nature
    ("assets/pixel_art/potted_monstera.json", "app_monstera", "Монстера в горшке", "Природа"),
    ("assets/pixel_art/sunflower_face.json", "app_sunflower", "Подсолнух", "Природа"),
    ("assets/pixel_art/rainbow_01.json", "app_rainbow", "Радуга с облачком", "Природа"),
    ("assets/pixel_art/cactus_01.json", "app_cactus", "Кактус в горшке", "Природа"),
    ("assets/pixel_art/palm_island.json", "app_palm", "Остров с пальмой", "Природа"),
    ("assets/pixel_art/cherry_blossom.json", "app_cherry", "Цветущая сакура", "Природа"),
    # Space
    ("assets/pixel_art/cute_ufo.json", "app_ufo", "Милое НЛО", "Космос"),
    ("assets/pixel_art/ringed_planet.json", "app_saturn", "Планета Сатурн", "Космос"),
    ("assets/pixel_art/rocket_01.json", "app_rocket", "Космическая ракета", "Космос"),
    ("assets/pixel_art/shooting_star.json", "app_shootstar", "Падающая звезда", "Космос"),
    ("assets/pixel_art/planet_earth.json", "app_earth", "Планета Земля", "Космос"),
    ("assets/pixel_art/crescent_moon_stars.json", "app_moon", "Месяц и звёзды", "Космос"),
    # Retro & Emoji
    ("assets/pixel_art/treasure_chest.json", "app_chest", "Сундук сокровищ", "Ретро"),
    ("assets/pixel_art/vintage_key.json", "app_key", "Винтажный ключ", "Ретро"),
    ("assets/pixel_art/teacup.json", "app_teacup", "Уютная чашка чая", "Ретро"),
    ("assets/pixel_art/ghost_01.json", "app_ghost", "Привидение", "Эмодзи"),
    ("assets/pixel_art/music_notes.json", "app_music", "Музыкальные ноты", "Эмодзи"),
    # Patterns & Gems
    ("assets/pixel_art/ruby_gem.json", "app_ruby", "Рубин", "Узоры"),
    ("assets/pixel_art/amethyst_geode.json", "app_amethyst", "Аметист", "Узоры"),
    ("assets/pixel_art/lotus_mandala.json", "app_lotus", "Лотос-мандала", "Узоры"),
    ("assets/pixel_art/stained_glass_rose.json", "app_roseglass", "Витражная роза", "Узоры"),
    ("assets/pixel_art/kaleidoscope_burst.json", "app_kaleido", "Калейдоскоп", "Узоры"),
]

DAILY_GITHUB = [
    ("nbc", "jolly_elf.colorpop.json", "gh_d_elf", "Весёлый эльф", "Новогодняя сказка"),
    ("app", "assets/pixel_art/penguin.json", "gh_d_penguin", "Зимний пингвин", "Новогодняя сказка"),
    ("app", "assets/pixel_art/deer_face.json", "gh_d_deer", "Северный оленёнок", "Новогодняя сказка"),
    ("app", "assets/pixel_art/snowflake_mandala.json", "gh_d_snowmandala", "Морозный узор", "Новогодняя сказка"),
    ("app", "assets/pixel_art/arctic_mandala.json", "gh_d_arctic", "Арктическая звезда", "Новогодняя сказка"),
    ("app", "assets/pixel_art/aurora_sky.json", "gh_d_aurora", "Северное сияние", "Новогодняя сказка"),
]


def load_existing_js(path, prefix):
    with open(path, "r", encoding="utf-8") as f:
        txt = f.read()
    return json.loads(txt[len(prefix):].rstrip(";\n"))


def main():
    lib = load_existing_js(os.path.join(ROOT, "js", "cards-art.js"), "export const CARDS_ARTWORKS = ")
    lib = [x for x in lib if x["id"].startswith("pop_") or x["id"].startswith("hc_")]

    nbc_ok = 0
    for fn, aid, title, cat in NBC_LIBRARY:
        try:
            item = parse_number_by_color(fn, aid, title, cat, is_new=True)
            if item:
                lib.append(item)
                nbc_ok += 1
        except Exception as e:
            print(f"NBC skip {fn}: {e}")

    app_ok = 0
    for rel, aid, title, cat in APP_LIBRARY:
        try:
            item = parse_pixel_art_app(rel, aid, title, cat, is_new=app_ok < 8)
            if item:
                lib.append(item)
                app_ok += 1
        except Exception as e:
            print(f"APP skip {rel}: {e}")

    daily = load_existing_js(os.path.join(ROOT, "js", "daily-stickers.js"), "export const DAILY_STICKERS = ")
    daily = [x for x in daily if x["id"].startswith("daily_") or x["id"].startswith("hc_d_")]

    d_ok = 0
    for src, ref, aid, title, cat in DAILY_GITHUB:
        try:
            item = (
                parse_number_by_color(ref, aid, title, cat, is_new=True)
                if src == "nbc"
                else parse_pixel_art_app(ref, aid, title, cat, is_new=True)
            )
            if item:
                daily.append(item)
                d_ok += 1
        except Exception as e:
            print(f"Daily skip {ref}: {e}")

    with open(os.path.join(ROOT, "js", "cards-art.js"), "w", encoding="utf-8") as f:
        f.write("export const CARDS_ARTWORKS = " + json.dumps(lib, ensure_ascii=False) + ";\n")

    with open(os.path.join(ROOT, "js", "daily-stickers.js"), "w", encoding="utf-8") as f:
        f.write("export const DAILY_STICKERS = " + json.dumps(daily, ensure_ascii=False) + ";\n")

    print(f"Library total: {len(lib)} (pop/hc={len(lib)-nbc_ok-app_ok}, NumberByColor={nbc_ok}, pixel_art_app={app_ok})")
    print(f"Daily total: {len(daily)} (existing={len(daily)-d_ok}, github={d_ok})")


if __name__ == "__main__":
    main()
