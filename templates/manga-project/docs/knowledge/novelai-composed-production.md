# NovelAI素材生成＋Codex組版の標準手順

ユーザー採用：2026-09-20。NovelAIで漫画制作を始めるときに読む。生成条件は時間とモデルで変わるため送信直前に再確認する。

**生成の送信は人間が１件ずつ行う（2026-12-04）。** NovelAIの利用条件により、Codexは `--execute` 付きの生成コマンドやWebUIの生成操作を実行しない。Codexは要求の作成と送信なしの確認までを行い、生成するコマと方法（WebUIのURL、または要求ごとのコマンド）を利用者へ案内し、生成完了の連絡を受けてから照合・採用・組版へ進む。この文書の「生成する」は、特に断らない限り利用者による生成を指す。根拠と扱いの一覧は [生成は人間が１回ずつ起動する](novelai-api.md#human-action)。

## 制作開始と画風

1. 作品のOPTION、既存の画風指定、`config/novelai-production-policy.json` を確認する。作品固有の指示を優先する。
2. ユーザーが絵柄の参照画像を指定したか、参照素材の選定を委ねた場合は、その画像または選んだ画像と採用理由を記録する。精密参照として送るには有料利用の許可が必要で、[確認の手順](#precise-references)に従う。許可がなく画風IDも決まっていない場合と、画風の指定も選定の委任もない場合は3番の見本案内へ進み、ユーザーの画風ID選択を待つ。見本の案内を求められた場合は3番に従う。
3. 見本はキットの `resources/novelai-style-samples/index.html`。`project.json` の `sourceKitRelativePath` を作品ルート基準で解決し、`config/novelai-style-presets.json` の `kit_sample_library_relative_path` を結合する。ファイルの実在だけを確認し、その絶対パスだけを案内する。画風案内ではHTML本文・画像を開いたり読み込んだりせず、候補の列挙・特徴説明・要約・比較提案・画像添付を行わない。記録のない既存作品では、会話等で既知のキット設置先を使ってよい。設置先が不明、移動済み、または見本が存在しない場合は未確認と伝えて場所を確認し、絶対パスを推測しない。見本画像は作品へコピーしない。
4. 画風IDの選択を待つ場合は、0 Anlasの生成試作も含め画風に依存する作画を保留し、依頼されたあらすじ整理などは進めてよい。選択回答を受けて `config/novelai-style-presets.json` の該当IDと照合し、作品の採用IDとプロンプトを記録する。`default_ids` は選択可能なIDの一覧であり、候補説明・全画風の混合・先頭候補の無断自動選択を指示するものではない。特定作家・漫画家の名前は使わない。`sample_prompt_prefix` は見本用の人物数指定であり、実作品で全コマを女性2人に固定する規則ではない。
5. 採用した画風文・除外文・人物外見文・主要生成設定を共通化し、コマごとに動作・画角・背景だけを変える。seedだけで一貫性は保証しない。指定場面に見える人物だけのキャラクタープロンプトを送る。

現在の11画風は掲載順の `style-01`〜`style-11`（2026-10-06更新。`style-11` は同日のユーザー追加指定で、画風文に品質語を含み、見本のネガティブはスクリプトの既定）。2026-09-21時点は10画風。同日のユーザー指示で「細く鋭い線のお絵描き」を除外し、直前の `style-10`（かわいいカラー漫画）を `style-09`、`style-11`（かわいいモノクロ漫画）を `style-10` へ詰めた。見本HTML・カタログ・新規作品の設定は同じIDを使う。既存作品の旧IDを新IDとして読み替えず、必要な場合は画風名とプロンプトを照合する。

## 素材生成と組版

文字だけのt2iと、初期画像・参照画像を使う方式を区別する。画像条件付きのコマ作画を選んだ場合だけ `manga-external-panel-i2i` と [共通手順](external-panel-i2i.md) を併用し、入力の実装・追加費用は [API手順](novelai-api.md) で確認する。V5の精密参照だけを使う場合は、この文書の[確認と使い方](#precise-references)・[衣装の描き分け](#costume-references)の節に従う。画風選択・費用確認・文字と枠の分離はt2iにも適用する。Qwenの画像順や強度をNovelAIへ流用しない。

Codexでコマ割りと読み順を設計し、NovelAIは文字・枠のない組版用イラストに使う。全身や周囲の余白を残しやすい構図で生成し、配置時に回転・拡大・部分表示する。必要な場面では人物だけを枠より前へ置く。見せたい接点・顔・手と、文字を置く余地を生成前に決める。

セリフ量が多いコマでは人物が画面中央を塞がないよう、フキダシを置く予定位置（右上または左上）の反対側・やや下寄りに被写体を寄せる（制作提案。効果は実画像で照合）。[配置ピン](#position-pins)を使う場合は `x` を `0.35` または `0.65` 付近、`y` を `0.55〜0.65` 付近にする候補と自然言語の位置指定を揃える。既定除外プリセットに含まれる `negative space` の影響で余白が埋まりやすい場合は、被写体の大きさや位置の語で調整し、生成後に文字を置く余地を実画像で確認する。

[ネームを省く場合](manga/08-workflow-review.md#route)は、字コンテで決めた読み順と必要な縦横比を使い、各コマの見える内容からこの手順の要求プロンプトを作る。３案の図やネームの完成を待たない。人物試作・送信前の照合・費用と許可の確認はこの文書に従う。組版時に使う `layout.json` は[段ごとの指定](page-layout.md#rows)でも作れる。

<a id="costume-references"></a>

### V5の精密参照で衣装を描き分ける

使うかは[確認の手順](#precise-references)で決め、許可された範囲で次の方法を使う。V5の精密参照はコマの要求ごとに絵柄・キャラ・衣装を指定できる。着替えの前後で絵柄とキャラを保ちたい場合は、絵柄とキャラの参照を共通にし、衣装参照を着替え後の装いに差し替えて試す。採用した参照画像は版を固定して原本を保管し、各コマの要求で相対パス・種類・強度を記録する。絵柄を漫画全体で統一する場合は、各コマではなく作品全体の既定（`input/novelai/reference-defaults.json`。WebUIの変数タブで設定）に置き、絵柄を変えるコマだけコマで指定する。キャラ・衣装の画像を差し替えるときは、WebUIの変数タブの一覧から使っている画像ごとにまとめて置き換えられる。参照画像を大きく変えた場合は、プロンプトの特徴・衣装の説明も合わせて直す（元の説明が残ると画像がプロンプトの方に引っ張られた。2026-11-26の利用者の観察）。[V5の精密参照の指定方法と費用](novelai-api.md#v5-precise-reference)

複数の衣装を描き分ける必要があるときは、次の方法から試す。

1. **参照を用意する**。1着を1枚に収め、コマに必要な衣装を添付する。複数の衣装が並んだ見本を使う場合は、襟や裾など識別に必要な部分を残して1着ずつ切り出す。
2. **どの衣装がどこに見えるかを書く**。着用する場合は人物別の本文に、画面で見える色・襟・胸飾り・留め具・裾などから識別に必要な特徴を書く。左右の記述は配置ピンを使う場合もそろえる。ハンガーに掛かった衣装などは、場面共通の本文に置き場所と特徴を書き、人物が今着ている服との関係を明示する。
3. **試作と参照を見比べる**。誰がどの衣装を着ているか、置かれた衣装が合っているか、片方だけの特徴がもう片方に出ていないかを点検する。曖昧な色名や飾りの名前は、必要に応じて見える形・色・素材で具体化する。本文の変更を評価するときは[同じSeedでの比較手順](#batch)を使う。

この手順はV5 Curatedの少数の試作で観察した混在と修正例に基づく。[モデル別の観察](image-generation/novelai-v5.md#n6)

### 本番前の人物試作

コマの生成へ進む前に、主要人物ごとに人物試作の要求を用意し、利用者に１回ずつ生成してもらう（既定はOpusの無料条件内。複数人物を１枚にまとめてもよい）。精密参照を使うかの確認と使い方は[V5の精密参照を使うか確認する](#precise-references)に従う。字コンテやキャラ設定の外見（髪の長さ・色、眼鏡、上着と制服の重ね順、小物の左右）と照合し、ずれがあれば人物の外見文を直してから本番へ進む。試作と修正内容は制作記録へ残す。依頼で人物試作を省く指示がある場合はそれに従う。

<a id="precise-references"></a>

### V5の精密参照を使うか確認する（キャラ・衣装・絵柄）

V5の精密参照は有料のため自動では使わず、許可された範囲だけで使う。役立つ場面がある作品では、使うかをユーザーに1回だけ確認する。キャラ・衣装・絵柄は別々に聞かず、該当する種類をまとめて聞く。`OPTION.md` の「NovelAI V5の精密参照」や会話で種類ごとの使う・使わないが決まっていれば、その指定に従い、決まった種類は再確認しない。

| 種類 | 確認する場面 | 使わない場合の揃え方（参照の追加料金なし） |
| --- | --- | --- |
| キャラ | 同じ人物が複数のコマに出る | 人物ごとの外見文・人物試作・作画後の照合 |
| 衣装 | 同じ衣装が複数のコマに出て細部まで揃えたい、着替えがある、複数の衣装を描き分ける | 衣装の見える特徴を人物別の本文へ書き、作画後に照合 |
| 絵柄 | ユーザーが絵柄の参照画像を指定した・選定を委ねた、または画風文だけでは絵柄が揃わない | 採用した画風IDの画風文を全コマで共通にする |

**確認の内容**：画風IDの選択を待つ場合はその案内と一緒に、待たない場合は人物試作の前に、次を簡潔に示す。

- 追加料金は参照画像1枚につき5 Anlas。概算は「対象のコマ数×1コマの参照枚数（キャラ・衣装・絵柄の合計）×5 Anlas」。種類ごとの額と合計を示す。作り直しにも同じ額がかかる。コマ数が未確定なら、1コマの額とおおよその範囲を示す。
- 生成本体の料金は別。参照付きの生成にOpusの無料条件が適用されるかは、キットでは未検証。
- 参照画像はNovelAIへ送信される。参照の編集と参照付きの生成は、端末かWebUI（利用者が許可と上限Anlasを入力する）で行う。
- 使わない場合は、上の表の方法で揃える（既定）。

回答がない種類と「使わない」種類は、参照なしで進める。この回答待ちだけを理由に、企画・ネーム・人物試作・参照なしの作画を止めない。ただし、絵柄の参照が許可されず、画風IDも決まっていない場合は、画風IDの選択を待つ。「揃えてほしい」という依頼、参照画像の提供、参照素材の選定の委任だけでは、有料利用の許可とみなさない。

**許可を得た場合**：

1. **許可の範囲を記録する**。対象の種類・コマ・上限Anlasを `docs/production/NOVELAI-BATCH.md` に記録する。上限の指定がなければ、示した概算を上限とする。支払上限を自動で止める機能はないため、作り直しを含む送信数から消費見込みを数え、上限を超える送信の前に止めて報告する。
2. **参照画像を用意する**。ユーザーが指定した画像があればそれを使う。ない場合は次のとおり。`input/novelai/references/` に版の付いた名前（`mio-v1.png` 等）で保存し、上書きしない。
   - キャラ：外見を照合して採用した人物試作。1人1枚で、顔・髪・全身の服が見える単純な背景の画像にする。複数人物をまとめた試作は1人ずつ切り出すか、単独で試作し直す。
   - 衣装：1着を1枚に収めた画像。作り方と書き方は[衣装の描き分け](#costume-references)に従う。
   - 絵柄：採用した試作かコマのうち、目標の線・塗りに最も近い1枚。作品内では同じ画像を使い続ける。キット側の画風見本は作品へコピーせず、参照にも使わない。第三者の作品は、使ってよいことを確認できたものだけを使う。
3. **種類を選ぶ**。参照を足すほど追加料金が増えるため、必要な種類だけを付ける。
   - 服が変わらない人物は `character-same-outfit`、着替える人物は `character` から試す。別の衣装を着せるときは `character` と `outfit` を組み合わせる。
   - 絵柄だけなら `style`。キャラと絵柄を同じ画像から取る場合は `character-and-style`（服も優先するなら `character-and-style-same-outfit`）にすると、参照1枚で済む。
4. **1人が映る1コマで試す**。送信なしの確認で追加料金を見てから、許可の範囲で利用者が1枚生成する。許可が追加料金だけの場合は、送信前に `python -X utf8 scripts/novelai_api.py status` で残量を1回確かめ、不足・不明なら送信しない。確かめた場合だけ `--allow-anlas` と `--confirm-v5-allowance` を併用する（照会結果が契約・利用上限の不足を示せば止まる。`--allow-anlas` だけでは不足でも止まらない）。生成後に `status` の残量の数値か、NovelAIの画面のAnlas残高を前後で比べ、実際の消費を記録する。見込みより多い場合や、確認できない場合は、残りを送信せずに報告する。
5. **効き方を見比べる**。キャラは顔・髪・服、衣装は襟・飾り・裾など、絵柄は線・塗り・色が参照と合うかを見る。参照元の角度・表情・背景まで写っていないか、別の種類の特徴が混ざっていないかも見る。強すぎるときは強度を下げて試す（許可の範囲内）。参照なしと差がなければ、使わない方法へ戻すことを提案する。
6. **本番のコマに付ける**。外見文・衣装の特徴・採用した画風文は省かず、参照と食い違わせない。キットの送信形式には参照と人物を対応させる項目がないため、2人以上が映るコマは特徴が混ざり得る。先に1コマで試し、混ざる場合は参照を減らす。人物が小さいコマ・後ろ姿・手元だけのコマはキャラの参照なしを、衣装の特徴が見えないコマは衣装の参照なしを候補にする。

```powershell
# 要求の組み立て（通信なし）。<…> は通常のコマと同じ指定。--reference は必要な種類だけ繰り返す
python -X utf8 scripts/novelai_compose.py --id p01-01 <構図・人物・画風の指定> --reference character input/novelai/references/mio-v1.png 1 --reference outfit input/novelai/references/mio-uniform-v1.png 1 --reference style input/novelai/references/style-v1.png 1
# 追加料金を含む送信なしの確認
python -X utf8 scripts/novelai_batch.py generate --ids p01-01
# 人間が自分で実行する。明示許可の範囲だけ（追加料金だけの許可なら、残量を確かめて --confirm-v5-allowance も付ける）
python -X utf8 scripts/novelai_batch.py generate --ids p01-01 --execute --allow-anlas --confirm-v5-allowance --cost-note '許可の内容・上限・確認した費用と日付'
```

この手順はユーザー指示（2026-11-25）に基づく制作提案。衣装の混在は少数の試作で観察した（[制作根拠E6](image-generation/production-evidence.md#e6)）。キャラ・絵柄の参照による一貫性の比較、2人以上のコマでの効果、最適な強度は未検証。[V5の精密参照の指定方法と費用](novelai-api.md#v5-precise-reference)・[参照画像の作り方](ai-production.md)

### 生成寸法と配置

コマ別の素材は**コマより広い範囲**を生成し、ページではコマ枠（コマ外を白で覆う最上段の枠レイヤー）とマスクで必要な部分だけを見せる。元画像は全体をPSDのレイヤーに残し、人間があとからペイントソフトで位置・大きさを調整できるようにする。

- 寸法は要求JSONの `width`・`height` に書く。ページ全体の生成希望寸法（`generationCanvas`）と違ってよい。縦横比はコマの形に近いものを選ぶと、使える範囲が広くなる（横長のコマは横長、縦長のコマは縦長）。寸法の例は `config/novelai-production-policy.json` の `panel_canvas_examples`。Opusの無消費候補の画素数・steps等の条件は従来どおり確認する。
- コマ内の見せ方はページ構成JSONの `focus`（画像内でコマの中心に置く点）・`zoom`・`rotation` で指定する。
- 「引き・上から中庭を見下ろす」のように空間を見せるコマで、大きく拡大して一部だけを見せると空間が消える。引きの構図そのものを生成し直す。
- 配置の後にも、字コンテの主対象・動作・人物・小物がコマ内に見えるかを、下の照合表で確かめる。顔がコマ端で半分切れる等の問題は配置を直す。

<a id="position-pins"></a>

### 配置ピン（Character Positions）

NovelAIで人物・物の画面内位置を誘導する機能。人物別プロンプトと座標を扱う既存手順を具体化したもので、コマ枠の配置や生成後の `focus` とは別の指定。NovelAI以外の制作には適用しない。

**公式文書で確認した仕様（2026-10-04）**：V4以降の人物別入力に対応。V5は最大22対象と自由配置、V4は最大6対象、V4／V4.5の配置は5×5グリッドに制限される。UIでは人物別入力を1つ以上用意し、位置を `AI’s Choice` から `Custom` へ変え、`Character Positions` のキャンバスで位置を決める。人物だけでなく物にも使えるが、物は慎重な説明と自然言語による補強が必要になる場合がある。人物別入力の順序と位置を矛盾させず、自然言語でも位置を補強することが推奨されている。出典：[NovelAI公式の人物別入力・位置指定](https://docs.novelai.net/en/image/multiplecharacters/)。Codexはブラウザーを操作せず、UI操作は利用者が行う。

**キットでの制作提案**：

1. 二人の左右、上下に分かれた位置、小物の置き場所など、配置を読む必要があるコマで使用を検討する。自動配置で意図を表せるコマでは使わなくてよい。
2. 人物数はBaseに、各人物の外見・動作は対応するCharacterへ書く。位置指定に合わせて人物別入力を上から下・左から右の順に並べ、`on the left`・`on the right` 等の自然言語も整合させる。漫画の右から左への読み順を、そのままCharacterの入力順にしない。
3. APIでは [配置ピンの要求](novelai-api.md#position-pins) の構造を使う。V4／V4.5には自由配置を前提とした精密座標を流用せず、使用モデルのグリッドと対応を確認する。設定した対象・位置・狙いは既存の要求JSONと [NovelAI生成の記録](../production/NOVELAI-BATCH.md) に残す。
4. ピンは生成素材全体の位置指定。ページ内の座標を直接渡さず、切り抜き・拡大・回転後も顔・手・接点が残る位置を考える。ピンだけで姿勢、視線、手と小物の接触、前後の奥行きは保証されないので、必要な関係は文章でも指定する。
5. 採用前に画像を実際に開き、人物の取り違え、左右・上下、物との関係、切り抜き後の見え方を照合する。位置を変えた場合はCharacterの順序と位置の文章も再確認する。

**未検証**：今回の調査では生成を行っていない。ピンの位置精度、物の配置、同じSeedでの有無比較、モデル別のAPI受理、契約・追加費用への影響は未確認。ピンを付けたというだけで配置一致・品質向上・0 Anlasを扱わず、既存の費用確認と画像照合に従う。

<a id="prompt-writing"></a>

### 要求プロンプトの組み立て

字コンテのコマを、画像に**見える形**の語へ置き換えてから書く。2026-09-29の比較で、プロンプトが原因の不一致（人のいない靴だけ、紙が折られたまま、座るはずが立っている）が出た書き方を避けるための制作提案であり、効果は検証中。

1. **順番**：人数と主対象（`1boy, solo` / `no humans`）→ 見える姿勢・動作・表情 → 画角・被写体の大きさ・画面内の位置 → 場所の目印 → 時間・光 → 画風。画風の定型文は最後に置き、コマ固有の内容を先に書く。
2. **否定語を肯定側に書かない**：`not smiling`、`no people`、`without glasses`、`neither …` は、その語（smiling、people、glasses）に反応して逆に出ることがある。避けたい要素は `negative_prompt` に書く。人物なしは `no humans` のタグを使う。
3. **意図ではなく見える形を書く**：`about to sigh`、`as if starting to reply`、`awkward` ではなく、`eyes half closed, shoulders dropped, mouth slightly open, looking aside` のように顔・手・体の形で書く。
4. **途中ではなく状態を書く**：`unfolding a paper airplane` は途中の形（折られたまま）で出やすい。見せたいのが結果なら `an unfolded sheet of paper with fold creases, held open in both hands` のように、その瞬間に見える状態を書く。
5. **部分のアップは誰の体かを書く**：`dark school shoes` だけでは靴が置いてある絵になる。`1boy, lower body, standing, legs in navy trousers and white lab coat hem, school shoes, a paper airplane on the ground at his feet` のように、人物・体の範囲・姿勢を書く。手のアップも `1girl, hands only, …` のように持ち主を書く。
6. **2人のコマ**：１つの文に２人分の外見を続けて詰めると、姿勢の指定が埋もれ、外見も混ざりやすい。まず１人ずつのコマに分けられないかを検討する（相手は画面外・肩越しなど）。２人を同時に描く場合は、姿勢と位置関係（`sitting side by side on the floor, knees up, girl on the right`）を外見より前に書き、外見は識別に必要な最小限にする。人物ごとに分けて書く機能（`v4_prompt` の `char_captions`）を使う場合は、使う前に公式スキーマで書式を確認する。
7. **画角は字コンテから選ぶ**：`from above`・`from below`・`from behind` は候補であり、全コマの先頭に付ける決まりではない。何を見せるかに合わせて選び、画面内の目印（`rooftop edge at the top of the frame`、`courtyard far below`）や被写体の大きさ（`small in frame`、`upper body`）も書く。同じ画角が続く場合は意図を確認する。

8. **識別の特徴を要求ごとに書く**：人物が出る要求には、その人物を見分ける特徴（髪の色と長さ、眼鏡の形、服の重ね順・内側の服、小物）を毎回同じ語で書く。前のコマに書いたから省く、ということをしない。2026-09-29の検証では、要求ごとに書き方が揺れたコマで髪色・眼鏡の形・内側の服がばらついた。特徴は人物試作で採用した見本に合わせて `input/novelai/characters.json` に登録し、要求ごとの登場人物と、そのコマで見える特徴を `cast` に書く。`generate` の識別特徴の自動点検（警告）は**既定では行わない**。`.env.novelai` または環境変数に `NOVELAI_CHECK_IDENTITY=1` を指定した場合だけ行う（作品「NAIプロンプト検証」でのユーザー指示、2026-10-05。点検を使わない場合も、特徴を毎回同じ語で書く）。

```json
{
  "characters": {
    "mio": {"name_ja": "日向ミオ", "features": {
      "hair": "light brown short bob hair", "hairpin": "yellow hairpin on left bangs",
      "outer": "open yellow hoodie worn over navy blazer"}},
    "ren": {"name_ja": "月島レン", "features": {
      "hair": "short black hair", "glasses": "thin black rectangular glasses",
      "outer": "white lab coat over navy blazer"}}
  },
  "cast": {
    "p01-01": {"mio": "all"},
    "p01-03": {"mio": ["outer"]},
    "p04-05": {"mio": "all", "ren": "all"}
  }
}
```

`"all"` は全特徴、配列はそのコマで見える特徴だけ（手元のアップなら服の袖だけ等）。特徴の文字列は要求のプロンプトにそのまま含める（大文字・小文字は区別しない）。キャラ別プロンプトを `.env.novelai` の変数にしている場合は、展開後の文で点検する。

9. **数値の年齢や man・woman を入れない**：`25 years old`、`40歳` のような数値の年齢は見た目に効きにくい。`man`・`woman` を書くと、`1girl`・`1boy` で指定した人物とは別の２人目が現れることがある（2026-09-29のユーザー指示）。人物は `1girl`・`1boy`・`solo` と外見の語で書く。`teenage`、`high school student`、`adult` のような年代・立場の語は使ってよい。大人びて・幼く見せる調整は、体格・顔立ち・服装の語も合わせて行う。

10. **人物・物の関係を名称と別に確かめる**：人物と物を並べただけでは、持つ・触れる・入れる等の関係が消えることがある。そのコマを別の行為と区別する条件を、画像で判定できる1～3項目にしてから、該当する項目だけを書く。英語例を全コマへ足す決まりではない。

| 観点 | 書く内容の例 |
| --- | --- |
| 接点・所持 | 手で持つ（`water bottle in her hand`）、顔に当てる、手の形（`cupped hands`、`palms pressed together`） |
| 操作 | 結ぶ・直す・留める手、左右の手が別々の端を担当する |
| 内外・上下・距離 | 袋の中へ入れる、地面のすぐ近く（`close to the ground`）、台の上 |
| 視線の相手 | 互いを見る（`smiling at each other`）、紙面へ目を下げる |
| 画角と方向 | 背面から見る登校、移動先との位置 |

短くするときは、本文・人物別本文・座標・否定文をまとめて読み、同じ意味が他に残っているかを確かめる。別々に削って問題がなかった２か所を、同時に削っても安全とは推測しない。根拠はV5 Fullの通常t2iでの観察（[制作根拠E4](image-generation/production-evidence.md#e4)、[NovelAI V5のN1](image-generation/novelai-v5.md#n1)）で、他の版・画像入力での効果は未確認。

<a id="scene-state"></a>

### 場面の関係と継続状態を各要求へ展開する

2026-10-03採用の制作手順。人物・物の名称だけを並べず、字コンテを次の順で各コマの見える状態へ展開してから要求を書く。コマ別生成と後からの文字組版を維持する。

1. **その瞬間の関係を確定する**：主対象と、誰が何に対して何をしているかを決める。必要な接点・所持・操作、行為者と相手、姿勢、身体の向き、視線の先、読者から見た左右・上下を日本語で具体化する。そのコマを別の行為と区別する条件を1～3項目に絞り、見えない部分まで全項目を足さない。感情名や物の一覧だけで終わらせない。
2. **直前から続く状態を引き継ぐ**：同一場面の字コンテと直前のコマから、現在の服と色、持ち物、持つ手、姿勢・向き、人物の左右・距離、出入口・道具の位置を確認する。変化が指定された項目だけ更新し、このコマに見える継続状態は要求へ再記述する。前コマの要求を送っただけでは今回の生成へ状態は伝わらない。前後の資料にない出来事や人物を補わない。不足する配置は既存設定と矛盾しない案として決めて記録し、確定事実と区別する。物語の意味を変える不足は推測で埋めない。
3. **場面共通と人物別に割り当てる**：人数・場所・光・共有物・全体の位置関係は場面共通の本文（Base）、各人の固定外見・姿勢・担当する動作・手・向き・視線は人物別本文（Character）へ割り当てる。複数人物では、対応モデルと公式スキーマで確認した人物別入力を使う。相手への行為は行為者と受け手の両方が分かるように書く。対応する行為タグがある場合の `source#`・`target#`・`mutual#` は補助であり、任意の動作文へ機械的に付けない。本文は短い自然文とタグを組み合わせてよく、タグ化で接点や主語を落とさない。
4. **実要求へ展開する**：場面共通の本文は `input` と `v4_prompt.caption.base_caption` を一致させ、人物別本文は対応する `char_captions` へ入れる。座標を使う場合は各人物の左右・前後の記述と整合させる。正確なJSON書式・利用できるフィールドは [API手順](novelai-api.md) に従って確認する。人物別入力が使えないモデルでは主語を明記して本文へ統合し、その制約を記録する。人物なしのコマへ人物別本文を追加しない。

例：ノートを見せるコマなら、先に「左の女子が机に座り、開いたノートを両手で右の男子へ差し出す。男子は立ってノートへ目を下げる。ノートは二人の間」と確定する。本文への分配例（API要求JSONそのものではない）：

| 入力先 | 内容の例 |
| --- | --- |
| 場面共通 | `1girl, 1boy, classroom, a desk between the two students, an open notebook between them` ＋採用した画角・光・画風 |
| 女子 | 採用した固定外見 ＋ `sitting on the left, holding an open notebook in both hands and extending it toward the boy on the right` |
| 男子 | 採用した固定外見 ＋ `standing on the right, looking down at the notebook held by the girl` |

次のコマで男子が受け取ったなら所持者と手の状態を更新する。受け取っていないなら女子が持つ状態を維持する。アップで片方が画面外になる場合は、見える人物だけを送信し、見えない顔や全身を追加しない。

**セリフ・文字・吹き出しはNovelAIへ渡さない。** 話者や感情は身体・視線・表情の指示に変換してよいが、セリフ本文、`Text:`、`speech bubble`・`japanese text`・描き文字等の肯定指定はBase・Characterへ入れない。枠も生成させない。除外文には例の `text, speech bubble, panel border` 等を使い、`v4_negative_prompt` を明示する場合は除外文と整合させる。セリフ・画中の文字・効果音は組版指定に残す。文字用に空ける位置は構図として指定できるが、空の吹き出しを描かせない。

<a id="prompt-content-check"></a>

### 送信前の内容照合

`manga-ai-production` でプロンプトを作成・点検するときは、変数展開後の本文・人物別本文・座標・否定文を一緒に読み、次を字コンテと照合する。作成直後と、変更した要求を送る前に確認する。記録は [NovelAI生成の記録](../production/NOVELAI-BATCH.md) の既存の要求ごとの記録へまとめ、全プロンプトの別コピーは作らない。

| 確認 | 判定する内容 |
| --- | --- |
| 関係 | 主対象、行為者・相手、必要な接点・所持・操作が、送信する文から判別できるか。名称だけに縮まっていないか |
| 継続状態 | 直前から変わらない服・持ち物・手・向き・位置が今回の要求にも残り、変化した項目だけ更新されているか。差し替え時は次コマとの接続も確認したか |
| 割り当てと矛盾 | 固定外見と動作の人物が対応するか。本文・人物別本文・座標・否定文で左右、姿勢、物の形式等が衝突しないか |
| 文字の分離 | セリフ本文・`Text:`・文字や吹き出しの肯定指定がなく、文字・吹き出し・枠の除外指定と後からの組版指定があるか |

不一致は要求を直す。資料不足は未確認として対象と理由を残し、必須の動作や前後の接続が決まるまで該当要求を送らない。ユーザーに追加設定の一括回答を求める手順にはしない。チェック記録は「要求ID／必須の関係／継続・変更状態／照合結果・修正理由」の形で残せる。自動点検で警告がなくても、この内容照合の代わりにはならない。

`novelai_batch.py generate` は送信前に上の2・3・5・6・9と画角の連続を点検し、警告を表示する（8の識別特徴は `NOVELAI_CHECK_IDENTITY=1` の場合だけ点検する）。警告が残る要求は、プロンプトを直すか、残す理由を [NovelAI生成の記録](../production/NOVELAI-BATCH.md) に書いてから `--accept-warnings` を付けて送信する。点検は語の検出であり、関係・継続状態・文字分離を意味として判定するものではない。`--accept-warnings` で内容照合を省略しない。

出典と適用範囲：既存の [制作根拠E4](image-generation/production-evidence.md#e4) の関係記述、[空間の連続性V13](manga/02-visual-direction.md#v13) を、生成要求への展開手順として具体化した。人物別入力・位置の自然言語による補強・行為タグは [NovelAI公式文書](https://docs.novelai.net/en/image/multiplecharacters/)、自然言語と日本語の対応は [V5公式発表](https://journal.novelai.net/novelai-diffusion-v5-release-jp-343211a45664/)（確認日：2026-10-03）。

<a id="batch"></a>

### 要求JSON・１件ずつの生成・採用・組み直し（人間が再実施できる形）

NovelAIの生成は結果のばらつきが大きい。人間がコマごとに何度か生成し直し、採用する画像を選んでから続きを進められるように、要求と構成をすべてファイルに残し、同梱の `scripts/novelai_batch.py` で送信なしの確認・生成・採用・組み直しを行う。生成の送信は人間が１件ずつ行い、Codexは実行しない。独自の生成・組版スクリプトで置き換えない。

| 置き場所 | 内容 |
| --- | --- |
| `input/novelai/requests/p01-03.json` | １コマ１要求のJSON（`novelai_api.py` と同じ形式）。ファイル名は `p{ページ2桁}-{コマ2桁}`、差し替え案は `p01-03b.json` のように末尾を足す。人物試作は `chara-mio.json` 等 |
| `output/novelai/candidates/p01-03/r001.png` | 生成候補。実行ごとに番号が増え、上書きしない。隣に実行記録 `.novelai.json` |
| `input/novelai/adopted.json` | 採用した候補（`adopt` で記録） |
| `input/typeset/page-01.json` | 組版指定（フキダシ・文字・画中の文字・文字を置かない範囲）。形式は [組版スクリプト](japanese-manga-readability.md#typeset-script) |
| `input/pages/page-01.json` | ページ構成：`layout.json`（強化版コマ割りの `export_kit_layout.py`、またはテンプレート・段指定の `prepare_page_layout.py` の出力）、組版指定、コマごとの採用画像（`request` またはファイル直接の `source`）と `focus`・`zoom`・`rotation`、効果音等の `overlays` |
| `output/build/page-01/v001/` | 組み直しの結果。版ごとに新しいフォルダ。`page-01.png`、指定時は `page-01.psd`、`build.json`、組版の点検結果 |

ページ構成の例：

```json
{
  "schema_version": 1,
  "layout": "output/layout/page-001-v1/layout.json",
  "typeset": "input/typeset/page-01.json",
  "panels": [
    {"panel": 1, "request": "p01-01", "focus": [0.5, 0.4]},
    {"panel": 2, "request": "p01-02", "focus": [0.5, 0.5], "zoom": 1.1},
    {"panel": 3, "source": "output/fixed/p01-03-fix.png", "original_source": "output/novelai/candidates/p01-03/r002.png"}
  ],
  "overlays": [{"name": "効果音 パタ", "source": "templates/onomatopoeia/images/burst-pata.webp", "center": [700, 1300], "scale": 0.6, "rotation": -10}]
}
```

コマンド（作品ルートで実行）：

```powershell
# 送信せずに、送るプロンプト・寸法・seedを確認（全ページは --all、特定コマは --ids p01-02,p01-04）
python -X utf8 scripts/novelai_batch.py generate --page 1
# 人間が自分で実行する：要求１件を生成（１回の実行につき１件だけ。次のコマは --ids を変えてもう一度実行する）
python -X utf8 scripts/novelai_batch.py generate --ids p01-01 --execute --accept-warnings --confirm-zero-anlas --confirm-v5-allowance --cost-note '確認した方法・日時'
# 候補を見比べて採用
python -X utf8 scripts/novelai_batch.py list --page 1
python -X utf8 scripts/novelai_batch.py adopt p01-02 --candidate 3
# 各コマの最大番号のPNGを使う場合はまとめて採用（確認のみは --dry-run）
python -X utf8 scripts/novelai_batch.py adopt-latest --page 1
# 同じページ・コマ・配置で組み直す（PSDも作るときは --write-psd）
python -X utf8 scripts/novelai_batch.py build --page 1
python -X utf8 scripts/novelai_batch.py build --all --write-psd
```

- `generate` は初回は要求のseed、２回目以降は乱数のseedを使う（`--seed request` で固定）。送信なしの確認は、変数展開後の本文・人物別本文・除外文と、１件ずつ生成するためのコマンドを表示する。`--execute` は１回の実行につき要求１件だけを送信する（`--page`・`--all`・複数の `--ids` を付けた `--execute` は、１件も送らずに止まる）。ループや別のスクリプトから繰り返し呼ばない。失敗しても自動再送しない。結果不明の実行記録があるコマは、確認して記録を移すまで再生成しない。移すときは、NovelAI側の画像の履歴と消費を確認してから `move-unknown --ids <要求ID> --confirm-checked --note '確認した内容'` を使う（`failed/<日時>-rNNN/` へ移し、削除しない。`--confirm-checked` なしは対象の表示だけ）。費用確認のフラグは `novelai_api.py` と同じ意味で、確認していないフラグを付けない。
- 生成・再生成の実行例は `--accept-warnings` 付き。警告をチェックし、残っていれば送信を止めたい場合は外す。付けた場合も警告は表示され、費用確認やエラーの検証は省略されない。
- `adopt-latest` は対象の各フォルダの最大番号のPNGを採用する（全ページは `--all`、特定コマは `--ids`）。対象に候補PNGがなければ採用記録を変更せず止まる。新しい生成が失敗したコマは以前の最大番号が選ばれるため、生成結果と画像を確認する。詳細は [編集・再生成のREADME](../novelai-prompts/README.md#各フォルダの最新番号をまとめて採用する)。
- `build` は採用画像が未選択なら止まる。画像がコマの一部を覆えない配置は警告を出す。人間がコマンドで作ったPSDは、あとからペイントソフトで調整する前提とする。Codexが引き渡すPSDは、従来どおりPNGの修正確認とPSD作成の指示がそろってから作る。
- 要求の書き方を比べるときは、変更前の採用要求を差し替え案（`p01-03b.json` 等）と別に残す。両方の `parameters.seed` を同じ値にして `--seed request` で生成する。本文の変更を評価するときは、参照画像と強度、配置ピン、除外文、その他の生成設定を固定し、送信記録で変更箇所を照合する。再現性を確かめる必要があるときは、Seedを変えて複数の組を作る。変更内容、未変更の要求（対照）が成功したか、失敗したSeedを含む全試行を記録する。対照が成功していない組から、その語が必要・不要とは結論しない。[制作根拠E4](image-generation/production-evidence.md#e4)・[制作根拠E6](image-generation/production-evidence.md#e6)
- Codexは最初の作画でもこの手順で要求の作成と送信なしの確認までを行い、生成は利用者に依頼する（WebUIの案内、または要求ごとのコマンドの提示）。要求ごとのコマンドを [NovelAI生成の記録](../production/NOVELAI-BATCH.md) に残す。ユーザーに見せるPNGは `build` の出力を使う。

<a id="compose"></a>

### 引数から要求JSONを組み立てる（`scripts/novelai_compose.py`）

**NovelAI APIで生成する要求の標準の組み立て手段。** モデルはV5（既定 `nai-diffusion-5-curated`。Fullは書き込みが多くなり漫画に向かないため既定にしない）で、V4.5はユーザーから指定があった場合だけ使う。絵柄・背景・人物別の文・配置ピン・生成設定を引数で受け取り、要求JSONを `input/novelai/requests/<ID>.json` へ保存する。V5の精密参照は `--reference` で追加できる。通信はせず、保存後に `novelai_batch.py generate` と同じ送信なし確認を表示する。送信・費用確認・実行記録は従来どおり `novelai_batch.py` が行い、`--execute` と費用確認フラグを渡したときだけ同じ処理へ引き継ぐ（`--execute` は人間が自分で実行する場合だけ使う）。保存した要求JSONは手で編集してよく、引数を使わずJSONを直接書いても同じ `generate` で送れる。i2i等で改造が必要な場合はこのスクリプトを元にし、追加機能の費用・書式は [API手順](novelai-api.md#compose-standard) で先に確認する。スクリプトは作品「NAIプロンプト検証」（ユーザー指示、2026-10-05）で作成・検証されたもの。

```powershell
python -X utf8 scripts/novelai_compose.py --id p01-03 --seed 123 `
  --scene "standing side by side, upper body, eye level" --background "city street, daylight" --style "<絵柄>" `
  --char1-appearance "<見た目>" --char1-action "<ポーズ・行動>" --char1-pos 0.3,0.5 `
  --char2-appearance "<見た目>" --char2-action "<ポーズ・行動>" --char2-pos 0.7,0.5
```

- **順序**：ベースは「人数タグ（人物から自動、人物なしは `no humans`）→ `--scene` → `--background` → `--style` → 品質タグ」。人物別は「`girl`/`boy`/`other`（数字なし）→ 見た目 → ポーズ・行動」。除外は「プリセット → `--negative`」。入力の文は書き換えず（空白・読点を含め）そのまま連結する。出典：[タグの順序](https://docs.novelai.net/en/image/tags/)・[複数人物](https://docs.novelai.net/en/image/multiplecharacters/)・[品質タグ](https://docs.novelai.net/en/image/qualitytags/)・[除外プリセット](https://docs.novelai.net/en/image/undesiredcontent/)（確認日2026-10-05）。
- **モデル**：`--model` で `nai-diffusion-5-curated`（既定）・`nai-diffusion-5-full`（指定時のみ）・`nai-diffusion-4-5-curated`（指定時のみ）。品質タグ・除外プリセット・Guidance（V5は7.0、V4.5は5.0）・送るパラメーターはモデルごとの画面の既定に合わせる。V4.5の人物は最大6人で、配置ピンは5×5マスの中心へ寄せる。V5の人物は最大22人。設定の根拠は実行時に表示する。**V5 Curated・V5 Full・V4.5 Curatedは、画面PNGと同Seed・同入力で画素まで一致を確認済み**（各1回。条件と限界は [画面と一致させる観察](novelai-api.md#compose-standard)）。V5 Fullの画面は除外の先頭に `nsfw, ` を付けるが、ユーザー指示によりスクリプトは足さない（画面と完全に同じにする場合は `--uc-preset-text` に `nsfw, …` を含む全文を渡す）。V4.5のlight・humanなど画面PNGで確認していないプリセットは `--uc-preset-text` で全文を指定する。
- **品質タグ**：画面の品質タグを末尾に自動で付ける。入力（ベース・人物別）に同じタグがあれば付けず１個だけにする（重みつきの `-0.8::feet::` は重みごと同じ場合だけ重複扱い）。`--allow-duplicate-quality` で画面と同じ重複を再現できる。品質タグの `no text` は、`generate` の「肯定側の否定語」警告の対象にしない。
- **.env.novelaiで上書きできる設定**：読むのは次の4つだけで、APIキーの行は読まない。優先順は 引数 ＞ 環境変数・`.env.novelai` ＞ 既定。`NOVELAI_QUALITY_TAGS`（品質タグの全文。空で付けない。引数 `--quality-tags`）、`NOVELAI_UC_PRESET`（`heavy`・`none`、V5 Curatedは `light`・`human` も。引数 `--uc-preset`）、`NOVELAI_UC_PRESET_TEXT`（除外プリセットの全文。引数 `--uc-preset-text`）、`NOVELAI_CHECK_IDENTITY`（`1` で識別特徴の点検を行う）。
- **人物**：`--charN-type`・`--charN-appearance`・`--charN-action`・`--charN-pos`・`--charN-negative`（Nは1から連続）。配列で渡すなら `--chars-json`。配置ピンは全員に指定した場合だけ使い、`use_coords` を真にする（`--coords on|off|auto`）。指定がなければ `use_coords: false`（AI’s Choice）。**`use_coords: false` でも `centers` の値は絵に影響した例がある**。画面と同じ絵を再現するときは `--coords off` と `--charN-pos` で画面の座標を渡す。画面PNGの `tag_hint_qt`・`tag_hint_uc_preset` は絵に影響しなかったため送らない。
- **絵柄・背景・人物の文**：`.env.novelai` の `NOVELAI_STYLE_`・`NOVELAI_BACKGROUND_`・`NOVELAI_CHAR_` の値をそのまま引数へ渡す。このスクリプトはプロンプト変数の値を読まず、`${変数名}` も展開せずエラーにする（上記の補助設定だけを読む）（変数を展開した要求は、次節の `novelai_batch.py` の仕組みで使う）。
- **生成設定の既定**：steps はV5が23、V4.5が28（`novelai_api.py` と同じ。画面と同じ絵を再現するときは画面の値を渡す）。k_euler_ancestral・karras・`prefer_brownian: true`・`deliberate_euler_ancestral_bug: false`。この2項目を省略するとAPIの既定が画面と違う値になる。寸法は `--width`・`--height`、なければ `config/page-layout.json` の `generationCanvas`、未設定なら画面の既定832×1216。Opusの無消費候補（1,048,576画素以下・28steps以下）を超えると注意を表示する。
- **実際に送ったJSON**：送信のたびに、候補PNGの隣へ `r001.request-body.json`（送信バイトそのもの）と `r001.request.json`（同じ内容の整形版）を保存する。`.request.json` は要求JSONと同じ形式なので、`input/novelai/requests/` へコピーして手で調整し、再生成の元にできる。
- 識別特徴の点検（`characters.json` の cast）を使う場合だけ、`--cast-from 既存の要求ID` で登場人物の登録を写す。

<a id="character-variables"></a>

### キャラクター・絵柄・背景を .env.novelai から読み込む（依頼があった場合）

人間が見た目を一括で変えて再生成できるように、キャラクター・絵柄・背景のプロンプトを作品ルートの `.env.novelai` の変数にし、要求JSONからは `${NOVELAI_CHAR_MIO}`・`${NOVELAI_STYLE_MAIN}`・`${NOVELAI_BACKGROUND_CLASSROOM}` のように参照できる。**人間から依頼があった場合だけ**行う。

1. 変数名の案（用途に応じて `NOVELAI_CHAR_`・`NOVELAI_STYLE_`・`NOVELAI_BACKGROUND_` ＋半角英大文字・数字・`_`）と、各変数に入れるプロンプトを示し、ユーザーに確認する。
   - **キャラの特徴と衣装は、衣装が１つでも別の変数に分ける。** 特徴（髪型・髪色・目・体格・衣装以外の装飾）は `NOVELAI_CHAR_MIO`、衣装（服・靴・衣装に付く小物）は `NOVELAI_CHAR_MIO_OUTFIT` に入れる。衣装が複数なら `NOVELAI_CHAR_MIO_OUTFIT_UNIFORM`・`NOVELAI_CHAR_MIO_OUTFIT_GYM` のように衣装ごとに分ける。人物別の文では `${NOVELAI_CHAR_MIO}, ${NOVELAI_CHAR_MIO_OUTFIT}, smiling` のように並べる。
   - 分ける理由：V5の精密参照でキャラ・衣装の画像を差し替えても、プロンプトに元の外見・衣装の説明が残ると画像がプロンプトの方に引っ張られた（2026-11-26の利用者の観察。条件・強度ごとの比較は未検証）。分けておけば、差し替えた画像に合わせて衣装や特徴の文だけを直せる。
2. `python -X utf8 scripts/novelai_batch.py env-set NOVELAI_CHAR_MIO --value-file input/novelai/char-mio.txt` で `.env.novelai` へ書く（衣装は `NOVELAI_CHAR_MIO_OUTFIT` を同じように書く）。`.env.novelai` の他の行は変更しない。APIキーは共通設定の `.env` 等にあり、表示・変更しない。
3. `templatize NOVELAI_CHAR_MIO --dry-run` で置き換える箇所を確認し、`templatize NOVELAI_CHAR_MIO` で要求JSON内の同じ文を変数に置き換える。特徴と衣装が１つの文に続けて書かれている場合は、それぞれの値がその文の一部と一致するように分け、両方の変数で templatize する。置き換え後の文を `--dry-run` の件数と要求JSONで確かめる。
4. `vars` で変数名を確認し、変数名と使う要求を [NovelAI生成の記録](../production/NOVELAI-BATCH.md) に残す。

以後、人間は `.env.novelai` の値を書き換えてから `generate` を再実施できる。生成時には変数を展開した要求が実行記録に残る。`NOVELAI_CHAR_*`・`NOVELAI_STYLE_*`・`NOVELAI_BACKGROUND_*` 以外の変数・APIキーは要求へ展開しない。同じ変数が環境変数と `.env.novelai` の両方にあると止まる。以前の版で `.env`・`.secrets/` に置いた変数・補助設定が残っていると止まり、`python -X utf8 scripts/novelai_batch.py env-migrate` で `.env.novelai` へ移すよう案内する（APIキー等の他の行は残す。`--dry-run` で確認のみ）。移行先への保存が成功してから元の行を除く。途中で保存に失敗した場合は両方に同じ変数が残ることがあるため、移行先の値を確認してから重複を整理する。

絵柄・背景はBase（`input` と `v4_prompt.caption.base_caption`）、人物の特徴は対応するCharacterへ割り当てる。人物別入力を使わない要求では本文へ統合する。変数を参照した要求だけが変更の対象なので、全コマで同じ背景にせず場面ごとに背景変数を分ける。`templatize` は要求JSON内の一致する文字列をすべて置き換えるため、`--dry-run` と差分の読み取りで対象を確認する。

日本語の値はUTF-8の１行で保存・展開できる。翻訳機能はなく、モデルによる解釈は画像で確認する。特徴チェックは既定では行わず、`NOVELAI_CHECK_IDENTITY=1` を指定した場合だけ `characters.json` に登録した語と展開後の要求を照合する（画像認識・意味理解ではない）。キャラ外見を変更したら同ファイルの特徴と見える特徴の指定（`cast`）も合わせ、人物別入力への割り当ては別途内容照合する。絵柄・背景に同じ特徴チェックを強制しない。

実際の編集例、テキストからの反映、送信なし確認、再生成・採用・PNG／PSDの組み直しは [利用者向けREADME](../novelai-prompts/README.md) にまとめる。この機能はNovelAIの制作手順専用で、他の生成手段へ適用しない。

### 作画後の照合（組版の前に必ず行う）

全コマの採用画像が揃ったら、組版へ進む前に作品の [ネーム点検表](../reviews/NAME-REVIEW.md) の「作画後の照合表」を、コマごとに**画像を実際に開いて**記入する。「計画」は字コンテの主対象・動作・画角・人物、「画像で見えたもの」は画像に実際に描かれた内容を書く。計画を写しただけの記入や、未確認のままの「一致」は不可。不一致は再生成・配置の変更・計画の見直しのどれかで解消し、採否と理由を残す。記入が終わるまで組版へ進まない。

2026-09-29の比較では、照合を行わなかった側で、着地したはずの紙ひこうきがない、紙を開くはずが折られたまま、座るはずが立っている、等の不一致が６件残った。

### 組版

フキダシ・縦書きセリフ・画中の文字・コマ枠は、同梱の `scripts/typeset_manga.py` で組版する（使い方は [読みやすさ](japanese-manga-readability.md#typeset-script)）。独自に組版コードを書く場合も、次を満たす。

- 会話のフキダシにはしっぽを付け、話者の口元へ向ける。しっぽを付けない場合（画面外の声等）は理由を記録する。
- 顔・手・重要な小物の範囲に文字を置かない。範囲は画像を見て指定する。
- 調査票・手紙・画面など、画中の物に書かれた文字は、物そのものを描いた差し込み（アップのコマや、コマ内に置いた用紙の絵）として見せる。ゲームの会話枠のような四角を画面の上に重ねない。
- 依頼にない作品名・ページ番号・ロゴ・署名をページへ入れない。

通常は `from above`、`from below`、`from behind` から場面に適した一つを選ぶ。`dutch angle`、`cinematic angle` は補助として適度に使う。全タグを毎回同時に入れない。水平・横からの視点は、新人物と背景の紹介、静止による緊張など意図を記録した場合だけ使う。俯瞰・背面でも重要な表情や接点が消えていないか確認する。

この画角の優先は `config/novelai-production-policy.json` の採用設定に従うNovelAI制作の運用で、外部i2i全般の規則ではない。画角の意図は [画角・視点](manga/02-visual-direction.md) で判断し、生成・切り抜き後も接点・表情・動作のつながりを照合する。種類を増やすこと自体を目標にしない。

オノマトペは `templates/onomatopoeia/catalog.json` を意味・読み・用途・強さ・書体・反復数で検索する。素材の文字をそのまま完成形とせず、`placement_hint_ja` と [反復して使う語の配置](../../templates/onomatopoeia/README.md#反復して使う語の配置) を確認する。震えの「プル」は同じ素材を2個並べて「プルプル」にする。継続するざわめきは「ザワザワ」、賑わいは「ワイワイ」のように反復形を選ぶ。読む方向に沿って近接させ、PNGでひと続きの語として読めるか確認する。一瞬の「ドキ」等の単独で自然な用法や、既に連結済みの素材まで一律に2個にしない。この配置方針は2026-09-21のユーザー指示による。

適切な素材がなければ別の透過素材を生成し、実alpha・文字・反復数を確認する。反復の1文字連結は4〜7文字を別IDで扱う。セリフは原則縦書き・各列上詰めで組版し、枠・効果音・吹き出し・文字を分離する。オノマトペは音の出る時点のコマへ置く（着地音を滑空中のコマに付けない）。

見た目が採用可能で一部分だけ違うときにimagegenで局所修正する。原画と編集版を両方保持する。構図・人物数・動作全体の不一致は組版や生成条件を見直す。過去セッションの「再生成5枚まで」を新作品の恒久上限にはしない。各依頼の上限に従う。

<a id="page-viewer"></a>

### PNGプレビューをページ送りで確認するHTML（AIエージェントが作る）

NovelAIで組版し、`novelai_batch.py build` でページPNGのプレビューを作ったら、各ページを前後に送りながら確認できるHTMLをAIエージェントが作り、ユーザーへ提示する。ユーザーの確認を楽にするための補助で、制作キットの運用提案（2026-10-06のユーザー指示）。imagegenなど他の制作方式には適用しない。HTMLは `output/` に置く確認用の生成物で、掲載・配布には使わず、画像の目視点検・照合表の代わりにもしない。

1. **対象ページの収集**：`output/build/page-NN/` を番号順に調べ、各ページの**最新の版**（`vNNN` の数字が最大のフォルダ）から `page-NN.png` と `page-NN-display.png`（掲載幅に縮小した確認用画像）が両方あるものを集める。未build（フォルダなし）や番号の抜けは、HTMLに含めず、どのページが無いかをユーザーへ伝える。
2. **HTMLの作成**：下のひな形の `__PAGES__` を、次の形のJSON配列に置き換えて `output/build/preview.html` へUTF-8で保存する。パスはHTMLからの相対パス（`output/build/` が基準）。

   ```json
   [{"page": 1, "version": "v002", "display": "page-01/v002/page-01-display.png", "png": "page-01/v002/page-01.png"}]
   ```

3. **読む方向**：ひな形の `RTL` は、作品の `OPTION.md` の掲載形式に合わせる。右から左へ読む（既定）なら `true`、左から右・横読みなら `false`。`true` では「次のページ」のボタンが左側に並び、矢印キーは ← が次、→ が前になる。
4. **守ること**：外部ライブラリ・外部通信を使わない。画像はコピー・埋め込みせず、既存のPNGを参照する。ページ番号などの表示は確認画面の部品だけで、ページ画像へは入れない（依頼にないページ番号をページへ入れない規則はそのまま）。
5. **作成後の確認**：HTMLに書いた `display`・`png` のパスがすべて実在することを確認する。**ブラウザーは起動しない**。作品内の相対パスと、実在を確認した絶対パスを提示し、ユーザーが自分で開く。
6. **更新**：修正して再 `build` するたびに、1番から作り直す。古い版を指していないか（各ページが最新の `vNNN` か）を確認してから再提示する。

ひな形（そのまま保存でき、動作はキー操作・ボタン・ページ選択の確認済み）：

```html
<!doctype html>
<html lang="ja">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ページ確認</title>
<style>
:root{color-scheme:light dark}
body{margin:0;height:100vh;display:flex;flex-direction:column;font:16px/1.5 system-ui,sans-serif}
nav{display:flex;gap:.5rem;align-items:center;justify-content:center;flex-wrap:wrap;padding:.5rem;border-bottom:1px solid #8886}
button,select{font:inherit;padding:.35rem .9rem}
main{flex:1;min-height:0;display:flex;justify-content:center;align-items:center;padding:.5rem}
img{max-width:100%;max-height:100%;object-fit:contain;background:#fff}
</style>
<nav dir="rtl">
<button id="prev">前のページ</button>
<select id="jump" aria-label="ページ"></select>
<button id="next">次のページ</button>
<span id="info"></span>
<a id="full" target="_blank">原寸PNGを開く</a>
</nav>
<main><img id="page" alt=""></main>
<script>
const pages = __PAGES__;
const RTL = true; // 右から左へ読む作品は true、左から右・横読みは false
const $ = id => document.getElementById(id), img = $('page'), jump = $('jump');
let index = 0;
pages.forEach((p, k) => { const o = document.createElement('option'); o.value = k; o.textContent = p.page + 'ページ'; jump.append(o); });
function show(k) {
  index = Math.max(0, Math.min(pages.length - 1, k));
  const p = pages[index];
  img.src = p.display; img.alt = p.page + 'ページ'; $('full').href = p.png;
  $('info').textContent = (index + 1) + ' / ' + pages.length + '（' + p.version + '）';
  jump.value = index; $('prev').disabled = index === 0; $('next').disabled = index === pages.length - 1;
  history.replaceState(null, '', '#' + p.page);
}
$('prev').onclick = () => show(index - 1);
$('next').onclick = () => show(index + 1);
jump.onchange = () => show(Number(jump.value));
addEventListener('keydown', e => {
  const step = e.key === 'ArrowLeft' ? (RTL ? 1 : -1) : e.key === 'ArrowRight' ? (RTL ? -1 : 1) : 0;
  if (step) show(index + step);
});
const start = pages.findIndex(p => '#' + p.page === location.hash);
show(start < 0 ? 0 : start);
</script>
</html>
```

## Opusの費用確認

原則1枚ずつ、通常サイズ相当の画素数と28以下のstepsを候補にする。採用済み見本の1344×704＝946,176画素・24stepsは候補範囲だが、この数値だけで無料と認定しない。モデル、契約、使用枠、入力画像や参照機能を含む実際のリクエストの費用を調べ、0 Anlasかつ残枠が確認できたときだけ無料枠として送信する。不明・有料なら止めて確認し、無断で有料へ移行しない。[契約条件](https://docs.novelai.net/en/subscription/)、[使用枠](https://docs.novelai.net/en/faq/)（2026-09-20確認）。

V5は回復する使用枠の制限がある。Opusだから無制限と説明しない。画像入力、拡大、アウトペインティングも別に費用を確認する。まず無料条件内で生成し、必要なら原画を保持した上で拡大または余白の追加描画を行う。拡大は元の細部が増える保証ではなく、追加描画は新しい内容と画風の確認が必要。

ページの最終寸法は掲載・印刷目的から別途決める。1回の生成サイズへページ全体を押し込む必要はない。1600×2400は既存比較の組版寸法であり必須値やOpus上限ではない。dpi・塗り足し等は別に確定する。

## オノマトペの色替え

テンプレートには透過モノクロ原本だけを置く。モノクロ時はそのまま使用。色が必要なら `scripts/recolor_onomatopoeia.py` で黒側・白側の色を指定し、元の濃淡で混ぜる。alphaは変更しない。色版は作品の `output/` 等へ保存し、テンプレートへ戻さない。複雑な描き直しだけimagegenを使う。NovelAI以外の透過モノクロ素材にも使える。

```powershell
python scripts/recolor_onomatopoeia.py --input templates/onomatopoeia/images/block-baan.webp --output output/onomatopoeia-colored/block-baan.png --ink-color '#C02030' --white-color '#FFF2D6'
```

## 原画を保持するPSD

PNGを先に確認し、修正なしの回答とPSD作成指示がそろってからPSDを作る。従来の引き渡し規則は省略しない。

`scripts/export_composed_psd.py` は未加工原画を非表示グループに丸ごと格納し、配置用の全体画像を別レイヤーにして、コマ外だけをピクセルマスクで隠す。imagegen修正前のNovelAI原画も指定できる。原画の画素を削除しない。配置レイヤーの回転・拡大はラスタライズされるため、スマートオブジェクトや可逆変形ではない。原画・配置行列・マスクを残して再配置できる方式。

既定はPNG＋記録JSONのみ。明示的な `--write-psd` でPSDを追加する。原画SHA-256、RGBA画素、マスク、日本語レイヤー名、再合成PNGを検証する。文字PNGは編集可能なテキストとは呼ばない。CSPでの実読込確認は別途必要。
