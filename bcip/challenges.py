"""Matched two-boundary perturbations for protocol 0.4. No MRI input."""
from dataclasses import dataclass
from random import Random

from .geometry import Bounds, Site
from .phantoms import SITES
from .surfaces import SHIFTS, triangle

FAMILIES = ("ridge", "saddle")
CASES = 64
CONDITIONS = ("null", "motion", "weak", "strong", "faint", "point", "patch", "mimic")
DEPTH = {"weak": .25, "strong": .50, "faint": .125, "point": .25}


@dataclass(frozen=True)
class Challenge:
    family: str
    phase: Site
    centre: Site
    errors: dict[Site, tuple[float, ...]]

    def background(self, x, y):
        a, b = self.phase
        if self.family == "ridge":
            top = 5 + triangle(5*x + 2*y + a, 40)/16 + triangle(y + b, 20)/8
            width = 3 + triangle(x + 3*y + b, 24)/32
        elif self.family == "saddle":
            top = 6 + ((x - 12 - (a % 8))**2 - (y - 12 - (b % 8))**2)/128
            width = 3 + triangle(2*x - y + a, 24)/32
        else:
            raise ValueError("Unknown challenge family")
        return top - width, top

    def baseline(self):
        visit = {}
        for x, y in SITES:
            bottom, top = self.background(x, y)
            di, do, _, _ = self.errors[x, y]
            visit[x, y] = Bounds((x, y, bottom + di), (x, y, top + do))
        return visit

    def intervention(self, condition):
        if condition not in CONDITIONS:
            raise ValueError("Unknown intervention")
        cx, cy = self.centre
        if condition == "null":
            return frozenset()
        if condition == "point":
            return frozenset([self.centre])
        if condition == "patch":
            return frozenset((x, y) for x, y in SITES if max(abs(x-cx), abs(y-cy)) <= 1)
        return frozenset((x, y) for x, y in SITES if (x-cx)**2 + (y-cy)**2 <= 4)

    def truth(self, condition):
        return self.intervention(condition) if condition in DEPTH else frozenset()

    def followup(self, condition, shift):
        if shift not in SHIFTS:
            raise ValueError("Unknown residual shift")
        region = self.intervention(condition)
        visit = {}
        for x, y in SITES:
            src = (x + shift, y)
            bottom, top = self.background(*src)
            _, _, di, do = self.errors[x, y]
            if src in region:
                if condition in DEPTH:
                    top -= DEPTH[condition]
                elif condition == "motion":
                    top -= .25
                    bottom -= .25
                else:  # patch and mimic alter only the measurement
                    do -= .25
            visit[x, y] = Bounds((x, y, bottom + di), (x, y, top + do))
        return visit


def challenge(family, index):
    if not 0 <= index < CASES:
        raise ValueError("Unknown challenge index")
    rng = Random(94000 + 1000 * FAMILIES.index(family) + index)

    def draw(n):
        return int(n * rng.random())

    phase = (draw(32), draw(32))
    centre = (4 + 4*draw(6) + index//4 % 4, 4 + 4*draw(6) + index % 4)
    errors = {s: [(draw(3)-1)/32 for _ in range(4)] for s in SITES}
    order = sorted(SITES, key=lambda _: rng.random())
    gross = ((3, -.25), (3, .25), (2, -.25), (2, .25))
    for j, site in enumerate(order[:64]):
        column, delta = gross[j//16]
        errors[site][column] += delta
    return Challenge(family, phase, centre, {s: tuple(v) for s, v in errors.items()})
