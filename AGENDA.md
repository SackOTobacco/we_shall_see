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

## Fade 1 (one galaxy) — in progress (Suzerain first)

Design: planets are **baked into the spinning turntable**. Hovering a galaxy at
fade 1 **freezes its spin to frame 0** (so the baked spheres hold still), then its
planet names + marks + click-targets appear on them. Freeze is mouse-position
driven (see `map_screen.rpy`), planet data in `planets_data.rpy`
(`EOS_PLANETS`, frame-0 pixels read off `f_0001.webp`).

- [x] Freeze-on-hover (spin stops at frame 0) — `eos_spin_still`.
- [x] Suzerain planets: 4 of 5 (Isa Bellmaré capital, Mestwabele, Paolanii, Rizzi).
- [x] Planet name labels (ease-in like galaxy names) + hover gilt.
- [x] Event gilt halo + capital ring on planets.
- [ ] **Planet click → enter planet / event view** (hit-boxes exist, `action` is a
  TODO NullAction; needs a planet/event screen to go to).
- [ ] **Troma** — the occluded 5th Suzerain sphere (next iteration).
- [ ] **Real event source** — `EOS_PLANET_EVENTS` is a placeholder (capital only);
  wire to the turn system / real per-planet events.
- [ ] Planet **hover box** (name, N waiting, event rows) — reuse `info_box`.
- [ ] More status marks (seen / urgent+TURNS / dim) + count badge.
- [ ] MARKS legend (bottom-left, fade 1 only).
- [ ] Breadcrumb BACK / Esc / scroll-out returns to fade 0.
- [ ] Planet data for the **other galaxies** (aeteran, holy, kamm_emp) — read their
  frame-0 spheres the same way.

## Alignment / art follow-ups

- [ ] Paint remaining charted territories into the flat `regions.png`, then re-run
  `tools/center_pointers.py` to pick up the other 14 centre-pointer dots.
- [ ] Optional: re-bake the still galaxy field (`gui/gmap/galaxies.png`) at
  new-art coords if a full fade-1 field is wanted (currently not drawn).
