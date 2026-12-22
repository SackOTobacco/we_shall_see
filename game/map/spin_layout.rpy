## Galaxy positions + sizes on the rendered field (gui/gmap/field.png), taken from
## the Blender full-map build script. key -> (cx, cy, rad) in 2560x1440 map space.
## A galaxy appears spinning on the map when gui/gmap/spin/<key>/f_0001.webp exists;
## otherwise it stays static in field.png. Render more galaxies to make them spin.
##
## On-screen: the spin frame (800x400) is centered at (cx, cy) and scaled to
## width = rad * EOS_SPIN_WIDTH (see eos_galaxy_spin.rpy), matching the field art.

define EOS_SPIN_WIDTH = 1.225   ## rad * 2.45 (frame window) * 0.5 (5120->2560 field)

define eos_spin_layout = {
    "aeteran":     (795.75, 456.75, 210),
    "zereck":      (1289.25, 353.25, 147.3),
    "balterland":  (1602.75, 338.25, 223.95),
    "braha":       (1596.75, 361.5, 67.2),
    "korinth":     (1881.75, 300.75, 182.7),
    "kamm_occ":    (1257, 652.5, 239.25),
    "suzerain":    (1774.5, 626.25, 278.85),
    "veiden":      (807, 720, 137.85),
    "fespian":     (486, 868.5, 210.3),
    "kamm_emp":    (1039.5, 971.25, 228.45),
    "holy":        (1935.75, 1085.25, 379.05),
    "orysseus":    (2091.75, 399.75, 174.45),
    "eternal":     (2820.75, 576, 370.8),
    "ventamis":    (2264.25, 697.5, 166.2),
    "derubian":    (2500.5, 847.5, 107.25),
    "lunar":       (3131.25, 1038.75, 317.25),
    "sirby":       (3355.5, 1191, 132),
    "machine":     (2606.25, 1110, 109.35),
    "rosentine":   (2808, 1132.5, 125.4),
    "fh":          (2780.25, 1229.25, 87.9),
    "great_quinn": (2112.75, 1399.5, 213.3),
    "srta":        (2720.25, 1411.5, 252),
    "eil":         (3079.5, 1298.25, 81.6),
    "marx":        (3253.5, 1282.5, 87.45),
    "truest":      (3362.25, 1342.5, 110.1),
    "rubano":      (3345.75, 1425, 115.05),
    "small_navy":  (3441, 1416, 96.45),
    "small_teal":  (3597.75, 1437.75, 74.7),
    "yivovitza":   (3623.25, 1365, 71.4),
    "spire":       (3569.25, 1303.5, 63.15),
    "bathenian":   (3576.75, 1260.75, 103.5),
    "yoddha":      (3315, 1530.75, 202.95),
    "naitikata":   (3050.25, 1704.75, 227.25),
    "unnat":       (2733.75, 1762.5, 219.9),
    "skjolverd":   (2268.75, 1584, 207.45),
    "pure":        (1457.25, 1663.5, 245.4),
    "deonisia":    (1808.25, 1748.25, 199.2),
    "veiden_col":  (2286.75, 1854, 260.25),
    "cse":         (2245.5, 1924.5, 133.65),
    "wealth":      (967.5, 1533, 257.4),
    "independent": (621.75, 1368, 208.35),
    "supreme":     (692.25, 1374, 107.7),
    "bulgand":     (660.75, 1168.5, 115.05),
    "unknown":     (901.5, 1179, 99),
    "relka":       (989.25, 1215, 120),
}
