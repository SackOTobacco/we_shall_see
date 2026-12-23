## Galaxy map (Phase 1: zoom + pan foundation).
## The painted base is shown in a zoomable/pannable viewport. Mouse wheel zooms
## toward the cursor, +/- buttons zoom to centre, left-drag pans; both axes clamp
## to the map edges. Galaxy stills/spins and the semantic-zoom ladder come later;
## everything will read EOS_MAP_* and eos_spin_layout so paint <-> 3D stay aligned.

## map canvas = the base image; equals the screen at zoom 1.0 (whole map fits).
define EOS_MAP_W = 3840
define EOS_MAP_H = 2160
define EOS_MAP_MINZ = 0.8        ## 0.8 = 20% more zoom-out; 1.0 fits the screen
define EOS_MAP_MAXZ = 6.1        ## one galaxy roughly fills the screen
define EOS_MAP_WHEEL = 1.12      ## zoom factor per wheel notch
define EOS_MAP_SPIN_TURN = 12.0  ## seconds per galaxy rotation on the map (bigger = slower)
define EOS_MAP_SPIN_SCALE = 1.5  ## size multiplier for each spinning galaxy
define EOS_HIDE_SPIN = {"holy"}  ## galaxy keys whose 3D turntable is hidden (Luetzor)

## semantic-zoom crossfade band: painted map below FADE0, dip through black at
## FADEMID, 3D galaxies (gui/gmap/galaxies.png, aligned to the base) above FADE1.
define EOS_MAP_FADE0 = 1.69
define EOS_MAP_FADEMID = 1.79
define EOS_MAP_FADE1 = 3.40

define EOS_NAMES_HOLD = 3.0       ## seconds names stay visible after the last move
define EOS_NAMES_FADE = 3.0       ## seconds names take to fade out after the hold
define EOS_SHOW_BADGES = False    ## count badges hidden for now

init python:
    ## All zoom/pan state + math in one place (DRY). The screen is a thin shell.
    class EosMapState(object):
        def __init__(self):
            self.zoom = EOS_MAP_MINZ
            self.names_until = 0.0          ## names show until this runtime (set on move)
            self.xadj = ui.adjustment(changed=self._moved)   ## viewport scroll (scaled px)
            self.yadj = ui.adjustment(changed=self._moved)
            self.stop_key = None           ## galaxy spinning down / stopped under the mouse
            self.stop_disp = None          ## its spin-down displayable
            self.stop_t0 = 0.0             ## when the spin-down began (game runtime)
            self.stop_T = 0.0              ## seconds it takes to come to rest

        def _moved(self, value):
            ## any pan/drag/zoom bumps the hold window (names_until = end of the hold)
            self.names_until = renpy.get_game_runtime() + EOS_NAMES_HOLD

        def _vw(self):
            return float(config.screen_width)
        def _vh(self):
            return float(config.screen_height)

        def set_zoom(self, nz, at=None):
            ## zoom to nz, keeping the map point under `at` (screen px) fixed.
            nz = max(EOS_MAP_MINZ, min(EOS_MAP_MAXZ, nz))
            z0 = self.zoom
            if abs(nz - z0) < 1e-4:
                return
            if at is None:
                at = (self._vw() / 2.0, self._vh() / 2.0)
            cx, cy = at
            ox0, oy0 = self.xadj.value, self.yadj.value
            self.zoom = nz
            ## new scroll so the cursor keeps pointing at the same map pixel
            nx = (cx + ox0) * nz / z0 - cx
            ny = (cy + oy0) * nz / z0 - cy
            self.xadj.value = max(0.0, min(EOS_MAP_W * nz - self._vw(), nx))
            self.yadj.value = max(0.0, min(EOS_MAP_H * nz - self._vh(), ny))
            self.names_until = renpy.get_game_runtime() + EOS_NAMES_HOLD
            renpy.restart_interaction()

        def wheel(self, factor):
            self.set_zoom(self.zoom * factor, at=renpy.get_mouse_pos())

        def button_zoom(self, factor):
            self.set_zoom(self.zoom * factor)   ## centre-anchored

        def focus_galaxy(self, key):
            ## click a galaxy at fade0: zoom into its SPRITE (eos_spin_layout, the
            ## thing shown at fade1 -- not the territory centroid) and centre it.
            gd = eos_spin_layout.get(key)
            if not gd:
                return
            cx, cy, scale = gd[0], gd[1], gd[2]
            ## size-aware zoom: frame each galaxy to ~80% of the map width,
            ## clamped between the fade1 threshold and max zoom.
            sprite = scale * EOS_SPIN_WIDTH * EOS_MAP_SPIN_SCALE
            z = (EOS_MAP_W * 0.8) / sprite if sprite > 0 else EOS_MAP_MAXZ
            z = max(EOS_MAP_FADE1 + 0.3, min(EOS_MAP_MAXZ, z))
            self.zoom = z
            ## scroll is in SCALED (canvas*zoom) px. Set the adjustment RANGE to the
            ## new zoom's scrollable size FIRST -- otherwise assigning a big value is
            ## clamped against the previous (smaller) range and snaps to a corner,
            ## since the viewport has not re-rendered the new range yet.
            xr = max(0.0, EOS_MAP_W * z - self._vw())
            yr = max(0.0, EOS_MAP_H * z - self._vh())
            self.xadj.range = xr
            self.yadj.range = yr
            self.xadj.value = max(0.0, min(xr, cx * z - self._vw() / 2.0))
            self.yadj.value = max(0.0, min(yr, cy * z - self._vh() / 2.0))
            self.names_until = renpy.get_game_runtime() + EOS_NAMES_HOLD
            renpy.restart_interaction()

        def focused(self):
            ## the galaxy whose centre is nearest the screen centre (map pixels)
            mx = (self._vw() / 2.0 + self.xadj.value) / self.zoom
            my = (self._vh() / 2.0 + self.yadj.value) / self.zoom
            best, bd = None, 1e18
            for k, gd in eos_spin_layout.items():
                d = (gd[0] - mx) ** 2 + (gd[1] - my) ** 2
                if d < bd:
                    bd, best = d, k
            return best

        def screen_pos(self, cx, cy):
            ## map pixel (cx, cy) -> on-screen position (handles the centred offset
            ## used when zoomed out past fit). Used to place name labels in screen space.
            offx = max(0.0, (self._vw() - EOS_MAP_W * self.zoom) / 2.0)
            offy = max(0.0, (self._vh() - EOS_MAP_H * self.zoom) / 2.0)
            return (cx * self.zoom - self.xadj.value + offx, cy * self.zoom - self.yadj.value + offy)

    ## zoom -> layer opacity (pure functions of zoom; the ladder lives here).
    def eos_paint_alpha(z):
        if z <= EOS_MAP_FADE0: return 1.0
        if z >= EOS_MAP_FADEMID: return 0.0
        return (EOS_MAP_FADEMID - z) / (EOS_MAP_FADEMID - EOS_MAP_FADE0)
    def eos_galaxies_alpha(z):
        if z <= EOS_MAP_FADEMID: return 0.0
        if z >= EOS_MAP_FADE1: return 1.0
        return (z - EOS_MAP_FADEMID) / (EOS_MAP_FADE1 - EOS_MAP_FADEMID)
    def eos_atlas_title_alpha(z):
        ## title opacity moves parallel to zoom through fade0: opaque fully zoomed
        ## out, fading as you zoom in, gone by the dip.
        a = (EOS_MAP_FADEMID - z) / (EOS_MAP_FADEMID - EOS_MAP_MINZ)
        return max(0.0, min(1.0, a))

## galaxy-name labels ease in/out (same feel as the zoom/paint crossfades)
transform eos_names_fade:
    on show:
        alpha 0.0
        easein 0.3 alpha 1.0
    on hide:
        easeout 0.3 alpha 0.0

screen galaxy_map(from_event=False):
    modal True
    zorder 200
    default ms = EosMapState()
    default hov = None                  ## charted galaxy under the mouse (fade0)
    default hovplanet = None            ## planet under the mouse (fade1, frozen galaxy)

    add Solid(EOS_FOG_SKY)             ## flat sky background (dark teal-black)
    add "gui/atlas/sky_stars.png"      ## star sky, always visible under everything

    ## galaxy names: full while moving + for EOS_NAMES_HOLD after the last move,
    ## then a graceful EOS_NAMES_FADE fade-out. Computed alpha (not showif) so a
    ## zoom/drag while already visible just keeps them up, never re-triggers.
    $ _now = renpy.get_game_runtime()
    $ _ndt = _now - ms.names_until
    $ _names_alpha = 1.0 if _ndt <= 0.0 else max(0.0, 1.0 - _ndt / EOS_NAMES_FADE)
    $ _names_on = _names_alpha > 0.0
    if _names_on:
        timer 0.03 repeat True action NullAction()   ## drive the hold + fade-out

    ## keep redrawing while any charted region is fading in (reveal style A)
    if eos_fog_revealing():
        timer 0.016 repeat True action NullAction()

    ## fade 1: which planet-bearing galaxy is the mouse over? Hovering one freezes
    ## its spin (to frame 0) so its planets can be read and picked. Driven by the
    ## mouse position (screen->canvas) rather than hover buttons, so the planet
    ## click-targets layered on top don't steal the galaxy's hover.
    python:
        _frz = None
        if eos_galaxies_alpha(ms.zoom) > 0.0:
            _mx, _my = renpy.get_mouse_pos()
            _frz = eos_galaxy_at((_mx + ms.xadj.value) / ms.zoom, (_my + ms.yadj.value) / ms.zoom)
        ## hover changed: start a spin-DOWN on the newly hovered galaxy, and resume
        ## the one we left from where it stopped (no position jump).
        if _frz != ms.stop_key:
            if ms.stop_key is not None:
                eos_spin_resume(ms.stop_key)
            ms.stop_key = _frz
            if _frz is not None:
                _sw = eos_spin_layout[_frz][2] * EOS_SPIN_WIDTH * EOS_MAP_SPIN_SCALE
                ms.stop_t0 = renpy.get_game_runtime()
                ms.stop_disp, ms.stop_T = eos_spin_stopper(_frz, _sw, ms.stop_t0)
            else:
                ms.stop_disp = None
                ms.stop_T = 0.0
        ## has the hovered galaxy finished coming to rest? (planets appear only then)
        _frozen_still = (_frz is not None and ms.stop_disp is not None
                         and (renpy.get_game_runtime() - ms.stop_t0) >= ms.stop_T)
    if eos_galaxies_alpha(ms.zoom) > 0.0:
        timer 0.03 repeat True action NullAction()   ## poll so freeze tracks the mouse

    ## the zoomable/pannable map layer. The outer box is at least the screen size so
    ## that when zoomed out past fit (zoom < 1.0) the map centres instead of pinning
    ## to a corner; the inner box holds the map at its scaled size.
    $ _cw = int(max(EOS_MAP_W * ms.zoom, config.screen_width))
    $ _ch = int(max(EOS_MAP_H * ms.zoom, config.screen_height))
    viewport id "eos_mapvp":
        xadjustment ms.xadj
        yadjustment ms.yadj
        draggable True
        mousewheel False
        child_size (_cw, _ch)
        fixed:
            xysize (_cw, _ch)
            fixed:
                xysize (int(EOS_MAP_W * ms.zoom), int(EOS_MAP_H * ms.zoom))
                align (0.5, 0.5)
                ## painted chart (fades out) then 3D galaxies on black (fade in),
                ## with a dip through black between -> "paint dissolves into the stars".
                ## fog: dim UNKNOWN art, then KNOWN art shown through the union of
                ## the charted regions' masks (guide: Known_Fog_and_Sky_Dev_Guide).
                if eos_paint_alpha(ms.zoom) > 0.0:
                    $ _pa = eos_paint_alpha(ms.zoom)
                    add Transform("gui/atlas/map_unknown.png", zoom=ms.zoom, alpha=_pa)
                    $ _kmask = eos_known_mask()
                    if _kmask is not None:
                        add Transform(AlphaMask("gui/atlas/map_known.png", _kmask), zoom=ms.zoom, alpha=_pa)
                if eos_galaxies_alpha(ms.zoom) > 0.0:
                    ## NOTE: gui/gmap/galaxies.png (the old baked field, old base.png
                    ## positions) is NO LONGER drawn -- it cannot be remapped to the new
                    ## art, so it floated under the realigned spins. Only the aligned
                    ## turntables show now (guide: "other galaxies are gone"). Re-bake
                    ## the field at new-art coords later if a full still field is wanted.
                    ## live turntables for galaxies that have one; spin built at a fixed
                    ## width (continuous), zoom applied as an outer Transform.
                    for _gk, _gd in eos_spin_layout.items():
                        if eos_has_spin(_gk) and _gk not in EOS_HIDE_SPIN:
                            $ _gw = _gd[2] * EOS_SPIN_WIDTH * EOS_MAP_SPIN_SCALE
                            if _frz == _gk and ms.stop_disp is not None:
                                ## hovered -> ease the spin down to a stop at frame 0
                                add Transform(ms.stop_disp, zoom=ms.zoom, anchor=(0.5, 0.5), alpha=eos_galaxies_alpha(ms.zoom)) pos (int(_gd[0] * ms.zoom), int(_gd[1] * ms.zoom))
                            else:
                                add Transform(eos_spin_view(_gk, _gw, turn_time=EOS_MAP_SPIN_TURN), zoom=ms.zoom, anchor=(0.5, 0.5), alpha=eos_galaxies_alpha(ms.zoom)) pos (int(_gd[0] * ms.zoom), int(_gd[1] * ms.zoom))

                    ## planets of the frozen galaxy: event gilt + capital ring, name
                    ## labels (easing in like the galaxy names), and click/hover targets.
                    if _frozen_still and _frz in EOS_PLANETS:
                        $ _ga = eos_galaxies_alpha(ms.zoom)
                        for _pk, _pname, _ppx, _ppy, _pkind in EOS_PLANETS[_frz]:
                            $ _pc = eos_planet_canvas(_frz, _ppx, _ppy)
                            if _pc is not None:
                                if _pk in EOS_PLANET_EVENTS:
                                    add "gui/atlas/atlas_mark_event_halo.png":
                                        anchor (0.5, 0.5) alpha _ga
                                        zoom (EOS_PLANET_MARK / 512.0 * ms.zoom)
                                        pos (int(_pc[0] * ms.zoom), int(_pc[1] * ms.zoom))
                                if _pkind == "capital":
                                    add "gui/atlas/atlas_mark_capital_ring.png":
                                        anchor (0.5, 0.5) alpha _ga
                                        zoom (EOS_PLANET_MARK / 512.0 * ms.zoom)
                                        pos (int(_pc[0] * ms.zoom), int(_pc[1] * ms.zoom))
                                text "[_pname]" style "eos_planet_label":
                                    at eos_names_fade, Transform(alpha=_ga)
                                    xanchor 0.5 yanchor 0.0
                                    color ("#E0A84A" if hovplanet == _pk else "#FBEBCB")
                                    pos (int(_pc[0] * ms.zoom), int((_pc[1] + EOS_PLANET_LABEL_DY) * ms.zoom))
                                button:
                                    style "empty"
                                    xysize (int(EOS_PLANET_HIT * ms.zoom), int(EOS_PLANET_HIT * ms.zoom))
                                    pos (int((_pc[0] - EOS_PLANET_HIT / 2.0) * ms.zoom), int((_pc[1] - EOS_PLANET_HIT / 2.0) * ms.zoom))
                                    hovered SetScreenVariable("hovplanet", _pk)
                                    unhovered SetScreenVariable("hovplanet", None)
                                    action NullAction()   ## TODO: enter planet / event (next pass)

                ## galaxy name labels, PINNED TO THE MAP (inside the viewport, scaled
                ## coords) so they pan/zoom with the galaxies. They ease in while
                ## moving and ease out 0.3s after the last move, and also fade with
                ## the zoom band -- the same crossfade feel as the rest of the map.
                if _names_on and eos_paint_alpha(ms.zoom) > 0.0:
                    fixed:
                        at Transform(alpha=_names_alpha)
                        for _ck, _cc in eos_region_center.items():
                            if is_known(_ck):
                                $ _clbl = eos_region_label(_ck)
                                text "[_clbl]" style "eos_galaxy_label":
                                    pos (int(_cc[0] * ms.zoom), int((_cc[1] + 60) * ms.zoom))
                                    xanchor 0.5
                                    yanchor 0.0
                                    color ("#E0A84A" if hov == _ck else "#FBEBCB")   ## gilt on hover
                                    ## while one is focused, the others dim to 45%
                                    at Transform(alpha=eos_paint_alpha(ms.zoom) * (0.45 if (hov is not None and hov != _ck) else 1.0))

                ## count badges: top-right of a charted galaxy that has events
                ## (gilt, sienna if any urgent). Hidden for now via EOS_SHOW_BADGES.
                if EOS_SHOW_BADGES and eos_paint_alpha(ms.zoom) > 0.0:
                    for _bk, _bev in eos_galaxy_events.items():
                        if is_known(_bk) and _bk in eos_region_bbox:
                            $ _bb = eos_region_bbox[_bk]
                            $ _bn, _burg = _bev
                            $ _bs = int(96 * ms.zoom)
                            fixed:
                                xysize (_bs, _bs)
                                pos (int(_bb[2] * ms.zoom), int(_bb[1] * ms.zoom))
                                anchor (0.5, 0.5)
                                at Transform(alpha=eos_paint_alpha(ms.zoom))
                                if _burg:
                                    add Transform("gui/atlas/atlas_badge_count.png", matrixcolor=TintMatrix("#A0522D")) xysize (_bs, _bs)
                                else:
                                    add "gui/atlas/atlas_badge_count.png" xysize (_bs, _bs)
                                text "[_bn]" style "eos_badge_num" align (0.5, 0.5) size int(44 * ms.zoom)

                ## hover hit areas (charted only), shaped by the reveal masks so
                ## only the territory pixels react. Click zooms into the galaxy (fade1).
                if eos_paint_alpha(ms.zoom) > 0.0:
                    for _hk, _hc in eos_region_center.items():
                        if is_known(_hk) and eos_has_mask(_hk):
                            imagebutton:
                                at Transform(zoom=ms.zoom)
                                xysize (EOS_MAP_W, EOS_MAP_H)
                                focus_mask "gui/atlas/mask_%s.png" % _hk
                                idle Null()
                                hovered SetScreenVariable("hov", _hk)
                                unhovered SetScreenVariable("hov", None)
                                action Function(ms.focus_galaxy, _hk)   ## enter the galaxy (layout remapped to new art)

    ## hover info panel: reuse the Information Box, pinned bottom-left (fixed)
    if hov is not None and hov in eos_gmap_info and eos_paint_alpha(ms.zoom) > 0.0:
        $ _hi = eos_gmap_info[hov]
        fixed:
            at Transform(zoom=0.7, pos=(0, int(config.screen_height * 0.19)))   ## 70% size, lowered ~35%
            use info_box(eos_region_label(hov), kind=_hi.get("gov"), rows=[(None, "%s: %s" % (_a, _b)) for (_a, _b) in _hi.get("facts", [])], at=(gui.info_margin, config.screen_height), side="right")

    ## ---- fade0 atlas chrome: title opacity runs parallel to the fade0 zoom
    $ _a0 = eos_atlas_title_alpha(ms.zoom)
    if _a0 > 0.0:
        vbox:
            xalign 0.5
            ypos 48
            spacing 6
            at Transform(alpha=_a0)
            text "THE CELESTIAL ATLAS" style "eos_atlas_title"
            add "gui/info_rule.png" xalign 0.5 zoom (1080.0 / 3840.0)
            text "The Known Realms" style "eos_atlas_sub" xalign 0.5
        text "[len(eos_spin_layout)] GALAXIES \u00b7 [len(eos_charted)] CHARTED" style "eos_atlas_counts" xpos 3750 ypos 84 xanchor 1.0 at Transform(alpha=_a0)

    ## ---- fade1 title: focused galaxy name + status (fades in as you zoom into it)
    $ _a1 = eos_galaxies_alpha(ms.zoom)
    if _a1 > 0.0:
        $ _foc = ms.focused()
        $ _fname = eos_gmap_regions[_foc][0] if _foc in eos_gmap_regions else _foc
        $ _finfo = eos_gmap_info.get(_foc) if _foc else None
        $ _fsub = _finfo["gov"] if _finfo else "The Known Realms"
        vbox:
            xalign 0.5
            ypos 48
            spacing 6
            at Transform(alpha=_a1)
            text "[_fname!u]" style "eos_atlas_title"
            add "gui/info_rule.png" xalign 0.5 zoom (1080.0 / 3840.0)
            text "[_fsub!q]" style "eos_atlas_sub" xalign 0.5

    ## mouse wheel = zoom toward the cursor
    key "mousedown_4" action Function(ms.wheel, EOS_MAP_WHEEL)
    key "mousedown_5" action Function(ms.wheel, 1.0 / EOS_MAP_WHEEL)

    ## breadcrumb (top-left): ATLAS at fade0, ATLAS > GALAXY once zoomed into one
    $ _lvl1 = eos_galaxies_alpha(ms.zoom) > 0.0
    $ _bcg = ms.focused()
    $ _bcrumb = "ATLAS" if not _lvl1 else ("ATLAS   ›   " + (eos_gmap_regions[_bcg][0].upper() if _bcg in eos_gmap_regions else _bcg.upper()))
    text "[_bcrumb]" style "eos_breadcrumb" xpos 60 ypos 54


    textbutton (_("Return to Event") if from_event else _("Back")):
        style "eos_gm_back"
        text_style "eos_gm_back_text"
        xpos 3690 ypos 2070 anchor (1.0, 0.5)
        action Return("back")

    ## Codex HUD: "C" button at the info-box level (right edge) + dev Shift+C key.
    ## The modal codex_book draws its own full-screen backdrop over this when open.
    button:
        style "eos_cb_hud"
        xpos 3690 ypos 1712 anchor (1.0, 0.5)
        action Show("codex_book")
        text "C" style "eos_cb_hud_text"
    if config.developer:
        key "shift_K_c" action ToggleScreen("codex_book")


## ---------- map controls (Back / zoom buttons) ----------
style eos_gm_back is default:
    background None
style eos_gm_back_text is default:
    font "fonts/Cinzel-Medium.ttf"
    size 57
    color "#FBEBCB"
    hover_color "#E0A84A"
    outlines [(3, "#08191B", 0, 0)]


## ---------- fade0 atlas chrome styles (Information Box palette) ----------
style eos_atlas_title is default:
    font "fonts/Cinzel-Bold.ttf"
    size 110
    kerning 14
    color gui.info_border
style eos_atlas_sub is default:
    font "fonts/CrimsonText-Regular.ttf"
    size 44
    italic True
    color gui.info_border
style eos_atlas_counts is default:
    font "fonts/Cinzel-Medium.ttf"
    size 36
    kerning 6
    color gui.info_border

style eos_galaxy_label is default:
    font "fonts/Cinzel-Medium.ttf"
    size 38
    kerning 4
    color "#FBEBCB"             ## ivory (guide: gilt only on hover -- hover deferred)

style eos_planet_label is eos_galaxy_label:
    size 24                      ## smaller than galaxy names (worlds sit close together)

style eos_badge_num is default:
    font "fonts/Cinzel-Bold.ttf"
    size 44
    color "#0C2A2D"            ## dark teal ink on the gilt disc
    text_align 0.5

style eos_breadcrumb is default:
    font "fonts/Cinzel-Medium.ttf"
    size 34
    kerning 4
    color "#E0A84A"
    outlines [(3, "#08191B", 0, 0)]
