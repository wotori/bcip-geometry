# Spatial recurrence · protocol 0.3 · 31 December 2026

**Recorded before evaluation.** A synthetic positive control asks whether a shared location, inserted by construction, is recoverable on different surfaces. Its existence in patients is unknown. Previous pilot positions and the exploratory storage results are excluded from model fitting and evaluation. No clinical outcomes, PointNet or human scans enter this protocol.

## Matched groups and separation

Use 32 × 32 unit-spaced columns (x, y from 0 to 31 mm). Generate continuous interface coordinates directly in millimetres. Fit only on 64 matched pairs of examples on the **wave** family. Evaluate separately on 64 pairs on **folds** and 64 on **bowl**. The baseline, acquisition error and lateral grid phase are identical within each pair. A pair comprises one recurrent and one dispersed placement. These labels denote generator rules, never people or diagnoses.

For family index f = 0, 1, 2 and example i = 0…63, use one Python Random(73000 + 1000 f + i) stream. Draw in order by floor(m × random()) for integers in [0,m). Draw phases a,b in [0,32), then offsets u,v in [0,6). Let T(z,p) = min(z mod p, p − (z mod p)). The outer height H is

- wave — 5 + (T(2x+y+a,32) + T(y+b,24))/16
- folds — 5 + (T(4x+y+a,32) + T(2y+b,20))/16
- bowl — 5 + ((x−12−(a mod 8))² + (y−12−(b mod 8))²)/128, where mod applies to a,b only.

Baseline width W = 3 + T(x+2y+a+b,16)/16. The inner surface is H − W. Background boundary errors affect the outer surface at visit 1. Sort all columns in x-major order by the next 1,024 random draws. Add 0.25 mm to the first eight heights and subtract 0.25 mm from the next eight. Reuse these errors for all conditions of the pair.

Let dx = floor(i/4) mod 4 and dy = i mod 4. Recurrent centres are (8+dx, 8+dy) for even blocks of 16 indices and (20+dx, 20+dy) for odd blocks. Dispersed centres are (4+4u+dx, 4+4v+dy). Coincidences are allowed. Each imposed loss removes 0.5 mm from the outer height on the 13 sites within 2 mm of the centre. Both classes thus have equal true amount and shape of change, and the same position within a 4 × 4 tile.

## Conditions

1. **Aligned** with background errors. Use this condition on wave to fit. This is the primary evaluation on both other families.
2. **Shift −1 and +1 mm**. Sample both follow-up interfaces at x−1 or x+1, including the imposed loss and errors. Extend the analytic background outside the grid with no further errors. Score against the original centre. This is a residual misregistration stress, without estimating a correction.
3. **Error only**. Remove the true loss, keeping the errors. Evaluate once per pair at each of the three shifts. A flag is a false indication of recurrence.
4. **Coherent displacement**. At the recurrent position move both interfaces of visit 1 inward 0.5 mm instead of thinning. Width is unchanged by that movement. Keep the same background errors and use zero shift. Compare unsigned streams byte for byte with their recurrent thinning counterparts. This is an identifiability control.

## Inputs and common readout

Spatial features occupy 8 × 8 tiles, each 4 × 4 mm. Intersections use the previous outer-endpoint match tolerance of 0.125 mm inclusive. The lateral grid spacing is 1 mm. Encode matches through INT1 and decode only its unordered centroid coordinates and the known lattice, without visit identifiers, inner heights, generator labels or reference targets.

| Arm | Tile feature |
|---|---|
| C64, primary | Distance in x,y from the pooled centroid to the nominal tile centre divided by the half-diagonal of the lattice sites (sqrt(4.5)). Empty tile scores 1. |
| C1024 | Fraction of the 16 nominal sites absent from unpooled matches. Exactly equals the unsigned unmatched fraction on this grid. |
| Paired width | Fraction of sites with measured width loss ≥ 0.25 mm using both complete surfaces. |
| Single visit | Mean baseline width, with no follow-up. |
| Mask only | Constant map of fully matched support, zero anomaly. |

Normalize each nonnegative map by its sum, leaving all-zero maps unchanged. Fit a separate fixed weight vector per arm by subtracting the mean dispersed map from the mean recurrent map on wave. Score by dot product. Round scores to 12 decimal places before comparisons. Flag scores strictly above the 61st smallest of 64 dispersed development scores, a calibration convention rather than a guaranteed error rate. Freeze weights and threshold for both evaluation families and all conditions.

## Endpoints and decisions

- Primary measure is **paired concordance**. In each pair count a win if the recurrent score exceeds its dispersed partner, a tie as half, and a loss as zero. Divide by 64. Also report all-pairs empirical AUC and counts flagged by the frozen rule. Reused surfaces across stresses do not create independent observations.
- Localize independently of the weights and flags. Find the 2 × 2 tile window of greatest total feature strength, break ties lexicographically by lower tile index, and return the feature-weighted mean of its four nominal tile centres. Abstain on zero mass. A hit means planar error ≤ 3 mm, approximately half the tile diagonal. Count abstentions as failures. Score both placement groups separately and together. This task measures x,y location, not sign or depth.
- Pursue a richer synthetic test only if aligned C64 concordance reaches 0.75 and localization hits reach 75% of 128 placements on **each** evaluation family. Require those same criteria for all four shifted comparisons, at most 4/64 flags per error-only condition and at most 4/64 flags on coherent displacement before advancing this input alone towards MRI interpretation. The last condition is deliberately challenging. The sign and cause of a displacement remain ambiguous even if localization succeeds.
- These engineering thresholds are design choices. Do not select a winning arm by reusing evaluation results for tuning. Report all arms and negative controls. Publish the generator, case-level scores, learned weights, thresholds and tables. Release prior observations on 36 clean examples and lossless storage separately as exploratory checks.
