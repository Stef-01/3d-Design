---
name: fdm-mechanical-fit
description: Design or revise mechanical FDM parts, including sliding laptop docks, cable clamps and mounts. Check mesh integrity, fits, tolerances and motion before slicing.
---
# Mechanical fit for FDM
Read `docs/printing-playbook.md` first and use its measured tolerances where they exist. Take support-free holes and nut pockets from `tools/fdm_shapes.py`.

Preserve source geometry and its license. Import assembly coordinates before applying print rotations. Use millimetres and define the support, mating and mounting planes. Distinguish published, measured, inferred and assumed dimensions. Use the actual connector as an installation gauge when a port datum is missing. Include a test piece that reproduces the critical opening in its print orientation.

For mesh CAD use Python with manifold3d for solid operations and trimesh for 3MF transforms. Verify inputs before booleans. For the final individual parts run `tools/py tools/print_check.py <files...>`, which checks the mesh, build volume, bed contact, overhangs and unsupported holes. Treat assemblies, gauges and print parts separately. When checking moving parts, test the swept envelope or sample the motion and report the spacing. Include cable exits, tools, fasteners, moving interfaces and the worst dimensional combinations. Keep assumed pad compression and loads visible. For the MagSafe dock, unzip `models/magsafe-dock-r1.zip` into `out/` and read Source/build.py and Check/results.json before changing the datum or the connector pocket. Rebuild in a new folder and repeat the fit tests.

A clean mesh or beam estimate cannot validate magnet capture, fatigue, heat, friction, screw pullout or a specific desk. Define a staged physical test with a catch surface, dummy payload and stop conditions before using equipment.
