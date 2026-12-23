## Spinning galaxies on the full map. Each galaxy that has a turntable frame set
## at gui/gmap/spin/<key>/f_0001.webp .. loops in place, laid over the static field.
## Frames are 800x400 (galaxy centered); eos_spin_view scales + centers them.
## Positions/sizes come from eos_spin_layout (eos_spin_layout.rpy).

## Frame rate cap: 120 fps. Ren'Py only draws as fast as the monitor allows
## (a 60 Hz screen still shows 60).
define config.framerate = 120

## Galaxies that spin the other way (arms trail the rotation = physics sense).
define eos_spin_reverse = {"suzerain", "holy"}

init python:
    ## cheap "does this galaxy have a turntable?" check (one loadable, not a full count)
    def eos_has_spin(key):
        return renpy.loadable("gui/gmap/spin/%s/f_0001.webp" % key)

    ## how many frames a galaxy has (0 = not rendered yet -> stays static in field.png)
    def eos_spin_frames(key):
        n = 0
        while renpy.loadable("gui/gmap/spin/%s/f_%04d.webp" % (key, n + 1)):
            n += 1
        return n

    ## picks the frame from elapsed time and asks for a redraw at draw_fps, so it
    ## always keeps turning. turn_time = seconds for one full rotation (speed);
    ## draw_fps = how often the screen refreshes it (smoothness of display).
    ## Distinct motion = frame_count / turn_time; render more frames for smoother.
    class _EosSpinLoop(object):
        def __init__(self, key, n, turn_time, draw_fps, reverse):
            self.key = key
            self.n = n
            self.turn = float(turn_time)
            self.draw = float(draw_fps)
            self.reverse = reverse
        def __call__(self, st, at):
            f = int((st / self.turn) * self.n)
            if self.reverse:
                f = -f
            i = f % self.n + 1
            return Image("gui/gmap/spin/%s/f_%04d.webp" % (self.key, i)), 1.0 / self.draw

    ## static frame-0 (f_0001) scaled exactly like eos_spin_view, for the
    ## freeze-on-hover state at fade 1 (spin stops so planets can be read/clicked).
    _eos_still_cache = {}
    def eos_spin_still(key, width):
        ckey = (key, round(width, 1))
        if ckey in _eos_still_cache:
            return _eos_still_cache[ckey]
        img = "gui/gmap/spin/%s/f_0001.webp" % key
        if not renpy.loadable(img):
            return None
        fw = renpy.image_size(img)[0]
        view = Transform(img, zoom=width / float(fw), anchor=(0.5, 0.5))
        _eos_still_cache[ckey] = view
        return view

    _eos_spin_cache = {}
    def eos_spin_view(key, width, turn_time=6.0, draw_fps=120):
        n = eos_spin_frames(key)
        if n == 0:
            return None
        reverse = key in eos_spin_reverse
        ckey = (key, round(width, 1), turn_time, draw_fps, reverse)
        if ckey in _eos_spin_cache:
            return _eos_spin_cache[ckey]
        dd = DynamicDisplayable(_EosSpinLoop(key, n, turn_time, draw_fps, reverse))
        ## size-agnostic: scale to the requested on-screen width from the actual
        ## frame width, so galaxies rendered at any resolution (800, 1920, ...) fit.
        fw = renpy.image_size("gui/gmap/spin/%s/f_0001.webp" % key)[0]
        view = Transform(dd, zoom=width / float(fw), anchor=(0.5, 0.5))
        _eos_spin_cache[ckey] = view
        return view
