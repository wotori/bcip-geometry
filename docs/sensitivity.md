# Boundary error sensitivity · addendum 0.2 · 31 December 2026

**Status.** Follow-up designed after reading the [first pilot](../results/summary.csv). Its tables and 0.25 mm rule remain unchanged. The following comparison is exploratory. These choices precede execution of this new grid in the repository history.

**Question.** Does doubling the loss threshold simply exchange false alarms for missed weak changes? At 64 records compare the original decoder (loss ≥ 0.25 mm) to the same rule with loss ≥ 0.50 mm. Reuse exactly the same bytes across thresholds. Report all five existing encoders plus the full field. No training or threshold search.

## New cases

1. Use the same sampling and profile convention, with a new bowl-shaped staircase. The inner sample count is 3 + floor(((2x − 31)² + (2y − 31)²) / 320). Middle width starts at 12 samples.
2. Place an ellipse at each of the 16 centres from the Cartesian square of (6, 12, 19, 25), y varying fastest. Include sites with 4 dx² + 9 dy² ≤ 36 (19 sites). Use one sample of true inward motion for a weak loss, two for a strong loss, and zero for the null. The target is the unperturbed 3D mean of the affected inner anchors. The error limit stays 2 mm for comparability.
3. For each centre use eight paired perturbation draws. Index i = 8 × centre index + draw, both zero-based. Permute the sites by sorting on Random(52000 + i).random() in the same site order as the pilot, using one generator per draw. Move the outer boundary inward at the first eight sites and outward at the next eight, by one sample each. Keep overlapping errors. Share the perturbation and random sampling seed 61000 + i across strengths, methods and thresholds for each draw.
4. Save every prediction, score and paired switch between thresholds. Report hits out of 128 for weak and strong cases, misses separately, and false alarms out of 128 nulls. Count within-pair changes in both directions. A switch to a distant detection is a lost hit. Describe repeated measures, without treating 128 draws as independent subjects.

## Expected trade-off

In null cases every absolute error is at most 0.25 mm. All selectors including averages must therefore give zero alarms at 0.50 mm. For an unperturbed, isolated 0.25 mm true loss, the stricter decoder necessarily misses it. In this grid a coincident inward error can push a weak change across that threshold. We will count those hits without calling them robustness.

Also test an identifiability control without scattered noise. At all 16 positions compare an actual one-sample change on the ellipse with an unchanged image that has one sample of coherent boundary error on precisely the same ellipse. The observed profiles must coincide. Any deterministic image-only method must give the same answer in both worlds. This deliberately constructed ambiguity is separate from the performance grid.

A strict threshold is a viable replacement here only if it reduces false alarms while preserving at least the previous hit count for **both** strengths for that method. This small experiment cannot determine a threshold for MRI.
