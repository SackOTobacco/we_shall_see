## Charted galaxies: these show a name label at fade0 and count toward "CHARTED".
## (Edit this set as more galaxies are discovered; the counter follows it.)
define eos_charted = {"suzerain", "holy", "kamm_emp", "aeteran", "veiden",
                     "eternal", "balterland", "bathenian", "zereck", "fespian",
                     "korinth", "derubian"}

## region key: (name shown, top-left position)
define eos_gmap_regions = {
    "aeteran": ("Kingdom of Aeteran", (414, 189)),
    "zereck": ("Zereck Domain", (1021.5, 175.5)),
    "balterland": ("Principality of Balterland", (1195.5, 160.5)),
    "braha": ("16 Planet (name unclear)", (1474.5, 280.5)),
    "korinth": ("Dominion of Kórinth", (1549.5, 156)),
    "kamm_occ": ("Kammarian Occupation Zone", (822, 324)),
    "suzerain": ("Empire of Suzerain", (1267.5, 361.5)),
    "veiden": ("Veiden", (556.5, 576)),
    "fespian": ("Fespian Commonwealth", (103.5, 426)),
    "kamm_emp": ("Kammarian Empire", (624, 729)),
    "holy": ("The Holy Empire of Luetzor", (1246.5, 750)),
    "orysseus": ("Dominion of Orysseus", (1774.5, 241.5)),
    "eternal": ("Kingdom of the Eternal Star", (2146.5, 220.5)),
    "ventamis": ("Dominion of Ventamis", (1962, 513)),
    "derubian": ("Grand Derubian Empire", (2305.5, 739.5)),
    "lunar": ("First Lunar Confederacy", (2554.5, 760.5)),
    "sirby": ("Regional Defense Council of Sirby", (3115.5, 1075.5)),
    "machine": ("Tradfedan Machine Union", (2407.5, 892.5)),
    "rosentine": ("Rosentine Junta", (2580, 969)),
    "fh": ("F.H.", (2620.5, 1119)),
    "great_quinn": ("Great Quinn Empire", (1725, 1195.5)),
    "srta": ("S.R.T.A.", (2262, 1183.5)),
    "eil": ("E.I.L.", (2931, 1173)),
    "marx": ("Marx's Legion", (3094.5, 1164)),
    "truest": ("Truest Covenant", (3162, 1231.5)),
    "rubano": ("Republic of Rubano (check)", (3136.5, 1321.5)),
    "small_navy": ("Unreadable (navy)", (3265.5, 1311)),
    "small_teal": ("Unreadable (teal)", (3462, 1351.5)),
    "yivovitza": ("Yivovitza", (3493.5, 1261.5)),
    "spire": ("Spire", (3454.5, 1219.5)),
    "bathenian": ("Bathenian Democracy", (3388.5, 1134)),
    "yoddha": ("Yoddha Kingdom", (2946, 1315.5)),
    "naitikata": ("Naitikata Kingdom", (2637, 1476)),
    "unnat": ("Unnat Kingdom", (2334, 1503)),
    "skjolverd": ("Skjolverd Clans", (1891.5, 1338)),
    "pure": ("Pure Order", (1011, 1416)),
    "deonisia": ("Deonisia League of States", (1446, 1464)),
    "veiden_col": ("Veiden Colonies", (1813.5, 1663.5)),
    "cse": ("CSE", (2002.5, 1785)),
    "wealth": ("Wealth Confederation", (499.5, 1233)),
    "independent": ("Independent Territories", (243, 1165.5)),
    "supreme": ("Supreme ... (name unclear)", (496.5, 1263)),
    "bulgand": ("Divine Kingdom of Bulgand", (451.5, 1020)),
    "unknown": ("?", (721.5, 1054.5)),
    "relka": ("Relka", (771, 1074)),
}


## ---- Hover info per galaxy (PLACEHOLDER data; fill in real lore + pip positions).
## A galaxy with no entry here still shows its name at the bottom on hover.
## worlds: (name, kind, centre on the 2560x1440 map). kind starting "Capital" = gilt star.
define eos_gmap_info = {
    "suzerain": {
        "gov": "Hereditary Monarchy",
        "facts": [("Ruler", "Pherip IV"), ("Capital", "Isa Bellmaré")],
        ## Real Suzerain worlds (names from the codex, positions on the galaxy).
        "worlds": [
            ("Isa Bellmaré", "Capital City", (1770, 660)),
            ("Mestwabele Sturquar", "Major Developed Planet", (1665, 502.5)),
            ("Paolanii", "Major Developed Planet", (2040, 607.5)),
            ("Rizzi Empeliamus", "Major Developed Planet", (1530, 750)),
            ("Troma", "Major Developed Planet", (1897.5, 772.5)),
        ],
    },
    "eternal": {
        "gov": "Celestial Theocracy",
        "facts": [("Ruler", "Hierarch Solenne"), ("Capital", "Lumethra")],
        "worlds": [
            ("Lumethra", "Capital City", (2430, 495)),
            ("Ashfall", "Mining World", (2640, 435)),
        ],
    },
    "kamm_emp": {
        "gov": "Military Dictatorship",
        "facts": [("Ruler", "Marshal Vorn"), ("Capital", "Kammar Prime")],
        "worlds": [
            ("Kammar Prime", "Capital Fortress", (975, 1020)),
            ("Drexa", "Shipyard", (780, 1125)),
        ],
    },
}
