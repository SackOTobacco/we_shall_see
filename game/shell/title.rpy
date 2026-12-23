# Empire of Suzerain title screen (2560x1440)
# Replace the existing "screen main_menu" in screens.rpy with this one.

default eos_menu_open = False

screen main_menu():
    tag menu

    add eos_cover("gui/main_menu.png")

    text "Empire of Suzerain" style "eos_title" xpos 1920 ypos 444 anchor (0.5, 0.5)

    if not eos_menu_open:
        add eos_band("gui/overlay/title_bottom_fade.png")
        text "Click anywhere to start" style "eos_prompt" xpos 1920 ypos 1919 anchor (0.5, 0.5)
        button:
            xysize (3840, 2160)
            background None
            action SetVariable("eos_menu_open", True)
        key "K_RETURN" action SetVariable("eos_menu_open", True)
        key "K_SPACE" action SetVariable("eos_menu_open", True)

    else:
        ## menu layout driven by shared constants, so the panel always frames the buttons
        $ _mcx = 1920                 ## button column centre
        $ _mtop = 1547                ## first button (centre)
        $ _mstep = 91                 ## row spacing
        $ _mcy = _mtop + _mstep * 2   ## centre of the 5-row stack
        add Transform("gui/overlay/menu_box.png", xysize=(1040, _mstep * 5 + 170), anchor=(0.5, 0.5), pos=(_mcx, _mcy))
        textbutton "Start" style "eos_button" text_style "eos_word" ypos _mtop action Start()
        textbutton "Load" style "eos_button" text_style "eos_word" ypos (_mtop + _mstep) action ShowMenu("load")
        textbutton "Preferences" style "eos_button" text_style "eos_word" ypos (_mtop + _mstep * 2) action ShowMenu("preferences")
        textbutton "About" style "eos_button" text_style "eos_word" ypos (_mtop + _mstep * 3) action ShowMenu("about")
        textbutton "Quit" style "eos_button" text_style "eos_word" ypos (_mtop + _mstep * 4) action Quit(confirm=False)

style eos_title is default:
    font "fonts/Cinzel-Bold.ttf"
    size 173
    kerning 15
    color "#FBEBCB"

style eos_prompt is default:
    font "fonts/Cinzel-Medium.ttf"
    size 50
    kerning 6
    color "#FBEBCB"

style eos_button is default:
    xpos 1920
    xanchor 0.5
    yanchor 0.5
    xysize (840, 90)
    background None
    hover_background Frame("gui/button/hover_highlight.png", 0, 0)

style eos_word is default:
    font "fonts/Cinzel-Medium.ttf"
    size 53
    kerning 8
    xalign 0.5
    yalign 0.5
    idle_color "#FBEBCB"
    hover_color "#E0A84A"
    idle_outlines [(3, "#08191B00", 0, 0)]
    hover_outlines [(3, "#08191B", 0, 0)]
