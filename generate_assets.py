import json
import math
import os
import re
import shutil
import urllib.request
import xml.etree.ElementTree as ET
from PIL import Image, ImageDraw

ROOT = r"D:\pop-pixel-game"
MANIFEST_PATH = os.path.join(ROOT, "asset_manifest.json")
RAW_DIR = os.path.join(ROOT, "assets_raw")
AVATAR_SRC = r"C:\Users\kisa\.gemini\antigravity\brain\a41ab56b-ac61-4d06-99e1-76764dcfdbd5\avatar_creator_1797147237514.jpg"

# Unified 16-color 16-bit palette (+ #FF00FF chroma key)
CHROMA = (255, 0, 255)
INK = (20, 16, 32)       # #141020
WHITE = (255, 255, 255)  # #FFFFFF
SILVER = (200, 212, 232) # #C8D4E8
SLATE = (104, 120, 152)  # #687898
RED = (255, 77, 109)     # #FF4D6D
CRIMSON = (184, 37, 74)  # #B8254A
ORANGE = (255, 158, 61)  # #FF9E3D
GOLD = (255, 217, 61)    # #FFD93D
OCHRE = (201, 138, 26)   # #C98A1A
BROWN = (122, 68, 40)    # #7A4428
MINT = (77, 232, 138)    # #4DE88A
GREEN = (29, 158, 99)    # #1D9E63
CYAN = (76, 201, 240)    # #4CC9F0
BLUE = (43, 108, 176)    # #2B6CB0
VIOLET = (155, 93, 229)  # #9B5DE5
PINK = (244, 162, 184)   # #F4A2B8

PALETTE = [
    INK, WHITE, SILVER, SLATE, RED, CRIMSON, ORANGE, GOLD,
    OCHRE, BROWN, MINT, GREEN, CYAN, BLUE, VIOLET, PINK
]

PIXELARTICONS_BASE = "https://cdn.jsdelivr.net/npm/pixelarticons@latest/svg/"

# Mapping of Group A icons to pixelarticons SVG filenames + fill color
ICON_SVG_MAP = {
    "icon_settings.png": ("sliders.svg", SILVER),
    "icon_nav_library.png": ("image.svg", CYAN),
    "icon_nav_daily.png": ("calendar.svg", GOLD),
    "icon_nav_create.png": ("plus.svg", MINT),
    "icon_nav_my.png": ("heart.svg", RED),
    "icon_booster_hint.png": ("search.svg", CYAN),
    "icon_booster_wand.png": ("zap.svg", VIOLET),
    "icon_booster_bomb.png": ("alert-octagon.svg", ORANGE),
    "icon_play.png": ("play.svg", MINT),
    "icon_save.png": ("download.svg", CYAN),
    "icon_restart.png": ("reload.svg", GOLD),
    "icon_gift.png": ("gift.svg", RED),
    "icon_streak_fire.png": ("sun.svg", ORANGE),
    "icon_upload_image.png": ("upload.svg", CYAN),
    "icon_sparkles.png": ("sparkles.svg", GOLD),
    "icon_back.png": ("arrow-left.svg", WHITE),
    "icon_zoom_in.png": ("zoom-in.svg", WHITE),
    "icon_zoom_out.png": ("zoom-out.svg", WHITE),
    "icon_zoom_reset.png": ("bullseye.svg", GOLD),
    "icon_close.png": ("close.svg", RED),
    "icon_check.png": ("check.svg", MINT),
    "icon_palette.png": ("paint-bucket.svg", VIOLET),
}


def add_outline(img, bg=CHROMA, outline=INK):
    w, h = img.size
    px = img.load()
    out = img.copy()
    opx = out.load()
    for y in range(h):
        for x in range(w):
            if px[x, y] == bg:
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and px[nx, ny] != bg and px[nx, ny] != outline:
                        opx[x, y] = outline
                        break
    return out


def parse_svg_to_24x24_grid(svg_text):
    """Parse pixelarticons 24x24 SVG path/rect elements onto a 24x24 boolean grid."""
    grid = [[False] * 24 for _ in range(24)]
    root = ET.fromstring(svg_text)

    def fill_rect(x, y, w, h, val=True):
        for yy in range(max(0, int(round(y))), min(24, int(round(y + h)))):
            for xx in range(max(0, int(round(x))), min(24, int(round(x + w)))):
                grid[yy][xx] = val

    for elem in root.iter():
        tag = elem.tag.split("}")[-1]
        if tag == "rect":
            x = float(elem.attrib.get("x", 0))
            y = float(elem.attrib.get("y", 0))
            w = float(elem.attrib.get("width", 0))
            h = float(elem.attrib.get("height", 0))
            fill_rect(x, y, w, h, True)
        elif tag == "path":
            d = elem.attrib.get("d", "")
            # Tokenize SVG path commands and numbers
            tokens = re.findall(r"[A-Za-z]|[-+]?\d*\.?\d+", d)
            i = 0
            cx, cy = 0.0, 0.0
            sx, sy = 0.0, 0.0
            cmd = None
            subpaths = []
            cur_poly = []

            def flush_poly():
                nonlocal cur_poly
                if len(cur_poly) >= 3:
                    subpaths.append(cur_poly)
                cur_poly = []

            while i < len(tokens):
                t = tokens[i]
                if t.isalpha():
                    cmd = t
                    i += 1
                    if cmd in ("Z", "z"):
                        flush_poly()
                        cx, cy = sx, sy
                    continue
                if cmd in ("M", "m"):
                    flush_poly()
                    x, y = float(tokens[i]), float(tokens[i + 1])
                    i += 2
                    if cmd == "m":
                        cx += x
                        cy += y
                    else:
                        cx, cy = x, y
                    sx, sy = cx, cy
                    cur_poly.append((cx, cy))
                    cmd = "L" if cmd == "M" else "l"
                elif cmd in ("L", "l"):
                    x, y = float(tokens[i]), float(tokens[i + 1])
                    i += 2
                    if cmd == "l":
                        cx += x
                        cy += y
                    else:
                        cx, cy = x, y
                    cur_poly.append((cx, cy))
                elif cmd in ("H", "h"):
                    x = float(tokens[i])
                    i += 1
                    cx = cx + x if cmd == "h" else x
                    cur_poly.append((cx, cy))
                elif cmd in ("V", "v"):
                    y = float(tokens[i])
                    i += 1
                    cy = cy + y if cmd == "v" else y
                    cur_poly.append((cx, cy))
                else:
                    i += 1
            flush_poly()

            # Rasterize subpaths using even-odd rule at pixel centers (x+0.5, y+0.5)
            for py in range(24):
                for px_ in range(24):
                    tx, ty = px_ + 0.5, py + 0.5
                    inside = False
                    for poly in subpaths:
                        n = len(poly)
                        for k in range(n):
                            x1, y1 = poly[k]
                            x2, y2 = poly[(k + 1) % n]
                            if ((y1 > ty) != (y2 > ty)) and (
                                tx < (x2 - x1) * (ty - y1) / (y2 - y1 + 1e-12) + x1
                            ):
                                inside = not inside
                    if inside:
                        grid[py][px_] = True
    return grid


def render_grid_to_icon(grid, size, fg_color):
    img24 = Image.new("RGB", (24, 24), CHROMA)
    px = img24.load()
    for y in range(24):
        for x in range(24):
            if grid[y][x]:
                px[x, y] = fg_color
    if size != 24:
        img = img24.resize((size, size), Image.NEAREST)
    else:
        img = img24
    return add_outline(img, CHROMA, INK)


def fallback_icon(filename, size):
    img = Image.new("RGB", (size, size), CHROMA)
    d = ImageDraw.Draw(img)
    s = size
    if "back" in filename:
        d.polygon([(s // 4, s // 2), (s * 5 // 8, s // 4), (s * 5 // 8, s * 3 // 4)], fill=WHITE)
        d.rectangle([s // 2, s * 3 // 8, s * 3 // 4, s * 5 // 8], fill=WHITE)
    elif "zoom_in" in filename:
        d.rectangle([s // 2 - 1, s // 4, s // 2 + 1, s * 3 // 4], fill=WHITE)
        d.rectangle([s // 4, s // 2 - 1, s * 3 // 4, s // 2 + 1], fill=WHITE)
    elif "zoom_out" in filename:
        d.rectangle([s // 4, s // 2 - 1, s * 3 // 4, s // 2 + 1], fill=WHITE)
    elif "close" in filename:
        d.line([(s // 4, s // 4), (s * 3 // 4, s * 3 // 4)], fill=RED, width=2)
        d.line([(s * 3 // 4, s // 4), (s // 4, s * 3 // 4)], fill=RED, width=2)
    elif "check" in filename:
        d.line([(s // 4, s // 2), (s * 7 // 16, s * 3 // 4), (s * 3 // 4, s // 4)], fill=MINT, width=2)
    else:
        d.ellipse([s // 4, s // 4, s * 3 // 4, s * 3 // 4], fill=GOLD)
    return add_outline(img, CHROMA, INK)


def quantize_to_palette(rgb):
    r, g, b = rgb
    # Detect magenta chroma key
    if r > 200 and g < 70 and b > 200:
        return CHROMA
    best = INK
    best_d = 10**9
    for c in PALETTE:
        d = (r - c[0]) ** 2 + (g - c[1]) ** 2 + (b - c[2]) ** 2
        if d < best_d:
            best_d = d
            best = c
    return best


def convert_avatar(dst_path):
    if not os.path.exists(AVATAR_SRC):
        img = Image.new("RGB", (64, 64), CHROMA)
        d = ImageDraw.Draw(img)
        d.ellipse([16, 20, 48, 52], fill=PINK)
        d.ellipse([14, 10, 50, 26], fill=RED)
        img = add_outline(img)
        img.save(dst_path, "PNG")
        return False
    src = Image.open(AVATAR_SRC).convert("RGB").resize((64, 64), Image.NEAREST)
    px = src.load()
    for y in range(64):
        for x in range(64):
            px[x, y] = quantize_to_palette(px[x, y])
    src.save(dst_path, "PNG")
    return True


def draw_card(filename, w, h):
    """Draw 28 distinct, charming 16-bit pixel-art library cards at exact manifest size."""
    img = Image.new("RGB", (w, h), SILVER)
    d = ImageDraw.Draw(img)

    def bg(c1, c2=None):
        d.rectangle([0, 0, w - 1, h - 1], fill=c1)
        if c2:
            for y in range(0, h, 2):
                for x in range((y // 2) % 2, w, 4):
                    d.point((x, y), fill=c2)

    def outline_fg(fg_draw_fn, bg_color):
        fg = Image.new("RGB", (w, h), CHROMA)
        fd = ImageDraw.Draw(fg)
        fg_draw_fn(fd)
        fg = add_outline(fg, CHROMA, INK)
        fpx = fg.load()
        ipx = img.load()
        for y in range(h):
            for x in range(w):
                if fpx[x, y] != CHROMA:
                    ipx[x, y] = fpx[x, y]

    if filename == "card_cat_16.png":
        bg((255, 240, 210))
        def fg(fd):
            fd.polygon([(3, 2), (6, 5), (3, 6)], fill=ORANGE)
            fd.polygon([(12, 2), (9, 5), (12, 6)], fill=ORANGE)
            fd.ellipse([3, 4, 12, 13], fill=ORANGE)
            fd.rectangle([5, 10, 10, 13], fill=WHITE)
            fd.point((6, 8), fill=INK)
            fd.point((9, 8), fill=INK)
            fd.point((7, 10), fill=PINK)
            fd.point((8, 10), fill=PINK)
        outline_fg(fg, (255, 240, 210))

    elif filename == "card_fox_24.png":
        bg((200, 232, 200))
        def fg(fd):
            fd.polygon([(4, 3), (9, 8), (5, 11)], fill=ORANGE)
            fd.polygon([(19, 3), (14, 8), (18, 11)], fill=ORANGE)
            fd.ellipse([5, 7, 18, 19], fill=ORANGE)
            fd.polygon([(7, 14), (12, 19), (16, 14)], fill=WHITE)
            fd.point((9, 12), fill=INK)
            fd.point((14, 12), fill=INK)
            fd.rectangle([11, 16, 12, 17], fill=INK)
        outline_fg(fg, (200, 232, 200))

    elif filename == "card_owl_32.png":
        bg(BLUE, (30, 60, 120))
        d.ellipse([24, 3, 28, 7], fill=GOLD)
        def fg(fd):
            fd.ellipse([8, 6, 23, 25], fill=BROWN)
            fd.ellipse([10, 14, 21, 24], fill=SILVER)
            fd.ellipse([9, 9, 15, 15], fill=WHITE)
            fd.ellipse([16, 9, 22, 15], fill=WHITE)
            fd.rectangle([11, 11, 13, 13], fill=INK)
            fd.rectangle([18, 11, 20, 13], fill=INK)
            fd.polygon([(14, 14), (17, 14), (15, 17)], fill=GOLD)
            fd.rectangle([6, 25, 25, 27], fill=OCHRE)
        outline_fg(fg, BLUE)

    elif filename == "card_dragon_48.png":
        bg(CYAN, SILVER)
        def fg(fd):
            fd.polygon([(10, 18), (18, 12), (20, 24)], fill=MINT)
            fd.polygon([(38, 18), (30, 12), (28, 24)], fill=MINT)
            fd.ellipse([14, 18, 34, 40], fill=GREEN)
            fd.ellipse([18, 24, 30, 38], fill=GOLD)
            fd.ellipse([16, 10, 32, 24], fill=MINT)
            fd.polygon([(18, 6), (20, 11), (22, 10)], fill=GOLD)
            fd.polygon([(30, 6), (28, 11), (26, 10)], fill=GOLD)
            fd.rectangle([19, 14, 21, 17], fill=INK)
            fd.rectangle([27, 14, 29, 17], fill=INK)
        outline_fg(fg, CYAN)

    elif filename == "card_flower_16.png":
        bg(CYAN)
        def fg(fd):
            fd.rectangle([7, 8, 8, 14], fill=GREEN)
            fd.polygon([(5, 11), (7, 12), (7, 14)], fill=MINT)
            fd.ellipse([4, 3, 11, 9], fill=RED)
            fd.point((6, 3), fill=CHROMA)
            fd.point((9, 3), fill=CHROMA)
            fd.point((6, 5), fill=PINK)
        outline_fg(fg, CYAN)

    elif filename == "card_mushroom_24.png":
        bg(GREEN, (20, 120, 75))
        def fg(fd):
            fd.rectangle([9, 12, 14, 20], fill=WHITE)
            fd.chord([4, 4, 19, 17], 180, 360, fill=RED)
            fd.rectangle([7, 7, 9, 9], fill=WHITE)
            fd.rectangle([13, 6, 15, 8], fill=WHITE)
            fd.rectangle([10, 10, 12, 11], fill=WHITE)
        outline_fg(fg, GREEN)

    elif filename == "card_waterfall_48.png":
        bg(CYAN)
        d.rectangle([0, 34, 47, 47], fill=BLUE)
        def fg(fd):
            fd.rectangle([4, 12, 18, 38], fill=SLATE)
            fd.rectangle([30, 12, 44, 38], fill=SLATE)
            fd.rectangle([18, 14, 30, 42], fill=CYAN)
            for y in range(16, 42, 4):
                fd.line([(20, y), (28, y)], fill=WHITE)
            fd.polygon([(8, 12), (12, 4), (16, 12)], fill=GREEN)
            fd.polygon([(32, 12), (36, 4), (40, 12)], fill=GREEN)
        outline_fg(fg, CYAN)

    elif filename == "card_sakura_64.png":
        bg(PINK, SILVER)
        d.rectangle([0, 44, 63, 63], fill=BLUE)
        def fg(fd):
            fd.rectangle([24, 26, 32, 48], fill=BROWN)
            fd.ellipse([10, 8, 42, 32], fill=PINK)
            fd.ellipse([22, 12, 54, 34], fill=RED)
            fd.ellipse([16, 14, 46, 28], fill=WHITE)
            for px_, py_ in [(12, 38), (48, 36), (38, 42), (18, 52), (44, 54)]:
                fd.rectangle([px_, py_, px_ + 1, py_ + 1], fill=PINK)
        outline_fg(fg, PINK)

    elif filename == "card_strawberry_16.png":
        bg(MINT)
        def fg(fd):
            fd.polygon([(5, 4), (10, 4), (8, 2)], fill=GREEN)
            fd.polygon([(4, 5), (11, 5), (9, 12), (6, 12)], fill=RED)
            fd.point((6, 7), fill=GOLD)
            fd.point((9, 8), fill=GOLD)
            fd.point((7, 10), fill=GOLD)
        outline_fg(fg, MINT)

    elif filename == "card_cupcake_24.png":
        bg(PINK)
        def fg(fd):
            fd.polygon([(6, 13), (17, 13), (15, 20), (8, 20)], fill=OCHRE)
            fd.ellipse([5, 7, 18, 15], fill=WHITE)
            fd.ellipse([10, 3, 13, 7], fill=RED)
            fd.point((9, 10), fill=CYAN)
            fd.point((14, 10), fill=GOLD)
        outline_fg(fg, PINK)

    elif filename == "card_ramen_32.png":
        bg(GOLD)
        def fg(fd):
            fd.chord([5, 12, 26, 28], 0, 180, fill=RED)
            fd.ellipse([5, 11, 26, 17], fill=ORANGE)
            fd.ellipse([10, 12, 14, 16], fill=WHITE)
            fd.ellipse([11, 13, 13, 15], fill=GOLD)
            fd.line([(16, 4), (24, 12)], fill=BROWN, width=2)
            fd.line([(20, 4), (26, 11)], fill=BROWN, width=2)
            fd.line([(10, 5), (10, 9)], fill=WHITE)
            fd.line([(14, 4), (14, 8)], fill=WHITE)
        outline_fg(fg, GOLD)

    elif filename == "card_bento_48.png":
        bg(OCHRE, BROWN)
        def fg(fd):
            fd.rectangle([6, 10, 41, 38], fill=CRIMSON)
            fd.rectangle([9, 13, 23, 35], fill=WHITE)
            fd.rectangle([25, 13, 38, 23], fill=ORANGE)
            fd.rectangle([25, 25, 38, 35], fill=MINT)
            fd.ellipse([13, 20, 19, 26], fill=RED)
            fd.ellipse([28, 15, 35, 21], fill=GOLD)
        outline_fg(fg, OCHRE)

    elif filename == "card_ufo_24.png":
        bg(INK)
        for sx, sy in [(3, 4), (19, 3), (5, 19), (20, 17)]:
            d.point((sx, sy), fill=WHITE)
        def fg(fd):
            fd.chord([7, 5, 16, 13], 180, 360, fill=CYAN)
            fd.ellipse([3, 10, 20, 16], fill=SILVER)
            fd.point((7, 13), fill=GOLD)
            fd.point((12, 13), fill=MINT)
            fd.point((16, 13), fill=RED)
        outline_fg(fg, INK)

    elif filename == "card_rocket_32.png":
        bg(INK)
        for sx, sy in [(4, 5), (26, 4), (7, 25), (25, 22)]:
            d.point((sx, sy), fill=SILVER)
        def fg(fd):
            fd.polygon([(15, 3), (11, 10), (20, 10)], fill=RED)
            fd.rectangle([11, 10, 20, 22], fill=WHITE)
            fd.polygon([(11, 18), (7, 23), (11, 22)], fill=RED)
            fd.polygon([(20, 18), (24, 23), (20, 22)], fill=RED)
            fd.ellipse([13, 12, 18, 17], fill=CYAN)
            fd.polygon([(13, 22), (18, 22), (15, 29)], fill=ORANGE)
            fd.polygon([(14, 22), (17, 22), (15, 26)], fill=GOLD)
        outline_fg(fg, INK)

    elif filename == "card_saturn_48.png":
        bg(INK)
        for sx, sy in [(6, 8), (38, 7), (10, 39), (40, 36), (24, 5)]:
            d.point((sx, sy), fill=WHITE)
        def fg(fd):
            fd.ellipse([14, 14, 34, 34], fill=GOLD)
            fd.line([(15, 21), (33, 21)], fill=ORANGE, width=2)
            fd.line([(16, 27), (32, 27)], fill=OCHRE, width=2)
            fd.arc([4, 18, 44, 30], 0, 180, fill=CYAN, width=3)
        outline_fg(fg, INK)

    elif filename == "card_nebula_64.png":
        bg(INK)
        def fg(fd):
            fd.ellipse([8, 12, 44, 48], fill=VIOLET)
            fd.ellipse([20, 18, 56, 52], fill=BLUE)
            fd.ellipse([18, 22, 42, 42], fill=PINK)
            fd.ellipse([26, 28, 36, 38], fill=WHITE)
        outline_fg(fg, INK)
        for sx, sy in [(10, 10), (50, 14), (14, 52), (54, 50), (32, 8), (8, 32)]:
            d.rectangle([sx, sy, sx + 1, sy + 1], fill=GOLD)

    elif filename == "card_floppy_16.png":
        bg(SLATE)
        def fg(fd):
            fd.rectangle([2, 2, 13, 13], fill=BLUE)
            fd.rectangle([4, 2, 11, 6], fill=SILVER)
            fd.rectangle([4, 8, 11, 13], fill=WHITE)
            fd.rectangle([8, 3, 9, 5], fill=BLUE)
        outline_fg(fg, SLATE)

    elif filename == "card_gamepad_24.png":
        bg(VIOLET)
        def fg(fd):
            fd.rectangle([3, 7, 20, 16], fill=SILVER)
            fd.rectangle([5, 10, 9, 12], fill=INK)
            fd.rectangle([6, 9, 8, 13], fill=INK)
            fd.rectangle([15, 10, 16, 11], fill=RED)
            fd.rectangle([17, 12, 18, 13], fill=BLUE)
        outline_fg(fg, VIOLET)

    elif filename == "card_cassette_32.png":
        bg(ORANGE, RED)
        def fg(fd):
            fd.rectangle([4, 8, 27, 23], fill=INK)
            fd.rectangle([6, 10, 25, 19], fill=GOLD)
            fd.rectangle([9, 13, 22, 17], fill=WHITE)
            fd.ellipse([10, 13, 13, 16], fill=INK)
            fd.ellipse([18, 13, 21, 16], fill=INK)
            fd.polygon([(8, 23), (23, 23), (21, 20), (10, 20)], fill=SLATE)
        outline_fg(fg, ORANGE)

    elif filename == "card_arcade_64.png":
        bg(INK)
        d.rectangle([0, 48, 63, 63], fill=VIOLET)
        def fg(fd):
            fd.rectangle([16, 8, 47, 56], fill=BLUE)
            fd.rectangle([18, 10, 45, 16], fill=RED)
            fd.rectangle([20, 18, 43, 34], fill=CYAN)
            fd.rectangle([14, 34, 49, 40], fill=SLATE)
            fd.rectangle([20, 35, 22, 38], fill=RED)
            fd.rectangle([36, 36, 38, 38], fill=GOLD)
            fd.rectangle([40, 36, 42, 38], fill=MINT)
            fd.rectangle([22, 43, 41, 52], fill=INK)
        outline_fg(fg, INK)

    elif filename == "card_heart_16.png":
        bg(PINK)
        def fg(fd):
            fd.ellipse([2, 3, 7, 8], fill=RED)
            fd.ellipse([8, 3, 13, 8], fill=RED)
            fd.polygon([(2, 6), (13, 6), (8, 13), (7, 13)], fill=RED)
            fd.point((4, 5), fill=WHITE)
            fd.point((5, 5), fill=WHITE)
        outline_fg(fg, PINK)

    elif filename == "card_smile_24.png":
        bg(CYAN)
        def fg(fd):
            fd.ellipse([4, 4, 19, 19], fill=GOLD)
            fd.rectangle([7, 9, 11, 11], fill=INK)
            fd.rectangle([13, 9, 17, 11], fill=INK)
            fd.line([(11, 10), (13, 10)], fill=INK)
            fd.arc([8, 10, 15, 16], 15, 165, fill=INK)
        outline_fg(fg, CYAN)

    elif filename == "card_ghost_32.png":
        bg(VIOLET)
        def fg(fd):
            fd.ellipse([8, 6, 23, 21], fill=WHITE)
            fd.rectangle([8, 13, 23, 24], fill=WHITE)
            fd.polygon([(8, 24), (11, 27), (14, 24)], fill=WHITE)
            fd.polygon([(14, 24), (16, 27), (18, 24)], fill=WHITE)
            fd.polygon([(18, 24), (21, 27), (23, 24)], fill=WHITE)
            fd.rectangle([11, 12, 13, 15], fill=INK)
            fd.rectangle([18, 12, 20, 15], fill=INK)
            fd.rectangle([9, 16, 11, 17], fill=PINK)
            fd.rectangle([20, 16, 22, 17], fill=PINK)
        outline_fg(fg, VIOLET)

    elif filename == "card_crown_32.png":
        bg(CRIMSON)
        def fg(fd):
            fd.polygon([(5, 22), (5, 10), (11, 16), (16, 8), (21, 16), (26, 10), (26, 22)], fill=GOLD)
            fd.rectangle([5, 21, 26, 24], fill=ORANGE)
            fd.rectangle([15, 17, 17, 19], fill=RED)
            fd.rectangle([9, 18, 10, 19], fill=CYAN)
            fd.rectangle([21, 18, 22, 19], fill=MINT)
        outline_fg(fg, CRIMSON)

    elif filename == "card_tile_24.png":
        bg(WHITE)
        for y in range(24):
            for x in range(24):
                dx = abs(x - 11.5)
                dy = abs(y - 11.5)
                if int(dx + dy) in (3, 7, 11):
                    d.point((x, y), fill=BLUE)
                elif int(max(dx, dy)) == 5:
                    d.point((x, y), fill=CYAN)
                elif dx < 2 and dy < 2:
                    d.point((x, y), fill=GOLD)

    elif filename == "card_mandala_32.png":
        bg(INK)
        cx, cy = 15.5, 15.5
        for y in range(32):
            for x in range(32):
                r = math.hypot(x - cx, y - cy)
                a = math.atan2(y - cy, x - cx)
                petal = abs(math.cos(4 * a))
                if r < 4:
                    d.point((x, y), fill=GOLD)
                elif r < 8 + 3 * petal:
                    d.point((x, y), fill=RED)
                elif r < 12 + 3 * abs(math.sin(4 * a)):
                    d.point((x, y), fill=MINT)
                elif r < 15:
                    d.point((x, y), fill=CYAN)

    elif filename == "card_kaleidoscope_48.png":
        bg(INK)
        cx, cy = 23.5, 23.5
        cols = [VIOLET, CYAN, MINT, GOLD, RED, PINK]
        for y in range(48):
            for x in range(48):
                ax, ay = abs(x - cx), abs(y - cy)
                if ax > ay:
                    ax, ay = ay, ax
                idx = int((ax * 0.4 + ay * 0.25)) % len(cols)
                if (int(ax) + int(ay)) % 7 == 0:
                    d.point((x, y), fill=INK)
                else:
                    d.point((x, y), fill=cols[idx])

    elif filename == "card_stainedglass_64.png":
        bg(INK)
        cx, cy = 31.5, 31.5
        cols = [RED, GOLD, CYAN, VIOLET, MINT, ORANGE]
        for y in range(64):
            for x in range(64):
                r = math.hypot(x - cx, y - cy)
                a = (math.atan2(y - cy, x - cx) + math.pi) / (2 * math.pi)
                if r > 30:
                    continue
                if int(r) in (6, 14, 22, 29) or int(a * 12) != int((a + 0.015) * 12):
                    d.point((x, y), fill=INK)
                else:
                    sector = int(a * 12)
                    ring = int(r // 8)
                    d.point((x, y), fill=cols[(sector + ring) % len(cols)])

    return img


def main():
    with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    os.makedirs(RAW_DIR, exist_ok=True)
    os.makedirs(os.path.join(RAW_DIR, "cards"), exist_ok=True)

    downloaded = 0
    generated_a = 0
    for item in manifest["groupA"]:
        fn = item["filename"]
        w, h = item["width"], item["height"]
        dst = os.path.join(RAW_DIR, fn)
        svg_name, fg_col = ICON_SVG_MAP.get(fn, (None, WHITE))
        ok = False
        if svg_name:
            try:
                url = PIXELARTICONS_BASE + svg_name
                with urllib.request.urlopen(url, timeout=10) as resp:
                    svg_text = resp.read().decode("utf-8")
                grid = parse_svg_to_24x24_grid(svg_text)
                img = render_grid_to_icon(grid, w, fg_col)
                img.save(dst, "PNG")
                downloaded += 1
                ok = True
            except Exception as e:
                print(f"Download/parse failed for {fn} ({svg_name}): {e}")
        if not ok:
            img = fallback_icon(fn, w)
            img.save(dst, "PNG")
            generated_a += 1

    copied_b = 0
    generated_b = 0
    for item in manifest["groupB"]:
        fn = item["filename"]
        rel = item["relativePath"].replace("assets/", "", 1)
        dst = os.path.join(RAW_DIR, rel.replace("/", os.sep))
        os.makedirs(os.path.dirname(dst), exist_ok=True)

        if fn in ("brand_logo.png", "empty_my_works.png", "banner_daily_hero.png"):
            src = os.path.join(ROOT, "assets", fn)
            if os.path.exists(src):
                shutil.copy2(src, dst)
                copied_b += 1
            else:
                img = Image.new("RGB", (item["width"], item["height"]), CHROMA if item["chromaKey"] else BLUE)
                img.save(dst, "PNG")
                generated_b += 1
        elif fn == "avatar_creator.png":
            convert_avatar(dst)
            generated_b += 1
        else:
            img = draw_card(fn, item["width"], item["height"])
            img.save(dst, "PNG")
            generated_b += 1

    print(f"Group A: downloaded={downloaded}, fallback_generated={generated_a}")
    print(f"Group B: copied={copied_b}, generated={generated_b}")
    print(f"Total={downloaded + generated_a + copied_b + generated_b}")


if __name__ == "__main__":
    main()
