# 構成と配布

このキットは保守・配布用で、通常の漫画制作はキット外に作る個別プロジェクトで行います。`templates/manga-project/` に直接作品を書き込まず、`scripts/New-MangaProject.ps1` で作品側へコピーします。キット内での制作には、ユーザーの明示指示と、ユーザー自身がルートに作成した `特別な理由でこのフォルダの中で漫画を作ります.txt` の確認が必要です。[例外手順](../README.md#どうしてもこのキット内で漫画を作る場合の例外)を参照してください。

## ファイルの役割

字コンテからの直接作画と強化版で共用できる原文の一括出力は `skills/manga-enhanced-panel-layout/sync_dialogue.py`。[直接作画のページ](../templates/manga-project/docs/production/DIALOGUE.md#direct)は文字込みの１ページ指示またはコマ別の描写を出す。強化版ネームのあるページは原文を文字番号で各案に反映し、同じ版から比較図・通読用ネーム・番号付き作画資料・別組版の下書きを作る。手順は[確定原文](../templates/manga-project/docs/production/DIALOGUE.md)と[通読用ネーム](../skills/manga-enhanced-panel-layout/references/reader.md)を参照。作画後の登場コマの比較は雛形の `scripts/compare_panels.py` を使う（[情報管理表](../templates/manga-project/docs/story/INFORMATION-SHEET.md)）。

ネーム作成時の `visuals` は同じスキルの `reader_visuals.py` が通読版だけに描く。汎用の図形と作品内の `assets/reader/` から指定する素材を使う。作品の `scripts/prop_states.py` は[初出・変化・採用画像](../templates/manga-project/docs/story/INFORMATION-SHEET.md#prop-states)から見える状態と参照候補、または制作側専用のメモを表示する。採用PNGの[実測枠](../templates/manga-project/docs/production/PANEL-LAYOUT-POLICY.md#actual-panels)とマスクは `scripts/actual_panels.py` が管理し、比較図と `scripts/export_composed_psd.py` が同じ処理で読み込む。作画前の設計は保持する。状態の記録や採用画像は各作品に置き、配布しない。

| 場所 | 用途 | 新規作品への配布 |
| --- | --- | --- |
| `docs/knowledge/manga/` | 漫画の工程・技法。人物・情報・演技・回収の汎用知識も該当項目へ統合 | 同じ相対パスへコピー |
| `docs/knowledge/` 直下 | 読みやすさ等の観点別詳細、共通レビュー、PSD・設定・操作などの運用手順 | 同じ相対パスへコピー |
| `docs/knowledge/image-generation/` | モデル・版・実行環境別の画像入力と観察、匿名化した制作根拠の要約 | 同じ相対パスへコピー。作品の原画・ログは含めない |
| `docs/knowledge/supervision/` | 場面ごとの監修知識・出典・利用手順 | 明示リストの文書とマニフェストを同梱 |
| `skills/` | 役割別スキルの原本。`SKILL.md` には毎回必要な手順だけを置き、必要なときだけ読む長い説明は各スキルの `references/` に分ける | `.agents/skills/` へコピー（下位フォルダを含む `.md`・`.py`） |
| `skills/novelai-batch-webui/` | NovelAI制作（`.env.novelai` の変数・要求JSON・V5の精密参照の編集、生成・採用・ページのビルド・プレビュー）を人間が画面で操作するローカルWebUI。処理は作品の `novelai_batch.py`・`novelai_api.py` を呼ぶ（NovelAIはLoRAを指定できないため、LoRA適用モードは0.5.7で削除）。各タブの説明と実行結果の整理は `references/screens.md` | `.agents/skills/` へコピー。WebUI自体はPython標準ライブラリのみ |
| `skills/pixai-batch-webui/` | PixAI一括制作（`.env.pixai` の変数・要求JSONの編集、生成・取得し直し・採用・ページのビルド・プレビュー）を人間が画面で操作するローカルWebUI。処理は作品の `pixai_batch.py`・`pixai_api.py` を呼ぶ。NovelAI用のWebUIとは独立し、互いを参照しない。各タブの説明と実行結果の整理は `references/screens.md` | `.agents/skills/` へコピー |
| `skills/manga-enhanced-panel-layout/` | 強化版コマ割り（ネーム作成時の既定方式）。字コンテから3案を根拠つきで設計し、採用案をページ配置・番号付き参照画像・コマごとの内容の表へ書き出す手順とスクリプト。提案を書くJSONの形は `references/json-format.md` | `.agents/skills/` へコピー。Python 3.10以上。図の描画にPillowを使う |
| `templates/manga-project/templates/panel-reference/` | 強化版コマ割りの参照データ（1作品の統計と、その統計から作った合成の例）。出典と利用条件は同フォルダの `LICENSE.md` | 雛形から `templates/panel-reference/` へコピー |
| `templates/manga-project/` | 作品設定・記録の雛形、コマ割りテンプレート素材（旧方式。OPTIONで選んだ場合に使う） | 作品ルートへコピー |
| `templates/manga-project/docs/knowledge/novelai-composed-production.md` | NovelAIの画風選択・素材生成・組版の運用原本 | 雛形から `docs/knowledge/novelai-composed-production.md` へコピー |
| `templates/manga-project/docs/knowledge/pixai-composed-production.md` | PixAIのモデル・画風・LoRA・参照画像・素材生成・組版の運用原本 | 雛形から `docs/knowledge/pixai-composed-production.md` へコピー |
| `docs/knowledge/pixai-api.md` | PixAI APIの仕様（出典・確認日）、キー・要求JSON・送信と記録の方針 | 同じ相対パスへコピー |
| `resources/novelai-style-samples/` | NovelAI画風候補のキット専用閲覧見本 | キットにのみ同梱。新規作品へコピーしない |
| `resources/pixai-model-samples/` | PixAIの公式モデル15種と画風プリセット35種（Tsubaki.2）を同じプロンプト・seedで比べるキット専用閲覧見本（`index.html`・`catalog.json`・`previews/` のJPEG） | キットにのみ同梱。新規作品へコピーしない |
| `resources/pixai-model-tsubaki3.5-samples/` | Tsubaki 3.5 の Model Focus 3種と、画風プリセットに寄せた自由記述の画風（`style.custom`）35種を同じ条件で比べるキット専用閲覧見本（`README.md`・`index.html`・`catalog.json`・`previews/` のJPEG）。Tsubaki 3.5 では公式プリセットが無視されることの検証画像を含む | 同上 |
| `templates/manga-project/OPTION.md` | Web制作を基本とする、用途・好みで選べる初期設定 | 作品ルートへコピー。適用手順は `docs/knowledge/project-options.md` |
| `templates/manga-project/PRINT-OPTION.md` | 印刷を選んだ場合だけ使う設定・仕様・検証記録 | 作品ルートへコピー。既定は使用しない |
| `templates/manga-project/config/page-layout.json` | 生成希望・枠配置・最終PNGの寸法、余白・線幅の換算基準と固定指定 | 同じ相対パスへコピー。版2は生成実寸に合わせる。版1の固定寸法も配置処理で読める |
| `templates/manga-project/config/optional-skills.json` | 任意の推敲スキルの取得先・固定版・ファイルハッシュ | 同じ相対パスへコピー。第三者の本文は含めない |
| `templates/manga-project/config/process-requirements.json` | 個人の必須事項の空の雛形 | 空配列だけを配布。明示された作品からの引継ぎは作成時に別処理 |
| `scripts/process_checker.py` | 必須事項の登録・根拠管理・強い指示のAGENTS反映・任意のHooks | `scripts/` へコピー |
| `templates/manga-project/scripts/novelai_api.py` | 作品単位のNovelAIキー読込・生成なしの契約照会・明示実行による１枚生成、V5の精密参照の送信形式への変換 | 雛形から `scripts/` へコピー。Python標準ライブラリで動き、精密参照の画像変換だけPillowを使う。認証情報は配布しない |
| `templates/manga-project/scripts/novelai_compose.py` | NovelAI APIで生成する要求JSONの標準の組み立て。V5が既定、V4.5はユーザー指定時のみ。絵柄・背景・人物別の文・配置ピン・V5の精密参照・生成設定の引数から要求を保存する（通信なし）。i2i等の改造もこれを基にする | 雛形から `scripts/` へコピー。送信・費用確認は `novelai_batch.py`・`novelai_api.py` が行う。Python標準ライブラリで動き、精密参照を指定した要求の確認にはPillowを使う |
| `templates/manga-project/scripts/novelai_batch.py` | コマ別の要求JSONの送信なしの確認と人間による１件ずつの生成、候補の採用、結果不明の実行記録の確認後の `failed/` への移動、キャラ別プロンプト変数（`.env.novelai` の `NOVELAI_CHAR_*`）の展開、採用画像・配置・組版からのページPNG・PSDの組み直し。人が再実施できる形で残す | 雛形から `scripts/` へコピー。生成は `novelai_api.py`、組版は `typeset_manga.py`、PSDは `export_composed_psd.py` を使う |
| `templates/manga-project/scripts/pixai_api.py`・`pixai_compose.py`・`pixai_batch.py`・`pixai_models.py`・`pixai_mask.py`・`pixai_edit.py` | PixAIのキー読込・認証確認・１タスク生成（完了待ち・画像保存・taskIdでの取得し直し）、要求JSONの組み立て（LoRA・画風プリセット・mode・v1のi2i・ControlNet・参照画像）、コマ別の一括生成・採用・ページの組み直し、モデルの一覧の表示とモデルページのURLからの登録・LoRAの元モデルの記録（キーを送らない。作品の `config/pixai-loras.json` に１回だけ記録し、送信前の点検に使う）、インペイント用マスクの作成、生成済みのコマからのインペイント・i2iの要求の作成（元の要求の設定を引き継ぐ）。NovelAIのスクリプトとは独立し、互いをimportしない | 雛形から `scripts/` へコピー。認証確認・通常のテキスト要求作成・API通信はPython 3.10以上の標準ライブラリで動く。i2i・インペイント要求の画像寸法確認、マスク作成、PNG変換・ビルドはPillowを使う。固定依存版でのPSD出力はPython 3.12以上とPillow・numpy・psd-toolsが必要。認証情報は配布しない |
| `templates/manga-project/config/pixai-models.json` | PixAIの公式モデル17種のバージョンID・種類・送れる項目・利用条件・API確認状況（出典・取得日を内部に記載）。`pixai_api.py` が読む | 作品の `config/` へコピー。作品側で `pixai_models.py add` が追記する |
| `templates/manga-project/.env.example`・`.env.novelai.example`・`.env.pixai.example` | 設定ファイルの見本。`.env` はAPIキー・URLの共通設定、`.env.novelai`・`.env.pixai` は生成手段ごとのプロンプト変数・補助設定 | 作品ルートへコピー。実値は含めない |
| `templates/manga-project/scripts/typeset_manga.py` | フキダシ・縦書きセリフ・画中の文字・コマ枠の透明レイヤー組版と、句読点・しっぽ・重なり・読み順等の点検。作画は変更しない | 雛形から `scripts/` へコピー。Pillowを使う。フォントは同梱せず作品の `assets/fonts/` またはOSのフォントを使う |
| `templates/manga-project/config/novelai-request.example.json` | モデルとプロンプト未設定の生成要求例 | 同じ相対パスへコピー。採用後は作品側で要求JSONを作る |
| `templates/manga-project/config/pixai-request.example.json`・`pixai-production-policy.json` | PixAIの要求例（v2）と運用設定 | 同じ相対パスへコピー |
| `scripts/New-MangaProject.sh`・`scripts/new_manga_project.py` | BashからPython標準ライブラリで新規作品を作成。PowerShell不要 | しない |
| `scripts/Resolve-ReviewProfile.sh`・`scripts/resolve_review_profile.py` | Linux用レビュー重点の解決。JSON出力 | `scripts/` へコピー |
| `scripts/Initialize-OptionalSkills.sh`・`scripts/initialize_optional_skills.py` | Linux用任意スキル導入。既存の許可・固定版照合を維持 | `scripts/` へコピー。作品作成時には実行しない |
| `scripts/New-MangaProject.ps1` | 新規作品の作成。`-AgentMode`（`Codex` 既定／`Claude`／`Antigravity`）で作業エージェント別の追加ファイルを切り替える | しない |
| `templates/manga-project/agent-modes/claude/` | Claude用モードの `CLAUDE.md`（`AGENTS.md` と読み替えの読込）と `AGENT-MODE.md`（Codex前提の箇所の読み替え） | 既定の一括コピーから除外。`-AgentMode Claude` のときだけ作品ルートへコピー |
| `templates/manga-project/agent-modes/antigravity/` | Antigravity用モードの `GEMINI.md`（入口）と `AGENT-MODE.md`（生成手段・画像確認・ブラウザー禁止・任意推敲等の読み替え） | 既定の一括コピーから除外。`-AgentMode Antigravity` または `--agent-mode Antigravity` のときだけ作品ルートへコピー |
| `scripts/Resolve-ReviewProfile.ps1` | レビュー重点の解決 | `scripts/` へコピー |
| `scripts/Initialize-OptionalSkills.ps1` | 有効にした推敲スキルを作品の最初の作業時に導入。Gemini版は利用許可後のみ | `scripts/` へコピー。作品の作成時には実行しない |
| `scripts/validate_panel_plan.py` | コマ割り計画のルール検証 | `scripts/` へコピー |
| `scripts/prepare_page_layout.py` | テンプレートまたは段ごとのコマ数を使い、生成PNGの実寸または指定寸法に合わせ、枠・余白・線幅を換算。寸法の関係を記録しガイドは別出力 | `scripts/` へコピー。Python標準ライブラリのみ。画像生成・拡縮・最終PNG保存は制作工程で別途行う |
| `scripts/build_panel_templates.py`・`scripts/render_panel_templates.cjs`・`scripts/check_panel_templates.py` | コマ枠素材の生成・検査（キット保守用） | しない |
| `scripts/video/` | 任意の動画生成・編集の補助 | 同じ相対パスへコピー |
| `tests/` | 配布と動画編集の検証 | しない |
| `examples/` | Gitで公開する作例PNG・JPEGと説明 | しない |
| `backup/`、`.work/` | 非公開の退避と検証生成物 | 公開・配布とも対象外 |
| `特別な理由でこのフォルダの中で漫画を作ります.txt` | ユーザーが例外制作時だけ作成 | 公開・配布とも対象外 |

雛形、共通知識、スキルを別々に保守し、作成時に一つの作品へ組み立てます。制作の共通知識とスクリプトは作品内に同梱し、NovelAIの画風見本を案内するときはキット側のHTMLの場所を使います。版と各ファイルのSHA-256は `docs/distribution-snapshot.json`、作品名・作成日・配布版・コピー元は `project.json` に記録します。コピー元の `sourceKitRelativePath` は作品ルートからキットへの相対パスで、作成スクリプトが実際の位置から算出します。見本案内時はこれを解決し、設定の `kit_sample_library_relative_path` を結合して実在だけを確認します。移動後に見つからない場合や記録のない既存作品では場所を確認し、パスを推測しません。保存する作業パスは相対パスです。

### コマ別画像生成の正本

生成方式の選択は `manga-ai-production`、画像条件付きのコマ作画は `skills/manga-external-panel-i2i/SKILL.md` を入口にします。共通判断は `docs/knowledge/external-panel-i2i.md`、モデル固有の症状・入力例は `docs/knowledge/image-generation/`、接続・費用は既存の `docs/knowledge/novelai-api.md` 等へ集約します。モデル名だけで独立スキルを増やしません。

共通・モデル文書はknowledgeの再帰コピー、スキルはskillsのコピーで配布します。NovelAI組版文書は上表の雛形内原本を保ち、knowledge側に同名の複製を作りません。同文書やノウハウ一覧のリンクは、作品へ組み立てた後の `docs/knowledge/` を基準とします。キット内では上表の原本を参照します。

2026-09-26の取り込みは、既存Qwenスキルの共通工程を共通スキルへ、入力例と観察をQwen文書・根拠要約へ整理したものです。このキットには旧名のスキルを重複追加せず、個人用や既存作品に導入済みの `manga-qwen-reference-production` は自動置換しません。更新する場合は作品の用途制限と実入力記録を照合します。NovelAIの未実施検証はキットの非公開 `docs/PLAN.md` に置き、新規作品の作業計画へコピーしません。

## 新規作品を作る

`manga-supervision` は既存のギャグと、追加15テーマの試行版を扱い、字コンテの相談と画像レビューに使います。手順はスキル、知識は `docs/knowledge/supervision/` のテーマ別文書、追加15テーマの出典は同フォルダの `sources.md` に置きます。メインエージェントが採否を統合し、独立したエージェントの常時起動は要求しません。

汎用知識は用途の同じ既存文書へ統合し、通常のknowledgeとして配布します。[共通知識と利用Skillの対応](knowledge/review-workflow.md#common-knowledge)を入口に、用途とレビュー観点に沿って分類・統合します。監修知識だけは `docs/knowledge/supervision/distribution.json` の明示リストで制御し、通常のコピーから `supervision/` を除いて一度だけ組み込みます。監修文書を追加・変更する場合はリスト、許可するパス、`.gitignore` をそろえます。配布・公開テストは修正のたびに行わず、ユーザーからCommit前のチェックを依頼されたときに、[公開手順](publication.md)に従って実施対象と範囲を確認してから実行します。

リポジトリのルートから実行します。フォルダ名は固定していません。

```powershell
.\scripts\New-MangaProject.ps1 -ProjectName '作品名' -WhatIf
.\scripts\New-MangaProject.ps1 -ProjectName '作品名'
# 既存の親フォルダを相対パスで指定する場合
.\scripts\New-MangaProject.ps1 -ProjectName '別作品' -DestinationParent '..'
```

キットはCodex（内蔵の画像生成あり）での利用を主とする。`-AgentMode Claude` を指定した場合だけ、`agent-modes/claude/` の２ファイルを作品ルートへ追加し、`project.json` の `agentMode` に記録する。`AGENTS.md`・`OPTION.md`・共通知識の本体は書き換えず、Codex前提の箇所（imagegen、呼称 等）は `AGENT-MODE.md` で読み替える。既定（`Codex`）では両ファイルを作らない。共通知識のClaude用の複製や、Claude Codeの権限設定の自動作成は行わない。範囲の整理は公開対象外の作業記録に置く。

`Antigravity` を明示した場合も同様に、`agent-modes/antigravity/` の `GEMINI.md` と `AGENT-MODE.md` だけを作品ルートへ追加し、`project.json` と配布スナップショットに記録する。PowerShell版・Linux用Python版の両方で対応する。`GEMINI.md` は共通の `AGENTS.md` を正本として参照し、`@[label](path)` で読み替えを展開する。スキルの配布先は既存の `.agents/skills/` を維持し、共通知識・スキル本文を別に複製しない。Codexの既定値・imagegenの制作手順・Claudeモードの分岐は維持する。Antigravity用の認証情報・権限設定・ユーザー全体のルールは配布しない。仕様の出典・確認日と実機未検証の範囲は専用の読み替えに置く。

既定の作成先は `../作品名/`。`-DestinationParent` を変える場合も通常の制作先はキット外にします。日本語、英数字、空白、ハイフン、アンダースコアを使用できます。名前にパスやWindowsの予約名は使えません。既存フォルダは上書きせず、`-WhatIf` ではファイルを作りません。

成功時は作成先の絶対パスとCodexを開き直す案内を表示します。戻り値の `Path` は呼び出し元からの相対パス、`AbsolutePath` はユーザーへの表示用です。`project.json` と `docs/distribution-snapshot.json` に絶対パスは保存しません。Codexは実際の作成先を確認して返信にクリック可能なMarkdownリンクと、同じ絶対パスをそのままコピーできる文字列を併記し、「やり方がわからない場合は、ご利用の環境（Windows／Mac、アプリ／VS Code）を教えてください。必要な手順をご案内します」と添えます。作成のたびに操作手順を調べることはせず、手順を求められた場合だけ、利用環境に合う最新公式情報を検索・閲覧し、出典URLと確認日を付けて説明します。[開き直しの案内](knowledge/codex-operation.md#作品フォルダでcodexを開き直す)を参照してください。

作品側で新しいCodexの会話を開いてから制作を始めます。配布元の会話で作成先へ移動しただけでは、プロジェクトの切り替えが完了したとは扱いません。作品へ配る `AGENTS.md` は作品用のルールであり、キット用の例外ファイルを要求しません。

作成スクリプトは自身の位置を基準に原本を探します。内部では解決済みパスで配置先を確認しますが、特定のマシンやフォルダ名を埋め込みません。秘密情報に使われるファイル名、想定外の形式、リンクで配布元の外へ出る構成は配布前に拒否します。途中失敗時の部分フォルダは調査用に残ります。

## 個人の必須工程

[プロセスチェッカー](knowledge/process-checker.md)は `skills/manga-process-checker/` の手順と作品内の `config/process-requirements.json` を使います。標準工程の正本は既存の `docs/knowledge/manga/08-workflow-review.md` を参照し、重複して保守しません。ユーザーから登録を依頼された事項だけを追加し、０件なら詳細な照合は行いません。

保存先は作品内です。再開時は同じ正本と `.work/process-checker/` の記録を読みます。新規作成時の `-ProcessRequirementsFrom` がある場合だけ、指定された元作品の `carryForward: true` の指示をコピーします。強い指示は新しいAGENTS.mdへ反映し、変更された２ファイルの実際のハッシュを作成時の配布記録へ残します。引継ぎ元は `project.json` の `processRequirementsSourceRelativePath` に相対パスで保存します。

元作品の実施記録・素材・Hooks設定・信頼・外部利用の許可はコピーしません。Hooksの希望は指示として保持し、新しい環境で別途設定・レビューします。引継ぎ元未指定の新規作品は空のリストで始まります。既存作品への自動移行や、作品同士・ユーザー全体の設定との同期は行いません。配布雛形へ個人の指示・照合記録・Hooksが混入した場合は作成・公開の検査で拒否します。空の正本はキットでGit管理し、新規作成時に作品側の `.gitignore` へ個人の正本の除外を追記します。この `.gitignore` も変更後のハッシュを記録します。

## 更新とフィードバック

初回公開版は `0.1.0`。以降は `distribution-version.txt` を更新して配布します。既存作品は自動同期せず、必要な場合に作品側の変更と比較します。

`0.3.1` では汎用知識を `docs/knowledge/manga/` とknowledge直下の既存文書へ、ギャグ監修を `docs/knowledge/supervision/gag/` へ配置しました。`0.3.2` では 場面監修15テーマと出典台帳を同梱します。テーマの一覧は `docs/knowledge/supervision/README.md`、許可するファイルは `distribution.json` にまとめます。以前に作成した作品は、その作品内の配置とスキルの組み合わせで引き続き利用できます。既存作品を移行するときは、知識だけでなく参照するスキル・文書・配布記録も合わせて確認します。

作品側のフィードバック記録は、残してほしいと依頼された場合だけ行います。記録するかの質問や、毎回の還元候補づくりは行いません。通常の進捗・制作判断・納品検証は必要な範囲で継続します。[フィードバック手順](knowledge/feedback-workflow.md)を参照してください。
