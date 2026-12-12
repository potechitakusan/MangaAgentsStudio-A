"""通読用の図だけで、無言のコマの手掛かりを表す。"""
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from PIL import Image


SKILL = Path(__file__).resolve().parents[1] / "skills" / "manga-enhanced-panel-layout"
sys.path.insert(0, str(SKILL))
try:
    import render
    from reader_visuals import check_visuals, draw_visual
finally:
    sys.path.pop(0)


def page(**kwargs):
    return {"panels": [{"index": 1, "bbox": [0, 0, 1, 1], "characters": 0,
                        "role": "insert", "background": "none", **kwargs}]}


def icon(kind, **kwargs):
    item = dict(kind=kind, **kwargs)
    assets = check_visuals({"index": 1, "visuals": [item]})
    image = Image.new("L", (240, 240), "white")
    draw_visual(image, item, (0, 0, 240, 240), assets)
    return image.resize((88, 88), Image.LANCZOS).tobytes()


class SilentPanelsTest(unittest.TestCase):
    def test_silhouettes_and_identity_at_small_size(self):
        icons = {icon(kind) for kind in ("hand", "eye", "box", "oval")}
        self.assertEqual(len(icons), 4)
        self.assertTrue(all(min(pixels) < 100 for pixels in icons))
        for kind in ("box", "oval"):
            self.assertNotEqual(icon(kind), icon(kind, mark="dot"))
            self.assertNotEqual(icon(kind), icon(kind, rotate=90))

    def test_project_asset_reused_with_transparency_and_transform(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(Path, "cwd", return_value=Path(tmp)):
            src = "assets/reader/subject-01.png"
            path = Path(tmp) / src
            path.parent.mkdir(parents=True)
            art = Image.new("RGBA", (100, 50))
            art.paste("red", (0, 0, 50, 50))
            art.save(path)
            self.assertNotEqual(icon("asset", src=src), icon("asset", src=src, flip=True))
            self.assertNotEqual(icon("asset", src=src), icon("asset", src=src, rotate=90))
            item = dict(kind="asset", src=src, size=0.4)
            data = page(visuals=[dict(kind="box", size=0.6), item])
            assets = check_visuals(data["panels"][0])
            check_visuals(page(visuals=[dict(item, x=0.75)])["panels"][0], assets)
            self.assertEqual(list(assets), [src])
            reader = render.render(data, reader_cast={}, reader_assets=assets)
            y = render.H // 2
            r, g, b = reader.getpixel((render.W // 2 - 80, y))
            self.assertEqual(r, g)
            self.assertEqual(g, b)
            self.assertGreater(r, 0)
            self.assertLess(r, 255)
            self.assertEqual(reader.getpixel((render.W // 2 + 80, y)), (0, 0, 0))
            # 素材が見つからないときも、通読版以外は素材を読まない。
            data["panels"][0]["visuals"][1]["src"] = "assets/reader/missing.png"
            self.assertEqual(render.render(data).tobytes(), render.render(page()).tobytes())

    def test_project_asset_rejects_nonlocal_and_invalid_images(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(Path, "cwd", return_value=Path(tmp)):
            root = Path(tmp)
            folder = root / "assets" / "reader"
            folder.mkdir(parents=True)
            Image.new("RGB", (4, 4)).save(root / "private.png")
            (folder / "invalid.png").write_bytes(b"invalid")
            Image.new("L", (2049, 5)).save(folder / "wide.png")
            for src in ("private.png", "assets/reader/../../private.png", "assets/reader/.private/data.png",
                        "https://example.invalid/file.png", str(root / "private.png"), "assets/reader/invalid.png",
                        "assets/reader/wide.png", "assets/reader/missing.png", None, []):
                with self.subTest(src=src), self.assertRaises(ValueError):
                    check_visuals({"visuals": [{"kind": "asset", "src": src}]})

    def test_motion_and_gaze_follow_target(self):
        for kind in ("hand", "eye"):
            directions = {icon(kind, to=p) for p in ([0, 0.5], [1, 0.5], [0.5, 0], [0.5, 1])}
            self.assertEqual(len(directions), 4)
            self.assertEqual(icon(kind, to=[0, 0.5]), icon(kind, to=[0, 0.5], facing="right"))

    def test_no_labels_no_empty_box_no_change_to_annotation(self):
        item = {"kind": "oval", "x": 0.2, "size": 0.2}
        full = page(visuals=[item])
        annotated = render.render(page())
        self.assertEqual(annotated.tobytes(), render.render(full).tobytes())
        reader = render.render(full, reader_cast={})
        self.assertEqual(reader.getpixel((render.W // 2, render.H // 2)), (255, 255, 255))
        self.assertNotEqual(reader.tobytes(), render.render(page(), reader_cast={}).tobytes())
        secret = page(visuals=[dict(item, label="謎の答え", id="a")], content="結末", why="狙い")
        self.assertEqual(reader.tobytes(), render.render(secret, reader_cast={}).tobytes())

    def test_tilted_polygon_clips_oversize_visual(self):
        data = page(poly=[[0.1, 0.1], [0.9, 0.1], [0.1, 0.9]], tilt="slight", frameless=True,
                    visuals=[{"kind": "box", "size": 2}])
        image = render.render(data, reader_cast={})
        self.assertEqual(image.getpixel((round(render.W * 0.4), round(render.H * 0.4))), (0, 0, 0))
        self.assertEqual(image.getpixel((round(render.W * 0.6), round(render.H * 0.6))), (255, 255, 255))

    def test_invalid_input(self):
        for items in (None, {}, ["oval"], [{}], [dict(kind="box", mark="name")],
                      [dict(kind="eye", to=[0.5, 0.5])], [dict(kind="hand", to=[1, 2])],
                      [dict(kind="box", x=False)], [dict(kind="hand", size=0)],
                      [dict(kind="oval", flip=1)], [dict(kind="box", rotate=500)],
                      [dict(kind="eye", to=[1, 1], flip=True)], [dict(kind="asset")],
                      [dict(kind="oval", size=float("inf"))], [dict(kind="unknown")]):
            with self.subTest(items=items), self.assertRaisesRegex(ValueError, "コマ3"):
                check_visuals({"index": 3, "visuals": items})

    def test_reader_keeps_original_page_numbers_across_gaps(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source, out = root / "page.json", root / "reader"
            source.write_text(json.dumps(page()), encoding="utf-8")
            args = ["render.py", "--reader", "--out", str(out), "--page-numbers"]
            with contextlib.redirect_stderr(io.StringIO()), contextlib.redirect_stdout(io.StringIO()):
                for raw in ("", "1", "1,2,3", "1,1", "4,3", "0,1", "-1,2", "a,3", "1.5,2"):
                    with self.subTest(raw=raw), patch.object(sys, "argv", args + [raw, str(source), str(source)]):
                        with self.assertRaises(SystemExit):
                            render.reader_main()
                        self.assertFalse(out.exists())
                with patch.object(sys, "argv", args + ["2,5", str(source), str(source)]):
                    render.reader_main()
            for folder in (out, out / "display"):
                self.assertEqual(sorted(p.name for p in folder.glob("*.png")), ["page-002.png", "page-005.png"])

    def test_reader_only_checks_selected_panels_before_writing(self):
        with tempfile.TemporaryDirectory() as temp:
            source, out = Path(temp) / "p.json", Path(temp) / "reader"
            data = {"adopted": 1, "proposals": [page(visuals=[{"kind": "unknown"}]),
                                                page(visuals=[{"kind": "box", "size": 0.09, "mark": "dot"}])]}
            source.write_text(json.dumps(data), encoding="utf-8")
            args = ["render.py", "--reader", "--out", str(out), str(source)]
            with patch.object(sys, "argv", args), contextlib.redirect_stderr(io.StringIO()) as errors:
                with self.assertRaises(SystemExit):
                    render.reader_main()
                self.assertIn("コマ1", errors.getvalue())
                self.assertFalse(out.exists())
                data["adopted"] = 2
                source.write_text(json.dumps(data), encoding="utf-8")
                with contextlib.redirect_stdout(io.StringIO()):
                    render.reader_main()
                self.assertIn("縮小版で小さく", errors.getvalue())
            with Image.open(out / "display" / "page-001.png") as image:
                self.assertEqual(image.width, 390)
                self.assertEqual(image.getchannel("R").tobytes(), image.getchannel("B").tobytes())
