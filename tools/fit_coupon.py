"""Make a small fit coupon for the printer and filament in use. [46, 56, 60]

    tools/py tools/fit_coupon.py [--layer 0.2] [--out out/fit-coupon]

gap-block.stl    four square sockets, 1 to 4 dots = 0.1, 0.2, 0.3, 0.4 mm gap on every side of the plug
gap-plug.stl     the 10 mm plug to try in each socket
features.stl     left to right: round side hole, teardrop side hole, plain nut pocket, bridged nut pocket (M3)

Print all three flat as exported, in the real filament and profile, then fill in the table in docs/printing-playbook.md.
"""
import argparse
from pathlib import Path
from fdm_shapes import M, block, cut_nut_pocket, cut_teardrop, rounded_rect, to_trimesh

GAPS = (0.1, 0.2, 0.3, 0.4)
PLUG = 10.0


def gap_block():
    s = block(84, 24, 12)
    for i, gap in enumerate(GAPS):
        x, side = -30 + 20 * i, PLUG + 2 * gap
        s -= M.extrude(rounded_rect(side, side, 0.5 + gap), 14).translate((x, 3, -1))
        for dot in range(i + 1):
            s -= M.cylinder(1, 0.9, circular_segments=32).translate((x + 3 * (dot - i / 2), -7, 11.4))
    return s


def gap_plug():
    return block(18, 18, 4) + block(PLUG, PLUG, 24, r=0.5, chamfer=0.4)


def features(layer):
    s = block(58, 18, 14)
    s -= M.cylinder(20, 4, circular_segments=96, center=True).rotate((90, 0, 0)).translate((-21, 0, 6.5))
    s -= cut_teardrop(8, 20).translate((-7, 0, 6.5))
    s -= cut_nut_pocket(5.7, 2.6, 3.4, 16, bridged=False).translate((7, 0, 0))
    s -= cut_nut_pocket(5.7, 2.6, 3.4, 16, layer=layer).translate((21, 0, 0))
    return s


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--layer", type=float, default=0.2, help="slicer layer height, sets the bridging step thickness")
    ap.add_argument("--out", default="out/fit-coupon")
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for name, solid in (("gap-block", gap_block()), ("gap-plug", gap_plug()), ("features", features(a.layer))):
        to_trimesh(solid).export(out / f"{name}.stl")
        print(out / f"{name}.stl")


if __name__ == "__main__":
    main()
