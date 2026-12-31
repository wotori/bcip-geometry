# Research changelog

Entries follow research decisions. For each iteration keep the question, protocol, results including failures, and next decision. Links pin the historical versions where relevant. These are working drafts.

## 0.4 · 2026-12-31 · Boundary errors and weak losses

- **Question.** Can we keep a weak local change while suppressing isolated boundary errors and motion of both surfaces? The [protocol](docs/robustness-protocol.md) fixes the rule, comparators, two new geometries, stress cases and decision before evaluation.
- **Design.** Keep the spatial locations of directed mismatches after aligning inner endpoints within each column. Compare local majority with simple averaging, higher thresholds and outer-only rules. Include a systematic measurement bias indistinguishable from thinning.

### Outcome of [the first boundary protocol](https://github.com/wotori/bcip-geometry/commit/7318909)

- Paired majority localized 384/384 weak discs across repeated shifts. Raw width flagged 384/384 nulls, mean 110/384 and paired majority 10/384. At 0.125 mm the mean localized 207/384 against 167/384 for majority. Neither reliably suppressed coherent bias.
- **Decision.** Four of six [cells passed](results/decisions.csv). The shifted saddle failed twice. It yielded 6 and 4 alarms per 64 nulls, repeated under common motion, and weak Dice was 0.585 for the negative shift. All ten null alarms were small, with one to three active centres. The original decision stands.
- [Trial scores](results/robustness.csv) · [All arms](results/boundary-summary.csv) · [Exact identities](results/identities.csv) · [0.2 replay](results/replay.csv)

### Follow-up on the two failures

- Locked a [separate alignment protocol](docs/alignment-protocol.md) with fresh random draws. Estimate an integer horizontal offset from inner endpoints. Compare the same majority rule with and without that estimate and with aligned averaging. Add a half-step and an intermediate loss.

- **Outcome of [the follow-up](https://github.com/wotori/bcip-geometry/commit/dbb5672).** All six [integer shift cells](results/alignment-decisions.csv) passed. Among 128 new base examples at three offsets, both fixed and aligned majority localized 384/384 weak discs. Null alarms fell from 13 to 0. Across the two nonzero shifts mean weak Dice increased from 0.623 to 0.840.
- **Trade-off.** At 0.1875 mm aligned majority localized 376/384. At 0.125 mm it localized 139/384 against 234/384 for aligned averaging, which raised 7 null alarms. The 3 × 3 bias triggered both aligned rules in every integer trial. Retain both comparators and test coherent errors next.
- [Trial scores](results/alignment.csv) · [All offsets and conditions](results/alignment-summary.csv)

### Working paper 0.4

- [Read the paper](paper/main.pdf) · [LaTeX](paper/robustness.tex) · [Figure and generated tables](https://github.com/wotori/bcip-geometry/commit/c42b2df)
- Sections 10–11 report both decisions, including the failed saddle cells. Figure 4 shows how local voting changes the extent of both true loss and bias. Tables 7–9 distinguish recovery of a location from support agreement and alarms on controls.

## 0.3 · 2026-12-31 · Spatial recurrence

- Restored the question behind the 2024 thesis. Could the spatial arrangement of intersections recur across individuals beyond what is expected from amount of change alone? The clinical hypothesis remains open. See [the rationale](docs/recurrence.md).
- Separated unsigned localization, sign and cross-surface recurrence. Reversing two visits preserves symmetric intersection data. This prevents sign recovery in general but does not imply a loss of spatial information.
- **Exploratory observations before this protocol.** All 36 clean pilot positions gave different unordered sets of 64 centroid pairs in x and y. This is a uniqueness count on one grid. There was no held-out decoding. Byte shuffling plus lossless compression also reduced raw storage of the full pilot field. Raw record counts alone cannot establish a storage advantage against compressed alternatives.
- Locked a [new synthetic protocol](docs/recurrence-protocol.md) before generating its evaluation cases. The new comparison uses no patients and trains no clinical classifier.

### Outcome of [the locked design](https://github.com/wotori/bcip-geometry/commit/ed5917b)

- On aligned surfaces, C64 scored the recurrent case higher in 62/64 folds pairs and 59/64 bowl pairs. All other pairs had coincident placements and tied. It localized 128/128 sites per family within 3 mm in the plane. The common baseline height cancels from the matching rule. This is a positive control for an imposed pattern.
- A residual shift of −1 or +1 mm reduced C64 hits to 51 and 35 on folds and to 1 and 1 on bowl (each out of 128). All four shifted settings failed the localization criterion. Neither the mask nor the single baseline visit ranked paired examples above chance.
- Moving both boundaries together produced exactly the same outer intersection stream as thinning in all 128 controls. C64 flagged 117 of those 128 controls, versus 1 for the paired-width comparator. These flags indicate resemblance to a recurrent pattern, not a medical event.
- **Decision.** The aligned test passed. The robustness criteria failed. Keep the spatial question and require boundary-specific information and alignment checks before interpreting an overlap as thinning.
- [Trial scores](results/recurrence.csv) · [Summary](results/recurrence_summary.csv) · [Coherent control](results/displacement.csv) · [Pilot uniqueness](results/uniqueness.csv) · [Exploratory storage](results/storage-reference.csv)

### Working paper 0.3

- [Read the paper](https://github.com/wotori/bcip-geometry/blob/2202568/paper/main.pdf) · [LaTeX](https://github.com/wotori/bcip-geometry/blob/2202568/paper/main.tex) · [Maps and tables](https://github.com/wotori/bcip-geometry/commit/7542556)
- Sections 8–9 revisit intersection coordinates directly. Figure 3 and Tables 5–6 use the same generated data as the repository figure. Section 10 gives limits on anatomical interpretation and conditions for a later imaging study.

## 0.2 · 2026-12-31 · Decoder threshold

[Design](https://github.com/wotori/bcip-geometry/commit/a346aae) · [Code and data](https://github.com/wotori/bcip-geometry/commit/95e0582) · [Draft](https://github.com/wotori/bcip-geometry/blob/af06346/paper/main.pdf)

Raising the threshold removed all false alarms under the simulated error bound. Tile maximum missed 117 of 128 weak changes. Every weak hit at the high threshold required an overlapping error. Aggregate improvement alone was a poor decision rule.

## 0.1 · 2026-12-31 · Signed localization

[Design](https://github.com/wotori/bcip-geometry/commit/7d2b74a) · [Code and data](https://github.com/wotori/bcip-geometry/commit/789363e) · [Draft](https://github.com/wotori/bcip-geometry/blob/c52a9fa/paper/main.pdf)

At 64 records tile maximum localized 36/36 clean losses and 3/36 perturbed losses. Tile mean localized 32/36 perturbed losses. The candidate failed the false-alarm criterion. The unsigned intersection stream was tested for reversal symmetry only.
