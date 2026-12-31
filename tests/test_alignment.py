"""Registration never sees the true offset or the outer signal."""
import unittest
from xml.etree import ElementTree

from bcip.alignment import COMMON, PATCHES, differences, estimate_offset, predict
from bcip.alignment_study import PRIMARY, decisions, summary
from bcip.boundary import supports
from bcip.boundary_report import figure, total
from bcip.challenges import FAMILIES, challenge
from bcip.geometry import Bounds
from bcip.phantoms import MASK, SITES
from bcip.surfaces import SHIFTS


def ramp(shift, slope=1.):
    return {(x, y): Bounds((x, y, (x + shift)*slope), (x, y, 50.)) for x, y in SITES}


class AlignmentChecks(unittest.TestCase):
    def test_sign_and_crop_do_not_wrap(self):
        for shift in SHIFTS:
            a, b = ramp(0), ramp(shift)
            self.assertEqual(estimate_offset(a, b), shift)
            loss = differences(a, b, shift)
            self.assertEqual((len(loss), set(loss.values())), (960, {0.}))
            self.assertTrue(all((x-shift, y) in MASK for x, y in COMMON))
        self.assertEqual(len(PATCHES), 28*30)
        self.assertTrue(all(set(p) <= set(COMMON) for p in PATCHES.values()))
        with self.assertRaises(ValueError):
            differences(a, b, 2)

    def test_flat_inner_cannot_recover_shift_from_outer_data(self):
        a = ramp(0, slope=0.)
        b = {s: Bounds(a[s].inner, (*s, 1. + s[0])) for s in SITES}
        self.assertEqual(estimate_offset(a, b), 0)

    def test_local_motion_does_not_determine_global_alignment(self):
        a, b = ramp(0), ramp(1)
        for x, y in SITES[:200]:
            b[x, y] = Bounds((x, y, -100.), (x, y, 4.))
        self.assertEqual(estimate_offset(a, b), 1)

    def test_followup_split_and_fixed_comparator(self):
        for family in FAMILIES:
            scene = challenge(family, 6, followup=True)
            self.assertNotEqual(scene.errors, challenge(family, 6).errors)
            before, after = scene.baseline(), scene.followup("intermediate", -1)
            _, results = predict(before, after)
            self.assertEqual(results["fixed"][0], supports(before, after)["paired"] & PATCHES.keys())
            self.assertEqual(scene.truth("intermediate"), scene.truth("weak"))

    def test_shift_applies_to_single_sites_as_well_as_discs(self):
        scene = challenge("ridge", 0)
        x, y = scene.centre
        for shift in SHIFTS:
            a, b = scene.followup("null", shift), scene.followup("point", shift)
            self.assertEqual({s for s in SITES if a[s] != b[s]}, {(x-shift, y)})
        self.assertFalse(scene.intervention("point", .5))

    def test_fractional_sampling_uses_analytic_source(self):
        scene = challenge("saddle", 12, followup=True)
        a, b = scene.followup("null", .5), scene.followup("weak", .5)
        cx, cy = scene.centre
        for x, y in SITES:
            on_disc = (x + .5 - cx)**2 + (y - cy)**2 <= 4
            self.assertEqual(a[x, y].outer[2] - b[x, y].outer[2], .25 if on_disc else 0)
            self.assertEqual(a[x, y].outer[2],
                             scene.background(x+.5, y)[1] + scene.errors[x, y][3])

    def test_zero_noise_faint_disc_is_at_the_strict_cutoff(self):
        a = ramp(0)
        for depth in (.125, .1875, .25):
            b = {s: Bounds(a[s].inner, (*s, 50. - depth if
                         (s[0]-15)**2+(s[1]-15)**2 <= 4 else 50.)) for s in SITES}
            _, result = predict(a, b)
            for active, _ in result.values():
                self.assertEqual(bool(active), depth > .125)

    def test_plot_excludes_half_step_and_rejects_missing_cells(self):
        groups = [dict(family=f, shift=s, arm=a, condition=c, n=64,
                       hits=5 if s == .5 else 1, false_alarms=2)
                  for f in FAMILIES for s in (*SHIFTS, .5)
                  for a in ("aligned", "average", "fixed")
                  for c in ("weak", "faint", "intermediate", "null", "motion", "patch")]
        self.assertEqual(total(groups, "aligned", "weak"), 6)
        self.assertEqual(total(groups, "average", "motion"), 12)
        self.assertEqual(ElementTree.fromstring(figure(groups)).attrib["role"], "img")
        with self.assertRaises(ValueError):
            figure(groups[1:])

    def test_no_exact_fractional_credit(self):
        rows = [dict(family="ridge", shift=.5, condition="null", arm="aligned",
                     offset=t, hit=0, abstain=1, false_alarm=0, true_sites=0) for t in (0, 0, 1)]
        group, = summary(rows)
        self.assertEqual((group["minus"], group["zero"], group["plus"], group["exact"]),
                         (0, 2, 1, ""))

    def test_all_four_conditions_and_strict_dice_improvement(self):
        cells = [dict(family=f, shift=s, arm=a, condition=c, n=64, hits=58,
                      false_alarms=3, exact=58, mean_dice=".70" if a == "aligned" else ".60")
                 for f in FAMILIES for s in SHIFTS for a in ("aligned", "fixed") for c in PRIMARY]
        self.assertTrue(all(r["passed"] for r in decisions(cells)))
        for row in cells:
            if row["shift"] == -1 and row["arm"] == "aligned":
                row["mean_dice"] = ".60"
                if row["condition"] == "strong":
                    row["exact"] = 57
        self.assertEqual([r["failed"] for r in decisions(cells) if not r["passed"]],
                         ["offset improve"]*2)
