import json
import os
from collections import Counter

ROOT = r"D:\pop-pixel-game"

BLACKLIST_IDS = {
    "nbc_pikachu",
    "nbc_silly",
    "nbc_butterfly",
    "nbc_cat3",
    "nbc_lickcat",
    "nbc_tulatu",
    "nbc_sunset",
    "nbc_beach",
    "nbc_d_elf3",
    "nbc_d_toboggan",
    "nbc_lollipop",
}


def hex_to_rgb(hx):
    h = hx.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def rgb_dist_sq(a, b):
    return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2


def find_outer_background_mask(grid):
    """Flood-fill -1 cells ONLY from the outer border so interior holes are detected."""
    h = len(grid)
    w = len(grid[0])
    outer = [[False] * w for _ in range(h)]
    stack = []
    for r in range(h):
        for c in (0, w - 1):
            if grid[r][c] == -1:
                stack.append((r, c))
    for c in range(w):
        for r in (0, h - 1):
            if grid[r][c] == -1:
                stack.append((r, c))
    while stack:
        r, c = stack.pop()
        if outer[r][c] or grid[r][c] != -1:
            continue
        outer[r][c] = True
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < h and 0 <= nc < w and not outer[nr][nc] and grid[nr][nc] == -1:
                stack.append((nr, nc))
    return outer


def fix_interior_holes(art):
    """Fill any enclosed -1 holes inside the sprite with majority neighbor color or white."""
    grid = [row[:] for row in art["grid"]]
    palette = list(art["palette"])
    h = len(grid)
    w = len(grid[0])

    outer = find_outer_background_mask(grid)
    holes_fixed = 0
    white_idx = None
    for i, hx in enumerate(palette):
        if hx.lower() == "#ffffff":
            white_idx = i
            break

    for r in range(h):
        for c in range(w):
            if grid[r][c] == -1 and not outer[r][c]:
                neigh = []
                for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nr, nc = r + dr, c + dc
                    if 0 <= nr < h and 0 <= nc < w and grid[nr][nc] >= 0:
                        neigh.append(grid[nr][nc])
                if neigh:
                    grid[r][c] = Counter(neigh).most_common(1)[0][0]
                else:
                    if white_idx is None:
                        white_idx = len(palette)
                        palette.append("#ffffff")
                    grid[r][c] = white_idx
                holes_fixed += 1

    art["palette"] = palette
    art["grid"] = grid
    return art, holes_fixed


def smooth_stray_pixels(art):
    """Remove isolated 1-pixel noise where >=3 orthogonal neighbors share one different color."""
    grid = [row[:] for row in art["grid"]]
    h = len(grid)
    w = len(grid[0])
    smoothed = 0

    for r in range(1, h - 1):
        for c in range(1, w - 1):
            cur = grid[r][c]
            if cur < 0:
                continue
            neigh = [grid[r - 1][c], grid[r + 1][c], grid[r][c - 1], grid[r][c + 1]]
            if any(n < 0 for n in neigh) or cur in neigh:
                continue
            counts = Counter(neigh)
            top_color, top_cnt = counts.most_common(1)[0]
            if top_cnt >= 3 and top_color >= 0:
                grid[r][c] = top_color
                smoothed += 1

    art["grid"] = grid
    return art, smoothed


def cap_palette(art, max_colors=20):
    """Merge closest RGB colors until palette length <= max_colors."""
    palette = list(art["palette"])
    grid = [row[:] for row in art["grid"]]

    # First compact unused colors
    used = sorted({v for row in grid for v in row if v >= 0})
    remap = {old: new for new, old in enumerate(used)}
    palette = [palette[old] for old in used]
    grid = [[-1 if v == -1 else remap[v] for v in row] for row in grid]

    while len(palette) > max_colors:
        counts = Counter(v for row in grid for v in row if v >= 0)
        rgbs = [hex_to_rgb(hx) for hx in palette]
        best_pair = None
        best_score = float("inf")
        for i in range(len(palette)):
            for j in range(i + 1, len(palette)):
                d = rgb_dist_sq(rgbs[i], rgbs[j])
                if d < best_score:
                    best_score = d
                    best_pair = (i, j)
        if not best_pair:
            break
        i, j = best_pair
        # Merge rarer color into more frequent color
        keep, drop = (i, j) if counts[i] >= counts[j] else (j, i)
        new_keep = keep - 1 if drop < keep else keep
        for r in range(len(grid)):
            for c in range(len(grid[r])):
                if grid[r][c] == drop:
                    grid[r][c] = new_keep
                elif grid[r][c] > drop:
                    grid[r][c] -= 1
        palette.pop(drop)

    art["palette"] = palette
    art["grid"] = grid
    return art


def clean_and_audit(art, max_colors=20):
    art, holes = fix_interior_holes(art)
    art, smoothed = smooth_stray_pixels(art)
    art = cap_palette(art, max_colors=max_colors)

    grid = art["grid"]
    h = len(grid)
    w = len(grid[0])
    outer = find_outer_background_mask(grid)
    interior_holes = sum(
        1 for r in range(h) for c in range(w) if grid[r][c] == -1 and not outer[r][c]
    )
    fg = sum(1 for row in grid for v in row if v >= 0)
    fg_ratio = fg / (w * h)
    colors = len(art["palette"])

    ok = (
        interior_holes == 0
        and 3 <= colors <= max_colors
        and 0.12 <= fg_ratio <= 1.0
    )
    return art, ok, holes, smoothed, colors


def process_catalog(path, prefix, max_colors=20):
    with open(path, "r", encoding="utf-8") as f:
        txt = f.read()
    items = json.loads(txt[len(prefix):].rstrip(";\n"))

    cleaned = []
    removed = 0
    total_holes = 0
    total_smoothed = 0
    for art in items:
        if art["id"] in BLACKLIST_IDS:
            removed += 1
            continue
        art, ok, holes, smoothed, colors = clean_and_audit(art, max_colors=max_colors)
        total_holes += holes
        total_smoothed += smoothed
        if not ok:
            removed += 1
            continue
        cleaned.append(art)

    with open(path, "w", encoding="utf-8") as f:
        f.write(prefix + json.dumps(cleaned, ensure_ascii=False) + ";\n")

    print(
        f"{os.path.basename(path)}: kept={len(cleaned)}, removed={removed}, "
        f"holes_fixed={total_holes}, stray_smoothed={total_smoothed}"
    )


def main():
    process_catalog(os.path.join(ROOT, "js", "cards-art.js"), "export const CARDS_ARTWORKS = ")
    process_catalog(os.path.join(ROOT, "js", "daily-stickers.js"), "export const DAILY_STICKERS = ")


if __name__ == "__main__":
    main()
