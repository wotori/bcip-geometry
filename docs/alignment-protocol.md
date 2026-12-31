# Estimating a residual shift · follow-up to 0.4 · 31 December 2026

**Recorded after [the first result](https://github.com/wotori/bcip-geometry/commit/19085ec) and before this run.** Both failed cells involved an x shift on the saddle. At a nominal site, subtracting two widths from different locations can leave a systematic difference. We will estimate the offset from the observed inner endpoints alone. This is a separate follow-up with fresh draws from the same families. It cannot change the first decision.

## Data

Use the [0.4 rules](robustness-protocol.md) exactly with seeds 194000 + 1000 f + i. Retain the two families, indices 0…63, all four interface jitters, 64 gross errors and the three primary shifts 0, −1, +1 mm. Evaluate null, motion, weak, strong, faint and patch. Add an intermediate 0.1875 mm disc between faint and weak. The patch is pure measurement bias. Use a further stress at +0.5 mm, evaluating the analytic heights and the disc or square indicator directly at the fractional follow-up source coordinate. The truth remains the support in the original baseline grid. This stress samples a hard edge without partial volume.

## Fixed comparison

For each observed pair choose the offset t in (0, −1, +1) minimizing the median absolute difference between baseline inner height at (x,y) and follow-up inner height at (x−t,y), x = 1…30 and y = 0…31. Ties take the first minimum. Recompute t for every condition. Do not supply the true shift, condition, family, centre or target to the estimator. This estimator assumes enough stable inner geometry. A flat noiseless inner surface gives equal costs and must default to zero.

Compute D from the two observed widths at those same corresponding locations. All arms use complete neighbourhoods with centres x = 2…29 and y = 1…30 so every candidate uses the same support. No wraparound or padding. Use the same threshold, tile count readout, planar 3 mm hit radius and unshifted Dice as in the initial comparison.

- **fixed** uses the 0.4 paired majority with t forced to zero on the common crop.
- **aligned** uses paired majority after estimating t.
- **average** uses the 0.4 mean of D after estimating t.

## Decision

Publish all case scores, estimated shifts and per-cell counts. For each of six family × integer shift cells, require aligned to meet the original absolute gates of ≥58/64 hits separately on weak and strong, ≤3/64 alarms separately on null and motion, and mean weak Dice ≥0.60. Additionally require ≥58/64 exact offsets in each of those four conditions separately. On each nonzero integer shift require strictly higher weak Dice and no more null alarms than fixed. Always report average. The intermediate, faint, patch and half-step cases are stress tests, outside the decision. Repeated shifts are paired stress tests on 128 base examples. The conclusions are limited to this discrete shift model and these simulated boundary errors.
