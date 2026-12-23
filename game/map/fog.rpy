## Known / Unknown atlas fog (guide: Known_Fog_and_Sky_Dev_Guide).
## A region is either KNOWN (full colour, shown through its mask) or UNKNOWN
## (the dim map art underneath). A tiny-star sky sits under everything.
##
## Masks are full-canvas gui/atlas/mask_<key>.png, generated from the border
## layer (tools/eos_remap pipeline); only painted regions have one yet, so a
## charted region with no mask simply stays dim until its territory is painted.
## known_regions seeds from eos_charted so the map starts with the charted set.
## Reveal style A (plain alpha fade), per the guide.

define EOS_FOG_SKY = "#050D0F"          ## flat sky background below the stars
define EOS_REVEAL_TIME = 1.0            ## seconds for a region to fade in

## shared starfield backdrop (dark-teal solid + tiny-star sky), reusable as a
## scene image anywhere -- same look as the map's own backdrop layer.
image bg eos_starfield = Composite(
    (config.screen_width, config.screen_height),
    (0, 0), Solid(EOS_FOG_SKY),
    (0, 0), "gui/atlas/sky_stars.png")

default known_regions = set(eos_charted)
default reveal_t = {}                    ## key -> start runtime, only while revealing

## where each painted territory's name label / hover sits, in the new map art's
## coordinates. These are the ARTIST-PLACED centre-pointers (regions_centerpointer,
## 7680x4320 -> game space /2), authoritative over computed mask centroids. Only
## the 8 painted regions have a pointer yet; add more as territories are painted.
## NOT eos_spin_layout -- that was tuned for the old base.png.
define eos_region_center = {
    "suzerain": (1853, 735),
    "aeteran": (1082, 598),
    "kamm_emp": (1450, 1130),
    "holy": (2000, 1050),
    "lunar": (2912, 990),
    "machine": (2538, 1062),
    "marx": (3134, 1148),
    "rosentine": (2672, 1099),
}

## territory bounding boxes (x0,y0,x1,y1) in new-art space; badge sits top-right.
define eos_region_bbox = {
    "suzerain": (1532, 550, 2537, 1021),
    "aeteran": (868, 400, 1385, 777),
    "kamm_emp": (1038, 844, 2047, 1451),
    "holy": (1546, 834, 2515, 1305),
    "lunar": (2532, 872, 3391, 1207),
    "machine": (2410, 940, 2649, 1229),
    "marx": (2992, 1126, 3329, 1219),
    "rosentine": (2562, 1024, 2809, 1197),
}

## events waiting per galaxy: key -> (count, has_urgent). Filled by the game;
## the screen only reads it. Sample values so badges are visible in dev.
default eos_galaxy_events = {
    "suzerain": (3, False),
    "aeteran": (1, True),
    "holy": (2, False),
}

init python:
    def eos_has_mask(k):
        return renpy.loadable("gui/atlas/mask_%s.png" % k)

    def eos_region_label(k):
        r = eos_gmap_regions.get(k) if "eos_gmap_regions" in dir(store) else None
        return (r[0] if r else k.replace("_", " ")).upper()

    def is_known(k):
        return k in store.known_regions

    def reveal_region(k):
        """Call when the player charts a region: it fades unknown -> known."""
        if k in store.known_regions:
            return
        store.known_regions.add(k)
        store.reveal_t[k] = renpy.get_game_runtime()
        renpy.restart_interaction()

    def eos_fog_revealing():
        return bool(store.reveal_t)

    def eos_known_mask():
        """Union of the known regions' masks, as the mask child for AlphaMask.
        Each still-revealing region is alpha-ramped 0 -> 1 (style A). Returns a
        3840x2160 Fixed, or None when nothing known is painted yet."""
        now = renpy.get_game_runtime()
        layers = []
        for k in list(store.known_regions):
            if not eos_has_mask(k):
                continue
            img = "gui/atlas/mask_%s.png" % k
            t0 = store.reveal_t.get(k)
            if t0 is None:
                layers.append(img)
            else:
                frac = (now - t0) / EOS_REVEAL_TIME
                if frac >= 1.0:
                    store.reveal_t.pop(k, None)
                    layers.append(img)
                else:
                    layers.append(Transform(img, alpha=max(0.0, frac)))
        if not layers:
            return None
        return Fixed(*layers, xysize=(3840, 2160))
