import json
import sys
from pathlib import Path
import numpy as np
from PIL import Image

MANIFEST_PATH = Path(r"D:\pop-pixel-game\asset_manifest.json")
RAW_DIR = Path(r"D:\pop-pixel-game\assets_raw")
CLEAN_DIR = Path(r"D:\pop-pixel-game\assets_clean")

MAX_COLORS = 24
MAGENTA_DIST_THRESHOLD = 95.0
EDGE_MAGENTA_DIST_THRESHOLD = 125.0

# 16 core 16-bit pixel-art palette colors (anchored, #FF00FF-free)
CORE_PALETTE_16 = [
    (20, 16, 28),     # Deep Ink Black
    (62, 58, 80),     # Dark Slate
    (138, 134, 158),  # Mid Cool Gray
    (255, 255, 255),  # Pure White
    (255, 244, 224),  # Warm Cream
    (228, 59, 68),    # Crimson Red
    (247, 118, 34),   # Vibrant Orange
    (254, 212, 64),   # Golden Yellow
    (138, 204, 62),   # Lime Green
    (38, 148, 86),    # Emerald Green
    (44, 200, 216),   # Bright Cyan
    (48, 120, 224),   # Royal Blue
    (56, 62, 140),    # Deep Indigo
    (146, 72, 196),   # Vivid Purple
    (242, 116, 158),  # Soft Rose Pink
    (154, 92, 58),    # Warm Brown
]


def load_manifest_entries(manifest: dict) -> list[dict]:
    """Collect all asset entries from groupA and groupB in asset_manifest.json."""
    entries = []
    for group_key in ("groupA", "groupB"):
        group = manifest.get(group_key, [])
        if isinstance(group, list):
            entries.extend(group)
    return entries


def get_rel_subpath(entry: dict) -> Path:
    """Resolve relative subpath under assets_raw/ and assets_clean/ (preserving cards/)."""
    rel = entry.get("relativePath", entry["filename"]).replace("\\", "/")
    if rel.startswith("assets/"):
        rel = rel[len("assets/"):]
    return Path(rel)


def remove_chroma_key_and_halos(rgba: np.ndarray) -> np.ndarray:
    """Remove #FF00FF background, magenta/pink edge halos, and snap alpha to {0, 255}."""
    out = rgba.copy()
    rgb = out[..., :3].astype(np.float32)
    alpha = out[..., 3]

    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    dist_to_magenta = np.sqrt((r - 255.0) ** 2 + g ** 2 + (b - 255.0) ** 2)

    # Primary chroma-key mask: close to #FF00FF or strong magenta/pink (high R & B, low G)
    is_magenta = (dist_to_magenta < MAGENTA_DIST_THRESHOLD) | (
        (r > 180.0) & (b > 180.0) & (g < 100.0) & (np.abs(r - b) < 70.0)
    )

    alpha[is_magenta] = 0
    # Snap alpha strictly to 0 (< 128) or 255 (>= 128)
    alpha = np.where(alpha >= 128, 255, 0).astype(np.uint8)

    # Detect 1px opaque edge pixels adjacent (4-connected) to transparent pixels
    transparent = alpha == 0
    adj_transparent = np.zeros_like(transparent)
    adj_transparent[1:, :] |= transparent[:-1, :]
    adj_transparent[:-1, :] |= transparent[1:, :]
    adj_transparent[:, 1:] |= transparent[:, :-1]
    adj_transparent[:, :-1] |= transparent[:, 1:]
    edge_opaque = (~transparent) & adj_transparent

    # Remove residual magenta fringe on edge pixels
    edge_magenta = edge_opaque & (
        (dist_to_magenta < EDGE_MAGENTA_DIST_THRESHOLD)
        | ((r > 150.0) & (b > 150.0) & (g < 95.0) & (np.abs(r - b) < 75.0))
    )
    alpha[edge_magenta] = 0

    # Despill any subtle pink/magenta cast on remaining edge pixels
    remaining_edge = (~(alpha == 0)) & adj_transparent
    despill_mask = remaining_edge & (r > g + 35.0) & (b > g + 35.0) & (np.abs(r - b) < 80.0)
    if np.any(despill_mask):
        cap = np.minimum(255.0, g[despill_mask] + 20.0)
        out[..., 0][despill_mask] = np.minimum(r[despill_mask], cap).astype(np.uint8)
        out[..., 2][despill_mask] = np.minimum(b[despill_mask], cap).astype(np.uint8)

    out[..., 3] = alpha
    # Zero out RGB on transparent pixels so no #FF00FF lingers in alpha=0 pixels
    out[alpha == 0, :3] = 0
    return out


def prepare_rgba(raw_path: Path, chroma_key: bool) -> np.ndarray:
    """Load raw PNG as RGBA, apply chroma-key removal if enabled, and snap alpha to {0, 255}."""
    with Image.open(raw_path) as im:
        arr = np.array(im.convert("RGBA"), dtype=np.uint8)

    if chroma_key:
        return remove_chroma_key_and_halos(arr)

    arr[..., 3] = np.where(arr[..., 3] >= 128, 255, 0).astype(np.uint8)
    arr[arr[..., 3] == 0, :3] = 0
    return arr


def build_unified_palette(entries: list[dict]) -> tuple[list[tuple[int, int, int]], Image.Image]:
    """
    Build ONE shared 24-color palette:
    16 core colors + 8 harmonious tones extracted from banner_daily_hero and cards/*.png.
    """
    sampled_chunks = []
    for entry in entries:
        subpath = get_rel_subpath(entry)
        is_banner_or_card = (
            subpath.as_posix() == "banner_daily_hero.png"
            or subpath.as_posix().startswith("cards/")
        )
        if not is_banner_or_card:
            continue

        raw_path = RAW_DIR / subpath
        if not raw_path.exists():
            continue

        arr = prepare_rgba(raw_path, bool(entry.get("chromaKey", False)))
        opaque_rgb = arr[arr[..., 3] == 255, :3]
        if len(opaque_rgb) == 0:
            continue

        if len(opaque_rgb) > 4096:
            step = max(1, len(opaque_rgb) // 4096)
            opaque_rgb = opaque_rgb[::step][:4096]
        sampled_chunks.append(opaque_rgb)

    palette_colors = list(CORE_PALETTE_16)

    if sampled_chunks:
        all_samples = np.vstack(sampled_chunks)
        strip = Image.fromarray(all_samples.reshape(1, -1, 3), mode="RGB")
        quant_strip = strip.quantize(
            colors=16,
            method=Image.Quantize.MEDIANCUT,
            dither=Image.Dither.NONE,
        ).convert("RGB")
        candidates = [tuple(int(c) for c in rgb) for rgb in np.unique(np.array(quant_strip).reshape(-1, 3), axis=0)]

        # Exclude anything close to #FF00FF
        candidates = [
            c for c in candidates
            if ((c[0] - 255) ** 2 + c[1] ** 2 + (c[2] - 255) ** 2) ** 0.5 >= MAGENTA_DIST_THRESHOLD
        ]

        # Greedily select up to 8 harmonious tones maximally distinct from existing palette colors
        while len(palette_colors) < MAX_COLORS and candidates:
            existing = np.array(palette_colors, dtype=np.float32)
            best_idx = -1
            best_min_dist = -1.0
            for idx, cand in enumerate(candidates):
                cand_arr = np.array(cand, dtype=np.float32)
                min_dist = float(np.min(np.linalg.norm(existing - cand_arr, axis=1)))
                if min_dist > best_min_dist:
                    best_min_dist = min_dist
                    best_idx = idx
            if best_idx < 0 or best_min_dist < 1.0:
                break
            palette_colors.append(candidates.pop(best_idx))

    # Build Pillow "P" palette image padded with the last color (never unused black)
    flat_palette: list[int] = []
    for r, g, b in palette_colors:
        flat_palette.extend([r, g, b])
    pad_color = palette_colors[-1]
    while len(flat_palette) < 256 * 3:
        flat_palette.extend([pad_color[0], pad_color[1], pad_color[2]])

    palette_img = Image.new("P", (1, 1))
    palette_img.putpalette(flat_palette)
    return palette_colors, palette_img


def quantize_to_shared_palette(rgba: np.ndarray, palette_img: Image.Image) -> np.ndarray:
    """Quantize opaque pixels to the shared 24-color palette using dither=NONE."""
    out = rgba.copy()
    alpha = out[..., 3]
    rgb_img = Image.fromarray(out[..., :3], mode="RGB")
    quantized_rgb = rgb_img.quantize(
        palette=palette_img,
        dither=Image.Dither.NONE,
    ).convert("RGB")
    out[..., :3] = np.array(quantized_rgb, dtype=np.uint8)
    out[alpha == 0, :3] = 0
    return out


def process_assets() -> int:
    if not MANIFEST_PATH.exists():
        print(f"ERROR: Manifest not found at {MANIFEST_PATH}", file=sys.stderr)
        return 1

    with MANIFEST_PATH.open("r", encoding="utf-8") as f:
        manifest = json.load(f)

    entries = load_manifest_entries(manifest)
    if not entries:
        print("ERROR: No groupA/groupB entries found in manifest", file=sys.stderr)
        return 1

    CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    palette_colors, palette_img = build_unified_palette(entries)
    print(f"Built unified shared palette with {len(palette_colors)} colors (16 core + {len(palette_colors) - 16} banner/card tones).")

    all_passed = True
    global_colors: set[tuple[int, int, int]] = set()

    print(f"Processing {len(entries)} assets from {RAW_DIR} -> {CLEAN_DIR}\n")
    print(
        f"{'RelPath':<34} {'RawSize':<10} {'Target':<10} {'Chroma':<7} "
        f"{'AlphaSet':<10} {'Colors':<7} {'#FF00FF':<8} {'Status'}"
    )
    print("-" * 106)

    for entry in entries:
        subpath = get_rel_subpath(entry)
        rel_str = subpath.as_posix()
        raw_path = RAW_DIR / subpath
        clean_path = CLEAN_DIR / subpath
        target_w = int(entry["width"])
        target_h = int(entry["height"])
        chroma_key = bool(entry.get("chromaKey", False))

        if not raw_path.exists():
            print(f"{rel_str:<34} MISSING RAW FILE: {raw_path}")
            all_passed = False
            continue

        with Image.open(raw_path) as im:
            raw_size = f"{im.width}x{im.height}"

        # 1. Chroma-key + halo removal + strict {0, 255} alpha snap
        arr = prepare_rgba(raw_path, chroma_key)

        # 2. Quantize to ONE shared unified 24-color palette with dither=NONE
        arr = quantize_to_shared_palette(arr, palette_img)

        # 3. Resize to exact targetWidth x targetHeight strictly with NEAREST
        clean_img = Image.fromarray(arr, mode="RGBA")
        if clean_img.size != (target_w, target_h):
            clean_img = clean_img.resize((target_w, target_h), resample=Image.Resampling.NEAREST)

        clean_path.parent.mkdir(parents=True, exist_ok=True)
        clean_img.save(clean_path, format="PNG")

        # 4. Automated verification on saved output PNG
        with Image.open(clean_path) as v_im:
            v_arr = np.array(v_im.convert("RGBA"), dtype=np.uint8)
            v_w, v_h = v_im.size

        v_alphas = set(np.unique(v_arr[..., 3]).tolist())
        semi_transparent = len(v_alphas - {0, 255}) > 0

        v_opaque_rgb = v_arr[v_arr[..., 3] == 255, :3]
        if len(v_opaque_rgb) > 0:
            uniq_rgb = np.unique(v_opaque_rgb, axis=0)
            color_count = int(len(uniq_rgb))
            for rgb in uniq_rgb:
                global_colors.add((int(rgb[0]), int(rgb[1]), int(rgb[2])))
        else:
            color_count = 0

        magenta_mask = (v_arr[..., 0] == 255) & (v_arr[..., 1] == 0) & (v_arr[..., 2] == 255)
        magenta_count = int(magenta_mask.sum())

        size_ok = (v_w == target_w) and (v_h == target_h)
        alpha_ok = not semi_transparent
        colors_ok = color_count <= MAX_COLORS
        magenta_ok = magenta_count == 0

        passed = size_ok and alpha_ok and colors_ok and magenta_ok
        if not passed:
            all_passed = False

        status = "PASS" if passed else "FAIL"
        alpha_str = ",".join(str(a) for a in sorted(v_alphas))
        print(
            f"{rel_str:<34} {raw_size:<10} {f'{v_w}x{v_h}':<10} {str(chroma_key):<7} "
            f"{alpha_str:<10} {color_count:<7} {magenta_count:<8} {status}"
        )

    global_ok = len(global_colors) <= MAX_COLORS
    if not global_ok:
        all_passed = False

    print("-" * 106)
    print(f"Global unique opaque colors across all processed assets: {len(global_colors)} (limit <= {MAX_COLORS})")
    print(f"Overall verification: {'ALL ' + str(len(entries)) + ' PASSED' if all_passed else 'FAILED'}")
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(process_assets())
