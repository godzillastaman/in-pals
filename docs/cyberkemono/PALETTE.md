# 配色の決まり

Cyberkemono の色は、GLB と画像を増やさず、実行時に替えます。GLB に入っているのは白い素体の 1 組だけです。色の表は [demo/cyber/palette.js](../../demo/cyber/palette.js) の 1 か所にあり、`npm run cyber:palette` で検査します(`npm run cyber` にも入っています)。

## 名前

1 つの配色は、次の 8 つの名前で書きます。書いていない名前は、白い素体の色になります。`skin` と `primary` は、in-pals の `colors` と同じ意味です。

| 名前 | 材質 | 塗る所 |
| --- | --- | --- |
| `skin` | `mat_skin` | 体、頭 |
| `primary` | `mat_primary` | 腹、耳の内側、クマの口元、ヒツジの毛、サルの顔 |
| `accent` | `mat_accent` | 角、とげ、ひれ、たてがみ(ヒツジ、シカ、ドラゴン、ライオン) |
| `nose` | `mat_nose` | 立体の鼻(ネコ、ウサギ、ヒツジ、ドラゴン、サルの頭には無い) |
| `outfit` | `mat_outfit_primary` | 装備の外板 |
| `trim` | `mat_outfit_accent` | ひも、台、くぼみ |
| `glow` | `mat_emissive` | 光る線、バイザーの目 |
| `signal` | `mat_emissive_amber` | 差し色の光 |

残りの色は、ここから計算します。白い素体での色の差(色相、鮮やかさ、明るさ)を、そのまま保ちます。

- `trim` から: `mat_outfit_ash`、`mat_outfit_slate`、`mat_outfit_steel`
- `glow` から: `mat_emissive_edge`(刃)、`mat_emissive_tube`(光る管)、`mat_emissive_holo`(ホログラム)、バイザーの目、頬と手への照り返し
- `skin` から: 素顔の線の色。黒と `#eef0f4` のうち、体の色との明るさの比が大きいほう。クマの口とサルの顔は `primary` に載るので、`primary` から選ぶ

粗さ、金属、発光の強さは変えません。`mat_visor_screen` と `mat_face_decal` は、配色で変わりません。

## 4 つの配色

どの動物も、同じ名前の配色を 4 つ持ちます。

| 名前 | 内容 |
| --- | --- |
| `vinyl` | 白いソフビと白い装備。初めの配色 |
| `natural` | 動物の毛の色 |
| `stealth` | 黒い体と黒い装備に、鮮やかな光 |
| `pastel` | 淡い色の体と白い装備 |

## 使い方

```js
viewer.setPalette('natural');            // 名前で選ぶ。動物を替えると、その動物の natural になる
viewer.setPalette({ glow: '#ff6bb5' });  // 一部だけ替える。動物を替えても残る
```

## 足すとき

1. 動物を足すときは、`palette.js` に 4 つの配色を書く
2. 部品に新しい材質を足すときは、`MATERIALS` に色を書く。ほかの色に合わせて変えるなら `[元の名前, 色]` にする
3. `npm run cyber` を実行し、`<名前>_palettes.png` を見る

次のどれかに当たると、検査は不合格になります。

- 頭があるのに、4 つの配色がそろっていない
- GLB に、表に無い材質がある。または、GLB の色が表と違う
- 知らない名前か、`#rrggbb` の小文字でない色がある
- 顔の線と体、光とバイザーの画面の明るさの比が 3 未満(WCAG 2.2 の 1.4.11 と同じ値)
- 同じ動物に、同じ配色が 2 つある

## 顔のプリントの絵

素顔の絵は、どの体の色でも同じ 1 枚を使います。`scripts/print-sheet.mjs` が、次の形にそろえます。

- 閉じた線の中(白目、ハイライト)は、白で塗る
- 線の縁は暗い紺 `#0c0c2e`、縁より内側は黒にする。暗い体では、紺の所だけを明るい色に替えるので、瞳は黒いまま残る
- 立体の鼻がある頭では、裏に隠れる鼻の絵を `nose` の色にする
- 立体の鼻の穴があるドラゴンでは、鼻の絵を透明にする

頭の GLB の `mesh_head` は、次の印(extras)を持ちます。読み込む側は、この印を見て絵と装備を合わせます。

| 印 | 意味 |
| --- | --- |
| `hidesEarUnit` | ヘッドセットの耳の箱を隠す |
| `hidesPrintNose` | プリントの鼻を透明にする |
| `paintedFace` | `snout` は口元、`mask` は顔全体が `primary`。線の色を `primary` から選ぶ |

## 装備の組

装備は 5 組あり、部品の名前と色は `demo/cyber/gear-sets.js` に書きます。組が持つ色(`outfit`、`trim`、`glow`、`signal`)は、配色が `vinyl` のときだけ動物の配色に重ねます。ほかの配色では使いません。画面の左右の目には、`glow` か `signal` を選べます。

装備の GLB は、次の印と節を持てます。

| 印か節 | 意味 |
| --- | --- |
| `occludesFaceDecal` | 付けている間は、顔のプリントを隠す |
| `replacesHand` | 付けている間は、手を手首の中へ縮める |
| `ear_unit` | 耳の箱の節。頭に `hidesEarUnit` があれば隠す |
| `float_unit` | 頭の上に浮く節。耳や角の上まで上げる |
| `tail_04` の `tip`、`floor` | 尻尾の先端の位置と、節の中心を床から上に保つ高さ。無ければ標準の尻尾の値を使う |
| `tail_04` の `lift`、`bend` | 気分で尻尾を持ち上げる量の倍率(負なら外へ開く)と、頭の側へ曲げてよい角度(ラジアン)。始めから上へ巻いている尻尾に使う |
| `swivel` | 腕を真横から動かしたときに、手首の装備を腕のまわりに回す角度と、外へ傾ける角度(度)。真横へ伸ばした姿勢では回さない |
