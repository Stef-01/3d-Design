"""Known shapes in, known verdicts out. Run: tools/py -m unittest discover -s tests"""
import math, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import trimesh
from fdm_shapes import M, block, cut_nut_pocket, cut_side_nut, cut_teardrop, to_trimesh
from print_check import check, solid_bodies


def verdict(part, **kw):
    mesh = to_trimesh(part) if isinstance(part, M) else part
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "part.stl"
        mesh.export(f)      # a round trip through STL, as real parts arrive
        return check(trimesh.load(f, force="mesh"), f.name, **kw)


def tips(r):
    return " ".join(r["warnings"])


def side_hole(cut):
    return block(40, 20, 30) - cut.translate((0, 0, 15))


def pin_along_y(d):
    return M.cylinder(30, d / 2, circular_segments=96, center=True).rotate((90, 0, 0))


def arch(gap):
    return block(60, 20, 20) - M.cube([gap, 30, 12], True).translate((0, 0, 6))


def leaning(deg):
    slab = M.cube([20, 20, 0.01])
    return M.batch_hull([slab, slab.translate((20 * math.tan(math.radians(deg)), 0, 20))])


class PrintCheck(unittest.TestCase):
    def assertClean(self, r):
        self.assertEqual((r["fails"], r["warnings"]), ([], []))

    def test_chamfered_block_is_clean(self):
        self.assertClean(verdict(block(40, 30, 10)))

    def test_rounded_bottom_edge_warns(self):
        balls = [M.sphere(4, 64).translate((x, y, z)) for x in (-16, 16) for y in (-11, 11) for z in (4, 16)]
        self.assertIn("[41, 42]", tips(verdict(M.batch_hull(balls))))

    def test_round_side_hole_warns_with_its_size_but_teardrop_does_not(self):
        r = tips(verdict(side_hole(pin_along_y(14))))
        self.assertIn("[57]", r)
        self.assertIn("about 14 mm", r)
        self.assertClean(verdict(side_hole(cut_teardrop(14, 30))))

    def test_small_round_side_hole_is_accepted(self):
        self.assertClean(verdict(side_hole(pin_along_y(4))))

    def test_nut_pocket_needs_bridging_steps(self):
        plate = block(20, 20, 10)
        self.assertIn("[58]", tips(verdict(plate - cut_nut_pocket(5.7, 2.6, 3.4, 10, bridged=False))))
        self.assertClean(verdict(plate - cut_nut_pocket(5.7, 2.6, 3.4, 10)))

    def test_side_nut_stands_on_a_point_with_vertical_flats(self):
        x0, _, z0, x1, _, z1 = cut_side_nut(5.5, 2.4).bounding_box()
        self.assertAlmostEqual(x1 - x0, 5.5, 3)
        self.assertAlmostEqual(z1 - z0, 5.5 * 2 / math.sqrt(3), 3)

    def test_cuts_leave_closed_meshes_from_m2_to_m6(self):
        cuts = {f"nut {af} layer {layer}": cut_nut_pocket(af, depth, bolt, 24, layer=layer)
                for af, depth, bolt in ((4.0, 1.6, 2.2), (5.7, 2.6, 3.4), (7.2, 3.4, 4.5), (8.2, 4.2, 5.5), (10.2, 5.2, 6.6))
                for layer in (0.08, 0.12, 0.16, 0.2, 0.24, 0.28)}
        cuts |= {f"teardrop {d} at {a}": cut_teardrop(d, 30, a).translate((0, 0, 12)) for d in (3, 4, 6, 8, 10, 14) for a in (45, 50, 60)}
        cuts |= {f"side nut {af}": cut_side_nut(af, t).translate((0, 0, 12)) for af, t in ((5.7, 2.6), (7.2, 3.4), (8.2, 4.2))}
        for name, cut in cuts.items():
            with self.subTest(name):
                self.assertTrue(to_trimesh(block(24, 24, 24) - cut).is_volume)

    def test_wide_ceiling_warns_and_short_bridge_does_not(self):
        self.assertIn("[24, 55]", tips(verdict(arch(40))))
        self.assertClean(verdict(arch(8)))

    def test_sloped_overhang_depends_on_the_limit(self):
        self.assertClean(verdict(leaning(45)))
        self.assertIn("60 degrees", tips(verdict(leaning(60))))
        self.assertClean(verdict(leaning(60), max_overhang=60))

    def test_tall_thin_part_wants_a_brim(self):
        self.assertIn("[31]", tips(verdict(M.cube([5, 5, 80]))))

    def test_build_volume_allows_a_quarter_turn(self):
        self.assertTrue(verdict(M.cube([315, 328, 5]))["ok"])
        self.assertFalse(verdict(M.cube([331, 20, 5]))["ok"])
        self.assertFalse(verdict(M.cube([20, 20, 326]))["ok"])

    def test_two_bodies_fail_but_a_sealed_void_does_not(self):
        cube = M.cube([20, 20, 20], True)
        self.assertFalse(verdict(cube + cube.translate((30, 0, 0)))["ok"])
        self.assertTrue(verdict(cube - M.cube([6, 6, 6], True))["ok"])

    def test_pieces_are_checked_from_their_own_lowest_point(self):
        low, high = block(20, 20, 10), block(20, 20, 10).translate((30, 0, 5))
        pieces = solid_bodies(to_trimesh(low + high))
        self.assertEqual(len(pieces), 2)
        for p in pieces:
            self.assertClean(verdict(p))

    def test_open_mesh_fails(self):
        mesh = to_trimesh(M.cube([5, 5, 5]))
        mesh.update_faces([i > 0 for i in range(len(mesh.faces))])
        self.assertFalse(verdict(mesh)["ok"])


if __name__ == "__main__":
    unittest.main()
