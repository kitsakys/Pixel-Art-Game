"""Automated quality tests for daily-stickers.js, auto_daily_generator.py, and generators.js."""

import os
import sys
import numpy as np
from PIL import Image

sys.path.insert(0, r"D:\pop-pixel-game\scripts")
import auto_daily_generator as gen
from adaptive_optimize_catalog import choose_optimal_size

ROOT = r"D:\pop-pixel-game"


def test_daily_stickers_quality():
    stickers = gen.load_daily_stickers()
    assert len(stickers) >= 15, f"Expected >= 15 daily stickers, got {len(stickers)}"
    dates = {s.get("dateKey") for s in stickers if s.get("dateKey")}
    assert "2026-12-14" in dates, "Missing 2026-12-14 replacement"
    assert "2026-12-15" in dates, "Missing 2026-12-15 artwork"
    for s in stickers:
        assert 128 <= s["cols"] <= 200 and 128 <= s["rows"] <= 200, (
            f"{s['id']} out of 128..200 bounds: {s['cols']}x{s['rows']}"
        )
        assert len(s["palette"]) >= 7, f"{s['id']} has too few colors: {len(s['palette'])}"
    print(f"[PASS] daily-stickers.js: {len(stickers)} items, all 128..200 and >=7 colors (incl. 2026-12-14 & 2026-12-15).")


def test_choose_optimal_size():
    # Simple geometric sticker should compress cleanly to 128
    simple = np.full((300, 300, 3), 255, dtype=np.uint8)
    simple[60:240, 60:240] = [220, 60, 80]
    simple[100:200, 100:200] = [255, 210, 60]
    s_opt = choose_optimal_size(Image.fromarray(simple), candidates=(128, 150, 176, 200), is_landscape=False)
    assert s_opt in (128, 150, 176, 200) and s_opt == 128, f"Expected 128 for simple sticker, got {s_opt}"

    # High-frequency checkerboard landscape should require >= 160 and stay <= 200
    dense = np.zeros((300, 300, 3), dtype=np.uint8)
    for r in range(300):
        for c in range(300):
            dense[r, c] = [240, 240, 240] if ((r // 2 + c // 2) % 2 == 0) else [20, 30, 60]
    l_opt = choose_optimal_size(Image.fromarray(dense), candidates=(160, 180, 200), is_landscape=True)
    assert l_opt in (160, 180, 200) and l_opt == 200, f"Expected 200 for dense checkerboard, got {l_opt}"
    print(f"[PASS] choose_optimal_size: simple sticker -> {s_opt}, dense landscape -> {l_opt}.")


def test_auto_daily_generator_sizes_and_quantizer():
    assert min(gen.STICKER_SIZES) >= 128 and max(gen.STICKER_SIZES) <= 200, f"Invalid STICKER_SIZES: {gen.STICKER_SIZES}"
    assert min(gen.LANDSCAPE_SIZES) >= 160 and max(gen.LANDSCAPE_SIZES) <= 200, f"Invalid LANDSCAPE_SIZES: {gen.LANDSCAPE_SIZES}"

    # Synthetic multi-color sticker with white background and a 1px stray noise pixel
    arr = np.full((400, 400, 3), 255, dtype=np.uint8)
    for r in range(80, 320):
        for c in range(80, 320):
            arr[r, c] = [(r * 3) % 220, (c * 2) % 220, ((r + c) * 2) % 220]
    arr[200, 200] = [255, 0, 255]  # 1px stray noise
    sticker_art = gen.quantize_image_to_art(
        Image.fromarray(arr), "test_s", "Test Sticker", "Тест", "2026-12-99",
        target_size=None, max_colors=24, is_landscape=False
    )
    assert 128 <= sticker_art["cols"] <= 200 and sticker_art["cols"] == sticker_art["rows"]
    assert len(sticker_art["palette"]) >= 12, f"Too few sticker colors: {len(sticker_art['palette'])}"
    assert sticker_art["grid"][0][0] == -1, "Outer background should be -1"

    # Synthetic landscape (no -1 holes)
    land_art = gen.quantize_image_to_art(
        Image.fromarray(arr), "test_l", "Test Landscape", "Тест", "2026-12-98",
        target_size=None, max_colors=24, is_landscape=True
    )
    assert 160 <= land_art["cols"] <= 200 and land_art["cols"] == land_art["rows"]
    assert len(land_art["palette"]) >= 12, f"Too few landscape colors: {len(land_art['palette'])}"
    holes = sum(1 for row in land_art["grid"] for v in row if v == -1)
    assert holes == 0, f"Landscape should have 0 holes, got {holes}"
    print(f"[PASS] auto_daily_generator.py: sticker={sticker_art['cols']}x{sticker_art['rows']} ({len(sticker_art['palette'])} colors), landscape={land_art['cols']}x{land_art['rows']} ({len(land_art['palette'])} colors, 0 holes).")


def test_browser_generators_js():
    with open(os.path.join(ROOT, "js", "generators.js"), "r", encoding="utf-8") as f:
        src = f.read()
    tail = src.split("export function generateDailyArtwork", 1)[1]
    assert "drawShadedSticker" not in tail, "generateDailyArtwork must not use primitive 32x32 drawShadedSticker"
    assert "[150, 176, 200]" in tail, "Fallback generator should use [150, 176, 200] multi-layer landscapes"
    print("[PASS] js/generators.js: primitive 32x32 fallback removed; uses 150-200px multi-layer 16-color landscapes.")


if __name__ == "__main__":
    test_daily_stickers_quality()
    test_choose_optimal_size()
    test_auto_daily_generator_sizes_and_quantizer()
    test_browser_generators_js()
    print("ALL GENERATOR QUALITY TESTS PASSED!")
