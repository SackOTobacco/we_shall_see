screen codex_hover_tooltip(heading, description, tooltip_x, tooltip_y):
    modal False
    sensitive False
    zorder 200

    frame:
        xpos tooltip_x
        ypos tooltip_y
        xsize 660
        padding (2, 2)
        background "#9a7c3b"

        frame:
            xfill True
            padding (30, 23)
            background "#11110f"

            vbox:
                xfill True
                spacing 15

                text heading:
                    xalign 0.5
                    text_align 0.5
                    size 33
                    color "#d8bd78"

                add Solid("#806a3d") xsize 540 ysize 2 xalign 0.5

                text description:
                    xalign 0.5
                    text_align 0.5
                    xmaximum 570
                    size 27
                    color "#d0cec8"
