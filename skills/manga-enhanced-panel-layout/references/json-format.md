# JSONの書き方（強化版コマ割り）

`SKILL.md` の手順4で、3案をJSONに書く前に読む。手順と設計の規則、どの深さでどの欄を書くかは `SKILL.md` にある。

ネームを作るページで絵の手掛かりが必要なときは、採用案の `panels[]` に任意の `visuals` を加える。手・目線・図形や作品専用の簡略素材の指定は[通読用ネーム](reader.md)を参照。作品独自の素材は各作品の `assets/reader/` に置く。

## 全体の例

```json
{"scene": "依頼された場面の要約", "depth": 3,
 "proposals": [
  {"title": "A 読みやすさ重視",
   "intent_ja": "この案の狙いを1〜2文で",
   "based_on": ["p0013", "p0054"],
   "side": "L",
   "panels": [
     {"index": 1, "bbox": [0.12, 0.03, 0.85, 0.28],
      "shot": "long shot", "camera_height": "high", "characters": 2, "facing": "left", "pose": "standing",
      "role": "establishing", "emphasis": false,
      "tilt": "level", "placement": "center", "cropping": "none", "depth": "deep perspective",
      "motion": "none", "effects": [], "balloon_style": ["normal"], "emotion": "calm", "intensity": 1,
      "content": "two people in a school corridor"}
   ],
   "balloons": [{"panel": 1, "bbox": [0.80, 0.05, 0.12, 0.14], "kind": "balloon", "style": "normal"}],
   "page": {"pacing": "build-up then release", "eye_path_ja": "視線の道筋を1文で"},
   "sequence": {"opening": "new scene", "ending": "hook", "turn_hook": "reaction pending",
                "flow_notes_ja": "前後のページとの受け渡しを1文で",
                "next_page_first_panel_ja": "めくった先の最初のコマに置くもの"}}
 ]}
```

例の `"side": "L"` は、左右を区別する作品の左ページの場合。左右を区別しない作品（既定）では、全ページの `side` を `"none"` にする。

## 語彙

- `shot`: extreme close-up / close-up / bust shot / medium shot / full shot / long shot（人物のいないコマは `characters` を0にして、物や風景までの距離を書く）
- `camera_height`: eye level / high / low / overhead
- `facing`: left / right / front / back / three-quarter left / three-quarter right / up / down / mixed / none
- `pose`: standing / sitting / lying / crouching（省くと standing）
- `role`: establishing / dialogue / reaction / action / object / scenery / transition / insert / climax
- `tilt`: level / slight / strong
- `placement`: center / left / right / top / bottom / fills panel / split
- `cropping`: none / tight / extreme / breaks frame
- `depth`: flat / foreground-background / deep perspective / layered
- `motion`: none / left / right / up / down / toward reader / away from reader / radial
- `effects`: focus lines / speed lines / burst background / heavy black / silhouette / tone gradient / blank background / sound effect lettering / dramatic lighting / symbolic image
- `balloon_style`: normal / shout / thought / narration box / wavering / electronic / none
- `emotion`: calm / tense / shock / anger / sadness / joy / fear / comic / resolve / neutral。`intensity`: 1〜3
- 場面の種類（`--tags` 用）: conversation / monologue / confrontation / revelation / action / establishing / quiet / comedy / emotional peak / transition / explanation
- `pacing`: slow / steady / fast / build-up then release
- `opening`: chapter start / new scene / continues scene / payoff of previous page
- `ending`: hook / continues / closure / cut to new scene / chapter end
- `turn_hook`（左ページ）: question raised / reveal withheld / action mid-motion / reaction pending / none
- `turn_payoff`（右ページ）: large reveal / answer / impact / scene change / none

## 座標と各欄の決まり

- 斜めの枠は `poly` に頂点を並べる（`bbox` はその外接の四角形にする）。隣のコマの `poly` と斜めの辺を平行にそろえ、間を0.015〜0.02あける
- 枠からのはみ出しは、コマの `overflow` に書く: `[{"what": "character", "part": "arm", "side": "left", "strength": "strong", "at": 0.6}]`。`what` は character / object / sound effect / effect lines、`side` はまたぐ辺（top / bottom / left / right）、`at` はその辺の上での位置（0〜1）、`strength` は slight / strong。フキダシのはみ出しは `overflow` に書かず、フキダシの `bbox` を枠の外まで伸ばせばよい（概略図では枠線の上に重ねて描かれる）
- 根拠の欄（深さを問わず全コマに書く）: `angle_reason`（カメラの高さの理由）、`framing_reason`（距離の理由）、`background_reason`（背景を描く・省く理由）を1〜2語ずつ、`why` に「なぜこのコマをこう撮るか」を1文で書く。使う語は `templates/panel-reference/staging.md` の「Reasons recorded for each device」に出ているもの（例: 俯瞰は show who is where / show the space / show the object / weakness、背景なしは focus on expression / mood / place already shown / isolation、パーツアップは emphasis / emotion / reaction / action detail）。特に狙いのない標準の選択は neutral、place already shown と正直に書く。理由が書けない演出は外す
- 枠線を描かないコマは `"frameless": true`。背景の描き込みは `background`（full / partial / tone or effect / none）で書く
- コマとコマの間は0.015〜0.02あける。断ち切りにする辺は0か1まで伸ばす
- 綴じ側に0.10〜0.13の余白を残す。右ページ（`side` R）は左側、左ページ（L）は右側が綴じ側。`side` が none のときは綴じ側がないので、左右とも同じ余白（0.06前後）にする
- フキダシの `kind` は balloon（フキダシ）か caption_box（四角い説明枠）。`style` は normal か shout（叫び。ギザギザで描かれる）。深さ2以上では、`speaker`（そのコマの `figures` の何番目か。画面外なら off-panel、語りなら narration）と `amount`（セリフの量。short は10字まで、medium は30字まで、long はそれ以上）も書く
- セリフや内語の文面が決まっているときは、フキダシに `text` で文面を入れる（`"text": "次はミア"`。改行したい位置は半角スペースか `\n`）。概略図には完成ページと同じ大きさの縦書きで入り、読みやすさと文字数を目で確かめられる。入りきらないフキダシは赤字と赤枠になり、`check.py` が warn を出す（フキダシを広げる、2つに分ける、文面を短くする、のどれかで直す。文面が確定済みなら文面は変えない）。文面が未定のときは `text` を省く
- 各案に `basis_ja` を書く: この案のコマ選定の根拠を、短い文で2〜4個（どのコマを大きくしたか・なぜか、どこで背景を省いたか、参照元のどの数字に合わせたか・外したか）。ファイルの先頭には、採用した案の番号 `adopted`（1始まり）と `adopt_reason_ja`（採用の理由1〜2文）を書く。これらは概略図の4つ目の枠に文字で出る。`basis_ja` と `adopt_reason_ja` はユーザーが読む文なので、参照ライブラリのページ番号（`p0006` など）は書かない。参照した例は `based_on` に番号で残す
- 人物を区別できるように、`figures` の1人ごとに `who` で名前を書く（`{"x": 0.3, "who": "レン", "pose": "standing"}`。名前のない人は「村人」「店員」など役柄でよい）。ファイルの先頭に `cast`（全ページで同じ順の名前の一覧）を書く。概略図では人物ごとに決まった色で描かれ、頭の上に名札が付く。色は6人まで。7人目以降は灰色になるが名札で区別できる。フキダシにも `who` で話者の名前を書くと、フキダシの線が話者の色になる。内語や語りの枠にも、誰のものかを `who` で書く
- 魅せゴマには `"showpiece": true` と `"showpiece_ja"` を書く（`SKILL.md` の「魅せゴマ」）。概略図では金色の内枠と「魅せゴマ」の札が付く
- 人物の位置と姿勢は、コマの `figures` に1人ずつ書く: `{"x": 0.3, "pose": "lying", "facing": "right", "scale": "main"}`。`x` はコマの中での頭の左右位置（0が左端、1が右端）。`pose` は standing / sitting / lying / crouching / walking / running / leaning。`scale` は main / secondary / background。寝ている人と立っている人のように、姿勢の違う人物が同じコマにいるときは必ず書く
- `figures` を省いたコマでは、`characters` の人数が `placement`（left / right / center。2人で split にすると両端）に従って並び、全員がコマの `pose` で描かれる
- セリフの量とコマの大きさを合わせる。long のフキダシは、面積がページの8%以上あるコマに置く。小さなコマ（8%未満）のフキダシは2個まで
