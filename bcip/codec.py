"""Finite representations of paired synthetic thickness fields."""
from math import fsum, isfinite, isqrt
from random import Random
from struct import Struct

from .geometry import Record, mean_point

HEADER = Struct("<4sI")
SITE = Struct("<5f")
XYZ = Struct("<3f")
METHODS = ("regular", "random", "mean", "directed", "global")
BUDGETS = (16, 64, 256)


def tiles(field, count):
    """Tile a complete N × N field into a square array of equal squares."""
    n, m = isqrt(len(field)), isqrt(count)
    if not m or m*m != count or n*n != len(field) or m > n or n % m:
        raise ValueError("Incompatible square grid and budget")
    step = n // m
    for i in range(0, n, step):
        for j in range(0, n, step):
            yield [(x, y) for x in range(i, i + step) for y in range(j, j + step)]


def select(field, method, count, seed):
    if not 0 < count <= len(field):
        raise ValueError("Invalid budget")
    sites = sorted(field)
    if method == "full":
        if count != len(field):
            raise ValueError("Full requires all sites")
        return [field[s] for s in sites]
    if method == "global":
        return [field[s] for s in sorted(sites, key=lambda s: -abs(field[s].delta))[:count]]
    if method == "random":
        rng = Random(seed)
        return [field[s] for s in sorted(sites, key=lambda _: rng.random())[:count]]
    if method not in ("regular", "mean", "directed"):
        raise ValueError("Unknown selector")

    rows = []
    for tile in tiles(field, count):
        x2, y2 = (a + b for a, b in zip(tile[0], tile[-1]))

        def priority(site):
            strength = abs(field[site].delta) if method == "directed" else 0
            centrality = (2 * site[0] - x2)**2 + (2 * site[1] - y2)**2
            return -strength, centrality, site

        if method == "mean":
            columns = zip(*(field[s] for s in tile))
            rows.append(Record(*(fsum(c) / len(tile) for c in columns)))
        else:
            rows.append(field[min(tile, key=priority)])
    return rows


def encode(field, method, count, seed=0) -> bytes:
    rows = select(field, method, count, seed)
    return HEADER.pack(b"BCP1", len(rows)) + b"".join(SITE.pack(*r) for r in rows)


def unpack(blob):
    if len(blob) < HEADER.size:
        raise ValueError("Missing header")
    magic, count = HEADER.unpack_from(blob)
    if magic != b"BCP1" or not count or len(blob) != HEADER.size + count * SITE.size:
        raise ValueError("Expected complete paired records")
    for values in SITE.iter_unpack(memoryview(blob)[HEADER.size:]):
        if not all(map(isfinite, values)) or min(values[3:]) < 0:
            raise ValueError("Invalid record")
        yield Record(*values)


def localize(blob, threshold=.25):
    """Decoder has no access to the full field, target, case ID or method."""
    if not isfinite(threshold) or threshold <= 0:
        raise ValueError("Expected a finite positive loss threshold")
    hits = [r for r in unpack(blob) if r.delta <= -threshold]
    if not hits:
        return None
    weight = fsum(-r.delta for r in hits)
    return tuple(fsum(-r.delta * r[d] for r in hits) / weight for d in range(3))


def intersection(first, second, count, tolerance=.125):
    """Unsigned overlap ablation, implemented only for this aligned lattice.

    With lateral separation >= 1 mm and radius < 1 mm, any qualifying
    neighbour must be at the same site. Each match contributes both ends.
    """
    if not 0 <= tolerance < 1 or first.keys() != second.keys():
        raise ValueError("Expected paired columns and a sub-millimetre radius")
    centres = []
    for tile in tiles(first, count):
        matched = []
        for x, y in tile:
            a, b = first[x, y].outer, second[x, y].outer
            if a[:2] != (x, y) or b[:2] != (x, y):
                raise ValueError("Expected the unit lateral grid")
            if abs(a[2] - b[2]) <= tolerance:
                matched.extend((a, b))
        if matched:
            centres.append(mean_point(matched))
    return HEADER.pack(b"INT1", len(centres)) + b"".join(XYZ.pack(*p) for p in centres)
