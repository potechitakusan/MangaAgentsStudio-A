"""PixAIのモデルの一覧の読込と、公式のモデル照会APIからの登録を、外部通信なしで検証する。"""

import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "templates" / "manga-project" / "scripts"))

import pixai_api as api
import pixai_models as pm


def api_model(kind="MMDIT26B_MODEL", use="COMMERCIAL", version_id="2024383379556065549", **extra):
    """公式のモデル照会API（GET /v2/generation-model/{id}）の応答。"""
    usage = ["shareImagesOnline", "personalUses"] + (["commercialUses"] if use == "COMMERCIAL" else [])
    return {"id": "2024383378759147749", "title": "Sample", "type": kind, "permittedUse": use, "usagePermissions": usage,
            "nsfwStatus": "not_nsfw", "latestAvailableVersionId": version_id, **extra}


def api_version(version_id="2024383379556065549", model_id="2024383378759147749", **extra):
    """公式のモデル照会API（GET /v2/generation-model-version/{id}）の応答。"""
    return {"id": version_id, "modelId": model_id, "name": "v1", "status": "available", "extra": {}, **extra}


def info_of(kind="MMDIT26B_MODEL", use="COMMERCIAL", **version):
    return pm.model_info(api_model(kind, use), api_version(**version))


class PixaiModelsTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, True)
        (self.root / "project.json").write_text("{}", encoding="utf-8")

    def test_bundled_catalog_has_official_models(self):
        self.assertEqual(api.MODELS["tsubaki2"]["id"], "1983308862240288769")
        self.assertEqual(api.MODELS["tsubaki3"]["default_mode"], "pro")
        self.assertEqual(api.MODELS["tsubaki3-5"]["id"], "2084181602237314823")
        self.assertFalse(api.MODELS["tsubaki3-5"]["stylePreset"])  # 公式プリセットが無視されることを実測
        self.assertTrue(all(m["commercialUse"] for m in api.MODELS.values()))
        self.assertFalse(api.supports(api.MODELS["tsubaki"]["id"], "dit", "mode"))  # 公式に mode は Tsubaki.2・Tsubaki.3 系だけ
        self.assertTrue(api.supports("1234567890", "dit", "mode"))  # 一覧にないDiTは種類で判断する
        self.assertFalse(api.supports(api.MODELS["tsubaki2"]["id"], "dit", "controlnet"))  # 403 を確認済み
        self.assertTrue(api.supports(api.MODELS["haruka2"]["id"], "sdxl", "controlnet"))
        self.assertFalse(api.supports(api.MODELS["tsubaki2"]["id"], "dit", "inpaint"))  # 400 を確認済み
        self.assertTrue(api.supports(api.MODELS["tsubaki3"]["id"], "dit", "inpaint"))
        with self.assertRaises(api.ClientError):  # 拒否を確認済みの mode
            api.prepare_request_data(self.root, {"api": "v2", "body": {"modelVersionId": api.MODELS["tsubaki3"]["id"], "prompt": "1girl",
                                                                       "aspectRatio": "2:3", "mode": "lite"}})
        with self.assertRaises(api.ClientError):
            api.prepare_request_data(self.root, {"api": "v2", "body": {"modelVersionId": api.MODELS["tsubaki"]["id"], "prompt": "1girl",
                                                                       "aspectRatio": "2:3", "mode": "standard"}})

    def test_parse_url_forms(self):
        self.assertEqual(pm.parse_url("https://pixai.art/ja/model/2024383378759147749/2024383379556065549"),
                         ("2024383378759147749", "2024383379556065549"))
        self.assertEqual(pm.parse_url("https://pixai.art/model/1884107375027888751-Tsubaki"), ("1884107375027888751", None))
        self.assertEqual(pm.parse_url("2024383378759147749"), ("2024383378759147749", None))
        with self.assertRaises(pm.ModelError):
            pm.parse_url("https://example.com/model/2024383378759147749")

    def test_entry_from_api_by_kind(self):
        info = info_of()
        self.assertEqual((info["id"], info["pixaiType"]), ("2024383379556065549", "MMDIT26B_MODEL"))
        entry = pm.catalog_entry(info)
        self.assertEqual((entry["type"], entry["mode"], entry["style"], entry["commercialUse"], entry["api"], entry["modelFocus"]),
                         ("dit", True, True, True, "未検証", False))
        entry = pm.catalog_entry(info_of("SDXL_MODEL", "PERSONAL"))
        self.assertEqual((entry["type"], entry["mode"], entry["commercialUse"]), ("sdxl", False, False))
        self.assertFalse(pm.catalog_entry(info_of("DIT7B_MODEL"))["mode"])
        with self.assertRaises(pm.ModelError):  # LoRA はモデルとして登録しない
            pm.catalog_entry(info_of("SDXL_LORA"))
        info = info_of(extra={"compatibility": {"negativePrompt": False}, "capabilities": ["male-characters", "female-characters"]})
        entry = pm.catalog_entry(info)
        self.assertFalse(entry["negativePrompt"])
        self.assertTrue(entry["modelFocus"])  # Tsubaki 3.5 系は capabilities で Model Focus に対応
        with self.assertRaises(pm.ModelError):  # 版が別のモデルのもの
            pm.model_info(api_model(), api_version(model_id="1111111111"))
        with self.assertRaises(pm.ModelError):
            pm.model_info({}, {})

    def test_fetch_model_uses_latest_version_when_url_has_none(self):
        calls = []

        def fake(path):
            calls.append(path)
            return api_model(version_id="2024383379556065549") if path.startswith("generation-model/") else api_version()
        with patch.object(pm, "fetch_json", side_effect=fake):
            model, version = pm.fetch_model("2024383378759147749", None)
        self.assertEqual(calls, ["generation-model/2024383378759147749", "generation-model-version/2024383379556065549"])
        self.assertEqual(pm.model_info(model, version)["id"], "2024383379556065549")

    def test_add_writes_project_catalog_and_main_never_fetches_for_list(self):
        info = pm.model_info(api_model(version_id="9999999999"), api_version("9999999999"))
        pm.add(self.root, "sample", info, False)
        catalog = json.loads((self.root / api.MODELS_FILE).read_text(encoding="utf-8"))
        self.assertEqual(catalog["models"]["sample"]["id"], "9999999999")
        with self.assertRaises(pm.ModelError):
            pm.add(self.root, "sample", info, False)
        with self.assertRaises(pm.ModelError):  # 同じバージョンIDを別名で重ねない
            pm.add(self.root, "sample2", info, False)
        with self.assertRaises(pm.ModelError):
            pm.add(self.root, "Bad Name", info, False)
        self.assertEqual(api.load_models(self.root / api.MODELS_FILE)["sample"]["type"], "dit")
        with patch.object(pm, "fetch_json") as fetch:
            self.assertEqual(pm.main(["list"]), 0)
        fetch.assert_not_called()


class PixaiLoraRecordTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.root, True)
        (self.root / "project.json").write_text("{}", encoding="utf-8")

    def lora_api(self, base_type, version_id="5555555555", use="PERSONAL"):
        return (api_model("SDXL_LORA" if base_type == "SDXL_MODEL" else "LORA", use, version_id),
                api_version(version_id, extra={"triggerWords": "mio"}, loraBaseModelType=base_type))

    def test_records_once_and_checks_base_model(self):
        fetch = Mock(return_value=self.lora_api("MMDIT26A_MODEL"))
        version_id, record, fetched = pm.lora(self.root, "https://pixai.art/model/2024383378759147749/5555555555", False, fetch)
        self.assertEqual((version_id, record["baseModelType"], record["commercialUse"], fetched), ("5555555555", "MMDIT26A_MODEL", False, True))
        _, _, fetched = pm.lora(self.root, "https://pixai.art/model/2024383378759147749/5555555555", False, fetch)
        self.assertFalse(fetched)  # 記録済みは取り直さない
        self.assertEqual(fetch.call_count, 1)
        notes = api.lora_notes(self.root, api.MODELS["tsubaki3"]["id"], ["5555555555"])
        self.assertTrue(any("種類 MMDIT26A_MODEL" in n for n in notes))  # Tsubaki.2 系のLoRAを Tsubaki.3 に付けた
        self.assertTrue(any("商用利用" in n for n in notes))
        self.assertFalse(any("種類" in n for n in api.lora_notes(self.root, api.MODELS["tsubaki2"]["id"], ["5555555555"])))
        self.assertTrue(any("未確認" in n for n in api.lora_notes(self.root, api.MODELS["tsubaki2"]["id"], ["6666666666"])))
        with self.assertRaises(pm.ModelError):  # モデルのページはLoRAとして記録しない
            pm.lora(self.root, "https://pixai.art/model/2024383378759147749/7777777777", False,
                    Mock(return_value=(api_model(version_id="7777777777"), api_version("7777777777"))))


class PixaiMaskTests(unittest.TestCase):
    def test_mask_is_white_inside_and_same_size(self):
        import pixai_mask
        mask = pixai_mask.make_mask((100, 80), [(10, 10, 50, 40)], [], 0)
        self.assertEqual((mask.size, mask.getpixel((30, 25)), mask.getpixel((90, 70))), ((100, 80), 255, 0))


if __name__ == "__main__":
    unittest.main()
