"""Generate and score the fixed spatial recurrence experiment (protocol 0.3)."""
from itertools import product
from math import dist

from .codec import intersection
from .geometry import extract
from .phantoms import CENTRES, MASK, case
from .recurrence_report import heatmap, svg, tex
from .scoring import csv_text
from .spatial import ARMS, BINS, fit, locate, locations, observe
from .surfaces import FAMILIES, GROUPS, PAIRS, SHIFTS, surface


def pilot_check():
    """Previously explored pilot. Equivalence classes ignore ordering and z."""
    ids = {}
    for i in range(len(CENTRES)):
        first, second, _ = case(i, "clean")
        a, b = extract(first, MASK), extract(second, MASK)

        def pattern(x, y):
            return frozenset(locations(intersection(x, y, BINS), BINS).values())

        xy = pattern(a, b)
        yield dict(case=i, distinct_sites=len(xy), pattern=ids.setdefault(xy, len(ids)),
                   differs_from_null=int(xy != pattern(a, a)),
                   same_reversed=int(xy == pattern(b, a)))


def train():
    development = []
    for i in range(PAIRS):
        scene = surface("wave", i)
        first = scene.visit()
        development.append(tuple(observe(first, scene.visit(g))[0] for g in GROUPS))
    return {arm: fit((left[arm], right[arm]) for left, right in development)
            for arm in ARMS}


def templates(models):
    for arm, model in models.items():
        for k, weight in enumerate(model.weights):
            yield dict(arm=arm, tile=k, weight=repr(weight), threshold=model.threshold)


def predict(models, maps, scene, i, condition, shift):
    for arm, model in models.items():
        score = model.score(maps[arm])
        estimate = locate(maps[arm])
        target = scene.target(condition)
        error = dist(estimate, target) if estimate and target else None
        yield dict(family=scene.family, pair=i, shift=shift, condition=condition,
                   arm=arm, score=score, flag=int(score > model.threshold),
                   estimate_x="" if not estimate else f"{estimate[0]:.9f}",
                   estimate_y="" if not estimate else f"{estimate[1]:.9f}",
                   true_x="" if not target else target[0], true_y="" if not target else target[1],
                   error_mm="" if error is None else f"{error:.9f}",
                   hit="" if not target else int(error is not None and error <= 3),
                   abstain=int(estimate is None))


def evaluate(models):
    rows, controls, panels = [], [], []
    for family, i in product(FAMILIES[1:], range(PAIRS)):
        scene = surface(family, i)
        before = scene.visit()
        reference = {}
        for shift in SHIFTS:
            for condition in (*GROUPS, "error"):
                maps, blobs = observe(before, scene.visit(condition, shift))
                rows.extend(predict(models, maps, scene, i, condition, shift))
                if family == "bowl":
                    panels.append((condition, shift, maps["C64"]))
                if shift == 0 and condition == "recurrent":
                    reference = blobs
        maps, displaced = observe(before, scene.visit("coherent"))
        rows.extend(predict(models, maps, scene, i, "coherent", 0))
        if family == "bowl":
            panels.append(("coherent", 0, maps["C64"]))
        controls.append(dict(family=family, pair=i,
                             same_C64=int(reference["C64"] == displaced["C64"]),
                             same_C1024=int(reference["C1024"] == displaced["C1024"])))
    return rows, controls, list(heatmap(panels))


def wins(left, right):
    return int(left > right) + .5 * int(left == right)


def summarize(rows):
    by_key = {(r["family"], r["shift"], r["arm"], r["condition"], r["pair"]): r
              for r in rows}
    if len(by_key) != len(rows):
        raise ValueError("Duplicate trial")
    for family, shift, arm in product(FAMILIES[1:], SHIFTS, ARMS):
        def group(name):
            return [by_key[family, shift, arm, name, i] for i in range(PAIRS)]

        def flags(name):
            return sum(r["flag"] for r in group(name))

        a, b = map(group, GROUPS)
        paired = [wins(x["score"], y["score"]) for x, y in zip(a, b)]
        auc = sum(wins(x["score"], y["score"]) for x, y in product(a, b)) / PAIRS**2
        hits = sum(r["hit"] for r in a+b)
        concordance = sum(paired) / PAIRS
        yield dict(family=family, shift=shift, arm=arm, n_pairs=PAIRS,
                   wins=paired.count(1), ties=paired.count(.5), losses=paired.count(0),
                   concordance=concordance, auc=auc, hits_recurrent=sum(r["hit"] for r in a),
                   hits_dispersed=sum(r["hit"] for r in b), hits=hits,
                   abstentions=sum(r["abstain"] for r in a+b),
                   flags_recurrent=flags("recurrent"), flags_dispersed=flags("dispersed"),
                   flags_error=flags("error"), flags_coherent=flags("coherent") if not shift else "",
                   meets_both=int(concordance >= .75 and hits >= 96))


def artifacts():
    models = train()
    trials, controls, cells = evaluate(models)
    summary = list(summarize(trials))
    pilot = list(pilot_check())
    return {"uniqueness.csv": csv_text(pilot), "weights.csv": csv_text(list(templates(models))),
            "recurrence.csv": csv_text(trials), "recurrence_summary.csv": csv_text(summary),
            "displacement.csv": csv_text(controls), "maps.csv": csv_text(cells),
            "recurrence.svg": svg(cells), "recurrence.tex": tex(summary, controls, pilot, cells)}
