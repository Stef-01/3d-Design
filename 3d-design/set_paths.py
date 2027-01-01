#!/usr/bin/env python3
"""Point the design scripts at this copy of the repository. Run once after cloning: python3 3d-design/set_paths.py
The scripts were written in a shared folder called /mnt/project-files and name it in full. This swaps in the folder you cloned to.
Undo with: python3 3d-design/set_paths.py --undo   (do that before you commit)"""
import pathlib, sys
root = pathlib.Path(__file__).resolve().parents[1]; old, new = '/mnt/project-files/', root.as_posix() + '/'
if '--undo' in sys.argv: old, new = new, old
n = 0
for top in ('3d-design', 'skills/3d-design'):
    for f in (root / top).rglob('*'):
        if f.suffix not in ('.py', '.sh', '.mjs', '.scad') or not f.is_file() or f.resolve() == pathlib.Path(__file__).resolve(): continue
        b = f.read_bytes(); c = b.replace(old.encode(), new.encode())
        if c != b: f.write_bytes(c); n += 1
print(f'{n} scripts now use {new}')
