"""Directed mismatches on corresponding vertical columns. All distances in mm."""
from math import isfinite

from .geometry import Bounds, Site
from .phantoms import MASK, SIDE, SITES
from .spatial import BLOCKS, locate

TOLERANCE = .125
ARMS = ("unsigned", "outer", "raw", "high", "mean", "paired")
CENTRES = tuple((x, y) for x, y in SITES if 0 < x < SIDE-1 and 0 < y < SIDE-1)
NEIGHBOURS = {s: tuple((s[0]+i, s[1]+j) for i in (-1, 0, 1) for j in (-1, 0, 1))
              for s in CENTRES}


def validate(visit: dict[Site, Bounds]):
    if visit.keys() != MASK:
        raise ValueError("Both visits must cover the reference lattice")
    for site, (inner, top) in visit.items():
        if (inner[:2] != site or top[:2] != site or
                not isfinite(inner[2]) or not isfinite(top[2]) or inner[2] >= top[2]):
            raise ValueError("Expected finite, ordered, vertical endpoints on the grid")


def displacements(before: dict[Site, Bounds], after: dict[Site, Bounds]):
    """Return signed outer displacement and displacement relative to the inner end."""
    validate(before)
    validate(after)
    outer, loss = {}, {}
    for site in SITES:
        a, b = before[site], after[site]
        outer[site] = a.outer[2] - b.outer[2]
        loss[site] = outer[site] - (a.inner[2] - b.inner[2])
    return outer, loss


def majority(votes, patches=NEIGHBOURS):
    """Thresholding a 3x3 median is equivalent to counting five strict exceedances."""
    return frozenset(s for s, patch in patches.items()
                     if sum(map(votes.__contains__, patch)) >= 5)


def average(loss, patches=NEIGHBOURS):
    return frozenset(s for s, patch in patches.items()
                     if sum(map(loss.__getitem__, patch)) > 9 * TOLERANCE)


def supports(before, after):
    """Six sets of active sites, prior to pooling. No target, sample ID or fitted weights."""
    outer, loss = displacements(before, after)
    votes = {s for s in SITES if loss[s] > TOLERANCE}
    return {
        "unsigned": majority({s for s in SITES if abs(outer[s]) > TOLERANCE}),
        "outer": majority({s for s in SITES if outer[s] > TOLERANCE}),
        "raw": frozenset(s for s in CENTRES if s in votes),
        "high": frozenset(s for s in CENTRES if loss[s] >= .50),
        "mean": average(loss),
        "paired": majority(votes),
    }


def counts(active):
    """64 tile counts in x-major order. Each 4x4 tile contributes at most 16."""
    return bytes(sum(map(active.__contains__, block)) for block in BLOCKS)


def readout(masks):
    """Localize using only tile counts. Preserve dense support for a separate Dice audit."""
    return {name: (active, locate(tuple(counts(active))))
            for name, active in masks.items()}


def predict(before, after):
    return readout(supports(before, after))
