---
name: pixai-batch-webui
description: PixAIで制作中の作品を、ブラウザーの画面から操作したいとき（.env.pixai のキャラクター・絵柄・背景・LoRAの変数、要求JSONのプロンプト・縦横比・mode・画風プリセット・LoRAの編集、生成・完了待ちが途切れた結果の取得し直し・候補の採用・ページのビルド・プレビュー）に使う。作品の pixai_batch.py・pixai_api.py をそのまま呼ぶローカルWebUIを起動して案内する。
---

# PixAI制作のWebUI

`docs/knowledge/pixai-composed-production.md` の一括生成（要求JSON → generate → adopt → build）を、人間が画面で操作するための道具。処理はすべて作品の `scripts/pixai_batch.py`・`scripts/pixai_api.py` に任せる。WebUIは独自の生成・組版をしない。

## 起動（作品ルートで）

```powershell
python -X utf8 .agents/skills/pixai-batch-webui/pixai_webui.py
# ポートや作品を指定する場合
python -X utf8 .agents/skills/pixai-batch-webui/pixai_webui.py --port 8800 --root <作品ルート>
```

表示された `http://127.0.0.1:8775/?token=…` を利用者がブラウザーで開く。**AIエージェントはブラウザーを起動・操作しない**（URLを伝えるだけ）。終了は Ctrl+C。URLのトークンは起動ごとに変わる。既定のポート（8775）は、他の制作パネル（8765）と同時に起動できるよう分けている。

## 画面の内容

各タブでできることと、実行結果の整理（画像のない記録の取得し直し・不要な候補・止まらない操作）は [画面の説明](references/screens.md) にある。利用者に画面の場所や操作を案内するときと、実行結果を整理するときに読む。起動してURLを伝えるだけなら読まなくてよい。

各操作は、同じことを端末で行うコマンドをログに表示する（`output/webui-pixai/logs/` にも保存）。

## 守ること

- **生成の費用確認は省略しない。** PixAIのクレジットの残高を照会するAPIは公式文書にないため、スクリプトは無料を判定しない。「生成する」には、**利用者がこの範囲のクレジット消費を明示的に許可した**ことを確認したチェック（`--confirm-credits`）と確認内容（`--cost-note`）が必須。AIエージェントは、利用者の明示の許可がないままチェックを付けるよう案内しない。
- 現行の公式文書にない項目（v1 の i2i・ControlNet・IP-Adapter・seed・除外など）を使う要求は、利用者が試すことを了承した場合だけ「未確認の項目」のチェック（`--allow-unverified`）を付ける。
- 生成画面のチェックと上限件数は、**起動ごとのトークン（URL）単位でブラウザーに記憶する**。サーバーを起動し直して新しいURLで開くと、古いトークンの記憶は消える。記憶したチェックも確認済みの宣言なので、範囲（タスク数・枚数・モデル・mode・解像度・LoRA・追加機能）を変えた場合は外して確認し直す。
- 1回の上限件数は既定30タスク（`pixai_batch.py` の既定）。１タスク4枚の要求は4枚分を使う。送信間隔（既定3秒）・ポーリング間隔（3秒から10秒。公式は1.5秒に1回以下）・失敗時に止まって自動再送しない扱いは `pixai_batch.py` のまま。同時に１つの操作だけ実行する。
- APIキーは読まない・表示しない（変数は `pixai_batch.read_variables` が許可した接頭辞だけを扱う）。画像は `output/`・`input/`・`templates/onomatopoeia/` の画像だけを返す。
- 127.0.0.1 でだけ待ち受け、起動時のトークンと Host を確かめる。他の端末へ公開しない。
- JSONを保存するたびに、前の内容を `output/webui-pixai/history/` に残す。保存前に JSON の形（v2 は `api`・`body.prompt`、v1 は `api`・`parameters.prompts`、ページ構成の `schema_version`・`panels`）を確かめる。
- 画面での編集も、作品の制作手順（要求プロンプトの組み立て、送信前の内容照合、作画後の照合表、組版後の点検、PNG確認・PSD作成の判断）を置き換えない。生成後は画像を開いて照合する。
- 変数化（`.env.pixai` への取り込み）は、作品の手順どおり人間の依頼があった場合に、変数名と値を確認してから行う。

## 前提と限界

- Python 3.10以上の標準ライブラリだけで動く。build と WebP・JPEG の応答のPNG変換は作品の既存要件（Pillow）を使う。
- 対応するのは配布版0.5系以降の `pixai_batch.py`（`read_variables`・`request_files`・`candidates`・`unknown_records`・`load_adopted`・`resolved_request`・`lint_prompt` 等の関数と、list・vars・env-set・templatize・generate・fetch・adopt・adopt-latest・build の各コマンド）。関数名が変わった版では起動時にエラーになる。
- 要求の新規作成、v2 と v1 の切り替え、人物の追加・削除は画面に出していない（`pixai_compose.py` で組み立てるか、JSONを直接編集する）。
- ページ構成の `request` は `input/pixai/adopted.json` の採用画像を使う。NovelAI等の他の手段で作った画像を同じページに置くコマは、`request` ではなく `source` に画像のパスを書く。
