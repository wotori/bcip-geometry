# BCIP · Geometry of paired surfaces

**Can a compressed record tell us where a surface changed?** This repository tests Brain Change Intersection Points on synthetic 3D data. It starts from a 2024 master's thesis and builds a new, independently specified experiment. The paper is a working draft.

[Changelog](CHANGELOG.md) · [Spatial hypothesis](docs/recurrence.md) · [Read the paper](paper/main.pdf) · [LaTeX source](paper/main.tex) · [Protocol](docs/protocol.md) · [All scores](results/summary.csv) · [Threshold follow-up](docs/sensitivity.md)

![Localization results at 64 records](results/localization.svg)

At the same 1,288-byte budget the proposed tile maximum localized 36 of 36 clean changes within 2 mm, versus 29 for a regular grid. A simple global ranking also found all 36 with zero error. After eight one-sample boundary errors the tile maximum fell to 3 of 36 and flagged every perturbed negative control. Averaging reached 32 of 36 with zero false alarms in that condition. These results rule out advancing the tile maximum under the original protocol.

### What changes when the threshold doubles?

On a new stepped surface, raising the threshold from 0.25 to 0.50 mm eliminated false alarms in the specified nulls. Tile maximum located all 128 stronger losses but missed 117 of the 128 weaker ones. Every weak hit at the high threshold required an error to coincide with the loss. [Paired switches](results/thresholds.csv) show why aggregate counts alone can mislead. The [full records](results/paired.csv) contain both predictions for each identical payload. [A coherent-error control](results/ambiguity.csv) gives two causes with indistinguishable observations.

## Reproduce the evidence

Use Python 3.9 or newer. The experiment depends only on the standard library. The paper uses Tectonic, a XeTeX-based LaTeX engine, and Make. Tectonic may download TeX packages on first use.

~~~sh
git clone https://github.com/wotori/bcip-geometry.git
cd bcip-geometry
make check
make paper
~~~

Without Make, run the tests and compare the deterministic artifacts from both experiments directly.

~~~sh
python3 -m unittest discover -s tests -v
python3 -m bcip.experiment --check
~~~

- **make check** runs tests, recomputes evidence in memory and fails on a missing or altered file.
- **make results** rebuilds the CSVs, SVG and LaTeX table definitions. Commit intentional changes together with their protocol revision.
- **make paper** regenerates the evidence, then compiles [the PDF](paper/main.pdf). The build uses a fixed date for repeatability.
- **make profile** writes machine-dependent timing and memory readings to build/profile.csv. It excludes measurement and simulates one clean case. Timing is the median of 15 encode-and-decode runs after warmup. Peak Python allocations are measured separately with tracemalloc.

The original run used CPython 3.9.6 on macOS arm64 and Tectonic 0.17.0. Byte identity of PDFs across TeX installations is not assumed.

## Follow one observation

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
