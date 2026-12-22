"""PixAIのモデルの一覧（config/pixai-models.json）を表示し、一覧にないモデルをモデルページのURLから登録する。

  python -X utf8 scripts/pixai_models.py list                                   # 一覧（通信なし）
  python -X utf8 scripts/pixai_models.py info --url <モデルページのURL>          # バージョンID・種類・利用条件を表示（登録しない）
  python -X utf8 scripts/pixai_models.py add <名前> --url <モデルページのURL>     # 作品の一覧へ登録する
  python -X utf8 scripts/pixai_models.py lora --url <LoRAのページのURL>           # LoRAの元モデル・利用条件を作品に記録する

LoRAの記録（config/pixai-loras.json）は、１回確かめたら取り直さない（--refresh で取り直す）。
pixai_api.py は送信前の確認で、この記録だけを使って LoRA と生成モデルの組み合わせを点検する（通信しない）。

URLは https://pixai.art/model/<モデルID> か、版のタブを押した https://pixai.art/model/<モデルID>/<バージョンID>。
モデルIDの数字だけでもよい。版を指定しなければ、モデルの最新の使える版（latestAvailableVersionId）を使う。
PixAIの公式のモデル照会API（GET https://api.pixai.art/v2/generation-model/{id}・/v2/generation-model-version/{id}）を
キーなしで２回まで呼ぶ（キーを送らない・ログインしない・画像生成しない・クレジットを使わない）。
以前はモデルページの埋め込みデータを読んでいたが、2026-12-21にページの形式が変わって読めなくなったため、公式APIに切り替えた。
照会に失敗した場合は、利用者にモデルページで版のタブを押したURLを写してもらい、pixai_compose.py の --model-version-id と --model-type で指定する。
"""
from __future__ import annotations

import argparse
from datetime import date
import json
from pathlib import Path
import re
import sys
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pixai_api as api  # noqa: E402

API_ROOT = "https://api.pixai.art/v2"
MAX_RESPONSE = 4 * 1024 * 1024
MODEL_URL = re.compile(r"(?:https://pixai\.art(?:/[a-z]{2}(?:-[A-Za-z]{2,4})?)?/model/)?([0-9]{6,30})(?:-[^/?#]*)?(?:/([0-9]{6,30}))?/?(?:[?#].*)?")
NAME = re.compile(r"[a-z0-9][a-z0-9.-]{0,40}")


class ModelError(Exception):
    pass


def parse_url(value: str) -> tuple[str, str | None]:
    match = MODEL_URL.fullmatch(value.strip())
    if not match:
        raise ModelError("URLは https://pixai.art/model/<モデルID>[/<バージョンID>] か、モデルIDの数字にしてください。")
    return match.group(1), match.group(2)


def fetch_json(path: str) -> dict:
    """公式のモデル照会APIを１回呼ぶ（キーなし）。"""
    request = Request(f"{API_ROOT}/{path}", headers={"User-Agent": "MangaAgentsStudio-PixAI/1", "Accept": "application/json"})
    try:
        with urlopen(request, timeout=30) as response:
            body = response.read(MAX_RESPONSE + 1)
    except HTTPError as error:
        if error.code == 404:
            raise ModelError("モデルが見つかりません（HTTP 404）。URLのモデルID・バージョンIDと、モデルの公開状態を確認してください。") from None
        raise ModelError(f"モデルの情報を取得できませんでした（HTTP {error.code}）。") from None
    except (URLError, OSError):
        raise ModelError("PixAIのAPIへ接続できませんでした。ネットワークと実行環境の接続制限を確認してください。") from None
    if len(body) > MAX_RESPONSE:
        raise ModelError("応答が想定より大きいため読みません。")
    try:
        data = json.loads(body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise ModelError("応答の形式が想定と違います（JSONではない）。") from None
    if not isinstance(data, dict):
        raise ModelError("応答の形式が想定と違います。")
    return data


def fetch_model(model_id: str, version_id: str | None) -> tuple[dict, dict]:
    """（モデル、版）。版を指定しなければ最新の使える版。"""
    model = fetch_json(f"generation-model/{model_id}")
    version_id = version_id or model.get("latestAvailableVersionId")
    if not version_id:
        raise ModelError("このモデルには使える版がありません。")
    return model, fetch_json(f"generation-model-version/{version_id}")


def model_info(model: dict, version: dict) -> dict:
    if not isinstance(model.get("id"), str) or not isinstance(version.get("id"), str):
        raise ModelError("モデルの情報が見つかりません。URLがモデルページか確認してください。")
    if version.get("modelId") != model["id"]:
        raise ModelError("指定の版がこのモデルにありません。版のタブを押したURLを使ってください。")
    vextra = version.get("extra") if isinstance(version.get("extra"), dict) else {}
    compat = vextra.get("compatibility") if isinstance(vextra.get("compatibility"), dict) else {}
    capabilities = vextra.get("capabilities") if isinstance(vextra.get("capabilities"), list) else []
    usage = model.get("usagePermissions") if isinstance(model.get("usagePermissions"), list) else []
    return {"title": model.get("title"), "modelId": model["id"], "id": version["id"], "versionName": version.get("name"),
            "pixaiType": model.get("type") or version.get("modelType") or "", "status": version.get("status"),
            "permittedUse": model.get("permittedUse"), "permissions": {str(p): True for p in usage},
            "isNsfw": model.get("nsfwStatus") not in (None, "not_nsfw"), "negativePrompt": compat.get("negativePrompt", True),
            # Model Focus（male・female）に対応する版は capabilities に male-characters・female-characters がある（Tsubaki 3.5系、2026-12-21確認）
            "modelFocus": any(c in capabilities for c in ("male-characters", "female-characters")),
            "loraBaseModelType": version.get("loraBaseModelType"), "loraBaseModelId": version.get("loraBaseModelId"),
            "triggerWords": vextra.get("triggerWords") or model.get("triggerWords") or ""}


def catalog_entry(info: dict) -> dict:
    """照会した情報から一覧の項目を作る。mode・style は公式文書の「Tsubaki.2・Tsubaki.3 系だけ」から種類で決める。"""
    kind = info["pixaiType"]
    if "LORA" in kind:
        raise ModelError(f"これはLoRA（{kind}）です。バージョンID {info['id']} を .env.pixai の PIXAI_LORA_… に書いてください。")
    if kind == "SDXL_MODEL":
        entry = {"type": "sdxl", "mode": False, "style": False}
    elif kind.startswith("MMDIT26"):  # Tsubaki.2（MMDIT26A）・Tsubaki.3（MMDIT26B）系
        entry = {"type": "dit", "mode": True, "style": True}
    elif "DIT" in kind:
        entry = {"type": "dit", "mode": False, "style": False}
    else:
        raise ModelError(f"画像生成のベースモデルとして扱えない種類です（{kind or '不明'}）。")
    commercial = info["permittedUse"] == "COMMERCIAL" or bool(info["permissions"].get("commercialUses"))
    return {"label": f"{info['title']} {info['versionName']}".strip(), "modelId": info["modelId"], "id": info["id"],
            "versionName": info["versionName"], "pixaiType": kind, **entry, "modelFocus": bool(info.get("modelFocus")),
            "negativePrompt": bool(info["negativePrompt"]),
            "commercialUse": commercial, "permissions": info["permissions"], "api": "未検証", "checked_on": date.today().isoformat(),
            "strengths_ja": "公式のモデル照会APIから登録（pixai_models.py add）"}


def show(info: dict) -> None:
    perms = info["permissions"]
    print(f"モデル: {info['title']}（モデルID {info['modelId']}、種類 {info['pixaiType']}）")
    print(f"版: {info['versionName']}（バージョンID {info['id']}、状態 {info['status']}）")
    print("利用条件: " + ("商用可" if info["permittedUse"] == "COMMERCIAL" or perms.get("commercialUses") else "商用不可")
          + "・オンライン共有" + ("可" if perms.get("shareImagesOnline") else "不明／不可")
          + ("・作者のクレジット表記が必要" if perms.get("shouldCreditAuthor") else "")
          + ("・成人向け" if info["isNsfw"] else ""))
    if info.get("modelFocus"):
        print("Model Focus（--model-focus male|female）に対応")
    if "LORA" in info["pixaiType"]:
        print(f"LoRAの元モデルの種類: {info['loraBaseModelType'] or '不明'}。トリガー語: {info['triggerWords'] or 'なし'}")


def lora_record(info: dict) -> dict:
    if "LORA" not in info["pixaiType"]:
        raise ModelError(f"これはLoRAではありません（{info['pixaiType'] or '種類不明'}）。モデルは add で登録してください。")
    perms = info["permissions"]
    return {"title": f"{info['title']} {info['versionName']}".strip(), "modelId": info["modelId"], "versionName": info["versionName"],
            "pixaiType": info["pixaiType"], "baseModelType": info["loraBaseModelType"], "baseModelId": info["loraBaseModelId"],
            "commercialUse": info["permittedUse"] == "COMMERCIAL" or bool(perms.get("commercialUses")), "permissions": perms,
            "triggerWords": info["triggerWords"], "checked_on": date.today().isoformat(), "source": "公式のモデル照会API（pixai_models.py lora）"}


def save_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(".json.tmp")
    temp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temp.replace(path)


def lora(root: Path, url: str, refresh: bool, fetch=None) -> tuple[str, dict, bool]:
    """（バージョンID、記録、取り直したか）。記録済みなら通信しない。"""
    path = root / api.LORAS_FILE
    data = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {"schema_version": 1, "loras": {}}
    records = data.setdefault("loras", {})
    model_id, version_id = parse_url(url)
    known = version_id if version_id in records else \
        (next((v for v, r in records.items() if r.get("modelId") == model_id), None) if not version_id else None)
    if known and not refresh:
        return known, records[known], False
    info = model_info(*(fetch or fetch_model)(model_id, version_id))
    records[info["id"]] = lora_record(info)
    save_json(path, data)
    return info["id"], records[info["id"]], True


def read_catalog(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {"schema_version": 1, "models": {}}


def add(root: Path, name: str, info: dict, force: bool) -> dict:
    if not NAME.fullmatch(name):
        raise ModelError("名前は英小文字・数字・.・- にしてください（例 my-model2）。")
    path = root / api.MODELS_FILE
    catalog = read_catalog(path)
    models = catalog.setdefault("models", {})
    if name in models and not force:
        raise ModelError(f"{name} は登録済みです。置き換えるなら --force を付けてください。")
    same = [n for n, m in models.items() if m.get("id") == info["id"] and n != name]
    if same:
        raise ModelError(f"このバージョンIDは {same[0]} として登録済みです。")
    entry = catalog_entry(info)
    models[name] = entry
    save_json(path, catalog)
    return entry


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="PixAIのモデルの一覧の表示と登録")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("list", help="一覧を表示する（通信なし）")
    info_cmd = sub.add_parser("info", help="モデルのバージョンID・種類・利用条件を公式APIで表示する（登録しない）")
    info_cmd.add_argument("--url", required=True)
    add_cmd = sub.add_parser("add", help="公式APIで照会して作品の一覧へ登録する")
    add_cmd.add_argument("name", help="--model に使う名前（英小文字・数字・.・-）")
    add_cmd.add_argument("--url", required=True)
    add_cmd.add_argument("--force", action="store_true", help="同じ名前の登録を置き換える")
    lora_cmd = sub.add_parser("lora", help="LoRAの元モデル・利用条件を作品に記録する（記録済みなら通信しない）")
    lora_cmd.add_argument("--url", required=True)
    lora_cmd.add_argument("--refresh", action="store_true", help="記録済みでも照会し直す")
    opts = parser.parse_args(argv)
    root = Path(__file__).resolve().parents[1]
    try:
        if opts.command == "list":
            for name, model in read_catalog(root / api.MODELS_FILE).get("models", {}).items():
                use = "商用可" if model.get("commercialUse") else "商用不可"
                print(f"{name}: {model['label']}（{model['type'].upper()}、modelVersionId {model['id']}、{use}）"
                      f" {model.get('strengths_ja', '')} / API: {model.get('api', '未記入')}")
            return 0
        if opts.command == "lora":
            if not (root / "project.json").is_file():
                raise ModelError("作品プロジェクトの scripts/ から実行してください。")
            version_id, record, fetched = lora(root, opts.url, opts.refresh)
            print(("記録しました" if fetched else "記録済み（照会し直していない。--refresh で照会し直す）") + f"：{api.LORAS_FILE}")
            print(f"LoRA: {record['title']}（バージョンID {version_id}、確認日 {record['checked_on']}）")
            print(f"元モデル: 種類 {record['baseModelType'] or '不明'}" + (f"、モデルID {record['baseModelId']}" if record.get("baseModelId") else ""))
            print("利用条件: " + ("商用可" if record["commercialUse"] else "商用不可（公開・販売の条件を利用者が確認する）"))
            print(f"トリガー語: {record['triggerWords'] or 'なし'}")
            print(f".env.pixai の例: PIXAI_LORA_<名前>=\"{version_id}\"")
            return 0
        model_id, version_id = parse_url(opts.url)
        info = model_info(*fetch_model(model_id, version_id))
        show(info)
        if opts.command == "add":
            if not (root / "project.json").is_file():
                raise ModelError("作品プロジェクトの scripts/ から実行してください。")
            entry = add(root, opts.name, info, opts.force)
            print(f"{api.MODELS_FILE} に {opts.name} を登録しました（API: 未検証）。--model {opts.name} で使えます。")
            if not entry["commercialUse"]:
                print("注意: 商用利用が許可されていません。公開・販売の条件をモデルページで利用者が確認してください。")
            if entry["mode"]:
                print("注意: mode の受理は未確認です。既定では mode を送りません（サーバーの既定）。")
        return 0
    except ModelError as error:
        print(error, file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
