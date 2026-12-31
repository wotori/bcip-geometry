# Research status · 31 December 2026

The status below tracks evidence in this repository. A successful software check does not imply the measurement is reliable on MRI.

## Reproduced

- [x] Define a [pilot and stopping rules](docs/protocol.md) before the localization grid.
- [x] Specify the [unsigned control and directed extension](docs/bcip-spec.md) independently of a trained model.
- [x] Verify two different width fields under one search mask and reject missing boundaries.
- [x] Construct equal-Dice voxel examples and prove a worst-case localization bound.
- [x] Test visit reversal, known rigid inverse, anisotropic spacing and physical contraction.
- [x] Compare five encoders and a full-field reference, reporting bytes, errors, misses and false alarms.
- [x] Evaluate new geometry and paired threshold changes under a [follow-up protocol](docs/sensitivity.md).
- [x] Generate paper tables and the repository figure from deterministic predictions.
- [x] Revisit the original overlap-only hypothesis with a [matched placement experiment](docs/recurrence-protocol.md). Test shifts, mask and baseline controls, and coherent displacement. The robustness criteria failed.
- [x] Compare raw record sizes with [lossless compression](docs/reading-results.md) on the first two synthetic studies.
- [x] Test [both boundaries with local voting](docs/robustness-protocol.md) against unsigned overlap, unfiltered width, a high cutoff and local averaging. Two shifted cells failed.
- [x] [Estimate horizontal shifts](docs/alignment-protocol.md) on new draws. All six integer cells passed. Coherent error and very faint loss remain unresolved. See [decision and limits](docs/robustness.md).

## Next decision after 0.4

The estimated offset improved spatial agreement and reduced false alarms at 0.25 mm. On the faintest discs, averaging localized more changes while raising more alarms. Compare both rules at matched false-alarm rates before choosing a preferred measurement. Keep the 0.4 protocols intact. A model seeing the same biased endpoints cannot resolve the exact mimic case. Test which independent observation could disambiguate it.

## Open scientific questions

1. **Detection at fixed error rates.** Vary depth, extent and spatial correlation of errors independently. Choose thresholds using development cases only. Compare full sensitivity curves on untouched families and include uncertainty estimates grouped by base example.
2. **Spatial validity.** Test local deformations, variable normals and sampling, fractional offsets in both axes, low-texture regions and multiple defects. Require alignment checks, support overlap and extent in addition to centre location. Simulate independent repeat measurements to evaluate sensitivity to coherent bias.
3. **Anatomical validation.** Resolve or exclude unverified [atlas inputs](docs/atlas-audit.md). Check the two left frontal parcels separately on individual surfaces. Establish repeatability on permitted, quality-controlled structural scan pairs. Record permission, scanner, processing versions and failures outside this repository.
4. **Manuscript.** Expand the [literature comparison](docs/related-work.md), seek independent replication, verify authorship and reuse permissions, and select a venue. If thresholds fail, report the failure.
5. **Clinical research, separate protocol.** A prediction study would require a defined future outcome, participant-level separation, calibration and independent validation. No such claim follows from the present work.
