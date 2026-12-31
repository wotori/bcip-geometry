import math
import unittest

from bcip.codec import encode, localize
from bcip.geometry import compare, extract
from bcip.phantoms import MASK
from bcip.sensitivity import (PLACEMENTS, ambiguity, ellipse, observation,
                              paired, perturbation, summary)


class ThresholdTests(unittest.TestCase):
    def test_strict_decoder_rejects_clean_weak_signal(self):
        base, _ = observation(0, "null", {})
        weak, _ = observation(0, "weak", {})
        field = compare(extract(base, MASK), extract(weak, MASK))
        blob = encode(field, "directed", 64)
        self.assertIsNotNone(localize(blob, .25))
        self.assertIsNone(localize(blob, .50))
        for threshold in (0, -1, math.inf, math.nan):
            with self.assertRaises(ValueError):
                localize(blob, threshold)

    def test_coherent_error_is_observationally_indistinguishable(self):
        controls = list(ambiguity())
        self.assertEqual(len(controls), 16)
        for row in controls:
            self.assertEqual(len(ellipse(row["placement"])), 19)
            self.assertEqual(row["identical_profiles"], 1)
            self.assertNotEqual(row["true_loss"], row["actual_loss_in_artifact"])

    def test_perturbations_are_balanced(self):
        self.assertEqual(len(PLACEMENTS), 16)
        for i in range(128):
            noise = perturbation(i)
            self.assertEqual((len(noise), sum(noise.values())), (16, 0))
            self.assertEqual(set(noise.values()), {-1, 1})

    def test_predictable_bounds_and_paired_counts(self):
        rows = list(paired())
        self.assertEqual(len(rows), 128 * 3 * 6)
        for r in rows:
            if r["strength"] == "null":
                self.assertEqual(r["high_false_alarm"], 0)
            elif r["strength"] == "weak" and r["inward_overlap"] == 0:
                self.assertEqual(r["high_miss"], 1)
        for group in summary(rows):
            self.assertEqual(group["n"], 128)
            self.assertEqual(group["high"] - group["low"], group["gained"] - group["lost"])
