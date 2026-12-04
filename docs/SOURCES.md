# 出典と情報取得日

漫画・物語・映画的演出・画像制作・任意の動画試作・運用の参考にした外部情報をまとめる。

従来の参照先105件に加え、末尾に補助調査の10件を残している。2026-09-19に本文確認した場面監修の23件は [専用の出典台帳](knowledge/supervision/sources.md) に、参照項目と適用範囲を対応させて記載する。2026-09-20に本文確認したNovelAI Opusの契約・サイズ・Steps・利用上限・参照機能の料金は [AI制作のOpus節](knowledge/ai-production.md#novelai-opus)に出典URL・確認日・適用範囲を集約する。2026-11-25に確認したNovelAI V5の精密参照は [NovelAI API](knowledge/novelai-api.md#v5-precise-reference)、2026-10-25と2026-11-22に確認したPixAI APIは [PixAI API](knowledge/pixai-api.md) に同様に集約する。

日付は保存されていた確認記録に基づく。取得日が不明な資料は2026-09-12を補完日とし、実際の閲覧確認日と区別する。ここへの掲載は原典全文の読了、現在の仕様、再配布許可を意味しない。適用範囲と未確認事項は各知識文書を参照する。

映画・脚本の中心的な参照先と主題別の対応は[映画・脚本資料](knowledge/manga-sources.md)。漫画の作画・読み順は[漫画の基礎](knowledge/manga/00-manga-basics.md)、画像制作は[AI制作](knowledge/ai-production.md)、動画仕様は[動画モデルとプロンプト](knowledge/video-prompting.md)を参照。

| 出典 | 取得・確認日 |
| --- | --- |
| [NovelAI・契約条件](https://docs.novelai.net/en/subscription/) | 2026-09-20 |
| [NovelAI・FAQ（使用枠）](https://docs.novelai.net/en/faq/) | 2026-09-20 |
| [NovelAI・StepsとGuidance](https://docs.novelai.net/en/image/stepsguidance/) | 2026-09-20 |
| [NovelAI・拡大](https://docs.novelai.net/en/image/upscale/) | 2026-09-20 |
| [NovelAI・部分描画](https://docs.novelai.net/en/image/inpaint/) | 2026-09-20 |
| [NovelAI・画風指定](https://docs.novelai.net/en/image/tutorial-artstyles/) | 2026-09-20 |
| [NovelAI・数値強調](https://docs.novelai.net/en/image/strengthening-weakening/) | 2026-09-20 |
| [psd-tools・レイヤー](https://psd-tools.readthedocs.io/en/stable/reference/psd_tools.api.layers.html) | 2026-09-20 |
| [psd-tools・マスク](https://psd-tools.readthedocs.io/en/stable/reference/psd_tools.api.mask.html) | 2026-09-20 |
| [CC0 1.0・概要](https://creativecommons.org/publicdomain/zero/1.0/deed.ja) | 2026-09-20 |
| [S05: 水声社](https://comet-bc.stores.jp/items/684ba794f65f8000010119fc) | 2026-09-12 |
| [Rethinking skills and prompts for GPT-6 Astra](https://developers.openai.com/blog/rethinking-skills-and-prompts-for-gpt-6-astra) | 2026-09-12 |
| [ComfyUI img2img](https://docs.comfy.org/tutorials/basic/image-to-image) | 2026-09-12 |
| [ComfyUI ControlNet](https://docs.comfy.org/tutorials/controlnet/controlnet) | 2026-09-12 |
| [公式2511ワークフロー](https://docs.comfy.org/tutorials/image/qwen/qwen-image-edit-2511) | 2026-09-12 |
| [ComfyUI速度改善資料](https://docs.comfy.org/tutorials/video/minimax/minimax-h3) | 2026-09-12 |
| [ComfyUIネイティブワークフロー](https://docs.comfy.org/tutorials/video/minimax/minimax-h3-native) | 2026-09-12 |
| [ComfyUIプロンプトガイド](https://docs.comfy.org/tutorials/video/minimax/minimax-h3-prompt-guide) | 2026-09-12 |
| [LTX必要環境](https://docs.ltx.io/open-source-model/getting-started/system-requirements) | 2026-09-12 |
| [公式ComfyUIガイド](https://docs.ltx.io/open-source-model/usage-guides/text-to-video) | 2026-09-12 |
| [Precise Reference](https://docs.novelai.net/en/image/precisereference/) | 2026-09-12 |
| [NovelAI Seed](https://docs.novelai.net/en/image/seed/) | 2026-09-12 |
| [ComfyUI](https://github.com/Comfy-Org/ComfyUI/blob/master/comfy_extras/nodes_minimax_h3.py) | 2026-09-12 |
| [Lightricks公式リポジトリ](https://github.com/Lightricks/LTX-2) | 2026-09-12 |
| [MiniMax公式README](https://github.com/MiniMax-AI/MiniMax-H3) | 2026-09-12 |
| [ModelTC作者README](https://github.com/ModelTC/Minimax-H3-Turbo) | 2026-09-12 |
| [メーカー設定手順](https://github.com/ModelTC/Minimax-H3-Turbo/blob/main/COMFYUI_SETUP_AND_INFERENCE.md) | 2026-09-12 |
| [メーカーのモデル表](https://github.com/ModelTC/Minimax-H3-Turbo/blob/main/README.md) | 2026-09-12 |
| [faster-whisper開発元](https://github.com/SYSTRAN/faster-whisper) | 2026-09-12 |
| [Wan2.2開発元README](https://github.com/Wan-Video/Wan2.2) | 2026-09-12 |
| [脚本資料の公開リポジトリ](https://github.com/jtydhr88/screenwriting-skills) | 2026-09-13 |
| [脚本資料の利用表記](https://github.com/jtydhr88/screenwriting-skills#conventions) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/chekhov-dramaturgy/SKILL.md) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/chekhov-dramaturgy/reference.md) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/ozu-screenplay-style/SKILL.md) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/ozu-screenplay-style/reference.md) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/succession-series-writing/SKILL.md) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/succession-series-writing/reference.md) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/sw-american-case-studies/SKILL.md) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/sw-american-case-studies/reference.md) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/sw-character-conflict/SKILL.md) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/sw-character-conflict/reference.md) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/sw-chinese-opera-banqiang/SKILL.md) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/sw-chinese-opera-banqiang/reference.md) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/sw-chinese-series-practice/reference-cases.md) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/sw-chinese-series-practice/reference-rules.md) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/sw-chinese-series-practice/reference.md) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/sw-dialogue/SKILL.md) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/sw-dialogue/reference.md) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/sw-format-adaptation/SKILL.md) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/sw-format-adaptation/reference.md) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/sw-industry-business/SKILL.md) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/sw-industry-business/reference.md) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/sw-japanese-screenwriting/SKILL.md) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/sw-japanese-screenwriting/reference.md) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/sw-korean-french-screenwriting/SKILL.md) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/sw-premise-theme/SKILL.md) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/sw-premise-theme/reference.md) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/sw-scene-craft/SKILL.md) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/sw-scene-craft/reference.md) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/sw-series-case-studies/SKILL.md) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/sw-series-case-studies/reference-asia.md) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/sw-series-case-studies/reference-pilots.md) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/sw-series-case-studies/reference.md) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/sw-series-engine-bible/SKILL.md) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/sw-series-engine-bible/reference-documents.md) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/sw-series-engine-bible/reference-samples.md) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/sw-series-engine-bible/reference.md) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/sw-series-structure/SKILL.md) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/sw-series-structure/reference.md) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/sw-sitcom-comedy/SKILL.md) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/sw-sitcom-comedy/reference.md) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/sw-story-structure/SKILL.md) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/sw-story-structure/reference.md) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/sw-workflow/SKILL.md) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/sw-workflow/reference.md) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/sw-workflow/terms.md) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/sw-writers-room/SKILL.md) | 2026-09-13 |
| [対応する脚本資料](https://github.com/jtydhr88/screenwriting-skills/blob/main/plugins/screenwriting/skills/sw-writers-room/reference.md) | 2026-09-13 |
| [Turboノード](https://github.com/larryvrh/ComfyUI-MiniMax-H3-Turbo) | 2026-09-12 |
| [IP-Adapter開発元](https://github.com/tencent-ailab/IP-Adapter) | 2026-09-12 |
| [Comfy-Orgモデルカード](https://huggingface.co/Comfy-Org/MiniMax-H3) | 2026-09-12 |
| [配布ファイル](https://huggingface.co/Comfy-Org/MiniMax-H3/blob/main/loras/minimax_h3_fl2v_turbo_8step_v1.0_comfyui_bf16.safetensors) | 2026-09-12 |
| [公式モデルカード](https://huggingface.co/Qwen/Qwen-Image-Edit-2511) | 2026-09-12 |
| [Diffusers LoRA](https://huggingface.co/docs/diffusers/training/lora) | 2026-09-12 |
| [Diffusers Reproducibility](https://huggingface.co/docs/diffusers/using-diffusers/reusing_seeds) | 2026-09-12 |
| [Turbo作者モデルカード](https://huggingface.co/larryvrh/MiniMax-H3-Turbo-Lora) | 2026-09-12 |
| [公式画像APIスキーマ](https://image.novelai.net/docs/doc.json) | 2026-09-12 |
| [NovelAI公式画像API](https://image.novelai.net/docs/index.html) | 2026-09-12 |
| [NovelAI公式画像APIスキーマ（生成は人間の個別の操作で起動するという利用条件の記載。閲覧用の入口は上の行の `index.html` で、本文はこのスキーマ）](https://image.novelai.net/docs/doc.json) | 2026-12-04 |
| [PixAI公式ブログ・Muse×PixAI APIの使い方（AIエージェントによる一括生成の案内と本キットの紹介）](https://blog.pixai.art/ja/muse-pixai-api-guide-ja/) | 2026-12-04 |
| [AGENTS.md公式文書](https://learn.chatgpt.com/docs/agent-configuration/agents-md) | 2026-09-12 |
| [OpenAI公式Skills文書](https://learn.chatgpt.com/docs/build-skills) | 2026-09-12 |
| [ChatGPTデスクトップアプリ](https://learn.chatgpt.com/docs/app) | 2026-09-13 |
| [ChatGPT Quickstart](https://learn.chatgpt.com/docs/quickstart) | 2026-09-13 |
| [Projects and chats](https://learn.chatgpt.com/docs/projects) | 2026-09-13 |
| [Codex IDE extension](https://learn.chatgpt.com/docs/codex/ide) | 2026-09-13 |
| [MIT License原文](https://opensource.org/license/mit) | 2026-09-13 |
| [MiniMax始終フレーム系ガイド](https://raw.githubusercontent.com/MiniMax-AI/MiniMax-H3/main/skills/h3-prompt-writing/references/base-en.txt) | 2026-09-12 |
| [MiniMax全参照ガイド](https://raw.githubusercontent.com/MiniMax-AI/MiniMax-H3/main/skills/h3-prompt-writing/references/ref-en.txt) | 2026-09-12 |
| [小学館: まんが用語をおぼえよう！](https://shincomi.shogakukan.co.jp/training/001.html) | 2026-09-12 |
| [小学館・原稿制作](https://shincomi.shogakukan.co.jp/training/002.html) | 2026-09-13 |
| [コマ割りについて（前編）](https://shincomi.shogakukan.co.jp/training/004.html) | 2026-09-12 |
| [コマ割りについて（後編）](https://shincomi.shogakukan.co.jp/training/005.html) | 2026-09-12 |
| [小学館: フキダシとセリフ](https://shincomi.shogakukan.co.jp/training/006.html) | 2026-09-12 |
| [公式説明](https://tips.clip-studio.com/ja-jp/articles/6549) | 2026-09-13 |
| [ClipStudioOfficial: フキダシをつくろう！](https://tips.clip-studio.com/ja-jp/articles/863) | 2026-09-12 |
| [Alfred Hitchcock: my own methods](https://www.bfi.org.uk/sight-and-sound/features/alfred-hitchcock-my-own-methods) | 2026-09-12 |
| [Effective Storytelling, Design Tips](https://www.clipstudio.net/en/comics-manga/design-tips/) | 2026-09-12 |
| [Pro Artist’s Guide to Comic & Manga Layouts, Paneling, Flow](https://www.clipstudio.net/how-to-draw/archives/160963) | 2026-09-12 |
| [S02: 小方孝、表3・印刷頁541](https://www.jstage.jst.go.jp/article/jcss/14/4/14_4_532/_pdf/-char/ja) | 2026-09-12 |
| [集英社 / 第三回 読みやすい画面作り](https://www.jump-mangasho.com/chair/image/shinsekai/moue_jump_no089/089_03/) | 2026-09-12 |
| [S06: KADOKAWA](https://www.kadokawa.co.jp/product/200809000491/) | 2026-09-12 |
| [S04](https://www.kadokawa.co.jp/product/322504000720/) | 2026-09-12 |
| [S01: 原典公開抜粋](https://www.perlego.com/book/3273841/morphology-of-the-folk-tale-pdf) | 2026-09-12 |
| [S03: The Actantial Model、2.2・2.5・2.6](https://www.signosemio.com/pages/greimas/actantial-model.php) | 2026-09-12 |
| [W3C: 日本語組版処理の要件](https://www.w3.org/TR/jlreq/) | 2026-09-12 |

## 補助調査の参照先

取得を試みた日を含め、確認記録の日付はすべて2026-09-12。本文未確認の資料を制作上の主張の根拠にしない。

| 参照先 | 記録日 | 確認範囲 |
| --- | --- | --- |
| [NovelAI API資料の入口](https://api.novelai.net/docs) | 2026-09-12 | 画像APIの具体的な根拠には、画像用スキーマを使う |
| [北海道大学の公開論文](https://eprints.lib.hokudai.ac.jp/dspace/bitstream/2115/52635/1/JIMCTS16_03.pdf) | 2026-09-12 | 周辺資料として参照。本文の分類の根拠には採用していない |
| [広告・大塚英志インタビュー](https://note.kohkoku.jp/n/needc21a3ccfc) | 2026-09-12 | 無料の冒頭部分のみ。以後の本文は未確認 |
| [MIT掲載のプロップ資料](https://projects.csail.mit.edu/workbench/update/guides/propp.1968.texas.redacted.pdf) | 2026-09-12 | 取得できず本文未確認 |
| [講談社の書誌情報1](https://www.kodansha.co.jp/book/products/0000025396) | 2026-09-12 | 書誌候補。本文の主張の根拠には使わない |
| [講談社の書誌情報2](https://www.kodansha.co.jp/book/products/0000025400) | 2026-09-12 | 書誌候補。本文の主張の根拠には使わない |
| [Edinburgh掲載のHammond論文](https://www.pure.ed.ac.uk/ws/portalfiles/portal/25140734/Hammond2011.pdf) | 2026-09-12 | 取得できず本文未確認 |
| [小方孝の発表資料](https://www.skoba.org/papers/2007a_slide.pdf) | 2026-09-12 | 取得できず本文未確認 |
| [Kentucky掲載のプロップ資料](https://www.uky.edu/~jrouhie/rae370_proppmagic.html) | 2026-09-12 | 取得できず本文未確認 |
| [W3C 日本語組版処理の要件](https://www.w3.org/TR/jlreq/ja/) | 2026-09-12 | 文字組みの補助資料。漫画の演出規則とは区別する |
