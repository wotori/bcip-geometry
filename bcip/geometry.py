"""Extract and compare idealized columns in a shared physical coordinate frame."""
from math import dist, fsum, isfinite
from typing import NamedTuple

Point = tuple[float, float, float]
Site = tuple[int, int]
Profile = tuple[int, ...]
PARCELS = ("lh.parsopercularis", "lh.parstriangularis")


def require_parcel(label: str) -> str:
    """Name guard for a future surface adapter. No atlas file is loaded."""
    if label not in PARCELS:
        raise ValueError("Expected a supported left Desikan-Killiany parcel name")
    return label


class Bounds(NamedTuple):
    inner: Point
    outer: Point

    @property
    def thickness(self) -> float:
        return dist(self.inner, self.outer)


class Record(NamedTuple):
    x: float
    y: float
    z: float
    before: float
    after: float

    @property
    def delta(self) -> float:
        return self.after - self.before


def mean_point(points) -> Point:
    points = tuple(points)
    if not points:
        raise ValueError("No sites")
    return tuple(fsum(axis) / len(points) for axis in zip(*points))


def extract(image: dict[Site, Profile], roi: frozenset[Site],
            spacing: Point = (1, 1, .25)) -> dict[Site, Bounds]:
    """Estimate two interfaces per column from intensities, in millimetres.

    The first z sample is centred half a step above zero. Intensities decrease
    from white to grey to exterior. This deliberately fails on ambiguous input.
    """
    if not roi or not roi.issubset(image):
        raise ValueError("The mask must select complete columns")
    dx, dy, dz = spacing
    if not all(isfinite(d) and d > 0 for d in spacing):
        raise ValueError("Expected positive finite spacing")
    result = {}
    for i, j in sorted(roi):
        column = image[i, j]
        if not all(isfinite(v) for v in column):
            raise ValueError("Non-finite intensity")
        classes = tuple(2 if v >= 80 else 1 if v >= 30 else 0 for v in column)
        if set(classes) != {0, 1, 2} or any(a < b for a, b in zip(classes, classes[1:])):
            raise ValueError("Expected one complete white-grey-exterior profile")
        result[i, j] = Bounds((i * dx, j * dy, classes.index(1) * dz),
                              (i * dx, j * dy, classes.index(0) * dz))
    return result


def compare(first: dict[Site, Bounds], second: dict[Site, Bounds]) -> dict[Site, Record]:
    """Require known correspondence and a stationary inner interface."""
    if not first or first.keys() != second.keys():
        raise ValueError("Missing or unequal support")
    rows = {}
    for site, a in first.items():
        b = second[site]
        if not dist(a.inner, b.inner) <= 1e-8:
            raise ValueError("Unaligned inner surfaces")
        rows[site] = Record(*a.inner, a.thickness, b.thickness)
    return rows
