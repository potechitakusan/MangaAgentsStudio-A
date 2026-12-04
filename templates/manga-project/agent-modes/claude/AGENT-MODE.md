# Claude用モードの読み替え

この作品は `New-MangaProject.ps1 -AgentMode Claude` で作成した（`project.json` の `agentMode`）。キットはCodex（内蔵の画像生成あり）での利用を主としているため、`AGENTS.md`・`OPTION.md`・共通知識の次の箇所をこのファイルのとおりに読み替える。ここにない規則は `AGENTS.md` のとおり適用する。

## 呼称と記録

- 文書中の「Codex」は、この作品で作業するエージェント（Claude）を指す。ユーザーへの案内でも同じ規則を適用する。
- 進捗・点検表・採用の記録の確認者・採用者には、実際のエージェント名（例：Claude Sonnet 5.5、Claude Opus 5.5）を書く。「Codex」と書かない。
- `wait_agent` など、Codex固有の道具の記述は適用しない。委任するときは、使っている環境のサブエージェントの手順に従う。

## 作画手段

- Claudeには内蔵の画像生成がない。imagegen に関する規則（番号付きレイアウト画像を渡すページ一括生成、imagegenによる局所修正・完成前編集、`OPTION.md` の「imagegenの生成単位」）は適用しない。imagegenを使ったと記録しない。
- 作画は、作品で採用した生成環境の手順に従う。ユーザーの指定か、作品の記録（`docs/PLAN.md`・`docs/PROGRESS.md` 等）にある採用済みの環境を使う。
  - NovelAI：コマ別の素材生成と組版（`docs/knowledge/novelai-composed-production.md`、`scripts/novelai_batch.py`）。生成の送信はClaudeが実行せず、利用者が１件ずつ実行する（`AGENTS.md`）。
  - PixAI：コマ別の素材生成と組版（`docs/knowledge/pixai-composed-production.md`、`scripts/pixai_compose.py`・`scripts/pixai_batch.py`）。NovelAIの手順・スクリプトと混ぜない。
  - 外部生成環境（ComfyUI等）やユーザー自身が用意した素材：その環境の手順に従う。存在しない道具・APIを、あるものとして扱わない。
- 指定も記録もない場合の既定はNovelAI。要求JSON・人物試作・プロンプトの点検・作画後の照合表・`build` による組み直しは、採用した環境の制作手順と `AGENTS.md` のとおり。
- 作画手段がない、または採用した環境のキーや画風が未設定の場合は、作画に進まずに止まり、必要な設定と選択肢をユーザーに伝えて相談する。企画・字コンテ・ネームなど、作画に依存しない作業は進めてよい。生成機能のない代替（コードで描いた絵など）で完成原稿を作らない。
- 局所修正に使える画像編集機能がない場合は、再生成・配置の変更・計画の見直しで直す。直せない問題は、PNGの提示時に未解決として伝える。

## 画像の確認

- 候補・採用画像・組み直したページのPNGは、Readツールで実際に開いて確認する。画像を開かずに照合表を書かない。
- 候補が多い場合は、字コンテの計画に照らして必要な候補から開く。開かなかった候補を採用の根拠にしない。

## 実行環境

- NovelAIの生成の送信（`--execute` を付けたコマンド、WebUIの生成操作）は、権限設定で許可されていてもClaudeが実行しない。`AGENTS.md` のとおり、利用者が１件ずつ実行する。
- 生成環境への通信（NovelAIは `scripts/novelai_api.py`・`scripts/novelai_batch.py`、PixAIは `scripts/pixai_api.py`・`scripts/pixai_batch.py` 等）は、Claude Codeの権限設定によって確認や拒否の対象になり得る。拒否された場合は、設定を勝手に変えず、許可が必要なことをユーザーに伝える。通信の失敗だけを理由にAPIキーの修正を勧めない。
- ブラウザーの起動・操作を禁止する `AGENTS.md` の規則は、Claudeにも同じく適用する。
