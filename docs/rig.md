# in-pals-rig-1

体、頭、部品が守る決まりです。`npm run validate` で調べます。名前は案です。

## 座標

- 1 単位は 1m。+Y が上、+Z が正面
- 骨とソケットに拡大の指定を付けない(`socket_head_top` を除く)

## 骨(18 本)

VRM の人型の名前を使います。基本の姿勢は T ポーズで、全部の骨の回転は 0 です。

```
hips
├ spine ─ chest ┬ head
│               ├ leftUpperArm ─ leftLowerArm ─ leftHand
│               └ rightUpperArm ─ rightLowerArm ─ rightHand
├ leftUpperLeg ─ leftLowerLeg ─ leftFoot ─ leftToes
└ rightUpperLeg ─ rightLowerLeg ─ rightFoot ─ rightToes
```

首、肩、指の骨はありません。

### 追加の骨(任意)

尻尾と耳は、18 本の下に足せます。名前は `tail_01`、`ear_L_01`、`ear_R_01` のように、付け根から番号を振ります。基本の姿勢の回転は 0 です。体のファイルの動きは 18 本だけを動かすので、追加の骨を動かすときは、体の側で動きを足します。

四足歩行はこの規格の対象外です。必要になったら別の規格(`in-pals-rig-quad-1` など)を作ります。

### 体型が違う体に動きを使うとき

回転はそのまま使えます。`hips` の移動は、基本の姿勢からの差に「腰の高さの比」を掛けます。手と体の接し方は体型で変わるので、めり込みは体ごとに見て確かめます。いまは体ごとに動きを書き出すので、この計算をするコードはまだありません。

## 体

- ソケットは `socket_head`(`head` の下)、`socket_back`(`chest` の下)、`socket_hand_L`(`leftHand` の下)、`socket_hand_R`(`rightHand` の下)
- 手に持つ物は、原点を握る位置にする
- 動きは体のファイルに入れる。名前は `idle`、`walk`、`run`、`cheer`、`jump`、`sit`、`spin`
- 体の色を変える材質は `mat_skin`。お腹の当て布は `mat_primary`
- 面は閉じる(穴を開けない)

## 頭

- 原点は首の付け根。ひな形 [head-template.glb](../registry/templates/head-template.glb) の原点に合わせて作る
- 大きさは幅 0.95m、高さ 0.85m、奥行 0.8m まで。原点より下は 0.05m まで
- 骨の重みは付けない
- 頭の色を変える材質は `mat_skin`。口まわりと耳の内側を別の色にするときは `mat_primary`
- `socket_head_top`、`socket_face_eyes`、`socket_face_mouth` を 1 つずつ置く
- `socket_head_top` の拡大率は、かぶる物をその頭に合わせる倍率。かぶる物は幅 0.76m の頭を基準に作る
- ファイルは 150KB まで

### 表情(任意)

| 名前 | 中身 |
|---|---|
| `eyes_open` | 開いた目をまとめるノード |
| `eye_L`、`eye_R` | `eyes_open` の下の、形を持たないノード。原点は目の中心。まばたきと視線に使う |
| `eyes_happy` | 笑った目。タップしたときに表示する |

## 材質

`mat_skin`、`mat_primary`、`mat_accent` は設定の色に置き換わります。ほかの `mat_*` はファイルの色のままです。

## 顔の部品と髪の色

- 顔の絵を持たない頭は、`socket_face`(位置は原点)を置く。顔の部品(`slot: face`)がそこに付く。顔は、同じ形の頭(今は動物の 3 種)で使い回せる
- 顔の部品は、開いた目を `eyes_open`、閉じた目を `eyes_closed`、笑った目を `eyes_happy` に分ける。`eye_L`、`eye_R` は瞳だけを持つ、形のないノードにする
- 顔の部品には、立体の顔と板の顔がある。設定の `face` で選ぶ
- 板の顔は、`decal_face` という名前の板 1 枚で作る。材質は `mat_face_decal`、画像は 1024x1024 に 16 の表情を 4x4 で並べる。板の UV は左上のマスだけを指し、表情は画像をずらして切り替える。順番は `avatar-config.ts` の `EXPRESSIONS`。視線の追従はない
- 板の顔は `npm run decal-face` で、頭の表面から作る。形の違う頭には、その頭に合わせて作り直す
- バイザーは `face_eyes` の部品にする。中が見えないものは、ノードの `extras` に `occludesFaceDecal: true` を入れると、下の顔を隠す。材質 `mat_emissive` に同じ並びの画像を貼ると、表情を映せる。顔を内蔵する頭(ロボ)の顔は隠さない
- 材質の `mat_hair` は `colors.hair`、`mat_shade` は体の色を少し濃くした色になる

