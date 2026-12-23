## Galaxy positions + sizes on the rendered field (gui/gmap/field.png), taken from
## the Blender full-map build script. key -> (cx, cy, rad) in 2560x1440 map space.
## A galaxy appears spinning on the map when gui/gmap/spin/<key>/f_0001.webp exists;
## otherwise it stays static in field.png. Render more galaxies to make them spin.
##
## On-screen: the spin frame (800x400) is centered at (cx, cy) and scaled to
## width = rad * EOS_SPIN_WIDTH (see eos_galaxy_spin.rpy), matching the field art.

define EOS_SPIN_WIDTH = 1.225   ## rad * 2.45 (frame window) * 0.5 (5120->2560 field)

define eos_spin_layout = {
    "aeteran":     (795.6, 453.3, 210),
    "zereck":      (1284.9, 352.9, 147.3),
    "balterland":  (1602.0, 335.8, 223.95),
    "braha":       (1601.4, 337.9, 67.2),
    "korinth":     (1878.8, 300.6, 182.7),
    "kamm_occ":    (1259.4, 652.8, 239.25),
    "suzerain":    (1773.7, 624.1, 278.85),
    "veiden":      (812.0, 721.7, 137.85),
    "fespian":     (486.4, 866.5, 210.3),
    "kamm_emp":    (1039.7, 968.3, 228.45),
    "holy":        (1934.4, 1093.7, 379.05),
    "orysseus":    (2093.4, 394.9, 174.45),
    "eternal":     (2818.3, 571.3, 370.8),
    "ventamis":    (2271.8, 687.0, 166.2),
    "derubian":    (2505.9, 850.7, 107.25),
    "lunar":       (3176.4, 1076.6, 317.25),
    "sirby":       (3322.8, 1218.8, 132),
    "machine":     (2606.4, 1107.8, 109.35),
    "rosentine":   (2799.0, 1162.1, 125.4),
    "fh":          (2780.0, 1228.2, 87.9),
    "great_quinn": (2121.2, 1420.1, 213.3),
    "srta":        (2720.5, 1404.0, 252),
    "eil":         (3076.5, 1292.6, 81.6),
    "marx":        (3252.1, 1281.9, 87.45),
    "truest":      (3382.1, 1403.3, 110.1),
    "rubano":      (3342.0, 1431.0, 115.05),
    "small_navy":  (3428.2, 1401.5, 96.45),
    "small_teal":  (3599.9, 1436.4, 74.7),
    "yivovitza":   (3622.4, 1365.6, 71.4),
    "spire":       (3572.9, 1277.4, 63.15),
    "bathenian":   (3579.8, 1278.6, 103.5),
    "yoddha":      (3329.9, 1505.0, 202.95),
    "naitikata":   (3055.0, 1706.3, 227.25),
    "unnat":       (2731.1, 1760.9, 219.9),
    "skjolverd":   (2270.5, 1579.8, 207.45),
    "pure":        (1454.0, 1662.3, 245.4),
    "deonisia":    (1809.9, 1750.4, 199.2),
    "veiden_col":  (2281.1, 1868.2, 260.25),
    "cse":         (2277.6, 1867.9, 133.65),
    "wealth":      (974.3, 1526.4, 257.4),
    "independent": (621.1, 1360.8, 208.35),
    "supreme":     (636.4, 1362.0, 107.7),
    "bulgand":     (661.1, 1166.5, 115.05),
    "unknown":     (920.9, 1187.4, 99),
    "relka":       (970.2, 1205.5, 120),
}
