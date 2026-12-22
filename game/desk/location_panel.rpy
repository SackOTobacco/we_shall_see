## Location popups over the galaxy map.
##
## location_panel  = the action menu (shown as an overlay by the map markers in
##                   systems/map.rpy). Themed to match eos_loc_menu, but kept
##                   overlay-based (Show) with self-contained actions so the map
##                   stays behind it and nothing in the map flow changes.
## "View Codex"    = opens the themed info panel eos_loc_panel (eos_location.rpy).
##
## zorder 201 so it sits above the modal galaxy map (zorder 200).

screen location_panel(location, from_event=False):

    zorder 201
    modal True

    add Solid("#0C2A2DB3")                      ## teal 70%, matches the menu theme

    vbox:

        xalign 0.5
        yalign 0.5
        spacing 51

        text CODEX[location]["name"] style "eos_heading" size 84 xalign 0.5

        null height 30

        if location == "isa_bellmare" and active_event and from_event:

            textbutton "Return to Event":
                style "eosg_mid_button"
                text_style "eosg_word_big"
                action [Hide("location_panel"), Hide("galaxy_map")]

        elif location == "isa_bellmare" and active_event:

            textbutton "Review Matters":
                style "eosg_mid_button"
                text_style "eosg_word_big"
                action [Hide("location_panel"), Jump(current_event)]

        textbutton "View Codex":
            style "eosg_mid_button"
            text_style "eosg_word_big"
            action [Hide("location_panel"), Function(codex_link, location)]

        if location == "isa_bellmare":

            textbutton "Imperial Administration":
                style "eosg_mid_button"
                text_style "eosg_word_big"
                action [Hide("location_panel"), Jump("empire_overview")]

        textbutton "Close":
            style "eosg_mid_button"
            text_style "eosg_word_big"
            action Hide("location_panel")

    key "game_menu" action Hide("location_panel")
