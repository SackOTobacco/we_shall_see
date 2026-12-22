## Themed location popups: info panel + action menu. Needs eos_gui.rpy.
##   show screen eos_loc_panel("Isa Bellmaré", "Capital City", "description...")
##   call screen eos_loc_menu("Isa Bellmaré", [("View Codex", "codex"), ("Review Matters", "matters"), ("Imperial Administration", "admin")])
## The menu returns the chosen key, or None for Close.

## Info panel: teal wash on the left, no box, no border.
screen eos_loc_panel(title, subtitle, body):
    zorder 205
    add Solid("#0C2A2DB3") xsize 1500 ysize 2160
    fixed:
        xpos 195 ypos 330 xsize 1170
        vbox:
            spacing 21
            text "[title!q]" style "eos_heading" size 84
            text "[subtitle!q]" style "eos_text" color "#E0A84A"
            null height 30
            viewport id "eos_loc_vp":
                xsize 1170 ysize 960
                mousewheel True
                text body style "eos_what" xsize 1140
    textbutton "Close" style "eosg_button" text_style "eosg_word" pos (165, 1845) action Hide("eos_loc_panel")
    key "game_menu" action Hide("eos_loc_panel")

## Action menu: centered words, same hover rule as the title menu.
screen eos_loc_menu(title, options):
    modal True
    zorder 206
    default hov = {}
    add Solid("#0C2A2DB3")
    vbox:
        xalign 0.5 yalign 0.5
        spacing 51
        text "[title!q]" style "eos_heading" size 84 xalign 0.5
        null height 30
        for n, o in enumerate(options):
            textbutton o[0] action Return(o[1]) style "eosg_mid_button" text_style "eosg_word_big" properties eosg_f(hov, "loc", n)
        textbutton "Close" action Return(None) style "eosg_mid_button" text_style "eosg_word_big" properties eosg_f(hov, "loc", "x")
    key "game_menu" action Return(None)
