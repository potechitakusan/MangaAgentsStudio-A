# このフォルダからコミットする前の検証

初回公開版は `distribution-version.txt` で管理します。リポジトリ名や作業フォルダ名は固定していません。

このフォルダをそのままGitの作業ツリーとして使い、必要な変更をユーザーが直接コミットします。公開用ZIPや別の公開用フォルダは作りません。`scripts/public_release.py` はファイルを変更しない検査専用の処理です。

## テスト・自動検査を実行するタイミング

**公開前のテスト・自動検査は、修正のたびに実行・再実行しません。ユーザーがCommit前のチェックを依頼したときに、実施内容を確認してから行います。** このルールはキットの公開検査、コマ枠検査、配布テスト、任意スキル導入テスト、Pythonテストに適用します。

1. 変更内容と過去の検証結果を読み、今回必要な対象・範囲と、再実行が必要な理由を整理します。確認の準備としてテストを先に走らせません。
2. 実行するコマンド・対象・範囲をユーザーに提示し、実行してよいか確認します。「Commit前のチェックをお願い」という依頼だけではテスト実行の許可と扱いません。今回の対象と範囲について既に明示許可がある場合は再質問しません。
3. 許可された範囲だけを実行します。未回答・保留・拒否なら実行せず、テスト未実施と記録します。
4. 結果を受けて修正した場合も、テストを自動で繰り返しません。確認した再実行の範囲を超える場合は、必要な対象と理由を提示して確認します。全件を繰り返すことを既定にしません。
5. 実施した対象・結果、未実施・対象外の項目を `docs/PROGRESS.md` に残します。以前の成功結果を修正後の版でも検証済みと扱いません。

通常の編集内容・差分の読み取り確認は随時行います。漫画制作中のPNG確認・PSD検証や、作品を作成したときの作成先確認は、それぞれの既存手順に従います。このルールでテスト実行を承諾しても、ステージ・コミット・外部公開を指示したことにはなりません。

## 公開対象

汎用知識は `docs/knowledge/manga/` とknowledge直下の既存文書に統合し、通常のknowledgeとして公開・配布します。`docs/knowledge/supervision/` は、`docs/knowledge/supervision/distribution.json` に列挙した監修文書・出典台帳とマニフェストだけを対象にします。調査の図版・草案履歴・検証課題は `.work/` に残し、同梱しません。

README、作業ルール、共通知識、スキル、作品雛形、配布・動画補助スクリプト、テスト、`examples/` の公開用作例と説明を公開します。キット専用の `resources/novelai-style-samples/`・`resources/pixai-model-samples/` は、匿名化した閲覧見本として公開対象に含めます。作例として指定したもの以外の入力原文、検討履歴、過去の版、素材、漫画・動画サンプル、ローカル環境情報、検証生成物は対象外です。

`examples/` では通常の文書・コード形式に加えてPNG・JPEG（`.jpg`・`.jpeg`）を公開できます。新規作品プロジェクトには作例をコピーしません。コマ枠素材は `templates/manga-project/templates/panel-templates/` の `index.html`、`svg/`・`guides/` 直下のSVG、`png/`・`previews/` 直下のPNGだけを追加で許可し、作品へ配布します。`resources/novelai-style-samples/` は `catalog.json`・`index.html` と `previews/` 直下のWebPだけを、`resources/pixai-model-samples/` は `catalog.json`・`index.html` と `previews/` 直下のJPEG（`.jpg`）だけを追加で許可し、新規作品へ配布しません。別の場所の画像やHTMLを一括で許可しません。

公開するPNGはExif・テキスト・生成来歴・色プロファイル・解像度情報などの付加情報を除去します。公開検査では画像本体の `IHDR`・`PLTE`・`IDAT`・`IEND` と透明度の `tRNS` のみを許可し、その他のチャンクや末尾の余分なデータがあればエラーにします。画像本体は再圧縮せず保持し、寸法・画素データの一致を確認します。SVG・HTML・JSONも、作品名・セリフ・個人情報・ローカルパスなどを含まない汎用素材であることを確認します。

公開するJPEGもExif・コメント・生成来歴・色プロファイル・解像度情報などの付加情報を除去します。公開検査ではAPPセグメントとコメントを拒否し、例外として解像度単位なし・縦横比1:1・サムネイルなしの固定JFIFヘッダー（1.01）だけを許可します。複数スキャン間のメタ情報と画像終端後の余分なデータも対象です。画像本体は再圧縮せず保持し、寸法・画素データの一致を確認します。

`backup/` と `.work/` はGitのコミット対象から除外します。ローカル作業用の `docs/PLAN.md` と `docs/PROGRESS.md` も公開しません。作品に配る同名の雛形は公開対象です。ユーザーが例外制作のために作る `特別な理由でこのフォルダの中で漫画を作ります.txt` はGit・新規作品への配布に含めません。例外制作時の素材・原稿も `.work/` などの非公開領域へ置きます。

`.gitignore` は公開する場所と文書・コード・作例PNG・JPEGの形式を限定し、公開フォルダ内のバックアップ、素材・出力用フォルダ、キャッシュ、秘密設定も除外します。`templates/` は `manga-project/` だけを対象にします。公開可能な形式の文書に書かれた私的な内容までは判別できないため、公開前に差分も確認します。

`.gitignore` は追跡済みファイルや過去のコミットには適用されず、`git add -f` による強制追加も防ぎません。バックアップや作業物はルートの `backup/`・`.work/` に保存し、公開フォルダ内へ置かないでください。

## 確認後に実行するコマンド

以下は実施候補です。上記の手順で今回の対象と範囲を確認してから、承諾されたコマンドを実行します。一覧の存在や文書の修正を、自動実行のきっかけにしません。

```powershell
python .\scripts\public_release.py check
python .\scripts\check_panel_templates.py
.\tests\Test-Scaffold.ps1
.\tests\Test-OptionalSkills.ps1
python -X utf8 -m unittest discover -s tests -p 'test_*.py'
```

公開検査は公開対象だけを読み、作業用の絶対パス、固定フォルダ名、ローカルリンク、許可しない形式や秘密情報らしい内容を確認します。外部URLは作業パスとして扱いません。動画編集テストはffmpeg・ffprobeがある場合に実行します。

公開検査は、作品のエージェントが毎回読む指示ファイルの大きさも確かめます。雛形の `templates/manga-project/AGENTS.md` は19,000バイト以下、Antigravity用の `GEMINI.md` と、そこへ展開される `AGENT-MODE.md` の合計は24,000バイト以下です。Antigravityは、ルールファイル１個につき24,000バイト（展開後）を超えた分を切り捨てます（[Rules](https://antigravity.google/docs/rules)、2026-12-06確認）。Codexは、指示ファイルの合計が既定で32 KiBまでです（[AGENTS.mdの公式説明](https://learn.chatgpt.com/docs/agent-configuration/agents-md)、同日確認）。雛形の上限を19,000バイトにしているのは、作品でプロセスチェッカーが「強く指示」を `AGENTS.md` の末尾へ追記する分（5,000バイト）を空けるためです。規則を足して上限を超える場合は、上限を上げる前に、詳しい手順を知識文書やスキルへ移せないかを確かめます。

Windowsでも日本語を含む検証記録を読めるよう、Pythonの全体テストを実行する場合は `-X utf8` を付けます。

コマ枠素材を変更したときだけ、キットで `python scripts/build_panel_templates.py`、`node scripts/render_panel_templates.cjs --all` の順に再生成します。後者にはNode.js・Playwrightと対応ブラウザーが必要です。生成処理は作品設定JSONを上書きしません。通常の作品制作では同梱素材を使います。

## Gitの差分を確認してコミットする

このフォルダのルートで、追加候補と変更内容を確認します。

```powershell
git status --short
git diff --check
git diff
git ls-files --cached --others --exclude-standard
git ls-files --cached --ignored --exclude-standard
```

最後のコマンドは、除外対象なのに追跡されているファイルがないことを確認するためのもので、出力が空になることを確認します。公開検査は作業ツリーを読むため、Gitへ追加するファイルやステージした内容は別途確認します。

ユーザーがコミットしたい変更をステージしたら、次のコマンドまたはGitの画面で内容を確認し、そのままこのフォルダからコミットします。作例は `examples/README.md` とメタ情報除去済みのPNG・JPEGを含めます。

```powershell
git diff --cached --name-status
git diff --cached --check
git diff --cached
```

Codexによるコミット、GitHubでのリポジトリ作成、リモート設定、push、リリース登録は、それぞれ操作を依頼された場合に行います。独自作成部分はMITで公開します。[第三者資料の扱い](RIGHTS.md)も確認してください。
