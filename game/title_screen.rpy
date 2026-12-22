# Empire of Suzerain title screen (2560x1440)
# Replace the existing "screen main_menu" in screens.rpy with this one.

default eos_menu_open = False

screen main_menu():
    tag menu

    add "gui/main_menu.png"

    ## TEST: one spinning galaxy on the title screen (remove when confirmed)
    add eos_spin_view("kamm_emp", 900) pos (1280, 780)

    text "Empire of Suzerain" style "eos_title" xpos 1280 ypos 296 anchor (0.5, 0.5)

    if not eos_menu_open:
        add "gui/overlay/title_bottom_fade.png" ypos 992
        text "Click anywhere to start" style "eos_prompt" xpos 1280 ypos 1279 anchor (0.5, 0.5)
        button:
            xysize (2560, 1440)
            background None
            action SetVariable("eos_menu_open", True)
        key "K_RETURN" action SetVariable("eos_menu_open", True)
        key "K_SPACE" action SetVariable("eos_menu_open", True)

    else:
        add "gui/overlay/menu_box.png" pos (960, 972)
        textbutton "Start" style "eos_button" text_style "eos_word" ypos 1031 action Start()
        textbutton "Load" style "eos_button" text_style "eos_word" ypos 1092 action ShowMenu("load")
        textbutton "Preferences" style "eos_button" text_style "eos_word" ypos 1153 action ShowMenu("preferences")
        textbutton "About" style "eos_button" text_style "eos_word" ypos 1214 action ShowMenu("about")
        textbutton "Quit" style "eos_button" text_style "eos_word" ypos 1274 action Quit(confirm=False)

style eos_title is default:
    font "fonts/Cinzel-Bold.ttf"
    size 115
    kerning 10
    color "#FBEBCB"

style eos_prompt is default:
    font "fonts/Cinzel-Medium.ttf"
    size 48
    kerning 6
    color "#FBEBCB"

style eos_button is default:
    xpos 1280
    xanchor 0.5
    yanchor 0.5
    xysize (560, 60)
    background None
    hover_background Frame("gui/button/hover_highlight.png", 0, 0)

style eos_word is default:
    font "fonts/Cinzel-Medium.ttf"
    size 35
    kerning 5
    xalign 0.5
    yalign 0.5
    idle_color "#FBEBCB"
    hover_color "#E0A84A"
    idle_outlines [(3, "#08191B00", 0, 0)]
    hover_outlines [(3, "#08191B", 0, 0)]
