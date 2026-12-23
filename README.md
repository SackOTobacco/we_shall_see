# Empire of Suzerain, developer guide

A Ren'Py political-strategy visual novel (project folder `we_shall_see`, game title "Empire of Suzerain"). You rule an interstellar empire from a desk: attend events, make choices, advance turns, and manage projects, with a clickable galaxy map and an in-world codex. This file is the map of the codebase for the next person or agent working on it.

## Running and checking

- Ren'Py SDK lives at `/Applications/renpy-8.5.3-sdk/`.
- Launch: `/Applications/renpy-8.5.3-sdk/renpy.sh "<abs path>/we_shall_see"`. The game opens a window and keeps running until closed (exit 0 is a normal quit, not an error).
- Lint before launching: `renpy.sh "<path>" lint`. Treat anything with "error"/"exception" as fatal. Known-harmless lint output: the several "non-ASCII characters in filename" notices (character/background art with accented names), and two "define already defined" notices for `gui.dialogue_width` / `gui.dialogue_text_xalign` (set in `shell/gui.rpy`, overridden by `shell/gui_pack.rpy`; the gui_pack values win).
- Resolution is **3840 x 2160** (`gui.init(3840, 2160)` in `shell/gui.rpy`). All screen coordinates assume this. The visual spec was drawn on a **2560 x 1440** canvas, so many hardcoded sizes are the spec value x1.5 (the `gui.info_*` design tokens in `ui/info_box.rpy` document this explicitly).
- Fonts in `game/fonts/`: `Cinzel-Bold.ttf`, `Cinzel-Medium.ttf` (headings, UI), `CrimsonText-Regular.ttf` (body). Colors: ivory `#FBEBCB`, gilt `#E0A84A`, teal frame base `#0C2A2D`, dark ink on paper `#2A170C`.

## Directory map

Files are grouped by feature. Ren'Py loads every `.rpy` under `game/` recursively, so the folders are organizational only and never affect load or override order (that is set by `init offset` inside each file). `eos_`-prefixed screen and style NAMES are kept (shared global namespace), but the `eos_` prefix was dropped from file names once they moved into feature folders.

```
game/
  script.rpy          start label + the main turn loop (label empire_overview)
  options.rpy         config.name, version, build
  endings.rpy         ending label
  core/
    variables.rpy     all default game state (turn, stats, flags, map_zoom...)
    characters.rpy    Character() defs + the codex-aware narrator
    projects.rpy      active_projects + process_turn()
  shell/              interface + the init-offset override cluster
    gui.rpy           Ren'Py GUI config (resolution, base colors/fonts)   init offset -2
    screens.rpy       stock Ren'Py screens (mostly overridden, see below) init offset -1
    gui_pack.rpy      THE GUI PACK: dialogue, choices, menus, stat bar...  init offset  2
    title.rpy         the two-state main menu (click-to-start, then menu)
  desk/
    desk.rpy             the ruler's desk screens + styles (no loop; see script.rpy)
    location_panel.rpy   the on-map location popup ("Review Matters" etc.)
    location_popups.rpy  themed location info panel + action menu (eos_loc_panel / eos_loc_menu)
  map/
    map_screen.rpy    THE LIVE galaxy map (screen galaxy_map): zoom/pan + semantic-zoom crossfade (see Galaxy map)
    spin_engine.rpy   spinning-galaxy engine: DynamicDisplayable turntable loop (see Spinning galaxies)
    spin_layout.rpy   EOS_SPIN_WIDTH + the 45-galaxy map position/size dict
    regions_data.rpy  data for the galaxy map (eos_charted + eos_gmap_regions / eos_gmap_info; see Galaxy map)
  codex/
    codex_data.rpy    the CODEX dict (all entries) + codex_markup()
    codex_actions.rpy codex_link(), the hyperlink handlers, tooltip
    codex_reader.rpy  the codex reader popup (eos_entry screen)            init offset 10
    codex_tooltip.rpy hover tooltip for codex links
  events/
    turns.rpy         assign_turn_event(): which event label fires each turn
    prologue_001.rpy, reception_001.rpy, reception_002.rpy, econ_001.rpy, grand_council_001.rpy, investment_opportunity.rpy
    _source/          plain-text writing drafts (*_source.txt), not loaded by Ren'Py
  systems/            DORMANT, pending retirement (Phase 4)
    map.rpy           old world-map map, now screen galaxy_map_worldmap; also holds dead MAP_* consts + map_*_hovered
  ui/                 MOSTLY DORMANT (Phase 4) -- EXCEPT info_box.rpy, which is LIVE
    info_box.rpy         LIVE: the reusable Information Box card (screen info_box) + the
                         gui.info_* design tokens that the atlas chrome and others read
    empire_overview.rpy  [dormant] old overview screen (desk replaced it)
    navigation.rpy       [dormant] old side nav (Empire/Overview/Codex)
    topbar.rpy           [dormant] old emoji stat bar (replaced by eos_statbar)
    codex_screen.rpy     [dormant] dead codex_popup screen + still-live `default codex_current`
  gui/                 UI art. gui/gmap/ live map tiles + gui/gmap/spin/ turntable frames,
                       gui/atlas/ map markers/planets/fog, gui/desk/ papers, gui/icons/ stat icons,
                       gui/overlay/ dialogue band, gui/map/ dormant worldmap glow+hitmask.
                       gui/bar, gui/button, gui/slider, gui/scrollbar = stock Ren'Py GUI art;
                       gui/phone/ = the stock Ren'Py mobile-variant set (unused on desktop).
  images/              backgrounds, character art, world_map* (dormant worldmap art)
  fonts/               Cinzel + Crimson Text
tools/                 eos_remap.py + regions.csv (map region remap helper, not loaded)
```

## The single most important mechanism: init-offset screen override

Ren'Py lets the same screen name be defined more than once; the definition with the **highest `init offset` wins**. The project uses this heavily:

- `shell/gui.rpy` = -2, `shell/screens.rpy` = -1, `shell/gui_pack.rpy` = **2**, `codex/codex_reader.rpy` = **10**.
- So `shell/gui_pack.rpy` **overrides** the stock `say`, `choice`, `quick_menu`, `game_menu`, `save`, `load`, `preferences`, `history`, and `confirm` screens. The stock versions in `shell/screens.rpy` are still there but never shown. Do not delete them; just know they are inert.
- Because of this, code in `shell/screens.rpy` that you think is live may be dead (e.g. the `quick_menu` there is overridden by the one in `shell/gui_pack.rpy`).

**Override table (authoritative).** The key column is the last one: the trap is editing the losing copy and seeing no effect. Regenerate from `grep -rn "^screen \|init offset" game --include="*.rpy"` if in doubt.

| Screen      | Live copy (wins)   | Offset | Shadowed, DO NOT edit                           |
|-------------|--------------------|--------|-------------------------------------------------|
| say         | shell/gui_pack.rpy | 2      | shell/screens.rpy (-1)                          |
| choice      | shell/gui_pack.rpy | 2      | shell/screens.rpy                               |
| quick_menu  | shell/gui_pack.rpy | 2      | shell/screens.rpy                               |
| game_menu   | shell/gui_pack.rpy | 2      | shell/screens.rpy                               |
| save        | shell/gui_pack.rpy | 2      | shell/screens.rpy                               |
| load        | shell/gui_pack.rpy | 2      | shell/screens.rpy                               |
| preferences | shell/gui_pack.rpy | 2      | shell/screens.rpy                               |
| history     | shell/gui_pack.rpy | 2      | shell/screens.rpy                               |
| confirm     | shell/gui_pack.rpy | 2      | shell/screens.rpy                               |
| navigation  | ui/navigation.rpy  | 0      | shell/screens.rpy (-1); UNUSED (nothing shows it) |
| galaxy_map  | map/map_screen.rpy | 0      | none (old one renamed `galaxy_map_worldmap`)    |

Two gotchas that follow from this:

1. **Stale `.rpyc`.** When you rename or delete a `.rpy`, its compiled `.rpyc` can linger and keep an old definition alive (you will see "defined twice" or "default a second time" errors). Delete the matching `.rpyc` after removing a `.rpy`. After any bulk move, `find game -name '*.rpyc' -delete` then relint.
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

Note: `empire_overview` is both this live LABEL (in `script.rpy`) and a dead SCREEN (in `ui/empire_overview.rpy`). Different namespaces; the `jump empire_overview` calls hit the label.

**How events work.** An event is a label (`events/*.rpy`). It plays dialogue/menus, then typically sets `current_event` to the next event, sets `active_event`, increments `events_completed_this_turn`, and ends by `call screen galaxy_map` then `return`. The player attends an event by jumping to `current_event`, either from the desk petition or from the map's capital (`location_panel` "Review Matters" -> `Jump(current_event)`). This is a **web of Jumps** between desk, map, and events, so trace flow by following `Jump(...)`/`jump expression`, not by call stacks. `assign_turn_event()` in `events/turns.rpy` maps turn number to the next event label.

Key state lives in `core/variables.rpy`: `current_turn` (1), `max_turns` (12), `current_event`, `active_event`, `events_required_this_turn`/`events_completed_this_turn`, the four stats `treasury`/`popularity`/`imperial_majesty`/`military`, and `map_zoom`.

## The desk (main interface)

`desk/desk.rpy` defines `screen eos_desk()` (the ruler's desk: hall background, nav buttons, three papers, End Turn), `eos_desk_changes` (stat-delta overlay, currently fed nothing), and `eos_desk_warn` (the "unanswered matters" confirm). The loop that used to live here (`eos_rule`) was removed; the loop is now in `script.rpy`'s `empire_overview`.

- Art: `gui/desk/` (hall, paper_petitions, paper_ledger, paper_works, seal, seal_urgent).
- `eosg_f(hov, group, key)` is a no-op helper defined at the top of this file (the pack expected it but did not ship it). Buttons keep their gold hover via the `eosg_button` style regardless.
- The desk "Codex" button is **hidden** because it wants a `store.codex` dict that this game does not have (the game uses `CODEX`). Wire it to the game codex if wanted.
- `desk/location_popups.rpy` provides the themed `eos_loc_panel` / `eos_loc_menu` location screens (info panel + action menu) for use on the map.

## Stat bar, dialogue, menus (the GUI pack)

`shell/gui_pack.rpy` is the look of the whole game. Notable screens/styles:

- `eos_statbar`: the painted top bar. Its `eos_stats` list maps label -> **real variable name** -> icon file. It currently reads `treasury`, `imperial_majesty`, `popularity`, `military`, `current_turn`. If you add a stat, add a row here and a 96px icon in `gui/icons/`. A `?` on screen means the variable name is wrong.
- `say`/`choice`: dialogue and menus. The `say` screen anchors the text block bottom-center above the quick menu and wraps at `xmaximum 1700`; the narrator is italic (`core/characters.rpy` defines `n = CodexNarrator(None, what_italic=True)`).
  - **Dialogue text size** is player-adjustable: a "Text size" slider in Preferences drives `persistent.eos_text_size` (default `38`, range 28-56), and the `say` screen renders `what` at `size (persistent.eos_text_size or 38)`. To change the default or range, edit `default persistent.eos_text_size` and the `FieldValue(...)` in the preferences screen (both in `shell/gui_pack.rpy`). The speaker-name size is `size` in `style eos_who`. The teal band behind the text is `gui/overlay/eos_dialogue.png` (2560x440, a transparent-to-teal `#0C2A2D` gradient); repaint that file to recolor or resize the band.
- `game_menu` frame, `save`/`load` (3x2 slots), `preferences`, `history`, `confirm`: all styled here. The in-game menu background is `gui/game_menu.png`.
- `eos_codex` and `eos_event`: extra screens the pack provides; `eos_event` is unused.

## Galaxy map

The **live** map is `map/map_screen.rpy`, `screen galaxy_map(from_event=False)`. It is a **zoom/pan map with a semantic-zoom crossfade**: zoomed out you see the painted chart; zoom in and the paint dissolves (through a dip to black) into a layer of 3D galaxies with live spinning turntables. There is no hover-dim behaviour or `eos_focus_preview` any more; both were removed in this rewrite. All the tuning constants and math live at the top of the file and in one `EosMapState` class (the screen itself is a thin shell).

- **Constants** (edit these to tune): `EOS_MAP_W`/`EOS_MAP_H` = 3840x2160 (the base image = the screen at zoom 1.0), `EOS_MAP_MINZ` 0.8 / `EOS_MAP_MAXZ` 6.1 (zoom clamp), `EOS_MAP_WHEEL` 1.12 (zoom per wheel notch), `EOS_MAP_SPIN_TURN` 12.0 (seconds per galaxy rotation on the map), `EOS_MAP_SPIN_SCALE` 1.5. The crossfade band is `EOS_MAP_FADE0` 1.69 -> `EOS_MAP_FADEMID` 1.79 (full black dip) -> `EOS_MAP_FADE1` 3.40.
- **`EosMapState`** holds all zoom/pan state and math: `zoom`, the `xadj`/`yadj` viewport adjustments, `set_zoom(nz, at)` (zooms while keeping the map point under `at` fixed, used for cursor-anchored wheel zoom), `wheel()`/`button_zoom()`, `focused()` (the galaxy nearest screen centre), and `screen_pos()` (map pixel -> screen px). Any pan/drag/zoom sets `names_until` so galaxy name labels show for 0.3s after the last move, then hide.
- **Layers** (all inside a `draggable` viewport): the painted chart `gui/gmap/base.png` at `eos_paint_alpha(zoom)`, then `gui/gmap/galaxies.png` (the aligned 3D render) at `eos_galaxies_alpha(zoom)`, then for each galaxy in `eos_spin_layout` with rendered frames, `eos_spin_view(...)` turntables fade in with the galaxy layer. The three `eos_*_alpha(z)` functions are the pure opacity ladder.
- **Chrome:** a top-centre atlas title ("THE CELESTIAL ATLAS") fades out as you zoom in (`eos_atlas_title_alpha`), the "N GALAXIES / N CHARTED" counter is **derived** from `len(eos_spin_layout)` and `len(eos_charted)`, a focused-galaxy title fades in at fade1 (name + government from `eos_gmap_info`), a top-left **breadcrumb** (`ATLAS` -> `ATLAS > GALAXY`), a right-edge **zoom slider** with a position diamond, and a Back / "Return to Event" button.
- **Data:** `eos_gmap_regions` (name + top-left position) and `eos_gmap_info` (government, facts, worlds) in `map/regions_data.rpy`; the same file defines `eos_charted`, the set of galaxies that show a name label and count as charted. Styles (`eos_atlas_title/sub/counts`, `eos_galaxy_label`, `eos_breadcrumb`, `eos_gm_back`) are at the bottom of `map_screen.rpy` and read the `gui.info_*` palette from `ui/info_box.rpy`.
- The screen returns only `"back"` for now; clicking a galaxy or world does nothing yet (wiring destinations is open work).

**Dormant old map.** The previous fixed `world_map.png` nine-region map was retired by **renaming** it (the init-offset gotcha above): it now lives in `systems/map.rpy` as `screen galaxy_map_worldmap` and is not called. Its glow/hitmask art (`images/world_map_*`) and `map_zoom` pinning in `core/variables.rpy` remain but are inert. (Phase 4 retires this file; see Dormant.)

## Spinning galaxies

Galaxies turn on the map with a pre-rendered **turntable**: a frame sequence per galaxy, rendered in Blender, played as a loop. Engine is `map/spin_engine.rpy`; layout is `map/spin_layout.rpy`.

- **Art:** `game/gui/gmap/spin/<key>/f_0001.webp ..` (galaxy centered; the currently installed frames are **1920x960** after the native-res re-render, but the engine reads each galaxy's real frame size so any resolution works). `eos_spin_frames(key)` counts them (0 = not rendered -> galaxy is skipped on the map).
- **Playback:** `_EosSpinLoop` is a `DynamicDisplayable` callable that picks the frame from elapsed time, so it keeps turning on its own: `f = int((st / turn_time) * n)`, negated if the galaxy is in `eos_spin_reverse`, then frame `i = f % n + 1`; it asks for a redraw every `1.0 / draw_fps` s. Defaults `turn_time=6.0` (seconds per full rotation = speed) and `draw_fps=120`. `define config.framerate = 120` caps fps (a 60 Hz screen still shows 60). Distinct motion = frame_count / turn_time, so a smoother spin needs more rendered frames, not a code change.
- **View:** `eos_spin_view(key, width, turn_time=6.0, draw_fps=120)` returns a cached `Transform` that scales the frame to `width` (`zoom = width / fw`, where `fw` is the galaxy's actual frame width read via `renpy.image_size(...)`, so it is size-agnostic; anchor center), or `None` if the galaxy is not rendered.
- **Direction:** `define eos_spin_reverse = {"suzerain", "holy"}` — these spin the other way (arms trail the rotation). Add a key here to reverse it.
- **Sizing:** `eos_spin_layout` maps `key -> (cx, cy, rad)`; on-screen width = `rad * EOS_SPIN_WIDTH` (`EOS_SPIN_WIDTH = 1.225`). The dict has all 45 galaxy slots; only the ones with rendered frames actually appear.
- **Installed "hero" galaxies** (heavy renders, ~600 frames each for smooth close-up motion): `aeteran`, `balterland`, `holy`, `kamm_emp`, `suzerain`, plus `bathenian` (light). The full light set (72 frames each) is parked in `~/.Trash/eos_spin_light_removed/`; mixing light galaxies next to heroes reads as less smooth up close.

**Installing / rebuilding a galaxy.** Use the one DRY installer, `/Users/julie/Desktop/Code-project/weshallsee/install_spin.py` (not inside the game repo). Blender renders are staged at `/Users/julie/eos_galaxies/spin/<key>/f_*.png`.

```
python3 install_spin.py <key> [<key> ...]        # order, renumber, convert to WebP, install
python3 install_spin.py all                      # every galaxy under --src
python3 install_spin.py <key> --check            # analyse only, do not write
python3 install_spin.py <key> --src <folder> --dst <game spin dir>
```

It orders source frames by the integer after `f_` (ignoring any `9.14.21 PM`-style timestamp suffix), renumbers to a clean `f_0001..`, converts to WebP (quality 85) into the game spin dir, and reports **loop uniformity**: mean/min/max per-frame pixel step and the loop seam. It WARNS (and exits non-zero) on missing frames, a "fast patch" (any step > 1.8x the median = uneven speed), or a bad seam (last->first jump). Default `--src` is `weshallsee/eos_galaxies/spin`, default `--dst` is the game's `gui/gmap/spin`; pass `--src /Users/julie/eos_galaxies/spin` to build from the primary render staging folder.

## Codex

- All entries are in the `CODEX` dict in `codex/codex_data.rpy` (each has `name`, `title`, `text`; some add `hover_title`/`hover_description`). `codex_markup()` turns `{a=codex:...}` link tags into live links.
- Links fire `codex_link(key)` in `codex/codex_actions.rpy`, which sets `codex_current` and shows **`eos_entry`** (the reader in `codex/codex_reader.rpy`). It used to show `codex_popup` (`ui/codex_screen.rpy`), now dormant. The map's region-glow checks were updated to look for `eos_entry` instead of `codex_popup`.
- Dialogue speaker names and in-text terms are codex links (`core/characters.rpy`), handled by `config.hyperlink_handlers["codex"]`/`["codex_name"]` plus a focus handler that shows the codex tooltip (`codex/codex_tooltip.rpy`).

## Dormant / unfinished (do not assume these are live)

- `ui/empire_overview.rpy`, `ui/navigation.rpy`, `ui/topbar.rpy`: the old overview, nav, and emoji stat bar. Replaced by the desk and `eos_statbar`. Safe to retire (Phase 4); note `empire_overview` the SCREEN here is dead, but `empire_overview` the LABEL in `script.rpy` is live.
- `ui/codex_screen.rpy`: defines the dead `codex_popup` screen (there is no `codex_screen` screen anywhere) plus the still-live `default codex_current = None`. Nothing opens `codex_popup` now; `location_panel` does not (it only `Jump("empire_overview")`s). The only surviving `codex_popup`/`codex_screen` mentions are in the dead stock `quick_menu` in `shell/screens.rpy` and the legacy `codex_smooth_scroll` in `codex/codex_actions.rpy`. The file is kept only because `codex_current` (read/written live by `codex_link()`) is defaulted here; relocate that default before deleting it.
- `systems/map.rpy` `galaxy_map_worldmap` (the old `world_map.png` nine-region map), its dead `MAP_*` constants and `map_*_hovered` flags, and the `images/world_map_*` art: retired, kept but not called. The live map is `map/map_screen.rpy` on the `gui/gmap/` tiles. (`codex/codex_actions.rpy` still writes the `map_*_hovered` flags; clean that when retiring this file.)
- Clicking a galaxy or world on the live map does nothing yet (the return value is ignored); `eos_gmap_info` is still placeholder for most galaxies.
- "Start a project" on the desk and the desk "Codex" button: no backing flow yet.

## Conventions and tips

- Code is grouped by feature (`core/`, `shell/`, `desk/`, `map/`, `codex/`, `events/`); `systems/` holds only dormant code awaiting Phase 4 retirement, and `ui/` is dormant too **except `ui/info_box.rpy`**, which is the live Information Box component.
- Prefer changing **images over code** when the ask is cosmetic (the map swap kept all logic, only files changed). When you must change a screen, rename the old one rather than relying on override.
- Keep the author's writing free of em dashes.
- After edits, run `lint`, then launch, and verify the first run reaches the desk: title -> prologue -> map -> desk. After moving or renaming any `.rpy`, run `find game -name '*.rpyc' -delete` first.
