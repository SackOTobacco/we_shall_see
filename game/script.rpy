label start:

    "Empire of Suzerain"

    call prologue_001

    call screen galaxy_map

    jump empire_overview


label empire_overview:

    if current_turn > max_turns:

        jump ending

    ## Fill the ruler's desk from the real game state each time it is shown.
    python:
        if active_event and current_event and renpy.has_label(current_event):
            _left = max(1, events_required_this_turn - events_completed_this_turn)
            eos_matters = [("Matters of State", "Your court awaits your word, Sire.", _left, current_event)]
        else:
            eos_matters = []
        eos_works = [p.get("name", "") for p in active_projects]
        eos_forecast = [
            ("Treasury", "+%d" % project_income_bonus, ("Income from royal works" if project_income_bonus else "No income yet")),
            ("Popularity", "+0", "Steady for now"),
            ("Military", "+0", "Nothing in progress"),
        ]

    $ pick = renpy.call_screen("eos_desk")

    if pick == "end_turn":

        if events_completed_this_turn < events_required_this_turn:

            "There are still matters of state requiring your attention."

            jump empire_overview

        $ current_turn += 1

        $ process_turn()

        $ events_completed_this_turn = 0

        $ active_event = True

        $ assign_turn_event()

        jump empire_overview

    elif pick == "map":

        call screen galaxy_map

        jump empire_overview

    elif pick == "project":

        ## No project-start flow yet; return to the desk.
        jump empire_overview

    elif pick and renpy.has_label(pick):

        ## A petition was chosen: attend that event, exactly like the map's
        ## "Review Matters" button (jump to the current event label).
        jump expression pick

    else:

        jump empire_overview
