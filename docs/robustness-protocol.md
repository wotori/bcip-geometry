# Boundary errors and weak losses · protocol 0.4 · 31 December 2026

**Recorded before evaluation.** Can a directed intersection rule retain spatially supported 0.25 mm losses while rejecting scattered boundary errors and common displacement? This is a new localization experiment with no fitted parameters. The 0.3 recurrence flags and 0.2 three-dimensional hits have different meanings. There are no scans, diagnoses or estimates of clinical accuracy.

## Frozen rule and controls

Use corresponding vertical columns on the same 32 × 32 unit lattice as 0.3. Write O for the outer height at baseline minus its follow-up height, I for the analogous inner displacement, and D = O − I for the loss of column width in mm. Aligning the inner endpoints along each column leaves D as the signed distance between the outer endpoints. A positive mismatch exceeds the previous match tolerance of 0.125 mm strictly. The candidate requires five such mismatches among nine sites, including the centre in the vote. This is equivalent to thresholding a 3 × 3 median of D. The centre has no veto.

| Arm | Active site rule |
|---|---|
| unsigned | At least five of nine have abs(O) > 0.125, equivalent to absent unpooled outer matches on this grid |
| outer | At least five of nine have O > 0.125 |
| raw | D > 0.125 at the site |
| high | D ≥ 0.50 at the site |
| mean | Mean D over nine sites > 0.125 |
| paired | At least five of nine have D > 0.125, primary candidate |

Evaluate all arms on centres x,y = 1…30, using complete neighbourhoods with no padding. Before pooling, score binary support against the original unshifted truth by Dice on positives, including zero on abstention. For localization, count active centres in each of 64 fixed 4 × 4 tiles. Use the same strongest 2 × 2 window and count-weighted centre as in 0.3, first window on ties. Any nonempty prediction is an alarm. A hit is an estimate within 3 mm in the plane of the unshifted true centre. Wrong locations and abstentions both fail. Report per-case estimates, active counts, intersections, alarms and errors. There is no recurrence classifier or capacity comparison here.

## New paired challenges

Use 64 indices i = 0…63 for each of two new families f = 0,1. For Python Random(94000 + 1000 f + i), take floor(m times the next random() draw) for each integer below m. Draw a,b below 32 then u,v below 6. Centre = (4 + 4u + floor(i/4) mod 4, 4 + 4v + i mod 4). Let T(z,p) = min(z mod p, p − z mod p), with the modulo applied to z. Define true outer height H and width W in mm as follows.

- **Ridge** (0) uses H = 5 + T(5x+2y+a,40)/16 + T(y+b,20)/8 and W = 3 + T(x+3y+b,24)/32.
- **Saddle** (1) uses H = 6 + ((x−12−(a mod 8))² − (y−12−(b mod 8))²)/128 and W = 3 + T(2x−y+a,24)/32.

At baseline use (H−W, H). Sample both follow-up heights and the intervention at (x+s,y), with residual shift s = 0, −1, +1 mm. No correction is estimated. Apply acquisition errors in the output grid, holding all draws fixed across interventions and shifts. In x-major order draw four independent jitters per site, each (integer below 3 minus 1)/32 mm, for baseline inner, baseline outer, follow-up inner, follow-up outer. Rank sites by the next 1,024 random draws in x-major order. Add gross errors to the follow-up at the first 64 sites in successive groups of 16, outer −0.25, outer +0.25, inner −0.25, inner +0.25 mm.

| Condition | Intervention before acquisition errors |
|---|---|
| null | None |
| motion | Both heights decrease 0.25 mm on the 13-site radius 2 mm disc |
| weak, strong | Outer decreases 0.25, 0.50 mm respectively on that disc |
| faint | Outer decreases 0.125 mm on that disc |
| point | Outer decreases 0.25 mm at the centre only |
| patch | No true change. Outer measurement biased inward 0.25 mm on the central 3 × 3 square |
| mimic | No true change. Outer measurement biased inward 0.25 mm on the same disc as weak |

Verify exact equality of the observed weak and mimic inputs and paired D under null and motion. Report patch and mimic as separate false-alarm challenges. Separately replay the 128 paired null, weak and strong examples from 0.2 with this new readout and no tuning. Do not mix the replay with new cases.

## Decision fixed in advance

In **each** family × shift cell require ≥58/64 hits on weak and strong separately, ≤3/64 alarms on null and motion separately, and mean weak support Dice ≥0.60 for paired. Require strictly more weak hits than high and strictly fewer null alarms than raw in every cell. Report mean alongside paired even if it is better. These are engineering choices. Passing allows further synthetic work under the specified scattered errors only. A positive result cannot resolve a coherent bias that exactly mimics loss. Faint, point, patch, mimic and replay probe limits and are outside the decision. Publish failed cells without adjusting the thresholds. Paired conditions and shifts reuse observations and must not be counted as independent samples.
