screen navigation():

    frame:

        xpos 10
        ypos 100

        background None

        vbox:

            spacing 15

            textbutton "Empire":
                style "eosg_mid_button"
                text_style "eosg_word"
                action Return("map")

            textbutton "Overview":
                style "eosg_mid_button"
                text_style "eosg_word"
                action Return("overview")

            textbutton "Codex":
                style "eosg_mid_button"
                text_style "eosg_word"
                action Return("codex")
