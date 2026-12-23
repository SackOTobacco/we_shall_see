## Planets per galaxy (fade 1).
##
## Positions are PIXELS in the galaxy's frame-0 image (gui/gmap/spin/<key>/f_0001.webp).
## When a galaxy is hovered at fade 1 its spin freezes to frame 0, so these pixels land
## exactly on the baked planet spheres -- read off that frame (see tools / the sphere
## detector). Each entry: (world_key, display_name, frame_px, frame_py, kind).
##   kind: "capital" draws the capital ring; None is an ordinary world.
## Names match CODEX (codex_data.rpy).
##
## Suzerain, frame 0 (1920x960): 4 spheres mapped this pass; Troma is the likely
## occluded 5th and is deferred to the next iteration.

define EOS_SPIN_FRAME_W = 1920.0
define EOS_SPIN_FRAME_H = 960.0

define EOS_PLANETS = {
    "suzerain": [
        ("isa_bellmare", "Isa Bellmaré",        940, 235, "capital"),
        ("mestwabele",   "Mestwabele Sturquar", 1249, 514, None),
        ("paolanii",     "Paolanii",             800, 332, None),
        ("rizzi",        "Rizzi Empeliamus",    1180, 358, None),
        ## ("troma", ...): next iteration -- 5th sphere, occluded in frame 0.
    ],
}

## Events per planet (fade-1 info panel). Each: (mark, title, event_label).
##   mark is an EOS_INFO_MARKS key: "flare" (waiting), "seal" (petition),
##   "urgent" (countdown), "dim" (resolved). Clicking a row in the panel jumps to
##   that event label. Worlds listed here also get the gilt event halo.
## PLACEHOLDER wiring: there is no per-planet event engine yet (events are turn-flow,
## core/variables.rpy) -- these reuse existing event labels so the flow is live.
define EOS_PLANET_EVENTS = {
    "isa_bellmare": [
        ("flare",  "A Foreign Reception",   "reception_001"),
        ("urgent", "The Treasury Question",  "econ_001"),
        ("seal",   "The Grand Council",      "grand_council_001"),
    ],
}

## sizes in CANVAS px (multiplied by ms.zoom at draw time)
define EOS_PLANET_MARK = 22       ## ring/halo diameter on a planet
define EOS_PLANET_HIT = 26        ## click/hover hit-box on a planet
define EOS_PLANET_LABEL_DY = 16   ## name offset below the planet

init python:
    ## does this planet have any event waiting? (drives the gilt halo)
    def eos_planet_has_event(pk):
        return bool(EOS_PLANET_EVENTS.get(pk))

    ## find a planet by key -> (galaxy_key, frame_px, frame_py, kind), or None.
    def eos_planet_lookup(pk):
        for gk, lst in EOS_PLANETS.items():
            for row in lst:
                if row[0] == pk:
                    return gk, row[2], row[3], row[4]
        return None

    ## Centre of a planet in CANVAS coords, from its frame-0 pixel (px, py).
    ## The spin frame is drawn centred on the galaxy's layout position and scaled
    ## to `width` (= scale * EOS_SPIN_WIDTH * EOS_MAP_SPIN_SCALE); uniform scale.
    def eos_planet_canvas(gk, px, py):
        gd = eos_spin_layout.get(gk)
        if not gd:
            return None
        width = gd[2] * EOS_SPIN_WIDTH * EOS_MAP_SPIN_SCALE
        s = width / EOS_SPIN_FRAME_W
        cx = gd[0] + (px - EOS_SPIN_FRAME_W / 2.0) * s
        cy = gd[1] + (py - EOS_SPIN_FRAME_H / 2.0) * s
        return (cx, cy)

    ## Is canvas point (cx, cy) on the galaxy's VISIBLE swirl? Tests the baked
    ## frame-0 alpha silhouette (galaxy_hit_data.rpy), not the frame rectangle, so
    ## the empty margins around the swirl (and the gaps between galaxies) don't count.
    def eos_on_galaxy(gk, cx, cy):
        hd = EOS_GALAXY_HIT.get(gk)
        gd = eos_spin_layout.get(gk)
        if not hd or not gd:
            return False
        width = gd[2] * EOS_SPIN_WIDTH * EOS_MAP_SPIN_SCALE
        s = width / hd["fw"]                       # uniform canvas->frame scale
        px = (cx - gd[0]) / s + hd["fw"] / 2.0      # mouse in frame pixels
        py = (cy - gd[1]) / s + hd["fh"] / 2.0
        if px < 0 or py < 0 or px >= hd["fw"] or py >= hd["fh"]:
            return False
        gx = int(px / hd["fw"] * EOS_GALAXY_HIT_GW)
        gy = int(py / hd["fh"] * EOS_GALAXY_HIT_GH)
        if gx < 0 or gx >= EOS_GALAXY_HIT_GW or gy < 0 or gy >= EOS_GALAXY_HIT_GH:
            return False
        return (hd["rows"][gy] >> gx) & 1 == 1

    ## Which planet-bearing galaxy (if any) the mouse is over -- used to freeze its
    ## spin. Tests the actual swirl (alpha); nearest centre wins on overlap.
    def eos_galaxy_at(cx, cy):
        best = None
        bestd = 1e18
        for gk in EOS_PLANETS:
            if eos_on_galaxy(gk, cx, cy):
                gd = eos_spin_layout[gk]
                d = (cx - gd[0]) ** 2 + (cy - gd[1]) ** 2
                if d < bestd:
                    bestd = d
                    best = gk
        return best
