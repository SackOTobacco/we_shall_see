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

## semantic-zoom crossfade band: painted map below FADE0, dip through black at
## FADEMID, 3D galaxies (gui/gmap/galaxies.png, aligned to the base) above FADE1.
define EOS_MAP_FADE0 = 1.69
define EOS_MAP_FADEMID = 1.79
define EOS_MAP_FADE1 = 3.40

init python:
    ## All zoom/pan state + math in one place (DRY). The screen is a thin shell.
    class EosMapState(object):
        def __init__(self):
            self.zoom = EOS_MAP_MINZ
            self.xadj = ui.adjustment()     ## viewport scroll, in scaled-map pixels
            self.yadj = ui.adjustment()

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
            renpy.restart_interaction()

        def wheel(self, factor):
            self.set_zoom(self.zoom * factor, at=renpy.get_mouse_pos())

        def button_zoom(self, factor):
            self.set_zoom(self.zoom * factor)   ## centre-anchored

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

    ## zoom -> layer opacity (pure functions of zoom; the ladder lives here).
    def eos_paint_alpha(z):
        if z <= EOS_MAP_FADE0: return 1.0
        if z >= EOS_MAP_FADEMID: return 0.0
        return (EOS_MAP_FADEMID - z) / (EOS_MAP_FADEMID - EOS_MAP_FADE0)
    def eos_galaxies_alpha(z):
        if z <= EOS_MAP_FADEMID: return 0.0
        if z >= EOS_MAP_FADE1: return 1.0
        return (z - EOS_MAP_FADEMID) / (EOS_MAP_FADE1 - EOS_MAP_FADEMID)

screen galaxy_map(from_event=False):
    modal True
    zorder 200
    default ms = EosMapState()

    add Solid("#000000")               ## space backdrop (black margins when zoomed out)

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
                if eos_paint_alpha(ms.zoom) > 0.0:
                    add Transform("gui/gmap/base.png", zoom=ms.zoom, alpha=eos_paint_alpha(ms.zoom))
                if eos_galaxies_alpha(ms.zoom) > 0.0:
                    add Transform("gui/gmap/galaxies.png", zoom=ms.zoom, alpha=eos_galaxies_alpha(ms.zoom))
                    ## live turntables for galaxies that have one, over their still, fading
                    ## in with the galaxy layer; spin built at a fixed width (continuous),
                    ## zoom applied as an outer Transform. proximity + 6-budget comes next.
                    for _gk, _gd in eos_spin_layout.items():
                        if eos_has_spin(_gk):
                            add Transform(eos_spin_view(_gk, _gd[2] * EOS_SPIN_WIDTH * EOS_MAP_SPIN_SCALE, turn_time=EOS_MAP_SPIN_TURN), zoom=ms.zoom, anchor=(0.5, 0.5), alpha=eos_galaxies_alpha(ms.zoom)) pos (int(_gd[0] * ms.zoom), int(_gd[1] * ms.zoom))

    ## ---- fade0 atlas chrome: whole-atlas title + counts (fades out as you zoom in)
    $ _a0 = eos_paint_alpha(ms.zoom)
    if _a0 > 0.0:
        vbox:
            xalign 0.5
            ypos 48
            spacing 6
            at Transform(alpha=_a0)
            text "THE CELESTIAL ATLAS" style "eos_atlas_title"
            add "gui/info_rule.png" xalign 0.5 zoom 2.4
            text "The Known Realms" style "eos_atlas_sub" xalign 0.5
        text "45 GALAXIES \u00b7 12 CHARTED" style "eos_atlas_counts" xpos 3750 ypos 84 xanchor 1.0 at Transform(alpha=_a0)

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
            add "gui/info_rule.png" xalign 0.5 zoom 2.4
            text "[_fsub!q]" style "eos_atlas_sub" xalign 0.5

    ## mouse wheel = zoom toward the cursor
    key "mousedown_4" action Function(ms.wheel, EOS_MAP_WHEEL)
    key "mousedown_5" action Function(ms.wheel, 1.0 / EOS_MAP_WHEEL)

    ## on-screen zoom controls (trackpad / controller friendly)
    vbox:
        xpos 48 ypos 300 spacing 18
        textbutton "+" style "eos_gm_back" text_style "eos_gm_back_text" action Function(ms.button_zoom, 1.25)
        textbutton "−" style "eos_gm_back" text_style "eos_gm_back_text" action Function(ms.button_zoom, 0.8)

    textbutton (_("Return to Event") if from_event else _("Back")):
        style "eos_gm_back"
        text_style "eos_gm_back_text"
        xpos 3690 ypos 2070 anchor (1.0, 0.5)
        action Return("back")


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
