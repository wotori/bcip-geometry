# BCIP · Geometry of paired surfaces

**Can two surfaces reveal a recurring location of change?** Brain Change Intersection Points (BCIP) is a research question from a 2024 master's thesis. Here we test it on synthetic data with known changes. We compare unsigned intersection coordinates with measurements of both boundaries.

[Read the paper](paper/main.pdf) · [LaTeX source](paper/main.tex) · [Changelog](CHANGELOG.md) · [Hypothesis](docs/recurrence.md) · [Roadmap](ROADMAP.md)

## 0.4 · Can we keep a weak change and reject boundary errors?

Measure the separation of both boundaries at each visit. Count a local change when at least five of nine neighbouring columns lose more than 0.125 mm. This directed version of BCIP is equivalent to thresholding a median of width differences. It needs both measured surfaces. The old unsigned point stream alone cannot recover the sign.

**First attempt.** We found all 384 simulated 0.25 mm discs within 3 mm in the plane, yet [two of six conditions failed](results/decisions.csv). A lateral shift raised false alarms on the steeper width field. We kept that result and specified [a second experiment](docs/alignment-protocol.md) using fresh examples.

![Boundary errors and location hits by method on fresh examples](results/alignment.svg)

**Follow-up.** Estimating the horizontal offset from the inner surface lowered false alarms on noisy controls from 13 to 0 in 384 trials. For shifted 0.25 mm losses, mean Dice of the predicted region increased from 0.623 to 0.840. Each of 128 synthetic examples was tested at three offsets. These are repeated measurements.

**Limit.** At 0.125 mm, aligned averaging found more locations and raised more false alarms. A coherent 3 × 3 error passed both aligned rules in every integer trial. A bias identical to thinning cannot be identified from the same boundary measurements.

[How the rule works](docs/robustness.md) · [Initial design](docs/robustness-protocol.md) · [Six-arm results](results/boundary-summary.csv) · [Follow-up decisions](results/alignment-decisions.csv) · [Case data](results/alignment.csv)

## 0.3 · Where a change occurs and what caused it

![Mean maps in the synthetic recurrence experiment](results/recurrence.svg)

We imposed recurring or dispersed locations, holding loss size and background errors constant within a pair. The model learned a spatial template on one surface family and was evaluated on two others. No participants or diagnostic labels were involved.

| Held-out surface | Aligned hits | Hits at −1 mm | Hits at +1 mm | Flags on displacement without thinning |
|---|---:|---:|---:|---:|
| Folds | 128/128 | 51/128 | 35/128 | 59/64 |
| Bowl | 128/128 | 1/128 | 1/128 | 58/64 |

Each hit is a location within 3 mm in the plane, estimated from up to 64 intersection centroids. Changes in the common surface height cancel when aligned. A 1 mm residual shift breaks that simplification. Moving both boundaries together produced exactly the same outer intersection stream as thinning in all 128 comparisons. **The spatial signal survived alignment under ideal conditions. Its cause could not be inferred from outer matches alone.**

[Locked protocol](docs/recurrence-protocol.md) · [How to read the evidence](docs/reading-results.md) · [Five-arm comparison](results/recurrence_summary.csv) · [Case-level results](results/recurrence.csv)

## 0.1–0.2 · What survives point selection?

[Pilot protocol](docs/protocol.md) · [Pilot scores](results/summary.csv) · [Threshold follow-up](docs/sensitivity.md)

![Localization results at 64 records](results/localization.svg)

At the same 1,288-byte budget the proposed tile maximum localized 36 of 36 clean changes within 2 mm, versus 29 for a regular grid. A simple global ranking also found all 36 with zero error. After eight one-sample boundary errors the tile maximum fell to 3 of 36 and flagged every perturbed negative control. Averaging reached 32 of 36 with zero false alarms in that condition. These results rule out advancing the tile maximum under the original protocol.

### What changes when the threshold doubles?

On a new stepped surface, raising the threshold from 0.25 to 0.50 mm eliminated false alarms in the specified nulls. Tile maximum located all 128 stronger losses but missed 117 of the 128 weaker ones. Every weak hit at the high threshold required an error to coincide with the loss. [Paired switches](results/thresholds.csv) show why aggregate counts alone can mislead. The [full records](results/paired.csv) contain both predictions for each identical payload. [A coherent-error control](results/ambiguity.csv) gives two causes with indistinguishable observations.

## Automatic PDF build

[Paper PDF in GitHub Actions](https://github.com/wotori/bcip-geometry/actions/workflows/paper.yml) runs on pushes to main and pull requests. Select **Run workflow** to rebuild a branch manually. Open a successful run and download **BCIP-paper.pdf** under **Artifacts** while signed in to GitHub. The checked-in paper is a separate snapshot. The workflow has read-only repository access and never commits files.

Each build moves the existing PDF aside, runs **make paper** and checks that regenerating the tracked results leaves them unchanged. A missing PDF, failed test, typesetting error or difference in the evidence stops upload. The workflow pins Tectonic 0.17.0 and Python 3.9.25 to match the original experiment series. In local checks, Python 3.12 changed some C64 location estimates and weights without changing the tables. Use Python 3.9 for byte-level comparison with the historical results.

## Reproduce the evidence

Use Python 3.9 or newer. The experiments depend only on the standard library. The paper uses Tectonic, a XeTeX-based LaTeX engine, and Make. Tectonic may download TeX packages on first use.

~~~sh
git clone https://github.com/wotori/bcip-geometry.git
cd bcip-geometry
make check
make paper
~~~

Without Make, run the tests and compare the deterministic artifacts from all experiments directly.

~~~sh
python3 -m unittest discover -s tests -v
python3 -m bcip.experiment --check
~~~

- **make check** runs tests, recomputes evidence in memory and fails on a missing or altered file.
- **make results** rebuilds the CSVs, SVGs and LaTeX table definitions. Commit intentional changes together with their protocol revision.
- **make paper** regenerates the evidence, then compiles [the PDF](paper/main.pdf). The build uses a fixed date for repeatability.
- **make storage** prints the exploratory lossless comparison. See [the reference output](results/storage-reference.csv) for the zlib version.
- **make profile** writes machine-dependent timing and memory readings to build/profile.csv. It excludes measurement and simulates one clean case. Timing is the median of 15 encode-and-decode runs after warmup. Peak Python allocations are measured separately with tracemalloc.

The original run used CPython 3.9.6 on macOS arm64 and Tectonic 0.17.0. Byte identity of PDFs across TeX installations is not assumed.

## Follow one observation from the signed pilot

1. [Generate two images](bcip/phantoms.py) with a known local change. Only the scorer receives [the target](results/targets.csv).
2. [Measure the two interfaces](bcip/geometry.py) inside the same search mask at both visits. The interfaces come from each visit's signal.
3. [Encode the paired field and decode only the stored bytes](bcip/codec.py). All methods store the same fields.
4. [Score every prediction](bcip/experiment.py). Join [predictions](results/phantoms.csv) to targets by case and condition. The paper uses [computed table rows](results/table.tex).
5. Inspect the [equal-overlap counterexample](results/controls.csv) and [visit-order check](results/symmetry.csv). A symmetric representation loses the sign of a change even when its location is visible.

## Design and next steps

- [BCIP specification and limits of the two proofs](docs/bcip-spec.md)
- [Anatomical assumptions and exclusions](docs/atlas-audit.md)
- [Related work and primary sources](docs/related-work.md)
- [Research status and next experiments](ROADMAP.md)

## Scope

All inputs here are generated from equations. No human scans, atlas files, patient-level measurements or thesis archive are needed. The synthetic widths are distances along known columns. This project has no validated diagnostic or prognostic use. Keep any future individual imaging data outside the repository.
