## Galaxy positions + sizes, in NEW-ART map space (3840x2160, same space as the
## fog territory art and the centre-pointers). key -> (cx, cy, rad).
## REMAPPED to the new art: the 8 painted galaxies sit exactly on their artist
## centre-pointer (eos_region_center / tools/center_pointers.py); the other 37 are
## placed by an affine fit from those 8 anchors (old base.png layout is now ONLY a
## background art layer -- no logic reads it). Sprite sizes scaled 0.82 to match.
## A galaxy appears spinning when gui/gmap/spin/<key>/f_0001.webp exists; otherwise
## it stays static. On-screen the spin frame is centered at (cx, cy) and scaled to
## width = rad * EOS_SPIN_WIDTH (see eos_galaxy_spin.rpy).

define EOS_SPIN_WIDTH = 1.225   ## rad * 2.45 (frame window) * 0.5 (5120->2560 field)

define eos_spin_layout = {
    "aeteran":     (1082.0, 598.0, 172.20),
    "zereck":      (1405.3, 500.3, 120.79),
    "balterland":  (1623.8, 455.6, 183.64),
    "braha":       (1624.0, 457.6, 55.10),
    "korinth":     (1808.9, 398.3, 149.81),
    "kamm_occ":    (1472.1, 773.4, 196.19),
    "suzerain":    (1853.0, 735.0, 228.66),
    "veiden":      (1176.5, 876.8, 113.04),
    "fespian":     (988.0, 1037.5, 172.45),
    "kamm_emp":    (1450.0, 1130.0, 187.33),
    "holy":        (2000.0, 1050.0, 310.82),
    "orysseus":    (1986.7, 463.7, 143.05),
    "eternal":     (2547.3, 556.1, 304.06),
    "ventamis":    (2195.0, 710.9, 136.28),
    "derubian":    (2406.2, 837.2, 87.94),
    "lunar":       (2912.0, 990.0, 260.14),
    "sirby":       (3085.8, 1094.2, 108.24),
    "machine":     (2538.0, 1062.0, 89.67),
    "rosentine":   (2672.0, 1099.0, 102.83),
    "fh":          (2706.1, 1152.7, 72.08),
    "great_quinn": (2296.2, 1386.7, 174.91),
    "srta":        (2713.9, 1316.9, 206.64),
    "eil":         (2933.1, 1183.5, 66.91),
    "marx":        (3134.0, 1148.0, 71.71),
    "truest":      (3179.7, 1255.3, 90.28),
    "rubano":      (3159.3, 1284.0, 94.34),
    "small_navy":  (3211.7, 1249.4, 79.09),
    "small_teal":  (3342.5, 1265.1, 61.25),
    "yivovitza":   (3338.3, 1199.1, 58.55),
    "spire":       (3278.5, 1124.1, 51.78),
    "bathenian":   (3283.7, 1124.5, 84.87),
    "yoddha":      (3171.7, 1351.9, 166.42),
    "naitikata":   (3035.0, 1559.0, 186.34),
    "unnat":       (2822.3, 1638.1, 180.32),
    "skjolverd":   (2446.6, 1517.1, 170.11),
    "pure":        (1894.7, 1666.8, 201.23),
    "deonisia":    (2170.4, 1713.5, 163.34),
    "veiden_col":  (2535.6, 1776.5, 213.41),
    "cse":         (2533.1, 1776.5, 109.59),
    "wealth":      (1518.4, 1588.3, 211.07),
    "independent": (1222.7, 1471.4, 170.85),
    "supreme":     (1233.8, 1471.0, 88.31),
    "bulgand":     (1196.0, 1292.3, 94.34),
    "unknown":     (1384.9, 1287.2, 81.18),
    "relka":       (1424.7, 1299.0, 98.40),
}
