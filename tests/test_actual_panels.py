"""採用PNGの実測記録を比較・切り出し・マスクで共有する。"""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from PIL import Image


SCRIPTS = Path(__file__).resolve().parents[1] / "templates" / "manga-project" / "scripts"


class ActualPanelsTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name) / "作品"
        self.root.mkdir()
        self.image = self.root / "原稿.png"
        page = Image.new("RGB", (40, 60), "blue")
        page.paste("red", (6, 30, 26, 50))
        page.save(self.image)
        self.spec = {"page": 4, "image": "原稿.png", "panels": [
            {"order": 2, "rect": [6, 30, 26, 50]},
            {"order": 1, "polygon": [[0, 0], [20, 0], [20, 20]]},
            {"order": 3, "polygon": [[0, 0], [20, 20], [0, 20]]}]}

    def command(self, *args, success=True, script="actual_panels.py"):
        p = subprocess.run([sys.executable, "-B", str(SCRIPTS / script), *args], cwd=self.root,
                           env=dict(os.environ, PYTHONUTF8="1"), capture_output=True, encoding="utf-8")
        self.assertEqual(p.returncode, 0 if success else 2, p.stderr + p.stdout)
        return p.stderr

    def record(self, *extra, success=True):
        (self.root / "input.json").write_text(json.dumps(self.spec), encoding="utf-8")
        return self.command("record", "--spec", "input.json", "--output", "actual.json", *extra, success=success)

    def crop(self, order, name, *extra, success=True):
        return self.command("crop", "--actual", "actual.json", "--order", str(order),
                            "--output", name, *extra, success=success)

    def compare(self, items, success=True):
        (self.root / "items.json").write_text(json.dumps(items), encoding="utf-8")
        return self.command("--spec", "items.json", "--output", "sheet.png", script="compare_panels.py",
                            success=success)

    def test_record_preview_and_reuse(self):
        original = self.image.read_bytes()
        self.record("--preview", "review/位置.png")
        data = json.loads((self.root / "actual.json").read_text(encoding="utf-8"))
        self.assertEqual(data["size"], [40, 60])
        self.assertEqual(data["sha256"], hashlib.sha256(original).hexdigest())
        self.assertEqual(data["panels"][1],
                         dict(order=2, polygon=[[6, 30], [26, 30], [26, 50], [6, 50]]))
        self.assertEqual(self.image.read_bytes(), original)
        with Image.open(self.root / "review/位置.png") as view:
            self.assertEqual(view.size, (40, 60))
            self.assertNotEqual(view.getpixel((6, 40))[:3], (255, 0, 0))
        self.crop(2, "review/手元.png", "--region", "0.25", "0", "0.75", "0.5")
        with Image.open(self.root / "review/手元.png") as result:
            self.assertEqual(result.size, (10, 10))
            self.assertEqual(result.getpixel((0, 0)), (255, 0, 0, 255))
        self.compare([dict(page=4, order=2, actual="actual.json", region=[0.25, 0, 0.75, 0.5])])
        with Image.open(self.root / "sheet.png") as sheet:
            self.assertEqual(sheet.getpixel((230, 550)), (255, 0, 0))

    def test_diagonal_masks_do_not_leak_or_overlap(self):
        self.record()
        self.crop(1, "top.png")
        self.crop(3, "bottom.png")
        with Image.open(self.root / "top.png") as top, Image.open(self.root / "bottom.png") as bottom:
            self.assertEqual(top.size, (20, 20))
            self.assertEqual(top.getpixel((1, 17)), (0, 0, 0, 0))
            self.assertEqual(bottom.getpixel((1, 17)), (0, 0, 255, 255))
            for x in range(20):
                for y in range(20):
                    self.assertEqual(top.getpixel((x, y))[3] + bottom.getpixel((x, y))[3], 255)
        self.crop(1, "empty.png", "--region", "0", "0.8", "0.2", "1", success=False)
        self.assertFalse((self.root / "empty.png").exists())

    def test_no_fallback_when_page_or_version_differs(self):
        self.record()
        item = dict(page=4, order=2, actual="actual.json")
        for update in (dict(page=5), dict(order=4), dict(offset=[0, 2]), dict(image="原稿.png"),
                       dict(layout="layout.json")):
            self.compare([dict(item, **update)], success=False)
        Image.new("RGB", (40, 60), "green").save(self.image)
        self.assertIn("SHA-256", self.crop(2, "old.png", success=False))
        self.assertIn("SHA-256", self.compare([item], success=False))
        self.assertFalse((self.root / "old.png").exists())
        self.assertFalse((self.root / "sheet.png").exists())

    def test_overlap_belongs_to_the_earlier_panel(self):
        self.spec["panels"] = [dict(order=2, rect=[0, 0, 40, 60]),
                               dict(order=1, rect=[6, 30, 26, 50])]
        self.record()
        self.crop(2, "back.png")
        with Image.open(self.root / "back.png") as back:
            self.assertEqual(back.getpixel((10, 35)), (0, 0, 0, 0))
            self.assertEqual(back.getpixel((26, 35)), (0, 0, 255, 255))
        self.compare([dict(page=4, order=2, actual="actual.json",
                           region=[0.25, 0.55, 0.5, 0.75])], success=False)

    def test_reject_unsafe_paths_overwrite_and_invalid_geometry(self):
        self.record("--preview", "原稿.png", success=False)
        self.record("--preview", "../outside.png", success=False)
        self.assertFalse((self.root / "actual.json").exists())
        self.assertFalse((self.root.parent / "outside.png").exists())
        valid = self.spec["panels"]
        for panels in ([valid[0], valid[0]], [valid[0], dict(valid[0], order=4)],
                       [dict(order=1, rect=[3, 3, 3, 6])],
                       [dict(order=1, rect=[0, 0, 41, 60])], [dict(order=1, rect=[False, 0, 2, 3])],
                       [dict(order=1, polygon=[[0, 0], [15, 15], [0, 15], [10, 0]])]):
            self.spec["panels"] = panels
            self.record(success=False)
            self.assertFalse((self.root / "actual.json").exists())
        self.spec["panels"] = valid
        self.record()
        self.record(success=False)
        self.crop(2, "原稿.png", success=False)
        self.crop(2, "../outside.png", success=False)
        self.assertFalse((self.root.parent / "outside.png").exists())
