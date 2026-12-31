# What changes when both boundaries are measured?

[First protocol](https://github.com/wotori/bcip-geometry/commit/7318909) · [First implementation](https://github.com/wotori/bcip-geometry/commit/19085ec) · [Follow-up protocol](https://github.com/wotori/bcip-geometry/commit/dbb5672) · [Follow-up implementation](https://github.com/wotori/bcip-geometry/commit/fa76d47)

## Reading one column

Suppose the first visit gives inner and outer heights of 2 and 5 mm. A second visit with heights 1.75 and 4.75 mm still gives a 3 mm width. A visit with heights 2 and 4.75 mm gives 2.75 mm. The outer endpoint moved the same distance in both examples. Only the second pair lost width.

In directed BCIP we translate the follow-up inner endpoint to the baseline inner endpoint within a column. The signed residual at the outer endpoint then equals the loss of width D. Keep positive mismatches above 0.125 mm. A 3 × 3 window votes for change if five or more sites exceed that tolerance. A column can receive a vote even if its own measurement is missing the signal. This is exactly a median filter on signed width loss followed by the same cutoff. The construction uses both visits and both surfaces before spatial pooling. An old file of unsigned intersection centroids alone cannot supply those quantities.

The rule has a limited guarantee. If every window contains at most four erroneous positive votes and all other sites are below or at the cutoff, no window can activate. Conversely five retained true votes in a window suffice. A single genuine site can vanish. A coherent error can pass. Neither support count nor detected position measures the original depth.

## First study

We generated 64 ridge and 64 saddle examples and repeated them at three offsets. The [generator](../bcip/challenges.py) perturbs all four measured heights separately, with additional errors on 64 follow-up sites. The [scorer](../bcip/robustness.py) counts any nonempty estimate on a negative as a false alarm. Localization uses a centre within 3 mm in the plane. Support Dice is computed before pooling against the original unshifted region, with zero on an abstention. Area and centre can give different answers.

| Rule | 0.25 mm hits | 0.125 mm hits | Null alarms | Motion alarms | Mean 0.25 mm Dice |
|---|---:|---:|---:|---:|---:|
| Unsigned outer mismatch, majority | 137 | 48 | 256 | 384 | 0.302 |
| Inward outer mismatch, majority | 173 | 54 | 256 | 384 | 0.310 |
| Width loss above 0.125 mm | 378 | 251 | 384 | 384 | 0.315 |
| Width loss at least 0.50 mm | 81 | 13 | 0 | 0 | 0.028 |
| Local mean width loss | 379 | 207 | 110 | 110 | 0.656 |
| Local majority on width loss | 384 | 167 | 10 | 10 | 0.690 |

Each count is out of 384 paired trials. **The majority rule failed two of six cells.** A horizontal shift compares widths at different locations. On the saddle, the underlying width can change by 0.0625 mm per step, twice the ridge bound. With jitter and sparse outliers this left enough positive votes in some windows. The [frozen decision](../results/decisions.csv) records 6 and 4 alarms at −1 and +1 mm respectively, above the limit of 3 per 64. Null and motion had identical D in every comparison, so the two alarm totals describe the same failures.

A [replay of the 0.2 cases](../results/replay.csv) gave majority and mean 128/128 weak hits and zero null alarms each. The 0.50 mm cutoff gave 9/128 weak hits under this new planar readout. The decoder, error radius and dimensionality differ from the original experiment. These numbers cannot be subtracted from the 0.2 results as a paired improvement.

## A separate test of alignment

We specified a [follow-up](alignment-protocol.md) after those failures. It used a different seed range on the same two geometries. The estimator compares observed inner surfaces at three possible horizontal offsets. It selects the offset with the lowest median absolute residual before computing local losses. All comparators share a slightly narrower crop. A textureless inner surface cannot identify the shift, and an offset outside the search range cannot be recovered exactly.

![Hits and false alarms across integer offsets](../results/alignment.svg)

[All six integer cells passed](../results/alignment-decisions.csv). On the four nonzero shift cells the average weak Dice rose from 0.623 to 0.840. Both methods found every weak centre. On the same fresh examples, estimating the offset reduced alarms from 13 to zero on 384 null trials and from 13 to zero on 384 common movements. **The comparison to use is 13 versus 0 within the follow-up.** The 10 alarms in the first study came from other examples.

- At 0.1875 mm, aligned majority found 376/384 and aligned mean 378/384. At 0.125 mm the counts were 139/384 and 234/384, respectively. Aligned mean also flagged 7/384 nulls. These rules operate at different false-alarm rates. We have no evidence of universal superiority.
- Exactly 0.125 mm is inside the match tolerance. On a noiseless aligned disc neither rule activates. Noise can push a subset of measurements over the threshold. In the first study majority localized 0/384 one-site losses even at 0.25 mm.
- At a +0.5 mm offset aligned majority localized 128/128 weak discs with zero null alarms. The estimator could only choose an integer offset. The [summary](../results/alignment-summary.csv) reports those choices. A good centre score does not establish submillimetre registration.
- Both aligned methods flagged 384/384 biased 3 × 3 patches without true thinning at integer shifts. In a separate [exact identity check](../results/identities.csv), a disc-shaped bias produced precisely the observed inputs of weak thinning in all 384 initial trials. No function of these inputs can distinguish those two causes.

## Reproduce and inspect

Run **make check** at the repository root. Read the [initial cases](../results/robustness.csv), [summary including replay](../results/boundary-summary.csv) and [fresh alignment cases](../results/alignment.csv). Join arms by family, case, shift and condition within a study. The value in the offset column is the correction used by that arm. Track hits, abstentions, false alarms and pre-pooling Dice separately. The following example gives the predictor only the measured visits.

~~~python
from bcip.alignment import predict
from bcip.challenges import challenge

scene = challenge("saddle", 12, followup=True)
before, after = scene.baseline(), scene.followup("weak", 1)
offset, predictions = predict(before, after)
active, centre = predictions["aligned"]
print(offset, len(active), centre)
~~~

## Next decision

A credible next test would vary correlation length and magnitude of boundary errors independently of lesion extent, estimate a sensitivity curve at matched false-alarm rates on a separate development split and preserve an untouched evaluation split. For coherent errors that duplicate the data, additional information is necessary. A repeat acquisition or independent boundary measurement could test reliability. No number here estimates disease prevalence, patient-level recurrence or clinical sensitivity.
