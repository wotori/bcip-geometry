"""Common scoring and tabulation for both experiments."""
import csv
import io
from math import dist


def csv_text(rows):
    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue()


def coordinates(point, prefix):
    return {prefix + axis: "" if point is None else f"{point[i]:.6f}"
            for i, axis in enumerate("xyz")}


def score(target, estimate):
    positive = target is not None
    detected = estimate is not None
    error = dist(target, estimate) if positive and detected else None
    return dict(error_mm="" if error is None else f"{error:.6f}",
                hit=int(error is not None and error <= 2),
                miss=int(positive and not detected),
                false_alarm=int(not positive and detected))
