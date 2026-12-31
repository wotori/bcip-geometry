"""Generate deterministic evidence, or check a committed snapshot in memory."""
import argparse
import csv
import io
import statistics
import time
import tracemalloc
from math import dist
from pathlib import Path

from .codec import BUDGETS, METHODS, encode, intersection, localize
from .geometry import compare, extract, mean_point
from .phantoms import CENTRES, CONDITIONS, MASK, case, volumes

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"


def csv_text(rows):
    stream = io.StringIO()
    writer = csv.DictWriter(stream, fieldnames=rows[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue()


def coordinates(point, prefix):
    return {prefix + axis: "" if point is None else f"{point[i]:.6f}"
            for i, axis in enumerate("xyz")}


def controls():
    for family in ("cube", "steps"):
        for pattern in ("left", "right", "scattered"):
            a, b, target = volumes(family, pattern)
            overlap = len(a & b)
            yield dict(shape=family, loss=pattern, before=len(a), after=len(b),
                       common=overlap, dice=f"{2*overlap/(len(a)+len(b)):.9f}",
                       **coordinates(target, "true_"),
                       **coordinates(mean_point(a - b), "recovered_"))


def settings():
    yield "full", len(MASK)
    for count in BUDGETS:
        for method in METHODS:
            yield method, count


def score(target, estimate):
    positive = target is not None
    detected = estimate is not None
    error = dist(target, estimate) if positive and detected else None
    return dict(error_mm="" if error is None else f"{error:.6f}",
                hit=int(error is not None and error <= 2),
                miss=int(positive and not detected),
                false_alarm=int(not positive and detected))


def measure(index, condition):
    before, after, target = case(index, condition)
    a, b = extract(before, MASK), extract(after, MASK)
    return a, b, compare(a, b), target


def run():
    rows, targets, symmetric = [], [], []
    for index in range(len(CENTRES)):
        for condition in CONDITIONS:
            a, b, field, target = measure(index, condition)
            key = dict(case=index, condition=condition)
            targets.append(dict(**key, **coordinates(target, "true_")))
            if condition == "clean":
                for count in BUDGETS:
                    blob = intersection(a, b, count)
                    symmetric.append(dict(case=index, tiles=count, bytes=len(blob),
                                          identical_reversed=int(blob == intersection(b, a, count))))
            for method, count in settings():
                blob = encode(field, method, count, 2910 + index)
                estimate = localize(blob)
                rows.append(dict(**key, method=method, records=count, bytes=len(blob),
                                 **coordinates(estimate, "estimated_"), **score(target, estimate)))
    return rows, targets, symmetric


def summarize(rows):
    for method, count in settings():
        group = [r for r in rows if r["method"] == method and r["records"] == count]
        for condition in CONDITIONS:
            subset = [r for r in group if r["condition"] == condition]
            errors = [float(r["error_mm"]) for r in subset if r["error_mm"] != ""]
            yield dict(method=method, records=count, bytes=subset[0]["bytes"], condition=condition,
                       n=len(subset), hits=sum(r["hit"] for r in subset),
                       misses=sum(r["miss"] for r in subset),
                       median_mm=f"{statistics.median(errors):.3f}" if errors else "",
                       false_alarms=sum(r["false_alarm"] for r in subset))


def profile():
    """Separate measurements avoid mixing machine-dependent values with evidence."""
    field = measure(0, "clean")[2]
    for method, count in settings():
        def trial():
            return localize(encode(field, method, count, 2910))

        trial()
        times = []
        for _ in range(15):
            start = time.perf_counter_ns()
            trial()
            times.append(time.perf_counter_ns() - start)
        tracemalloc.start()
        trial()
        peak = tracemalloc.get_traced_memory()[1]
        tracemalloc.stop()
        yield dict(method=method, records=count, median_us=statistics.median(times) / 1000,
                   peak_python_bytes=peak)


def artifacts():
    from .report import figure, tex
    rows, targets, symmetric = run()
    summary = list(summarize(rows))
    return {"controls.csv": csv_text(list(controls())), "targets.csv": csv_text(targets),
            "phantoms.csv": csv_text(rows), "symmetry.csv": csv_text(symmetric),
            "summary.csv": csv_text(summary), "table.tex": tex(summary, symmetric),
            "localization.svg": figure(summary)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="compare all artifacts byte for byte")
    mode.add_argument("--profile", action="store_true", help="write local timing and memory CSV")
    args = parser.parse_args()
    if args.profile:
        path = ROOT / "build" / "profile.csv"
        path.parent.mkdir(exist_ok=True)
        path.write_text(csv_text(list(profile())), encoding="utf-8")
        print(path)
        return
    if not args.check:
        OUT.mkdir(exist_ok=True)
    stale = []
    for name, value in artifacts().items():
        path = OUT / name
        data = value.encode("utf-8")
        if args.check:
            if not path.is_file() or path.read_bytes() != data:
                stale.append(name)
        else:
            path.write_bytes(data)
    if stale:
        raise SystemExit("Missing or stale evidence: " + ", ".join(stale))
    print("Verified" if args.check else "Generated", "the synthetic pilot in results/")


if __name__ == "__main__":
    main()
