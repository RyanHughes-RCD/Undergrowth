#!/usr/bin/env python3
"""Turns the seasonal art (16x16 PixelLab pictures in design/art/seasons/, transparent PNGs) into game sprites.

    pip install pillow
    python3 tools/import_season_art.py

Each design/art/seasons/<sprite id>.png becomes Resources/Sprites/<prefix>/<sprite id>.json: one art pixel is
one game pixel, colours are reduced to at most COLORS (plus transparent), and the art is moved to stand on the
bottom row, centred (anchor 8,15, like every plant and visitor). Visitors get a second frame, a one-pixel hop,
as the other visitors have two frames. The ids are listed in design/art/handmade_sprites.json so the placeholder
generators never overwrite them. Re-running it reproduces the sprites exactly.
"""
import json
import os

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "design", "art", "seasons")
OUT = os.path.join(ROOT, "Resources", "Sprites")
ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
COLORS = 24
SIZE = 16


def grid_of(path):
    im = Image.open(path).convert("RGBA")
    assert im.size == (SIZE, SIZE), f"{path}: expected {SIZE}x{SIZE}, got {im.size}"
    px = im.load()
    opaque = [(x, y) for y in range(SIZE) for x in range(SIZE) if px[x, y][3] >= 128]
    # Reduce colours over the opaque pixels only.
    strip = Image.new("RGB", (max(1, len(opaque)), 1))
    for i, (x, y) in enumerate(opaque):
        strip.putpixel((i, 0), px[x, y][:3])
    q = strip.quantize(colors=min(COLORS, len(set(strip.getdata()))), method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    pal = q.getpalette()
    # Darkest first, so the outline is index 1, as in the other sprites.
    used = sorted(set(q.getdata()), key=lambda i: sum(pal[i * 3:i * 3 + 3]))
    index = {c: n + 1 for n, c in enumerate(used)}
    colors = ["#%02x%02x%02x" % tuple(pal[c * 3:c * 3 + 3]) for c in used]
    cells = {}
    for i, (x, y) in enumerate(opaque):
        cells[(x, y)] = index[q.getpixel((i, 0))]
    # Stand on the bottom row, centred.
    xs = [x for x, _ in cells]
    ys = [y for _, y in cells]
    dx = (SIZE - (max(xs) - min(xs) + 1)) // 2 - min(xs)
    dy = (SIZE - 1) - max(ys)
    return {(x + dx, y + dy): c for (x, y), c in cells.items()}, colors


def rows(cells, lift=0):
    out = []
    for y in range(SIZE):
        out.append("".join(ALPHABET[cells.get((x, y + lift), 0)] if 0 <= y + lift < SIZE else "." for x in range(SIZE)).replace("0", "."))
    return out


def main():
    ids = []
    for name in sorted(os.listdir(SRC)):
        if not name.endswith(".png"):
            continue
        sid = name[:-4]
        cells, colors = grid_of(os.path.join(SRC, name))
        prefix = sid.split(".")[0]
        if prefix == "visitor":
            frames = [{"rows": rows(cells), "duration": 0.6}, {"rows": rows(cells, lift=1), "duration": 0.2}]
            tags = ["visitor"]
        else:
            frames = [{"rows": rows(cells)}]
            tags = ["plant", "bud"] if prefix == "plant" else ["item"]
        data = {"id": sid, "size": [SIZE, SIZE], "anchor": [8, 15], "palette": ["transparent"] + colors, "frames": frames, "tags": tags}
        folder = os.path.join(OUT, prefix)
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, sid + ".json"), "w") as fh:
            json.dump(data, fh, indent=1)
            fh.write("\n")
        ids.append(sid)
    # Keep the generators off them.
    hm_path = os.path.join(ROOT, "design", "art", "handmade_sprites.json")
    hm = json.load(open(hm_path))
    hm["sprites"] = sorted(set(hm["sprites"]) | set(ids))
    with open(hm_path, "w") as fh:
        json.dump(hm, fh, indent=1, ensure_ascii=False)
        fh.write("\n")
    print(f"{len(ids)} sprites written")


if __name__ == "__main__":
    main()
