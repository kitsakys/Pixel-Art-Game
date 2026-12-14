"""Automated quality tests for daily-stickers.js, auto_daily_generator.py, and generators.js."""

import json
import os
import sys
import numpy as np
from PIL import Image

sys.path.insert(0, r"D:\pop-pixel-game\scripts")
import auto_daily_generator as gen

ROOT = r"D:\pop-pixel-game"


def test_daily_stickers_quality():
    stickers = gen.load_daily_stickers()
    assert len(stickers) >= 15, f"Expected >= 15 daily stickers, got {len(stickers)}"
    dates = {s.get("dateKey") for s in stickers if s.get("dateKey")}
    assert "2026-12-14" in dates, "Missing 2026-12-14 replacement"
    assert "2026-12-15" in dates, "Missing 2026-12-15 artwork"
    for s in stickers:
        assert s["cols"] >= 200 and s["rows"] >= 200, f"{s['id']} too small: {s['cols']}x{s['rows']}"
        assert len(s["palette"]) >= 10, f"{s['id']} has too few colors: {len(s['palette'])}"
    print(f"[PASS] daily-stickers.js: {len(stickers)} items, all >=200x200 and >=10 colors (incl. 2026-12-14 & 2026-12-15).")


def test_auto_daily_generator_sizes_and_quantizer():
    assert min(gen.STICKER_SIZES) >= 240, f"STICKER_SIZES too small: {gen.STICKER_SIZES}"
    assert min(gen.LANDSCAPE_SIZES) >= 300, f"LANDSCAPE_SIZES too small: {gen.LANDSCAPE_SIZES}"

    # Synthetic multi-color sticker with white background and a 1px stray noise pixel
    arr = np.full((400, 400, 3), 255, dtype=np.uint8)
    for r in range(80, 320):
        for c in range(80, 320):
            arr[r, c] = [(r * 3) % 220, (c * 2) % 220, ((r + c) * 2) % 220]
    arr[200, 200] = [255, 0, 255]  # 1px stray noise
    sticker_art = gen.quantize_image_to_art(
        Image.fromarray(arr), "test_s", "Test Sticker", "Тест", "2026-12-99",
        target_size=300, max_colors=24, is_landscape=False
    )
    assert sticker_art["cols"] == 300 and sticker_art["rows"] == 300
    assert len(sticker_art["palette"]) >= 12, f"Too few sticker colors: {len(sticker_art['palette'])}"
    assert sticker_art["grid"][0][0] == -1, "Outer background should be -1"

    # Synthetic landscape (no -1 holes)
    land_art = gen.quantize_image_to_art(
        Image.fromarray(arr), "test_l", "Test Landscape", "Тест", "2026-12-98",
        target_size=320, max_colors=24, is_landscape=True
    )
    assert land_art["cols"] == 320 and land_art["rows"] == 320
    assert len(land_art["palette"]) >= 12, f"Too few landscape colors: {len(land_art['palette'])}"
    holes = sum(1 for row in land_art["grid"] for v in row if v == -1)
    assert holes == 0, f"Landscape should have 0 holes, got {holes}"
    print(f"[PASS] auto_daily_generator.py: sticker=300x300 ({len(sticker_art['palette'])} colors), landscape=320x320 ({len(land_art['palette'])} colors, 0 holes).")


def test_browser_generators_js():
    with open(os.path.join(ROOT, "js", "generators.js"), "r", encoding="utf-8") as f:
        src = f.read()
    # Ensure generateDailyArtwork no longer calls primitive 32x32 drawShadedSticker
    tail = src.split("export function generateDailyArtwork", 1)[1]
    assert "drawShadedSticker" not in tail, "generateDailyArtwork must not use primitive 32x32 drawShadedSticker"
    assert "[160, 200, 240]" in tail, "Fallback generator should use 160/200/240 multi-layer landscapes"
    print("[PASS] js/generators.js: primitive 32x32 fallback removed; uses 160-240px multi-layer 16-color landscapes.")


if __name__ == "__main__":
    test_daily_stickers_quality()
    test_auto_daily_generator_sizes_and_quantizer()
    test_browser_generators_js()
    print("ALL GENERATOR QUALITY TESTS PASSED!")
