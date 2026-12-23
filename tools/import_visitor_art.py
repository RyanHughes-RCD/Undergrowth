#!/usr/bin/env python3
"""Turns the visitors' and mementos' PixelLab pictures into game sprites.

    pip install pillow
    python3 tools/import_visitor_art.py

The pictures were generated with PixelLab (Pixen model, transparent background, black outline) at the
sprite's own size, so one picture pixel is one game pixel. They live in design/art/visitors/<id>.png and
design/art/mementos/<id>.png, one per animal in Content/visitors.json.

- visitor.<id>: trimmed to the art and standing on its bottom row (anchor at the feet), facing left (the
  game mirrors it when it walks right). Those drawn in flight get a second frame one pixel higher, so they hover.
- memento.<id>: the keepsake the visitor leaves (its first memento), centred on a 16x16 icon.

Colours are reduced to at most COLORS (plus transparent). Every id is listed in
design/art/handmade_sprites.json, so the placeholder generators never draw over them.
Re-running this reproduces the sprites exactly.
"""
import json
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_placeholders import ALPHABET, OUT  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COLORS = 24
HOVER = {"firefly", "moth", "bumble", "hummingbird", "glasswing", "prism-moth"}   # drawn in flight: two hover frames
MIRROR = set()          # pictures drawn facing right, flipped so the art faces left like the rest


def load(path, mirror=False):
    im = Image.open(path).convert("RGBA")
    if mirror:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    # hard alpha: pixel art has no half-transparent pixels in the game
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            px[x, y] = (r, g, b, 255) if a >= 128 else (0, 0, 0, 0)
    box = im.getchannel("A").getbbox()
    return im.crop(box)


def indexed(im):
    """(palette, rows) for an RGBA picture: colours reduced to COLORS, darkest first after transparent."""
    rgb = Image.new("RGB", im.size, (0, 0, 0))
    rgb.paste(im, mask=im.getchannel("A"))
    q = rgb.quantize(colors=COLORS, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    qp = q.getpalette()[: COLORS * 3]
    alpha = im.getchannel("A").load()
    qpx = q.load()
    used = sorted({qpx[x, y] for y in range(im.height) for x in range(im.width) if alpha[x, y]},
                  key=lambda i: sum(qp[i * 3: i * 3 + 3]))
    slot = {c: n + 1 for n, c in enumerate(used)}
    palette = ["transparent"] + ["#%02x%02x%02x" % tuple(qp[i * 3: i * 3 + 3]) for i in used]
    grid = [[slot[qpx[x, y]] if alpha[x, y] else 0 for x in range(im.width)] for y in range(im.height)]
    return palette, grid


def place(grid, w, h, ox, oy):
    out = [[0] * w for _ in range(h)]
    for y, row in enumerate(grid):
        for x, v in enumerate(row):
            if 0 <= y + oy < h and 0 <= x + ox < w:
                out[y + oy][x + ox] = v
    return out


def rows(grid):
    return ["".join("." if v == 0 else ALPHABET[v] for v in row) for row in grid]


def save(sprite_id, size, anchor, palette, frames, tags):
    data = {"id": sprite_id, "size": list(size), "anchor": list(anchor), "palette": palette, "frames": frames, "tags": tags}
    folder = os.path.join(OUT, sprite_id.split(".")[0])
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, sprite_id + ".json"), "w") as fh:
        json.dump(data, fh, indent=1)
        fh.write("\n")


def visitor(vid):
    im = load(os.path.join(ROOT, "design/art/visitors", vid + ".png"), vid in MIRROR)
    palette, grid = indexed(im)
    fly = vid in HOVER
    w = max(16, im.width + im.width % 2)
    h = max(16, im.height + (1 if fly else 0))
    ox = (w - im.width) // 2
    base = place(grid, w, h, ox, h - im.height)
    if fly:
        frames = [{"rows": rows(base), "duration": 0.35},
                  {"rows": rows(place(grid, w, h, ox, h - im.height - 1)), "duration": 0.35}]
    else:
        frames = [{"rows": rows(base)}]
    save("visitor." + vid, (w, h), (w // 2, h - 1), palette, frames, ["visitor"])


def memento(vid):
    im = load(os.path.join(ROOT, "design/art/mementos", vid + ".png"))
    palette, grid = indexed(im)
    w, h = max(16, im.width), max(16, im.height)
    g = place(grid, w, h, (w - im.width) // 2, (h - im.height) // 2)
    save("memento." + vid, (w, h), (w // 2, h // 2), palette, [{"rows": rows(g)}], ["memento"])


def main():
    with open(os.path.join(ROOT, "Resources/Content/visitors.json")) as fh:
        ids = [v["id"].split(".", 1)[1] for v in json.load(fh)]
    # Only visitors with a picture here (the seasonal ones come from tools/import_season_art.py).
    ids = [i for i in ids if os.path.exists(os.path.join(ROOT, "design/art/visitors", i + ".png"))]
    for vid in ids:
        visitor(vid)
        memento(vid)
    print(f"{len(ids)} visitors and {len(ids)} mementos")


if __name__ == "__main__":
    main()
