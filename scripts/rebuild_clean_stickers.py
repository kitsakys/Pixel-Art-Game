import json
import os

ROOT = r"D:\pop-pixel-game"


def parse_sprite(art_id, title, category, rows, cmap, is_new=True):
    h = len(rows)
    w = len(rows[0])
    palette = []
    idx_map = {}
    grid = []
    for r in range(h):
        row = []
        for c in range(w):
            ch = rows[r][c]
            if ch == '.':
                row.append(-1)
            else:
                hx = cmap[ch]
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


HANDCRAFTED_LIBRARY = [
    parse_sprite(
        "hc_mushroom", "Весёлый мухомор", "Природа",
        [
            "........oooooo........",
            "......ooRRRRRRoo......",
            "....ooRRWWWRRRRRoo....",
            "...oRRRRWWWRRRWWRRo...",
            "..oRWWWRRRRRRRWWRRRo..",
            "..oRWWWRRRRRRRRRRRRo..",
            ".oRRRRRRRRWWWRRRRRRRo.",
            ".oRRRRRRRRWWWRRRDDDRo.",
            ".oDDDDDDDDDDDDDDDDDDo.",
            "..oooooooooooooooooo..",
            ".....oCCCCCCCCCCo.....",
            "....oCCWWCCCCCCSSo....",
            "....oCCEKCCCCCCKEo....",
            "....oCCEECCCCCCEEo....",
            "....oCCPPCCMMCCPPo....",
            "....oCCCCCCCCCCSSo....",
            ".....oCCCCCCCCSSo.....",
            ".....oCCCSSSSSSSo.....",
            "......oooooooooo......",
            "......................",
        ],
        {
            "o": "#5c1d2e", "R": "#ef4444", "D": "#b91c1c", "W": "#ffffff",
            "C": "#fef3c7", "S": "#fde68a", "E": "#1e1b4b", "K": "#ffffff",
            "P": "#fda4af", "M": "#9d174d",
        }
    ),
    parse_sprite(
        "hc_strawberry", "Клубничка", "Еда",
        [
            ".........gggg.........",
            ".......ggGGGGgg.......",
            ".....ggGGLLLLGGgg.....",
            "......gggggggggg......",
            "....ooRRRRRRRRRRoo....",
            "...oRRHHRRRRRRRRRRo...",
            "..oRRHRRRYRRRRRYRRRo..",
            "..oRRRRRRRRRRRRRRRRo..",
            "..oRRRYRRRREERRRYRRo..",
            "...oRRRRRRREERRRRRRo..",
            "...oRRRRYRRRRRRYRRRo..",
            "....oRRRRRRRRRRRRDo...",
            "....oRRRRRYRRRRRDDo...",
            ".....oRRRRRRRRRDDo....",
            "......oRRRRRRRDDo.....",
            ".......oRRRRRDDo......",
            "........ooDDDoo.......",
            "..........ooo.........",
        ],
        {
            "g": "#14532d", "G": "#22c55e", "L": "#86efac",
            "o": "#881337", "R": "#f43f5e", "H": "#fda4af",
            "D": "#be123c", "Y": "#fde047", "E": "#1e1b4b",
        }
    ),
    parse_sprite(
        "hc_donut", "Клубничный пончик", "Еда",
        [
            "......oooooooooo......",
            "....ooPPPPPPPPPPoo....",
            "...oPPHHPPPPBPPPPPo...",
            "..oPPHPPPPPPPPPYPPPo..",
            "..oPPPPYPPPPPPPPPPPo..",
            ".oPPPPPPPoBBBBooPPPPo.",
            ".oPPBPPPPo....oPPBPPo.",
            ".oPPPPPPPo....oPPPPPo.",
            ".oCCPPPPPPooooPPPPCCo.",
            ".oCCCPPPPPPPPPPPPCCCo.",
            "..oCCCCPPPPPPPPCCCCo..",
            "..oCCCCCCCCCCCCCCCCo..",
            "...oCCCCDDDDDDCCCCo...",
            "....ooDDDDDDDDDDoo....",
            "......oooooooooo......",
        ],
        {
            "o": "#7c2d12", "P": "#f472b6", "H": "#fbcfe8",
            "B": "#38bdf8", "Y": "#fde047", "C": "#fcd34d", "D": "#d97706",
        }
    ),
    parse_sprite(
        "hc_rocket", "Космо-ракета", "Космос",
        [
            ".........oooo.........",
            "........oRRRRo........",
            ".......oRRRRRRo.......",
            "......oRRRRRRRRo......",
            "......oWWWWWWWWo......",
            ".....oWWWWCCWWWWo.....",
            ".....oWWWCCCCWWWo.....",
            ".....oWWWCCCCWWWo.....",
            ".....oWWWWCCWWWWo.....",
            "....ooWWWWWWWWWWoo....",
            "...oRRoWWWWWWWWoRRo...",
            "..oRRRRoWWSSWWoRRRRo..",
            "..oRRRRoSSSSSSoRRRRo..",
            "..oRRo..oooooo..oRRo..",
            "........oOOOOo........",
            ".......oOOYYOOo.......",
            "........oYYYYo........",
            ".........oooo.........",
        ],
        {
            "o": "#1e293b", "R": "#ef4444", "W": "#f8fafc",
            "C": "#38bdf8", "S": "#cbd5e1", "O": "#f97316", "Y": "#fde047",
        }
    ),
    parse_sprite(
        "hc_heart", "Пиксель-сердце", "Эмодзи",
        [
            "...ooooo......ooooo...",
            "..oRRRRRo....oRRRRRo..",
            ".oRRHHHRRo..oRRRRRRRo.",
            ".oRRHHRRRRoORRRRRDDRo.",
            "oRRHRRRRRRRRRRRRRDDDRo",
            "oRRRRRRRRRRRRRRRRDDDRo",
            "oRRRRRRRRRRRRRRRRDDDRo",
            ".oRRRRRRRRRRRRRRDDDRo.",
            "..oRRRRRRRRRRRRDDDRo..",
            "...oRRRRRRRRRRDDDRo...",
            "....oRRRRRRRRDDDRo....",
            ".....oRRRRRRDDDRo.....",
            "......oRRRRDDDRo......",
            ".......oRRDDDRo.......",
            "........oDDDRo........",
            ".........oDRo.........",
            "..........oo..........",
        ],
        {
            "o": "#881337", "R": "#f43f5e", "H": "#fda4af",
            "D": "#be123c", "O": "#f43f5e",
        }
    ),
    parse_sprite(
        "hc_gem", "Кристалл", "Узоры",
        [
            "......oooooooooo......",
            "....ooCCCCCCCCCCoo....",
            "...oCLLCCCCCCCCBBBo...",
            "..oCLLLCCCCCCCCBBBBo..",
            ".oCLLLLCCCCCCCCBBBBBo.",
            ".oBBBBBBBBBBBBBBBBBBBo",
            "..oCCLLLLCCCCCCCCBBBo.",
            "...oCCLLLCCCCCCCBBBo..",
            "....oCCLLCCCCCCBBBo...",
            ".....oCCLCCCCCBBBo....",
            "......oCCCCCCCBBBo....",
            ".......oCCCCCBBBo.....",
            "........oCCCBBBo......",
            ".........oCCBBo.......",
            "..........oCCo........",
            "...........oo.........",
        ],
        {
            "o": "#1e3a8a", "C": "#38bdf8", "L": "#bae6fd", "B": "#0284c7",
        }
    ),
]

HANDCRAFTED_DAILY = [
    parse_sprite(
        "hc_d_gift", "Новогодний подарок", "Новогодняя сказка",
        [
            ".....ooo......ooo.....",
            "....oYYYo....oYYYo....",
            "....oYLLYooooYLLYo....",
            ".....oYYYYYYYYYYo.....",
            "..oooooooooooooooooo..",
            ".oRRRRRRYYYYYYRRRRRRo.",
            ".oRRRRRRYYYYYYRRRRRRo.",
            "..oooooooooooooooooo..",
            "..oRRRRRYYYYYYRRRRRRo.",
            "..oRRRRRYYYYYYRRRRRRo.",
            "..oYYYYYYYYYYYYYYYYYo.",
            "..oYYYYYYYYYYYYYYYYYo.",
            "..oRRRRRYYYYYYRRRRRRo.",
            "..oRRRRRYYYYYYRRRRRRo.",
            "..oDDDDDYYYYYYDDDDDDo.",
            "..oooooooooooooooooo..",
        ],
        {
            "o": "#7f1d1d", "R": "#ef4444", "D": "#b91c1c",
            "Y": "#facc15", "L": "#fef08a",
        }
    ),
    parse_sprite(
        "hc_d_bell", "Золотой колокольчик", "Новогодняя сказка",
        [
            ".........gggg.........",
            ".......ggGGGGgg.......",
            ".......ooRRRRoo.......",
            "........oooooo........",
            ".......oYYYYYYo.......",
            "......oYLLYYYYYo......",
            ".....oYYLLYYYYYYo.....",
            ".....oYYLLYYYYYYo.....",
            "....oYYYLLYYYYYYYo....",
            "....oYYYYYYYYYYYDo....",
            "...oYYYYYYYYYYYYDDo...",
            "...oDDDDDDDDDDDDDDo...",
            "....oooooooooooooo....",
            "........oYYYYo........",
            ".........oooo.........",
        ],
        {
            "g": "#14532d", "G": "#22c55e", "R": "#ef4444",
            "o": "#78350f", "Y": "#facc15", "L": "#fef08a", "D": "#d97706",
        }
    ),
    parse_sprite(
        "hc_d_candycane", "Карамельная трость", "Новогодняя сказка",
        [
            "......oooooooooo......",
            "....ooRRRRWWWRRRoo....",
            "...oRRRRRWWWWWRRRRo...",
            "..oRRRWWWRRRRRWWWRRo..",
            "..oRRWWWWo....oWWRRo..",
            "..oRRWWWRo....oRRRRo..",
            "..oRRRRRRo....oWWWoo..",
            "...oooooo.....oWWWRo..",
            "..............oRRRRo..",
            "..............oWWWoo..",
            "..............oWWWRo..",
            "..............oRRRRo..",
            "..............oWWWoo..",
            "..............oWWWRo..",
            "..............oRRRRo..",
            "...............oooo...",
        ],
        {"o": "#881337", "R": "#ef4444", "W": "#ffffff"}
    ),
    parse_sprite(
        "hc_d_candle", "Праздничная свеча", "Новогодняя сказка",
        [
            "..........oo..........",
            ".........oYYo.........",
            "........oYWWYo........",
            "........oYOOYo........",
            ".........oooo.........",
            "..........oo..........",
            ".......oooooooo.......",
            "......oWWWWWWWWo......",
            "......oWWCCCCWWo......",
            "......oRRRRRRRRo......",
            "......oRRRRRRRRo......",
            "......oRRRRRRRRo......",
            "......oRRRRDDDDo......",
            "....ooYYYYYYYYYYoo....",
            "...oYYYYYYYYYYYYYYo...",
            "....oooooooooooooo....",
        ],
        {
            "o": "#451a03", "Y": "#facc15", "O": "#f97316",
            "W": "#ffffff", "C": "#bae6fd", "R": "#ef4444", "D": "#b91c1c",
        }
    ),
    parse_sprite(
        "hc_d_mitten", "Зимняя варежка", "Новогодняя сказка",
        [
            "......oooooooo........",
            "....ooRRRRRRRRoo......",
            "...oRRHHRRRRRRRRo.....",
            "..oRRRRRRRRRWWWRRo....",
            "..oRRRRRRRRWWWWWRo....",
            "..oRRRRRRRRRWWWRRo....",
            "..oRRRRRRRRRRRRRRo.oo.",
            "..oRRRRRRRRRRRRRRoRRR.",
            "..oRRRRRRRRRRRRRRRRRo.",
            "...oRRRRRRRRRRRRRRRo..",
            "...oWWWWWWWWWWWWWWWo..",
            "...oWCCWWWWWWWWCCWWo..",
            "...oWWWWWWWWWWWWWWWo..",
            "....ooooooooooooooo...",
        ],
        {"o": "#7f1d1d", "R": "#ef4444", "H": "#fda4af", "W": "#ffffff", "C": "#bae6fd"}
    ),
    parse_sprite(
        "hc_d_star", "Рождественская звезда", "Новогодняя сказка",
        [
            ".........oooo.........",
            "........oYYYYo........",
            "........oYLLYo........",
            ".......oYYLLYYo.......",
            ".ooooooYYYLLYYYoooooo.",
            "oYYYYYYYYYLLYYYYYYYYYo",
            ".oYYYYYYYYYYYYYYYYYYo.",
            "..oYYYYYYYYYYYYYYYYo..",
            "...oYYYYYYYYYYYYYYo...",
            "...oYYYYYYYYYYYYYYo...",
            "..oYYYYYYooooYYYYYYo..",
            "..oYYYYYo....oYYYYYo..",
            ".oYYYYYo......oYYYYYo.",
            ".oooooo........oooooo.",
        ],
        {"o": "#92400e", "Y": "#facc15", "L": "#fef9c3"}
    ),
    parse_sprite(
        "hc_d_sock", "Новогодний носочек", "Новогодняя сказка",
        [
            ".....oooooooooo.....",
            "....oWWWWWWWWWWo....",
            "....oWCCWWWWCCWo....",
            "....oWWWWWWWWWWo....",
            ".....oooooooooo.....",
            ".....oRRRRRRRRo.....",
            ".....oRRGGGGGRo.....",
            ".....oRRRRRRRRo.....",
            ".....oRRYYYYRRo.....",
            ".....oRRRRRRRRo.....",
            "...ooRRRRRRRRRRo....",
            "..oRRRRRRRRRRRRo....",
            "..oWWWRRRRRRRRRo....",
            "..oWWWRRRRRRRDDo....",
            "...oooooooooooo.....",
        ],
        {"o": "#7f1d1d", "W": "#ffffff", "C": "#bae6fd", "R": "#ef4444", "D": "#b91c1c", "G": "#22c55e", "Y": "#facc15"}
    ),
    parse_sprite(
        "hc_d_ornament", "Ёлочный шарик", "Новогодняя сказка",
        [
            "........oooooo........",
            ".......oYYYYYYo.......",
            "........oooooo........",
            ".....oooBBBBBBooo.....",
            "...ooBBBLLBBBBBBBoo...",
            "..oBBLLLBBBBBBBBBBBo..",
            ".oBBLLBBBBBBBBBBBBBBBo",
            ".oBWWWWWWWWWWWWWWWWBBo",
            ".oBYYBBYYBBYYBBYYBBBBo",
            ".oBBBBBBBBBBBBBBBBBBBo",
            "..oBBBBBBBBBBBBBBBDBo.",
            "...ooBBBBBBBBBBBDBoo..",
            ".....oooBBBBBBDBoo....",
            "........oooooooo......",
        ],
        {"o": "#1e3a8a", "Y": "#facc15", "B": "#38bdf8", "L": "#bae6fd", "D": "#0284c7", "W": "#ffffff"}
    ),
    parse_sprite(
        "hc_d_snowflake", "Хрустальная снежинка", "Новогодняя сказка",
        [
            ".......oo....oo.......",
            "......oCCo..oCCo......",
            "...oo..oCooooCo..oo...",
            "..oCCo..oWWWWo..oCCo..",
            "..oCCooooWWWWooooCCo..",
            "....oWWWWLLLLWWWWo....",
            ".oo..oWWLLLLLLWWo..oo.",
            "oCCoooWWLLWWLLWWoooCCo",
            "oCCoooWWLLWWLLWWoooCCo",
            ".oo..oWWLLLLLLWWo..oo.",
            "....oWWWWLLLLWWWWo....",
            "..oCCooooWWWWooooCCo..",
            "..oCCo..oWWWWo..oCCo..",
            "...oo..oCooooCo..oo...",
            "......oCCo..oCCo......",
            ".......oo....oo.......",
        ],
        {"o": "#1e40af", "C": "#38bdf8", "L": "#bae6fd", "W": "#ffffff"}
    ),
    parse_sprite(
        "hc_d_cocoa", "Горячий какао", "Новогодняя сказка",
        [
            "......o......o........",
            ".......o......o.......",
            "....oooo....oooo......",
            "...oWWWWWWWWWWWWo.....",
            "..oWWWWWWWWWWWWWWo....",
            "..oooooooooooooooooo..",
            ".oRRRRRRRRRRRRRRRRoRo.",
            ".oRRRRRRRRRRRRRRRRo.o.",
            ".oRRRREERRRRRREERRo.o.",
            ".oRRRREERRRRRREERRooo.",
            ".oRRPPPRRRRRRRPPPRo...",
            ".oRRRRRRRRRRRRRRRRo...",
            "..oRRRRRRDDDDRRRRo....",
            "...oooooooooooooo.....",
        ],
        {"o": "#7f1d1d", "W": "#ffffff", "R": "#ef4444", "D": "#b91c1c", "E": "#1e1b4b", "P": "#fda4af"}
    ),
]


def load_existing_js(path, prefix):
    with open(path, "r", encoding="utf-8") as f:
        txt = f.read()
    return json.loads(txt[len(prefix):].rstrip(";\n"))


def main():
    lib = load_existing_js(os.path.join(ROOT, "js", "cards-art.js"), "export const CARDS_ARTWORKS = ")
    lib = [x for x in lib if x["id"].startswith("pop_")] + HANDCRAFTED_LIBRARY

    daily = load_existing_js(os.path.join(ROOT, "js", "daily-stickers.js"), "export const DAILY_STICKERS = ")
    daily = [x for x in daily if x["id"].startswith("daily_")] + HANDCRAFTED_DAILY

    with open(os.path.join(ROOT, "js", "cards-art.js"), "w", encoding="utf-8") as f:
        f.write("export const CARDS_ARTWORKS = " + json.dumps(lib, ensure_ascii=False) + ";\n")

    with open(os.path.join(ROOT, "js", "daily-stickers.js"), "w", encoding="utf-8") as f:
        f.write("export const DAILY_STICKERS = " + json.dumps(daily, ensure_ascii=False) + ";\n")

    print(f"Clean Library: {len(lib)} artworks; Clean Daily: {len(daily)} unique artworks")


if __name__ == "__main__":
    main()
