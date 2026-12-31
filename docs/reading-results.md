# Reading the spatial experiment

[Design fixed before the new runs](https://github.com/wotori/bcip-geometry/commit/ed5917b) · [Code and case-level evidence](https://github.com/wotori/bcip-geometry/commit/121d861)

![Maps of centroid displacement on the bowl](../results/recurrence.svg)

The recurring and dispersed changes have identical imposed area and depth. The last panel has no imposed thinning. A shared mask alone carries no group information. In the first and fourth panels the outer locations are identical even though different processes produced them.

## Which files answer which question?

- [weights.csv](../results/weights.csv) records the frozen wave-family contrast and threshold in each arm. Tile index is 8 times the x bin plus the y bin. Only the first family contributed to fitting. The readout is linear and uses no neural network.
- [recurrence.csv](../results/recurrence.csv) has one row per family, pair, shift, condition and arm. The two families each have 64 pairs. Per arm and pair there are three conditions at three shifts, plus one coherent control. The 6,400 rows represent repeated measurements on the same simulated examples. Empty coordinates indicate abstention or an undefined target.
- [recurrence_summary.csv](../results/recurrence_summary.csv) reports paired concordance (fraction of wins plus half the ties) and AUC (all 64 × 64 score comparisons). The scores rank two synthetic placement rules. They are unrelated to diagnostic accuracy. Flags use a threshold fixed on the development family. A hit depends only on the estimated position within 3 mm in the plane. A method can rank accurately yet flag nothing and localize poorly.
- [maps.csv](../results/maps.csv) holds the mean of 64 individually normalized C64 maps per panel. The scale is shared. Each cell represents a fraction of centroid displacement, not a probability of disease or a thickness measurement. Axes increase rightwards and upwards. Each tile covers 4 × 4 mm.
- [displacement.csv](../results/displacement.csv) compares the actual byte strings for thinning and common boundary motion. Moving both interfaces together leaves the imposed width change at zero. Background perturbations remain identical.
- [uniqueness.csv](../results/uniqueness.csv) repeats the prior exploratory check. The pattern column is an equivalence class assigned in encounter order to each unordered set of x,y coordinates. It does not encode class probabilities or a learned predictor.

## What the simulation makes easy

For exact alignment, comparing H with H plus an imposed offset cancels H. The C64 and C1024 readouts ignore z. Common surface curvature therefore drops out before classification. New heights are a meaningful challenge when there is residual misalignment. At zero shift the geometric test is about placement and nuisance variation alone. Perturbing the two classes with the same errors is an experimental control that would rarely be available for real individuals.

Neither arm proves that true change can be distinguished from artifacts in real images. A property shared by all inputs to a decoder is a limit on any downstream classifier, including PointNet. When the measured outer endpoints are identical, an independent inner boundary or another source of information is necessary to infer thinning.

## Exploratory storage check on versions 0.1 and 0.2

The pilot budget counts raw records. Run **make storage** to transpose each 20-byte record stream into byte planes and apply zlib level 6 with the eight-byte header retained. Every stream is decoded and compared byte for byte. The full and reduced inputs are each compressed losslessly relative to their own stream. Selection has already discarded information in the reduced stream.

[Reference output](../results/storage-reference.csv) uses zlib 1.2.12 and includes the wrapper. Its exact sizes can depend on the zlib implementation, so this measurement is separate from the deterministic checks. In the pilot the full field used a median 254 bytes after compression, versus 127 bytes for 64 selected sites. In the paired threshold study the medians were 409 and 187 bytes. A regular lattice with repeated widths is highly compressible. The numerical ratios do not transfer to images, arbitrary meshes or new intersection streams.
