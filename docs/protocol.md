# Localization pilot · protocol 0.1 · 31 December 2026

**Question.** How accurately can a finite record of paired thicknesses localize a single imposed loss? Does selecting one extreme change per spatial cell help relative to sampling its centre at the same byte count? This is a deterministic pilot for designing a later experiment. No participant, training set, clinical endpoint or held-out test is involved.

## Inputs and estimand

- Use a 32 × 32 lattice at 1 mm in x and y. Sample 24 values per vertical column at 0.25 mm. All conditions share one search mask. White, grey and exterior intensities are 100, 60 and 0. The white boundary follows a stepped surface. Baseline grey width is 12 samples.
- Test the 36 centres given by the Cartesian square of (4, 9, 13, 18, 22, 27) mm. In a closed disc of radius 2 mm, replace the outer two grey samples with exterior, reducing thickness by 0.50 mm. The target is the unweighted 3D mean of the affected white boundary sites, computed from the generator geometry independently of extraction. This quantity is defined even on a step. Only the scorer gets the reference locations.
- Also test unchanged, reversed and corrupted pairs. In the corruption condition move the outer boundary inward by one sample at eight distinct pseudorandom sites per case. Use the same corruption without a true change as a negative control. Do not mask out accidental overlap with a disc. This one-sided perturbation is a stress test, not a scanner noise model.
- Case indices 0 to 35 advance y first. Draw sites by sorting the row-major list (x then y, y varying fastest) on Python Random.random() from seeds 1730 + index for perturbation and 2910 + index for random sampling. Use nested prefixes at all budgets.

## Comparisons and scoring

Store an 8-byte header and five float32 values per site (x, y, z, thickness at visit 0 and visit 1). The sign follows from the ordered pair. Test 16, 64 and 256 records, with 1,024 as the full reference. Preselect **64 records** (1,288 bytes), a 4 × 4 mm tile per record, comparable to the lesion diameter. This is a record budget, not the size of the input images or an entropy coding experiment.

Compare regular, random, tile mean, tile maximum absolute change (directed BCIP candidate) and global top absolute change. All have access to the full paired field at encoding time. The shared decoder receives only the serialized payload. Return the 3D mean of sites with follow-up minus baseline at most −0.25 mm, weighted by loss magnitude. No qualifying site means no detection. Report unsigned intersection centroids separately because they discard visit order.

Primary outcome is the fraction of clean cases localized within **2 mm**, one imposed radius, counting a miss as a failure. Also report misses, median Euclidean error in mm among detections, and false alarms on negative controls. Publish all methods, conditions and budgets. Repeated identical clean nulls are implementation checks. Cases sharing a surface are dependent. Do not use population significance tests or interpret an empirical fraction as clinical sensitivity.

For progression to a harder simulation require at least 33/36 clean successes, at most one clean miss, zero false alarms on clean and reversed cases, at least 90% fewer bytes than the full record, and more clean successes than the regular grid at 64 records. For progression towards real measurements also require at most one corrupted-null false alarm in 36 and assess the strongest simple baseline. These are engineering targets for this geometry only. Record failures. Never lower a target after seeing results.

## Future anatomy, outside this pilot

A future T1 study would reconstruct individual white and pial surfaces and check them at each visit. A symmetric within-person template would support correspondence. Compute thickness on each native surface before resampling the scalar values to common vertices. Use a single shared physical frame in mm. Never scale each visit to unit radius. Check transform direction, orientation and scanner metadata.

Keep the two left Desikan–Killiany parcels **lh.parsopercularis** and **lh.parstriangularis** separate. Transfer categorical labels by nearest vertex on the registered sphere. Flag ambiguous transfers, visit disagreement and a one-ring rim at label boundaries. Exclude these from the primary analysis and report excluded area. Define and lock quality thresholds and a rim sensitivity analysis before using images. These anatomical proxies cannot identify individual cytoarchitectonic or functional boundaries. No hippocampal label or numeric atlas ID is accepted in this pilot.

## Change log

- 0.1, 2026-12-31. Initial design recorded before running the localization grid. Future changes require a new version and a new evaluation set.
