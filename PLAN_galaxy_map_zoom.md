# Galaxy map: semantic-zoom + 3D-on-demand — 3-phase plan

Vision: the painted map is the empire's chart; zooming in looks through its telescope.
Paint fades down through black and the 3D galaxies rise out of it. Nearest galaxies spin.

Guiding rules (apply throughout):
- **No focus masks.** The active galaxy = cursor's nearest center in `eos_spin_layout`,
  transformed by the current zoom/pan. Simpler, zoom-proof, gives the spin budget for free.
- **Frames-only, small.** Spin sets at 800x400 (on-screen ~700px; 4K is wasted). Raise
  `config.image_cache_size`. No transparent-video branch unless frames genuinely stutter.
- **Two still sizes.** ~1024-wide still per galaxy for zoomed-out/mid; 4K still only for
  galaxies on screen at max zoom.

## Phase 1 — Zoom/pan foundation + proximity hover (de-risk)
Goal: prove the two unknowns before building the system.
- Zoom/pan layer (Transform zoom + offset, or viewport): mouse wheel **and** +/- buttons,
  eased, zoom-toward-cursor, drag-to-pan, clamp to map edges.
- Proximity picker: cursor -> nearest galaxy center (layout coords through the zoom/pan
  transform); hysteresis so it doesn't flip at borders.
- One galaxy at a time: on "active", dip its flat art to black and fade its 800x400 spin in.
- **Exit test:** hover tracks correctly at every zoom; paint->black->spin swap has no jump
  (spin frame 1 == the still). If proximity hit-testing works here, the hard risk is gone.
Ships: a zoomable/pannable painted map where the nearest galaxy spins.

## Phase 2 — Semantic-zoom ladder + 6-spin budget
Goal: the full visual ladder with a real memory budget.
- Zoom bands: 0.5-0.9 painted map + region names; 0.9-1.6 paint fades down through black,
  galaxy stills rise; 1.6-3 stills + nearest galaxies spin; 3+ one galaxy fills the screen.
- Two still sizes wired in: load the ~1024 stills for all 45 past ~0.9x; swap to 4K only for
  on-screen galaxies at max zoom.
- Spin budget = 6, chosen by proximity, hysteresis to avoid flicker, drop least-recent first;
  pause loading during fast pan, preload destination during ~1s fly-to moves.
- Names cross-fade: galaxy names out as you zoom in, world names in. Optional corner minimap.
Ships: the telescope ladder, memory-safe, up to 6 live spins.

## Phase 3 — Interaction, info, polish, game wiring
Goal: make it a real screen players use.
- Navigation: double-click / click fly-to (eased ~1s). At full zoom, click -> **location
  menu first** (reuse the existing `location_panel`/event flow); deep "planet map" later.
- Info: reuse `eos_gmap_info` + the ledger/world list, shown only at a zoom where it's
  readable, beside the galaxy (not over it).
- Feel: ~120ms hover delay before a spin starts; ~0.25s fade in/out; galaxy grows ~10% on
  hover; spin eases up to speed and eases off; keep the gold rim as a faint outline.
- Wire the capital (isa_bellmare / suzerain) click to `current_event`; keep the painted base
  as-is (repaint only if galaxy shapes clash).
Ships: the finished map, clicking into the game's event/codex flow.

## Open items to settle before Phase 3
- Click at full zoom: location menu vs. straight into a planet map.
- Whether to repaint the base later to match galaxy shapes.
- Minimap: in or out.
