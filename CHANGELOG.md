# Research changelog

Entries follow research decisions. For each iteration keep the question, protocol, results including failures, and next decision. Links pin the historical versions where relevant. These are working drafts.

## 0.3 · 2026-12-31 · Spatial recurrence

- Restored the question behind the 2024 thesis. Could the spatial arrangement of intersections recur across individuals beyond what is expected from amount of change alone? The clinical hypothesis remains open. See [the rationale](docs/recurrence.md).
- Separated unsigned localization, sign and cross-surface recurrence. Reversing two visits preserves symmetric intersection data. This prevents sign recovery in general but does not imply a loss of spatial information.
- **Exploratory observations before this protocol.** All 36 clean pilot positions gave different unordered sets of 64 centroid pairs in x and y. This is a uniqueness count on one grid. There was no held-out decoding. Byte shuffling plus lossless compression also reduced raw storage of the full pilot field. Raw record counts alone cannot establish a storage advantage against compressed alternatives.
- Locked a [new synthetic protocol](docs/recurrence-protocol.md) before generating its evaluation cases. The new comparison uses no patients and trains no clinical classifier.

## 0.2 · 2026-12-31 · Decoder threshold

[Design](https://github.com/wotori/bcip-geometry/commit/a346aae) · [Code and data](https://github.com/wotori/bcip-geometry/commit/95e0582) · [Draft](https://github.com/wotori/bcip-geometry/blob/af06346/paper/main.pdf)

Raising the threshold removed all false alarms under the simulated error bound. Tile maximum missed 117 of 128 weak changes. Every weak hit at the high threshold required an overlapping error. Aggregate improvement alone was a poor decision rule.

## 0.1 · 2026-12-31 · Signed localization

[Design](https://github.com/wotori/bcip-geometry/commit/7d2b74a) · [Code and data](https://github.com/wotori/bcip-geometry/commit/789363e) · [Draft](https://github.com/wotori/bcip-geometry/blob/c52a9fa/paper/main.pdf)

At 64 records tile maximum localized 36/36 clean losses and 3/36 perturbed losses. Tile mean localized 32/36 perturbed losses. The candidate failed the false-alarm criterion. The unsigned intersection stream was tested for reversal symmetry only.
