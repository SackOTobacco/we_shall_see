## The ruler's desk. Needs eos_gui.rpy (stat bar, fonts, hover) and eos_gmap.rpy (map).
## Run it from your script with:   call eos_rule

## eosg_f: per-button hover helper this pack expects but does not ship.
## No-op dict keeps every button working with its eosg_button gold-hover style.
init python:
    def eosg_f(hov, group, key):
        return {}

## ---------- data: your game changes these ----------
default eos_matters = [     # (title, quote, turns left, label to run when clicked)
    ("The southern petition", "Our granaries stand empty, Sire.", 2, "eos_southern_petition"),
    ("A vacant admiralty", "Two officers seek the post.", 4, "eos_admiralty"),
]
default eos_forecast = [    # (name, change, reason)
    ("Treasury", "+0", "No income yet"),
    ("Popularity", "-1", "Petition unanswered"),
    ("Military", "+0", "Nothing in progress"),
]
default eos_works = []                  # names of running projects
default eos_stat_change = {}            # e.g. {"popularity": -2, "military": 5}

## ---------- loop ----------
## The turn loop lives in script.rpy (label empire_overview), which fills the
## papers from real game state, attends events, and runs the real End Turn.

## ---------- screen ----------
screen eos_desk_changes():
    zorder 60                                           ## above the stat bar
    ## last turn's change beside the stat bar numbers
    for i, (label, var, icon) in enumerate(eos_stats):
        if eos_stat_change.get(var):
            text "%+d" % eos_stat_change[var] style "eos_text" size 30 pos (150 + 496 * i + 210, 74) color ("#D9825B" if eos_stat_change[var] < 0 else "#8FBF9F")

screen eos_desk():
    default hov = {}
    add "gui/desk/hall.png"
    add Solid("#0C2A2D99")                              ## teal 60%
    use eos_statbar

    vbox:
        pos (64, 340)
        spacing 34
        textbutton "Overview" style "eosg_button" text_style "eosg_word" text_color "#E0A84A" action NullAction()
        textbutton "Galaxy Map" style "eosg_button" text_style "eosg_word" action Return("map") properties eosg_f(hov, "nav", "map")
        if hasattr(store, "codex"):
            textbutton "Codex" style "eosg_button" text_style "eosg_word" action ShowMenu("eos_codex", store.codex) properties eosg_f(hov, "nav", "codex")

    ## Petitions
    fixed:
        pos (400, 304)
        xysize (832, 896)
        add Transform("gui/desk/paper_petitions.png", rotate=-1.1, rotate_pad=False)
        vbox:
            pos (60, 56)
            xsize 712
            spacing 10
            text "PETITIONS" style "eos_paper_head"
            text "Your Majesty, these await your word" style "eos_paper_note" xalign 0.5
            add Solid("#2A170C66", xysize=(712, 2))
            if not eos_matters:
                null height 30
                text "\"All is quiet, Sire.\"" style "eos_paper_note" xalign 0.5
            for n, (title, quote, turns, target) in enumerate(eos_matters):
                $ other = hov.get("matter") not in (None, n)
                $ ink = "#2A170C73" if other else ("#8A3B1B" if hov.get("matter") == n else "#2A170C")
                button:
                    background None
                    padding (0, 18)
                    xsize 712
                    hovered SetDict(hov, "matter", n)
                    unhovered SetDict(hov, "matter", None)
                    action Return(target)
                    hbox:
                        spacing 26
                        add ("gui/desk/seal_urgent.png" if turns <= 2 else "gui/desk/seal.png") alpha (0.45 if other else 1.0)
                        vbox:
                            xsize 590
                            text "[title!q]" style "eos_paper_title" color ink
                            text "\"[quote!q]\"" style "eos_paper_note" color ink
                            text "Answer within [turns] turns" style "eos_paper_text" size 30 color ink
                add Solid("#2A170C33", xysize=(712, 2))
        text "— your Chancellor" style "eos_paper_note" xpos 772 xanchor 1.0 ypos 800

    ## Ledger
    fixed:
        pos (1270, 304)
        xysize (592, 896)
        add Transform("gui/desk/paper_ledger.png", rotate=0.7, rotate_pad=False)
        vbox:
            pos (56, 56)
            xsize 480
            spacing 12
            text "THE LEDGER" style "eos_paper_head"
            text "Forecast for next turn" style "eos_paper_note" xalign 0.5
            add Solid("#2A170C66", xysize=(480, 2))
            for name, change, why in eos_forecast:
                null height 6
                fixed:
                    xysize (480, 52)
                    text "[name!q]" style "eos_paper_text"
                    text "[change!q]" style "eos_paper_text" xalign 1.0
                text "[why!q]" style "eos_paper_note" size 30
                add Solid("#2A170C4D", xysize=(480, 2))
        text "— the Royal Treasurer" style "eos_paper_note" xpos 536 xanchor 1.0 ypos 800

    ## Royal Works
    fixed:
        pos (1901, 304)
        xysize (596, 896)
        add Transform("gui/desk/paper_works.png", rotate=1.4, rotate_pad=False)
        vbox:
            pos (58, 56)
            xsize 480
            spacing 24
            text "ROYAL WORKS" style "eos_paper_head"
            text "Projects of the Crown" style "eos_paper_note" xalign 0.5
            add Solid("#2A170C66", xysize=(480, 2))
            if eos_works:
                for w in eos_works:
                    text "[w!q]" style "eos_paper_text" xalign 0.5
            else:
                text "\"No works are under way, Sire.\"" style "eos_paper_note" xalign 0.5 text_align 0.5
            textbutton "Start a project":
                style "eosg_mid_button"
                text_style "eos_paper_title"
                text_hover_color "#8A3B1B"
                action Return("project")
        text "— the Master of Works" style "eos_paper_note" xpos 538 xanchor 1.0 ypos 800

    textbutton "End Turn":
        style "eosg_button"
        text_style "eos_end_turn"
        pos (2500, 1270)
        anchor (1.0, 0.5)
        action If(eos_matters, Show("eos_desk_warn"), Return("end_turn"))

screen eos_desk_warn():
    modal True
    zorder 150
    default hov = {}
    add Solid("#0C2A2DB3")                              ## teal 70%, as Quit
    vbox:
        align (0.5, 0.5)
        spacing 50
        text "[len(eos_matters)] matters are unanswered" style "eos_heading" size 64 xalign 0.5
        hbox:
            xalign 0.5
            spacing 100
            textbutton "Review them" style "eosg_button" text_style "eosg_word_big" action Hide("eos_desk_warn") properties eosg_f(hov, "w", "a")
            textbutton "End anyway" style "eosg_button" text_style "eosg_word_big" action [Hide("eos_desk_warn"), Return("end_turn")] properties eosg_f(hov, "w", "b")

## ---------- styles ----------
style eos_paper_head is eos_text:
    font "fonts/Cinzel-Bold.ttf"
    size 40
    kerning 4
    color "#2A170C"
    xalign 0.5
style eos_paper_title is eos_text:
    font "fonts/Cinzel-Bold.ttf"
    size 36
    color "#2A170C"
style eos_paper_text is eos_text:
    size 40
    color "#2A170C"
style eos_paper_note is eos_text:
    size 32
    italic True
    color "#2A170C"
style eos_end_turn is default:
    font "fonts/Cinzel-Bold.ttf"
    size 74
    kerning 8
    color "#FBEBCB"
    hover_color "#E0A84A"
