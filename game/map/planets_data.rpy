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

## PLACEHOLDER event source: worlds here get the gilt event halo. There is no
## per-planet event system yet (events are turn-flow, core/variables.rpy); wire
## this to real data later. For now the capital shows an event so the gilt is visible.
define EOS_PLANET_EVENTS = {
    "isa_bellmare": 1,
}

## sizes in CANVAS px (multiplied by ms.zoom at draw time)
define EOS_PLANET_MARK = 22       ## ring/halo diameter on a planet
define EOS_PLANET_HIT = 26        ## click/hover hit-box on a planet
define EOS_PLANET_LABEL_DY = 16   ## name offset below the planet

init python:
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

    ## Which planet-bearing galaxy (if any) the canvas point (cx, cy) falls on --
    ## used to freeze the hovered galaxy's spin. Nearest centre wins on overlap.
    def eos_galaxy_at(cx, cy):
        best = None
        bestd = 1e18
        for gk in EOS_PLANETS:
            gd = eos_spin_layout.get(gk)
            if not gd:
                continue
            w = gd[2] * EOS_SPIN_WIDTH * EOS_MAP_SPIN_SCALE
            h = w * (EOS_SPIN_FRAME_H / EOS_SPIN_FRAME_W)
            if abs(cx - gd[0]) <= w / 2.0 and abs(cy - gd[1]) <= h / 2.0:
                d = (cx - gd[0]) ** 2 + (cy - gd[1]) ** 2
                if d < bestd:
                    bestd = d
                    best = gk
        return best
