import math
import unittest

from bcip.codec import intersection
from bcip.geometry import Bounds, PARCELS, compare, extract, mean_point, require_parcel
from bcip.phantoms import MASK, case, profile, volumes


class GeometryTests(unittest.TestCase):
    def test_only_named_left_parcels(self):
        for label in PARCELS:
            self.assertEqual(require_parcel(label), label)
        for label in (104, 105, "left_BA44", "rh.parsopercularis", "", None):
            with self.assertRaises(ValueError):
                require_parcel(label)

    def test_fixed_mask_requires_signal(self):
        first, second, _ = case(0, "clean")
        a, b = extract(first, MASK), extract(second, MASK)
        self.assertEqual(a.keys(), b.keys())
        self.assertNotEqual(a, b)
        self.assertEqual(a[4, 4], Bounds((4, 4, 1), (4, 4, 4)))
        self.assertEqual(b[4, 4].outer, (4, 4, 3.5))
        self.assertEqual(a[0, 0], b[0, 0])
        self.assertEqual(sum(r.delta == -.5 for r in compare(a, b).values()), 13)

    def test_mask_excludes_other_columns(self):
        image = {(0, 0): profile(3, 5), (1, 0): ()}
        self.assertEqual(len(extract(image, frozenset({(0, 0)}))), 1)

    def test_spacing_and_ten_percent_contraction(self):
        roi = frozenset({(2, 3)})
        def bounds(width):
            return extract({(2, 3): profile(4, width)}, roi, (.8, 2, .5))
        a, b = bounds(10), bounds(9)
        self.assertEqual(a[2, 3].inner, (1.6, 6, 2))
        self.assertAlmostEqual(compare(a, b)[2, 3].delta / a[2, 3].thickness, -.1)

    def test_reject_broken_boundaries(self):
        roi = frozenset({(0, 0)})
        for bad in ((), (60, 0), (100, 60), (100, 0, 60), (100, 60, 100, 0),
                    (100, math.nan, 0), (100, 60, math.inf)):
            with self.assertRaises(ValueError):
                extract({(0, 0): bad}, roi)
        for spacing in ((1, 1, 0), (-1, 1, .2), (1, math.nan, 1)):
            with self.assertRaises(ValueError):
                extract({(0, 0): profile(2, 5)}, roi, spacing)
        with self.assertRaises(ValueError):
            extract({}, roi)

    def test_reverse_changes_sign_and_preserves_intersection(self):
        first, second, _ = case(3, "clean")
        a, b = extract(first, MASK), extract(second, MASK)
        ab, ba = compare(a, b), compare(b, a)
        self.assertTrue(all(ab[k].delta == -ba[k].delta for k in ab))
        self.assertEqual(intersection(a, b, 64), intersection(b, a, 64))
        self.assertNotEqual(intersection(a, a, 64), intersection(a, b, 64))

    def test_rigid_transform_and_wrong_direction(self):
        # Known rigid motion only. This does not estimate a transform from data.
        def forward(x, y, z):
            return -y + 9, z - 7, -x + 3

        def inverse(x, y, z):
            return 3 - z, 9 - x, y + 7

        def move(pair, fn):
            return Bounds(fn(*pair.inner), fn(*pair.outer))

        a = Bounds((2, 4, 1), (2, 4, 4))
        b = move(a, forward)
        self.assertEqual(b.thickness, a.thickness)
        with self.assertRaises(ValueError):
            compare({0: a}, {0: move(b, forward)})
        self.assertEqual(compare({0: a}, {0: move(b, inverse)})[0].delta, 0)
        with self.assertRaises(ValueError):
            compare({0: a}, {1: b})

    def test_equal_dice_different_centres(self):
        for family in ("cube", "steps"):
            centres = []
            for pattern in ("left", "right", "scattered"):
                a, b, truth = volumes(family, pattern)
                self.assertEqual((len(a), len(b), len(a & b)), (1000, 950, 950))
                self.assertEqual(2 * len(a & b) / (len(a) + len(b)), 1900 / 1950)
                self.assertEqual(mean_point(a - b), truth)
                centres.append(truth)
            self.assertEqual([p[0] for p in centres], [2, 7, 4.5])
            self.assertGreaterEqual(math.dist(*centres[:2]), 5)
