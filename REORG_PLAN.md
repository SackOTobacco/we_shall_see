# Reorg plan: Empire of Suzerain (we_shall_see)

Goal: make the tree navigable for a new dev by (a) making the init-offset override
mechanism visible and (b) grouping code by feature instead of the current
half-by-layer, half-flat mix. Each phase is independently shippable. Nothing here
renames a screen, label, define, style, or image, so no in-game reference can break.
The only content edits are comment headers, relocating one `default`, an optional
cleanup, and the README. Everything else is a file move.

## Safety facts this plan relies on (all verified in-repo)

1. Ren'Py loads every `.rpy` under `game/` recursively. Folders are organizational
   only. References resolve by screen/label/define NAME, never by file path, so
   moving or renaming a FILE cannot break a reference. We rename files, never names.
2. `init offset` is written inside each file, not derived from its path, so the
   override order survives any move. Current offsets: `gui.rpy = -2`,
   `screens.rpy = -1`, `eos_gui.rpy = 2`, `eos_entry.rpy = 10`, everything else `0`.
3. The one real hazard is stale `.rpyc`. There are root-level `eos_*.rpyc` next to
   their sources right now; after any move, orphaned `.rpyc` keep old definitions
   alive and produce "defined twice" / "default a second time" errors. Every move
   phase ends with `find game -name '*.rpyc' -delete`, then lint, then launch.
4. Moving files does not rename any screen, so existing save files stay compatible.

---

## Phase 1 — Make the override visible (do first; zero move risk)

Pure documentation. Highest navigability win, no file moves.

### 1a. One override table (single source of truth)

Add this table to the README (or a short `ARCHITECTURE.md`). The point is the
"shadowed / dead" column: the trap is editing the losing copy and seeing no effect.

| Screen        | Live copy (wins) | Offset | Shadowed, DO NOT edit      |
|---------------|------------------|--------|----------------------------|
| say           | eos_gui.rpy      | 2      | screens.rpy (-1)           |
| choice        | eos_gui.rpy      | 2      | screens.rpy                |
| quick_menu    | eos_gui.rpy      | 2      | screens.rpy                |
| game_menu     | eos_gui.rpy      | 2      | screens.rpy                |
| save          | eos_gui.rpy      | 2      | screens.rpy                |
| load          | eos_gui.rpy      | 2      | screens.rpy                |
| preferences   | eos_gui.rpy      | 2      | screens.rpy                |
| history       | eos_gui.rpy      | 2      | screens.rpy                |
| confirm       | eos_gui.rpy      | 2      | screens.rpy                |
| navigation    | ui/navigation.rpy| 0      | screens.rpy (-1) + UNUSED  |
| galaxy_map    | ui/galaxy_map.rpy| 0      | none (old one renamed)     |

Prefer to regenerate this table from a grep rather than hand-curate it, so it cannot
drift the way the README map/codex notes already did:

    grep -rn "^screen \|init offset" game --include="*.rpy"

### 1b. Per-file header on each override participant

Short pointer at the top of each file. Keep the table above authoritative; these are
just signposts.

- `gui.rpy`: `## init offset -2. Base GUI/theme config (resolution, colors, fonts). Lowest offset.`
- `screens.rpy`: `## init offset -1. Ren'Py STOCK screens. say/choice/quick_menu/game_menu/save/load/preferences/history/confirm are OVERRIDDEN by eos_gui.rpy and DEAD here. Edit eos_gui.rpy, not this file.`
- `eos_gui.rpy`: `## init offset 2. GUI pack. This is the LIVE copy of say/choice/quick_menu/game_menu/save/load/preferences/history/confirm.`
- `eos_entry.rpy`: `## init offset 10. Codex reader + link style. Highest offset.`

---

## Phase 2 — Finish README drift (doc only)

The map/spin sections were corrected this session. One pass left on the codex section:

- State that the live reader is the `eos_entry` screen (shown by `codex_link()` in
  `codex_actions.rpy`), not `codex_popup`.
- Note that `codex_popup` (`ui/codex_screen.rpy`) is dead, and that the file still
  carries the live `default codex_current` (relocated in Phase 4).
- Correct the claim that `location_panel` opens `codex_screen`; it does not (it only
  jumps to `empire_overview`). The only remaining `codex_screen`/`codex_popup`
  mentions are in the dead stock `quick_menu` in `screens.rpy`.

Phases 1 and 2 are both doc-only and can land as one commit.

---

## Phase 3 — Feature-folder move

One scheme, by feature. After this, `systems/` and `ui/` disappear entirely and
nothing but flow + config files sit at the root.

Folder note: the code shell is named `shell/`, NOT `gui/`, because `game/gui/`
already exists and holds all the art (gui/desk, gui/gmap, gui/icons, spin frames).

### File move map

| Current path                     | New path                      |
|----------------------------------|-------------------------------|
| game/eos_desk.rpy                | game/desk/desk.rpy            |
| game/eos_location.rpy            | game/desk/location_popups.rpy |
| game/ui/location_panel.rpy       | game/desk/location_panel.rpy  |
| game/ui/galaxy_map.rpy           | game/map/map_screen.rpy       |
| game/eos_galaxy_spin.rpy         | game/map/spin_engine.rpy      |
| game/eos_spin_layout.rpy         | game/map/spin_layout.rpy      |
| game/eos_gmap_data.rpy           | game/map/regions_data.rpy     |
| game/systems/codex.rpy           | game/codex/codex_data.rpy     |
| game/systems/codex_actions.rpy   | game/codex/codex_actions.rpy  |
| game/eos_entry.rpy               | game/codex/codex_reader.rpy   |
| game/ui/codex_tooltip.rpy        | game/codex/codex_tooltip.rpy  |
| game/systems/events.rpy          | game/events/turns.rpy         |
| game/eos_gui.rpy                 | game/shell/gui_pack.rpy       |
| game/title_screen.rpy            | game/shell/title.rpy          |
| game/gui.rpy                     | game/shell/gui.rpy (optional) |
| game/screens.rpy                 | game/shell/screens.rpy (opt.) |
| game/events/*_source.txt         | game/events/_source/          |

Stay put: `options.rpy`, `script.rpy`, `endings.rpy`, and all of `core/`
(`variables.rpy`, `characters.rpy`, `projects.rpy`).

Optional call: moving the Ren'Py standard trio (`gui.rpy`, `screens.rpy`,
`options.rpy`) is a matter of taste. Grouping `gui.rpy` + `screens.rpy` + the GUI
pack in `shell/` keeps the whole override cluster in one place, which is the strongest
reason to do it. `options.rpy` can stay at root. Either choice is load-safe.

### Resulting tree

    game/
      options.rpy
      script.rpy            # entry + turn loop (label empire_overview)
      endings.rpy
      core/                 variables, characters, projects
      shell/                gui_pack, title, (gui, screens)
      desk/                 desk, location_panel, location_popups
      map/                  map_screen, spin_engine, spin_layout, regions_data
      codex/                codex_data, codex_actions, codex_reader, codex_tooltip
      events/               turns + the event labels, _source/ for writing drafts
      gui/ images/ fonts/   art + assets (unchanged)
      libs/ tl/             unchanged

### After the move (required)

    find game -name '*.rpyc' -delete
    /Applications/renpy-8.5.3-sdk/renpy.sh "<abs path>/we_shall_see" lint
    /Applications/renpy-8.5.3-sdk/renpy.sh "<abs path>/we_shall_see"

Lint must be clean (treat any "error"/"exception" as fatal; the two "non-ASCII
characters in filename" notices are pre-existing and fine). Launch must still reach
title then prologue then map then desk.

---

## Phase 4 — Retire dead code (last)

Retirement is per DEFINITION, not per file. Move dead code OUT of `game/` (to a
top-level `attic/` beside `tools/`) or delete it. Do NOT move it into `game/_attic/`:
Ren'Py would still load it from there.

### 4a. Clean deletes (whole file), after a confirming grep each

`ui/empire_overview.rpy`, `ui/navigation.rpy`, `ui/topbar.rpy`. All three define only
a dead screen.

Watch the name clash: `empire_overview` is also a LIVE LABEL in `script.rpy` (the turn
hub that events `jump` to). That label and the dead `screen empire_overview` share a
name but live in different namespaces. Deleting the screen file does not touch the
label. Confirm nothing SHOWS these screens:

    grep -rn "use empire_overview\|show screen empire_overview\|call screen empire_overview" game --include="*.rpy"
    grep -rn "use navigation\|show screen navigation\|call screen navigation"             game --include="*.rpy"
    grep -rn "use topbar\|show screen topbar\|call screen topbar"                         game --include="*.rpy"

All three expected to return nothing. (The `jump empire_overview` hits in script.rpy
and events are the label and are correct.) Then delete the files and their `.rpyc`.

### 4b. Split-then-delete: `systems/map.rpy`

Holds: dead `screen galaxy_map_worldmap`, the dead `default map_*_hovered` flags, and
the dead `MAP_*` constants + `reset_map_view()` (all belonged to the old world map).

- The live map (`ui/galaxy_map.rpy`) uses none of these. Confirm:

      grep -rn "galaxy_map_worldmap\|MAP_IMAGE\|MAP_INITIAL_ZOOM\|MAP_ZOOM\|MAP_X_INITIAL\|MAP_Y_INITIAL\|reset_map_view" game --include="*.rpy" | grep -v "systems/map.rpy"

  Expected: nothing. (`default map_zoom` in `core/variables.rpy` is a separate var and
  stays.)

- `codex_actions.rpy` WRITES the `map_*_hovered` flags (its `codex_link()` resets them
  via `setattr(store, ...)`, lines ~46-51). `setattr` creates the store attr on write,
  so deleting the `default map_*_hovered` does not break that call. But that reset is
  itself legacy from the old map's glow. Optional cleanup: delete lines ~42-51 of
  `codex_actions.rpy` (the `map_*_hovered` reset loop) in the same commit, so no dead
  flags survive.

- Then retire the whole file (+ `.rpyc`).

### 4c. Split-then-delete: `ui/codex_screen.rpy`

Holds the dead `screen codex_popup` AND the live `default codex_current = None`.
`codex_current` is read/written as a global by `codex_actions.codex_link()`.

- First relocate `default codex_current = None` into a live codex file
  (`codex/codex_data.rpy`).
- Then delete `ui/codex_screen.rpy` (+ `.rpyc`).
- Optional cleanup: `codex_actions.rpy` still has `codex_smooth_scroll()` and its
  `codex_scroll_target` reads/writes `screen="codex_popup"` (lines ~3-32, 11, 28).
  These only served the dead `codex_popup`. Confirm nothing calls `codex_smooth_scroll`
  and remove it in the same commit:

      grep -rn "codex_smooth_scroll\|codex_scroll_target\|codex_popup" game --include="*.rpy"

  (Remaining `codex_popup` hit is the dead stock `quick_menu` in `screens.rpy`; that
  line is already inert because eos_gui's quick_menu wins.)

### 4d. Outcome

After 4a-4c, `ui/` is empty and gone. `codex_current` lives in `codex/`. No dead
screen or dead global remains under `game/`. Run the Phase 3 verify sequence again
(rpyc wipe, lint, launch).

---

## Verification checklist (run after every move/retire phase)

1. `find game -name '*.rpyc' -delete`
2. `renpy.sh "<path>" lint` is clean (ignore only the two non-ASCII-filename notices).
3. Launch reaches: title -> prologue -> galaxy map -> desk.
4. Spot-check: a codex link opens the reader; the map hover lights a galaxy; End Turn
   advances; save/load/preferences still themed (proves eos_gui still wins).

## Rollback

Each phase is its own commit on a branch. If lint or launch breaks, `git checkout .`
the move, re-run the `.rpyc` wipe, relaunch. The `.rpyc` wipe is idempotent and safe.

## Suggested commit sequence

1. docs: override table + per-file headers + README codex pass (Phases 1-2)
2. refactor: feature-folder move + rpyc wipe (Phase 3)
3. chore: retire dead code (Phase 4), per-definition
