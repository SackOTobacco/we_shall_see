#!/usr/bin/env python3
"""Rebuild the galaxy map art after the view changes.

  python3 eos_remap.py view.png ids.png regions.csv game/

view.png     your new painting or render
ids.png      same size; each region one flat colour, no anti-aliasing, rest black/transparent
regions.csv  lines of  key,#RRGGBB,Display name
"""
import csv, os, sys
from PIL import Image, ImageChops, ImageFilter

FIT_W, FIT_H = 1800, 1220          # map area on screen
AREA_X, AREA_Y = 20, 180           # its top-left corner
GOLD = (224, 168, 74)
PAD = 40                           # room for the glow

def main(view_path, ids_path, csv_path, game_dir):
    view = Image.open(view_path).convert("RGBA")
    ids = Image.open(ids_path).convert("RGBA")
    if view.size != ids.size:
        sys.exit("view and ids must be the same size: %s vs %s" % (view.size, ids.size))
    k = min(FIT_W / view.width, FIT_H / view.height)
    size = (round(view.width * k), round(view.height * k))
    view = view.resize(size, Image.LANCZOS)
    ids = ids.resize(size, Image.NEAREST)
    origin = (AREA_X + (FIT_W - size[0]) // 2, AREA_Y + (FIT_H - size[1]) // 2)
    out = os.path.join(game_dir, "gui", "map")
    os.makedirs(out, exist_ok=True)
    view.save(os.path.join(out, "map_base.png"))

    black = Image.new("RGB", size)
    black.paste(ids, mask=ids.getchannel("A"))
    rows, problems = [], []
    with open(csv_path, newline="") as f:
        for line in csv.reader(f):
            if not line or line[0].startswith("#"):
                continue
            key, colour, name = [c.strip() for c in line[:3]]
            rgb = tuple(int(colour.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4))
            diff = ImageChops.difference(black, Image.new("RGB", size, rgb))
            r, g, b = diff.split()
            worst = ImageChops.lighter(ImageChops.lighter(r, g), b)
            mask = worst.point(lambda v: 255 if v <= 10 else 0)
            box = mask.getbbox()
            if not box:
                problems.append("%s: colour %s not found in ids.png" % (key, colour))
                continue
            x0, y0, x1, y1 = box[0] - PAD, box[1] - PAD, box[2] + PAD, box[3] + PAD
            m = mask.crop((x0, y0, x1, y1))
            hit = Image.new("RGBA", m.size, (255, 255, 255, 0))
            hit.putalpha(m)
            hit.save(os.path.join(out, key + "_hit.png"))
            edge = ImageChops.subtract(m.filter(ImageFilter.MaxFilter(9)), m)
            soft = edge.filter(ImageFilter.GaussianBlur(10)).point(lambda v: min(255, v * 3))
            alpha = ImageChops.lighter(ImageChops.lighter(soft, edge), m.point(lambda v: v // 6))
            glow = Image.new("RGBA", m.size, GOLD + (0,))
            glow.putalpha(alpha)
            glow.save(os.path.join(out, key + "_glow.png"))
            # label at the middle of the region, moved onto it if the middle is empty
            small = m.resize((max(1, m.width // 4), max(1, m.height // 4)), Image.NEAREST)
            pts = [(x * 4, y * 4) for y in range(small.height) for x in range(small.width)
                   if small.getpixel((x, y))]
            if not pts:
                pts = [(m.width // 2, m.height // 2)]
            cx = sum(p[0] for p in pts) / len(pts)
            cy = sum(p[1] for p in pts) / len(pts)
            lx, ly = min(pts, key=lambda p: (p[0] - cx) ** 2 + (p[1] - cy) ** 2)
            pos = (origin[0] + x0, origin[1] + y0)
            rows.append((key, name, pos, (pos[0] + lx, pos[1] + ly)))

    with open(os.path.join(game_dir, "eos_map_data.rpy"), "w", encoding="utf-8") as f:
        f.write("## made by eos_remap.py; run it again instead of editing\n")
        f.write("define eos_map_origin = %r\n" % (origin,))
        f.write("define eos_regions = {\n")
        for key, name, pos, label in rows:
            f.write('    "%s": {"name": "%s", "pos": %r, "label": %r},\n'
                    % (key, name.replace('"', "'"), pos, label))
        f.write("}\n")
    print("built %d regions into %s" % (len(rows), out))
    for p in problems:
        print("WARNING", p)

if __name__ == "__main__":
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    main(*sys.argv[1:])
