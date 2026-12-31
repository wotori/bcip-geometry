"""Paired, exploratory sensitivity study. See docs/sensitivity.md."""
from itertools import product
from random import Random

from .codec import METHODS, encode, localize
from .scoring import coordinates, csv_text, score
from .geometry import compare, extract, mean_point
from .phantoms import MASK, SITES, profile
from .report import LABEL

PLACEMENTS = tuple(product((6, 12, 19, 25), repeat=2))
DRAWS = 8
STRENGTH = {"null": 0, "weak": 1, "strong": 2}
SELECTORS = ("full", *METHODS)


def bowl(x, y):
    return 3 + ((2*x - 31)**2 + (2*y - 31)**2) // 320


def ellipse(placement):
    cx, cy = PLACEMENTS[placement]
    return frozenset((x, y) for x, y in SITES if 4*(x-cx)**2 + 9*(y-cy)**2 <= 36)


def perturbation(i):
    rng = Random(52000 + i)
    sites = sorted(SITES, key=lambda _: rng.random())
    return {s: 1 if n < 8 else -1 for n, s in enumerate(sites[:16])}


def observation(placement, strength, errors):
    sites = ellipse(placement)
    volume = {}
    for x, y in SITES:
        loss = STRENGTH[strength] if (x, y) in sites else 0
        volume[x, y] = profile(bowl(x, y), 12 - loss - errors.get((x, y), 0))
    target = None
    if strength != "null":
        target = mean_point((x, y, bowl(x, y) / 4) for x, y in sorted(sites))
    return volume, target


def ambiguity():
    """Different latent causes, equal measured images. No random perturbations."""
    for p in range(len(PLACEMENTS)):
        true_loss, positive = observation(p, "weak", {})
        false_loss, negative = observation(p, "null", dict.fromkeys(ellipse(p), 1))
        yield dict(placement=p, true_loss=int(positive is not None),
                   actual_loss_in_artifact=int(negative is not None),
                   identical_profiles=int(true_loss == false_loss))


def paired():
    reference = extract(observation(0, "null", {})[0], MASK)
    for i in range(len(PLACEMENTS) * DRAWS):
        placement, draw = divmod(i, DRAWS)
        errors = perturbation(i)
        overlap = sum(errors.get(s) == 1 for s in ellipse(placement))
        for strength in STRENGTH:
            image, target = observation(placement, strength, errors)
            field = compare(reference, extract(image, MASK))
            for method in SELECTORS:
                count = len(field) if method == "full" else 64
                payload = encode(field, method, count, 61000 + i)
                row = dict(placement=placement, draw=draw, strength=strength,
                           method=method, bytes=len(payload), inward_overlap=overlap)
                # The two decoders receive the same payload. Score only after both predictions.
                estimates = (localize(payload, .25), localize(payload, .50))
                row.update(coordinates(target, "true_"))
                for prefix, estimate in zip(("low_", "high_"), estimates):
                    row.update(coordinates(estimate, prefix))
                    row.update({prefix + k: v for k, v in score(target, estimate).items()})
                outcome = "false_alarm" if target is None else "hit"
                row["switch"] = row["high_" + outcome] - row["low_" + outcome]
                yield row


def summary(rows):
    for method in SELECTORS:
        for strength in STRENGTH:
            pairs = [r for r in rows if r["strength"] == strength and r["method"] == method]
            event = "false_alarm" if strength == "null" else "hit"
            yield dict(method=method, strength=strength, n=len(pairs), event=event,
                       low=sum(r["low_" + event] for r in pairs),
                       high=sum(r["high_" + event] for r in pairs),
                       low_misses=sum(r["low_miss"] for r in pairs),
                       high_misses=sum(r["high_miss"] for r in pairs),
                       lost=sum(r["switch"] == -1 for r in pairs),
                       gained=sum(r["switch"] == 1 for r in pairs))


def table_tex(groups, identical):
    data = {(r["method"], r["strength"]): r for r in groups}
    out = [r"\newcommand{\PairCount}{" + str(groups[0]["n"]) + "}",
           r"\newcommand{\SameProfiles}{" + str(identical) + "}",
           r"\newcommand{\ThresholdRows}{%"]
    for method in SELECTORS:
        fields = [LABEL[method]]
        for strength in ("weak", "strong", "null"):
            r = data[method, strength]
            fields += [r["low"], r["high"]]
        out.append(" & ".join(map(str, fields)) + r" \\")
    out.append("}")
    out.append(r"\newcommand{\SwitchRows}{%")
    for method in SELECTORS:
        fields = [LABEL[method]]
        for strength in ("weak", "strong"):
            r = data[method, strength]
            fields += [r["lost"], r["gained"], r["low_misses"], r["high_misses"]]
        out.append(" & ".join(map(str, fields)) + r" \\")
    out.append("}")
    return "\n".join(out) + "\n"


def artifacts():
    rows = list(paired())
    groups = list(summary(rows))
    coherent = list(ambiguity())
    identical = sum(r["identical_profiles"] for r in coherent)
    return {"paired.csv": csv_text(rows), "thresholds.csv": csv_text(groups),
            "ambiguity.csv": csv_text(coherent), "thresholds.tex": table_tex(groups, identical)}
