## Empire of Suzerain GUI (3840x2160)
## Drop into game/. "init offset" makes these screens override the stock ones,
## so you do not delete anything. Remove this file to go back.
## The title screen is separate: title_screen.rpy.

## OVERRIDE ORDER: init offset 2. LIVE copy of say / choice / quick_menu / game_menu /
## save / load / preferences / history / confirm (wins over screens.rpy). See README.md table.
init offset = 2

## Player-adjustable dialogue text size (set in Preferences, persists across sessions).
default persistent.eos_text_size = 57

init python:
    ## resolution migrated 2560->3840 (x1.5); bump a dialogue size saved at the old scale
    if persistent.eos_text_size and persistent.eos_text_size < 42:
        persistent.eos_text_size = 57

    ## Resolution-independent art helpers. They read each asset's real pixel size,
    ## so a fullscreen/band image always fits the current screen - no matter the
    ## game resolution or whether the art has been re-exported larger yet.
    def eos_cover(img):
        ## scale a (16:9) fullscreen image to fill the whole screen
        w, h = renpy.image_size(img)
        return Transform(img, zoom=config.screen_width / float(w))
    def eos_band(img):
        ## full-width bottom band: fit to screen width, pinned to the bottom edge
        w, h = renpy.image_size(img)
        return Transform(img, zoom=config.screen_width / float(w), anchor=(0.0, 1.0), pos=(0, config.screen_height))

## Center all dialogue/narration in the eos say box. These gui.dialogue_* values
## leak onto the "what" text via the character, so the default left-aligned ones
## (xpos 804, text_align 0.0) pushed short lines to the lower-left. Centering them
## here makes every line uniform, short or long, bare narration or spoken.
## Neutral dialogue config: the one box is positioned by the say screen below,
## so every character inherits the same centred layout (no per-character drift).
define gui.dialogue_xpos = 0
define gui.dialogue_ypos = 0
define gui.dialogue_width = 2550
define gui.dialogue_text_xalign = 0.5

## ---------- styles ----------
style eosg_word is default:
    font "fonts/Cinzel-Medium.ttf"
    size 53
    kerning 6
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
    size 57

style eosg_word_small is eosg_word:
    size 42

style eosg_button is default:
    background None
    hover_background Frame("gui/button/hover_highlight.png", 0, 0)
    selected_background Frame("gui/button/hover_highlight.png", 0, 0)
    padding (72, 15)

style eosg_mid_button is eosg_button:
    xalign 0.5

style eos_text is default:
    font "fonts/CrimsonText-Regular.ttf"
    size 60
    color "#FBEBCB"

style eos_heading is eos_text:
    font "fonts/Cinzel-Bold.ttf"
    size 135
    kerning 12

style eos_who is eos_heading:
    size 72
    kerning 8
    color "#E0A84A"
    xalign 0.5

## DRY dialogue layout: the say box is ONE fixed-width, centred block, so every
## line (any character, any length) starts and centres in the same place. Change
## the width/alignment here and all dialogue follows. (gui.dialogue_* are unused.)
define EOS_SAY_WIDTH = 2550
define EOS_SAY_TOP = 1670      ## fixed top of the text box (same level every time).
                              ## 4-line max @57 clears easily: 1670 + 90 name slot +
                              ## 4*75 line height = 2060, 100px bottom margin.
define EOS_SAY_NAME_H = 90     ## reserved height for the speaker name slot
style eos_what is eos_text:
    size 57
    xalign 0.5            ## centre the text block (works for 1 line or many)
    text_align 0.5        ## centre wrapped lines within the block
    xmaximum EOS_SAY_WIDTH
## Characters inject their "what" via the say_dialogue style; make it the same one,
## so no per-character property fights the centred box.
## NOTE: screens.rpy's shadowed `style say_dialogue:` block is still LIVE for
## styling (only SCREENS are overridden by init offset; STYLE blocks accumulate
## across files). It sets a direct `xpos 0`; `is eos_what` only re-parents, so
## that xpos 0 survives and, with eos_what's inherited `xanchor 0.5` (from
## `xalign 0.5`), pinned the text's CENTRE to the box's left edge, running the
## start of every line off screen. Re-assert the centred layout as DIRECT
## properties here so the leaked xpos/xsize are overridden.
style say_dialogue is eos_what:
    xpos 0.5
    xanchor 0.5
    xsize EOS_SAY_WIDTH
    xmaximum EOS_SAY_WIDTH
    text_align 0.5

## ---------- dialogue ----------
screen say(who, what):
    add eos_band("gui/overlay/eos_dialogue.png")

    ## THE dialogue box: one fixed-width, fixed-TOP, centred frame used by every
    ## character and the narrator. The name sits in a reserved slot so the "what"
    ## text always starts at the SAME vertical level - whether it's the prologue
    ## narration, an event, 1 line or 3, with a speaker or without.
    frame:
        style "eos_say_frame"
        has vbox
        spacing 0
        ## fixed-height name slot (keeps "what" at a constant y with or without a name)
        fixed:
            xsize EOS_SAY_WIDTH
            ysize EOS_SAY_NAME_H
            if who is not None:
                text who id "who" style "eos_who" xalign 0.5 yalign 1.0
        text what id "what" style "eos_what" size (persistent.eos_text_size or 57)

    if not renpy.variant("small"):
        add SideImage() xalign 0.0 yalign 1.0

style eos_say_frame is default:
    background None
    padding (0, 0)
    xsize EOS_SAY_WIDTH
    xpos 1920
    xanchor 0.5
    ypos EOS_SAY_TOP
    yanchor 0.0

## Kill Ren'Py's default black dialogue textbox (gui/textbox.png). The teal
## eos_dialogue.png is the box now; without this the black one doubles up behind it.
style window:
    background None
    ypos 0
    ysize None

screen quick_menu():
    zorder 100
    ## The quick bar is dialogue navigation, so show it ONLY while a say/narration
    ## line is on screen. That hides it on the desk, codex, event popups and every
    ## other full-UI screen, where it used to float over their own controls. It also
    ## stays hidden on the galaxy map, which has its own controls.
    if quick_menu and renpy.get_screen("say") and not renpy.get_screen("galaxy_map"):
        hbox:
            xalign 0.5
            ## The dialogue text box sits at the bottom, so the bar goes to the top.
            ypos 36
            spacing 12
            style_prefix "eos_quick"
            textbutton _("Back") action Rollback()
            textbutton _("History") action ShowMenu("history")
            textbutton _("Skip") action Skip() alternate Skip(fast=True, confirm=True)
            textbutton _("Auto") action Preference("auto-forward", "toggle")
            textbutton _("Save") action ShowMenu("save")
            textbutton _("Prefs") action ShowMenu("preferences")

style eos_quick_button is eosg_button:
    padding (45, 9)
style eos_quick_button_text is eosg_word_small:
    size 39

## ---------- choices ----------
screen choice(items):
    frame:
        style "eos_choice_box"
        vbox:
            xfill True
            spacing 49
            for i in items:
                textbutton i.caption action i.action style "eosg_mid_button" text_style "eosg_word_big"

style eos_choice_box is default:
    background Frame("gui/overlay/eos_box.png", 0, 0)
    xalign 0.5
    yalign 0.4
    xsize 2100
    padding (90, 81, 90, 122)

## ---------- game menu frame: save, load, preferences, history, about ----------
screen game_menu(title, scroll=None, yinitial=0.0, spacing=0):
    if main_menu:
        add eos_cover("gui/main_menu.png")
    else:
        add eos_cover("gui/game_menu.png")

    ## 60% teal (55% behind save slots)
    add Solid("#0C2A2D8C" if title in (_("Save"), _("Load")) else "#0C2A2D99")

    text title style "eos_heading" xalign 0.5 ypos 195

    fixed:
        xpos 600
        ypos 435
        xysize (2640, 1410)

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
        ypos 1980
        spacing 30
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
    padding (54, 15)
style eos_tab_button_text is eosg_word:
    size 48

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
            spacing 45

            grid 3 2:
                spacing 90
                for i in range(6):
                    $ slot = i + 1
                    button:
                        style "eos_slot"
                        action FileAction(slot)
                        key "save_delete" action FileDelete(slot)
                        vbox:
                            xsize 768
                            spacing 21
                            fixed:
                                xysize (768, 432)
                                add Solid("#0C2A2D80")
                                add Transform(FileScreenshot(slot), size=(768, 432))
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
    xysize (798, 528)
    background None
    hover_background Solid("#E0A84A55")
    padding (15, 15)

## ---------- preferences ----------
screen preferences():
    tag menu
    use game_menu(_("Preferences")):
        vbox:
            xalign 0.5
            spacing 60

            for label, value in [(_("Music"), Preference("music volume")),
                                 (_("Sound"), Preference("sound volume")),
                                 (_("Text speed"), Preference("text speed")),
                                 (_("Auto forward"), Preference("auto-forward time"))]:
                hbox:
                    text label style "eos_label"
                    bar value value style "eos_slider"

            hbox:
                text _("Text size") style "eos_label"
                bar value FieldValue(persistent, "eos_text_size", 42, offset=42, step=3, force_step=True) style "eos_slider"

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
    xsize 690
    xalign 0.0
    text_align 0.0

style eos_slider is default:
    xsize 900
    ysize 45
    yalign 0.5
    left_bar Frame("gui/slider/eos_bar_full.png", 4, 0)
    right_bar Frame("gui/slider/eos_bar_empty.png", 4, 0)
    thumb "gui/slider/eos_thumb.png"
    thumb_offset 15

## ---------- history ----------
screen history():
    tag menu
    predict False
    use game_menu(_("History"), scroll="viewport", yinitial=1.0, spacing=75):
        for h in _history_list:
            hbox:
                spacing 60
                text (renpy.filter_text_tags(h.who, allow=set()) if h.who else "") style "eos_hist_who" substitute False
                text renpy.filter_text_tags(h.what, allow=set()) style "eos_hist_what" substitute False
        if not _history_list:
            text _("Nothing has been said yet.") style "eos_text" xalign 0.5

style eos_hist_who is eos_who:
    size 54
    xsize 630
    xalign 0.0

style eos_hist_what is eos_text:
    xsize 1860

## ---------- confirm (quit, overwrite, delete) ----------
screen confirm(message, yes_action, no_action):
    modal True
    zorder 200
    add Solid("#0C2A2DB3")    ## 70% over the whole screen

    vbox:
        align (0.5, 0.5)
        spacing 95
        text _(message) style "eos_heading" size 90 xalign 0.5 xmaximum 2700 text_align 0.5
        hbox:
            xalign 0.5
            spacing 270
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
    ## the whole bar is an Information Box card, reusing the component's frame
    ## styles (eos_info_edge = gilt border, eos_info_fill = teal). DRY: the box
    ## and the bar share one card look; change gui.info_* once, both follow.
    frame:
        style "eos_info_edge"
        xfill True
        frame:
            style "eos_statbar_fill"
            xfill True
            hbox:
                xpos 222
                for label, var, icon in eos_stats:
                    fixed:
                        xysize (744, 144)
                        add "gui/icons/%s.png" % icon zoom 0.7 yalign 0.5
                        text label style "eos_stat_label" xpos 135 ypos 9
                        text str(getattr(store, var, "?")) style "eos_stat_value" xpos 135 ypos 54 substitute False

## reuse the info-box teal fill; only the bar's vertical padding differs
style eos_statbar_fill is eos_info_fill:
    padding (0, 18)

## stat bar uses the Information Box design tokens (one system everywhere):
## labels = section-label (Cinzel Medium caps, gilt), values = content (Crimson, ivory)
style eos_stat_label is default:
    font "fonts/Cinzel-Medium.ttf"
    size 36
    kerning 8
    color gui.info_border
    xalign 0.0
style eos_stat_value is default:
    font "fonts/CrimsonText-Regular.ttf"
    size 51
    color gui.info_ink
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
            spacing 46
            text title style "eos_heading" size 96 xalign 0.5
            text body style "eos_what"
            null height 54
            for caption, act in items:
                textbutton caption action act style "eosg_mid_button" text_style "eosg_word_big"

style eos_event_box is default:
    background Frame("gui/overlay/eos_box_dark.png", 0, 0)
    xalign 0.5
    yalign 0.5
    xsize 2550
    padding (75, 95, 75, 149)

## ---------- codex ----------
## entries = {"People": [("The Chancellor", "Keeper of the Seal", "Text")], ...}
screen eos_codex(entries):
    tag menu
    default tab = list(entries)[0]
    default pick = 0

    add eos_cover("gui/game_menu.png")
    add Solid("#0C2A2D73")
    text _("Codex") style "eos_heading" xalign 0.5 ypos 195

    frame:
        style "eos_codex_side"
        vbox:
            xfill True
            spacing 45
            for name in entries:
                textbutton name action [SetScreenVariable("tab", name), SetScreenVariable("pick", 0)] selected (tab == name) style "eosg_mid_button" text_style "eosg_word"
            null height 60
            for n, item in enumerate(entries[tab]):
                textbutton item[0] action SetScreenVariable("pick", n) selected (pick == n) style "eosg_mid_button" text_style "eosg_word_small"

    frame:
        style "eos_codex_page"
        if entries[tab]:
            vbox:
                spacing 36
                text entries[tab][pick][0] style "eos_heading" size 84
                text entries[tab][pick][1] style "eos_text" color "#E0A84A"
                null height 30
                text entries[tab][pick][2] style "eos_text" xsize 1860

    textbutton _("Return") action Return() style "eosg_mid_button" text_style "eosg_word" ypos 1980

style eos_codex_side is default:
    background Frame("gui/overlay/eos_box.png", 0, 0)
    pos (480, 480)
    xysize (690, 1350)
    padding (30, 60)

style eos_codex_page is default:
    background Frame("gui/overlay/eos_box_dark.png", 0, 0)
    pos (1248, 480)
    xysize (2112, 1350)
    padding (120, 90)
