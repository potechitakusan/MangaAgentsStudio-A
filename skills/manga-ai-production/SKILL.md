---
name: manga-ai-production
description: キャラ参照絵やページ配置から漫画のページ・コマを生成・編集し、PNGプレビューで確認・修正して、指示のあるPSD原稿を人間へ引き渡すときや、表情・ポーズ・見た目の再現実験を行うときに使う。
---

# 漫画の画像制作とPSD引き渡し

パスは作品のルート基準。担当する観点のキーは `characterConsistency`（重点の読み方は `docs/knowledge/review-workflow.md`）。内容の判断には `docs/knowledge/ai-production.md` の該当箇所を使う。

## 始める前に

- 対象（シーン・ページ・コマ）、狙い、入力（あらすじ・字コンテ・ネーム・原稿・参照絵）、キャラの固定特徴、変えたい要素、使える生成環境を確かめる。
- プロンプトまでの依頼なら、字コンテから生成単位ごとに作画指示をまとめ、未確定の設定を分けて渡す。キーの設定や接続確認を求めず、送信・画像生成は行わない。
- 画像を生成・編集する場合は、使う道具やSkillが実際に提供されていることを確かめる。提供されていないツール・APIを、あるものとして実行しない。指定されたモデル名の実在と互換性を調べ、未導入を導入済みと扱わない。
- 字コンテの各ページの読み順・構図・文字量と `docs/knowledge/manga/08-workflow-review.md` の工程選択を確認する。ネームを省くページは字コンテから直接作画指示を作る。ネームを作る範囲は `docs/knowledge/panel-layout-policy.md` に従う。指定された資料・必須工程を守る。

- 衣装・持ち物・背景などの変化を追うときは `docs/story/INFORMATION-SHEET.md` を参照。必要なら `python scripts/prop_states.py --page 3` のように確認し、コマ別なら `--order` も指定する。制作メモや知られてはいけない情報を除き、各コマの見える状態を指示に反映する。

## 使う手段ごとに読むもの

使う手段の行だけを読む。imagegenだけを使う作業では、NovelAI・PixAIの文書を読まない。NovelAIとPixAIの手順・スクリプトを混ぜない。

| 手段 | 読むもの・守ること |
| --- | --- |
| imagegenでページ・コマを作画する | `docs/knowledge/panel-layout-policy.md` の「imagegenへ渡すものと生成後の照合」。ページ一括生成を基本に、字コンテから各コマの内容を読む順に渡す。ネームを作った場合は番号付き画像も実際に渡す。コマ別生成は理由を記録する |
| NovelAI | `docs/knowledge/novelai-composed-production.md`。要求を作る・直す・点検するときは「要求プロンプトの組み立て」「場面の関係と継続状態を各要求へ展開する」「送信前の内容照合」を必ず読む。人物・物の位置を指定するコマは「配置ピン（Character Positions）」と `docs/knowledge/novelai-api.md` の「配置ピンの要求」。費用は `docs/knowledge/ai-production.md` のOpus節。生成の送信はエージェントが実行せず、利用者が１件ずつ実行する |
| PixAI | `docs/knowledge/pixai-composed-production.md` と `docs/knowledge/pixai-api.md`。機能の使い分け（batchSize 4、インペイント、i2i、ControlNet、LoRA）は「PixAIで使える表現の幅」と各機能の節。利用者が範囲を明示して許可した生成だけを送る。公式文書にない項目は、利用者の了承がある場合だけ使う |
| 下絵・撮影・参照画像を条件に、コマ別に作画する（Qwen、ComfyUI、NovelAIの画像入力など） | `manga-external-panel-i2i` と `docs/knowledge/external-panel-i2i.md`。これは入力の方式なので、使う生成サービスの行（NovelAIなら上の行）も合わせて読む。接続確認だけ、文字だけの生成、imagegenによる新規の作画には使わない |
| 参照絵だけを作る、表情・ポーズ・見た目の再現を試す | 下の「再現の実験」 |
| 支給された素材や採用済みの原画から組版する | `scripts/typeset_manga.py` と `docs/knowledge/japanese-manga-readability.md`、下の「作画後の照合と組版」 |

文字・吹き出しは `docs/knowledge/page-layout.md` の「文字・吹き出しの仕上げ」に従う。imagegenでは画像に含めて生成するのを基本とし、それ以外の手段では作画後に別に載せる。作画の前に使う手段から判断し、組版方法への回答を制作開始の条件にしない。枠・吹き出し・文字を含めた生成を一律に禁止しない。

## 作画後の照合と組版

- 作画後は画像を実際に開き、`docs/reviews/NAME-REVIEW.md` の「作画後の照合表」をコマごとに記入する。
- 移した物が元の場所にも残っていないか見る。再利用する枠は `docs/production/PANEL-LAYOUT-POLICY.md` の「採用PNGの実際の枠を一度測って使う」に従い記録し、比較・小物の参照・吹き出しの確認や、依頼されたPSDに使う。
- 別に組版する場合は、組版の前に照合を終える。組版後は `scripts/typeset_manga.py` の点検結果と、原画入りの確認画像を見た結果を「組版後の点検」に記入する。
- imagegenで文字・吹き出し込みで生成した場合は、生成後に完成ページを計画・原文と照合し、番号などの混入やずれを直す。
- 文字・フキダシ・画中の文字の扱いは `docs/knowledge/japanese-manga-readability.md` に従う。依頼にない作品名・ページ番号を入れない。

## 再現の実験

- 反復して比べる作業はComfyUI、局所の編集は利用できる画像編集機能を候補にする。NovelAIの出力をComfyUIで絵柄へ寄せる場合は、元の特徴を残す条件も記録する。
- seedの固定だけで、キャラの一貫性を保証しない。
- 実験は `docs/experiments/TEMPLATE.md` の形式で、条件・試行数・失敗・結果を残す。生成していなければ未実証と明示する。
- 認証キーの値を回答やログへ書かない。

## 結果の返し方

結果の項目と記録の様式は `docs/knowledge/review-workflow.md` の「レビュー記録」に従う。採否はメインエージェントが統合する。

## 完成までの流れ（PNGの確認からPSDへ）

漫画を完成させる依頼では、`docs/knowledge/manga/08-workflow-review.md` と `docs/knowledge/psd-handoff.md` を読む。

1. 制作素材からPNGプレビューを作り、点検して提示する。修正があれば反映して再提示し、最新のPNGについて修正がないことをユーザーに確認する。
2. PSD作成の指示がなければ、作るかを聞いて回答を待つ。まだ作らない。PNGへの「修正なし」や返答なしを、PSD作成の指示とみなさない。既に作成の指示があれば再確認せず、PNGの修正確認後に作成・検証・引き渡しへ進む。
3. 絵・文字・フキダシなど、分けて制作できる範囲をPSD作成の前から保持し、確定セリフを `docs/production/DIALOGUE.md` に残す。確認したPNG・版・回答とPSD作成指示の有無を、`docs/production/PSD-HANDOFF.md` と進捗へ記録する。
4. 依頼されたPSDは、再読込・レイヤー・確認済みPNGとの合成結果の照合・全ページの通読を行い、仕様・未確認事項・統合済みの箇所・人間に残す仕上げを記録して引き渡す。

- PNG確認待ち・PSD作成回答待ちは正規の待機段階。PNGだけ・相談・部分生成だけの依頼は、その対象で完了する。
- 原則、人間がCLIP STUDIO PAINTで仕上げてから外部公開する。CBZはユーザーの明示指定がある場合だけ作る。
- PSDに文字のレイヤーがあっても、CLIP STUDIO PAINTで文字を再編集できると仮定しない。実際の読み込みを確認できなければ、未確認と明記する。説明とレイヤー名は日本語にする。
