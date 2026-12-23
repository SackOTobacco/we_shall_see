#!/usr/bin/env python3
"""Derive per-region centre coordinates from the artist's centre-pointer art.

The artist marks each region's centre with a small black dot on a transparent
layer (exported as regions_centerpointeronly.png). This script finds those dots,
reads which region each sits in from the flat colour layer (regions.png), maps
the colour to a game key via tools/regions.csv, and prints an eos_region_center
dict in game space (the art is 7680x4320; the game is 3840x2160, so coords /2).

Only regions that are actually painted in regions.png resolve (exact colour
match). Dots in not-yet-painted regions are reported as UNMATCHED -- paint the
territory, re-export regions.png, and re-run to pick them up.

Usage:
    python3 tools/center_pointers.py \
        --dots   /path/regions_centerpointeronly.png \
        --colour /path/regions.png

Defaults point at ~/Downloads/digitalpainting/clip/.
"""
import argparse
import csv
import os
from collections import Counter

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
CSV = os.path.join(HERE, "regions.csv")
CLIP = os.path.expanduser("~/Downloads/digitalpainting/clip")

# tools/regions.csv uses long keys; the game uses these short keys.
ALIAS = {
    "empire_of_suzerain": "suzerain", "kingdom_of_the_eternal_star": "eternal",
    "kingdom_of_aeteran": "aeteran", "zereck_domain": "zereck",
    "principality_of_balterland": "balterland", "dominion_of_korinth": "korinth",
    "dominion_of_orysseus": "orysseus", "dominion_of_ventamis": "ventamis",
    "first_lunar_confederacy": "lunar", "grand_derubian_empire": "derubian",
    "kammarian_occupation_zone": "kamm_occ", "veiden": "veiden",
    "kammarian_empire": "kamm_emp", "fespian_commonwealth": "fespian",
    "divine_kingdom_of_bulgund": "bulgand", "relka": "relka",
    "independent_territories": "independent", "suprema_imperia_pulocracy": "supreme",
    "wealth_confederation": "wealth", "pure_order": "pure",
    "dopnisia_league_of_states": "deonisia", "great_quinn_empire": "great_quinn",
    "the_holy_empire_of_caetzar": "holy", "trafficton_machine_union": "machine",
    "roseniine_junta": "rosentine", "e_i_l": "eil", "s_r_t_a": "srta",
    "skjolverd_clans": "skjolverd", "veiden_colonies": "veiden_col", "cse": "cse",
    "unnat_kingdom": "unnat", "naitikata_kingdom": "naitikata",
    "yoddha_kingdom": "yoddha", "regional_defense_council_of_sirby": "sirby",
    "truest_covenant": "truest", "mar_s_legion": "marx", "the_spire": "spire",
    "republic_of_polania": "rubano", "hollondark_democracy": "bathenian",
    "vho_itza": "vho_itza",
}


def load_palette():
    rows = []
    with open(CSV) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            k, hexc, name = line.split(",", 2)
            rgb = tuple(int(hexc[i:i + 2], 16) for i in (1, 3, 5))
            rows.append((k, rgb, name))
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dots", default=os.path.join(CLIP, "regions_centerpointeronly.png"))
    ap.add_argument("--colour", default=os.path.join(CLIP, "regions.png"))
    ap.add_argument("--scale", type=float, default=2.0, help="art px per game px")
    args = ap.parse_args()

    rows = load_palette()
    d = np.asarray(Image.open(args.dots).convert("RGBA"))
    reg = np.asarray(Image.open(args.colour).convert("RGBA"))
    H, W = reg.shape[:2]

    dark = (d[..., 0] < 80) & (d[..., 1] < 80) & (d[..., 2] < 80) & (d[..., 3] > 128)
    lbl, n = ndimage.label(dark)
    cent = ndimage.center_of_mass(dark, lbl, range(1, n + 1))

    def region_at(cx, cy, rad=5):
        cols = []
        for dx in range(-rad, rad + 1):
            for dy in range(-rad, rad + 1):
                x, y = cx + dx, cy + dy
                if 0 <= x < W and 0 <= y < H and reg[y, x][3] > 128:
                    c = tuple(int(v) for v in reg[y, x][:3])
                    if sum(c) > 60:
                        cols.append(c)
        return Counter(cols).most_common(1)[0][0] if cols else None

    def nearest(rgb):
        return min(rows, key=lambda r: sum((a - b) ** 2 for a, b in zip(rgb, r[1])))

    matched, unmatched = {}, []
    for (cy, cx) in cent:
        cx, cy = int(round(cx)), int(round(cy))
        gx, gy = round(cx / args.scale), round(cy / args.scale)
        col = region_at(cx, cy)
        if col is None:
            unmatched.append((gx, gy))
            continue
        k, rgb, name = nearest(col)
        dist = sum((a - b) ** 2 for a, b in zip(col, rgb)) ** 0.5
        short = ALIAS.get(k, k)
        # keep the best (lowest colour distance) dot per key
        if short not in matched or dist < matched[short][2]:
            matched[short] = (gx, gy, dist)

    print("define eos_region_center = {")
    for short in sorted(matched):
        gx, gy, _ = matched[short]
        print('    "%s": (%d, %d),' % (short, gx, gy))
    print("}")
    print("\n# %d regions resolved; %d dots unmatched (unpainted regions): %s"
          % (len(matched), len(unmatched), unmatched))


if __name__ == "__main__":
    main()
