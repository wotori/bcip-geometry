"""Analytic paired surfaces for protocol 0.3, in a fixed millimetre frame."""
from dataclasses import dataclass
from random import Random
from typing import Optional

from .geometry import Bounds, Site
from .phantoms import SITES

FAMILIES = ("wave", "folds", "bowl")
PAIRS = 64
GROUPS = ("recurrent", "dispersed")
SHIFTS = (0, -1, 1)


def triangle(z: int, period: int) -> int:
    return min(z % period, period - z % period)


@dataclass(frozen=True)
class Surface:
    family: str
    phase: Site
    recurrent: Site
    dispersed: Site
    errors: dict[Site, float]

    def outer(self, x, y):
        a, b = self.phase
        if self.family == "wave":
            return 5 + (triangle(2*x + y + a, 32) + triangle(y + b, 24)) / 16
        if self.family == "folds":
            return 5 + (triangle(4*x + y + a, 32) + triangle(2*y + b, 20)) / 16
        if self.family == "bowl":
            return 5 + ((x - 12 - (a % 8))**2 + (y - 12 - (b % 8))**2) / 128
        raise ValueError("Unknown surface family")

    def width(self, x, y):
        return 3 + triangle(x + 2*y + sum(self.phase), 16) / 16

    def visit(self, condition="baseline", shift=0):
        """Residual shift samples the follow-up at x+shift on a fixed output grid."""
        if condition not in (*GROUPS, "baseline", "error", "coherent") or shift not in SHIFTS:
            raise ValueError("Invalid acquisition")
        if condition in ("baseline", "coherent") and shift:
            raise ValueError("This control is defined at zero shift")
        centre = self.target(condition)
        if condition == "coherent":
            centre = self.recurrent
        bounds = {}
        for x, y in SITES:
            source = x + shift
            top = self.outer(source, y)
            bottom = top - self.width(source, y)
            if condition != "baseline":
                top += self.errors.get((source, y), 0)
            if centre is not None and (source-centre[0])**2 + (y-centre[1])**2 <= 4:
                top -= .5
                if condition == "coherent":
                    bottom -= .5
            bounds[x, y] = Bounds((x, y, bottom), (x, y, top))
        return bounds

    def target(self, condition) -> Optional[Site]:
        if condition in GROUPS:
            return self.recurrent if condition == "recurrent" else self.dispersed
        return None


def surface(family, index):
    if not 0 <= index < PAIRS:
        raise ValueError("Unknown pair")
    rng = Random(73000 + 1000 * FAMILIES.index(family) + index)
    phase = (int(32 * rng.random()), int(32 * rng.random()))
    u, v = int(6 * rng.random()), int(6 * rng.random())
    dx, dy = index // 4 % 4, index % 4
    anchor = 8 if index // 16 % 2 == 0 else 20
    recurrent = (anchor + dx, anchor + dy)
    dispersed = (4 + 4*u + dx, 4 + 4*v + dy)
    sites = sorted(SITES, key=lambda _: rng.random())
    errors = {s: .25 if j < 8 else -.25 for j, s in enumerate(sites[:16])}
    return Surface(family, phase, recurrent, dispersed, errors)
