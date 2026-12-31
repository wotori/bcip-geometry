"""Cross-check numerical predictions against independent geometric arguments."""
import unittest

from bcip.codec import encode, localize
from bcip.experiment import measure
from bcip.phantoms import CENTRES


class Predictions(unittest.TestCase):
    def test_tile_mean_dilution_and_global_recovery(self):
        for i, (x, y) in enumerate(CENTRES):
            a, b, field, target = measure(i, "clean")
            self.assertEqual(target[:2], (x, y))
            self.assertEqual(len([s for s in a if b[s] != a[s]]), 13)
            # Even 13 changed sites in the same 8-by-8 tile cannot pass 0.25 mm.
            self.assertIsNone(localize(encode(field, "mean", 16)))
            self.assertEqual(localize(encode(field, "global", 16)), target)

    def test_corrupted_null_proof(self):
        for i in range(len(CENTRES)):
            _, _, field, target = measure(i, "corrupt_null")
            self.assertIsNone(target)
            self.assertEqual(sum(r.delta != 0 for r in field.values()), 8)
            # A max preserves at least one error. Eight errors cannot fill a 4-by-4 tile.
            self.assertIsNotNone(localize(encode(field, "directed", 64)))
            self.assertIsNone(localize(encode(field, "mean", 64)))
