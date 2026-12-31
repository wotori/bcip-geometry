"""One set of numbers for the spatial CSV, repository figure and LaTeX panels."""
from math import fsum

from .spatial import ARMS, GRID, normalized

PANELS = (("recurrent", 0), ("dispersed", 0), ("recurrent", 1), ("coherent", 0))
TITLES = ("Recurrent", "Dispersed", "Recurrent +1 mm", "Both boundaries")
LABELS = dict(C64="C64", C1024="C1024", width="Paired width",
              single="Baseline", mask="Mask")


def heatmap(rows):
    for (condition, shift), title in zip(PANELS, TITLES):
        samples = [normalized(values) for group, dx, values in rows
                   if (group, dx) == (condition, shift)]
        if len(samples) != 64:
            raise ValueError("Missing or repeated map")
        for tile, column in enumerate(zip(*samples)):
            yield dict(panel=title, x=tile // GRID, y=tile % GRID,
                       mean=round(fsum(column) / len(samples), 10))


def colors(cells):
    low, high = (232, 241, 243), (0, 85, 92)
    maximum = max(c["mean"] for c in cells)

    def mix(fraction):
        return "".join(f"{round(a+(b-a)*fraction):02X}" for a, b in zip(low, high))

    return maximum, mix


def svg(cells):
    maximum, mix = colors(cells)
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="1040" height="420" '
             'viewBox="0 0 1040 420" role="img" aria-labelledby="title description">',
             '<title id="title">Can matches locate thinning?</title>',
             '<desc id="description">Mean normalized centroid displacement on the bowl. '
             'Two visible peaks vanish after a one millimetre shift. Moving both '
             'boundaries together gives exactly the same map as thinning.</desc>',
             '<rect width="1040" height="420" fill="#fafbfc"/>',
             '<g font-family="system-ui, sans-serif" fill="#16344a">']

    def label(x, y, value, size=16, strong=400, align="start"):
        parts.append(f'<text x="{x}" y="{y}" text-anchor="{align}" font-weight="{strong}" '
                     f'font-size="{size}">{value}</text>')

    label(32, 38, "Where do intersection centroids move?", 23, 700)
    label(32, 65, "Synthetic bowl  /  mean of 64 normalized maps per panel  /  one square spans 4 × 4 mm")
    for p, title in enumerate(TITLES):
        label(145 + p*250, 103, title, 17, 650, "middle")
    for c in cells:
        x = 33 + TITLES.index(c["panel"]) * 250 + 28*c["x"]
        y = 120 + 28*(7-c["y"])
        fill = mix(c["mean"] / maximum)
        parts.append(f'<rect x="{x}" y="{y}" width="27" height="27" fill="#{fill}"/>')
    label(33, 387, "0%", 14)
    for i in range(50):
        parts.append(f'<rect x="{64+3*i}" y="375" width="3" height="13" fill="#{mix(i/49)}"/>')
    label(222, 387, f"{100 * maximum:.1f}%", 14)
    label(295, 387, "The fourth map matches the first despite having no imposed thinning.", 16, 550)
    return "\n".join(parts + ["</g>", "</svg>", ""])


def tex(summary, controls, pilot, cells):
    idx = {(r["arm"], r["family"], r["shift"]): r for r in summary}
    main = [idx["C64", f, 0] for f in ("folds", "bowl")]
    tests = [r for r in summary if r["arm"] == "C64" and r["shift"]]
    maximum, mix = colors(cells)
    numbers = {
        "UniqueMaps": len({r["pattern"] for r in pilot}),
        "PooledAligned": sum(r["hits"] for r in main),
        "PooledShift": sum(r["hits"] for r in tests),
        "IdenticalOuter": sum(r["same_C64"] for r in controls),
        "PooledCoherent": sum(r["flags_coherent"] for r in main),
        "WidthCoherent": sum(r["flags_coherent"] for r in summary
                             if r["arm"] == "width" and not r["shift"]),
        "MapMaximum": f"{100 * maximum:.1f}",
    }
    out = [rf"\newcommand{{\{key}}}{{{val}}}" for key, val in numbers.items()]
    out.append(r"\newcommand{\SpatialRows}{%")
    for arm in ARMS:
        row = [LABELS[arm]]
        for family in ("folds", "bowl"):
            r = idx[arm, family, 0]
            row.extend((f'{r["concordance"]:.3f}', f'{r["auc"]:.3f}', r["hits"], r["flags_coherent"]))
        out.append(" & ".join(map(str, row)) + r" \\")
    out.append("}")
    out.append(r"\newcommand{\StressRows}{%")
    for family in ("folds", "bowl"):
        for dx in (-1, 1):
            a, b, w = [idx[arm, family, dx] for arm in ("C64", "C1024", "width")]
            row = [family.title(), f"${dx:+d}$", f'{a["concordance"]:.3f}',
                   a["hits"], b["hits"], w["hits"], a["flags_recurrent"], a["flags_error"]]
            out.append(" & ".join(map(str, row)) + r" \\")
    out.append("}")
    out.append(r"\newcommand{\SpatialMaps}{%")
    for i, title in enumerate(TITLES):
        out.append(rf"\node[font=\sffamily\footnotesize] at ({4+10*i},8.9) {{{title}}};")
    for c in cells:
        x, y = TITLES.index(c["panel"]) * 10 + c["x"], c["y"]
        fill = mix(c["mean"] / maximum)
        out.append(rf"\definecolor{{tilecolor}}{{HTML}}{{{fill}}}"
                   rf"\fill[tilecolor] ({x},{y}) rectangle ++(.96,.96);")
    out.append("}")
    return "\n".join(out) + "\n"
