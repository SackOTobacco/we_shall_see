# Migration: native-resolution art (2560×1440 → 7680×4320)

Goal: game runs at the art's native resolution so originals are drawn 1:1, never downscaled.
Factor = **3.0** (7680/2560 = 4320/1440). Clean integer scale.

## 1. Resolution
- `gui.rpy:12` → `gui.init(7680, 4320)`.

## 2. Scale coordinates (×3) — the risky step
Multiply ONLY layout numbers by 3; never touch alpha, colors, turn/stat values, booleans.
Properties to scale: `pos xpos ypos xoffset yoffset xysize xsize ysize xmaximum ymaximum
spacing padding xpadding ypadding anchor(px form only) size(font) kerning outlines(offset/size)`.
Locations:
- ~131 literals across `*.rpy` (styles + screens).
- Bare constants `2560 / 1440 / 1280` (→ 7680 / 4320 / 3840).
- `eos_spin_layout.rpy`: every `(cx, cy, rad)` tuple ×3. **`EOS_SPIN_WIDTH` stays** (it's a ratio).
- `eos_gmap_data.rpy`: `eos_gmap_regions` positions + world pip coords ×3.
Method: scripted pass with the allowlist above, diff-reviewed before save. Do NOT blind-multiply the files.

## 3. Re-export art at native size
- `gui/gmap/base.png` → 7680×4320 straight from `Map_galaxies.jpg` (no downscale).
- `main_menu.png`, `gui/overlay/*`, `gui/desk/*`, `gui/icons/*` → re-export at 3× / native masters.
- Spin turntables are 800×400 → re-render larger from Blender (e.g. 2400×1200) for real gain; else they upscale.
- Any art without a hi-res master = the one real blocker; list those and decide per-asset.

## 4. Verify
`find game -name '*.rpyc' -delete` → `renpy.sh ... lint` → launch → confirm title → prologue → map → desk, nothing clipped or off-position.

## Notes
- 7680 is under the common 8192 GPU texture cap, but close. If any single image exceeds it, that asset must be tiled or capped.
- Whole-screen 8K textures are memory-heavy; fine for a desk VN, watch total VRAM if many show at once.
