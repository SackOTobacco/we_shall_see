## Galaxy map: the painted field with every rendered galaxy spinning in place.
## Hover/selection removed; the map just shows the galaxies and a Back button.
## Art: gui/gmap/. (eos_gmap_regions/_info in eos_gmap_data.rpy and the
## eos_focus_preview screen below are now unused; kept for when selection returns.)

screen galaxy_map(from_event=False):
    modal True
    zorder 200
    add "gui/gmap/base.png"

    ## spinning galaxies: any galaxy with a rendered turntable loops in place at its
    ## map position/size. (Static rendered field layer removed.)
    for _gk, _gd in eos_spin_layout.items():
        $ _sv = eos_spin_view(_gk, _gd[2] * EOS_SPIN_WIDTH)
        if _sv is not None:
            add _sv pos (_gd[0], _gd[1])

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
