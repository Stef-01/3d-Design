"""The public board shows only what designs.js lists, so check that nothing is missing or broken."""
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STAGES = {"Idea", "Designing", "Ready to print", "Printing", "Complete"}
# Folders in 3d-design/ that hold checks or shared material, not a design of their own.
NOT_DESIGNS = {"audit-2026-12-28", "flow-style", "skill-runs-2026-12-28", "toolkit-check-2026-12-22", "toolkit-check-2026-12-26"}


class Board(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        text = (ROOT / "designs.js").read_text(encoding="utf-8")
        cls.designs = json.loads(re.search(r"window\.DESIGNS=(\[.*?\n\]);", text, re.S)[1])

    def test_every_design_folder_is_on_the_board(self):
        listed = {d["folder"].split("/")[0] for d in self.designs if "folder" in d}
        folders = {p.name for p in (ROOT / "3d-design").iterdir() if p.is_dir()} - NOT_DESIGNS
        self.assertEqual(folders - listed, set(), "add these to designs.js")

    def test_entries(self):
        ids = [d["id"] for d in self.designs]
        self.assertEqual(len(ids), len(set(ids)))
        for d in self.designs:
            with self.subTest(d["id"]):
                self.assertRegex(d["id"], r"^[a-z0-9-]{1,64}$")
                self.assertIn(d["stage"], STAGES)
                self.assertTrue(d["tasks"] and all(0 <= i < len(d["tasks"]) for i in d["done"]))
                self.assertFalse(d["stage"] == "Ready to print" and "hold" in d, "a design on hold isn't ready")
                picture = f"assets/{d['id']}.webp" if "spin" in d else f"assets/designs/{d['id']}.webp"
                for path in [picture, *(f[0] for f in d["files"])]:
                    self.assertTrue((ROOT / path).is_file(), path)
                if "folder" in d:
                    self.assertTrue((ROOT / "3d-design" / d["folder"]).is_dir())


if __name__ == "__main__":
    unittest.main()
