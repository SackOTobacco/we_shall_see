## Empire of Suzerain GUI (2560x1440)
## Drop into game/. "init offset" makes these screens override the stock ones,
## so you do not delete anything. Remove this file to go back.
## The title screen is separate: title_screen.rpy.

init offset = 2

## Player-adjustable dialogue text size (set in Preferences, persists across sessions).
default persistent.eos_text_size = 38

## Center all dialogue/narration in the eos say box. These gui.dialogue_* values
## leak onto the "what" text via the character, so the default left-aligned ones
## (xpos 536, text_align 0.0) pushed short lines to the lower-left. Centering them
## here makes every line uniform, short or long, bare narration or spoken.
define gui.dialogue_xpos = 430       ## (2560 - 1700) / 2, so the 1700-wide block is centered
define gui.dialogue_ypos = 0
define gui.dialogue_width = 1700
define gui.dialogue_text_xalign = 0.5

## ---------- styles ----------
style eosg_word is default:
    font "fonts/Cinzel-Medium.ttf"
    size 35
    kerning 4
    xalign 0.5
    yalign 0.5
    text_align 0.5
    color "#FBEBCB"
    hover_color "#E0A84A"
    selected_color "#E0A84A"
    insensitive_color "#FBEBCB66"
    outlines [(3, "#08191B00", 0, 0)]
    hover_outlines [(3, "#08191B", 0, 0)]
    selected_outlines [(3, "#08191B", 0, 0)]

style eosg_word_big is eosg_word:
    size 38

style eosg_word_small is eosg_word:
    size 28

style eosg_button is default:
    background None
    hover_background Frame("gui/button/hover_highlight.png", 0, 0)
    selected_background Frame("gui/button/hover_highlight.png", 0, 0)
    padding (48, 10)

style eosg_mid_button is eosg_button:
    xalign 0.5

style eos_text is default:
    font "fonts/CrimsonText-Regular.ttf"
    size 40
    color "#FBEBCB"

style eos_heading is eos_text:
    font "fonts/Cinzel-Bold.ttf"
    size 90
    kerning 8

style eos_who is eos_heading:
    size 48
    kerning 5
    color "#E0A84A"
    xalign 0.5

style eos_what is eos_text:
    size 38
    xalign 0.5
    xmaximum 1700
    text_align 0.5

## ---------- dialogue ----------
screen say(who, what):
    add "gui/overlay/eos_dialogue.png" ypos 1000

    vbox:
        xpos 1280
        xanchor 0.5
        ypos 1375
        yanchor 1.0
        spacing 16

        if who is not None:
            text who id "who" style "eos_who"

        window:
            id "window"
            style "eos_say_window"
            text what id "what" style "eos_what" size (persistent.eos_text_size or 38)

    if not renpy.variant("small"):
        add SideImage() xalign 0.0 yalign 1.0

style eos_say_window is default:
    background None

## Kill Ren'Py's default black dialogue textbox (gui/textbox.png). The teal
## eos_dialogue.png is the box now; without this the black one doubles up behind it.
style window:
    background None
    ypos 0
    ysize None

screen quick_menu():
    zorder 100
    if quick_menu:
        hbox:
            xalign 0.5
            ## In dialogue the text box sits at the bottom, so move this bar to
            ## the top; otherwise keep it at the bottom.
            ypos (36 if renpy.get_screen("say") else 1372)
            spacing 8
            style_prefix "eos_quick"
            textbutton _("Back") action Rollback()
            textbutton _("History") action ShowMenu("history")
            textbutton _("Skip") action Skip() alternate Skip(fast=True, confirm=True)
            textbutton _("Auto") action Preference("auto-forward", "toggle")
            textbutton _("Save") action ShowMenu("save")
            textbutton _("Prefs") action ShowMenu("preferences")

style eos_quick_button is eosg_button:
    padding (30, 6)
style eos_quick_button_text is eosg_word_small:
    size 26

## ---------- choices ----------
screen choice(items):
    frame:
        style "eos_choice_box"
        vbox:
            xfill True
            spacing 36
            for i in items:
                textbutton i.caption action i.action style "eosg_mid_button" text_style "eosg_word_big"

style eos_choice_box is default:
    background Frame("gui/overlay/eos_box.png", 0, 0)
    xalign 0.5
    yalign 0.4
    xsize 1400
    padding (60, 60, 60, 90)

## ---------- game menu frame: save, load, preferences, history, about ----------
screen game_menu(title, scroll=None, yinitial=0.0, spacing=0):
    if main_menu:
        add "gui/main_menu.png"
    else:
        add "gui/game_menu.png"

    ## 60% teal (55% behind save slots)
    add Solid("#0C2A2D8C" if title in (_("Save"), _("Load")) else "#0C2A2D99")

    text title style "eos_heading" xalign 0.5 ypos 130

    fixed:
        xpos 400
        ypos 290
        xysize (1760, 940)

        if scroll:
            viewport:
                yinitial yinitial
                mousewheel True
                draggable True
                pagekeys True
                vbox:
                    xfill True
                    spacing (spacing or 24)
                    transclude
        else:
            transclude

    hbox:
        xalign 0.5
        ypos 1320
        spacing 20
        style_prefix "eos_tab"
        textbutton _("History") action ShowMenu("history")
        if not main_menu:
            textbutton _("Save") action ShowMenu("save")
        textbutton _("Load") action ShowMenu("load")
        textbutton _("Preferences") action ShowMenu("preferences")
        if main_menu:
            textbutton _("About") action ShowMenu("about")
        else:
            textbutton _("Main Menu") action MainMenu()
        textbutton _("Quit") action Quit(confirm=not main_menu)
        textbutton _("Return") action Return()

    if main_menu:
        key "game_menu" action ShowMenu("main_menu")

style eos_tab_button is eosg_button:
    padding (36, 10)
style eos_tab_button_text is eosg_word:
    size 32

## ---------- save and load ----------
screen save():
    tag menu
    use file_slots(_("Save"))

screen load():
    tag menu
    use file_slots(_("Load"))

screen file_slots(title):
    use game_menu(title):
        vbox:
            xalign 0.5
            spacing 30

            grid 3 2:
                spacing 60
                for i in range(6):
                    $ slot = i + 1
                    button:
                        style "eos_slot"
                        action FileAction(slot)
                        key "save_delete" action FileDelete(slot)
                        vbox:
                            xsize 512
                            spacing 14
                            fixed:
                                xysize (512, 288)
                                add Solid("#0C2A2D80")
                                add Transform(FileScreenshot(slot), size=(512, 288))
                            text FileTime(slot, format=_("{#file_time}%d %b, %H:%M"), empty=_("Empty slot")) style "eosg_slot_text"

            hbox:
                xalign 0.5
                style_prefix "eos_tab"
                textbutton _("<") action FilePagePrevious()
                if config.has_autosave:
                    textbutton _("{#auto_page}A") action FilePage("auto")
                for page in range(1, 6):
                    textbutton "[page]" action FilePage(page)
                textbutton _(">") action FilePageNext()

style eosg_slot_text is eosg_word_small:
    yalign 0.0

style eos_slot is default:
    xysize (532, 352)
    background None
    hover_background Solid("#E0A84A55")
    padding (10, 10)

## ---------- preferences ----------
screen preferences():
    tag menu
    use game_menu(_("Preferences")):
        vbox:
            xalign 0.5
            spacing 40

            for label, value in [(_("Music"), Preference("music volume")),
                                 (_("Sound"), Preference("sound volume")),
                                 (_("Text speed"), Preference("text speed")),
                                 (_("Auto forward"), Preference("auto-forward time"))]:
                hbox:
                    text label style "eos_label"
                    bar value value style "eos_slider"

            hbox:
                text _("Text size") style "eos_label"
                bar value FieldValue(persistent, "eos_text_size", 28, offset=28, step=2, force_step=True) style "eos_slider"

            if renpy.variant("pc") or renpy.variant("web"):
                hbox:
                    text _("Display") style "eos_label"
                    textbutton _("Window") action Preference("display", "window") style "eosg_button" text_style "eosg_word"
                    textbutton _("Fullscreen") action Preference("display", "fullscreen") style "eosg_button" text_style "eosg_word"

            hbox:
                text _("Skip") style "eos_label"
                textbutton _("Seen text") action Preference("skip", "seen") style "eosg_button" text_style "eosg_word"
                textbutton _("All text") action Preference("skip", "all") style "eosg_button" text_style "eosg_word"

style eos_label is eosg_word:
    xsize 460
    xalign 0.0
    text_align 0.0

style eos_slider is default:
    xsize 600
    ysize 30
    yalign 0.5
    left_bar Frame("gui/slider/eos_bar_full.png", 4, 0)
    right_bar Frame("gui/slider/eos_bar_empty.png", 4, 0)
    thumb "gui/slider/eos_thumb.png"
    thumb_offset 15

## ---------- history ----------
screen history():
    tag menu
    predict False
    use game_menu(_("History"), scroll="viewport", yinitial=1.0, spacing=50):
        for h in _history_list:
            hbox:
                spacing 40
                text (renpy.filter_text_tags(h.who, allow=set()) if h.who else "") style "eos_hist_who" substitute False
                text renpy.filter_text_tags(h.what, allow=set()) style "eos_hist_what" substitute False
        if not _history_list:
            text _("Nothing has been said yet.") style "eos_text" xalign 0.5

style eos_hist_who is eos_who:
    size 36
    xsize 420
    xalign 0.0

style eos_hist_what is eos_text:
    xsize 1240

## ---------- confirm (quit, overwrite, delete) ----------
screen confirm(message, yes_action, no_action):
    modal True
    zorder 200
    add Solid("#0C2A2DB3")    ## 70% over the whole screen

    vbox:
        align (0.5, 0.5)
        spacing 70
        text _(message) style "eos_heading" size 60 xalign 0.5 xmaximum 1800 text_align 0.5
        hbox:
            xalign 0.5
            spacing 180
            textbutton _("Yes") action yes_action style "eosg_button" text_style "eosg_word_big"
            textbutton _("No") action no_action style "eosg_button" text_style "eosg_word_big"

    key "game_menu" action no_action

## ---------- stat bar ----------
## Change the middle column to your real variable names.
define eos_stats = [
    ("Treasury", "treasury", "treasury"),
    ("Majesty", "imperial_majesty", "majesty"),
    ("Popularity", "popularity", "popularity"),
    ("Military", "military", "military"),
    ("Turn", "current_turn", "turn"),
]

screen eos_statbar():
    zorder 50
    add "gui/overlay/eos_topbar.png"
    hbox:
        xpos 150
        ypos 28
        for label, var, icon in eos_stats:
            fixed:
                xysize (496, 96)
                add "gui/icons/%s.png" % icon zoom 0.7 yalign 0.5
                text label style "eos_stat_label" xpos 90 ypos 6
                text str(getattr(store, var, "?")) style "eos_text" xpos 90 ypos 40 substitute False

style eos_stat_label is eos_who:
    size 24
    xalign 0.0

## ---------- event popup ----------
## items is a list of (caption, action)
screen eos_event(title, body, items):
    modal True
    add Solid("#0C2A2D40")
    frame:
        style "eos_event_box"
        vbox:
            xfill True
            spacing 34
            text title style "eos_heading" size 64 xalign 0.5
            text body style "eos_what"
            null height 40
            for caption, act in items:
                textbutton caption action act style "eosg_mid_button" text_style "eosg_word_big"

style eos_event_box is default:
    background Frame("gui/overlay/eos_box_dark.png", 0, 0)
    xalign 0.5
    yalign 0.5
    xsize 1700
    padding (50, 70, 50, 110)

## ---------- codex ----------
## entries = {"People": [("The Chancellor", "Keeper of the Seal", "Text")], ...}
screen eos_codex(entries):
    tag menu
    default tab = list(entries)[0]
    default pick = 0

    add "gui/game_menu.png"
    add Solid("#0C2A2D73")
    text _("Codex") style "eos_heading" xalign 0.5 ypos 130

    frame:
        style "eos_codex_side"
        vbox:
            xfill True
            spacing 30
            for name in entries:
                textbutton name action [SetScreenVariable("tab", name), SetScreenVariable("pick", 0)] selected (tab == name) style "eosg_mid_button" text_style "eosg_word"
            null height 40
            for n, item in enumerate(entries[tab]):
                textbutton item[0] action SetScreenVariable("pick", n) selected (pick == n) style "eosg_mid_button" text_style "eosg_word_small"

    frame:
        style "eos_codex_page"
        if entries[tab]:
            vbox:
                spacing 24
                text entries[tab][pick][0] style "eos_heading" size 56
                text entries[tab][pick][1] style "eos_text" color "#E0A84A"
                null height 20
                text entries[tab][pick][2] style "eos_text" xsize 1240

    textbutton _("Return") action Return() style "eosg_mid_button" text_style "eosg_word" ypos 1320

style eos_codex_side is default:
    background Frame("gui/overlay/eos_box.png", 0, 0)
    pos (320, 320)
    xysize (460, 900)
    padding (20, 40)

style eos_codex_page is default:
    background Frame("gui/overlay/eos_box_dark.png", 0, 0)
    pos (832, 320)
    xysize (1408, 900)
    padding (80, 60)
