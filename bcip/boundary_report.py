"""Generate manuscript tables and a comparison figure from the frozen cell summaries."""
from math import fsum

from .challenges import CASES, FAMILIES
from .surfaces import SHIFTS

FIRST = {"unsigned": "Unsigned", "outer": "Outer", "raw": "Raw width",
         "high": "High cutoff", "mean": "Local mean", "paired": "Majority"}
FOLLOWUP = {"fixed": "Fixed majority", "aligned": "Aligned majority", "average": "Aligned mean"}
COLORS = ("#607488", "#007267", "#B65230")


def select(groups, arm, c, shifts):
    data = [r for r in groups if r["arm"] == arm and r["condition"] == c
            and r["family"] in FAMILIES and r["shift"] in shifts]
    keys = {(r["family"], r["shift"]) for r in data if r["n"] == CASES}
    expected = {(f, s) for f in FAMILIES for s in shifts}
    if keys != expected or len(data) != len(expected):
        raise ValueError(f"Incomplete or duplicated summary for {arm} {c}")
    return data


def total(groups, arm, c, shifts=SHIFTS):
    field = "false_alarms" if c in ("null", "motion", "patch", "mimic") else "hits"
    return sum(r[field] for r in select(groups, arm, c, shifts))


def dice(groups, arm, shifts):
    data = select(groups, arm, "weak", shifts)
    return f'{fsum(float(r["mean_dice"]) for r in data)/len(data):.3f}'


def macro(name, rows):
    body = "\n".join(" & ".join(map(str, cells)) + r" \\" for cells in rows)
    return r"\newcommand{\%s}{" % name + "\n" + body + "\n}\n"


def first_table(groups):
    rows = []
    for arm, name in FIRST.items():
        events = [total(groups, arm, c) for c in ("weak", "strong", "faint", "point",
                                                 "null", "motion", "patch")]
        rows.append([name, *events, dice(groups, arm, SHIFTS)])
    return macro("BoundaryRows", rows)


def followup_tables(groups, gates):
    rows = []
    for shifts, label in ((SHIFTS, "Integer"), ((.5,), "Half")):
        for arm, name in FOLLOWUP.items():
            events = [total(groups, arm, c, shifts) for c in ("weak", "intermediate", "faint",
                                                             "null", "motion", "patch")]
            rows.append([label, name, *events])
    cells = [[g["family"].capitalize(), f'${g["shift"]:+d}$' if g["shift"] else "0",
              g["min_exact"], g["fixed_null_alarms"], g["null_alarms"],
              f'{float(g["fixed_weak_dice"]):.3f}', f'{float(g["weak_dice"]):.3f}']
             for g in gates]
    return macro("OffsetRows", cells) + macro("AlignmentRows", rows)


def figure(groups):
    """All bars use a common zero to 384 scale. Separate success and error metrics."""
    n = len(SHIFTS)*len(FAMILIES)*CASES
    ink, muted = "#123048", "#435E71"
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="624" '
           'viewBox="0 0 1120 624" role="img" aria-labelledby="title description">',
           '<title id="title">Localizing small losses under boundary errors</title>',
           '<desc id="description">Comparison of majority before and after alignment with '
           'aligned averaging. Each bar gives a count on the same scale. Systematic '
           'bias on a square patch defeats both aligned rules.</desc>',
           '<rect width="1120" height="624" fill="#F7FAFC"/>',
           '<g font-family="Helvetica, Arial, sans-serif">']

    def label(x, y, value, size=17, color=ink, bold=False):
        weight = "bold" if bold else "normal"
        out.append(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" '
                   f'font-weight="{weight}">{value}</text>')

    def bar(x, y, length, color):
        out.append(f'<rect x="{x}" y="{y}" width="{length:.2f}" height="12" rx="2" fill="{color}"/>')

    label(36, 40, "Can a weak change survive boundary errors?", 29, bold=True)
    label(36, 72, f"Paired synthetic surfaces   /   128 examples at three offsets   /   {n} trials per condition", 18, muted)
    for j, name in enumerate(FOLLOWUP.values()):
        x = (36, 290, 565)[j]
        bar(x, 98, 26, COLORS[j])
        label(x+36, 110, name, 18, bold=True)
    for panel, (heading, conditions) in enumerate((
        ("Locations within 3 mm   /   higher is better",
         (("weak", "0.25 mm"), ("intermediate", "0.1875 mm"), ("faint", "0.125 mm"))),
        ("False alarms   /   lower is better",
         (("null", "Noise only"), ("motion", "Common motion"), ("patch", "Biased 3 × 3 patch"))),
    )):
        x = 36 + panel*550
        label(x, 157, heading, 21, bold=True)
        for k, (c, title) in enumerate(conditions):
            y = 191 + k*116
            label(x, y, title, 17, muted, True)
            for j, arm in enumerate(FOLLOWUP):
                count = total(groups, arm, c)
                top = y + 11 + 22*j
                bar(x, top, 415, "#E4ECF0")
                bar(x, top, 415*count/n, COLORS[j])
                label(x+431, top+12, count, 17, COLORS[j], True)
    out.append('<path d="M36 522H1083" stroke="#C1D3D9"/>')
    label(36, 553, "At the 0.125 mm threshold, aligned averaging recovers more locations and triggers more noise alarms.", 18)
    label(36, 584, "A coherent outer-boundary error can look exactly like a true loss. These are geometry tests on simulated data.", 17, muted)
    return "\n".join(out + ["</g>", "</svg>", ""])
