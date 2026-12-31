"""Generators. The search mask is fixed, and targets never enter the codec."""
from itertools import product
from random import Random

from .geometry import mean_point

SIDE = 32
SITES = tuple(product(range(SIDE), repeat=2))
MASK = frozenset(SITES)
CENTRES = tuple(product((4, 9, 13, 18, 22, 27), repeat=2))
CONDITIONS = ("clean", "null", "reversed", "corrupt", "corrupt_null")


def inner(x, y):
    return 4 + x // 8 + y // 16


def profile(start, width):
    return (100,) * start + (60,) * width + (0,) * (24 - start - width)


def case(index, condition):
    """Return two intensity volumes and the scorer's independent reference."""
    if condition not in CONDITIONS or not 0 <= index < len(CENTRES):
        raise ValueError("Unknown case")
    cx, cy = CENTRES[index]
    disc = {(x, y) for x, y in SITES if (x - cx)**2 + (y - cy)**2 <= 4}
    noise = set()
    if condition in ("corrupt", "corrupt_null"):
        rng = Random(1730 + index)
        noise = set(sorted(SITES, key=lambda _: rng.random())[:8])
    before, after = {}, {}
    for x, y in SITES:
        white = inner(x, y)
        loss = 2 if condition in ("clean", "corrupt", "reversed") and (x, y) in disc else 0
        before[x, y] = profile(white, 12)
        after[x, y] = profile(white, 12 - loss - int((x, y) in noise))
    if condition == "reversed":
        return after, before, None
    target = None
    if condition in ("clean", "corrupt"):
        target = mean_point((x, y, inner(x, y) / 4) for x, y in sorted(disc))
    return before, after, target


def volumes(family, pattern):
    """Equal-cardinality top losses in two voxel phantoms at 1 mm spacing."""
    if family not in ("cube", "steps") or pattern not in ("left", "right", "scattered"):
        raise ValueError("Unknown volume control")
    base, removed = set(), set()
    for x, y in product(range(10), repeat=2):
        bottom = 0 if family == "cube" else x // 3
        base.update((x, y, bottom + z) for z in range(10))
        if {"left": x < 5, "right": x >= 5, "scattered": (x + y) % 2 == 0}[pattern]:
            removed.add((x, y, bottom + 9))
    return base, base - removed, mean_point(removed)
