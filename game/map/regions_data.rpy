## region key: (name shown, top-left position)
define eos_gmap_regions = {
    "aeteran": ("Kingdom of Aeteran", (276, 126)),
    "zereck": ("Zereck Domain", (681, 117)),
    "balterland": ("Principality of Balterland", (797, 107)),
    "braha": ("16 Planet (name unclear)", (983, 187)),
    "korinth": ("Dominion of Kórinth", (1033, 104)),
    "kamm_occ": ("Kammarian Occupation Zone", (548, 216)),
    "suzerain": ("Empire of Suzerain", (845, 241)),
    "veiden": ("Veiden", (371, 384)),
    "fespian": ("Fespian Commonwealth", (69, 284)),
    "kamm_emp": ("Kammarian Empire", (416, 486)),
    "holy": ("The Holy Empire of Luetzor", (831, 500)),
    "orysseus": ("Dominion of Orysseus", (1183, 161)),
    "eternal": ("Kingdom of the Eternal Star", (1431, 147)),
    "ventamis": ("Dominion of Ventamis", (1308, 342)),
    "derubian": ("Grand Derubian Empire", (1537, 493)),
    "lunar": ("First Lunar Confederacy", (1703, 507)),
    "sirby": ("Regional Defense Council of Sirby", (2077, 717)),
    "machine": ("Tradfedan Machine Union", (1605, 595)),
    "rosentine": ("Rosentine Junta", (1720, 646)),
    "fh": ("F.H.", (1747, 746)),
    "great_quinn": ("Great Quinn Empire", (1150, 797)),
    "srta": ("S.R.T.A.", (1508, 789)),
    "eil": ("E.I.L.", (1954, 782)),
    "marx": ("Marx's Legion", (2063, 776)),
    "truest": ("Truest Covenant", (2108, 821)),
    "rubano": ("Republic of Rubano (check)", (2091, 881)),
    "small_navy": ("Unreadable (navy)", (2177, 874)),
    "small_teal": ("Unreadable (teal)", (2308, 901)),
    "yivovitza": ("Yivovitza", (2329, 841)),
    "spire": ("Spire", (2303, 813)),
    "bathenian": ("Bathenian Democracy", (2259, 756)),
    "yoddha": ("Yoddha Kingdom", (1964, 877)),
    "naitikata": ("Naitikata Kingdom", (1758, 984)),
    "unnat": ("Unnat Kingdom", (1556, 1002)),
    "skjolverd": ("Skjolverd Clans", (1261, 892)),
    "pure": ("Pure Order", (674, 944)),
    "deonisia": ("Deonisia League of States", (964, 976)),
    "veiden_col": ("Veiden Colonies", (1209, 1109)),
    "cse": ("CSE", (1335, 1190)),
    "wealth": ("Wealth Confederation", (333, 822)),
    "independent": ("Independent Territories", (162, 777)),
    "supreme": ("Supreme ... (name unclear)", (331, 842)),
    "bulgand": ("Divine Kingdom of Bulgand", (301, 680)),
    "unknown": ("?", (481, 703)),
    "relka": ("Relka", (514, 716)),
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
            ("Isa Bellmaré", "Capital City", (1180, 440)),
            ("Mestwabele Sturquar", "Major Developed Planet", (1110, 335)),
            ("Paolanii", "Major Developed Planet", (1360, 405)),
            ("Rizzi Empeliamus", "Major Developed Planet", (1020, 500)),
            ("Troma", "Major Developed Planet", (1265, 515)),
        ],
    },
    "eternal": {
        "gov": "Celestial Theocracy",
        "facts": [("Ruler", "Hierarch Solenne"), ("Capital", "Lumethra")],
        "worlds": [
            ("Lumethra", "Capital City", (1620, 330)),
            ("Ashfall", "Mining World", (1760, 290)),
        ],
    },
    "kamm_emp": {
        "gov": "Military Dictatorship",
        "facts": [("Ruler", "Marshal Vorn"), ("Capital", "Kammar Prime")],
        "worlds": [
            ("Kammar Prime", "Capital Fortress", (650, 680)),
            ("Drexa", "Shipyard", (520, 750)),
        ],
    },
}
