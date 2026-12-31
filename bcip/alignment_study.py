"""Fresh draws for the locked follow-up after the two failed saddle cells."""
from collections import Counter

from .alignment import predict
from .challenges import CASES, FAMILIES, challenge
from .robustness import score, summarize
from .scoring import csv_text
from .surfaces import SHIFTS

PRIMARY = ("null", "motion", "weak", "strong")
CONDITIONS = (*PRIMARY, "intermediate", "faint", "patch")


def run():
    for family in FAMILIES:
        for i in range(CASES):
            scene = challenge(family, i, followup=True)
            before = scene.baseline()
            for shift in (*SHIFTS, .5):
                for c in CONDITIONS:
                    offset, estimates = predict(before, scene.followup(c, shift))
                    truth = scene.truth(c)
                    for arm, (active, estimate) in estimates.items():
                        used = 0 if arm == "fixed" else offset
                        yield dict(family=family, case=i, shift=shift, condition=c, arm=arm,
                                   offset=used, **score(active, estimate, truth, scene.centre))


def summary(rows):
    counts = Counter((r["family"], r["shift"], r["condition"], r["arm"], r["offset"])
                     for r in rows)
    for r in summarize(rows):
        key = (r["family"], r["shift"], r["condition"], r["arm"])
        yield dict(**r, minus=counts[key + (-1,)], zero=counts[key + (0,)],
                   plus=counts[key + (1,)],
                   exact=counts[key + (r["shift"],)] if r["shift"] in SHIFTS else "")


def decisions(groups):
    data = {(r["family"], r["shift"], r["condition"], r["arm"]): r for r in groups}
    for f in FAMILIES:
        for s in SHIFTS:
            def cell(c, arm="aligned"):
                row = data[f, s, c, arm]
                if row["n"] != CASES:
                    raise ValueError("Incomplete alignment cell")
                return row

            exact = min(cell(c)["exact"] for c in PRIMARY)
            weak, strong = cell("weak")["hits"], cell("strong")["hits"]
            null, motion = cell("null")["false_alarms"], cell("motion")["false_alarms"]
            dice = cell("weak")["mean_dice"]
            fixed_dice = cell("weak", "fixed")["mean_dice"]
            fixed_null = cell("null", "fixed")["false_alarms"]
            checks = dict(weak=weak >= 58, strong=strong >= 58, null=null <= 3,
                          motion=motion <= 3, dice=float(dice) >= .60, offset=exact >= 58)
            if s:
                checks.update(improve=float(dice) > float(fixed_dice), alarms=null <= fixed_null)
            yield dict(family=f, shift=s, min_exact=exact, weak_hits=weak, strong_hits=strong,
                       null_alarms=null, motion_alarms=motion, weak_dice=dice,
                       fixed_weak_dice=fixed_dice, fixed_null_alarms=fixed_null,
                       passed=int(all(checks.values())),
                       failed=" ".join(name for name, ok in checks.items() if not ok))


def artifacts():
    from .boundary_report import figure, followup_tables
    rows = list(run())
    groups = list(summary(rows))
    gates = list(decisions(groups))
    return {"alignment.tex": followup_tables(groups, gates), "alignment.svg": figure(groups),
            "alignment.csv": csv_text(rows), "alignment-summary.csv": csv_text(groups),
            "alignment-decisions.csv": csv_text(gates)}
