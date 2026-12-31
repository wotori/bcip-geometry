"""Mechanism and endpoint checks for the boundary experiment."""
import math
import statistics
import unittest
from collections import Counter

from bcip.boundary import (ARMS, CENTRES, NEIGHBOURS, TOLERANCE, counts,
                           displacements, majority, predict, supports)
from bcip.challenges import CASES, FAMILIES, challenge
from bcip.codec import intersection
from bcip.geometry import Bounds
from bcip.phantoms import MASK, SITES
from bcip.robustness import decisions, score, summarize
from bcip.spatial import locations
from bcip.surfaces import SHIFTS


def flat(outer=4., inner=1.):
    return {(x, y): Bounds((x, y, inner), (x, y, outer)) for x, y in SITES}


class RuleChecks(unittest.TestCase):
    def test_strict_tolerance_and_visit_reversal(self):
        before = flat()
        for delta in (-.125, 0, .125):
            self.assertTrue(all(result == (frozenset(), None)
                                for result in predict(before, flat(4-delta)).values()))
        after = flat(3.50)
        positives = supports(before, after)
        negatives = supports(after, before)
        self.assertEqual(tuple(positives), ARMS)
        for arm in ARMS:
            self.assertEqual(positives[arm], set(CENTRES))
            self.assertEqual(bool(negatives[arm]), arm == "unsigned")

    def test_no_padding_and_centre_has_no_veto(self):
        self.assertEqual(len(CENTRES), 900)
        self.assertEqual(majority(MASK), set(CENTRES))
        sites = [(1, 1), (2, 1), (1, 2), (3, 3), (3, 1)]
        self.assertFalse(majority(set(sites[:4])))
        self.assertIn((2, 2), majority(set(sites)))
        blob = counts(set(CENTRES))
        self.assertEqual((len(blob), sum(blob), blob[0], blob[9]), (64, 900, 9, 16))

    def test_clean_support_shapes_in_figure_four(self):
        def region(r_squared):
            return {(x, y) for x, y in SITES if (x-15)**2 + (y-15)**2 <= r_squared}

        disc, square, cross = region(4), region(2), region(1)
        self.assertEqual((len(disc), len(square), len(cross)), (13, 9, 5))
        self.assertEqual(majority(disc), square)
        self.assertEqual(majority(square), cross)

    def test_match_stream_and_median_equivalence(self):
        surface = challenge("saddle", 27)
        a, b = surface.baseline(), surface.followup("weak", 1)
        masks = supports(a, b)
        matched = set(locations(intersection(a, b, 1024), 1024).values())
        self.assertEqual(masks["unsigned"], majority(MASK - matched))
        widths = {s: a[s].thickness - b[s].thickness for s in SITES}
        self.assertEqual(displacements(a, b)[1], widths)
        median = {s for s, patch in NEIGHBOURS.items()
                  if statistics.median(widths[p] for p in patch) > TOLERANCE}
        self.assertEqual(masks["paired"], median)

    def test_validate_grid_and_width(self):
        first = flat()
        for bad in (flat(1.), flat(float("nan")), flat(inner=-math.inf)):
            with self.assertRaises(ValueError):
                supports(first, bad)
        bad = flat()
        bad[1, 1] = bad[1, 2]
        with self.assertRaises(ValueError):
            supports(bad, first)
        del bad[1, 1]
        with self.assertRaises(ValueError):
            supports(first, bad)


class GeneratorChecks(unittest.TestCase):
    def test_balanced_phases_and_sparse_errors(self):
        for family in FAMILIES:
            phases = Counter()
            for i in range(CASES):
                example = challenge(family, i)
                x, y = example.centre
                phases[x % 4, y % 4] += 1
                self.assertTrue(4 <= x <= 27 and 4 <= y <= 27)
                self.assertEqual(len(example.truth("weak")), 13)
                self.assertEqual(len(example.truth("point")), 1)
                self.assertEqual(len(example.intervention("patch")), 9)
                self.assertFalse(any(example.truth(c) for c in ("null", "motion", "patch", "mimic")))
                extremes = Counter((j, d > 0) for errors in example.errors.values()
                                   for j, d in enumerate(errors) if abs(d) > 1/32)
                self.assertEqual(extremes, {(j, s): 16 for j in (2, 3) for s in (True, False)})
            self.assertEqual((len(phases), set(phases.values())), (16, {4}))

    def test_matched_controls_and_shifted_loss(self):
        for family in FAMILIES:
            scene = challenge(family, 3)
            a = scene.baseline()
            for shift in SHIFTS:
                null, weak, mimic, motion = (scene.followup(c, shift)
                                             for c in ("null", "weak", "mimic", "motion"))
                self.assertEqual(mimic, weak)
                self.assertEqual(displacements(a, null)[1], displacements(a, motion)[1])
                self.assertEqual({s for s in SITES if weak[s] != null[s]},
                                 {(x-shift, y) for x, y in scene.truth("weak")})
                for s in SITES:
                    self.assertEqual(motion[s].outer, weak[s].outer)
                    self.assertEqual(null[s].inner, weak[s].inner)

    def test_noisy_point_requires_support(self):
        a, b = flat(), flat()
        b[15, 15] = Bounds((15, 15, 1.), (15, 15, 3.75))
        masks = supports(a, b)
        self.assertTrue(masks["raw"])
        self.assertFalse(masks["paired"])


class EndpointChecks(unittest.TestCase):
    def test_abstention_wrong_location_and_null(self):
        truth = {(0, 0)}
        rows = [dict(family="trial", shift=0, condition="point", arm="paired",
                     **score(sites, estimate, truth, (0, 0)))
                for sites, estimate in [(set(), None), (truth, (3, 0)), ({(1, 2)}, (3, 1))]]
        group, = summarize(rows)
        self.assertEqual((group["hits"], group["abstentions"], group["mean_dice"]),
                         (1, 1, "0.333333333"))
        self.assertEqual(score(truth, (0, 0), set(), None)["false_alarm"], 1)
        self.assertEqual(score(set(), None, set(), None)["dice"], "")

    def test_decision_is_per_cell_with_strict_comparisons(self):
        data = [dict(family=f, shift=s, condition=c, arm=arm, n=64, hits=hits,
                     false_alarms=alarms, mean_dice=".600000000")
                for f in FAMILIES for s in SHIFTS
                for c, arm, hits, alarms in [("weak", "paired", 58, 0), ("strong", "paired", 58, 0),
                                            ("weak", "high", 57, 0), ("null", "raw", 0, 4),
                                            ("motion", "paired", 0, 3), ("null", "paired", 0, 3)]]
        self.assertTrue(all(r["passed"] for r in decisions(data)))
        data[0].update(hits=57, mean_dice=".599")
        data[3].update(false_alarms=3)
        rows = list(decisions(data))
        self.assertEqual(rows[0]["failed"], "weak dice vs_high vs_raw")
        self.assertEqual(sum(r["passed"] for r in rows), 5)
