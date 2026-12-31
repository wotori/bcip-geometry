"""Reproducible, paired localization and support checks under boundary errors."""
from collections import defaultdict
from math import dist, fsum

from .boundary import displacements, predict
from .challenges import CASES, CONDITIONS, FAMILIES, challenge
from .geometry import extract
from .phantoms import MASK
from .scoring import csv_text
from .sensitivity import DRAWS, PLACEMENTS, STRENGTH, ellipse, observation, perturbation
from .surfaces import SHIFTS


def score(active, estimate, truth, centre):
    """Use the unshifted target only after prediction. Zero mass counts as a miss."""
    target = centre if truth else None
    detected = estimate is not None
    error = dist(estimate, target) if truth and detected else None
    common = len(active & truth)
    return dict(true_x=target[0] if truth else "", true_y=target[1] if truth else "",
                estimated_x=f"{estimate[0]:.9f}" if detected else "",
                estimated_y=f"{estimate[1]:.9f}" if detected else "",
                error_mm=f"{error:.9f}" if error is not None else "",
                true_sites=len(truth), active=len(active), overlap=common,
                dice=f"{2*common/(len(active)+len(truth)):.9f}" if truth else "",
                hit=int(error is not None and error <= 3), abstain=int(not detected),
                false_alarm=int(not truth and detected))


def evaluate(key, before, after, truth, centre):
    for arm, (active, estimate) in predict(before, after).items():
        yield dict(**key, arm=arm, **score(active, estimate, truth, centre))


def run():
    rows, checks = [], []
    for family in FAMILIES:
        for i in range(CASES):
            scene = challenge(family, i)
            before = scene.baseline()
            for shift in SHIFTS:
                key = dict(family=family, case=i, shift=shift)
                visits = {c: scene.followup(c, shift) for c in CONDITIONS}
                same_inputs = visits["weak"] == visits["mimic"]
                same_loss = (displacements(before, visits["null"])[1] ==
                             displacements(before, visits["motion"])[1])
                if not (same_inputs and same_loss):
                    raise ValueError(f"Unmatched negative control at {key}")
                checks.append(dict(**key, weak_mimic_equal=int(same_inputs),
                                   null_motion_loss_equal=int(same_loss)))
                for c, after in visits.items():
                    rows.extend(evaluate(dict(**key, condition=c), before, after,
                                         scene.truth(c), scene.centre))
    return rows, checks


def replay():
    before = extract(observation(0, "null", {})[0], MASK)
    for i in range(len(PLACEMENTS) * DRAWS):
        placement = i // DRAWS
        for c in STRENGTH:
            image, _ = observation(placement, c, perturbation(i))
            truth = ellipse(placement) if c != "null" else frozenset()
            key = dict(family="replay", case=i, shift=0, condition=c)
            yield from evaluate(key, before, extract(image, MASK), truth, PLACEMENTS[placement])


def summarize(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[row["family"], row["shift"], row["condition"], row["arm"]].append(row)
    for (family, shift, condition, arm), group in groups.items():
        dice = [2*r["overlap"]/(r["true_sites"]+r["active"]) for r in group if r["true_sites"]]
        yield dict(family=family, shift=shift, condition=condition, arm=arm, n=len(group),
                   hits=sum(r["hit"] for r in group), abstentions=sum(r["abstain"] for r in group),
                   false_alarms=sum(r["false_alarm"] for r in group),
                   mean_dice=f"{fsum(dice)/len(dice):.9f}" if dice else "")


def decisions(summary):
    cells = {(r["family"], r["shift"], r["condition"], r["arm"]): r for r in summary}
    for family in FAMILIES:
        for shift in SHIFTS:
            def cell(condition, arm="paired"):
                row = cells[family, shift, condition, arm]
                if row["n"] != CASES:
                    raise ValueError("Incomplete decision cell")
                return row

            weak, strong = cell("weak")["hits"], cell("strong")["hits"]
            null, motion = cell("null")["false_alarms"], cell("motion")["false_alarms"]
            dice = cell("weak")["mean_dice"]
            high, raw = cell("weak", "high")["hits"], cell("null", "raw")["false_alarms"]
            checks = dict(weak=weak >= 58, strong=strong >= 58, null=null <= 3,
                          motion=motion <= 3, dice=float(dice) >= .60,
                          vs_high=weak > high, vs_raw=null < raw)
            yield dict(family=family, shift=shift, weak_hits=weak, strong_hits=strong,
                       null_alarms=null, motion_alarms=motion, weak_dice=dice,
                       high_weak_hits=high, raw_null_alarms=raw,
                       passed=int(all(checks.values())),
                       failed=" ".join(name for name, ok in checks.items() if not ok))


def artifacts():
    from .boundary_report import first_table
    rows, checks = run()
    old = list(replay())
    summary = list(summarize(rows + old))
    gates = list(decisions(summary))
    return {"boundary.tex": first_table(summary),
            "robustness.csv": csv_text(rows), "replay.csv": csv_text(old),
            "identities.csv": csv_text(checks), "boundary-summary.csv": csv_text(summary),
            "decisions.csv": csv_text(gates)}
