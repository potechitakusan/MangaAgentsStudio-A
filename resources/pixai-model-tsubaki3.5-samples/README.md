# PixAIのTsubaki 3.5・画風35種（custom）

キット専用の見本です。使いたい画風の名前（`paper-watercolor` 等）や Model Focus（`male`・`female`）をお伝えください。

- 基本的に同じプロンプト「1girl, solo, cat ears, serafuku, park」とseedで生成しています。条件は Tsubaki.2 版の見本（[../pixai-model-samples/](../pixai-model-samples/README.md)）と同じです。
- **Tsubaki 3.5 では公式の画風プリセット（`--style-preset`／`style.preset`）が効きません。** 代わりに、各プリセットの名前と Tsubaki.2 版の見た目に寄せて書いた自由記述の画風（`--style-custom`／`style.custom`）で35種を作りました。公式プリセットの中身ではなく、キット独自の近似です。
- 基準と Model Focus の見本は画風指定なし、画風の見本は基準（Model Focus 既定）に `style.custom` だけを足したものです。
- 1枚ずつの比較なので、安定した傾向の保証ではありません。同じseedでも Tsubaki 3.5 は毎回少し違う絵になります（リボンの色など）。
- 新規プロジェクトには見本画像をコピーしません。
- 画像を検索・絞り込みしながら見る場合は [index.html](index.html) を開いてください。元データは [catalog.json](catalog.json) です。

共通の生成条件：v2・2:3・1k（848×1280px）・mode pro、seed 20261025、キットの既定の組み立て（`pixai_compose.py`）、2026-12-21生成。

## Tsubaki 3.5 の指定

- `pixai_compose.py` では `--model tsubaki3-5` で指定します（modelVersionId `2084181602237314823`、[モデルページ](https://pixai.art/model/2084181601578809089/2084181602237314823)）。
- mode は `pro`（既定）と `ultra` だけ。`standard`・`lite` は `422 INVALID_INPUT`（公式文書）。
- Model Focus は `--model-focus male`・`--model-focus female`（要求の `body` の `modelFocus`。省略で既定）。参照画像（`contextImages`）と併用すると `422 AUDIENCE_UNAVAILABLE`（公式文書）。
- キットの `pixai_compose.py`・`pixai_api.py` は、Tsubaki 3.5 と Tsubaki 3.5 Flash への `--style-preset` を送信前に止めます（効かずにクレジットだけ使うため）。Tsubaki 3.5 Flash でも、プリセット `chibi` は効かず、`style.custom` の `chibi, super deformed` は効きました（2026-12-22の実測、各1枚。見本は Tsubaki 3.5 だけ）。
- 除外（negativePrompt）は Tsubaki 3.5 は対応、Tsubaki 3.5 Flash は非対応（公式文書）。

## 画風プリセットが効かない（2026-12-21の実測）

| 条件 | 結果 |
| --- | --- |
| Tsubaki 3.5＋`style.preset` `chibi`・`anime-watercolor-impasto` | 基準と画素単位で同一（無視された）。他のプリセット5種も、基準との差は同じseedの再実行と同程度で、画風は変わらなかった |
| Tsubaki.3＋`style.preset` `chibi`（同じ要求） | ちびキャラになった（効いた） |
| Tsubaki 3.5＋`style.custom` `chibi, super deformed` | ちびキャラになった（効いた） |

公式の [createImage](https://platform.pixai.art/en/docs/api-v2/image/createImage) は `style` を「Tsubaki.2・Tsubaki.3 系だけ。他のモデルでは黙って無視」とし、[models](https://platform.pixai.art/en/docs/references/models) は Tsubaki 3.5 の `style` を「Supported」とする（2026-12-21確認）。実測では、`custom` は効き、`preset` は無視された。比較画像は末尾の「[参考：公式プリセット chibi は無視される](#参考公式プリセット-chibi-は無視される)」。

## 目次

| 名前 | 種類 | 指定 |
| --- | --- | --- |
| [Tsubaki 3.5 基準（Model Focus 既定）](#tsubaki-35-基準model-focus-既定) | 基準 | 画風指定なし |
| [Tsubaki 3.5 Model Focus：male](#tsubaki-35-model-focusmale) | 基準 | `modelFocus: male` |
| [Tsubaki 3.5 Model Focus：female](#tsubaki-35-model-focusfemale) | 基準 | `modelFocus: female` |
| [Watercolor Glow風（anime-watercolor-impasto）](#watercolor-glow風anime-watercolor-impasto) | 画風（custom） | `--style-custom`（anime-watercolor-impasto風） |
| [Art Crayon風（art-crayon）](#art-crayon風art-crayon) | 画風（custom） | `--style-custom`（art-crayon風） |
| [Glint & Gloom風（bold-line-soft-color）](#glint--gloom風bold-line-soft-color) | 画風（custom） | `--style-custom`（bold-line-soft-color風） |
| [Chibi風（chibi）](#chibi風chibi) | 画風（custom） | `--style-custom`（chibi風） |
| [Classic Anime風（classic-japanese）](#classic-anime風classic-japanese) | 画風（custom） | `--style-custom`（classic-japanese風） |
| [Clean Flat-Illustration風（clean-flat-illustration）](#clean-flat-illustration風clean-flat-illustration) | 画風（custom） | `--style-custom`（clean-flat-illustration風） |
| [Chromatic Pencil風（colored-pencil-grain）](#chromatic-pencil風colored-pencil-grain) | 画風（custom） | `--style-custom`（colored-pencil-grain風） |
| [Seasonal Glow風（cool-warm-oil-contrast）](#seasonal-glow風cool-warm-oil-contrast) | 画風（custom） | `--style-custom`（cool-warm-oil-contrast風） |
| [Cool Softlight風（desaturated-cool）](#cool-softlight風desaturated-cool) | 画風（custom） | `--style-custom`（desaturated-cool風） |
| [Pastel Flat風（flat-anime-pastel）](#pastel-flat風flat-anime-pastel) | 画風（custom） | `--style-custom`（flat-anime-pastel風） |
| [Glassy Anime風（glossy-glass-anime）](#glassy-anime風glossy-glass-anime) | 画風（custom） | `--style-custom`（glossy-glass-anime風） |
| [Grey Wash風（grey-blocks-lineless）](#grey-wash風grey-blocks-lineless) | 画風（custom） | `--style-custom`（grey-blocks-lineless風） |
| [Sharp Ink風（hard-line-monochrome-accent）](#sharp-ink風hard-line-monochrome-accent) | 画風（custom） | `--style-custom`（hard-line-monochrome-accent風） |
| [Neon Vivid風（high-contrast-retro-vivid）](#neon-vivid風high-contrast-retro-vivid) | 画風（custom） | `--style-custom`（high-contrast-retro-vivid風） |
| [Hyper Pop風（holographic）](#hyper-pop風holographic) | 画風（custom） | `--style-custom`（holographic風） |
| [Polished Manhwa風（korean-style）](#polished-manhwa風korean-style) | 画風（custom） | `--style-custom`（korean-style風） |
| [Luminous Wash風（lineart-watercolor-airy）](#luminous-wash風lineart-watercolor-airy) | 画風（custom） | `--style-custom`（lineart-watercolor-airy風） |
| [Muted & Transparent風（low-saturation-expressive-eyes）](#muted--transparent風low-saturation-expressive-eyes) | 画風（custom） | `--style-custom`（low-saturation-expressive-eyes風） |
| [Lucid Dreamy風（lucid-dreamy）](#lucid-dreamy風lucid-dreamy) | 画風（custom） | `--style-custom`（lucid-dreamy風） |
| [Luminous Impasto風（luminous-retro-impasto）](#luminous-impasto風luminous-retro-impasto) | 画風（custom） | `--style-custom`（luminous-retro-impasto風） |
| [Minimal Flat風（minimal-flat-color）](#minimal-flat風minimal-flat-color) | 画風（custom） | `--style-custom`（minimal-flat-color風） |
| [Modern Glam Anime風（modern-oil-glamour）](#modern-glam-anime風modern-oil-glamour) | 画風（custom） | `--style-custom`（modern-oil-glamour風） |
| [Moe Pastel風（moe-pastel）](#moe-pastel風moe-pastel) | 画風（custom） | `--style-custom`（moe-pastel風） |
| [Water-Infused Oil風（oil-watercolor-blend）](#water-infused-oil風oil-watercolor-blend) | 画風（custom） | `--style-custom`（oil-watercolor-blend風） |
| [Tender Brushstroke風（painterly-doodle）](#tender-brushstroke風painterly-doodle) | 画風（custom） | `--style-custom`（painterly-doodle風） |
| [Soft Aqueous風（paper-watercolor）](#soft-aqueous風paper-watercolor) | 画風（custom） | `--style-custom`（paper-watercolor風） |
| [Pencil Sketch風（pencil-sketch）](#pencil-sketch風pencil-sketch) | 画風（custom） | `--style-custom`（pencil-sketch風） |
| [Neon Poster風（poster-graffiti）](#neon-poster風poster-graffiti) | 画風（custom） | `--style-custom`（poster-graffiti風） |
| [Retro Fusion風（retro-comic-fusion）](#retro-fusion風retro-comic-fusion) | 画風（custom） | `--style-custom`（retro-comic-fusion風） |
| [Retro Glam Anime風（retro-oil-glamour）](#retro-glam-anime風retro-oil-glamour) | 画風（custom） | `--style-custom`（retro-oil-glamour風） |
| [90s Retro-Cell風（retro-tv-anime）](#90s-retro-cell風retro-tv-anime) | 画風（custom） | `--style-custom`（retro-tv-anime風） |
| [Semi-Real風（semi-realistic）](#semi-real風semi-realistic) | 画風（custom） | `--style-custom`（semi-realistic風） |
| [Neon Vaporwave風（stable-vaporwave）](#neon-vaporwave風stable-vaporwave) | 画風（custom） | `--style-custom`（stable-vaporwave風） |
| [Tinted Sketch風（tinted-sketch）](#tinted-sketch風tinted-sketch) | 画風（custom） | `--style-custom`（tinted-sketch風） |
| [Vintage Collage風（vintage-collage）](#vintage-collage風vintage-collage) | 画風（custom） | `--style-custom`（vintage-collage風） |
| [参考：公式プリセット chibi は無視される](#参考公式プリセット-chibi-は無視される) | 検証 | `style.preset` chibi（無効） |

---

## Tsubaki 3.5 基準（Model Focus 既定）

<img src="previews/tsubaki3-5.jpg" alt="Tsubaki 3.5 / 基準" width="320">

- **見た目**：銀髪のショート・猫の手のポーズの膝上。木漏れ日の並木道、明るいアニメ塗り
- **種類**：基準（画風指定なし）
- **Model Focus**：なし（Default）
- **mode**：pro
- **指定**：`--model tsubaki3-5`

<details>
<summary>指定プロンプト</summary>

```text
1girl, solo, cat ears, serafuku, park, masterpiece, best quality
除外: text, speech bubble, panel border, watermark
seed: 20261025
mode: pro
```

</details>

---

## Tsubaki 3.5 Model Focus：male

<img src="previews/tsubaki3-5-focus-male.jpg" alt="Tsubaki 3.5 / Model Focus male" width="320">

- **見た目**：ピンクの長髪・肩にかばん・街灯のある公園の小道。人物は女の子のまま、顔立ちと構図が変わった
- **種類**：基準（画風指定なし）
- **Model Focus**：male
- **mode**：pro
- **指定**：`--model tsubaki3-5 --model-focus male`

<details>
<summary>指定プロンプト</summary>

```text
1girl, solo, cat ears, serafuku, park, masterpiece, best quality
除外: text, speech bubble, panel border, watermark
seed: 20261025
mode: pro
modelFocus: male
```

</details>

---

## Tsubaki 3.5 Model Focus：female

<img src="previews/tsubaki3-5-focus-female.jpg" alt="Tsubaki 3.5 / Model Focus female" width="320">

- **見た目**：金髪の長髪・赤い目・ベンチの前で両手の猫の手のポーズ。目が大きく、より萌え寄りの顔
- **種類**：基準（画風指定なし）
- **Model Focus**：female
- **mode**：pro
- **指定**：`--model tsubaki3-5 --model-focus female`

<details>
<summary>指定プロンプト</summary>

```text
1girl, solo, cat ears, serafuku, park, masterpiece, best quality
除外: text, speech bubble, panel border, watermark
seed: 20261025
mode: pro
modelFocus: female
```

</details>

---

## Watercolor Glow風（anime-watercolor-impasto）

<img src="previews/custom-anime-watercolor-impasto.jpg" alt="Watercolor Glow風（anime-watercolor-impasto）" width="320">

- **寄せた公式プリセット**：Watercolor Glow（`anime-watercolor-impasto`）。Tsubaki 3.5 ではプリセット自体は効かない
- **画風の文**：`anime illustration, soft watercolor washes with thick impasto highlights, warm natural light, painterly texture`
- **mode**：pro
- **指定**：`--style-custom "anime illustration, soft watercolor washes with thick impasto highlights, warm natural light, painterly texture"`（`--model tsubaki3-5` と組み合わせる）

<details>
<summary>指定プロンプト</summary>

```text
1girl, solo, cat ears, serafuku, park, masterpiece, best quality
除外: text, speech bubble, panel border, watermark
seed: 20261025
mode: pro
style: {"type": "custom", "custom": "anime illustration, soft watercolor washes with thick impasto highlights, warm natural light, painterly texture\r"}
```

</details>

---

## Art Crayon風（art-crayon）

<img src="previews/custom-art-crayon.jpg" alt="Art Crayon風（art-crayon）" width="320">

- **寄せた公式プリセット**：Art Crayon（`art-crayon`）。Tsubaki 3.5 ではプリセット自体は効かない
- **画風の文**：`crayon drawing, waxy crayon strokes and paper grain, soft pastel colors, hand-drawn texture`
- **mode**：pro
- **指定**：`--style-custom "crayon drawing, waxy crayon strokes and paper grain, soft pastel colors, hand-drawn texture"`（`--model tsubaki3-5` と組み合わせる）
- **注記**：画面全体はクレヨン調になったが、人物がクレヨンで絵を描く場面にもなった（画材の語が持ち物・動作に出やすい）。

<details>
<summary>指定プロンプト</summary>

```text
1girl, solo, cat ears, serafuku, park, masterpiece, best quality
除外: text, speech bubble, panel border, watermark
seed: 20261025
mode: pro
style: {"type": "custom", "custom": "crayon drawing, waxy crayon strokes and paper grain, soft pastel colors, hand-drawn texture\r"}
```

</details>

---

## Glint & Gloom風（bold-line-soft-color）

<img src="previews/custom-bold-line-soft-color.jpg" alt="Glint &amp; Gloom風（bold-line-soft-color）" width="320">

- **寄せた公式プリセット**：Glint & Gloom（`bold-line-soft-color`）。Tsubaki 3.5 ではプリセット自体は効かない
- **画風の文**：`bold dark outlines, soft muted coloring, dramatic shadows, glint and gloom contrast`
- **mode**：pro
- **指定**：`--style-custom "bold dark outlines, soft muted coloring, dramatic shadows, glint and gloom contrast"`（`--model tsubaki3-5` と組み合わせる）

<details>
<summary>指定プロンプト</summary>

```text
1girl, solo, cat ears, serafuku, park, masterpiece, best quality
除外: text, speech bubble, panel border, watermark
seed: 20261025
mode: pro
style: {"type": "custom", "custom": "bold dark outlines, soft muted coloring, dramatic shadows, glint and gloom contrast\r"}
```

</details>

---

## Chibi風（chibi）

<img src="previews/custom-chibi.jpg" alt="Chibi風（chibi）" width="320">

- **寄せた公式プリセット**：Chibi（`chibi`）。Tsubaki 3.5 ではプリセット自体は効かない
- **画風の文**：`chibi, super deformed`
- **mode**：pro
- **指定**：`--style-custom "chibi, super deformed"`（`--model tsubaki3-5` と組み合わせる）

<details>
<summary>指定プロンプト</summary>

```text
1girl, solo, cat ears, serafuku, park, masterpiece, best quality
除外: text, speech bubble, panel border, watermark
seed: 20261025
mode: pro
style: {"type": "custom", "custom": "chibi, super deformed"}
```

</details>

---

## Classic Anime風（classic-japanese）

<img src="previews/custom-classic-japanese.jpg" alt="Classic Anime風（classic-japanese）" width="320">

- **寄せた公式プリセット**：Classic Anime（`classic-japanese`）。Tsubaki 3.5 ではプリセット自体は効かない
- **画風の文**：`classic 2000s anime style, clean cel shading, crisp lineart, bright natural colors`
- **mode**：pro
- **指定**：`--style-custom "classic 2000s anime style, clean cel shading, crisp lineart, bright natural colors"`（`--model tsubaki3-5` と組み合わせる）

<details>
<summary>指定プロンプト</summary>

```text
1girl, solo, cat ears, serafuku, park, masterpiece, best quality
除外: text, speech bubble, panel border, watermark
seed: 20261025
mode: pro
style: {"type": "custom", "custom": "classic 2000s anime style, clean cel shading, crisp lineart, bright natural colors\r"}
```

</details>

---

## Clean Flat-Illustration風（clean-flat-illustration）

<img src="previews/custom-clean-flat-illustration.jpg" alt="Clean Flat-Illustration風（clean-flat-illustration）" width="320">

- **寄せた公式プリセット**：Clean Flat-Illustration（`clean-flat-illustration`）。Tsubaki 3.5 ではプリセット自体は効かない
- **画風の文**：`clean flat illustration, fine thin lineart, flat muted colors, minimal shading`
- **mode**：pro
- **指定**：`--style-custom "clean flat illustration, fine thin lineart, flat muted colors, minimal shading"`（`--model tsubaki3-5` と組み合わせる）

<details>
<summary>指定プロンプト</summary>

```text
1girl, solo, cat ears, serafuku, park, masterpiece, best quality
除外: text, speech bubble, panel border, watermark
seed: 20261025
mode: pro
style: {"type": "custom", "custom": "clean flat illustration, fine thin lineart, flat muted colors, minimal shading\r"}
```

</details>

---

## Chromatic Pencil風（colored-pencil-grain）

<img src="previews/custom-colored-pencil-grain.jpg" alt="Chromatic Pencil風（colored-pencil-grain）" width="320">

- **寄せた公式プリセット**：Chromatic Pencil（`colored-pencil-grain`）。Tsubaki 3.5 ではプリセット自体は効かない
- **画風の文**：`colored pencil drawing, visible pencil strokes, paper grain texture, soft hatching`
- **mode**：pro
- **指定**：`--style-custom "colored pencil drawing, visible pencil strokes, paper grain texture, soft hatching"`（`--model tsubaki3-5` と組み合わせる）
- **注記**：人物が色鉛筆で絵を描く場面になった（画材の語が持ち物・動作に出やすい）。画面の色鉛筆の質感は弱め。

<details>
<summary>指定プロンプト</summary>

```text
1girl, solo, cat ears, serafuku, park, masterpiece, best quality
除外: text, speech bubble, panel border, watermark
seed: 20261025
mode: pro
style: {"type": "custom", "custom": "colored pencil drawing, visible pencil strokes, paper grain texture, soft hatching\r"}
```

</details>

---

## Seasonal Glow風（cool-warm-oil-contrast）

<img src="previews/custom-cool-warm-oil-contrast.jpg" alt="Seasonal Glow風（cool-warm-oil-contrast）" width="320">

- **寄せた公式プリセット**：Seasonal Glow（`cool-warm-oil-contrast`）。Tsubaki 3.5 ではプリセット自体は効かない
- **画風の文**：`oil painting, cool teal shadows against warm golden light, visible brushstrokes, seasonal glow`
- **mode**：pro
- **指定**：`--style-custom "oil painting, cool teal shadows against warm golden light, visible brushstrokes, seasonal glow"`（`--model tsubaki3-5` と組み合わせる）

<details>
<summary>指定プロンプト</summary>

```text
1girl, solo, cat ears, serafuku, park, masterpiece, best quality
除外: text, speech bubble, panel border, watermark
seed: 20261025
mode: pro
style: {"type": "custom", "custom": "oil painting, cool teal shadows against warm golden light, visible brushstrokes, seasonal glow\r"}
```

</details>

---

## Cool Softlight風（desaturated-cool）

<img src="previews/custom-desaturated-cool.jpg" alt="Cool Softlight風（desaturated-cool）" width="320">

- **寄せた公式プリセット**：Cool Softlight（`desaturated-cool`）。Tsubaki 3.5 ではプリセット自体は効かない
- **画風の文**：`desaturated cool palette, pale blue and grey tones, soft diffused light`
- **mode**：pro
- **指定**：`--style-custom "desaturated cool palette, pale blue and grey tones, soft diffused light"`（`--model tsubaki3-5` と組み合わせる）

<details>
<summary>指定プロンプト</summary>

```text
1girl, solo, cat ears, serafuku, park, masterpiece, best quality
除外: text, speech bubble, panel border, watermark
seed: 20261025
mode: pro
style: {"type": "custom", "custom": "desaturated cool palette, pale blue and grey tones, soft diffused light\r"}
```

</details>

---

## Pastel Flat風（flat-anime-pastel）

<img src="previews/custom-flat-anime-pastel.jpg" alt="Pastel Flat風（flat-anime-pastel）" width="320">

- **寄せた公式プリセット**：Pastel Flat（`flat-anime-pastel`）。Tsubaki 3.5 ではプリセット自体は効かない
- **画風の文**：`flat anime coloring, pastel palette, simple soft shading, light airy tones`
- **mode**：pro
- **指定**：`--style-custom "flat anime coloring, pastel palette, simple soft shading, light airy tones"`（`--model tsubaki3-5` と組み合わせる）

<details>
<summary>指定プロンプト</summary>

```text
1girl, solo, cat ears, serafuku, park, masterpiece, best quality
除外: text, speech bubble, panel border, watermark
seed: 20261025
mode: pro
style: {"type": "custom", "custom": "flat anime coloring, pastel palette, simple soft shading, light airy tones\r"}
```

</details>

---

## Glassy Anime風（glossy-glass-anime）

<img src="previews/custom-glossy-glass-anime.jpg" alt="Glassy Anime風（glossy-glass-anime）" width="320">

- **寄せた公式プリセット**：Glassy Anime（`glossy-glass-anime`）。Tsubaki 3.5 ではプリセット自体は効かない
- **画風の文**：`glossy anime style, shiny glass-like highlights, sparkling eyes, vivid saturated colors`
- **mode**：pro
- **指定**：`--style-custom "glossy anime style, shiny glass-like highlights, sparkling eyes, vivid saturated colors"`（`--model tsubaki3-5` と組み合わせる）

<details>
<summary>指定プロンプト</summary>

```text
1girl, solo, cat ears, serafuku, park, masterpiece, best quality
除外: text, speech bubble, panel border, watermark
seed: 20261025
mode: pro
style: {"type": "custom", "custom": "glossy anime style, shiny glass-like highlights, sparkling eyes, vivid saturated colors\r"}
```

</details>

---

## Grey Wash風（grey-blocks-lineless）

<img src="previews/custom-grey-blocks-lineless.jpg" alt="Grey Wash風（grey-blocks-lineless）" width="320">

- **寄せた公式プリセット**：Grey Wash（`grey-blocks-lineless`）。Tsubaki 3.5 ではプリセット自体は効かない
- **画風の文**：`lineless painting, grey tonal color blocks, muted grey wash, soft edges`
- **mode**：pro
- **指定**：`--style-custom "lineless painting, grey tonal color blocks, muted grey wash, soft edges"`（`--model tsubaki3-5` と組み合わせる）

<details>
<summary>指定プロンプト</summary>

```text
1girl, solo, cat ears, serafuku, park, masterpiece, best quality
除外: text, speech bubble, panel border, watermark
seed: 20261025
mode: pro
style: {"type": "custom", "custom": "lineless painting, grey tonal color blocks, muted grey wash, soft edges\r"}
```

</details>

---

## Sharp Ink風（hard-line-monochrome-accent）

<img src="previews/custom-hard-line-monochrome-accent.jpg" alt="Sharp Ink風（hard-line-monochrome-accent）" width="320">

- **寄せた公式プリセット**：Sharp Ink（`hard-line-monochrome-accent`）。Tsubaki 3.5 ではプリセット自体は効かない
- **画風の文**：`monochrome ink drawing, hard sharp black lines, screentone shading, limited color accent`
- **mode**：pro
- **指定**：`--style-custom "monochrome ink drawing, hard sharp black lines, screentone shading, limited color accent"`（`--model tsubaki3-5` と組み合わせる）

<details>
<summary>指定プロンプト</summary>

```text
1girl, solo, cat ears, serafuku, park, masterpiece, best quality
除外: text, speech bubble, panel border, watermark
seed: 20261025
mode: pro
style: {"type": "custom", "custom": "monochrome ink drawing, hard sharp black lines, screentone shading, limited color accent\r"}
```

</details>

---

## Neon Vivid風（high-contrast-retro-vivid）

<img src="previews/custom-high-contrast-retro-vivid.jpg" alt="Neon Vivid風（high-contrast-retro-vivid）" width="320">

- **寄せた公式プリセット**：Neon Vivid（`high-contrast-retro-vivid`）。Tsubaki 3.5 ではプリセット自体は効かない
- **画風の文**：`retro 90s anime style, high contrast, vivid saturated primary colors, bold cel shading`
- **mode**：pro
- **指定**：`--style-custom "retro 90s anime style, high contrast, vivid saturated primary colors, bold cel shading"`（`--model tsubaki3-5` と組み合わせる）

<details>
<summary>指定プロンプト</summary>

```text
1girl, solo, cat ears, serafuku, park, masterpiece, best quality
除外: text, speech bubble, panel border, watermark
seed: 20261025
mode: pro
style: {"type": "custom", "custom": "retro 90s anime style, high contrast, vivid saturated primary colors, bold cel shading\r"}
```

</details>

---

## Hyper Pop風（holographic）

<img src="previews/custom-holographic.jpg" alt="Hyper Pop風（holographic）" width="320">

- **寄せた公式プリセット**：Hyper Pop（`holographic`）。Tsubaki 3.5 ではプリセット自体は効かない
- **画風の文**：`holographic hyper pop style, iridescent rainbow neon colors, glowing gradients`
- **mode**：pro
- **指定**：`--style-custom "holographic hyper pop style, iridescent rainbow neon colors, glowing gradients"`（`--model tsubaki3-5` と組み合わせる）

<details>
<summary>指定プロンプト</summary>

```text
1girl, solo, cat ears, serafuku, park, masterpiece, best quality
除外: text, speech bubble, panel border, watermark
seed: 20261025
mode: pro
style: {"type": "custom", "custom": "holographic hyper pop style, iridescent rainbow neon colors, glowing gradients\r"}
```

</details>

---

## Polished Manhwa風（korean-style）

<img src="previews/custom-korean-style.jpg" alt="Polished Manhwa風（korean-style）" width="320">

- **寄せた公式プリセット**：Polished Manhwa（`korean-style`）。Tsubaki 3.5 ではプリセット自体は効かない
- **画風の文**：`polished korean webtoon style, semi-realistic soft rendering, glossy refined shading`
- **mode**：pro
- **指定**：`--style-custom "polished korean webtoon style, semi-realistic soft rendering, glossy refined shading"`（`--model tsubaki3-5` と組み合わせる）

<details>
<summary>指定プロンプト</summary>

```text
1girl, solo, cat ears, serafuku, park, masterpiece, best quality
除外: text, speech bubble, panel border, watermark
seed: 20261025
mode: pro
style: {"type": "custom", "custom": "polished korean webtoon style, semi-realistic soft rendering, glossy refined shading\r"}
```

</details>

---

## Luminous Wash風（lineart-watercolor-airy）

<img src="previews/custom-lineart-watercolor-airy.jpg" alt="Luminous Wash風（lineart-watercolor-airy）" width="320">

- **寄せた公式プリセット**：Luminous Wash（`lineart-watercolor-airy`）。Tsubaki 3.5 ではプリセット自体は効かない
- **画風の文**：`delicate lineart with airy transparent watercolor, bright washed-out light, lots of white space`
- **mode**：pro
- **指定**：`--style-custom "delicate lineart with airy transparent watercolor, bright washed-out light, lots of white space"`（`--model tsubaki3-5` と組み合わせる）

<details>
<summary>指定プロンプト</summary>

```text
1girl, solo, cat ears, serafuku, park, masterpiece, best quality
除外: text, speech bubble, panel border, watermark
seed: 20261025
mode: pro
style: {"type": "custom", "custom": "delicate lineart with airy transparent watercolor, bright washed-out light, lots of white space\r"}
```

</details>

---

## Muted & Transparent風（low-saturation-expressive-eyes）

<img src="previews/custom-low-saturation-expressive-eyes.jpg" alt="Muted &amp; Transparent風（low-saturation-expressive-eyes）" width="320">

- **寄せた公式プリセット**：Muted & Transparent（`low-saturation-expressive-eyes`）。Tsubaki 3.5 ではプリセット自体は効かない
- **画風の文**：`low saturation, muted transparent colors, detailed expressive eyes, soft light`
- **mode**：pro
- **指定**：`--style-custom "low saturation, muted transparent colors, detailed expressive eyes, soft light"`（`--model tsubaki3-5` と組み合わせる）
- **注記**：全体が白っぽく褪せた色になった。

<details>
<summary>指定プロンプト</summary>

```text
1girl, solo, cat ears, serafuku, park, masterpiece, best quality
除外: text, speech bubble, panel border, watermark
seed: 20261025
mode: pro
style: {"type": "custom", "custom": "low saturation, muted transparent colors, detailed expressive eyes, soft light\r"}
```

</details>

---

## Lucid Dreamy風（lucid-dreamy）

<img src="previews/custom-lucid-dreamy.jpg" alt="Lucid Dreamy風（lucid-dreamy）" width="320">

- **寄せた公式プリセット**：Lucid Dreamy（`lucid-dreamy`）。Tsubaki 3.5 ではプリセット自体は効かない
- **画風の文**：`dreamy ethereal illustration, soft glow, pastel haze, light bloom, floating light particles`
- **mode**：pro
- **指定**：`--style-custom "dreamy ethereal illustration, soft glow, pastel haze, light bloom, floating light particles"`（`--model tsubaki3-5` と組み合わせる）

<details>
<summary>指定プロンプト</summary>

```text
1girl, solo, cat ears, serafuku, park, masterpiece, best quality
除外: text, speech bubble, panel border, watermark
seed: 20261025
mode: pro
style: {"type": "custom", "custom": "dreamy ethereal illustration, soft glow, pastel haze, light bloom, floating light particles\r"}
```

</details>

---

## Luminous Impasto風（luminous-retro-impasto）

<img src="previews/custom-luminous-retro-impasto.jpg" alt="Luminous Impasto風（luminous-retro-impasto）" width="320">

- **寄せた公式プリセット**：Luminous Impasto（`luminous-retro-impasto`）。Tsubaki 3.5 ではプリセット自体は効かない
- **画風の文**：`retro anime painting, luminous impasto brushwork, deep rich colors, warm rim light`
- **mode**：pro
- **指定**：`--style-custom "retro anime painting, luminous impasto brushwork, deep rich colors, warm rim light"`（`--model tsubaki3-5` と組み合わせる）

<details>
<summary>指定プロンプト</summary>

```text
1girl, solo, cat ears, serafuku, park, masterpiece, best quality
除外: text, speech bubble, panel border, watermark
seed: 20261025
mode: pro
style: {"type": "custom", "custom": "retro anime painting, luminous impasto brushwork, deep rich colors, warm rim light\r"}
```

</details>

---

## Minimal Flat風（minimal-flat-color）

<img src="previews/custom-minimal-flat-color.jpg" alt="Minimal Flat風（minimal-flat-color）" width="320">

- **寄せた公式プリセット**：Minimal Flat（`minimal-flat-color`）。Tsubaki 3.5 ではプリセット自体は効かない
- **画風の文**：`minimal flat colors, simple clean shapes, few shading tones, crisp edges`
- **mode**：pro
- **指定**：`--style-custom "minimal flat colors, simple clean shapes, few shading tones, crisp edges"`（`--model tsubaki3-5` と組み合わせる）

<details>
<summary>指定プロンプト</summary>

```text
1girl, solo, cat ears, serafuku, park, masterpiece, best quality
除外: text, speech bubble, panel border, watermark
seed: 20261025
mode: pro
style: {"type": "custom", "custom": "minimal flat colors, simple clean shapes, few shading tones, crisp edges\r"}
```

</details>

---

## Modern Glam Anime風（modern-oil-glamour）

<img src="previews/custom-modern-oil-glamour.jpg" alt="Modern Glam Anime風（modern-oil-glamour）" width="320">

- **寄せた公式プリセット**：Modern Glam Anime（`modern-oil-glamour`）。Tsubaki 3.5 ではプリセット自体は効かない
- **画風の文**：`modern glamorous anime, oil painting rendering, glossy skin and hair, rich detailed shading`
- **mode**：pro
- **指定**：`--style-custom "modern glamorous anime, oil painting rendering, glossy skin and hair, rich detailed shading"`（`--model tsubaki3-5` と組み合わせる）
- **注記**：胸元・へその露出が増えた。

<details>
<summary>指定プロンプト</summary>

```text
1girl, solo, cat ears, serafuku, park, masterpiece, best quality
除外: text, speech bubble, panel border, watermark
seed: 20261025
mode: pro
style: {"type": "custom", "custom": "modern glamorous anime, oil painting rendering, glossy skin and hair, rich detailed shading\r"}
```

</details>

---

## Moe Pastel風（moe-pastel）

<img src="previews/custom-moe-pastel.jpg" alt="Moe Pastel風（moe-pastel）" width="320">

- **寄せた公式プリセット**：Moe Pastel（`moe-pastel`）。Tsubaki 3.5 ではプリセット自体は効かない
- **画風の文**：`moe style, soft pastel pink and lavender palette, big sparkling eyes, gentle blush`
- **mode**：pro
- **指定**：`--style-custom "moe style, soft pastel pink and lavender palette, big sparkling eyes, gentle blush"`（`--model tsubaki3-5` と組み合わせる）

<details>
<summary>指定プロンプト</summary>

```text
1girl, solo, cat ears, serafuku, park, masterpiece, best quality
除外: text, speech bubble, panel border, watermark
seed: 20261025
mode: pro
style: {"type": "custom", "custom": "moe style, soft pastel pink and lavender palette, big sparkling eyes, gentle blush\r"}
```

</details>

---

## Water-Infused Oil風（oil-watercolor-blend）

<img src="previews/custom-oil-watercolor-blend.jpg" alt="Water-Infused Oil風（oil-watercolor-blend）" width="320">

- **寄せた公式プリセット**：Water-Infused Oil（`oil-watercolor-blend`）。Tsubaki 3.5 ではプリセット自体は効かない
- **画風の文**：`water-infused oil painting, blend of oil and watercolor, soft bleeding edges, warm sunlight`
- **mode**：pro
- **指定**：`--style-custom "water-infused oil painting, blend of oil and watercolor, soft bleeding edges, warm sunlight"`（`--model tsubaki3-5` と組み合わせる）

<details>
<summary>指定プロンプト</summary>

```text
1girl, solo, cat ears, serafuku, park, masterpiece, best quality
除外: text, speech bubble, panel border, watermark
seed: 20261025
mode: pro
style: {"type": "custom", "custom": "water-infused oil painting, blend of oil and watercolor, soft bleeding edges, warm sunlight\r"}
```

</details>

---

## Tender Brushstroke風（painterly-doodle）

<img src="previews/custom-painterly-doodle.jpg" alt="Tender Brushstroke風（painterly-doodle）" width="320">

- **寄せた公式プリセット**：Tender Brushstroke（`painterly-doodle`）。Tsubaki 3.5 ではプリセット自体は効かない
- **画風の文**：`painterly doodle, loose tender brushstrokes, sketchy energetic color, visible paint marks`
- **mode**：pro
- **指定**：`--style-custom "painterly doodle, loose tender brushstrokes, sketchy energetic color, visible paint marks"`（`--model tsubaki3-5` と組み合わせる）
- **注記**：筆致が荒く、人物の形も崩れやすい。

<details>
<summary>指定プロンプト</summary>

```text
1girl, solo, cat ears, serafuku, park, masterpiece, best quality
除外: text, speech bubble, panel border, watermark
seed: 20261025
mode: pro
style: {"type": "custom", "custom": "painterly doodle, loose tender brushstrokes, sketchy energetic color, visible paint marks\r"}
```

</details>

---

## Soft Aqueous風（paper-watercolor）

<img src="previews/custom-paper-watercolor.jpg" alt="Soft Aqueous風（paper-watercolor）" width="320">

- **寄せた公式プリセット**：Soft Aqueous（`paper-watercolor`）。Tsubaki 3.5 ではプリセット自体は効かない
- **画風の文**：`traditional watercolor on paper, soft aqueous washes, paper texture, gentle bleeding`
- **mode**：pro
- **指定**：`--style-custom "traditional watercolor on paper, soft aqueous washes, paper texture, gentle bleeding"`（`--model tsubaki3-5` と組み合わせる）

<details>
<summary>指定プロンプト</summary>

```text
1girl, solo, cat ears, serafuku, park, masterpiece, best quality
除外: text, speech bubble, panel border, watermark
seed: 20261025
mode: pro
style: {"type": "custom", "custom": "traditional watercolor on paper, soft aqueous washes, paper texture, gentle bleeding\r"}
```

</details>

---

## Pencil Sketch風（pencil-sketch）

<img src="previews/custom-pencil-sketch.jpg" alt="Pencil Sketch風（pencil-sketch）" width="320">

- **寄せた公式プリセット**：Pencil Sketch（`pencil-sketch`）。Tsubaki 3.5 ではプリセット自体は効かない
- **画風の文**：`graphite pencil sketch, monochrome, rough sketch lines, cross-hatching shading`
- **mode**：pro
- **指定**：`--style-custom "graphite pencil sketch, monochrome, rough sketch lines, cross-hatching shading"`（`--model tsubaki3-5` と組み合わせる）

<details>
<summary>指定プロンプト</summary>

```text
1girl, solo, cat ears, serafuku, park, masterpiece, best quality
除外: text, speech bubble, panel border, watermark
seed: 20261025
mode: pro
style: {"type": "custom", "custom": "graphite pencil sketch, monochrome, rough sketch lines, cross-hatching shading\r"}
```

</details>

---

## Neon Poster風（poster-graffiti）

<img src="previews/custom-poster-graffiti.jpg" alt="Neon Poster風（poster-graffiti）" width="320">

- **寄せた公式プリセット**：Neon Poster（`poster-graffiti`）。Tsubaki 3.5 ではプリセット自体は効かない
- **画風の文**：`neon poster art, graffiti street style, thick glowing outlines, spray paint splashes, vivid neon colors`
- **mode**：pro
- **指定**：`--style-custom "neon poster art, graffiti street style, thick glowing outlines, spray paint splashes, vivid neon colors"`（`--model tsubaki3-5` と組み合わせる）

<details>
<summary>指定プロンプト</summary>

```text
1girl, solo, cat ears, serafuku, park, masterpiece, best quality
除外: text, speech bubble, panel border, watermark
seed: 20261025
mode: pro
style: {"type": "custom", "custom": "neon poster art, graffiti street style, thick glowing outlines, spray paint splashes, vivid neon colors\r"}
```

</details>

---

## Retro Fusion風（retro-comic-fusion）

<img src="previews/custom-retro-comic-fusion.jpg" alt="Retro Fusion風（retro-comic-fusion）" width="320">

- **寄せた公式プリセット**：Retro Fusion（`retro-comic-fusion`）。Tsubaki 3.5 ではプリセット自体は効かない
- **画風の文**：`retro comic style, heavy black inks, bold shadows, vintage manga linework`
- **mode**：pro
- **指定**：`--style-custom "retro comic style, heavy black inks, bold shadows, vintage manga linework"`（`--model tsubaki3-5` と組み合わせる）

<details>
<summary>指定プロンプト</summary>

```text
1girl, solo, cat ears, serafuku, park, masterpiece, best quality
除外: text, speech bubble, panel border, watermark
seed: 20261025
mode: pro
style: {"type": "custom", "custom": "retro comic style, heavy black inks, bold shadows, vintage manga linework\r"}
```

</details>

---

## Retro Glam Anime風（retro-oil-glamour）

<img src="previews/custom-retro-oil-glamour.jpg" alt="Retro Glam Anime風（retro-oil-glamour）" width="320">

- **寄せた公式プリセット**：Retro Glam Anime（`retro-oil-glamour`）。Tsubaki 3.5 ではプリセット自体は効かない
- **画風の文**：`retro glamorous anime, vintage oil painting, warm nostalgic tones, soft painterly shading`
- **mode**：pro
- **指定**：`--style-custom "retro glamorous anime, vintage oil painting, warm nostalgic tones, soft painterly shading"`（`--model tsubaki3-5` と組み合わせる）

<details>
<summary>指定プロンプト</summary>

```text
1girl, solo, cat ears, serafuku, park, masterpiece, best quality
除外: text, speech bubble, panel border, watermark
seed: 20261025
mode: pro
style: {"type": "custom", "custom": "retro glamorous anime, vintage oil painting, warm nostalgic tones, soft painterly shading\r"}
```

</details>

---

## 90s Retro-Cell風（retro-tv-anime）

<img src="previews/custom-retro-tv-anime.jpg" alt="90s Retro-Cell風（retro-tv-anime）" width="320">

- **寄せた公式プリセット**：90s Retro-Cell（`retro-tv-anime`）。Tsubaki 3.5 ではプリセット自体は効かない
- **画風の文**：`1990s TV anime cel style, retro cel animation colors, simple shading, slightly grainy film look`
- **mode**：pro
- **指定**：`--style-custom "1990s TV anime cel style, retro cel animation colors, simple shading, slightly grainy film look"`（`--model tsubaki3-5` と組み合わせる）
- **注記**：90年代アニメの既存の人物を連想させる見た目になりやすい。作品で使うときは意匠を確認する。

<details>
<summary>指定プロンプト</summary>

```text
1girl, solo, cat ears, serafuku, park, masterpiece, best quality
除外: text, speech bubble, panel border, watermark
seed: 20261025
mode: pro
style: {"type": "custom", "custom": "1990s TV anime cel style, retro cel animation colors, simple shading, slightly grainy film look\r"}
```

</details>

---

## Semi-Real風（semi-realistic）

<img src="previews/custom-semi-realistic.jpg" alt="Semi-Real風（semi-realistic）" width="320">

- **寄せた公式プリセット**：Semi-Real（`semi-realistic`）。Tsubaki 3.5 ではプリセット自体は効かない
- **画風の文**：`semi-realistic anime style, realistic proportions and lighting, detailed skin rendering`
- **mode**：pro
- **指定**：`--style-custom "semi-realistic anime style, realistic proportions and lighting, detailed skin rendering"`（`--model tsubaki3-5` と組み合わせる）

<details>
<summary>指定プロンプト</summary>

```text
1girl, solo, cat ears, serafuku, park, masterpiece, best quality
除外: text, speech bubble, panel border, watermark
seed: 20261025
mode: pro
style: {"type": "custom", "custom": "semi-realistic anime style, realistic proportions and lighting, detailed skin rendering\r"}
```

</details>

---

## Neon Vaporwave風（stable-vaporwave）

<img src="previews/custom-stable-vaporwave.jpg" alt="Neon Vaporwave風（stable-vaporwave）" width="320">

- **寄せた公式プリセット**：Neon Vaporwave（`stable-vaporwave`）。Tsubaki 3.5 ではプリセット自体は効かない
- **画風の文**：`vaporwave aesthetic, purple and cyan neon gradients, retro digital glow, glitch accents`
- **mode**：pro
- **指定**：`--style-custom "vaporwave aesthetic, purple and cyan neon gradients, retro digital glow, glitch accents"`（`--model tsubaki3-5` と組み合わせる）

<details>
<summary>指定プロンプト</summary>

```text
1girl, solo, cat ears, serafuku, park, masterpiece, best quality
除外: text, speech bubble, panel border, watermark
seed: 20261025
mode: pro
style: {"type": "custom", "custom": "vaporwave aesthetic, purple and cyan neon gradients, retro digital glow, glitch accents\r"}
```

</details>

---

## Tinted Sketch風（tinted-sketch）

<img src="previews/custom-tinted-sketch.jpg" alt="Tinted Sketch風（tinted-sketch）" width="320">

- **寄せた公式プリセット**：Tinted Sketch（`tinted-sketch`）。Tsubaki 3.5 ではプリセット自体は効かない
- **画風の文**：`monochrome sketch with light tint, pencil lineart, subtle wash of color, unfinished drawing look`
- **mode**：pro
- **指定**：`--style-custom "monochrome sketch with light tint, pencil lineart, subtle wash of color, unfinished drawing look"`（`--model tsubaki3-5` と組み合わせる）
- **注記**：色がごく薄く、ほぼ線画になった。

<details>
<summary>指定プロンプト</summary>

```text
1girl, solo, cat ears, serafuku, park, masterpiece, best quality
除外: text, speech bubble, panel border, watermark
seed: 20261025
mode: pro
style: {"type": "custom", "custom": "monochrome sketch with light tint, pencil lineart, subtle wash of color, unfinished drawing look\r"}
```

</details>

---

## Vintage Collage風（vintage-collage）

<img src="previews/custom-vintage-collage.jpg" alt="Vintage Collage風（vintage-collage）" width="320">

- **寄せた公式プリセット**：Vintage Collage（`vintage-collage`）。Tsubaki 3.5 ではプリセット自体は効かない
- **画風の文**：`vintage collage, cut paper layers, old newspaper and photo scraps, sepia paper texture`
- **mode**：pro
- **指定**：`--style-custom "vintage collage, cut paper layers, old newspaper and photo scraps, sepia paper texture"`（`--model tsubaki3-5` と組み合わせる）

<details>
<summary>指定プロンプト</summary>

```text
1girl, solo, cat ears, serafuku, park, masterpiece, best quality
除外: text, speech bubble, panel border, watermark
seed: 20261025
mode: pro
style: {"type": "custom", "custom": "vintage collage, cut paper layers, old newspaper and photo scraps, sepia paper texture"}
```

</details>

---

## 参考：公式プリセット chibi は無視される

<img src="previews/check-preset-chibi-ignored.jpg" alt="参考：公式プリセット chibi は無視される" width="320">

- **種類**：検証（公式プリセットを付けた要求）
- **指定**：`"style": {"type": "preset", "key": "chibi"}`
- **結果**：基準と画素単位で同一。プリセットは無視された。同じ要求を Tsubaki.3 に送るとちびキャラになった

<details>
<summary>指定プロンプト</summary>

```text
1girl, solo, cat ears, serafuku, park, masterpiece, best quality
除外: text, speech bubble, panel border, watermark
seed: 20261025
mode: pro
style: {"type": "preset", "key": "chibi"}
```

</details>
