"""Den lille delen av pygame som spillet bruker, tegnet på canvas i nettleseren.

Tegning samles i en liste per bilde, og web/play.js utfører den. Lista er
[operasjon, flate-id, ...]. Skjermen har id 0.
"""
import itertools
import json
import sys
import types
from pathlib import Path
import host                      # laget av play.js: sizes (bilder), measure(tekst, størrelse), fullscreen()

OPS = []
_ids = itertools.count(1)
_sizes = json.loads(host.sizes)
SRCALPHA, SCALED, RESIZABLE, BLEND_RGB_ADD = 65536, 512, 16, 1
K_a, K_d, K_s, K_w, K_e, K_m, K_q, K_r = 97, 100, 115, 119, 101, 109, 113, 114
K_SPACE, K_RETURN, K_ESCAPE = 32, 13, 27
K_LEFT, K_RIGHT, K_UP, K_DOWN = 1073741904, 1073741903, 1073741906, 1073741905
K_LSHIFT, K_RSHIFT, K_F1, K_F11 = 1073742049, 1073742053, 1073741882, 1073741892


class error(Exception):
    pass


def _c(colour):
    return "#%02x%02x%02x" % tuple(max(0, min(255, int(v))) for v in colour[:3])


def _n(v):
    return round(float(v), 1)


class Rect:
    def __init__(self, x, y, w, h):
        self.x, self.y, self.w, self.h = int(x), int(y), int(w), int(h)

    bottom = property(lambda s: s.y + s.h)

    def __iter__(self):
        return iter((self.x, self.y, self.w, self.h))


class Surface:
    alpha = 1

    def __init__(self, size, flags=0, _id=None):
        self.w, self.h = int(size[0]), int(size[1])
        self.own = _id is None
        self.id = next(_ids) if self.own else _id
        if self.own:
            OPS.append(["new", self.id, self.w, self.h, 0 if flags & SRCALPHA else 1])

    def __del__(self):
        if self.own:
            OPS.append(["free", self.id])

    def convert_alpha(self):
        return self

    def get_width(self):
        return self.w

    def set_alpha(self, a):
        self.alpha = max(0, min(255, a)) / 255

    def fill(self, colour):
        OPS.append(["rect", self.id, _c(colour), 0, 0, self.w, self.h, 0])

    def blit(self, src, pos, special_flags=0):
        x, y = tuple(pos)[:2]
        if isinstance(src, Text):
            OPS.append(["text", self.id, _c(src.colour), src.s, _n(x), _n(y), src.size])
        else:
            OPS.append(["blit", self.id, src.id, _n(x), _n(y), round(src.alpha, 3), special_flags])

    def get_rect(self, center):
        return Rect(center[0] - self.w / 2, center[1] - self.h / 2, self.w, self.h)


class Text:
    def __init__(self, s, size, colour, w):
        self.s, self.size, self.colour, self.w = s, size, colour, w

    def get_width(self):
        return self.w


class Font:
    _cache = {}

    def __init__(self, _name, size):
        self.px = size

    def get_height(self):
        return int(self.px * .68)

    def size(self, s):
        k = (s, self.px)
        if k not in self._cache:
            self._cache[k] = host.measure(s, self.px)
        return self._cache[k], self.get_height()

    def render(self, s, _aa, colour):
        return Text(s, self.px, colour, self.size(s)[0])


def _points(pts):
    return [_n(v) for p in pts for v in p]


def _rotate(s, angle):
    import math
    a = math.radians(angle)
    c, d = abs(math.cos(a)), abs(math.sin(a))
    out = Surface((s.w * c + s.h * d, s.w * d + s.h * c), SRCALPHA)
    OPS.append(["rotate", out.id, s.id, round(a, 3)])
    return out


def _scale(s, k):
    out = Surface((s.w * k, s.h * k), SRCALPHA)
    OPS.append(["scale", out.id, s.id])
    return out


class Sound:
    def __init__(self, path):
        self.name, self.volume = Path(path).stem, 1

    def set_volume(self, v):
        self.volume = v

    def play(self):
        OPS.append(["sound", self.name, self.volume])


pressed = set()


class _Keys:
    def __getitem__(self, k):
        return k in pressed


def _nothing(*a, **k):
    return None


NS = types.SimpleNamespace
draw = NS(
    rect=lambda s, c, r, w=0: OPS.append(["rect", s.id, _c(c), *map(_n, r), w]),
    polygon=lambda s, c, p, w=0: OPS.append(["poly", s.id, _c(c), _points(p)]),
    lines=lambda s, c, closed, p, w=1: OPS.append(["lines", s.id, _c(c), _points(p), w]),
    line=lambda s, c, a, b, w=1: OPS.append(["lines", s.id, _c(c), _points((a, b)), w]),
    circle=lambda s, c, p, r: OPS.append(["circle", s.id, _c(c), *map(_n, p), _n(r)]),
    arc=lambda s, c, r, a, b, w=1: OPS.append(["arc", s.id, _c(c), *map(_n, r), a, b, w]))
image = NS(load=lambda p: Surface(_sizes[Path(p).stem], _id=Path(p).stem))
font = NS(Font=Font)
transform = NS(rotate=_rotate, scale_by=_scale)
display = NS(set_mode=lambda size, flags=0: Surface(size, _id=0), set_caption=_nothing, flip=_nothing,
             toggle_fullscreen=lambda: host.fullscreen())
key = NS(get_pressed=_Keys)
mixer = NS(pre_init=_nothing, init=_nothing, get_init=lambda: True, Sound=Sound, music=NS(
    load=lambda p: OPS.append(["song", Path(p).stem]), play=_nothing,
    set_volume=lambda v: OPS.append(["songvol", v]), fadeout=lambda ms: OPS.append(["song", None])))
init = quit = _nothing
sys.modules["pygame"] = sys.modules[__name__]
