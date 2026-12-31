# From one pair of visits to a shared spatial pattern

## Clinical question, still untested

The original motivation for Brain Change Intersection Points (BCIP) is to ask whether **where two individual surfaces match** across visits carries information that recurs across people with Alzheimer's disease, beyond normal ageing, anatomy, acquisition and processing. The unit of observation would be a person with repeated structural MRI. A group pattern need not occur in everyone. Multiple subgroups and an absence of reproducible patterns are plausible outcomes.

A near-match within a spatial tolerance can represent stability. A change can appear through the **absence** of matches, or through a shift in the centroid of those that remain. A common binary atlas sampled twice trivially repeats its own geometry. Each individual boundary must be estimated first. Overlap alone cannot determine whether a surface moved inward or outward.

## Anatomy and prior evidence

- The original language-related question motivates keeping left pars opercularis and pars triangularis separate. [Fedorenko and colleagues](https://doi.org/10.1016/j.cub.2012.09.011) found neighbouring language-selective and domain-general regions in Broca's area. A gyral label is an anatomical proxy. It cannot identify a person's language function or general cognitive capacity.
- Longitudinal MRI studies report regional patterns, including medial temporal and posterior cingulate changes at early impairment stages [McDonald et al.](https://doi.org/10.1212/WNL.0b013e3181b16431). Individual trajectories vary [Verdi et al.](https://doi.org/10.1002/alz.14174). These observations motivate testing spatial heterogeneity. Neither study validates the intersection representation.
- Retain the two frontal parcels as exploratory regions. Prespecify entorhinal and posterior cingulate comparisons. A hippocampal surface needs its own segmentation protocol. Any whole-cortex search requires separate discovery and replication data with multiplicity control. Never choose regions on final evaluation subjects.
- Realistic synthetic MRI with specified atrophy is prior work [Rusak et al.](https://doi.org/10.1016/j.media.2022.102576). The new test isolates what survives the representation using known coordinates. It does not evaluate MRI reconstruction.

## Future model comparison

| Input | Question |
|---|---|
| A · One visit | How much does anatomy alone predict? Evaluate baseline and last visit separately. |
| B · Both complete surfaces | How much is available before reducing the data? |
| C · Intersections only | Is an unsigned set of matched locations useful on its own? This is the present focus. |
| D · Unmatched sites | Does keeping unique locations help? Separate visit identity explicitly. |
| E · Paired measurements | Does sign or magnitude add information? Define correspondence even at unmatched sites. |
| F · Combined features | Does combining these inputs improve over B and simpler controls on held-out people? |

On a fixed fully sampled lattice, dense C and the unsigned complement D encode each other. Counting them as independent evidence would be misleading. A pooled centroid cannot generally reconstruct that complement. See the [experiment](recurrence-protocol.md) for what is actually implemented.

## Conditions for a later imaging study

- Build surfaces at each visit. Check registration direction, scan quality, alignment residuals, sampling density and sensitivity to the match tolerance. Do not deform away the very change being measured.
- Use scan–rescan pairs to estimate technical variation. Compare age, scanner, acquisition, follow-up interval and total change across groups. Evaluate whether the pattern survives nuisance-only, atlas-only and label-permutation controls.
- Group all visits of each person into a single split before learning any template, thresholds or model. Evaluate against a different site or cohort. Test simple statistical baselines before PointNet. Report uncertainty at the person level.
- A diagnostic comparison and prediction of future onset are separate tasks. In a prediction study construct inputs using only information available at the prediction date. No clinical prediction follows from a synthetic experiment.
