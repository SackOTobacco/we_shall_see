default codex_current = None

screen codex_popup():
    default codex_scroll_target = None

    zorder 300
    modal True

    ## dim the scene behind the codex (teal, matches the other menus)
    add Solid("#0C2A2D73")

    frame:

        background Frame("gui/overlay/eos_box_dark.png", 0, 0)

        xalign 0.5
        yalign 0.1

        xsize 1230
        ysize 1320

        padding (84, 72)

        has vbox

        text CODEX[codex_current]["name"] style "eos_heading" size 75

        if "title" in CODEX[codex_current]:
            text CODEX[codex_current]["title"] style "eos_text" size 42 color "#E0A84A"

        null height 36

        # The viewport's native wheel handling is disabled below to avoid it
        # competing with these animated, accumulated wheel steps.
        key "viewport_wheelup" action Function(codex_smooth_scroll, -1)
        key "viewport_wheeldown" action Function(codex_smooth_scroll, 1)

        viewport:
            id "codex_biography"

            draggable True
            mousewheel False

            ymaximum 900

            text codex_markup(CODEX[codex_current]["text"]) style "eos_text" size 51

        null height 30

        textbutton "Close":
            style "eosg_mid_button"
            text_style "eosg_word"
            action Hide("codex_popup")
