## Galaxy map with hover info (replaces the old world-map galaxy_map).
## Hover a galaxy: it lights, the rest dims, an info block + world pips + a
## ledger fade in. Hover a pip or ledger row: that world gilts, others fade.
## Data: eos_gmap_regions + eos_gmap_info (eos_gmap_data.rpy). Art: gui/gmap/.
## Returns "back", a galaxy key, or ("world", galaxy, index). Current callers
## ignore the return (the map just closes), so clicks are hover-only for now.

screen galaxy_map(from_event=False):
    modal True
    zorder 200
    default hov = None
    default pip = None

    add "gui/gmap/base.png"

    ## spinning galaxies: any galaxy with a rendered turntable loops in place at its
    ## map position/size. (Static rendered field layer removed.)
    for _gk, _gd in eos_spin_layout.items():
        $ _sv = eos_spin_view(_gk, _gd[2] * EOS_SPIN_WIDTH)
        if _sv is not None:
            add _sv pos (_gd[0], _gd[1])

    ## dim everything, then redraw the hovered galaxy lit
    if hov:
        add Solid("#00000073")
        add ("gui/gmap/" + hov + "_hover.png") pos eos_gmap_regions[hov][1]

    ## invisible galaxy hit areas (hover only; no galaxy sub-view yet)
    for gkey in eos_gmap_regions:
        imagebutton:
            pos eos_gmap_regions[gkey][1]
            idle Transform(("gui/gmap/" + gkey + "_hit.png"), alpha=0.0)
            focus_mask ("gui/gmap/" + gkey + "_hit.png")
            hovered [SetScreenVariable("hov", gkey), SetScreenVariable("pip", None)]
            unhovered [SetScreenVariable("hov", None), SetScreenVariable("pip", None)]
            action NullAction()

    ## selected galaxy: show its 3D spin, large, in the top-left corner (if rendered)
    use eos_focus_preview(hov)

    if hov:
        $ _gname = eos_gmap_regions[hov][0]
        $ _gx = eos_gmap_regions[hov][1][0]
        $ _ginfo = eos_gmap_info.get(hov)

        if _ginfo is None:
            ## galaxy with no entry: just its name at the bottom
            text "[_gname!q]" style "eos_gm_bottom" xpos 1280 ypos 1385 anchor (0.5, 0.5)

        else:
            ## ---- info block, on the side with room ----
            $ _right = _gx < 1500
            $ _bx = (min(_gx + 470, 1700)) if _right else (max(_gx - 830, 60))
            fixed:
                pos (_bx, 280)
                xysize (800, 470)
                add Transform(("gui/gmap/fade_r.png" if _right else "gui/gmap/fade_l.png"), xysize=(800, 470))
                vbox:
                    pos ((48 if _right else 120), 34)
                    xsize 640
                    spacing 8
                    text "[_gname!q]" style "eos_gm_name"
                    text "[_ginfo['gov']!q]" style "eos_gm_gov"
                    null height 16
                    for _fl, _fv in _ginfo["facts"]:
                        hbox:
                            spacing 18
                            text "[_fl!q]" style "eos_gm_fact_l"
                            text "[_fv!q]" style "eos_gm_fact_v"
                    null height 14
                    text "Known worlds  [len(_ginfo['worlds'])]" style "eos_gm_fact_l"

            ## ---- ledger, lower left ----
            fixed:
                pos (70, 800)
                xysize (1024, 620)
                add "gui/gmap/ledger_wash.png"
                vbox:
                    pos (44, 34)
                    xsize 820
                    spacing 6
                    text "WORLDS OF [_gname.upper()]" style "eos_gm_ledger_head"
                    null height 12
                    for _n in range(len(_ginfo["worlds"])):
                        $ _w = _ginfo["worlds"][_n]
                        $ _rc = "#E0A84A" if pip == _n else ("#FBEBCB73" if pip is not None else "#FBEBCB")
                        button:
                            background None
                            xsize 780
                            padding (0, 6)
                            hovered [SetScreenVariable("pip", _n), SetScreenVariable("hov", hov)]
                            unhovered [SetScreenVariable("pip", None), SetScreenVariable("hov", None)]
                            action Return(("world", hov, _n))
                            hbox:
                                xfill True
                                text "[_w[0]!q]" style "eos_gm_ledger_name" color _rc
                                text "[_w[1]!q]" style "eos_gm_kind" color _rc xalign 1.0

            ## ---- world pips on the map ----
            for _n in range(len(_ginfo["worlds"])):
                $ _w = _ginfo["worlds"][_n]
                $ _cap = _w[1].startswith("Capital")
                $ _on = (pip == _n)
                $ _dim = (pip is not None and pip != _n)
                $ _pimg = ("gui/gmap/pip_star_hover.png" if _on else "gui/gmap/pip_star.png") if _cap else ("gui/gmap/pip_dot_hover.png" if _on else "gui/gmap/pip_dot.png")
                imagebutton:
                    pos _w[2]
                    anchor (0.5, 0.5)
                    idle Transform(_pimg, alpha=(0.45 if _dim else 1.0))
                    hovered [SetScreenVariable("pip", _n), SetScreenVariable("hov", hov)]
                    unhovered [SetScreenVariable("pip", None), SetScreenVariable("hov", None)]
                    action Return(("world", hov, _n))
                if _on:
                    vbox:
                        pos (_w[2][0] + 32, _w[2][1] - 24)
                        spacing 2
                        text "[_w[0]!q]" style "eos_gm_label"
                        text "[_w[1]!q]" style "eos_gm_kind"

    textbutton (_("Return to Event") if from_event else _("Back")):
        style "eos_gm_back"
        text_style "eos_gm_back_text"
        xpos 2460 ypos 1380 anchor (1.0, 0.5)
        action Return("back")


## Reusable focus-mode preview: a galaxy's 3D spin, large, in the top-left corner,
## with its name. One component, used anywhere a galaxy is "in focus" (the map's
## hover, and reusable elsewhere). Spin direction/speed come from eos_spin_view
## (eos_spin_reverse), so it matches however that galaxy spins on the map.
screen eos_focus_preview(gkey, width=640, spin_pos=(350, 340)):
    if gkey and eos_spin_frames(gkey) > 0:
        add eos_spin_view(gkey, width) pos spin_pos
        text "[eos_gmap_regions[gkey][0]!q]" style "eos_gm_name" xpos 60 ypos 70


## ---------- styles (no box, border or glow on words) ----------
style eos_gm_bottom is default:
    font "fonts/Cinzel-Bold.ttf"
    size 58
    color "#FBEBCB"
style eos_gm_name is default:
    font "fonts/Cinzel-Bold.ttf"
    size 56
    color "#FBEBCB"
style eos_gm_gov is default:
    font "fonts/CrimsonText-Regular.ttf"
    size 37
    color "#E0A84A"
style eos_gm_fact_l is default:
    font "fonts/CrimsonText-Regular.ttf"
    size 35
    color "#FBEBCB"
style eos_gm_fact_v is default:
    font "fonts/CrimsonText-Regular.ttf"
    size 35
    color "#E0A84A"
style eos_gm_enter is default:
    font "fonts/Cinzel-Medium.ttf"
    size 35
    kerning 3
    color "#E0A84A"
style eos_gm_ledger_head is default:
    font "fonts/Cinzel-Bold.ttf"
    size 30
    kerning 3
    color "#E0A84A"
style eos_gm_ledger_name is default:
    font "fonts/Cinzel-Medium.ttf"
    size 33
    color "#FBEBCB"
style eos_gm_kind is default:
    font "fonts/CrimsonText-Regular.ttf"
    size 31
    italic True
    color "#FBEBCB"
style eos_gm_label is default:
    font "fonts/Cinzel-Medium.ttf"
    size 29
    color "#E0A84A"
style eos_gm_back is default:
    background None
style eos_gm_back_text is default:
    font "fonts/Cinzel-Medium.ttf"
    size 38
    color "#FBEBCB"
    hover_color "#E0A84A"
    outlines [(3, "#08191B", 0, 0)]
