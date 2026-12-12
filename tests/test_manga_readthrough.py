"""通読・原文・組版下書き・反復コマ比較の受け渡し。"""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "manga-enhanced-panel-layout"
COMPARE = ROOT / "templates" / "manga-project" / "scripts" / "compare_panels.py"


class ReadThroughTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.data = {
            "adopted": 2, "cast": ["凛", "メイ"],
            "proposals": [
                {"title": "無言", "panels": [{"index": 1, "bbox": [0, 0, 1, 1]}]},
                {"title": "再会", "panels": [
                    {"index": 1, "bbox": [0, 0, 1, 1], "characters": 2, "shot": "medium shot",
                     "figures": [{"who": "凛", "x": 0.3}, {"who": "メイ", "x": 0.65}]}],
                 "balloons": [{"id": "a", "panel": 1, "speaker": 1, "text": "旧稿",
                               "bbox": [0.75, 0.1, 0.125, 0.25]}]}
            ]}
        self.write("page.json", self.data)
        self.write("lines.json", {"lines": {"a": {"who": "メイ", "text": "ただいま"}}})

    def write(self, name, data):
        (self.root / name).write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")

    def command(self, script, *args, success=True):
        p = subprocess.run([sys.executable, "-B", str(script), *args], cwd=self.root, capture_output=True,
                           encoding="utf-8", env=dict(os.environ, PYTHONUTF8="1", PANEL_SKILL_LOG=""))
        self.assertEqual(p.returncode == 0, success, p.stderr + p.stdout)
        return p

    def sync(self, *args, version="v1", success=True):
        return self.command(SKILL / "sync_dialogue.py", "--source", "lines.json", "--out", version,
                            *args, "page.json", success=success)

    def test_same_source_across_outputs(self):
        self.sync("--reader", "--sheets", "--canvas", "800", "1200")
        folder = self.root / "v1" / "page-001"
        layout = json.loads((folder / "layout.json").read_text(encoding="utf-8"))
        self.assertEqual(layout["title"], "再会")
        self.assertEqual(layout["balloons"][0]["speaker"], 2)
        spec = json.loads((folder / "typeset-draft.json").read_text(encoding="utf-8"))
        self.assertEqual(spec["layout"], "v1/page-001/layout.json")
        self.assertEqual(spec["balloons"][0], dict(id="a", panel=1, order=1, speaker="メイ",
                                                 kind="speech", text="ただいま", center=[650, 270]))
        self.assertTrue((folder / "reference.png").is_file())
        with Image.open(self.root / "v1/reader/display/page-001.png") as im:
            self.assertEqual(im.width, 390)
            self.assertEqual(im.getchannel("R").tobytes(), im.getchannel("B").tobytes())
        self.write("lines.json", {"lines": {"a": {"who": "凛", "text": "おかえり"}}})
        self.sync("--previous", "v1", version="v2")
        report = (self.root / "v2/dialogue.md").read_text(encoding="utf-8")
        self.assertIn("|凛|おかえり|", report)
        self.assertIn("- a　p1 コマ1", report)
        self.assertIn("メイ「ただいま」 → p1 コマ1 1番目 凛「おかえり」", report)
        self.sync(success=False)
        self.assertIn("ただいま", (self.root / "v1/dialogue.md").read_text(encoding="utf-8"))

    def test_ambiguous_data_stops_before_output(self):
        self.data.pop("adopted")
        self.write("page.json", self.data)
        self.sync(success=False)
        self.data["adopted"] = 2
        bs = self.data["proposals"][1]["balloons"]
        bs.append(bs[0])
        self.write("page.json", self.data)
        self.sync(success=False)
        self.assertFalse((self.root / "v1").exists())

    def test_text_only_routes_keep_originals_and_do_not_render(self):
        self.write("page.json", {"direct": "page", "notes": "非公開情報", "panels": [
            {"art": "手元のアップ", "lines": ["a"]}, {"art": "反応を大きく"}]})
        self.sync("--reader", "--sheets", "--canvas", "800", "1200")
        out = self.root / "v1"
        prompt = (out / "page-001-prompt.txt").read_text(encoding="utf-8")
        self.assertIn("メイ「ただいま」", prompt)
        self.assertIn("文字なし", prompt)
        self.assertNotIn("非公開情報", prompt)
        self.assertFalse((out / "reader").exists())
        self.assertFalse((out / "page-001").exists())
        self.assertFalse((out / "page-001.png").exists())
        self.write("page.json", {"direct": "panels", "panels": [
            {"art": "引き", "notes": "非公開情報"}, {"art": "寄り", "lines": ["a"]}]})
        self.sync("--previous", "v1", version="v2")
        art = json.loads((self.root / "v2/page-001-art.json").read_text(encoding="utf-8"))
        self.assertEqual(art, ["引き", "寄り"])
        report = (self.root / "v2/dialogue.md").read_text(encoding="utf-8")
        self.assertIn("p1 コマ2 1番目 メイ「ただいま」", report)

    def test_mixed_route_preserves_page_numbers(self):
        self.write("first.json", {"direct": "page", "panels": [{"art": "遠景"}]})
        self.command(SKILL / "sync_dialogue.py", "--source", "lines.json", "--out", "mixed",
                     "--reader", "first.json", "page.json")
        out = self.root / "mixed"
        self.assertTrue((out / "page-001-prompt.txt").is_file())
        self.assertTrue((out / "reader/display/page-002.png").is_file())
        self.assertFalse((out / "reader/display/page-001.png").exists())
        selected = json.loads((out / "selected.json").read_text(encoding="utf-8"))
        self.assertEqual(selected["a"]["page"], 2)

    def test_direct_rejects_missing_art_and_bad_line_ids(self):
        for panels in ([], [{}], [{"art": "  "}], [{"art": "引き", "lines": ["unknown"]}],
                       [{"art": "寄り", "lines": ["a", "a"]}]):
            self.write("page.json", {"direct": "page", "panels": panels})
            self.sync(success=False)
            self.assertFalse((self.root / "v1").exists())

    def test_comparison_order_scaling_and_limits(self):
        self.sync("--canvas", "800", "1200")
        items = []
        for number, color in enumerate(("red", "blue"), 1):
            image_path = f"{number}.png"
            Image.new("RGB", (160, 240), color).save(self.root / image_path)
            items.append(dict(page=number, order=1, image=image_path, layout="v1/page-001/layout.json",
                              region=[0.25, 0.25, 0.75, 0.75]))
        self.write("items.json", items)
        self.command(COMPARE, "--spec", "items.json", "--output", "compare.png")
        with Image.open(self.root / "compare.png") as im:
            self.assertEqual(im.getpixel((690, 210)), (255, 0, 0))
            self.assertEqual(im.getpixel((230, 550)), (0, 0, 255))
        self.command(COMPARE, "--spec", "items.json", "--output", "compare.png", success=False)
        items[0]["region"] = [-1, 0, 1, 1]
        self.write("items.json", items)
        self.command(COMPARE, "--spec", "items.json", "--output", "invalid.png", success=False)
        self.assertFalse((self.root / "invalid.png").exists())
