#!/usr/bin/env python3
"""Draw icon.png: a 32x32 pixel-art scene, scaled 8x to 256x256.

The HUD the mod paints: sky, grass, the sun, and "DAY 0" on the action bar.
Run from the repository root:  python3 tools/make_icon.py
"""

from pathlib import Path

from PIL import Image

S = 32
SCALE = 8
ROOT = Path(__file__).resolve().parent.parent

SKY_TOP = (111, 157, 255, 255)
SKY_BOTTOM = (169, 204, 255, 255)
GRASS = (106, 168, 79, 255)
GRASS_DARK = (86, 140, 63, 255)
DIRT = (139, 94, 60, 255)
DIRT_DARK = (112, 74, 46, 255)
SUN = (255, 250, 190, 255)
SUN_EDGE = (255, 226, 108, 255)
CLOUD = (242, 247, 255, 255)
PANEL = (16, 19, 24, 255)
PANEL_EDGE = (154, 163, 176, 255)
TEXT = (255, 255, 255, 255)

GLYPHS = {
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
}


def draw(grid: list[list[tuple[int, int, int, int] | None]]) -> None:
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    px = img.load()
    for y, row in enumerate(grid):
        for x, color in enumerate(row):
            if color is not None:
                px[x, y] = color

    out = img.resize((S * SCALE, S * SCALE), Image.NEAREST)
    out.save(ROOT / "icon.png", optimize=True)


def main() -> None:
    grid: list[list[tuple[int, int, int, int] | None]] = [
        [None] * S for _ in range(S)
    ]

    # Sky, in four flat bands, like a limited palette.
    for y in range(26):
        t = y / 25
        band = round(t * 3) / 3
        color = tuple(
            round(SKY_TOP[i] + (SKY_BOTTOM[i] - SKY_TOP[i]) * band) for i in range(3)
        ) + (255,)
        for x in range(S):
            grid[y][x] = color

    # Sun and cloud.
    for y in range(2, 8):
        for x in range(2, 8):
            grid[y][x] = SUN_EDGE if (x in (2, 7) or y in (2, 7)) else SUN
    for x in range(21, 28):
        grid[5][x] = CLOUD
    for x in range(23, 26):
        grid[4][x] = CLOUD

    # Ground: two grass rows over dirt with a few darker pixels.
    for x in range(S):
        grid[26][x] = GRASS if x % 3 else GRASS_DARK
        grid[27][x] = GRASS_DARK
    for y in range(28, S):
        for x in range(S):
            grid[y][x] = DIRT
    for x, y in ((3, 28), (9, 30), (14, 29), (21, 31), (27, 29), (6, 31), (18, 28)):
        grid[y][x] = DIRT_DARK

    # Action bar: dark panel with a light top edge.
    for y in range(15, 26):
        for x in range(2, 30):
            grid[y][x] = PANEL
    for x in range(2, 30):
        grid[15][x] = PANEL_EDGE

    # "DAY 0", 5x7 glyphs with one pixel between them.
    x0 = 4
    y0 = 17
    for char in "DAY 0":
        if char == " ":
            x0 += 2
            continue
        glyph = GLYPHS[char]
        for gy, line in enumerate(glyph):
            for gx, bit in enumerate(line):
                if bit == "1":
                    grid[y0 + gy][x0 + gx] = TEXT
        x0 += len(glyph[0]) + 1

    draw(grid)
    size = (ROOT / "icon.png").stat().st_size
    print(f"icon.png {S * SCALE}x{S * SCALE}, {size} bytes")


if __name__ == "__main__":
    main()
