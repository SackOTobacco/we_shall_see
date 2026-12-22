## Galaxy map (Phase 1: zoom + pan foundation).
## The painted base is shown in a zoomable/pannable viewport. Mouse wheel zooms
## toward the cursor, +/- buttons zoom to centre, left-drag pans; both axes clamp
## to the map edges. Galaxy stills/spins and the semantic-zoom ladder come later;
## everything will read EOS_MAP_* and eos_spin_layout so paint <-> 3D stay aligned.

## map canvas = the base image; equals the screen at zoom 1.0 (whole map fits).
define EOS_MAP_W = 3840
define EOS_MAP_H = 2160
define EOS_MAP_MINZ = 1.0        ## 1.0 = whole painted map fills the screen
define EOS_MAP_MAXZ = 4.4        ## one galaxy roughly fills the screen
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

    ## the zoomable/pannable map layer
    viewport id "eos_mapvp":
        xadjustment ms.xadj
        yadjustment ms.yadj
        draggable True
        mousewheel False
        child_size (int(EOS_MAP_W * ms.zoom), int(EOS_MAP_H * ms.zoom))
        fixed:
            xysize (int(EOS_MAP_W * ms.zoom), int(EOS_MAP_H * ms.zoom))
            ## painted chart (fades out) then 3D galaxies on black (fade in),
            ## with a dip through black between -> "paint dissolves into the stars".
            if eos_paint_alpha(ms.zoom) > 0.0:
                add Transform("gui/gmap/base.png", zoom=ms.zoom, alpha=eos_paint_alpha(ms.zoom))
            if eos_galaxies_alpha(ms.zoom) > 0.0:
                add Transform("gui/gmap/galaxies.png", zoom=ms.zoom, alpha=eos_galaxies_alpha(ms.zoom))
                ## live turntables for galaxies that have one, over their still, fading
                ## in with the galaxy layer. The spin is built at a fixed width (cached
                ## once, so its rotation stays continuous) and the zoom is applied as an
                ## outer Transform. 3D-on-demand; proximity + 6-budget comes next.
                for _gk, _gd in eos_spin_layout.items():
                    if eos_has_spin(_gk):
                        add Transform(eos_spin_view(_gk, _gd[2] * EOS_SPIN_WIDTH * EOS_MAP_SPIN_SCALE, turn_time=EOS_MAP_SPIN_TURN), zoom=ms.zoom, anchor=(0.5, 0.5), alpha=eos_galaxies_alpha(ms.zoom)) pos (int(_gd[0] * ms.zoom), int(_gd[1] * ms.zoom))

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


## Reusable focus-mode preview: a galaxy's 3D spin, large, in the top-left corner,
## with its name. One component, used anywhere a galaxy is "in focus" (the map's
## hover, and reusable elsewhere). Spin direction/speed come from eos_spin_view
## (eos_spin_reverse), so it matches however that galaxy spins on the map.
screen eos_focus_preview(gkey, width=960, spin_pos=(525, 510)):
    if gkey and eos_spin_frames(gkey) > 0:
        add eos_spin_view(gkey, width) pos spin_pos
        text "[eos_gmap_regions[gkey][0]!q]" style "eos_gm_name" xpos 90 ypos 105


## ---------- styles (no box, border or glow on words) ----------
style eos_gm_bottom is default:
    font "fonts/Cinzel-Bold.ttf"
    size 87
    color "#FBEBCB"
style eos_gm_name is default:
    font "fonts/Cinzel-Bold.ttf"
    size 84
    color "#FBEBCB"
style eos_gm_gov is default:
    font "fonts/CrimsonText-Regular.ttf"
    size 56
    color "#E0A84A"
style eos_gm_fact_l is default:
    font "fonts/CrimsonText-Regular.ttf"
    size 53
    color "#FBEBCB"
style eos_gm_fact_v is default:
    font "fonts/CrimsonText-Regular.ttf"
    size 53
    color "#E0A84A"
style eos_gm_enter is default:
    font "fonts/Cinzel-Medium.ttf"
    size 53
    kerning 5
    color "#E0A84A"
style eos_gm_ledger_head is default:
    font "fonts/Cinzel-Bold.ttf"
    size 45
    kerning 5
    color "#E0A84A"
style eos_gm_ledger_name is default:
    font "fonts/Cinzel-Medium.ttf"
    size 50
    color "#FBEBCB"
style eos_gm_kind is default:
    font "fonts/CrimsonText-Regular.ttf"
    size 47
    italic True
    color "#FBEBCB"
style eos_gm_label is default:
    font "fonts/Cinzel-Medium.ttf"
    size 44
    color "#E0A84A"
style eos_gm_back is default:
    background None
style eos_gm_back_text is default:
    font "fonts/Cinzel-Medium.ttf"
    size 57
    color "#FBEBCB"
    hover_color "#E0A84A"
    outlines [(3, "#08191B", 0, 0)]
