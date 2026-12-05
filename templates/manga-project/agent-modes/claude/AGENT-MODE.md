# Claude用モードの読み替え

この作品は `New-MangaProject.ps1 -AgentMode Claude` で作成した（`project.json` の `agentMode`）。作業ルールの正本は `AGENTS.md`。このファイルは、Claudeで作業する場合だけの違いを示す。ここにない規則は `AGENTS.md` のとおり適用する。

## 呼称と記録

- `OPTION.md`・共通知識・記録用の文書に残る「Codex」は、この作品で作業するエージェント（Claude）を指す。ユーザーへの案内でも同じ。
- 進捗・点検表・採用の記録の確認者・採用者には、実際のモデル名（例：Claude Sonnet 5.5、Claude Opus 5.5）を書く。「Codex」と書かない。
- Skillが一覧に出ない場合も、`.agents/skills/<名前>/SKILL.md` を直接読んで使う。委任するときは、使っている環境のサブエージェントの手順に従う。

## 作画手段

- Claudeには内蔵の画像生成（imagegen）がない。`AGENTS.md` のimagegenの節と、`OPTION.md` の「imagegenの生成単位」は適用しない。imagegenを使ったと記録しない。
- 指定も記録もない場合の既定の生成環境はNovelAI。
- 存在しない道具・APIを、あるものとして扱わない。

## 画像の確認

- 候補・採用画像・組み直したページのPNGは、Readツールで実際に開いて確認する。画像を開かずに照合表を書かない。
- 候補が多い場合は、字コンテの計画に照らして必要な候補から開く。開かなかった候補を採用の根拠にしない。

## 実行環境

- 生成環境への通信（`scripts/novelai_api.py`・`scripts/novelai_batch.py`、`scripts/pixai_api.py`・`scripts/pixai_batch.py` 等）は、Claude Codeの権限設定によって確認や拒否の対象になり得る。拒否された場合は、設定を勝手に変えず、許可が必要なことをユーザーに伝える。
- `AGENTS.md` の「必ず守る境界」は、Claudeにも同じく適用する。NovelAIの生成の送信は、権限設定で許可されていてもClaudeが実行しない。
