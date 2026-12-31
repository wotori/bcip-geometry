"""Mechanism checks for the intersection-only recurrence experiment."""
import math
import unittest

from bcip.codec import HEADER, XYZ, encode, intersection
from bcip.geometry import Bounds, Record
from bcip.phantoms import SITES
from bcip.recurrence import pilot_check, wins
from bcip.recurrence_report import PANELS, heatmap
from bcip.spatial import (BINS, BLOCKS, CENTRES, fit, locate, locations, normalized,
                          observe, overlap_feature)
from bcip.storage import pack, unpack
from bcip.surfaces import FAMILIES, GROUPS, PAIRS, surface


class PlacementChecks(unittest.TestCase):
    def test_equal_burden_grid_phase_and_distinct_backgrounds(self):
        for family in FAMILIES:
            for i in range(PAIRS):
                scene = surface(family, i)
                self.assertEqual(len(scene.errors), 16)
                self.assertEqual(sum(scene.errors.values()), 0)
                for u, v in zip(scene.recurrent, scene.dispersed):
                    self.assertEqual((u-v) % 4, 0)
                for group in GROUPS:
                    c = scene.target(group)
                    self.assertEqual(sum(math.dist(p, c) <= 2 for p in SITES), 13)
        self.assertEqual(len({surface(f, 1).outer(8, 11) for f in FAMILIES}), 3)

    def test_shift_reads_neighbour_and_extends_grid(self):
        scene = surface("folds", 13)
        for shift in (-1, 1):
            aligned, shifted = scene.visit("recurrent"), scene.visit("recurrent", shift)
            for x, y in SITES:
                a = shifted[x, y]
                self.assertEqual(a.inner[:2], (x, y))
                self.assertEqual(a.outer[:2], (x, y))
                if (x + shift, y) in aligned:
                    b = aligned[x + shift, y]
                    self.assertEqual((a.inner[2], a.outer[2]), (b.inner[2], b.outer[2]))
                else:
                    self.assertEqual(a.outer[2], scene.outer(x+shift, y))

    def test_directed_control_separates_equal_outer_streams(self):
        s = surface("bowl", 3)
        first = s.visit()
        thinning, matched = observe(first, s.visit("recurrent"))
        displaced, coherent = observe(first, s.visit("coherent"))
        errors, _ = observe(first, s.visit("error"))
        self.assertEqual(matched, coherent)
        self.assertEqual(displaced["width"], errors["width"])
        self.assertNotEqual(thinning["width"], displaced["width"])
        self.assertEqual(displaced["C64"], thinning["C64"])

    def test_aligned_cancellation_under_arbitrary_common_height_offsets(self):
        scene = surface("folds", 21)
        a, b = scene.visit(), scene.visit("recurrent")

        def warp(field):
            out = {}
            for (x, y), pair in field.items():
                dz = (x*y % 7) / 4
                out[x, y] = Bounds((x, y, pair.inner[2]+dz), (x, y, pair.outer[2]+dz))
            return out

        original, _ = observe(a, b)
        warped, _ = observe(warp(a), warp(b))
        for arm in ("C64", "C1024"):
            self.assertEqual(original[arm], warped[arm])


class RepresentationChecks(unittest.TestCase):
    def test_centroid_can_hide_a_symmetric_hole(self):
        base = {(x, y): Bounds((x, y, 0), (x, y, 3)) for x, y in SITES}
        changed = dict(base)
        for x, y in ((1, 1), (2, 2)):
            changed[x, y] = Bounds((x, y, 0), (x, y, 2.5))
        self.assertEqual(intersection(base, base, 64), intersection(base, changed, 64))
        self.assertNotEqual(intersection(base, base, 1024), intersection(base, changed, 1024))

    def test_dense_overlap_is_exactly_the_complement_on_the_grid(self):
        scene = surface("bowl", 11)
        a, b = scene.visit(), scene.visit("dispersed", -1)
        missing = tuple(sum(abs(a[s].outer[2]-b[s].outer[2]) > .125 for s in tile) / 16
                        for tile in BLOCKS)
        self.assertEqual(overlap_feature(intersection(a, b, 1024), 1024), missing)

    def test_order_and_height_cannot_drive_the_centroid_readout(self):
        s = surface("folds", 2)
        blob = intersection(s.visit(), s.visit("recurrent"), BINS)
        points = list(XYZ.iter_unpack(blob[HEADER.size:]))
        reordered = blob[:HEADER.size] + b"".join(XYZ.pack(x, y, -20) for x, y, z in reversed(points))
        self.assertEqual(overlap_feature(blob, BINS), overlap_feature(reordered, BINS))

    def test_invalid_and_empty_blobs(self):
        self.assertEqual(overlap_feature(HEADER.pack(b"INT1", 0), BINS), (1.,)*BINS)
        for bad in (b"", HEADER.pack(b"BCP1", 0), HEADER.pack(b"INT1", 1),
                    HEADER.pack(b"INT1", 1)+XYZ.pack(32, 0, 0),
                    HEADER.pack(b"INT1", 1)+XYZ.pack(math.nan, 0, 0),
                    HEADER.pack(b"INT1", 2)+XYZ.pack(0, 0, 0)*2):
            with self.assertRaises(ValueError):
                locations(bad, BINS)

    def test_exploratory_unique_is_not_a_classifier(self):
        rows = list(pilot_check())
        self.assertEqual(len({r["pattern"] for r in rows}), 36)
        self.assertTrue(all(r["same_reversed"] and r["differs_from_null"] for r in rows))

    def test_storage_roundtrip(self):
        records = {s: Record(*s, 2, 3, 2.5) for s in SITES}
        for method, count in (("full", 1024), ("directed", 64)):
            raw = encode(records, method, count)
            self.assertEqual(unpack(pack(raw)), raw)


class ReadoutChecks(unittest.TestCase):
    def test_calibration_rank_and_matched_ties(self):
        positive = (1.,) + (0.,)*63
        negatives = [(i, 64-i) + (0.,)*62 for i in range(64)]
        model = fit((positive, b) for b in negatives)
        self.assertEqual(sum(model.score(b) > model.threshold for b in negatives), 3)
        self.assertEqual(model.score(positive), model.score((42.,)+(0.,)*63))
        self.assertEqual([wins(1, k) for k in (0, 1, 2)], [1., .5, 0.])

    def test_map_panels_use_means_of_normalized_fields(self):
        rows = [(group, shift, (1., 0.)+(0.,)*62 if i < 32 else (0., 8.)+(0.,)*62)
                for group, shift in PANELS for i in range(64)]
        cells = list(heatmap(rows))
        self.assertEqual(len(cells), 4*BINS)
        self.assertEqual([r["mean"] for r in cells[:2]], [.5, .5])
        with self.assertRaises(ValueError):
            list(heatmap(rows[:-1]))

    def test_abstention_and_tie_break(self):
        self.assertIsNone(locate((0.,)*64))
        self.assertEqual(locate((1.,) + (0.,)*62 + (1.,)), CENTRES[0])
        with self.assertRaises(ValueError):
            normalized((-1.,)*64)
