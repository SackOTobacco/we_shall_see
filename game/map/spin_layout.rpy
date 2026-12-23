## Galaxy positions + sizes on the rendered field, in new-art map space (3840x2160,
## same space as the fog territory art). key -> (cx, cy, rad).
## Positions are REALIGNED to the new art: the charted galaxies that have a territory
## mask sit exactly on their mask centroid (eos_region_center); the rest are placed by
## an affine fit from the old Blender layout to those anchors (see tools, ~64px typ).
## A galaxy appears spinning when gui/gmap/spin/<key>/f_0001.webp exists; otherwise it
## stays static in field.png. On-screen the spin frame is centered at (cx, cy) and
## scaled to width = rad * EOS_SPIN_WIDTH (see eos_galaxy_spin.rpy).

define EOS_SPIN_WIDTH = 1.225   ## rad * 2.45 (frame window) * 0.5 (5120->2560 field)

define eos_spin_layout = {
    "aeteran":     (1112.0, 593.0, 170.10),
    "zereck":      (1504.7, 521.5, 119.31),
    "balterland":  (1734.2, 481.5, 181.40),
    "braha":       (1734.1, 483.4, 54.43),
    "korinth":     (1931.8, 428.8, 147.99),
    "kamm_occ":    (1528.4, 787.5, 193.79),
    "suzerain":    (1971.0, 777.0, 225.87),
    "veiden":      (1210.8, 883.3, 111.66),
    "fespian":     (993.1, 1036.3, 170.34),
    "kamm_emp":    (1487.0, 1129.0, 185.04),
    "holy":        (2006.0, 1089.0, 307.03),
    "orysseus":    (2102.1, 494.9, 141.30),
    "eternal":     (2657.5, 593.2, 300.35),
    "ventamis":    (2274.0, 738.0, 134.62),
    "derubian":    (2468.4, 863.6, 86.87),
    "lunar":       (2979.0, 1023.0, 256.97),
    "sirby":       (3118.2, 1123.4, 106.92),
    "machine":     (2537.0, 1078.0, 88.57),
    "rosentine":   (2687.0, 1108.0, 101.57),
    "fh":          (2722.4, 1174.4, 71.20),
    "great_quinn": (2267.5, 1395.1, 172.77),
    "srta":        (2703.7, 1333.8, 204.12),
    "eil":         (2948.4, 1207.7, 66.10),
    "marx":        (3151.0, 1169.0, 70.83),
    "truest":      (3187.7, 1281.1, 89.18),
    "rubano":      (3162.2, 1308.7, 93.19),
    "small_navy":  (3221.1, 1275.9, 78.12),
    "small_teal":  (3351.7, 1293.2, 60.51),
    "yivovitza":   (3358.2, 1229.1, 57.83),
    "spire":       (3309.5, 1155.3, 51.15),
    "bathenian":   (3314.7, 1155.8, 83.84),
    "yoddha":      (3163.9, 1374.8, 164.39),
    "naitikata":   (2991.2, 1573.6, 184.07),
    "unnat":       (2761.9, 1647.1, 178.12),
    "skjolverd":   (2399.3, 1523.9, 168.03),
    "pure":        (1813.6, 1660.7, 198.77),
    "deonisia":    (2086.4, 1710.3, 161.35),
    "veiden_col":  (2447.9, 1776.9, 210.80),
    "cse":         (2445.3, 1776.9, 108.26),
    "wealth":      (1443.4, 1578.8, 208.49),
    "independent": (1161.5, 1460.8, 168.76),
    "supreme":     (1172.9, 1460.7, 87.24),
    "bulgand":     (1163.3, 1286.7, 93.19),
    "unknown":     (1356.4, 1284.6, 80.19),
    "relka":       (1395.0, 1296.7, 97.20),
}
