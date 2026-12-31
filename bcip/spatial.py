"""Read unsigned intersection locations with a fixed, public reference lattice."""
from dataclasses import dataclass
from math import dist, fsum, isfinite, isqrt

from .codec import HEADER, XYZ, intersection, tiles
from .phantoms import SIDE, SITES

ARMS = ("C64", "C1024", "width", "single", "mask")
GRID = 8
BINS = GRID**2
TILE = SIDE // GRID
BLOCKS = tuple(tiles(SITES, BINS))
CENTRES = tuple((block[0][0] + 1.5, block[0][1] + 1.5) for block in BLOCKS)
WINDOWS = tuple((k, k+1, k+GRID, k+GRID+1)
                for k in range(BINS) if k % GRID < GRID-1 and k // GRID < GRID-1)
Map = tuple[float, ...]


def locations(blob: bytes, capacity: int):
    """Recover a set of tile assignments from x,y only. No stream order or z feature."""
    if len(blob) < HEADER.size or capacity not in (BINS, len(SITES)):
        raise ValueError("Unsupported grid or header")
    magic, n = HEADER.unpack_from(blob)
    if magic != b"INT1" or n > capacity or len(blob) != HEADER.size + XYZ.size * n:
        raise ValueError("Expected complete unsigned centroids")
    side = isqrt(capacity)
    step = SIDE // side
    by_bin = {}
    for x, y, z in XYZ.iter_unpack(memoryview(blob)[HEADER.size:]):
        if not (0 <= x < SIDE and 0 <= y < SIDE and isfinite(z)):
            raise ValueError("Outside lattice")
        i, j = int(x) // step, int(y) // step
        k = i * side + j
        if k in by_bin or x > (i+1)*step-1 or y > (j+1)*step-1:
            raise ValueError("Invalid centroid or duplicate bin")
        by_bin[k] = (x, y)
    return by_bin


def overlap_feature(blob: bytes, capacity: int) -> Map:
    by_bin = locations(blob, capacity)
    if capacity == BINS:
        half_diagonal = ((TILE - 1)**2 / 2)**.5
        return tuple(dist(by_bin[i], centre) / half_diagonal if i in by_bin else 1.
                     for i, centre in enumerate(CENTRES))
    return tuple(sum(x * SIDE + y not in by_bin for x, y in block) / len(block)
                 for block in BLOCKS)


def observe(before, after):
    """Different information budgets. Each intersection decoder sees only its blob."""
    blobs = {name: intersection(before, after, k)
             for name, k in (("C64", BINS), ("C1024", len(SITES)))}
    maps = {"C64": overlap_feature(blobs["C64"], BINS),
            "C1024": overlap_feature(blobs["C1024"], len(SITES))}
    # These are observed column widths. Inner anchors can move under the stress tests.
    maps["width"] = tuple(sum(before[s].thickness - after[s].thickness >= .25
                              for s in block) / len(block) for block in BLOCKS)
    maps["single"] = tuple(fsum(before[s].thickness for s in block) / len(block)
                           for block in BLOCKS)
    maps["mask"] = (0.,) * BINS
    return maps, blobs


def normalized(values: Map) -> Map:
    if len(values) != BINS or any(not isfinite(v) or v < 0 for v in values):
        raise ValueError("Expected a complete nonnegative spatial feature map")
    total = fsum(values)
    return tuple(v / total for v in values) if total else values


def locate(values: Map):
    """Spatial decoder without access to templates, placement rules or targets."""
    values = normalized(values)
    if not any(values):
        return None

    def mass(window):
        return fsum(values[i] for i in window)

    best = max(WINDOWS, key=mass)
    total = mass(best)
    return tuple(fsum(CENTRES[i][axis] * values[i] for i in best) / total for axis in (0, 1))


def dot(weights, values):
    return round(fsum(w*v for w, v in zip(weights, values)), 12)


@dataclass(frozen=True)
class Template:
    weights: Map
    threshold: float

    def score(self, values):
        return dot(self.weights, normalized(values))


def fit(pairs) -> Template:
    """Learn a contrast of normalized group means and calibrate using development only."""
    a, b = zip(*[(normalized(left), normalized(right)) for left, right in pairs])
    if len(a) != 64:
        raise ValueError("Protocol requires 64 development pairs")
    weights = tuple((fsum(x)-fsum(y)) / len(a) for x, y in zip(zip(*a), zip(*b)))
    threshold = sorted(dot(weights, row) for row in b)[60]
    return Template(weights, threshold)
