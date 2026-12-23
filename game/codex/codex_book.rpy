## ============================================================================
## Codex book (open-book spread)
## ============================================================================
## GUI component plus state class for the Atlas-page codex book. Coordinates are
## in the current game space (3840 x 2160); the mock is 1920 space, so numbers
## are doubled here.
##
## DATA: this reads the REAL CODEX dict (codex/codex_data.rpy). CODEX itself is
## left untouched: it only has name / title / text, so tab, crest letter and page
## number are DERIVED here at runtime. Because CODEX has no tab field yet, entries
## are split REALMS vs PEOPLE by a keyword heuristic (see _eos_cb_tab_of); once a
## real `tab` field is added to CODEX this heuristic is deleted. EVENTS / LORE are
## empty because there are no such entries yet.
##
## No discovery system yet, so every entry shows as found (no grey ? rows). The
## found / unread gate and the real atlas HUD button are a later phase.
##
## ART: crest badges, panel, art frame, tabs, ribbon and scrollbars use simple
## placeholders built from existing GUI art; the ornate artist files drop in later.

## ---- read the real CODEX ---------------------------------------------------
init python:

    ## words that mark an entry as a place/realm rather than a person. Heuristic
    ## only, until CODEX carries an explicit "tab" field.
    _EOS_CB_REALM_WORDS = ("planet", "city", "empire", "republic", "domain",
                           "commonwealth", "kingdom", "star", "world", "s.r.t.a",
                           "assembly", "confederation", "state", "dominion")

    def _eos_cb_tab_of(entry):
        t = (entry.get("title", "") + " " + entry.get("name", "")).lower()
        for w in _EOS_CB_REALM_WORDS:
            if w in t:
                return "realms"
        return "people"

    ## Augmentation layer (the guide's "data contract"), keyed by CODEX id.
    ## CODEX itself is NEVER modified. This holds ONLY the explicit tab per entry,
    ## which fixes the keyword heuristic (it mis-files people whose titles name an
    ## Empire/Kingdom). The facts / see_also / crest_color / art fields are left
    ## for the game's writers to fill in per entry, e.g.
    ##     "kammaria": {"tab": "realms",
    ##                  "facts": [("RULER", "..."), ("CAPITAL", "..."),
    ##                            ("RELATION", "..."), ("FIRST MET", "...")],
    ##                  "see_also": ["evoui_landstrouss", "zereck"]},
    ## The right page renders the facts column and the "see also" chips only when
    ## those fields are present, so entries stay clean until written.
    EOS_CB_META = {
        ## ---- REALMS ----
        "isa_bellmare":   {"tab": "realms"},
        "mestwabele":     {"tab": "realms"},
        "paolanii":       {"tab": "realms"},
        "rizzi":          {"tab": "realms"},
        "troma":          {"tab": "realms"},
        "zereck":         {"tab": "realms"},
        "grand_derubian": {"tab": "realms"},
        "srta":           {"tab": "realms"},
        "kammaria":       {"tab": "realms"},
        "fespia":         {"tab": "realms"},
        "veiden":         {"tab": "realms"},
        "caetzar":        {"tab": "realms"},
        "eternal_star":   {"tab": "realms"},
        ## ---- PEOPLE ----
        "evoui_landstrouss":    {"tab": "people"},
        "bourbon_landstrouss":  {"tab": "people"},
        "javiedo_tholedo":      {"tab": "people"},
        "zladisyormund_kesfer": {"tab": "people"},
        "solene_lapis":         {"tab": "people"},
        "isine_tholedo":        {"tab": "people"},
        "robertz_tholedo":      {"tab": "people"},
        "charristo_tholedo":    {"tab": "people"},
        "mate_tholedo":         {"tab": "people"},
        "calitz_tholedo":       {"tab": "people"},
        "joziff_ivanothy":      {"tab": "people"},
        "zichy_hoovitz":        {"tab": "people"},
        "sicill_tholedo":       {"tab": "people"},
        "sicill":               {"tab": "people"},
        "quixote":              {"tab": "people"},
        "furique":              {"tab": "people"},
        "torrez":               {"tab": "people"},
        "aurgenbia":            {"tab": "people"},
        "gaucho":               {"tab": "people"},
    }

    def eos_cb_entries(tab):
        ## entries for a tab, in CODEX order, with runtime page numbers. The tab
        ## comes from EOS_CB_META (explicit), falling back to the keyword heuristic.
        out = []
        page = 1
        for eid, e in CODEX.items():
            meta = EOS_CB_META.get(eid, {})
            etab = meta.get("tab") or _eos_cb_tab_of(e)
            if etab == tab:
                nm = (e.get("name", eid) or eid).strip()
                out.append({
                    "id": eid,
                    "name": nm,
                    "sub": (e.get("title", "") or "").strip(),
                    "body": (e.get("text", "") or "").strip(),
                    "letter": (nm[:1] or "?").upper(),
                    "color": meta.get("crest_color", "#E0A84A"),
                    "page": page,
                    "facts": meta.get("facts", []),
                    "see_also": meta.get("see_also", []),
                })
                page += 1
        return out

## tab plates: display label, tab id
define EOS_CB_TABS = [("REALMS", "realms"), ("PEOPLE", "people"), ("EVENTS", "events"), ("LORE", "lore")]


## ---- state class -----------------------------------------------------------
init python:

    class CodexBook(object):
        """Open book codex state: the active tab and the selected entry per tab,
        reading the real CODEX through eos_cb_entries()."""

        TABS = ["realms", "people", "events", "lore"]

        def __init__(self):
            self.tab = "realms"
            self.selected = {}            ## tab id -> selected entry id

        def rows(self):
            return eos_cb_entries(self.tab)

        def total(self):
            return len(self.rows())

        def sel_id(self):
            s = self.selected.get(self.tab)
            if s is None:
                rows = self.rows()
                if rows:
                    s = rows[0]["id"]
                    self.selected[self.tab] = s
            return s

        def current(self):
            sid = self.sel_id()
            for e in self.rows():
                if e["id"] == sid:
                    return e
            return None

        def choose(self, tab=None, eid=None):
            if tab is not None:
                self.tab = tab
            if eid is not None:
                self.selected[self.tab] = eid

## one instance, saved and loaded like any default
default codex_book_state = CodexBook()

## The codex HUD button and the dev Shift+C key live INSIDE screen galaxy_map
## (map/map_screen.rpy), so they render in the map's own HUD at the info-box
## level and are naturally limited to the Atlas. The eos_cb_hud styles below are
## shared by that button.


## ---- a single contents row -------------------------------------------------
screen eos_cb_row(e, sel):
    ## selected row = one solid gold background + teal text; nothing else.
    $ _on = (sel == e["id"])
    button:
        style "eos_cb_row"
        action Function(codex_book_state.choose, eid=e["id"])
        selected _on
        fixed:
            xysize (1380, 150)
            ## crest badge (placeholder; ring art comes with the artist files)
            frame:
                style "eos_cb_crest"
                background Solid(e["color"])
                text e["letter"] style "eos_cb_crestletter" color "#0C2A2D"
            ## dotted leader (drawn first, name/page sit over it)
            text ("·  " * 60) style "eos_cb_leader" xpos 160 xmaximum 1210 yalign 0.5 color ("#0C2A2D55" if _on else "#FBEBCB33")
            text e["name"] style "eos_cb_rowname" xpos 150 yalign 0.5 color ("#0C2A2D" if _on else "#FBEBCB")
            text ("p " + str(e["page"])) style "eos_cb_pageno" xpos 1380 xanchor 1.0 yalign 0.5 color ("#0C2A2D" if _on else "#E0A84A")


## ---- reusable gilt outline -------------------------------------------------
## A thin gold rectangle border (4 strips), with optional corner diamonds.
## Drawn procedurally so no border art is needed; it swaps for the ornate plate
## art later. Draw it at the (0, 0) of whatever fixed/button contains it.
screen eos_cb_outline(w, h, t=2, c="#E0A84A", diamonds=False, d=28):
    add Solid(c, xysize=(w, t))                        ## top
    add Solid(c, xysize=(w, t)) ypos (h - t)           ## bottom
    add Solid(c, xysize=(t, h))                        ## left
    add Solid(c, xysize=(t, h)) xpos (w - t)           ## right
    if diamonds:
        add Transform(Solid(c, xysize=(d, d)), rotate=45) pos (0, 0) anchor (0.5, 0.5)
        add Transform(Solid(c, xysize=(d, d)), rotate=45) pos (w, 0) anchor (0.5, 0.5)
        add Transform(Solid(c, xysize=(d, d)), rotate=45) pos (0, h) anchor (0.5, 0.5)
        add Transform(Solid(c, xysize=(d, d)), rotate=45) pos (w, h) anchor (0.5, 0.5)


## ---- the book --------------------------------------------------------------
screen codex_book():
    modal True
    zorder 250        ## above the galaxy map (zorder 200), so it opens on top

    ## base layer: the starfield sky, then a light dim so the book reads
    add eos_cover("gui/codex/sky_stars.png")
    add Solid("#0C2A2D40")

    ## close on ESC, and on a click outside the panel
    key "game_menu" action Hide("codex_book")
    button:
        style "eos_cb_dismiss"
        action Hide("codex_book")
        alternate Hide("codex_book")

    frame:
        style "eos_cb_panel"

        fixed:
            ## absorb clicks on the book itself so they do not dismiss it
            button:
                style "eos_cb_catch"
                action NullAction()
                alternate Hide("codex_book")

            ## outer gilt frame, inset from the panel edge
            fixed:
                pos (36, 32)
                use eos_cb_outline(3088, 1716, t=3, c="#E0A84A99")

            ## sienna ribbon, top right (placeholder)
            add Solid("#9C5A2B") pos (2980, 8) xysize (70, 150)
            add Solid("#7E4722") pos (2980, 158) xysize (70, 22)

            ## gilt spine down the centre
            add Solid("#E0A84A4D") pos (1578, 40) xysize (3, 1700)

            ## folio numbers
            text "I" style "eos_cb_folio" pos (96, 1690)
            $ _cur = codex_book_state.current()
            if _cur:
                text str(_cur["page"]) style "eos_cb_folio" pos (3060, 1690) xanchor 1.0

            ## ---- LEFT PAGE: contents of the current tab ----
            text "[codex_book_state.tab!cu]" style "eos_cb_pagehead" pos (96, 54)
            text "[codex_book_state.total()] of [codex_book_state.total()] known" style "eos_cb_counter" pos (1506, 78) xanchor 1.0
            add Solid("#E0A84A66") pos (96, 150) xysize (1410, 2)

            $ _rows = codex_book_state.rows()
            viewport:
                id "cb_left"
                pos (96, 186)
                xysize (1410, 1470)
                mousewheel True
                draggable True
                vbox:
                    spacing 0
                    for _e in _rows:
                        use eos_cb_row(_e, codex_book_state.sel_id())
                    if not _rows:
                        text "Nothing charted yet." style "eos_cb_empty"
            vbar value YScrollValue("cb_left") pos (1512, 186) ysize 1470 style "eos_cb_vbar"

            ## ---- RIGHT PAGE: the selected entry ----
            if _cur:
                text _cur["name"] style "eos_cb_title" pos (1700, 54)
                add Solid("#E0A84A66") pos (1700, 140) xysize (1360, 2)
                if _cur["sub"]:
                    text _cur["sub"] style "eos_cb_sub" pos (1700, 162)

                ## art slot: dark field + gilt frame with corner diamonds
                fixed:
                    pos (1700, 240)
                    xysize (500, 540)
                    add Solid("#0A1C24")
                    use eos_cb_outline(500, 540, t=2, c="#E0A84A", diamonds=True, d=30)
                    text "ART" style "eos_cb_artlabel" xalign 0.5 yalign 0.5

                ## four facts, column to the right of the art
                if _cur["facts"]:
                    vbox:
                        pos (2270, 250)
                        spacing 24
                        for _fl, _fv in _cur["facts"][:4]:
                            vbox:
                                spacing 2
                                text _fl style "eos_cb_fact_label"
                                text _fv style "eos_cb_fact_value" xmaximum 790

                ## body text (real CODEX text, with its codex links), scrolls
                viewport:
                    id "cb_right"
                    pos (1700, 840)
                    xysize (1360, 640)
                    mousewheel True
                    draggable True
                    text codex_markup(_cur["body"]) style "eos_cb_body"
                vbar value YScrollValue("cb_right") pos (3080, 840) ysize 640 style "eos_cb_vbar"

                ## "see also" chips -> jump to that entry (switches tab if needed)
                if _cur["see_also"]:
                    hbox:
                        pos (1700, 1520)
                        spacing 16
                        text "SEE ALSO" style "eos_cb_fact_label" yalign 0.5
                        for _sid in _cur["see_also"]:
                            if _sid in CODEX:
                                $ _stab = EOS_CB_META.get(_sid, {}).get("tab", "people")
                                button:
                                    action Function(codex_book_state.choose, tab=_stab, eid=_sid)
                                    frame:
                                        background Solid("#C8A05C")
                                        padding (3, 3)
                                        frame:
                                            background Solid("#0A1C24")
                                            padding (22, 9)
                                            text CODEX[_sid]["name"] style "eos_cb_chip_text"
            else:
                text "Select an entry." style "eos_cb_empty" pos (1700, 80)

    ## edge tabs (rotated labels; pre rotated plates come with the art)
    vbox:
        pos (3470, 520)
        spacing 18
        for _label, _tid in EOS_CB_TABS:
            $ _on = (codex_book_state.tab == _tid)
            button:
                style "eos_cb_tab"
                action SetField(codex_book_state, "tab", _tid)
                selected _on
                fixed:
                    xysize (108, 220)
                    use eos_cb_outline(108, 220, t=2, c=("#E0A84A" if _on else "#E0A84A66"))
                    add Transform(Text(_label, font="fonts/Cinzel-Medium.ttf", size=28, kerning=4,
                                       color=("#E0A84A" if _on else "#FBEBCB")),
                                  rotate=-90) xalign 0.5 yalign 0.5


## ---- styles ----------------------------------------------------------------
style eos_cb_dismiss is default:
    background None
    xfill True
    yfill True

style eos_cb_catch is default:
    background None
    xfill True
    yfill True

style eos_cb_panel is default:
    background Solid("#0A1C24")              ## plain flat navy fill, no gradient
    xsize 3160
    ysize 1780
    xalign 0.5
    yalign 0.5
    padding (0, 0)

style eos_cb_pagehead is default:
    font "fonts/Cinzel-Bold.ttf"
    size 56
    kerning 8
    color "#E0A84A"

style eos_cb_counter is default:
    font "fonts/CrimsonText-Regular.ttf"
    size 32
    italic True
    color "#FBEBCB80"

style eos_cb_crest is default:
    xysize (108, 108)
    xpos 0
    yalign 0.5
    padding (0, 0)

style eos_cb_crestletter is default:
    font "fonts/Cinzel-Bold.ttf"
    size 46
    xalign 0.5
    yalign 0.5

style eos_cb_row is default:
    background None
    hover_background Solid("#E0A84A14")
    selected_background Solid("#E0A84A")   ## solid gold when selected
    padding (6, 0)

style eos_cb_rowname is default:
    font "fonts/CrimsonText-Regular.ttf"
    size 50
    color "#FBEBCB"

style eos_cb_pageno is default:
    font "fonts/CrimsonText-Regular.ttf"
    size 38
    italic True
    color "#E0A84A"

style eos_cb_leader is default:
    font "fonts/CrimsonText-Regular.ttf"
    size 34
    color "#FBEBCB33"

style eos_cb_title is default:
    font "fonts/Cinzel-Bold.ttf"
    size 62
    kerning 8
    color "#E0A84A"
    xmaximum 1360

style eos_cb_sub is default:
    font "fonts/CrimsonText-Regular.ttf"
    size 40
    italic True
    color "#FBEBCBB3"

style eos_cb_art is default:
    background Frame("gui/overlay/eos_box.png", 0, 0)
    xysize (500, 540)
    padding (0, 0)

style eos_cb_artlabel is default:
    font "fonts/Cinzel-Medium.ttf"
    size 40
    kerning 6
    color "#FBEBCB4D"
    xalign 0.5
    yalign 0.5

style eos_cb_fact_label is default:
    font "fonts/Cinzel-Medium.ttf"
    size 28
    kerning 4
    color "#E0A84A"
style eos_cb_fact_value is default:
    font "fonts/CrimsonText-Regular.ttf"
    size 40
    color "#FBEBCB"
style eos_cb_chip_text is default:
    font "fonts/CrimsonText-Regular.ttf"
    size 34
    color "#E0A84A"
    hover_color "#FBEBCB"

style eos_cb_body is default:
    font "fonts/CrimsonText-Regular.ttf"
    size 48
    color "#FBEBCB"
    line_spacing 10

style eos_cb_folio is default:
    font "fonts/CrimsonText-Regular.ttf"
    size 36
    italic True
    color "#FBEBCB40"

style eos_cb_empty is default:
    font "fonts/CrimsonText-Regular.ttf"
    size 50
    color "#FBEBCB80"

style eos_cb_tab is default:
    background Solid("#0A1C24CC")
    hover_background Solid("#15333B")       ## plain fill, no glow gradient
    selected_background Solid("#1C3C44")    ## plain solid colour when selected
    xysize (108, 220)

style eos_cb_vbar is vscrollbar:
    unscrollable "hide"
    xsize 16

## the "C" HUD button: a solid gilt "C" with a dark outline, no background box.
style eos_cb_hud is default:
    background None
    padding (20, 10)

style eos_cb_hud_text is default:
    font "fonts/Cinzel-Bold.ttf"
    size 88
    color "#FBEBCB"
    hover_color "#E0A84A"
    outlines [(5, "#0C2A2D", 0, 0)]
    xalign 0.5
    yalign 0.5
