import math
import unittest

from bcip.codec import (BUDGETS, HEADER, METHODS, SITE, encode, intersection,
                        localize, select, unpack)
from bcip.experiment import measure, settings
from bcip.scoring import score
from bcip.geometry import Bounds, Record


class CodecTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.a, cls.b, cls.field, cls.target = measure(0, "clean")

    def test_payload_budgets_and_roundtrip(self):
        for method, count in settings():
            blob = encode(self.field, method, count)
            self.assertEqual(len(blob), 8 + 20 * count)
            self.assertEqual(list(unpack(blob)), select(self.field, method, count, 0))

    def test_permutation_and_seeding(self):
        rev = dict(reversed(list(self.field.items())))
        for method in METHODS:
            self.assertEqual(encode(self.field, method, 16, 9), encode(rev, method, 16, 9))
        self.assertNotEqual(encode(self.field, "random", 16, 9),
                            encode(self.field, "random", 16, 10))

    def test_clean_full_reference(self):
        self.assertEqual(localize(encode(self.field, "full", 1024)), self.target)
        for count in BUDGETS:
            self.assertEqual(localize(encode(self.field, "global", count)), self.target)

    def test_null_and_growth_do_not_trigger(self):
        for condition in ("null", "reversed"):
            _, _, field, truth = measure(1, condition)
            self.assertIsNone(truth)
            for method, count in settings():
                self.assertIsNone(localize(encode(field, method, count)))

    def test_ties_and_threshold(self):
        field = {(x, y): Record(x, y, 0, 3, 3) for x in range(2) for y in range(2)}
        self.assertEqual(select(field, "regular", 1, 0), [field[0, 0]])
        field[1, 1] = Record(1, 1, 0, 3, 2.75)
        self.assertEqual(localize(encode(field, "directed", 1)), (1, 1, 0))
        self.assertIsNone(localize(encode(field, "mean", 1)))

    def test_directional_decoder_cannot_read_unsigned_or_invalid_bytes(self):
        valid = encode(self.field, "full", 1024)
        for bad in (b"", valid[:-1], valid + b"x", intersection(self.a, self.b, 64),
                    HEADER.pack(b"BCP1", 1) + SITE.pack(0, 1, 2, math.nan, 2),
                    HEADER.pack(b"BCP1", 1) + SITE.pack(0, 1, 2, 3, -1)):
            with self.assertRaises(ValueError):
                localize(bad)

    def test_empty_intersection_and_inclusive_radius(self):
        a = {(0, 0): Bounds((0, 0, 0), (0, 0, 3))}
        b = {(0, 0): Bounds((0, 0, 0), (0, 0, 2.875))}
        self.assertEqual(len(intersection(a, b, 1)), 8 + 12)
        self.assertEqual(len(intersection(a, b, 1, .1)), 8)
        with self.assertRaises(ValueError):
            intersection(a, b, 1, 1)

    def test_bad_selectors(self):
        for method, k in (("bad", 1), ("mean", 0), ("regular", 7), ("full", 16),
                          ("directed", 2048), ("random", -1)):
            with self.assertRaises(ValueError):
                encode(self.field, method, k)

    def test_miss_is_distinct_from_large_error_and_false_alarm(self):
        origin = (0, 0, 0)
        self.assertEqual(score(origin, None)["miss"], 1)
        self.assertEqual(score(origin, None)["error_mm"], "")
        self.assertEqual(score(origin, (2, 0, 0))["hit"], 1)
        far = score(origin, (2, 0, .1))
        self.assertEqual((far["hit"], far["miss"]), (0, 0))
        self.assertEqual(score(None, origin)["false_alarm"], 1)
