# Empire of Suzerain — Agenda

Running list of what to work on next. Newest priority at the top.

## Next up

- [ ] **Smooth glide into a galaxy on click (fade 0 → fade 1).**
  Currently the click focus is **instant** (works correctly — centres on the
  right galaxy at the right zoom). A first attempt at a 1s eased glide did **not
  work** and was reverted (commit `50f2345`, reverted in the commit after it).
  - What was tried: `focus_galaxy` stored a glide `(t0, dur, z0,z1, cx0,cy0,
    cx1,cy1)`; a `tick_anim()` eased canvas-centre + zoom each frame (smoothstep,
    geometric zoom), driven by a `timer 0.016 repeat` in the screen.
  - Why it likely failed (to investigate): the per-frame `timer ... NullAction()`
    may not force a redraw with updated `ms.zoom`; or `renpy.get_game_runtime()`
    isn't advancing as assumed between ticks; or the glide needs a real
    transform/ATL / `renpy.restart_interaction()` cadence instead of a screen
    timer. Consider driving it with a `Transform`/`ATL` on the viewport, or a
    `renpy.redraw` loop, rather than a screen-side timer.
  - Target: ~1s ease-in/out, correct final centre + zoom (same as the instant
    version), paint→galaxies crossfade riding along.

## Fade 1 (one galaxy) — not built yet

- [ ] Planets per galaxy from `CODEX` (names/titles/lore) + real world positions.
- [ ] 4 status marks on worlds (halo / seal / urgent+TURNS / dim) + count badge.
- [ ] Planet hover box (name, N waiting, event rows); stays open on mouse-over.
- [ ] MARKS legend (bottom-left, fade 1 only).
- [ ] Breadcrumb BACK / Esc / scroll-out returns to fade 0.
- [ ] Event source: map `current_event`/turn system → galaxy marks (no per-planet
  `eos_events` yet).

## Alignment / art follow-ups

- [ ] Paint remaining charted territories into the flat `regions.png`, then re-run
  `tools/center_pointers.py` to pick up the other 14 centre-pointer dots.
- [ ] Optional: re-bake the still galaxy field (`gui/gmap/galaxies.png`) at
  new-art coords if a full fade-1 field is wanted (currently not drawn).
