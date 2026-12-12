"""字コンテの状態・参照の継承と、制作メモの分離。"""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from PIL import Image


SCRIPT = Path(__file__).resolve().parents[1] / "templates/manga-project/scripts/prop_states.py"


class PropStatesTest(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.path = self.root / "docs/production/prop-states.json"
        self.path.parent.mkdir(parents=True)
        for i, name in enumerate(("face", "start", "moved", "latest", "today", "future")):
            Image.new("RGB", (4, 4), (0, 0, i)).save(self.root / f"{name}.png")
        self.events = [
            {"at": [1, 1], "state": "位置A", "adopted": "start.png"},
            {"at": [2, 2], "state": "位置B", "avoid": "位置A", "adopted": "moved.png"},
            {"at": [2, 3], "adopted": "latest.png"},
            {"at": [3, 2], "adopted": "today.png"},
            {"at": [3, 4], "state": "位置A"},
            {"at": [4, 1], "state": "位置B", "avoid": "位置A", "adopted": "future.png"},
        ]
        self.data = {"appearance": {"人物A": "face.png"}, "props": {"対象A": self.events},
                     "states": {"天候": [{"at": [3, 3], "state": "晴れ"}]},
                     "notes": {"人物間の関係": [{"at": [1, 1], "state": "未開示"},
                                                {"at": [3, 2], "state": "互いの事情を知る"}]}}

    def query(self, *args, success=True):
        self.path.write_text(json.dumps(self.data, ensure_ascii=False), encoding="utf-8-sig")
        result = subprocess.run([sys.executable, "-B", str(SCRIPT), *args], cwd=self.root,
                                capture_output=True, encoding="utf-8", env=dict(os.environ, PYTHONUTF8="1"))
        self.assertEqual(result.returncode == 0, success, result.stderr + result.stdout)
        if not success:
            self.assertFalse(result.stdout)
        return result.stdout

    def test_whole_page_uses_only_prior_pages_and_lists_changes(self):
        result = self.query("--page", "3")
        self.assertIn("1〜3コマ目　対象A　位置B", result)
        self.assertIn("4コマ目以降　対象A　位置A", result)
        self.assertIn("3コマ目以降　天候　晴れ", result)
        self.assertEqual(result.count("元の位置（位置A）"), 1)
        self.assertLess(result.index("face.png"), result.index("【画面に見える状態】"))
        self.assertIn("latest.png", result)
        self.assertIn("start.png", result)
        for other in ("moved.png", "today.png", "future.png", "人物間の関係", "未開示", "互いの事情を知る"):
            self.assertNotIn(other, result)

    def test_specific_panel_uses_preceding_accepted_crop_and_exact_state(self):
        result = self.query("--page", "3", "--order", "3", "--prop", "対象A")
        self.assertIn("位置B", result)
        self.assertIn("元の位置（位置A）", result)
        self.assertIn("today.png", result)
        for other in ("晴れ", "start.png", "latest.png", "future.png"):
            self.assertNotIn(other, result)
        result = self.query("--page", "2", "--order", "2")
        self.assertIn("同じ状態の採用画像なし", result)
        self.assertNotIn("晴れ", result)
        self.assertNotIn("start.png", result)
        self.assertNotIn("moved.png", result)
        self.events[1]["avoid"] = "別の場所"
        self.assertNotIn("today.png", self.query("--page", "4", "--order", "1"))

    def test_storyboard_states_need_no_layout_or_reference(self):
        self.data = {"states": {
            "衣装": [{"at": [1, 1], "state": "長袖"}, {"at": [2, 1], "state": "袖をまくる"}],
            "光": [{"at": [2, 1], "state": "夕方の斜光"}],
            "背景": [{"at": [2, 3], "state": "暗転"}]}}
        result = self.query("--page", "3", "--subject", "衣装", "--subject", "光")
        self.assertIn("袖をまくる", result)
        self.assertIn("夕方の斜光", result)
        for other in ("長袖", "元の位置", "背景", "暗転"):
            self.assertNotIn(other, result)

    def test_notes_are_isolated_by_mode_and_reading_order(self):
        result = self.query("--page", "3", "--order", "1", "--notes-only")
        self.assertIn("未開示", result)
        for other in ("互いの事情を知る", "位置B", "face.png", "latest.png"):
            self.assertNotIn(other, result)
        self.query("--page", "3", "--subject", "人物間の関係", success=False)
        self.query("--page", "3", "--notes-only", "--subject", "対象A", success=False)
        self.data = {"notes": self.data["notes"]}
        self.assertNotIn("互いの事情を知る", self.query("--page", "4"))
        self.assertIn("互いの事情を知る", self.query("--page", "4", "--notes-only"))
        self.data["notes"]["人物間の関係"][0]["adopted"] = "face.png"
        self.query("--page", "1", "--notes-only", success=False)

    def test_conflicting_roles_are_refused_even_under_different_names(self):
        (self.root / "copy.png").write_bytes((self.root / "start.png").read_bytes())
        self.data["appearance"]["人物A"] = "copy.png"
        self.query("--page", "2", success=False)
        self.data.pop("appearance")
        self.events[1]["adopted"] = "start.png"
        self.query("--page", "3", success=False)

    def test_conflicting_track_names_are_refused(self):
        self.data["states"]["対象A"] = [{"at": [1, 1], "state": "位置C"}]
        self.query("--page", "1", success=False)

    def test_bad_position_unknown_prop_and_bad_files(self):
        self.query("--page", "0", success=False)
        self.query("--page", "3", "--prop", "未登録", success=False)
        self.query("--page", "2", "--spec", str(self.path), success=False)
        self.events[0]["at"] = [2, 2]
        self.query("--page", "3", success=False)
        self.events[0] = {"at": [1, 1], "adopted": "start.png"}
        self.query("--page", "3", success=False)
        self.events[0] = {"at": [1, 1], "state": "位置A", "adopted": "../start.png"}
        self.query("--page", "3", success=False)
