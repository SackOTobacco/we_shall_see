## Themed location popups: info panel + action menu. Needs eos_gui.rpy.
##   show screen eos_loc_panel("Isa Bellmaré", "Capital City", "description...")
##   call screen eos_loc_menu("Isa Bellmaré", [("View Codex", "codex"), ("Review Matters", "matters"), ("Imperial Administration", "admin")])
## The menu returns the chosen key, or None for Close.

## Info panel: teal wash on the left, no box, no border.
screen eos_loc_panel(title, subtitle, body):
    zorder 205
    add Solid("#0C2A2DB3") xsize 1000 ysize 1440
    fixed:
        xpos 130 ypos 220 xsize 780
        vbox:
            spacing 14
            text "[title!q]" style "eos_heading" size 56
            text "[subtitle!q]" style "eos_text" color "#E0A84A"
            null height 20
            viewport id "eos_loc_vp":
                xsize 780 ysize 640
                mousewheel True
                text body style "eos_what" xsize 760
    textbutton "Close" style "eosg_button" text_style "eosg_word" pos (110, 1230) action Hide("eos_loc_panel")
    key "game_menu" action Hide("eos_loc_panel")

## Action menu: centered words, same hover rule as the title menu.
screen eos_loc_menu(title, options):
    modal True
    zorder 206
    default hov = {}
    add Solid("#0C2A2DB3")
    vbox:
        xalign 0.5 yalign 0.5
        spacing 34
        text "[title!q]" style "eos_heading" size 56 xalign 0.5
        null height 20
        for n, o in enumerate(options):
            textbutton o[0] action Return(o[1]) style "eosg_mid_button" text_style "eosg_word_big" properties eosg_f(hov, "loc", n)
        textbutton "Close" action Return(None) style "eosg_mid_button" text_style "eosg_word_big" properties eosg_f(hov, "loc", "x")
    key "game_menu" action Return(None)
