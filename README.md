# Empire of Suzerain, developer guide

A Ren'Py political-strategy visual novel (project folder `we_shall_see`, game title "Empire of Suzerain"). You rule an interstellar empire from a desk: attend events, make choices, advance turns, and manage projects, with a clickable galaxy map and an in-world codex. This file is the map of the codebase for the next person or agent working on it.

## Running and checking

- Ren'Py SDK lives at `/Applications/renpy-8.5.3-sdk/`.
- Launch: `/Applications/renpy-8.5.3-sdk/renpy.sh "<abs path>/we_shall_see"`. The game opens a window and keeps running until closed (exit 0 is a normal quit, not an error).
- Lint before launching: `renpy.sh "<path>" lint`. Treat anything with "error"/"exception" as fatal. The two "non-ASCII characters in filename" notices are pre-existing and harmless (several character images use accented names).
- Resolution is **2560 x 1440** (`gui.init` in `gui.rpy`). All screen coordinates assume this.
- Fonts in `game/fonts/`: `Cinzel-Bold.ttf`, `Cinzel-Medium.ttf` (headings, UI), `CrimsonText-Regular.ttf` (body). Colors: ivory `#FBEBCB`, gilt `#E0A84A`, teal frame base `#0C2A2D`, dark ink on paper `#2A170C`.

## Directory map

```
game/
  script.rpy          start label + the main turn loop (label empire_overview)
  gui.rpy             Ren'Py GUI config (resolution, base colors/fonts)   init offset -2
  screens.rpy         stock Ren'Py screens (mostly overridden, see below) init offset -1
  options.rpy         config.name, version, build
  endings.rpy         ending label
  title_screen.rpy    the two-state main menu (click-to-start, then menu)
  eos_gui.rpy         THE GUI PACK: dialogue, choices, menus, stat bar...  init offset  2
  eos_entry.rpy       the codex reader popup (eos_entry screen)            init offset 10
  eos_desk.rpy        the ruler's desk screens + styles (no loop; see script.rpy)
  eos_gmap_data.rpy   data for the dormant eos_galaxy_hover map (unused, see Map)
  core/
    variables.rpy     all default game state (turn, stats, flags, map_zoom...)
    characters.rpy    Character() defs + the codex-aware narrator
    projects.rpy      active_projects + process_turn()
  systems/
    events.rpy        assign_turn_event(): which event label fires each turn
    map.rpy           the galaxy map screen (galaxy_map), ~850 lines
    codex.rpy         the CODEX dict (all entries) + codex_markup()
    codex_actions.rpy codex_link(), the hyperlink handlers, tooltip
  ui/
    empire_overview.rpy  old overview screen, now DORMANT (desk replaced it)
    navigation.rpy       old side nav (Empire/Overview/Codex), DORMANT
    topbar.rpy           old emoji stat bar, DORMANT (replaced by eos_statbar)
    location_panel.rpy   the on-map location popup ("Review Matters" etc.)
    codex_screen.rpy     older codex screen + `default codex_current`
    codex_tooltip.rpy    hover tooltip for codex links
  gui/                 UI art. gui/map/ world-map glow+hitmask, gui/desk/ papers,
                       gui/gmap/ dormant hover-map tiles, gui/icons/ stat icons
  images/              backgrounds, character art, world_map* (the live map art)
  fonts/               Cinzel + Crimson Text
tools/                 eos_remap.py + regions.csv (map region remap helper, not loaded)
```

## The single most important mechanism: init-offset screen override

Ren'Py lets the same screen name be defined more than once; the definition with the **highest `init offset` wins**. The project uses this heavily:

- `gui.rpy` = -2, `screens.rpy` = -1, `eos_gui.rpy` = **2**, `eos_entry.rpy` = **10**.
- So `eos_gui.rpy` **overrides** the stock `say`, `choice`, `quick_menu`, `game_menu`, `save`, `load`, `preferences`, `history`, and `confirm` screens. The stock versions in `screens.rpy` are still there but never shown. Do not delete them; just know they are inert.
- Because of this, code in `screens.rpy` that you think is live may be dead (e.g. the `quick_menu` there is overridden by the one in `eos_gui.rpy`).

Two gotchas that follow from this:

1. **Stale `.rpyc`.** When you rename or delete a `.rpy`, its compiled `.rpyc` can linger and keep an old definition alive (you will see "defined twice" or "default a second time" errors). Delete the matching `.rpyc` after removing a `.rpy`.
2. **Same-name override at runtime.** If you want to replace a complex screen, the reliable move is to **rename the old one** (so there is exactly one definition) rather than trusting the offset race. That is how the galaxy map's old variant was retired.

## The turn loop (start to finish)

`script.rpy`:

- `label start`: shows the title line, `call prologue_001`, an initial `call screen galaxy_map`, then `jump empire_overview`.
- `label empire_overview` is the **hub**. It is reached by `jump`, never `call`, and events return to it by `Jump("empire_overview")`. Each visit:
  1. Fills the desk's data lists from real state: `eos_matters` (the pending event as a petition, when `active_event`), `eos_works` (from `active_projects`), `eos_forecast` (from `project_income_bonus`).
  2. `renpy.call_screen("eos_desk")` and branches on the result:
     - `"end_turn"` runs the real advance: the "still matters" gate (`events_completed_this_turn < events_required_this_turn`), then `current_turn += 1`, `process_turn()`, reset counters, `active_event = True`, `assign_turn_event()`.
     - `"map"` -> `call screen galaxy_map`.
     - `"project"` -> back to the desk (no project-start flow exists yet).
     - a label name (a petition's target) -> `jump expression pick` to attend that event.

**How events work.** An event is a label (`events/*.rpy`). It plays dialogue/menus, then typically sets `current_event` to the next event, sets `active_event`, increments `events_completed_this_turn`, and ends by `call screen galaxy_map` then `return`. The player attends an event by jumping to `current_event`, either from the desk petition or from the map's capital (`location_panel` "Review Matters" -> `Jump(current_event)`). This is a **web of Jumps** between desk, map, and events, so trace flow by following `Jump(...)`/`jump expression`, not by call stacks. `assign_turn_event()` in `systems/events.rpy` maps turn number to the next event label.

Key state lives in `core/variables.rpy`: `current_turn` (1), `max_turns` (12), `current_event`, `active_event`, `events_required_this_turn`/`events_completed_this_turn`, the four stats `treasury`/`popularity`/`imperial_majesty`/`military`, and `map_zoom`.

## The desk (main interface)

`eos_desk.rpy` defines `screen eos_desk()` (the ruler's desk: hall background, nav buttons, three papers, End Turn), `eos_desk_changes` (stat-delta overlay, currently fed nothing), and `eos_desk_warn` (the "unanswered matters" confirm). The loop that used to live here (`eos_rule`) was removed; the loop is now in `script.rpy`'s `empire_overview`.

- Art: `gui/desk/` (hall, paper_petitions, paper_ledger, paper_works, seal, seal_urgent).
- `eosg_f(hov, group, key)` is a no-op helper defined at the top of this file (the pack expected it but did not ship it). Buttons keep their gold hover via the `eosg_button` style regardless.
- The desk "Codex" button is **hidden** because it wants a `store.codex` dict that this game does not have (the game uses `CODEX`). Wire it to the game codex if wanted.

## Stat bar, dialogue, menus (the GUI pack)

`eos_gui.rpy` is the look of the whole game. Notable screens/styles:

- `eos_statbar`: the painted top bar. Its `eos_stats` list maps label -> **real variable name** -> icon file. It currently reads `treasury`, `imperial_majesty`, `popularity`, `military`, `current_turn`. If you add a stat, add a row here and a 96px icon in `gui/icons/`. A `?` on screen means the variable name is wrong.
- `say`/`choice`: dialogue and menus. The `say` screen anchors the text block bottom-center above the quick menu and wraps at `xmaximum 1700`; the narrator is italic (`core/characters.rpy` defines `n = CodexNarrator(None, what_italic=True)`).
  - **Dialogue text size** is player-adjustable: a "Text size" slider in Preferences drives `persistent.eos_text_size` (default `38`, range 28-56), and the `say` screen renders `what` at `size (persistent.eos_text_size or 38)`. To change the default or range, edit `default persistent.eos_text_size` and the `FieldValue(...)` in the preferences screen (both in `eos_gui.rpy`). The speaker-name size is `size` in `style eos_who`. The teal band behind the text is `gui/overlay/eos_dialogue.png` (2560x576, a transparent-to-teal `#0C2A2D` gradient); repaint that file to recolor or resize the band.
- `game_menu` frame, `save`/`load` (3x2 slots), `preferences`, `history`, `confirm`: all styled here. The in-game menu background is `gui/game_menu.png`.
- `eos_codex` and `eos_event`: extra screens the pack provides; `eos_event` is unused.

## Galaxy map

`systems/map.rpy`, `screen galaxy_map(from_event=False)`. It is a **fixed, non-zoom, non-pan** view (zoom and drag were removed per request):

- `map_zoom` is pinned to `0.711111` (= 2560/3600) in `core/variables.rpy`. The map canvas is **3600 x 3600** (`MAP_IMAGE_WIDTH/HEIGHT`); the base image is `images/world_map.png`.
- The art is the new galaxy painting, placed at the **top** of the 3600x3600 square so the fit-to-width view (`xinitial 0, yinitial 0`, `draggable False`) frames it edge to edge with no black bars.
- Nine regions are clickable: Suzerain, Eternal Star, Caetzar (holy), Veiden, Fespia, Kammaria, Zereck, SRTA, Grand Derubian. Each has a full-frame `images/world_map_<Region>_Glow.png` (gold hover outline) and `images/world_map_<region>_hitmask.png` (click mask). Hover shows the glow; click calls `Function(codex_link, "<key>")` to open that region's codex entry.
- Five location markers (the capital `isa_bellmare` as a star, plus `mestwabele`/`paolanii`/`rizzi`/`troma` as dots) sit on the Suzerain galaxy; their positions are `(VAL / MAP_INITIAL_ZOOM) * map_zoom`, where `VAL = 5.5 * (3600-space coordinate)`.

**Regenerating the map art.** The glow/hitmask overlays are derived, not hand-painted. The source tiles are in `/Users/julie/Downloads/eos_galaxy_hover/game/gui/gmap/` (per-region `_hit.png`/`_hover.png` + positions in `game/eos_gmap_data.rpy`). The scratch script that composited them onto the 3600x3600 canvas at the right positions is the reference for redoing this if the painting changes. There is also a fully separate, **dormant** 45-region hover map (`eos_gmap_data.rpy` + `gui/gmap/` + `gui/map/`) that is installed but not wired; the live map is the `world_map.png` one.

## Codex

- All entries are in the `CODEX` dict in `systems/codex.rpy` (each has `name`, `title`, `text`; some add `hover_title`/`hover_description`). `codex_markup()` turns `{a=codex:...}` link tags into live links.
- Links fire `codex_link(key)` in `systems/codex_actions.rpy`, which sets `codex_current` and shows **`eos_entry`** (the new reader in `eos_entry.rpy`). It used to show `codex_popup` (`ui/codex_screen.rpy`), now dormant. The map's region-glow checks were updated to look for `eos_entry` instead of `codex_popup`.
- Dialogue speaker names and in-text terms are codex links (`core/characters.rpy`), handled by `config.hyperlink_handlers["codex"]`/`["codex_name"]` plus a focus handler that shows `codex_tooltip`.

## Dormant / unfinished (do not assume these are live)

- `ui/empire_overview.rpy`, `ui/navigation.rpy`, `ui/topbar.rpy`: the old overview, nav, and emoji stat bar. Replaced by the desk and `eos_statbar`.
- `ui/codex_screen.rpy` (`codex_popup`, `codex_screen`): old codex UI, kept because `codex_current` is defaulted there and `location_panel` still opens `codex_screen`.
- The 45-region `eos_gmap` hover map (data + `gui/gmap/` tiles): installed but no `eos_gmap` screen is wired; the desk/map use `galaxy_map`.
- "Start a project" on the desk and the desk "Codex" button: no backing flow yet.

## Conventions and tips

- Prefer changing **images over code** when the ask is cosmetic (the map swap kept all logic, only files changed). When you must change a screen, rename the old one rather than relying on override.
- Keep the author's writing free of em dashes.
- After edits, run `lint`, then launch, and verify the first run reaches the desk: title -> prologue -> map -> desk.
