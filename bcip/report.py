"""Small, dependency-free views of the scored rows."""
from .codec import BUDGETS, METHODS

LABEL = {"full": "Full field", "regular": "Regular", "random": "Random",
         "mean": "Tile mean", "directed": "Tile maximum", "global": "Global top"}


def index(summary):
    return {(r["method"], r["records"], r["condition"]): r for r in summary}


def tex(summary, symmetric):
    table = index(summary)
    clean = table["directed", 64, "clean"]
    total = table["full", 1024, "clean"]["bytes"]
    numbers = {
        "Cases": clean["n"], "Payload": clean["bytes"], "ReferenceBytes": total,
        "Savings": f'{100 * (1 - clean["bytes"] / total):.1f}',
        "Trials": len(symmetric), "Identical": sum(r["identical_reversed"] for r in symmetric),
        "GridHits": table["regular", 64, "clean"]["hits"], "TileHits": clean["hits"],
        "TopHits": table["global", 64, "clean"]["hits"],
        "NoisyHits": table["directed", 64, "corrupt"]["hits"],
        "FalseHits": table["directed", 64, "corrupt_null"]["false_alarms"],
        "MeanHits": table["mean", 64, "corrupt"]["hits"],
        "MeanFalse": table["mean", 64, "corrupt_null"]["false_alarms"],
        "CleanAlarms": sum(r["false_alarms"] for r in summary if r["condition"] in ("null", "reversed")),
    }
    out = [rf"\newcommand{{\{name}}}{{{value}}}" for name, value in numbers.items()]
    out.append(r"\newcommand{\PilotRows}{%")
    for method in ("full", *METHODS):
        count = 1024 if method == "full" else 64
        a, b, c = [table[method, count, cond] for cond in ("clean", "corrupt", "corrupt_null")]
        row = [LABEL[method], a["bytes"], a["hits"], a["misses"], a["median_mm"] or "--",
               b["hits"], b["misses"], b["median_mm"] or "--", c["false_alarms"]]
        out.append(" & ".join(map(str, row)) + r" \\")
    out.append("}")
    out.append(r"\newcommand{\BudgetRows}{%")
    for method in METHODS:
        row = [LABEL[method]]
        for cond in ("clean", "corrupt", "corrupt_null"):
            key = "false_alarms" if cond == "corrupt_null" else "hits"
            row.extend(table[method, k, cond][key] for k in BUDGETS)
        out.append(" & ".join(map(str, row)) + r" \\")
    out.append("}")
    return "\n".join(out) + "\n"


def figure(summary):
    table = index(summary)
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="990" height="398" '
             'viewBox="0 0 990 398" role="img" aria-labelledby="title description">',
             '<title id="title">Localization at 64 records per method</title>',
             '<desc id="description">Clean hits, corrupted hits and false alarms on corrupted '
             'null cases for each method. Each count is out of 36.</desc>',
             '<rect width="990" height="398" fill="#f7f9fa"/>',
             '<g font-family="system-ui, sans-serif" fill="#17344a">']

    def label(x, y, value, size=16, strong=400):
        parts.append(f'<text x="{x}" y="{y}" font-weight="{strong}" font-size="{size}">{value}</text>')

    label(26, 40, "Can the compressed data locate a small loss?", 24, 700)
    label(26, 69, "64 records per method  /  1,288 bytes  /  36 synthetic cases per condition", 16)
    panels = [("clean", "Clean hits", "#116e72"), ("corrupt", "Perturbed hits", "#355c91"),
              ("corrupt_null", "False alarms", "#b3472e")]
    for col, (cond, name, color) in enumerate(panels):
        x = 181 + 264 * col
        label(x, 112, name, 17, 650)
        for row, method in enumerate(METHODS):
            y = 149 + row * 43
            if not col:
                label(26, y, LABEL[method], 16, 550)
            item = table[method, 64, cond]
            n = item["false_alarms" if col == 2 else "hits"]
            for width, fill in ((180, "#e0e7eb"), (180 * n / item["n"], color)):
                parts.append(f'<rect x="{x}" y="{y-13}" width="{width}" height="15" fill="{fill}"/>')
            label(x + 191, y, n, 16, 650)
    label(26, 371, "A hit falls within 2 mm. False alarms count detections on perturbed pairs with no true loss.", 15)
    return "\n".join(parts + ["</g>", "</svg>", ""])
