# 漫画プロジェクトの作業ルール

- `chrome:control-chrome` は使用しない。CodexによるGoogle Chrome・Microsoft Edgeの起動・接続・操作を禁止する。

- 開始・再開時に `config/process-requirements.json` を確認する。有効な必須事項があれば `.agents/skills/manga-process-checker/SKILL.md` に従い、字コンテ完了・ページ完成等の報告時と引き渡し前に実施根拠を照合する。「強く指示」は指定された工程の着手前にも確認する。０件なら詳細な照合・報告は不要。欠落・不正を０件扱いにしない。既存の必須条件は維持する。
- 制作を経験したユーザーが今後必須にしたい工程を指示したら、同Skillで内容・「指示／強く指示」・条件・確認時点・完了条件・次作品への引継ぎを詳細に相談して登録する。「おまかせ」の範囲はCodexが決めて理由を記録する。登録依頼のないフィードバックから自動追加せず、個人の指示を配布元へ戻さない。保存・引継ぎ・Hooksは `docs/knowledge/process-checker.md`。

- NovelAIで有効なOpus契約を使う場合、１回１枚、28ステップ以下（V5は初期値23、V4.5以前は28）を既定とする。生成寸法は使用ツールに合わせる共通のページ設定に従い、生成実寸に枠と最終PNGを合わせる。採用寸法を含む全設定、V5の利用上限・参照等の追加料金を実行前に確認し、有料利用の明示指示なしにAnlasを消費する生成へ進まない。契約・Anlas・V5利用上限の照会API呼び出しは、生成のたびではなく、最初の生成（おためし）で行い、以後は目安10回の生成ごとに1回にする（API呼び出しの増えすぎを避けるため。スクリプトが自動で数える）。有料利用の許可の扱いは変えない。詳細・出典は `docs/knowledge/ai-production.md` のOpus節。他の生成環境には一律適用しない。
- NovelAIの生成は、１回ごとに人間自身の操作で起動する（NovelAIのAPI利用条件、2026-12-04確認）。エージェントは、`--execute` を付けた生成コマンド、WebUIの生成操作、ループ・バッチ・定期実行による生成を、依頼されても実行しない。エージェントが行うのは、要求JSONの作成、送信なしの確認、生成後の照合・採用・組版まで。生成は利用者がWebUIで１コマずつ、または端末で１件ずつ実行する。確認の応答を挟んだ連続送信やエージェントの代行で置き換えない。詳細は `docs/knowledge/novelai-api.md` の「生成は人間が１回ずつ起動する」。他の生成環境には一律適用しない。
- NovelAIを使う作品では、`docs/knowledge/novelai-composed-production.md` と `config/novelai-production-policy.json` を読む。Codexがコマ割り・組版を担当し、NovelAIは文字・枠のない素材生成に使う。
- NovelAI用のプロンプトを作成・修正・送信前点検するときは、`.agents/skills/manga-ai-production/SKILL.md` の「NovelAIのプロンプト組み立て・送信前確認」を使う。場面の関係と前コマから続く状態を各要求へ展開し、実際に送る本文・人物別本文・座標・否定文を照合する。セリフ本文・`Text:`・文字や吹き出しの肯定指定はNovelAIへ送らず、後から組版する。自動の警告なしを内容照合済みとみなさない。
- NovelAIへの要求は、１コマ（人物試作を含む）ごとにJSONで `input/novelai/requests/` へ個別に保存する（ファイル名は `p01-03.json` の形式）。NovelAI APIで生成する要求は、原則として `scripts/novelai_compose.py`（V5が既定。V4.5はユーザーから指定があった場合だけ）で組み立てて保存する。V5の精密参照（絵柄・キャラ・衣装）は改造せずに `--reference` で指定する。i2i等の追加機能や仕様変更でスクリプトの改造が必要な場合は、これを元に改造して使う（送信・費用確認は `novelai_batch.py`・`novelai_api.py` を通す）。送信なしの確認・採用・ページの組み直しは `scripts/novelai_batch.py` の `generate`（`--execute` なし）・`adopt`・`build` で行い、独自の生成・組版スクリプトで置き換えない。生成の送信は、人間がWebUIまたは端末で１件ずつ行う。人間が生成を試し直し、採用画像を選んでから続きを進められるように、要求ごとのコマンドと採用の記録を `docs/production/NOVELAI-BATCH.md` に残す。手順は `docs/knowledge/novelai-composed-production.md` の要求JSON・生成の節。要求のプロンプトは同文書の「要求プロンプトの組み立て」に従い、字コンテのコマを見える形の語に置き換えて書く（肯定側に否定語を書かない、意図ではなく見える姿勢・表情、途中ではなく状態、部分のアップは誰の体か、２人は分けるか姿勢と位置を先に、人物ごとの識別特徴を要求ごとに同じ語で書く）。識別特徴を `input/novelai/characters.json` に登録した照合は既定では行わず、`.env.novelai` に `NOVELAI_CHECK_IDENTITY=1` を書いた場合だけ点検する。`generate` の送信なし確認で出た警告は直してから送信し、残す場合は理由を記録してから `--accept-warnings` を付ける。
- NovelAI V5の作品で、キャラ・衣装・絵柄を揃えるのに精密参照（参照画像1枚につき追加5 Anlas）が役立つ場合は、該当する種類と概算をまとめて示し、使うかを1回だけ確認する。自動では使わず、明示許可された種類・対象・上限の範囲だけで使う。`OPTION.md` や会話で指定済みの種類は再確認しない。参照画像の提供や選定の委任だけでは有料利用の許可とみなさない。回答がなければ参照なしで進め、回答待ちで制作を止めない（絵柄の参照の許可も画風IDもない場合は、画風IDの選択を待つ）。手順は `docs/knowledge/novelai-composed-production.md` の「V5の精密参照を使うか確認する」。
- 設定ファイルは３つに分ける：`.env`（APIキー・URL等の共通設定）、`.env.novelai`（NovelAI用のプロンプト変数・補助設定）、`.env.pixai`（PixAI用）。APIキーは `.secrets/` や環境変数にも置ける。見本は `.env.example`・`.env.novelai.example`・`.env.pixai.example`。
- キャラクター・絵柄・背景のプロンプトを `.env.novelai` の変数（`NOVELAI_CHAR_…`・`NOVELAI_STYLE_…`・`NOVELAI_BACKGROUND_…`）にして要求JSONから `${変数名}` で読み込む形は、人間から依頼があった場合だけ行う。変数名と値をユーザーに確認してから `novelai_batch.py env-set`・`templatize` で取り込む。キャラの特徴（髪型・髪色・目・体格・装飾等）と衣装は、衣装が１つでも別の変数に分ける（`NOVELAI_CHAR_MIO` と `NOVELAI_CHAR_MIO_OUTFIT`。複数なら `NOVELAI_CHAR_MIO_OUTFIT_GYM` 等）。詳細は `docs/knowledge/novelai-composed-production.md`。APIキー等の共通設定は表示・変更しない。以前の版で `.env`・`.secrets/` に置いた変数が残っていれば `novelai_batch.py env-migrate` で移す。利用者向けの編集・再生成手順は `docs/novelai-prompts/README.md`。
- 人間がNovelAIの変数・要求の編集、生成・採用・ビルドを画面で操作したい場合は、`.agents/skills/novelai-batch-webui/SKILL.md` に従ってWebUIを起動し、表示されたURLだけを案内する（ブラウザーは起動しない）。
- ページ構成 `input/pages/page-NN.json` と組版指定 `input/typeset/page-NN.json` を残し、人間が `novelai_batch.py build --page N`（PSDは `--write-psd`）で同じページ・コマ・コマ内の配置のPNG・PSDを作り直せるようにする。コマ別の素材はコマより広い範囲を生成し、最上段のコマ枠とマスクで不要な部分を隠す。人間がコマンドで作ったPSDは、あとからペイントソフトで調整する前提とする。
- NovelAIのAPI接続には `scripts/novelai_api.py` と `docs/knowledge/novelai-api.md` を使う。キーの確認は `key-status`、生成なしの契約照会は `status`。秘密ファイルの本文を会話・ログへ表示しない。生成の送信（`--execute`）はエージェントが実行せず、要求確認後に人間が今回の費用確認を指定して１件ずつ実行する。確認フラグを未確認のまま付けるよう案内せず、生成依頼だけで有料利用の許可とみなさない。タイムアウト・失敗時は実行記録を確認し、結果不明のまま自動再送しない。
- PixAIを使う作品では、`docs/knowledge/pixai-composed-production.md`・`docs/knowledge/pixai-api.md`・`config/pixai-production-policy.json` を読む。要求は `scripts/pixai_compose.py` で組み立て、`input/pixai/requests/` へ１コマ１JSONで保存し、`scripts/pixai_batch.py` で生成・取得し直し（fetch）・採用・build を行う。NovelAIの手順・スクリプトと混ぜない。PixAIのクレジットの残高はAPIで照会できないため、利用者がその範囲のクレジット消費を明示許可した場合だけ `--confirm-credits` と `--cost-note` を付けて送信する。現行の公式文書にない項目（i2i・ControlNet・IP-Adapter等）は利用者の了承がある場合だけ `--allow-unverified` を付ける。キャラクター・絵柄・背景・LoRAの変数は `.env.pixai`（`PIXAI_CHAR_…`・`PIXAI_STYLE_…`・`PIXAI_BACKGROUND_…`・`PIXAI_LORA_…`）で、依頼があった場合だけ作る。画面での操作は `.agents/skills/pixai-batch-webui/SKILL.md`（URLだけを案内し、ブラウザーは起動しない）。キーの設定が必要なら `.env` または `.secrets/pixai.env` の記入例 `PIXAI_API_KEY=実際のキー` を示し、`pixai_api.py key-status`・`status`（画像生成なしの認証確認）で確かめる。
- NovelAIを使い始める際、キーの設定が必要なら `.secrets/novelai.env` の記入例 `NOVELAI_API_KEY=実際のトークン` をその場で示す。左辺は公開してよい設定名で、秘密にするのは右辺のトークンと説明し、会話への実値の貼付を求めない。設定済みなら再入力を求めない。利用者に詳しい接続確認プロンプトを書かせず、接続手順に沿って案内する。設定不備・認証失敗・通信障害を区別し、通信失敗だけでキーの修正を勧めない。接続制限の可能性があれば説明し、その実行環境の許可手順に従う。
- NovelAIの画風が未指定で、ユーザーから絵柄の参照素材の選定も委ねられていなければ、ユーザーの画風ID選択を待ってから作画を開始する。画風IDの選択が必要な場合や画風・見本の案内を求められた場合は、キット側の `resources/novelai-style-samples/index.html` の実在だけを確認し、その絶対パスだけを案内する。コピー元は `project.json` の `sourceKitRelativePath`（作品ルート基準）から解決する。不明・移動済み・見本が見つからない場合は未確認と伝えて場所を確認する。見本画像は作品へコピーしない。PixAIのモデル・画風プリセットの絵柄を聞かれた場合も同様に、キット側の `resources/pixai-model-samples/index.html` の絶対パスだけを案内する。

- 日本語推敲スキルの選択・初回導入・再開時の確認・無効化は `docs/knowledge/optional-skills.md` に従う。選択したスキルの取得に必要なGitがなければ、インストールしてよいかユーザーへ必ず確認する。Geminiを使うスキルは、環境が利用可能と分かっていても、文章の送信とGeminiの利用枠を消費してよいか導入前に必ず確認する。OPTIONの有効化だけではこの許可にならない。実際の明示回答がある場合だけ初期化処理へ `-GeminiConsent Granted` と回答・範囲を渡す。未回答・拒否なら取得・導入・試験呼び出しをせず、通常の制作を続ける。
- Antigravity CLI（`agy`、`agy -p` を含む）・Gemini CLI・Gemini APIは、エージェントがコマンド・子プロセス・スクリプト・フック・サブエージェントのどれでも起動・接続しない。規約違反の可能性があるため。スキルの実行契約に `agy` の起動手順があっても実行しない。Gemini側の編集は、依頼ファイルを作ってユーザー自身にAntigravityを直接操作してもらい、返された結果をエージェントが照合する。詳細は `docs/knowledge/optional-skills.md` の「Antigravity（agy）はエージェントから実行しない」と「手動実行の手順」。
- 推敲スキルは採用中のスキルと指定対象だけに使う。

- 基本の依頼はキャラ・あらすじ・ページ数の指定。追加設定なしでWeb用のページ漫画をPNGまで制作する。未指定の詳細は既定値と制作判断で補い、OPTIONの全項目や印刷仕様への回答を開始条件にしない。掲載形式・基本枠は `docs/knowledge/page-layout.md`、印刷を選ぶ場合だけ `PRINT-OPTION.md` を使う。
- コマ割りは既定で強化版コマ割りを使う。字コンテからページ配置を決めるときに `.agents/skills/manga-enhanced-panel-layout/SKILL.md` の手順でページごとに3案を設計し、採用案を書き出す。採用は既定で「おまかせ」とし、おすすめの案を採用して理由を記録し、ページごとの確認で制作を止めない。参照データは1作品の統計から作ったもので作者の癖を含むため、数値は「参照元の作品では」と断って示す。Python 3.10以上かPillowを用意できない環境では、テンプレート方式に切り替えて理由を記録する。
- `OPTION.md` で「コマ割りテンプレート」を「使用する」「原則使用する」「必須」にした範囲と、「強化版コマ割り」を「使用しない」にした作品では、テンプレート方式（旧方式）を使い、ページ作画の生成前に採用IDを決める。既存テンプレートでは意図した演出を十分に表現できない場合、Codexは該当ページを独自配置にできる（「必須」の範囲を除く）。対象ページ・演出意図・不使用の理由を `docs/production/PANEL-LAYOUT-POLICY.md` に残し、例外のたびに承認を求めない。詳細は `docs/knowledge/panel-layout-policy.md`。
- imagegenではコマ割りの方式にかかわらず、ページ作画の生成前にコマ配置と読み順を決め、番号付きレイアウト画像と各コマの内容を実際に渡す。IDやパスの文字列だけを渡して参照画像を添付した扱いにしない。ページ全体の一括生成を基本とし、コマ別生成は必要な場合に選ぶ。枠・吹き出し・文字を含めて生成してよいが、生成後は配置・内容・セリフを計画と照合し、説明用の番号・補助線が残っていれば修正する。NovelAI等は各環境の制作手順に従う。
- 寸法は「生成時の希望／生成後の実寸 → 枠配置 → 最終PNG」を区別し、幅×高さで案内する。既定は１ページ全体の生成画像の実寸に枠を合わせ、同じ寸法でPNGにする。サイズ変更時は余白・線幅も基準値から換算する。同梱枠素材の2000×3000pxを生成・書き出しの指定として案内しない。
- 文字・吹き出しはimagegenでは画像に含めて生成するのを基本とし、imagegen以外の手段では作画後に別に載せる。作画前に使用手段から判断し、組版方法の回答を制作開始条件にしない。imagegenでの別組版や、参照作成・局所修正だけの併用は `docs/knowledge/page-layout.md` の「文字・吹き出しの仕上げ」に従う。
- 作画後は画像を実際に開き、`docs/reviews/NAME-REVIEW.md` の「作画後の照合表」をコマごとに記入する（計画・画像で見えたもの・一致・採否）。別組版する場合は組版前に照合を終え、`scripts/typeset_manga.py` の点検結果と原画入りの確認画像の目視結果を「組版後の点検」に書く。imagegenで文字・吹き出し込みで生成した場合は生成後に完成ページを照合・点検する。会話のフキダシにはしっぽを付け、画中の物の文字は物として描く。依頼にない作品名・ページ番号を入れない。詳細は `docs/knowledge/japanese-manga-readability.md`。
- 依頼書・キャラ設定の口調の例は話し方の見本であり、そのまま台詞にしない。原文固定と指定された文字だけを字面どおりに使う（`docs/knowledge/manga/04-scene-dialogue-props.md` のD10）。
- 時間の切替・画面密度・動作のつながりをネームとPNGで点検する。文字の採用設定は `docs/production/DIALOGUE.md`、作品内で再利用する修正条件は `docs/reviews/NAME-REVIEW.md` に集約し、次ページで条件が合うか確認する。追加の文体推敲はOPTIONで選んだ対象だけに行う。

- ここは `New-MangaProject.ps1` または `New-MangaProject.sh` で作成された作品プロジェクト。作業フォルダがこの作品のルートであることを `project.json` とともに確認し、ここで漫画を制作する。配布元の制作キットへ戻って描いたり、さらに新規プロジェクトを作り直したりしない。キット内での例外制作を示すファイルは不要。雛形原本として読んでいる段階では、配布元の `AGENTS.md` に従って個別プロジェクトを作る。
- 漫画はまずPNGプレビューを提示し（NovelAIで組版した作品は、各ページを送りながら見られるHTMLも `docs/knowledge/novelai-composed-production.md` の「PNGプレビューをページ送りで確認するHTML」に従って作り、ブラウザーは起動せずパスを提示する）、修正があれば反映・再提示して、ユーザーに修正がないことを確認する。PSD作成の指示がない場合はいったん作らず、作るか聞いて回答を待つ。既にPSD作成の指示がある場合は再確認せず、PNGの修正確認後に作成・検証・引き渡しへ進む。返答がない状態を「修正なし」や作成指示とみなさない。PSDを依頼された場合の完成条件は `docs/knowledge/psd-handoff.md`。原則、人間がCLIP STUDIO PAINTで仕上げてから外部公開する。CBZはユーザーの明示指定がある場合だけ作成する。
- 説明・ノウハウ・記入項目・引き継ぎ・レイヤー名は日本語にする。日本語として通じるカタカナ語は使用可。製品名、出典URL、パス、機械用識別子は維持する。

- 一つのプロジェクトで一つの漫画を制作する。作品設定は `docs/story/`、整理した判断・出典・進捗は `docs/` に残す。
- 再開時は `docs/PROGRESS.md` と `docs/PLAN.md` を読む。着手・判断変更・生成/検証・中断の節目に現在地と次の行動を更新する。
- 制作開始時は `OPTION.md` を読み、ファイルがない・項目が未記載なら `docs/knowledge/project-options.md` の既定値を使う。ユーザー指定を優先し、コマ割りの方式（テンプレートを使う場合は採用率）を含む実効設定を一度説明して進める。採用値・出所・ファイルの有無とSHA-256を進捗に残す。
- 再開時と各工程の着手前に `OPTION.md` の変更を確認する。開始後に値が変わっていたら意図を確認し、回答までその変更が関係する作業への適用を保留する。会話で指示済みの変更は再質問しない。欠落時の既定値・削除・確認待ちの扱いは `docs/knowledge/project-options.md` に従い、採用した設定をこのファイルの既定方針へ反映する。詳細資料は必要なときだけ読む。
- 制作の共通知識・運用は `docs/knowledge/`。人物・情報・演技は `docs/knowledge/manga/`、読みやすさと共通レビューはknowledge直下の該当文書へ統合し、用途が同じ内容は該当文書へ集約する。参照先と利用Skillの対応は `docs/knowledge/review-workflow.md`。場面監修の知識は `docs/knowledge/supervision/`。必要な観点だけ読み、相談・レビュー時は `.agents/skills/` の該当Skillを使う。重点は `config/review-profiles.json` の1～5とシーン上書きに従う。
- 収録された監修テーマの効果が必要な場面では、字コンテ作成時に `.agents/skills/manga-supervision/SKILL.md` へ表現案を相談し、PNGプレビュー作成後に実際の画像を見て改善案を検討する。テーマは `docs/knowledge/supervision/routing.md` から選ぶ。版0.3.2の追加15テーマは試行版。中心効果と保つ感情をメインが指定して採否を統合する。専用知識のない効果は既存の汎用知識とレビューで扱う。確認事実・制作提案・未確認事項を分け、画像未確認の結果は予備点検とする。
- メインエージェントが制作方針とレビューの採否を統合する。Skillを手順として参照し、必要に応じて対象・目的・重点を渡してサブエージェントへ委任する。
- 映画的演出を動画で試すよう依頼された場合のみ `.agents/skills/manga-video-previsualization/SKILL.md` を使う。通常の漫画制作では動画生成を挟まない。動画の条件・速度・採否も作品側のdocsへ記録する。
- セリフとモノローグは既定で縦書き。採用済みの文字方向指定があれば従う。絵中の短い説明は横書き可。読み順と感情への効果を優先し、意図的な例外は理由を記録する。
- セリフの文字組みは原則上詰め。セリフ・ナレーションに「。」は使わない。「、」は１個の吹き出し・ナレーション枠の本文が20文字以上で、長文を読みやすく区切るために必要な場合だけ使う。つながった枠は１個として合算する。詳細は `docs/knowledge/japanese-manga-readability.md`。字コンテ・確定原文・推敲後の文章・PNGを同じ基準で確認する。
- `docs/knowledge/glossary.md` はレビュー時のみ使う。作品用語は `docs/story/TERMS.md` でレビューする。
- フィードバックは「残してほしい」と依頼された場合だけ `docs/feedback/` へ記録する。依頼がなければ記録するかの質問、還元候補の維持、「新規知見なし」の報告は不要。通常の進捗・制作判断・生成条件・検証記録は必要な範囲で残す。手順は `docs/knowledge/feedback-workflow.md`。
- APIキーは作品ごとの `.env`・`.secrets/` またはローカル環境変数で管理し、docs・共有テンプレート・画像メタデータ・フィードバックに書かない。
- `wait_agent` 使用時は推定残り時間の2倍を範囲内の `timeout_ms` として明示し、不明なら既定時間を明示する。この記載自体はエージェント委任を指示するものではない。

- ノウハウの入口は `docs/MANGA-KNOWHOW.md`。漫画の企画・字コンテ・ネームを主軸にし、映画・ドラマや `screenwriting-skills` は必要箇所だけ参照する。映画コンテを毎回作る工程にはしない。
- PNGの確認対象・回答とPSD作成指示の有無、PSDの仕様・検証・セリフ原文・人間へ残す仕上げは `docs/production/PSD-HANDOFF.md` と `docs/production/DIALOGUE.md` に記録する。PNG確認待ち・PSD作成回答待ちは正規の待機段階とし、依頼済みのPSDは作成・検証・引き渡しまで完了扱いしない。完成の依頼にPSDの自動作成、CBZ作成や外部公開を含めない。
