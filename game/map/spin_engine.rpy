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

    ## Per-galaxy clock offset (seconds). The spin phase is read from a GLOBAL clock
    ## (renpy.get_game_runtime) minus this base -- not the displayable's own shown
    ## time -- so the spin stays continuous across hide/show (freeze -> resume) and
    ## we can rebase it to resume from frame 0 with no position jump. See
    ## eos_spin_resume / _EosSpinStop.
    _eos_spin_base = {}

    ## spin-down feel: ease-out cubic, forward to the next frame 0, duration scaled
    ## to the distance but clamped so it's quick near a rest pose and a brisk glide
    ## when far. Tune here.
    EOS_SPIN_STOP_MIN = 0.55
    EOS_SPIN_STOP_MAX = 1.6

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
            t = renpy.get_game_runtime() - _eos_spin_base.get(self.key, 0.0)
            f = int((t / self.turn) * self.n)
            if self.reverse:
                f = -f
            i = f % self.n + 1
            return Image("gui/gmap/spin/%s/f_%04d.webp" % (self.key, i)), 1.0 / self.draw

    ## current 0-based displayed frame of the free spin at global time t.
    def _eos_free_index(key, n, turn, reverse, t):
        c = ((t - _eos_spin_base.get(key, 0.0)) / turn) * n
        if reverse:
            c = -c
        return int(c) % n

    ## Spin-down: eases the galaxy from its current frame to a stop at frame 0.
    ## ease-out cubic (velocity -> 0 at the end); continues FORWARD in the displayed
    ## direction to the next frame 0 so it never reverses. Holds frame 0 once stopped.
    class _EosSpinStop(object):
        def __init__(self, key, n, turn, reverse, t0):
            self.key = key
            self.n = n
            cur = _eos_free_index(key, n, turn, reverse, t0)
            self.cur = cur
            self.s = -1 if reverse else 1
            base = (cur % n) if reverse else ((n - cur) % n)  # frames fwd to frame 0
            if base == 0:
                base = n                                      # already at 0: glide a full turn
            self.D = base
            w0 = n / float(turn)                              # frames/sec (current speed)
            self.T = max(EOS_SPIN_STOP_MIN, min(EOS_SPIN_STOP_MAX, base / w0 if w0 > 0 else 0.0))
        def __call__(self, st, at):
            if self.T <= 0 or st >= self.T:
                return Image("gui/gmap/spin/%s/f_0001.webp" % self.key), None
            u = st / self.T
            trav = self.D * (1.0 - (1.0 - u) ** 3)            # ease-out cubic
            idx = int(round(self.cur + self.s * trav)) % self.n
            return Image("gui/gmap/spin/%s/f_%04d.webp" % (self.key, idx + 1)), 1.0 / 120.0

    ## Build the spin-down displayable for a galaxy (scaled like eos_spin_view).
    ## Returns (transform, T) -- T lets the screen know when the stop completes
    ## (so planet markers appear only once it's actually still).
    def eos_spin_stopper(key, width, t0, turn_time=None):
        if turn_time is None:
            turn_time = EOS_MAP_SPIN_TURN
        n = eos_spin_frames(key)
        if n == 0:
            return None, 0.0
        reverse = key in eos_spin_reverse
        stop = _EosSpinStop(key, n, turn_time, reverse, t0)
        fw = renpy.image_size("gui/gmap/spin/%s/f_0001.webp" % key)[0]
        view = Transform(DynamicDisplayable(stop), zoom=width / float(fw), anchor=(0.5, 0.5))
        return view, stop.T

    ## Resume the free spin from where it stopped (frame 0) with no position jump:
    ## rebase so the free index reads 0 right now, then it spins up from there.
    def eos_spin_resume(key):
        _eos_spin_base[key] = renpy.get_game_runtime()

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
