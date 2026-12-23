## ============================================================================
## THE INFORMATION BOX  (GUI RULES v1)
## ----------------------------------------------------------------------------
## ONE component. The same framed card is used by the Index, the galaxy map and
## the city map: change it here and it changes everywhere. Do not make a second
## card style per screen.
##
## Spec canvas is 2560x1440; the game runs at 3840x2160, so every px below is the
## spec value x1.5. All numbers live in the tokens so they stay data-driven.
##
## Use it from a screen:
##
##   use info_box(
##       "PORT SUZERAIN",
##       kind="City · trade harbour",
##       rows=[("seal",   "Harbour master seeks audience"),
##             ("urgent", "Smugglers sighted: decide")],
##       action=("OPEN CITY", Return("open")),
##       at=(sel_x, sel_y), side="right")
##
## rows   : up to 4 (mark, line) or (mark, line, action). mark is one of
##          "flare" / "seal" / "urgent" / "dim" / None. Most urgent first.
## action : (label, action) -> the one solid-gilt main button. Optional.
## action2: (label, action) -> a second, OUTLINED gilt button (never filled).
## hint   : one Crimson-italic line under the button(s).
## Uncharted place -> title "UNCHARTED" and no rows (caller's job; never "???").
## ============================================================================

## ---- design tokens (edit numbers here; x1.5 of the 2560 spec) --------------
define gui.info_fill     = "#0C2A2DF5"   ## teal #0C2A2D at 96% (alpha 245)
define gui.info_border   = "#E0A84A"     ## gilt
define gui.info_ink      = "#FBEBCB"     ## ivory
define gui.info_teal     = "#0C2A2D"     ## button text on gilt
define gui.info_border_w = 3             ## 2px x1.5
define gui.info_pad      = 48            ## 32px x1.5
define gui.info_w        = 780           ## 520 compact
define gui.info_w_list   = 1050          ## 700 with content rows
define gui.info_gap      = 36            ## 24px gap from the selection
define gui.info_margin   = 90            ## 60px off every screen edge

## marks used in rows (shared with the map); 4k assets, drawn at 39x39 here
define EOS_INFO_MARKS = {
    "flare":  "gui/flare_4k.png",       ## an event is waiting (gilt)
    "seal":   "gui/seal_4k.png",        ## a dialogue/petition with a person (red)
    "urgent": "gui/urgent_4k.png",      ## urgent, with a countdown (sienna)
    "dim":    "gui/dim_4k.png",         ## seen or resolved (ivory 30%)
}

## opening: fade 0.15s and rise 18px (12px x1.5). closing is the caller's Hide.
transform eos_info_open:
    alpha 0.0 yoffset 18
    easein 0.15 alpha 1.0 yoffset 0

screen info_box(title, kind=None, rows=[], action=None, action2=None, hint=None, at=(0, 0), side="right"):
    ## width: compact, or wider when it carries a list
    $ _w = gui.info_w_list if rows else gui.info_w
    $ _ax, _ay = at
    ## open beside the selection; flip to the left near the right edge
    $ _x = (_ax + gui.info_gap) if side == "right" else (_ax - gui.info_gap - _w)
    ## never let it run off screen (keep the edge margin on both sides)
    $ _x = max(gui.info_margin, min(config.screen_width - gui.info_margin - _w, _x))
    $ _y = max(gui.info_margin, min(config.screen_height - gui.info_margin - 420, _ay - 120))

    frame:
        style "eos_info_edge"               ## gilt border (outer)
        xsize _w
        pos (_x, _y)
        at eos_info_open
        frame:
            style "eos_info_fill"           ## teal fill (inner)
            has vbox
            spacing 21
            text title.upper() style "eos_info_title"
            add "gui/info_rule.png" xalign 0.5 zoom (450.0 / 3840.0)
            if kind:
                text kind style "eos_info_kind"
            if rows:
                null height 12
                for _row in rows[:4]:
                    $ _mark = _row[0]
                    $ _line = _row[1]
                    $ _ract = _row[2] if len(_row) > 2 else None
                    if _ract is not None:
                        button:
                            style "eos_info_rowbtn"
                            action _ract
                            has hbox
                            spacing 21
                            if _mark in EOS_INFO_MARKS:
                                add EOS_INFO_MARKS[_mark] xysize (39, 39) yalign 0.5
                            else:
                                null width 39
                            text _line style "eos_info_row"
                    else:
                        hbox:
                            spacing 21
                            if _mark in EOS_INFO_MARKS:
                                add EOS_INFO_MARKS[_mark] xysize (39, 39) yalign 0.5
                            else:
                                null width 39
                            text _line style "eos_info_row"
            if action or action2 or hint:
                null height 12
            if action:
                textbutton action[0] style "eos_info_button" text_style "eos_info_button_text" action action[1]
            if action2:
                textbutton action2[0] style "eos_info_button2" text_style "eos_info_button2_text" action action2[1]
            if hint:
                text hint style "eos_info_hint"

## ---- styles (all off the tokens above) -------------------------------------
style eos_info_edge is default:
    background Solid(gui.info_border)
    padding (gui.info_border_w, gui.info_border_w)
style eos_info_fill is default:
    background Solid(gui.info_fill)
    padding (gui.info_pad, gui.info_pad)
    xfill True

style eos_info_title is default:
    font "fonts/Cinzel-Bold.ttf"
    size 45
    kerning 6
    color gui.info_border
style eos_info_kind is default:
    font "fonts/CrimsonText-Regular.ttf"
    size 50
    italic True
    color gui.info_ink
style eos_info_row is default:
    font "fonts/CrimsonText-Regular.ttf"
    size 48
    color gui.info_ink
style eos_info_hint is default:
    font "fonts/CrimsonText-Regular.ttf"
    size 48
    italic True
    color gui.info_ink

## content row as a button: hover = gilt 15%, selected handled by caller colour
style eos_info_rowbtn is default:
    background None
    hover_background Solid("#E0A84A26")   ## gilt at ~15%
    padding (12, 9)
    xfill True

## main action: solid gilt, teal caps text; hover brightens ~10%, pressed darkens
style eos_info_button is default:
    background Solid(gui.info_border)
    hover_background Solid("#E8B45A")
    insensitive_background Solid("#E0A84A59")   ## gilt 35%
    padding (36, 18)
    xalign 0.0
style eos_info_button_text is default:
    font "fonts/Cinzel-Bold.ttf"
    size 42
    kerning 9
    color gui.info_teal
    hover_underline True
    insensitive_color "#0C2A2D80"               ## teal 50%

## second action: OUTLINED gilt (never filled)
style eos_info_button2 is default:
    background Frame(Transform("gui/outline_4k.png", zoom=48.0 / 2048.0), 9, 9)
    padding (36, 18)
    xalign 0.0
style eos_info_button2_text is default:
    font "fonts/Cinzel-Bold.ttf"
    size 42
    kerning 9
    color gui.info_border
    hover_color "#E8B45A"
