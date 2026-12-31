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

## Open scientific questions

1. **Robust localization.** Propose another rule before seeing new cases. Compare with simple averaging, global selection and a dense reference. Require absolute weak-signal recovery and low false alarms in addition to relative improvements. Keep separate cases for each error model.
2. **Spatial validity.** Hold out surface families before tuning. Test curved normals, subvoxel shifts, coherent boundary errors and multiple defects. Score support overlap and extent in addition to centre location. A known inverse transform test cannot establish registration accuracy.
3. **Anatomical validation.** Resolve or exclude unverified [atlas inputs](docs/atlas-audit.md). Check the two left frontal parcels separately on individual surfaces. Establish repeatability on permitted, quality-controlled structural scan pairs. Record permission, scanner, processing versions and failures outside this repository.
4. **Manuscript.** Expand the [literature comparison](docs/related-work.md), seek independent replication, verify authorship and reuse permissions, and select a venue. If thresholds fail, report the failure.
5. **Clinical research, separate protocol.** A prediction study would require a defined future outcome, participant-level separation, calibration and independent validation. No such claim follows from the present work.
