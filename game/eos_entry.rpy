## Codex entry popup. Needs eos_gui.rpy.
##   show screen eos_entry("Holy Empire of Caetzar", "Theocratic Oligarchy", body_text)

init offset = 10                        ## wins over the default link style

style hyperlink_text:
    font "fonts/CrimsonText-Regular.ttf"
    color "#E0A84A"
    hover_color "#FBEBCB"
    underline True

screen eos_entry(title, subtitle, body):
    modal True                          ## nothing behind can be clicked
    zorder 210                          ## above the galaxy map (200) and location menu (201)
    add Solid("#0C2A2DF2")              ## teal 95%: nothing shows through

    vbox:
        xalign 0.5
        ypos 80
        spacing 8
        text "[title!q]" style "eos_heading" size 60 xalign 0.5 xmaximum 1900 text_align 0.5
        text "[subtitle!q]" style "eos_text" color "#E0A84A" xalign 0.5

    viewport id "eos_entry_vp":
        pos (630, 290)
        xysize (1300, 940)
        mousewheel True
        draggable True
        text body style "eos_what" xsize 1280 text_align 0.0

    vbar value YScrollValue("eos_entry_vp"):
        pos (1970, 290)
        xysize (8, 940)
        base_bar Solid("#FBEBCB33")
        thumb Solid("#E0A84A", xsize=8, ysize=90)
        unscrollable "hide"

    textbutton "Close":
        style "eosg_button"
        text_style "eosg_word_big"
        xalign 0.5
        ypos 1290
        action Hide("eos_entry")
    key "game_menu" action Hide("eos_entry")
