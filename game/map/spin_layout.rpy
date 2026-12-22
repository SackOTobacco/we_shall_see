## Galaxy positions + sizes on the rendered field (gui/gmap/field.png), taken from
## the Blender full-map build script. key -> (cx, cy, rad) in 2560x1440 map space.
## A galaxy appears spinning on the map when gui/gmap/spin/<key>/f_0001.webp exists;
## otherwise it stays static in field.png. Render more galaxies to make them spin.
##
## On-screen: the spin frame (800x400) is centered at (cx, cy) and scaled to
## width = rad * EOS_SPIN_WIDTH (see eos_galaxy_spin.rpy), matching the field art.

define EOS_SPIN_WIDTH = 1.225   ## rad * 2.45 (frame window) * 0.5 (5120->2560 field)

define eos_spin_layout = {
    "aeteran":     (530.5, 304.5, 140.0),
    "zereck":      (859.5, 235.5, 98.2),
    "balterland":  (1068.5, 225.5, 149.3),
    "braha":       (1064.5, 241.0, 44.8),
    "korinth":     (1254.5, 200.5, 121.8),
    "kamm_occ":    (838.0, 435.0, 159.5),
    "suzerain":    (1183.0, 417.5, 185.9),
    "veiden":      (538.0, 480.0, 91.9),
    "fespian":     (324.0, 579.0, 140.2),
    "kamm_emp":    (693.0, 647.5, 152.3),
    "holy":        (1290.5, 723.5, 252.7),
    "orysseus":    (1394.5, 266.5, 116.3),
    "eternal":     (1880.5, 384.0, 247.2),
    "ventamis":    (1509.5, 465.0, 110.8),
    "derubian":    (1667.0, 565.0, 71.5),
    "lunar":       (2087.5, 692.5, 211.5),
    "sirby":       (2237.0, 794.0, 88.0),
    "machine":     (1737.5, 740.0, 72.9),
    "rosentine":   (1872.0, 755.0, 83.6),
    "fh":          (1853.5, 819.5, 58.6),
    "great_quinn": (1408.5, 933.0, 142.2),
    "srta":        (1813.5, 941.0, 168.0),
    "eil":         (2053.0, 865.5, 54.4),
    "marx":        (2169.0, 855.0, 58.3),
    "truest":      (2241.5, 895.0, 73.4),
    "rubano":      (2230.5, 950.0, 76.7),
    "small_navy":  (2294.0, 944.0, 64.3),
    "small_teal":  (2398.5, 958.5, 49.8),
    "yivovitza":   (2415.5, 910.0, 47.6),
    "spire":       (2379.5, 869.0, 42.1),
    "bathenian":   (2384.5, 840.5, 69.0),
    "yoddha":      (2210.0, 1020.5, 135.3),
    "naitikata":   (2033.5, 1136.5, 151.5),
    "unnat":       (1822.5, 1175.0, 146.6),
    "skjolverd":   (1512.5, 1056.0, 138.3),
    "pure":        (971.5, 1109.0, 163.6),
    "deonisia":    (1205.5, 1165.5, 132.8),
    "veiden_col":  (1524.5, 1236.0, 173.5),
    "cse":         (1497.0, 1283.0, 89.1),
    "wealth":      (645.0, 1022.0, 171.6),
    "independent": (414.5, 912.0, 138.9),
    "supreme":     (461.5, 916.0, 71.8),
    "bulgand":     (440.5, 779.0, 76.7),
    "unknown":     (601.0, 786.0, 66.0),
    "relka":       (659.5, 810.0, 80.0),
}
