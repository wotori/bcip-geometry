"""Estimate one common horizontal offset from the observed inner endpoints."""
from statistics import median

from .boundary import NEIGHBOURS, TOLERANCE, average, majority, readout, validate
from .phantoms import SIDE, SITES

OFFSETS = (0, -1, 1)
COMMON = tuple((x, y) for x, y in SITES if 1 <= x < SIDE - 1)
PATCHES = {s: patch for s, patch in NEIGHBOURS.items() if 2 <= s[0] < SIDE - 2}


def estimate_offset(before, after):
    """Fixed support across candidates. Equal costs prefer zero, then minus one."""
    def cost(t):
        return median(abs(before[x, y].inner[2] - after[x-t, y].inner[2]) for x, y in COMMON)

    return min(OFFSETS, key=cost)


def differences(before, after, offset):
    if offset not in OFFSETS:
        raise ValueError("Unsupported offset")
    return {(x, y): before[x, y].thickness - after[x-offset, y].thickness for x, y in COMMON}


def supported(loss):
    return majority({s for s, value in loss.items() if value > TOLERANCE}, PATCHES)


def predict(before, after):
    """Estimate the shift before extracting evidence. Use the same crop in all arms."""
    validate(before)
    validate(after)
    offset = estimate_offset(before, after)
    fixed = differences(before, after, 0)
    aligned = differences(before, after, offset) if offset else fixed
    masks = {"fixed": supported(fixed), "aligned": supported(aligned),
             "average": average(aligned, PATCHES)}
    return offset, readout(masks)
