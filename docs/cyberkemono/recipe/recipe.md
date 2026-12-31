# Cyberkemono 12 体の作り方

ネコ、キツネ、イヌ、ウサギ、クマ、ネズミ、ヒツジ、シカ、ドラゴン、ライオン、ブタ、サルの 12 体を、三面図 1 枚ずつを寸法の元にして、Blender の Python だけで作りました。スカルプトも、3D 生成 AI も使っていません。この資料の数値とスクリプトで、同じものを作り直せます。

## 素体と装備は、9 つの部品に分かれている

体だけが骨で変形します。頭と装備は変形しない部品で、体に置いた「ソケット」という目印に付けます。このため、装備を外しても体に穴は開かず、同じ骨組みの別の動物へ付け替えられます。

| 部品 | 付ける場所 | 三角形 | 容量 | 中身 |
|---|---|---|---|---|
| 体 | (土台) | 14,014 | 136 KB | 骨 18 本、動き 7 つ、ソケット 5 つ |
| 頭 | 首 | 15,658 | 83 KB | 耳、鼻、口元。ソケット 4 つ |
| 顔のプリント | 頭の表面 | 2,710 | 215 KB | 透明の板 1 枚と、16 種の絵 |
| バイザー | 目の前 | 3,668 | 49 KB | 枠、画面、光る線 |
| ヘッドセット | 頭頂 | 4,892 | 42 KB | 耳当て、アンテナ、マイク、帯 |
| バックパック | 背中 | 4,960 | 43 KB | 噴射口 2 つ、肩ひも |
| 尻尾 | 腰 | 3,580 | 49 KB | 付け根と 4 節 |
| ホログラム | 左手 | 2,380 | 22 KB | 手首の板、投影機 |
| ブレード | 右手 | 1,436 | 16 KB | 手首の板、刃 |
| 合計 |  | 53,298 | 659 KB |  |

### 工程

1. **寸法を取る** 三面図の 467 px を 1 m、足裏の y=972 px を高さ 0 とする。首の付け根が、骨組みの決まりの 0.869 m と合う縮尺。
2. **形を作る** Blender 5.3 をコマンドで動かす。約 15 秒で全部品を作り直す。
3. **圧縮する** glTF に書き出し、meshopt で圧縮する。体には、既存の素体の動き 7 つを移す。
4. **検査する** 骨の名前、体の穴、頭の大きさと容量を機械で調べる。
5. **見比べる** 三面図と同じ画角で撮り、上下に並べて差を直す。

## 12 体の違いは、頭だけで作る

体、装備、頭の丸み、首の位置は 12 体で共通です。動物ごとに変えたのは、口元、頬、耳、角や毛の形と、プリントの板の高さだけです。数値は `scripts/blender/cyber_animals.py` の表にあり、`cyber_cat.py` がその表を読んで頭だけを作ります。

| 頭 | 幅 × 高さ × 奥行(m) | 三角形 | 容量 | 板の高さ | 形の違い |
| --- | --- | --- | --- | --- | --- |
| ネコ | 0.86 × 0.84 × 0.79 | 15,658 | 83 KB | 基準 | 三角の耳。口元に「ω」の段差 |
| キツネ | 0.96 × 0.90 × 0.86 | 15,930 | 81 KB | 20 mm 下 | 高く尖った耳、前へ出た口元、立体の鼻、頬の毛が左右 3 房ずつ |
| イヌ | 1.10 × 0.74 × 0.84 | 15,396 | 76 KB | 2 mm 上 | 頭頂から外へ折れて垂れる耳、丸い口元、立体の鼻 |
| ウサギ | 0.84 × 1.10 × 0.78 | 15,446 | 68 KB | 3 mm 上 | 長い耳、低い口元 |
| クマ | 0.90 × 0.79 × 0.81 | 15,150 | 70 KB | 18 mm 下 | 丸い耳、玉の口元、立体の鼻 |
| ネズミ | 1.22 × 0.88 × 0.81 | 15,572 | 72 KB | 6 mm 下 | 大きな丸い耳、小さな鼻 |
| ヒツジ | 1.24 × 0.88 × 0.82 | 15,879 | 93 KB | 2 mm 上 | 玉を並べた毛、筋のある巻いた角、横へ出る耳 |
| シカ | 1.23 × 0.97 × 0.83 | 15,350 | 74 KB | 2 mm 上 | 枝が 1 本ずつある角、横へ出る耳、立体の鼻 |
| ドラゴン | 1.02 × 0.87 × 0.89 | 14,899 | 82 KB | 10 mm 下 | 角 2 本、頭の中央のとげ、頬のひれ、鼻の穴 |
| ライオン | 1.05 × 0.90 × 0.88 | 15,785 | 117 KB | 3 mm 上 | 房を重ねたたてがみ、丸い耳、玉の口元 |
| ブタ | 0.94 × 0.80 × 0.82 | 14,299 | 64 KB | 49 mm 下 | 前へ折れた耳、平らな鼻と穴 |
| サル | 1.21 × 0.74 × 0.78 | 15,434 | 81 KB | 4 mm 下 | 横の丸い耳、一段くぼんだ顔の面 |

### 形の作り方の違い

| 場所 | 作り方 |
| --- | --- |
| 口元 | 横顔の線から頭の丸みを引いた差を、口元の出にする。キツネは口元が最も前へ出る |
| キツネの毛 | 先が細い楕円の塊を 1 房ずつ置き、頭と 1 枚の面にまとめる。先端の半径は約 9 mm |
| イヌの耳 | 高さごとに、前の端、後ろの端、内の端、外の端、厚みを決め、断面を積む。根元だけを頭とつなぎ、その下は頭の面から 13 mm 離す |
| キツネとイヌの鼻 | 立体の丸い鼻を、頭の面から盛り上げて付ける。出はキツネ 17 mm、イヌ 28 mm。プリントの鼻は、この裏に隠れる |
| ウサギの耳 | ネコと同じ、外側と内側の 2 本の線から作る。線の点だけを替える |
| クマとライオンの口元 | 楕円の玉を頭と 1 枚の面にまとめる。クマは、玉の範囲を腹と同じ色で塗る |
| ブタの耳 | 耳の面を、折り目の線で前へ曲げる |
| 角、とげ、ひれ | 中心の線の点ごとに太さを決めた管。ヒツジの角には、筋を 1 周ずつ付ける。色は `accent` |
| ヒツジの毛とライオンのたてがみ | 頭より少し大きい殻をかぶせ、顔の側を切り取る。その上に、ヒツジは玉、ライオンは先の細い房を並べる |
| サルの顔 | 顔の面を縁の線の内側だけくぼませ、線で面を切って、腹と同じ色で塗る |

### 装備の合わせ方

バイザーとヘッドセットは、12 体で同じ部品を使います。耳当てに当たる毛、耳、角、ひれは、変形 `headset_fit` で、ヘッドセットを付けている間だけ避けます。キツネは毛を耳当ての下へ寄せ、イヌは耳を耳当ての外側へかぶせます。キツネの口の絵は、口元があごへ早く回り込むので、鼻より下の縦を 0.8 倍に縮めています。耳の前の箱は、耳の付け根に埋まる頭では隠します。

## 野暮ったさの原因は、面の作り方だった

最初の版も、大きさと位置は見本と合っていました。それでも「芋くさい」「無機質」と見えたのは、次の 11 個が違っていたからです。ここから尻尾の節までは、最初に作ったネコの数値で説明します。

| 場所 | 最初の版 | 今の版 |
|---|---|---|
| 輪郭 | 点をなめらかな曲線でつないだ | 直線の多角形にし、角だけを 12 mm 丸めた |
| 輪郭の取り方 | 目で見て数値を決めた | 見本を 2.5〜4 倍に拡大し、角の画素をそのまま座標に変えた |
| 面取り | 面の向きを一様にならし、平らな面まで丸く見えた | 1 段の面取りに、広い面の向きを優先する法線を付けた。平らな面と細い光に分かれる |
| 重なり | 板 1 枚 | 台、板、差し込み、光の 3〜4 段 |
| 光 | 太く、一様に明るい輪 | 幅 3〜7 mm の短い線。輪は 3 つの弧に分けた |
| 頭の輪郭 | 球を変形する式 1 つで近似した | 装備なしの三面図から、23 の高さで横幅、前、後ろの出を測ってつないだ。頬が張り、上がすぼまる |
| 鼻と口 | 球を 2 つと、小さな三角を足した | 足さずに、1 枚の面を押し引きした。鼻先から口元、あごまで 1 本の線でつながる |
| 耳 | 前だけ浅くくぼませた | 縁の線を 2 本引き、内と外の膨らみをつないだ殻にした。付け根は頭になじませた |
| 耳の箱 | 正面を向いた箱で、横からは側面しか見えなかった | 窓を外へ 22 度向けた。横からも、上面、窓、側面の 3 面が見える |
| バックパック | まっすぐ立つ箱を並べた | 体側と外側で、輪郭も傾きも違う箱にした。横の見本の線 2 本ずつを、そのまま傾きに使う |
| 顔のプリント | 平らなシールとして貼り、目が 55 mm、くぼみの下にずれていた | 鼻、口、目を分けて置き直し、立体の起伏に重ねた。口の形が違う表情では、顔の面も変える |

## 素体は、断面を積んで 1 枚の面にまとめる

形を重ねたあと、細かい格子に置き換えて 1 枚の閉じた面にします(ボクセルリメッシュ)。続けて表面をならし、三角形を減らします。単位はメートル、+Z が上、−Y が正面、+X がキャラの左です。

### 頭の輪郭

装備なしの三面図で測った値です(px、1 m = 467 px)。高さは画像の上からの位置で、実際の高さは (997 − y) / 467 m です。上から見た断面は、指数 2.25 の少し四角い楕円にします。口元の出は、この表に含めません。

| 高さ y | 横の半幅 | 前 | 後ろ |
|---|---|---|---|
| 250 | 0 | 0 | 0 |
| 252.5 | 34 | -28 | 34 |
| 258 | 62 | -48 | 60 |
| 268 | 88 | -73 | 84 |
| 283 | 114 | -99 | 111 |
| 300 | 135 | -119 | 132 |
| 320 | 153 | -136 | 148 |
| 340 | 167 | -147 | 159 |
| 360 | 178 | -156 | 167 |
| 380 | 185 | -162 | 173 |
| 400 | 189 | -165 | 178 |
| 420 | 192.5 | -166 | 180 |
| 440 | 195.5 | -166 | 179.5 |
| 460 | 197 | -165 | 177 |
| 480 | 196 | -162 | 172 |
| 500 | 191.5 | -158 | 165 |
| 520 | 182 | -156 | 154 |
| 540 | 167 | -154 | 138 |
| 560 | 145 | -145 | 115 |
| 576 | 119 | -130 | 90 |
| 587 | 88 | -107 | 62 |
| 593 | 48 | -64 | 32 |
| 595 | 0 | 0 | 0 |

### 口元と鼻

なめらかにした面の点を、正面へ動かします。S は 0 から 1 へなめらかに上がる関数、a は |x| です(m)。

```
口元全体  M(z) * exp(-(a/0.118)^2)
          M は高さごとの出。最大 23 px
目のくぼみ -0.021 * exp(-((a-0.172)/0.078)^2
                 -((z-1.190)/0.072)^2)
口の線    t = (a - 0.057) / 0.057
          L = 0.984 + (t<0 ? 0.026 : 0.036) * t^2
口の膨らみ +0.0155 * (1-(a/0.124)^2)^0.7
          * S(-0.009, 0.016, z - L)
          * (1 - S(1.030, 1.095, z))
鼻の下の溝 -0.005 * exp(-(x/0.0085)^2)
鼻        +0.014 * 角の丸い逆三角形
```

口の線の下で面が急に下がるので、影が「ω」の形に出ます。線を彫る必要はありません。

### 後の処理

|  | 頭 | 体 |
|---|---|---|
| 格子の細かさ | 4.2 mm | 6 mm |
| 全体をならす回数(強さ 0.5) | 9 | 22 |
| つなぎ目だけを追加でならす回数 | 45(耳の付け根) | 110(脚の付け根) |
| 三角形の目標 | 15,000 | 13,200 |

三角形を減らすとき、鼻と口のまわりは細かいまま残します。足裏は高さ 0 で平らにします。くぼみの陰は、各頂点から 72 方向へ 0.22 m まで線を飛ばして求め、頂点の色に焼き込みます。

### 耳の縁

外側の線と開口の線を、同じ 12 点で引きます(正面の px。x は顔の中心から)。2 本を、向き (0.52, −0.854, 0.02) の傾いた面に置き、外側は 245 mm、内側は 125 mm 後ろへ膨らませて殻にします。外側は、膨らみの式 sin(a) を 1.3 乗し、縁の近くを薄くして、付け根へ反る線にします。開口の内側だけは、線に沿って面を切り、mat_primary に分けます。

| 点 | 外 x | 外 y | 開口 x | 開口 y |
|---|---|---|---|---|
| 1 | 172 | 200 | 176 | 219 |
| 2 | 194 | 220 | 185 | 236 |
| 3 | 202 | 262 | 188 | 268 |
| 4 | 202 | 305 | 187 | 305 |
| 5 | 196 | 345 | 182 | 334 |
| 6 | 178 | 380 | 170 | 352 |
| 7 | 146 | 358 | 146 | 332 |
| 8 | 112 | 306 | 120 | 300 |
| 9 | 80 | 268 | 102 | 280 |
| 10 | 98 | 239 | 116 | 258 |
| 11 | 130 | 212 | 142 | 234 |
| 12 | 154 | 202 | 162 | 219 |

### 胴と脚の断面

| 胴の高さ | 横半径 | 中心 y | 前後半径 |
|---|---|---|---|
| 0.888 | 0.120 | 0.010 | 0.095 |
| 0.866 | 0.176 | 0.008 | 0.126 |
| 0.800 | 0.198 | 0.000 | 0.160 |
| 0.710 | 0.230 | -0.004 | 0.197 |
| 0.600 | 0.264 | -0.005 | 0.224 |
| 0.500 | 0.287 | -0.003 | 0.243 |
| 0.410 | 0.293 | 0.000 | 0.240 |
| 0.330 | 0.279 | 0.002 | 0.222 |
| 0.270 | 0.200 | 0.005 | 0.150 |
| 0.236 | 0.100 | 0.010 | 0.080 |

| 脚の高さ | 中心 x | 横半径 | 中心 y | 前後半径 |
|---|---|---|---|---|
| 0.480 | 0.125 | 0.070 | 0.000 | 0.090 |
| 0.420 | 0.138 | 0.126 | 0.000 | 0.168 |
| 0.320 | 0.147 | 0.128 | 0.008 | 0.172 |
| 0.240 | 0.148 | 0.120 | 0.014 | 0.148 |
| 0.150 | 0.150 | 0.105 | 0.024 | 0.124 |
| 0.060 | 0.152 | 0.104 | 0.018 | 0.124 |
| 0.004 | 0.152 | 0.097 | 0.015 | 0.114 |

### 腕、手足

楕円体をいくつか包む形(凸包)で作ります。値は中心(x, y, z)と半径です。片側だけ書いています。

| 場所 | 中心 | 半径 |
|---|---|---|
| 腕(3 つを包む) | 0.16, 0, 0.772 → 0.34, 0, 0.777 → 0.50, 0, 0.778 | 0.070, 0.085, 0.088 → 0.070, 0.084, 0.084 → 0.050, 0.074, 0.073 |
| 手のひら | 0.50, 0, 0.778 → 0.60, 0, 0.782 | 0.050, 0.074, 0.070 → 0.060, 0.075, 0.056 |
| 指 3 本 | 0.60, y, 0.782 → 0.664(中指 0.676), y, 0.776(y = −0.052, 0, 0.052) | 0.050, 0.030, 0.045 → 0.030, 0.029, 0.036 |
| 親指 | 0.53, −0.045, 0.745 → 0.585, −0.072, 0.722 | 0.036 → 0.032 |
| 足の指 3 本 | 0.152 + d, −0.040, 0.052 → 0.152 + d, −0.108(中央 −0.118), 0.050(d = −0.062, 0, 0.062) | 0.038, 0.060, 0.054 → 0.036, 0.032, 0.048 |

腹の色分けは、体の表面から 6 mm 浮かせた薄い板です。中心の高さ 0.545 m、縦の半径 0.228 m、横の半径 0.190 m で、上へいくほど 10% 細くします。

## 装備は、見本の角をなぞって厚みを付ける

拡大した見本の画素を、次の式でメートルに直します。輪郭を手で写し取るだけなので、形を直すときも画素の値を変えれば済みます。

| 見る向き | 切り出し(左上) | 倍率 | 画素から座標へ |
|---|---|---|---|
| 横顔 | 800, 155 | 3 | y = (px − 615) / 1401、z = (2451 − py) / 1401 |
| 正面 | 165, 155 | 2.5 | x = (px − 600) / 1167.5、z = (2042.5 − py) / 1167.5 |
| 背中 | 1430, 540 | 3 | x = (495 − px) / 1401、z = (1296 − py) / 1401 |
| 背中の細部 | 1460, 540 | 5 | x = (675 − px) / 2335、z = (2160 − py) / 2335 |
| 横の全体 | 0, 0 | 1 | y = (px − 1005) / 467、z = (972 − py) / 467 |
| 手首 | 30, 505 | 4 | x = (px − 1500) / 1868、z = (1868 − py) / 1868 |

### 形を作る 5 つの道具

- **板**: 輪郭に厚みを付け、4〜7 mm の面取りをする。上の面を 84〜96% に縮めると、斜めの側面ができる
- **傾いた箱**: バックパック用。体側と外側の輪郭を同じ数の点で書き、それぞれを別の傾きの面に置いてつなぐ
- **回転体**: 耳当て、噴射口、尻尾の関節。半径と高さの列を回す
- **帯**: 断面を線に沿わせる。ひも、マイクの腕、光る線
- **曲面の板**: バイザー専用。下の曲面に沿わせる

### バイザーの曲面

u は曲面に沿った横の長さ、z は高さです。

```
k = 1 - 3 * (z - 1.215)^2
x =  0.418 * k * sin(u / 0.415)
y = -0.412 * k * cos(u / 0.415)
```

輪郭を正面から見た x で補間すると、側面で線が波打ちました。u で補間すると直線になります。

### バイザーの枠

外と内の輪郭を同じ数の点で作り、その間を断面でつなぎます。表は (u, z) の右半分です。

| 点 | 外 u | 外 z | 内 u | 内 z |
|---|---|---|---|---|
| 1 | 0.000 | 1.386 | 0.000 | 1.343 |
| 2 | 0.105 | 1.386 | 0.101 | 1.343 |
| 3 | 0.233 | 1.378 | 0.212 | 1.340 |
| 4 | 0.518 | 1.337 | 0.455 | 1.318 |
| 5 | 0.546 | 1.306 | 0.470 | 1.296 |
| 6 | 0.528 | 1.166 | 0.466 | 1.188 |
| 7 | 0.489 | 1.114 | 0.436 | 1.143 |
| 8 | 0.277 | 1.042 | 0.281 | 1.078 |
| 9 | 0.200 | 1.045 | 0.205 | 1.082 |
| 10 | 0.060 | 1.118 | 0.066 | 1.143 |
| 11 | 0.000 | 1.123 | 0.000 | 1.148 |

断面は、外からの割合と曲面からの高さで、(4%, −22 mm)、(0%, 11)、(10%, 22)、(55%, 25)、(90%, 15)、(100%, 3) の 6 点です。

### 部品ごとの要点

- **ヘッドセット**: 耳当ての中心は (0.394, 0.048, 1.193)。外の輪の半径 128.5 mm、白い輪 104.5 mm、中の円盤 77.5 mm。頭の帯は、頭の丸みの式に沿わせます。マイクはキャラの左だけです。
- **バックパック**: 奥行きは、横の画像の 2 点を通る直線で決めます。羽の体側は (1090, 585)-(1107, 710)、外側は (1135, 590)-(1157, 665)、中央の板の外側は (1155, 597)-(1176, 662) です。光る管は、羽の横の面に作った溝へ両端を差し込み、34 mm ふくらませます。
- **肩ひも**: 肩の上は中心から、脇の下は真横から、体の表面へ線を当てて 36 点を求めます。脇の下の輪は、中心 (y 0.026, z 0.732)、横 158 mm、縦 144 mm の楕円です。ならしては表面へ戻す処理を 3 回します。留め具 3 つは、横の画像の位置に最も近い点へ付けます。
- **手首の装備**: 半径 90 mm の円筒に沿う鞍形の板を、下の暗い板より 8 mm 小さく重ねます。左がホログラム、右がブレードです。

## 元の色は白、灰色 4 段、水色、橙色に絞る

画像は使わず、すべて単色の材質です。例外は、素体の顔のプリントと、目を動かせない環境のために入れた、笑った目の静止画 1 枚です。

| 名前 | 色 | 粗さ | 金属 | 発光 | 使う場所 |
|---|---|---|---|---|---|
| `mat_skin` | #f3f2f1 | 0.58 | 0 | 0 | 体、頭 |
| `mat_primary` | #e0dfde | 0.66 | 0 | 0 | 腹、耳の内側 |
| `mat_outfit_primary` | #dfe2e6 | 0.34 | 0 | 0 | 白い外板 |
| `mat_outfit_accent` | #4c5058 | 0.5 | 0.08 | 0 | ひも、台、くぼみ |
| `mat_outfit_slate` | #7b838f | 0.38 | 0.35 | 0 | 枠、関節 |
| `mat_outfit_ash` | #74777c | 0.46 | 0.12 | 0 | 耳の箱、留め具、バックパックのふた |
| `mat_outfit_steel` | #b3b9c1 | 0.3 | 0.55 | 0 | ねじ、噴射口、留め金 |
| `mat_visor_screen` | #0b1220 | 0.24 | 0 | 目の式 | バイザーの画面 |
| `mat_emissive` | #58d3e2 | 0.35 | 0 | 0.8 | 光る線 |
| `mat_emissive_edge` | #8ff1f8 | 0.3 | 0 | 0.55 | 刃 |
| `mat_emissive_tube` | #4fb9c9 | 0.22 | 0 | 0.28 | 光る管 |
| `mat_emissive_amber` | #ffb84a | 0.4 | 0 | 0.9 | バイザーとマイクの橙色 |
| `mat_emissive_holo` | #7feaf5 | 0.4 | 0 | 0.35 | ホログラム。不透明度 26% |

ファイルの中の材質は、色替えのために名前で分けたままにします。表示するときに、部品ごとに 1 つの面へまとめ、くぼみの陰、粗さ、金属、発光の強さと、材質の番号を頂点に持たせます。色は、番号で配色の表から読みます。描画は 60 回から 13 回に減り、三角形の数は変わりません。画面、顔のプリント、ホログラムはまとめません。

表示側は、部屋の映り込みの明るさ 0.54、主な光 0.8(左上の前)、後ろの光 1.05(右の奥)です。頬と手に落ちる光は、配色の光と同じ色で、強さ 0.05、届く距離 0.6 m の点光源 3 つで作っています。

## 配色は 8 つの名前で書き、12 体に 4 つずつ用意した

色は 1 つの表を書き換えるだけで替わります。面をまとめ直さず、描画は 13 回のままで、切り替えは手元の PC で約 0.03 ミリ秒でした。GLB と画像は増えません。

| 名前 | 塗る所 |
|---|---|
| `skin` | 体、頭 |
| `primary` | 腹、耳の内側、クマの口元、ヒツジの毛、サルの顔 |
| `accent` | 角、とげ、ひれ、たてがみ |
| `nose` | 立体の鼻 |
| `outfit` | 装備の外板 |
| `trim` | ひも、台、くぼみ |
| `glow` | 光る線、バイザーの目 |
| `signal` | 差し色の光 |

| 配色 | 内容 |
|---|---|
| `vinyl` | 白いソフビと白い装備。初めの配色 |
| `natural` | 動物の毛の色 |
| `stealth` | 黒い体と黒い装備に、鮮やかな光 |
| `pastel` | 淡い色の体と白い装備 |

### 計算で決まる色

`trim` から灰色 3 段を、`glow` から刃、光る管、ホログラム、バイザーの目、頬への照り返しを計算します。白い素体での色の差を、そのまま保ちます。素顔の線は、黒と #eef0f4 のうち、線が載る面との明るさの比が大きいほうを選びます。黒い体では線の縁だけを明るくするので、瞳は黒いまま残ります。

### 検査

`npm run cyber:palette` は、12 体に 4 つの配色がそろっているか、部品に表の無い材質が混ざっていないか、線と光の明るさの比が 3 以上あるかを調べます。今の最小は 4.40 です。

## 骨は 18 本、基本の姿勢では回転を持たない

T ポーズですべての骨の回転を 0 にそろえています。そのため、同じ骨組みの体なら、動きのデータをそのまま移せます。座標は glTF の向き(+Y が上、+Z が正面)で、左右は x の符号が逆になるだけです。

| 骨 | x | y | z |
|---|---|---|---|
| hips | 0.0000 | 0.2840 | 0.0000 |
| spine | 0.0000 | 0.4183 | 0.0000 |
| chest | 0.0000 | 0.6808 | 0.0000 |
| head | 0.0000 | 0.8690 | 0.0000 |
| UpperArm(左右) | 0.1484 | 0.7747 | 0.0000 |
| LowerArm | 0.3175 | 0.7747 | -0.0097 |
| Hand | 0.4992 | 0.7747 | 0.0000 |
| UpperLeg | 0.1197 | 0.3635 | 0.0000 |
| LowerLeg | 0.1197 | 0.2046 | 0.0055 |
| Foot | 0.1197 | 0.1017 | -0.0130 |
| Toes | 0.1197 | 0.0182 | 0.0675 |

| ソケット | x | y | z |
|---|---|---|---|
| head | 0.0000 | 0.8690 | 0.0000 |
| head_top | 0.0000 | 1.4567 | 0.0000 |
| face | 0.0000 | 0.8690 | 0.0000 |
| face_eyes | 0.0000 | 1.1427 | 0.3700 |
| face_mouth | 0.0000 | 1.0527 | 0.3700 |
| back | 0.0000 | 0.6808 | -0.2170 |
| tail | 0.0000 | 0.3100 | -0.1400 |
| hand_L | 0.5622 | 0.7747 | 0.0070 |
| hand_R | -0.5622 | 0.7747 | 0.0070 |

### 骨の重み

骨からの距離ではなく、体の位置で決めます。境目は、次の範囲でなめらかに混ぜます。

| 境目 | 混ぜる範囲 |
|---|---|
| 胸と上腕 | x 0.13〜0.23 m(高さ 0.60〜0.70 m より上だけ) |
| 上腕と前腕 | x 0.27〜0.365 m |
| 前腕と手 | x 0.46〜0.54 m |
| 胴と太もも | 高さ 0.24〜0.42 m |
| 太ももとすね | 高さ 0.16〜0.25 m |
| すねと足 | 高さ 0.07〜0.13 m |
| 腰と背骨 | 高さ 0.33〜0.48 m |
| 背骨と胸 | 高さ 0.55〜0.72 m |

動きは待機、歩く、走る、喜ぶ、跳ぶ、座る、回るの 7 つです。KayKit の Knight(CC0)の動きを、この骨組みに直したものを使っています。体型が違って足やお尻が床へ沈むので、1 コマごとに体のいちばん低い点を求め、沈んだ分だけ腰を上げています(歩くと座るで最大 39 mm、走るで 20 mm)。

## 表情は、素体とバイザーに 16 種ずつある

2 つは同じ名前と順番です。1 つの指示で両方が変わり、バイザーを付けている間は、素体のプリントを隠します。

左上から順に、ふつう、まばたき、喜ぶ、怒る / 悲しい、驚く、ウインク、眠い / 得意げ、困る、好き、目が回る / エラー、読み込み中、話す(大)、話す(小)です。

### 素体のプリント

- 表情シートから地の灰色を抜き、線の濃さを透明度に変える。舌と涙は色のまま残し、白目とハイライトは白で塗る
- 16 マスを、鼻の位置でそろえて切り出す。表情を替えても、鼻が動かない
- 頭の表面へ正面から線を当て、8 mm 浮かせた 0.594 m 四方の板に貼る
- 絵の位置をずらして切り替える。替える前に、まばたきを 0.1 秒はさみ、口の面は 1 秒あたり 18 の速さで目標へ近づける。口が「ω」でない表情では、目だけを閉じる

### バイザーの点

- 14 mm 間隔、64 × 17 の点。明るさを毎フレーム計算し、シェーダーは点を描くだけ
- 表情シートの点を写した表を持つ。渦、読み込み中の輪、声の波形は、式で動かし続ける
- 表情が変わるときは、輪郭までの距離を 0.34 秒かけて混ぜる。丸い目が、間の形を通ってハートになる
- 点は速くつき、残像を引いて消える。消える速さは、点ごとに少し違う

### プリントと起伏の合わせ方

シートの絵は平らな顔の配置なので、そのまま貼ると立体の鼻、口、目のくぼみからずれます。次の 3 つで重ねました。

1. **絵を分けて置き直す** つながった形ごとに、鼻と口、目に分ける。鼻と口は、鼻を中心に 1.15 倍。口の線の下端が、立体の段差に重なる。目は 22 mm 上げる。
2. **くぼみを合わせる** 立体の目のくぼみを 32 mm 下げ、高さ 1.190 m にする。目の絵の中心とそろう。
3. **口の面を変える** 「ω」の段差は、怒る口や驚く口と合わない。段差を平らにした形を、変形(モーフ)として頭と板の両方に入れる。使うのは、ふつう、まばたき、喜ぶ、ウインク以外の 12 種で、約 0.1 秒で切り替わる。

```
段差のある面  +0.0155 * (1-(a/0.124)^2)^0.7 * S(-0.009, 0.016, z - L)
平らな面      +0.0155 * 0.7 * exp(-(a/0.080)^2) * S(0.920, 1.050, z)
どちらも      * (1 - S(1.030, 1.095, z))
```

バイザーを付けている間は、いつも段差のある面を使います。

### バイザーの目の動き

- **まばたき**: 1.8〜5.4 秒おき。22% の確率で 2 回続ける
- **視線**: 0.6〜2.8 秒おきに素早く移り、点の並びに合う所で止まる。カーソルがあれば、それを見る
- **伸び縮み**: 表情が変わる瞬間に、少しふくらんで戻る(ばねの強さ 230、止まりやすさ 13)
- **表情ごとの動き**: 好きは鼓動、悲しいは小さな震え、眠いはうとうと、困るとエラーは行のずれ

## 尻尾は、4 つの関節がばねで遅れてついてくる

付け根と 4 つの節を親子でつなぎ、関節ごとに左右と上下の角度を計算します。自分で揺れる波と、体が動いたときに取り残される分を足します。

- **柔らかさ**: ばねの強さは根元 74 から先 34、止まりやすさは 9.5 から 5.3。先ほど柔らかく、長く揺れる
- **波**: 1 節ごとに 0.78 ラジアン遅らせる。根元から先へ波が伝わる
- **遅れ**: 付け根が回った分の 42%(先の節ほど 10 ポイントずつ減らす)を逆向きに足す。付け根の加速も加える
- **限度**: 1 関節 0.62 ラジアン(約 36 度)まで
- **床**: 節が床より下へ向かうと、付け根の側から順に後ろへ寝かせ、節の中心を床から 46 mm 以上に保つ。座ると腰が後ろへ倒れ、尻尾が真下を向くため

| 気分 | 左右の幅 | 上下の幅 | 速さ | 上げ具合 |
|---|---|---|---|---|
| ふつう | 0.20 | 0.07 | 1.7 | 0 |
| うれしい | 0.34 | 0.10 | 5.2 | 0.16 |
| 警戒 | 0.07 | 0.05 | 2.6 | 0.26 |
| 眠い | 0.09 | 0.03 | 0.9 | −0.06 |

### 基本の姿勢での関節の位置(Blender の座標)

付け根 (0, 0.232, 0.415)、関節 1 (0, 0.290, 0.415)、2 (−0.026, 0.381, 0.293)、3 (−0.086, 0.460, 0.193)、4 (−0.203, 0.589, 0.161)、先 (−0.320, 0.690, 0.178)

## 頭と体は、自動の検査に合格している

### 機械で調べたこと

- 骨 18 本の名前、親子、回転 0
- 体の面に穴がないこと
- 動き 7 つと、ソケットがあること
- 頭 12 個が幅 1.25、高さ 1.12、奥行 0.90 m、150,000 バイト以内(大きな耳、角、たてがみが入るように、Cyberkemono の頭だけ上限を上げた)

検査は `npm run cyber` で、作り直しと一緒に動きます。上のほかに、装備の三角形(5,000 以内)と、体と頭の合計(30,000 以内。今は最大 29,944)を調べます。動き 7 つでは、体と尻尾が床より 10 mm 以上、下へ出ないことも確かめます。見本との輪郭の差は、数値と画像で出します。

### わかっている弱点

- ネコの耳の先が、見本より約 5 px(1 cm)低い。上限を上げる前の形のまま
- 陰は「ω」の面で焼き込んだので、口を平らにした表情にも同じ陰が残る
- 素体のプリントは、細い線を見せるために絵が大きく、部品の中で最も重い
- バイザーの表情のうち、読み込み中の輪は、シートの扇形でなく丸い点で描いている
- 肩ひもは胸に固定なので、腕を大きく動かすと体からずれる
- 見本の横の絵にある、胸の前へ回るひもは作っていない。正面の絵には無く、2 枚の絵が食い違っている
- 目と尻尾の動きは three.js のコード。ほかのエンジンでは書き直しが要る
- UV 展開をしていないので、模様や汚れの画像はまだ貼れない
- イヌの鼻の上端は、バイザーを付けると枠の下に隠れる
- 手を振る動き(wave)は、決まりの動きに入っているが、まだ作っていない
- イヌの耳は、見本より片側で最大 5 px(1 cm)狭い。前の上限 1.10 m に合わせた形のまま。背中側の折り目も浅い
- ウサギはヘッドセットの箱が耳の中に入らず、耳の外側の付け根に付く
- ライオンのたてがみは、房の並びと向きが見本と細かく違う。横の輪郭の差は平均 12 px で、12 体の中で最も大きい
- ドラゴンのひれは、見本では 1 枚の膜の先が分かれている。今は、とげを 3 本ずつ並べている

## メンターの回答と対応

| 項目 | 対応 |
|---|---|
| 耳の後ろの線 | 膨らみの式を 1.3 乗し、耳全体を 15 mm 後ろへ動かした。先端を除き、前の線は見本と 3 px 以内、後ろの線は 11 px 以内 |
| 口元からあご | 見本の横顔に、くぼみは無かった。代わりに、あごが最大 21 px(45 mm)引っ込んでいたので前へ出し、見本と 3 px 以内にした |
| 面の張り直し | しない。自動で作った面のまま使う |
| 遠目の細部 | 残す。4 つの大きさで隣の角度との差を測ると、大きく変わる点は 120 px で 0.53%、1000 px で 1.11% と、小さいほうが少なかった |
| 表情の切り替わり | まばたきを 0.07 秒から 0.1 秒に、口の面の速さを 30 から 18 にした |
| 口の作り方 | 今の方法を続ける。口の開く立体は作らない |
| 描画の回数 | 読み込んだあとに面をまとめ、60 回から 13 回に減らした |
| 材質の名前 | 仕様書と部品は mat_skin と mat_primary でそろっていた。抜けていた耳の内側を mat_primary に分けた |
| モデルの配り方 | このページは JSON 1 つのまま。圧縮して送ると、GLB のままとの差は約 8%。本番の配り方は、部品を登録するときに決める |

## 次に見てほしいところ

1. キツネの頬の毛、イヌの耳、ヒツジの角などは、ヘッドセットを付けると形が変わります。この見え方でよいですか。
2. 48 の配色のうち、色を直したいものはありますか。特に、黒い体の素顔(線の縁だけを明るくした)の見え方を見てください。

## 全部の値は、スクリプトにある

上の表に載せていない細かい部品の寸法も、すべてここに入っています。リポジトリの直下で、次の順に実行します。

```
# 次の 1 行で、作り直し、検査、撮影、見本との比較まで終わる(npm install のあと)
npm run cyber

# 中で動いているコマンド
blender -b -P scripts/blender/cyber_cat.py -- build/cyber/glb
node scripts/print-sheet.mjs assets/source/faces/print.jpg build/cyber/print_sheet.png
node scripts/decal-face.mjs build/cyber/glb/head_cyber_cat_01.glb demo/public/drafts/cyber/face_print_cat_01.glb build/cyber/print_sheet.png 0.594 -0.0495
# ほかの 11 体。頭と、プリントの板だけを作る。板の数値は、頭と一緒に書き出す JSON の値
blender -b -P scripts/blender/cyber_cat.py -- build/cyber/glb fox
blender -b -P scripts/blender/cyber_cat.py -- build/cyber/glb dog
blender -b -P scripts/blender/cyber_cat.py -- build/cyber/glb rabbit
node scripts/decal-face.mjs build/cyber/glb/head_cyber_fox_01.glb demo/public/drafts/cyber/face_print_fox_01.glb build/cyber/print_sheet.png 0.594 -0.0695 0.8
node scripts/decal-face.mjs build/cyber/glb/head_cyber_dog_01.glb demo/public/drafts/cyber/face_print_dog_01.glb build/cyber/print_sheet.png 0.594 -0.0475
node scripts/decal-face.mjs build/cyber/glb/head_cyber_rabbit_01.glb demo/public/drafts/cyber/face_print_rabbit_01.glb build/cyber/print_sheet.png 0.594 -0.0465
# 12 体をまとめて圧縮し、検査する
node scripts/cyber-pack.mjs build/cyber/glb demo/public/drafts/cyber
node scripts/validate.mjs --body demo/public/drafts/cyber/body_cyber_cat_01.glb
node scripts/validate.mjs demo/public/drafts/cyber/head_cyber_cat_01.glb   # ほかの頭も同じ
```

## スクリプトの全文

### 形を作るスクリプト

`scripts/blender/cyber_cat.py`

```python
"""Cyberkemono。ネコの頭、共通の体、ソケットごとの装備を別々の GLB に書き出す。動物の名前を付けると、その頭だけを書き出す。

blender -b --python-exit-code 1 -P scripts/blender/cyber_cat.py -- <出力先> [cyber_animals.py にある名前]
Blender の Z が上、-Y が正面、+X がキャラの左。寸法は三面図(1 m = 467 px、足裏 y=972)から取った。
"""
import json
import math
import os
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

ARGS = sys.argv[sys.argv.index("--") + 1:]
OUT = os.path.abspath(ARGS[0])
HERE = os.path.dirname(os.path.abspath(__file__))
RIG = json.load(open(os.path.join(HERE, "../../docs/cyberkemono/rig_manifest.json"), encoding="utf-8"))
V = Vector
conv = lambda p: V((p[0], -p[2], p[1]))  # glTF -> Blender
SOCKET = {s["name"]: conv(s["position"]) for s in RIG["sockets"]}
NECK = SOCKET["socket_head"]


# ---------- 材質 ----------

def srgb(h):
    lin = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return tuple(lin(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5)) + (1.0,)


PAINT = {  # 名前, 色, 粗さ, 発光, 金属, 不透明度
    "skin": ("mat_skin", "#f3f2f1", 0.58, 0, 0, 1),
    "belly": ("mat_primary", "#e0dfde", 0.66, 0, 0, 1),
    "nose": ("mat_nose", "#1c1b1c", 0.36, 0, 0, 1),
    "accent": ("mat_accent", "#d8d5d0", 0.50, 0, 0, 1),
    "shell": ("mat_outfit_primary", "#dfe2e6", 0.34, 0, 0.0, 1),
    "dark": ("mat_outfit_accent", "#4c5058", 0.50, 0, 0.08, 1),
    "ash": ("mat_outfit_ash", "#74777c", 0.46, 0, 0.12, 1),
    "slate": ("mat_outfit_slate", "#7b838f", 0.38, 0, 0.35, 1),
    "steel": ("mat_outfit_steel", "#b3b9c1", 0.30, 0, 0.55, 1),
    "screen": ("mat_visor_screen", "#0b1220", 0.24, 0, 0.0, 1),
    "glow": ("mat_emissive", "#58d3e2", 0.35, 0.80, 0, 1),
    "edge": ("mat_emissive_edge", "#8ff1f8", 0.30, 0.55, 0, 1),
    "tube": ("mat_emissive_tube", "#4fb9c9", 0.22, 0.28, 0, 1),
    "amber": ("mat_emissive_amber", "#ffb84a", 0.4, 0.9, 0, 1),
    "holo": ("mat_emissive_holo", "#7feaf5", 0.4, 0.35, 0, 0.26),
}


def mat(key):
    name, color, rough, glow, metal, alpha = PAINT[key]
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"].inputs
    b["Base Color"].default_value = srgb(color)
    b["Roughness"].default_value = rough
    b["Metallic"].default_value = metal
    b["Alpha"].default_value = alpha
    if alpha < 1:
        m.surface_render_method = "BLENDED"
    if glow:
        b["Emission Color"].default_value = srgb(color)
        b["Emission Strength"].default_value = glow
    return m


# ---------- 形の道具 ----------

def obj(name, bm, key, smooth=35, recalc=True, weighted=False):
    """weighted は、広い面の向きを優先する。面取りした板が、平らな面と細い光に見える。"""
    me = bpy.data.meshes.new(name)
    if recalc:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(mat(key))
    for p in me.polygons:
        p.use_smooth = True
    if smooth:
        me.set_sharp_from_angle(angle=math.radians(smooth))
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    if weighted:
        m = o.modifiers.new("w", "WEIGHTED_NORMAL")
        m.keep_sharp, m.weight = True, 100
        apply(o)
    return o


def apply(o):
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    o.modifiers.clear()
    o.data = me


def hull(bm, balls, seg=32):
    """楕円体をいくつか包む、なめらかな閉じた形。"""
    pts = []
    for c, r in balls:
        r = (r,) * 3 if isinstance(r, (int, float)) else r
        for i in range(seg // 2 + 1):
            t = math.pi * i / (seg // 2)
            for j in range(seg):
                a = 2 * math.pi * j / seg
                pts.append(bm.verts.new((c[0] + r[0] * math.sin(t) * math.cos(a), c[1] + r[1] * math.sin(t) * math.sin(a), c[2] + r[2] * math.cos(t))))
                if i in (0, seg // 2):
                    break
    out = bmesh.ops.convex_hull(bm, input=pts)
    junk = {e for e in out["geom_interior"] + out["geom_unused"] if isinstance(e, bmesh.types.BMVert) and e.is_valid}
    bmesh.ops.delete(bm, geom=list(junk), context="VERTS")


def loft(bm, sections, seg=36, sub=6):
    """楕円の断面を高さ順につなぐ。断面は (中心, 横の軸, 縦の軸)。"""
    rows = []
    flat = [V((*c, *u, *w)) for c, u, w in sections]
    for q in curve(flat, sub):
        c, u, w = V(q[:3]), V(q[3:6]), V(q[6:9])
        rows.append([bm.verts.new(c + u * math.cos(2 * math.pi * i / seg) + w * math.sin(2 * math.pi * i / seg)) for i in range(seg)])
    for a, b in zip(rows, rows[1:]):
        for i in range(seg):
            bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
    bm.faces.new(rows[0][::-1])
    bm.faces.new(rows[-1])


def melt(name, build, key, tris, voxel=0.007, smooth=8, press=None, blend=None, more=45, keep=None, trim=None):
    """重ねた形を 1 枚の面にする。blend は、つなぎ目だけを余分にならす重み。press は、そのあと点を押し引きする関数。keep は、三角形を細かく残す所。trim は、ほかの形に隠れるので捨てる所。"""
    bm = bmesh.new()
    build(bm)
    o = obj(name, bm, key, 0)
    m = o.modifiers.new("a", "REMESH")
    m.mode, m.voxel_size = "VOXEL", voxel
    s = o.modifiers.new("d", "SMOOTH")
    s.factor, s.iterations = 0.5, smooth
    apply(o)
    if blend:
        g = o.vertex_groups.new(name="blend")
        for v in o.data.vertices:
            w = blend(v.co)
            if w > .01:
                g.add([v.index], w, "REPLACE")
        s = o.modifiers.new("d", "SMOOTH")
        s.factor, s.iterations, s.vertex_group = 0.5, more, "blend"
        apply(o)
        o.vertex_groups.clear()
    if press:
        for v in o.data.vertices:
            press(v.co)
    if trim:
        bm = bmesh.new()
        bm.from_mesh(o.data)
        gone = {v for v in bm.verts if trim(v.co)}
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if all(v in gone for v in f.verts)], context="FACES")
        bm.to_mesh(o.data)
        bm.free()
    now = sum(len(p.vertices) - 2 for p in o.data.polygons)
    d = o.modifiers.new("e", "DECIMATE")
    d.ratio = min(1, tris / now)
    if keep:
        g = o.vertex_groups.new(name="thin")
        for v in o.data.vertices:
            g.add([v.index], 1 - keep(v.co), "REPLACE")
        d.vertex_group, d.vertex_group_factor = "thin", 1
    apply(o)
    o.vertex_groups.clear()
    o.data.materials.clear()
    o.data.materials.append(mat(key))
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def tree_of(o):
    return BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [p.vertices for p in o.data.polygons])


def frame(z, x=None):
    """z 向きの板を立てるための行列。x は板の横の向き。"""
    z = V(z).normalized()
    x = V(x) if x else (V((0, 0, 1)) if abs(z.z) < 0.9 else V((0, 1, 0))).cross(z)
    x = (x - z * x.dot(z)).normalized()
    return Matrix((x, z.cross(x), z)).transposed()


def slab(name, poly, depth, key, at, z, x=None, bevel=0.006, top=1.0, seg=1):
    """多角形に厚みを付けて角を丸めた板。top で上面だけ縮める。"""
    bm = bmesh.new()
    lo = [bm.verts.new((u, v, 0)) for u, v in poly]
    hi = [bm.verts.new((u * top, v * top, depth)) for u, v in poly]
    bm.faces.new(lo[::-1])
    bm.faces.new(hi)
    n = len(poly)
    for i in range(n):
        bm.faces.new((lo[i], lo[(i + 1) % n], hi[(i + 1) % n], hi[i]))
    if bevel:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=seg, profile=0.6, affect="EDGES", clamp_overlap=True)
    m = frame(z, x)
    for v in bm.verts:
        v.co = m @ v.co + V(at)
    return obj(name, bm, key, 62 if bevel else 30, weighted=bool(bevel))


def lathe(name, profile, key, at, axis, seg=28, caps=True):
    """(半径, 高さ) を回した形。"""
    bm = bmesh.new()
    m, rings = frame(axis), []
    for r, h in profile:
        rings.append([bm.verts.new(m @ V((r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), h)) + V(at)) for i in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
    if caps:
        bm.faces.new(rings[0][::-1])
        bm.faces.new(rings[-1])
    return obj(name, bm, key)


def curve(points, n=6, closed=False):
    p = [V(q) for q in points]
    p = [p[-1]] + p + p[:2] if closed else [p[0] * 2 - p[1]] + p + [p[-1] * 2 - p[-2]]
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1:i + 3]
        for k in range(n):
            t = k / n
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out if closed else out + [p[-2]]


def sweep(name, path, profile, key, ups=None, closed=False):
    """断面 (横, 外向き) を線に沿わせる。ups は点ごとの外向き。"""
    bm = bmesh.new()
    rings, n = [], len(path)
    for i, p in enumerate(path):
        a = path[(i - 1) % n] if closed or i else p
        b = path[(i + 1) % n] if closed or i < n - 1 else p
        t = (b - a).normalized()
        up = ups[i] if ups else V((0, 0, 1)) if abs(t.z) < 0.95 else V((0, 1, 0))
        up = (up - t * up.dot(t)).normalized()
        side = t.cross(up)
        rings.append([bm.verts.new(p + side * u + up * w) for u, w in profile])
    m = len(profile)
    for i in range(n if closed else n - 1):
        a, b = rings[i], rings[(i + 1) % n]
        for j in range(m):
            bm.faces.new((a[j], a[(j + 1) % m], b[(j + 1) % m], b[j]))
    if not closed:
        bm.faces.new(rings[0][::-1])
        bm.faces.new(rings[-1])
    return obj(name, bm, key)


circle = lambda r, n=8: [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]
band = lambda w, h: [(-w, 0), (-w, h * .7), (-w * .8, h), (w * .8, h), (w, h * .7), (w, 0)]
rect = lambda w, h: [(-w, -h), (w, -h), (w, h), (-w, h)]
octo = lambda w, h, c: [(-w + c, -h), (w - c, -h), (w, -h + c), (w, h - c), (w - c, h), (-w + c, h), (-w, h - c), (-w, -h + c)]


# ---------- 素体 ----------

# 装備なしの三面図で測った頭の輪郭(px)。(高さ y, 横の半幅, 正面への出, 後ろへの出)。口元の出は含めない
SKULL = [(250, 0, 0, 0), (252.5, 34, -28, 34), (258, 62, -48, 60), (268, 88, -73, 84), (283, 114, -99, 111), (300, 135, -119, 132), (320, 153, -136, 148), (340, 167, -147, 159), (360, 178, -156, 167),
         (380, 185, -162, 173), (400, 189, -165, 178), (420, 192.5, -166, 180), (440, 195.5, -166, 179.5), (460, 197, -165, 177), (480, 196, -162, 172), (500, 191.5, -158, 165), (520, 182, -156, 154),
         (540, 167, -154, 138), (560, 145, -145, 115), (576, 119, -130, 90), (587, 88, -107, 62), (593, 48, -64, 32), (595, 0, 0, 0)]
PX = 1 / 467
high = lambda y: (997 - y) * PX  # 高さの px を m に直す


def table(rows, n=8):
    """測った点の間を、なめらかにつないだ表。"""
    size = len(rows[0])
    pad = [V((*r, *([0] * (4 - size)))) for r in rows]
    return [tuple(q)[:size] for q in curve(pad, n)]


def look(rows, y):
    y = max(rows[0][0], min(rows[-1][0], y))
    i = next((i for i in range(1, len(rows)) if rows[i][0] >= y), len(rows) - 1)
    a, b = rows[i - 1], rows[i]
    t = (y - a[0]) / max(b[0] - a[0], 1e-9)
    return [p + (q - p) * t for p, q in zip(a[1:], b[1:])]


SKULL_T = table(SKULL)
ROUND = 2.25  # 上から見た断面の丸み。2 で楕円、大きいほど四角い


def skull_in(p):
    """頭の内側なら 1 より小さい。"""
    y = 997 - p[2] / PX
    if not SKULL[0][0] < y < SKULL[-1][0]:
        return 9
    w, f, b = (max(abs(v), 1e-3) * PX for v in look(SKULL_T, y))
    return (abs(p[0]) / w) ** ROUND + (abs(p[1] - (b - f) / 2) / ((b + f) / 2)) ** ROUND


def skull_at(d):
    """頭の中心から d の向きへ進んで、表面に着く点。"""
    d, lo, hi = V(d).normalized(), 0, .6
    for _ in range(24):
        t = (lo + hi) / 2
        lo, hi = (t, hi) if skull_in(V((0, 0, 1.234)) + d * t) < 1 else (lo, t)
    return V((0, 0, 1.234)) + d * lo


step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(max(0, min(1, (x - a) / (b - a))))
def mix(a, b, t):
    return a + (b - a) * t


MUZZLE = table([(425, 0), (445, 2), (462, 8), (480, 18), (498, 23), (518, 22), (538, 18), (558, 12), (578, 5), (597, 0)])  # 口元全体の出(px)


def relief(x, z, flat=0):
    """顔の起伏。正面への出(m)。球を足さず、1 枚の面を押し引きする。flat=1 は、口の段差が無い面。"""
    ax = abs(x)
    d = look(MUZZLE, 997 - z / PX)[0] * PX * math.exp(-(ax / .118) ** 2)
    d -= .021 * math.exp(-((ax - .172) / .078) ** 2 - ((z - 1.190) / .072) ** 2)  # 目のくぼみ。プリントの目と同じ高さ
    # ω の線。上のふくらみが、線の下へ向けて落ちる
    t = (ax - .057) / .057
    line = .984 + (.026 if t < 0 else .036) * t * t
    puff = max(0, 1 - (ax / .124) ** 2) ** .7
    d += .0155 * mix(puff * step(-.009, .016, z - line), .7 * math.exp(-(ax / .080) ** 2) * step(.920, 1.050, z), flat) * (1 - step(1.030, 1.095, z))
    d -= (1 - flat) * .0050 * math.exp(-(x / .0085) ** 2) * step(1.000, 1.012, z) * (1 - step(1.046, 1.062, z))  # 鼻の下の溝
    # 鼻。角の丸い逆三角形。下の縁ははっきり、上は額へなじませる
    c = V((0, 1.083))
    q = [(V((ax, z)) - c).dot(V(n)) - r for n, r in (((0, 1), .0155), ((.60, -.80), .0215), ((.985, .17), .0400))]
    e = math.log(sum(math.exp(v / .0055) for v in q)) * .0055  # 角を丸める
    d += .0140 * (1 - step(-.010, .0045 + .005 * step(1.085, 1.105, z), e))
    return d


# 耳の縁(px)。正面から見た、外側の線と開口の線。同じ番号どうしが向かい合う
EAR_OUT = [(172, 200), (194, 220), (202, 262), (202, 305), (196, 345), (178, 380), (146, 358), (112, 306), (80, 268), (98, 239), (130, 212), (154, 202)]
EAR_IN = [(176, 219), (185, 236), (188, 268), (187, 305), (182, 334), (170, 352), (146, 332), (120, 300), (102, 280), (116, 258), (142, 234), (162, 219)]
EAR_N = V((.52, -.854, .02)).normalized()  # 開口の向き
EAR_Y = -.069  # 開口の面の前後の位置
EAR_BACK, EAR_DEEP, EAR_SINK = (.245, .115, 1.3), (.125, .030), .010  # 外側と内側の膨らみ(後ろ、下、反り)、内側の端を頭へ沈める量
TUFTS, FLAP, FACE_Y, EAR_UNIT, NOSE, NOSE_3D, MOUTH_H, MOUTH_W = [], [], 0, True, None, None, 1, 1
# 2 組目の 8 体で足した項目。意味は cyber_animals.py に書いた
BALLS, PITS, MASK, PAINT_AT, HOOD, ACCENT, CREST, RIBS, LOCKS, TIERS = [], [], [], None, None, [], [], 0, None, []
SNOUT, SHEET, TURN, TUCK, SHIFT, PRINT_NOSE, MOUTH_DROP, TRIS = [], [], None, False, (0, 0), True, 0, 15000
EAR_EDGE = .35  # 耳の中の色の境目。0 で開口の線、1 で耳の外の輪郭
spot = lambda x, s, y: V((x, s, 972 - y)) * PX  # 見本の px(顔の中心から、前後、上から)を m に直す
size3 = lambda r: V((r,) * 3 if isinstance(r, (int, float)) else r) * PX
both = lambda x: (1, -1) if x else (1,)  # 真ん中の物は 1 つ、ほかは左右に 1 つずつ
KIND = ARGS[1] if len(ARGS) > 1 else "cat"
if KIND != "cat":  # 三面図の px は、足裏の高さが 25 px 違う
    sys.path.insert(0, HERE)
    from cyber_animals import ANIMALS
    shape = ANIMALS[KIND]
    for name in ("SKULL", "FRONT", "FLAP"):
        shape[name] = [(r[0] + 25, *r[1:]) for r in shape.get(name, [])]
    for name in ("EAR_OUT", "EAR_IN"):
        shape[name] = [(x, y + 25) for x, y in shape.get(name, [])]
    globals().update(shape)
    SKULL_T, FRONT_T = table(SKULL), table(FRONT)
    EAR_N = V(EAR_N).normalized()
    if HOOD:
        SHELL_T, CUT = table([(r[0] + 25, *r[1:]) for r in HOOD["SHELL"]]), HOOD["CUT"]
    if MASK:
        half = [(q.x, q.y) for q in curve([V((x, y, 0)) for x, y in MASK], 3)]
        MASK = half + [(-x, y) for x, y in half[-2:0:-1]]

    def relief(x, z, flat=0):
        """ネコ以外の顔の起伏。横顔の線から頭の丸みを引いた分を、口元の出にする。"""
        ax, y = abs(x), 997 - z / PX
        base = -look(SKULL_T, y)[1]
        far = look(FRONT_T, y)[0] if FRONT[0][0] < y < FRONT[-1][0] else base
        d = max(0, far - base) * PX * math.exp(-(ax / MUZZLE_W[0]) ** MUZZLE_W[1])
        d -= .021 * math.exp(-((ax - .172) / .078) ** 2 - ((z - 1.190 - FACE_Y) / .072) ** 2)
        for px, py, r, deep in PITS:
            d -= deep * PX * math.exp(-(((ax / PX - px) ** 2 + (972 - z / PX - py) ** 2) / r ** 2))
        if not NOSE:
            return d
        h, sx, sy, out = NOSE
        c, p = V((0, 0)), V((ax / sx, (z - (972 - h) * PX) / sy))
        q = [(p - c).dot(V(n)) - r for n, r in (((0, 1), .0215), ((.60, -.80), .0195), ((.985, .17), .0400))]
        e = math.log(sum(math.exp(v / .010) for v in q)) * .010  # 角を丸める
        return d + out * (1 - step(-.012, .010, e))


def ear(bm, s):
    """花びら形の殻。外側と内側の膨らみを、丸い縁でつなぐ。"""
    def rim(pts, lift=0):
        out = []
        for x, y in pts:
            x, z = x * PX, high(y)
            y = EAR_Y + (EAR_N.x * (x - .225) + EAR_N.z * (z - 1.53)) / -EAR_N.y
            y += EAR_SINK * (1 - step(.17, .27, x))  # 内側の端は、頭へ沈めてつなぐ
            out.append(V((x, y, z)) + EAR_N * lift)
        return curve(out, 5, True)

    def bowl(loop, deep, low, steps, bend=1):  # bend を上げると、縁の近くは薄く、付け根へ向けて反る
        c = sum(loop, V()) / len(loop)
        q = -EAR_N * deep + V((0, 0, -low))
        for k in range(1, steps + 1):
            a = math.pi / 2 * k / steps
            yield [c + (p - c) * math.cos(a) + q * math.sin(a) ** bend for p in loop] if k < steps else [c + q]

    outer, inner = rim(EAR_OUT), rim(EAR_IN)
    mid = [(a + b) / 2 + EAR_N * .003 for a, b in zip(outer, inner)]
    rows = list(bowl(outer, EAR_BACK[0], EAR_BACK[1], 9, EAR_BACK[2]))[::-1] + [outer, mid, inner] + list(bowl(inner, *EAR_DEEP, 9))
    made = [[bm.verts.new((p.x * s, p.y, p.z)) for p in r] for r in rows]
    n = len(outer)
    for a, b in zip(made, made[1:]):
        for i in range(n):
            j = (i + 1) % n
            f = [a[0], b[j], b[i]] if len(a) == 1 else [a[i], a[j], b[0]] if len(b) == 1 else [a[i], a[j], b[j], b[i]]
            bm.faces.new(f if s > 0 else f[::-1])


def inside(poly, x, y):
    """多角形の縁までの距離(px)。内側が正。"""
    far, within = 1e9, False
    for (ax, ay), (bx, by) in zip(poly, poly[1:] + poly[:1]):
        dx, dy = bx - ax, by - ay
        t = max(0, min(1, ((x - ax) * dx + (y - ay) * dy) / max(dx * dx + dy * dy, 1e-9)))
        far = min(far, (x - ax - dx * t) ** 2 + (y - ay - dy * t) ** 2)
        if (ay > y) != (by > y) and x < dx * (y - ay) / dy + ax:
            within = not within
    return math.sqrt(far) * (1 if within else -1)


def skull_front(p):
    """p と同じ横と高さの所の、頭の丸みの前の面(m)。"""
    w, f, b = (max(abs(v), 1e-3) * PX for v in look(SKULL_T, 997 - p[2] / PX))
    return (b - f) / 2 - (b + f) / 2 * max(0, 1 - (abs(p[0]) / w) ** ROUND) ** (1 / ROUND)


FLAP_ROUND = 2.8  # 垂れた耳の断面の丸み。2 で楕円、大きいほど縁が太い


def flap_turn(a, b, x0, x1, t):
    """正面から見た幅が x0 から x1 になる、耳の開き。後ろへ 1 進むと外へ出る量。"""
    n = FLAP_ROUND / (FLAP_ROUND - 1)
    return max(0, ((x1 - x0) / 2) ** n - t ** n) ** (1 / n) / ((b - a) / 2)


def skull_wall(k, y):
    """高さ y、前後 k の所の、頭の面の x(px)。"""
    w, f, b = (abs(q) for q in look(SKULL_T, y))
    return w * max(0, 1 - (abs(k - (b - f) / 2) / ((b + f) / 2)) ** ROUND) ** (1 / ROUND)


def flap(bm, s):
    """垂れた耳。前後に長い楕円の輪を、上から下へ積む。後ろの縁ほど外へ開く。
    付け根より下は、頭の面から 6 px 離す。つながると、ヘッドセットを付けたときに膜のように伸びる。"""
    blunt = lambda v: math.copysign(abs(v) ** (2 / FLAP_ROUND), v)
    rows = []
    for y, a, b, x0, x1, t in table(FLAP, 3):
        ring, turn = [], flap_turn(a, b, x0, x1, t)
        for i in range(28):
            u = 2 * math.pi * i / 28
            k = (b - a) / 2 * blunt(math.cos(u))
            x = max((x0 + x1) / 2 + turn * k + t * blunt(math.sin(u)), skull_wall((a + b) / 2 + k, y) + mix(-40, 6, step(328, 352, y)))
            ring.append(bm.verts.new((s * x * PX, ((a + b) / 2 + k) * PX, high(y))))
        rows.append(ring)
    for a, b in zip(rows, rows[1:]):
        for i in range(28):
            bm.faces.new((a[i], b[i], b[(i + 1) % 28], a[(i + 1) % 28]))
    bm.faces.new(rows[0])
    bm.faces.new(rows[-1])


def fold(bm, s):
    """前へ折れた耳。点の格子をなめらかな曲面にして、縁の丸い厚みを付ける。"""
    lines = [curve([spot(*p) for p in row], 5) for row in SHEET]
    grid = [list(r) for r in zip(*(curve(line, 5) for line in zip(*lines)))]  # 縦の線ごとに、付け根から先へ
    n, m = len(grid), len(grid[0])
    up = [[(grid[min(i + 1, n - 1)][j] - grid[max(i - 1, 0)][j]).cross(grid[i][min(j + 1, m - 1)] - grid[i][max(j - 1, 0)]).normalized() for j in range(m)] for i in range(n)]
    thick = lambda i, j: 12 * PX * max(.12, (1 - abs(2 * i / (n - 1) - 1) ** 7) * (1 - (j / (m - 1)) ** 9)) ** .5
    sides = [[[bm.verts.new((lambda p: (p.x * s, p.y, p.z))(grid[i][j] + up[i][j] * k * thick(i, j))) for j in range(m)] for i in range(n)] for k in (1, -1)]
    a, b = sides
    for i in range(n - 1):
        for j in range(m - 1):
            bm.faces.new((a[i][j], a[i + 1][j], a[i + 1][j + 1], a[i][j + 1]))
            bm.faces.new((b[i][j], b[i][j + 1], b[i + 1][j + 1], b[i + 1][j]))
    edge = [(i, 0) for i in range(n)] + [(n - 1, j) for j in range(1, m)] + [(i, m - 1) for i in range(n - 2, -1, -1)] + [(0, j) for j in range(m - 2, 0, -1)]
    for (i, j), (k, l) in zip(edge, edge[1:] + edge[:1]):
        bm.faces.new((a[i][j], b[i][j], b[k][l], a[k][l]))


def tube(bm, points, seg=16, ribs=0):
    """(x, s, y, 半径) の点を通る、太さの変わる管。先は丸く閉じる。"""
    path = curve([V((*spot(*p[:3]), p[3] * PX)) for p in points], 24 if ribs else 6)
    n = len(path)
    at, up, rows = [V(p[:3]) for p in path], V((0, 0, 1)), []
    for i in range(n):
        t = (at[min(i + 1, n - 1)] - at[max(i - 1, 0)]).normalized()
        up = (up - t * up.dot(t)).normalized()  # 前の輪の向きを引き継ぐ。ねじれない
        r = path[i][3]
        if ribs:
            k = i / (n - 1) * ribs
            r *= 1 - .10 * math.exp(-((k - round(k)) / .055) ** 2) * (0 < round(k) < ribs)
        rows.append((at[i], t, up.copy(), r))
    c, t, u, r = rows[-1]
    rows += [(c + t * r * math.sin(a), t, u, max(r * math.cos(a), 1e-5)) for a in (.4, .8, 1.2, 1.5)]
    rings = [[bm.verts.new(c + (u * math.cos(2 * math.pi * i / seg) + t.cross(u) * math.sin(2 * math.pi * i / seg)) * r) for i in range(seg)] for c, t, u, r in rows]
    for a, b in zip(rings, rings[1:]):
        for i in range(seg):
            bm.faces.new((a[i], a[(i + 1) % seg], b[(i + 1) % seg], b[i]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])


def horns():
    """角、とげ、ひれ。"""
    def build(bm):
        for list_, sides in ((ACCENT, (1, -1)), (CREST, (1,))):
            for points in list_:
                for s in sides:
                    p = [(q[0] * s, *q[1:]) for q in points]
                    if len(p) == 2 and not isinstance(p[0][3], (int, float)):
                        hull(bm, [(spot(*q[:3]), size3(q[3])) for q in p], 24)
                    else:
                        tube(bm, p, ribs=RIBS)
    if not RIBS:
        return melt("horns", build, "accent", 14900 - TRIS - (430 if NOSE_3D else 0), .0042, 7, trim=lambda co: skull_in(co) < .90)
    bm = bmesh.new()
    build(bm)
    o = obj("horns", bm, "accent", 0)
    d = o.modifiers.new("e", "DECIMATE")
    d.ratio = 2800 / sum(len(p.vertices) - 2 for p in o.data.polygons)
    apply(o)
    return o


def shell_at(angle, y):
    """毛の丸みの、向き angle(真後ろが 180 度)、高さ y の点(px)。"""
    w, f, b = (abs(v) for v in look(SHELL_T, y + 25))
    c, d = math.sin(angle), -math.cos(angle)
    r = ((abs(c) / max(w, 1e-3)) ** ROUND + (abs(d) / max((b + f) / 2, 1e-3)) ** ROUND) ** (-1 / ROUND)
    return c * r, (b - f) / 2 + d * r


def hood():
    """頭にかぶさる毛。顔の側は、頭の中へ沈めて見えなくする。"""
    def build(bm):
        rows, seg = [], 240
        for y, w, f, b in SHELL_T[1:-1]:
            row = []
            for i in range(seg):
                a = 2 * math.pi * i / seg
                x, k = shell_at(a, y - 25)
                p = V((x, k, 0))
                hide = step(-3, 3, inside(CUT, k, y - 25))
                if hide:
                    sw, sf, sb = (abs(v) for v in look(SKULL_T, y))
                    c, d = math.sin(a), -math.cos(a)
                    r = .92 * ((abs(c) / max(sw, 1e-3)) ** ROUND + (abs(d) / max((sb + sf) / 2, 1e-3)) ** ROUND) ** (-1 / ROUND)
                    p = p.lerp(V((c * r, (sb - sf) / 2 + d * r, 0)), hide)
                row.append(bm.verts.new(spot(p.x, p.y, y - 25)))
            rows.append(row)
        for a, b in zip(rows, rows[1:]):
            for i in range(seg):
                bm.faces.new((a[i], b[i], b[(i + 1) % seg], a[(i + 1) % seg]))
        bm.faces.new(rows[0])
        bm.faces.new(rows[-1][::-1])
        for x, k, y, r in HOOD["BALLS"]:
            for s in both(x):
                hull(bm, [(spot(x * s, k, y), size3(r))])
    return melt("hood", build, HOOD["KEY"], HOOD["TRIS"], .0045, HOOD.get("SOFT", 5), trim=lambda co: skull_in(co) < .97)


def locks():
    """毛の束。先の尖った、稜線のある房を重ねる。"""
    bm, middle = bmesh.new(), V((0, 8, 0))
    section = [(-1, 0), (-.62, .72), (-.22, .70), (.10, 1), (.60, .74), (1, 0), (0, -1)]

    def tuft(points, wide, thick, root, fine=3, deep=.5):
        path = curve([V(p) for p in points], fine)
        n, rings = len(path), []
        for i, p in enumerate(path):
            t = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized()
            up = V((p.x, p.y - middle.y, (p.z - 400) * .8))
            up = (up - t * up.dot(t)).normalized()
            k = i / (n - 1)
            grow = root + (1 - root) * math.sin(math.pi / 2 * k / .35) if k < .35 else max(.04, 1 - ((k - .35) / .65) ** 1.7)
            across = t.cross(up)
            rings.append([bm.verts.new(spot(*(p + across * u * wide * grow + up * (h if h > 0 else -deep * (h < 0)) * thick * grow ** .8))) for u, h in section])
        for a, b in zip(rings, rings[1:]):
            for i in range(len(section)):
                j = (i + 1) % len(section)
                bm.faces.new((a[i], a[j], b[j], b[i]))
        bm.faces.new(rings[0])
        bm.faces.new(rings[-1])

    for points, wide, thick in LOCKS["CENTER"]:
        tuft(points, wide, thick, .15, 3, 1.3)
    for points, wide, thick in LOCKS["MIRROR"]:
        for s in (1, -1):
            tuft([(x * s, k, y) for x, k, y in points], wide, thick, .5)
    for y0, y1, lift, wide, start, gap in TIERS:
        for i in range(9):
            deg = start + gap * i
            if deg > 181:
                break
            for s in both(0 if deg > 179 else 1):
                points = []
                for j in range(5):
                    k = j / 4
                    y = mix(y0, y1, k)
                    x, d = shell_at(math.radians(deg), min(y, 500))
                    out = V((x, d - middle.y, 0)).normalized() * (-22 + 26 * step(0, .35, k) + lift * k ** 2.2)
                    points.append(((x + out.x) * s, d + out.y, y))
                tuft(points, wide, 17, .8, 2)
    return obj("locks", bm, "accent", 58)


def snout():
    """平たい楕円の鼻。穴を 2 つくぼませる。"""
    line = [(q.x, q.y) for q in curve([V((x, y, 0)) for x, y in SNOUT], 4)]
    line = line + [(-x, y) for x, y in line[-2:0:-1]]
    cy = (SNOUT[0][1] + SNOUT[-1][1]) / 2
    bm, rows = bmesh.new(), []
    # (輪郭に対する倍率, 前の面からの奥行 px)
    steps = [(i / 26, 0) for i in range(24)] + [(.93, .8), (.97, 2.8), (.995, 6), (1.0, 11), (.99, 22), (.98, 60)]
    for r, back in steps:
        ring = []
        for x, y in line if r else [(0, cy)]:
            x, y = x * r, cy + (y - cy) * r
            pit = 9 * math.exp(-(((abs(x) - 28) / 9) ** 2 + ((y - 469) / 16) ** 2) ** 2)
            ring.append(bm.verts.new(spot(x, mix(-201, -193, step(425, 520, y)) + back + pit, y)))
        rows.append(ring)
    n = len(line)
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[0], b[i], b[j]) if len(a) == 1 else (a[i], b[i], b[j], a[j]))
    o = obj("nose", bm, "nose", 0)
    d = o.modifiers.new("e", "DECIMATE")
    d.ratio = 1500 / sum(len(p.vertices) - 2 for p in o.data.polygons)
    apply(o)
    return o


def paint(o):
    """口元か顔の面を、腹と同じ材質に分ける。境目の線で面を切るので、縁がぎざつかない。"""
    if PAINT_AT == "mask":
        field = lambda p: -inside(MASK, p.x / PX, 972 - p.z / PX) / 10 if p.y < -.05 else 1
    else:
        balls = [(spot(x * s, k, y), size3(r)) for x, k, y, r in BALLS for s in both(x)]
        field = lambda p: min(sum(((p[i] - c[i]) / r[i]) ** 2 for i in range(3)) for c, r in balls) - 1.06 if p.y < -.05 else 1
    if "mat_primary" not in o.data.materials:
        o.data.materials.append(mat("belly"))
    slot = o.data.materials.find("mat_primary")
    bm = bmesh.new()
    bm.from_mesh(o.data)
    value = {v: field(v.co) for v in bm.verts}
    cross = []
    for e in bm.edges:
        p, q = (value[v] for v in e.verts)
        if p * q < 0 and .02 < p / (p - q) < .98:
            cross.append((e, e.verts[0], p / (p - q)))
    cut = [bmesh.utils.edge_split(e, v, t)[1] for e, v, t in cross]
    bmesh.ops.connect_verts(bm, verts=cut)
    for f in bm.faces:
        if field(f.calc_center_median()) < 0:
            f.material_index = slot
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.to_mesh(o.data)
    bm.free()


def nose(head):
    """立体の鼻。頭の面から盛り上がる、角の丸い逆三角形。縁は頭の中へ沈める。"""
    half, out = NOSE_3D
    line = curve([V((x, y, 0)) for x, y in half + [(-x, y) for x, y in half[-2:0:-1]]], 3, True)
    tree, mid = tree_of(head), V((0, sum(y for _, y in half) / len(half), 0))
    bm, rows = bmesh.new(), []
    for i in range(7):
        r = math.sin(math.pi / 2 * i / 6)
        ring = []
        for q in line if i else [mid]:
            q = mid + (q - mid) * r
            x, z = q.x * PX, (972 - q.y) * PX
            y = tree.ray_cast(V((x, -1, z)), V((0, 1, 0)))[0].y
            ring.append(bm.verts.new((x, y - (out + 4) * PX * (1 - r ** 2.6) ** (1 / 2.2) + 4 * PX, z)))
        rows.append(ring)
    n = len(line)
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new((a[0], b[i], b[j]) if len(a) == 1 else (a[i], b[i], b[j], a[j]))
    return obj("nose", bm, "nose", 0)


def dodge(co, kind):
    """耳当てをよける。turn は、横へ出た耳とひれを、付け根から後ろへずらして回す。tuck は、毛を耳当ての下へ寄せる。"""
    x, y, z = co
    w, f, b = (abs(q) for q in look(SHELL_T if HOOD else SKULL_T, max(300, min(505, 997 - z / PX))))
    wall = lambda k: w * max(0, 1 - (abs(k - (b - f) / 2) / ((b + f) / 2)) ** ROUND) ** (1 / ROUND) * PX
    side = math.copysign(1, x)
    over = abs(x) - wall(y / PX)
    if kind == "tuck":
        near = 1 - step(.140, .185, math.hypot(y - .048, z - 1.193))
        return V((x - side * max(0, over - 2 * PX) * near * (abs(x) > .25), y, z))
    k = 1 if kind == "spin" else step(0, .03, over) * step(-.15, -.08, y)  # spin は、ひれのように、別の形をそのまま動かす
    k *= abs(x) > .20
    a, back = math.radians(TURN[0]) * k, TURN[1] * k
    u, v = abs(x) - wall(30), y - 30 * PX
    return V((side * (wall(30 + back) + u * math.cos(a) - v * math.sin(a)), (30 + back) * PX + u * math.sin(a) + v * math.cos(a), z)) if k else V(co)


def headset_fit(o):
    """ヘッドセットを付けたときの変形。頬の毛は耳当ての下へ寄せ、垂れた耳は耳当ての外側へかぶせる。"""
    o.shape_key_add(name="Basis")
    key = o.shape_key_add(name="headset_fit")
    rows = table(FLAP, 3) if FLAP else None
    for v, k in zip(o.data.vertices, key.data):
        x, y, z = v.co
        if TURN or TUCK:
            for g in v.groups:
                k.co = dodge(v.co, o.vertex_groups[g.group].name)
            continue
        out = step(1.01, 1.05, skull_in(v.co))
        row = 997 - z / PX
        if out <= 0 or abs(x) < .28:
            continue
        side = math.copysign(1, x)
        if rows:
            a, b, x0, x1, thick = look(rows, row)
            gap = 233 + thick - ((x0 + x1) / 2 + flap_turn(a, b, x0, x1, thick) * (y / PX - (a + b) / 2))  # 耳当ての外の面は 227 px
            k.co.x += side * max(0, gap) * PX * step(328, 392, row) * out
        elif z < 1.24:
            z -= 15 * PX * out * step(455, 485, row) * (1 - step(505, 540, row))
            near = 1 - step(.143, .162, math.hypot(y - .048, z - 1.193))  # 耳当ての半径は 0.1285 m
            wall = skull_wall(y / PX, 997 - z / PX) * PX
            k.co = V((side * mix(abs(x), min(abs(x), wall), near), y, z))


def ear_inner(o):
    """耳の内側を、腹と同じ材質(mat_primary)に分ける。縁の上の線に沿って面を切り、境目をまっすぐにする。
    線を耳の中の壁に置くと、壁が線とほぼ平行なので、境目がぎざつく。"""
    o.data.materials.append(mat("belly"))
    bm = bmesh.new()
    bm.from_mesh(o.data)
    for s in (-1, 1):
        n = V((EAR_N.x * s, EAR_N.y, EAR_N.z))
        a = V((-n.y * s, n.x * s, 0)).normalized()
        b = n.cross(a)
        loop = []
        for q in curve([V((mix(x, u, EAR_EDGE) * PX, 0, high(mix(y, v, EAR_EDGE)))) for (x, y), (u, v) in zip(EAR_IN, EAR_OUT)], 2, True):
            q = V((q.x * s, EAR_Y + (EAR_N.x * (q.x - .225) + EAR_N.z * (q.z - 1.53)) / -EAR_N.y, q.z))
            loop.append(q)
        c = sum(loop, V()) / len(loop)
        flat = [V(((q - c).dot(a), (q - c).dot(b))) for q in loop]
        see = lambda f: f.normal.dot(n) > .02 and -.150 < (f.calc_center_median() - c).dot(n) < .012
        near = lambda f: V(((f.calc_center_median() - c).dot(a), (f.calc_center_median() - c).dot(b)))
        for u, v in zip(flat, flat[1:] + flat[:1]):  # 線の近くの面だけを切る
            m, r = (u + v) / 2, (v - u).length / 2 + .006
            faces = [f for f in bm.faces if see(f) and (near(f) - m).length < r]
            d = v - u
            geom = list({e for f in faces for e in f.edges}) + faces + list({w for f in faces for w in f.verts})
            if faces:
                bmesh.ops.bisect_plane(bm, geom=geom, dist=1e-5, plane_co=c + a * u.x + b * u.y, plane_no=(a * d.y - b * d.x).normalized())
        def opening(f):
            p, inside = near(f), False
            for u, v in zip(flat, flat[1:] + flat[:1]):
                if (u.y > p.y) != (v.y > p.y) and p.x < (v.x - u.x) * (p.y - u.y) / (v.y - u.y) + u.x:
                    inside = not inside
            return inside

        # 頭の丸みとの境目も、線の上で切る
        cross = []
        for e in {e for f in bm.faces if f.normal.dot(n) > 0 and (f.calc_center_median() - c).dot(n) < .08 and opening(f) for e in f.edges}:
            p, q = (skull_in(v.co) - 1.03 for v in e.verts)
            if p * q < 0 and .02 < p / (p - q) < .98:
                cross.append((e, e.verts[0], p / (p - q)))
        cut = [bmesh.utils.edge_split(e, v, t)[1] for e, v, t in cross]
        bmesh.ops.connect_verts(bm, verts=cut)
        bm.normal_update()
        within = lambda f: f.normal.dot(n) > -.1 and opening(f) and skull_in(f.calc_center_median()) > 1.03  # 耳の裏と、頭の丸みは、体の色のまま

        todo = [f for f in bm.faces if see(f) and within(f)]
        for f in todo:
            f.material_index = 1
        while todo:  # 影になる壁は、つながりをたどって塗る。縁の線で止まるので、耳の裏へは回らない
            for f in {g for e in todo.pop().edges for g in e.link_faces if g.material_index == 0 and within(g)}:
                f.material_index = 1
                todo.append(f)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    bm.to_mesh(o.data)
    bm.free()


def head():
    def solid(bm):
        rows, seg = [], 72
        for y, w, f, b in SKULL_T[1:-1]:
            w, f, b = (max(abs(v), .4) * PX for v in (w, f, b))
            row = []
            for i in range(seg):
                a = 2 * math.pi * i / seg
                c, d = math.cos(a), math.sin(a)
                row.append(bm.verts.new((math.copysign(abs(c) ** (2 / ROUND), c) * w, (b - f) / 2 + math.copysign(abs(d) ** (2 / ROUND), d) * (b + f) / 2, high(y))))
            rows.append(row)
        for a, b in zip(rows, rows[1:]):
            for i in range(seg):
                bm.faces.new((a[i], b[i], b[(i + 1) % seg], a[(i + 1) % seg]))
        bm.faces.new(rows[0])
        bm.faces.new(rows[-1][::-1])
        for x, k, y, r in BALLS:
            for s in both(x):
                hull(bm, [(spot(x * s, k, y), size3(r))])
        for s in (-1, 1):
            if FLAP or SHEET or EAR_OUT:
                (flap if FLAP else fold if SHEET else ear)(bm, s)
            for (tx, ts, ty), (x, k, y), wide, tall in TUFTS:  # 頬の毛。付け根の楕円から、先端の小さな玉まで
                hull(bm, [((s * x * PX, k * PX, high(y + 25)), (24 * PX, wide * PX, tall * PX)), ((s * tx * PX, ts * PX, high(ty + 25)), (4 * PX,) * 3)])

    def face(co):
        if co.y < -.05:
            d = relief(co.x, co.z)
            if BALLS and d > 0:  # 玉がすでに出ている分は、足さない
                d = max(0, d - max(0, skull_front(co) - co.y))
            if MASK:
                d -= 5 * PX * step(0, 5, inside(MASK, co.x / PX, 972 - co.z / PX))
            co.y -= d * step(-.05, -.22, co.y)

    def seam(co):  # 耳の付け根
        if BALLS and co.y < -.2:  # 口元の玉のつなぎ目
            return .3 * (1 - step(1.1, 1.5, min(sum(((abs(co[i]) if i == 0 else co[i]) / PX - c[i]) ** 2 / (r[i] ** 2) for i in range(3)) for c, r in lumps)))
        if abs(co.x) < .08 or co.z < root or co.y > .27 or co.y < -.21:
            return 0
        return 1 - step(1.02, 1.17, skull_in(co))

    def covered(co):  # 毛の下になる頭の面
        return skull_in(co) < 1.02 and inside(CUT, co.y / PX, 972 - co.z / PX) < -14

    lumps = [((x, k, 972 - y), r) for x, k, y, r in BALLS]
    root = 1.44 if FLAP else 1.32 if KIND in ("cat", "fox", "rabbit") else high(max(y for _, y in EAR_OUT) + 25) if EAR_OUT else 1.32
    return melt("mesh_head", solid, "skin", TRIS, 0.0042, 9, face, seam, trim=covered if HOOD else None, keep=lambda co: .97 * step(-.26, -.31, co.y) * (1 - step(.10, .14, abs(co.x))) * step(.955, .975, co.z) * (1 - step(1.10, 1.13, co.z)))


# 胴の断面。(高さ, 横の半径, 中心 y, 前後の半径)
TRUNK = [(.888, .120, .010, .095), (.866, .176, .008, .126), (.80, .198, .000, .160), (.71, .230, -.004, .197), (.60, .264, -.005, .224),
         (.50, .287, -.003, .243), (.41, .293, .000, .240), (.33, .279, .002, .222), (.27, .200, .005, .150), (.236, .100, .010, .080)]
# 脚の断面。(高さ, 中心 x, 横の半径, 中心 y, 前後の半径)
LEG = [(.48, .125, .070, .000, .090), (.42, .138, .126, .000, .168), (.32, .147, .128, .008, .172), (.24, .148, .120, .014, .148), (.15, .150, .105, .024, .124), (.06, .152, .104, .018, .124), (.004, .152, .097, .015, .114)]


def body():
    def solid(bm):
        loft(bm, [((0, y, z), (rx, 0, 0), (0, ry, 0)) for z, rx, y, ry in TRUNK], 48)
        for s in (-1, 1):
            hull(bm, [((s * .16, 0, .772), (.07, .085, .088)), ((s * .34, 0, .777), (.07, .084, .084)), ((s * .50, 0, .778), (.05, .074, .073))])
            hull(bm, [((s * .50, 0, .778), (.05, .074, .070)), ((s * .60, 0, .782), (.06, .075, .056))])
            for y in (-.052, 0, .052):  # 指
                hull(bm, [((s * .60, y, .782), (.05, .03, .045)), ((s * (.676 if y == 0 else .664), y, .776), (.030, .029, .036))])
            hull(bm, [((s * .53, -.045, .745), .036), ((s * .585, -.072, .722), .032)])  # 親指
            loft(bm, [((s * x, y, z), (rx, 0, 0), (0, ry, 0)) for z, x, rx, y, ry in LEG])
            for dx in (-.062, 0, .062):  # 足の指
                hull(bm, [((s * .152 + dx, -.04, .052), (.038, .06, .054)), ((s * .152 + dx, -.108 - (.010 if dx == 0 else 0), .050), (.036, .032, .048))])

    o = melt("mesh_body", solid, "skin", 13200, 0.006, 22, None, lambda co: step(.13, .24, co.z) * (1 - step(.40, .52, co.z)), 110)
    for v in o.data.vertices:  # 足裏を平らにする
        v.co.z = max(v.co.z, 0.004) - 0.004
    # 腹の色分け。表面に沿う薄い 1 枚
    tree, bm, rings = tree_of(o), bmesh.new(), []
    for k in range(9):
        t = max(k / 8, .02)
        ring = []
        for i in range(48):
            a = 2 * math.pi * i / 48
            z = .545 + .228 * t * math.sin(a)
            x = .190 * t * math.cos(a) * (1 - .10 * math.sin(a))
            p, n, *_ = tree.ray_cast(V((x, -2, z)), V((0, 1, 0)))
            ring.append(bm.verts.new(p + n * (.006 if k < 8 else .003)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for i in range(48):
            bm.faces.new((a[i], b[i], b[(i + 1) % 48], a[(i + 1) % 48]))
    bm.faces.new(rings[0])
    return o, obj("mesh_belly", bm, "belly", 0)


def weigh(o):
    """近い骨ほど重くする。腕と脚は、軸に沿った位置で混ぜる。"""
    B = {b["name"]: conv(b["position"]) for b in RIG["bones"]}
    g = {n: o.vertex_groups.new(name=n) for n in B}
    for v in o.data.vertices:
        p, w = v.co, {}
        side = "left" if p.x > 0 else "right"
        x = abs(p.x)
        arm = step(.13, .23, x) * step(.60, .70, p.z)
        leg = (1 - step(.24, .42, p.z)) * step(-.02, .06, x)
        if arm:
            lo, ha = step(.27, .365, x), step(.46, .54, x)
            w[side + "UpperArm"], w[side + "LowerArm"], w[side + "Hand"] = arm * (1 - lo), arm * lo * (1 - ha), arm * lo * ha
        rest = 1 - arm
        if leg:
            lo, ft = 1 - step(.16, .25, p.z), 1 - step(.07, .13, p.z)
            toe = 1 - step(-.10, -.04, p.y)
            w[side + "UpperLeg"], w[side + "LowerLeg"] = rest * leg * (1 - lo), rest * leg * lo * (1 - ft)
            w[side + "Foot"], w[side + "Toes"] = rest * leg * lo * ft * (1 - toe), rest * leg * lo * ft * toe
        rest *= 1 - leg
        sp, ch = step(.33, .48, p.z), step(.55, .72, p.z)
        w["hips"], w["spine"], w["chest"] = rest * (1 - sp), rest * sp * (1 - ch), rest * sp * ch
        for n, k in w.items():
            if k > .004:
                g[n].add([v.index], k, "REPLACE")


def armature():
    a = bpy.data.objects.new("rig", bpy.data.armatures.new("rig"))
    bpy.context.collection.objects.link(a)
    bpy.context.view_layer.objects.active = a
    bpy.ops.object.mode_set(mode="EDIT")
    for b in RIG["bones"]:  # すべて上向きにすると、glTF での回転が 0 になる
        e = a.data.edit_bones.new(b["name"])
        e.head = conv(b["position"])
        e.tail, e.roll = e.head + V((0, 0, .06)), 0
        if b["parent"]:
            e.parent = a.data.edit_bones[b["parent"]]
    bpy.ops.object.mode_set(mode="OBJECT")
    return a


def socket(name, arm=None, at=None):
    e = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(e)
    e.empty_display_size = .03
    if arm:
        e.parent, e.parent_type = arm, "BONE"
        e.parent_bone = next(s["parent"] for s in RIG["sockets"] if s["name"] == name)
        bpy.context.view_layer.update()
    e.matrix_world = Matrix.Translation(at or SOCKET[name])
    return e


# ---------- 見本の画素から座標へ ----------
# 三面図を拡大した画像の画素を、そのまま輪郭に使う。左右対称の部品は +X 側だけ作って写す

S = lambda x, y: ((x - 615) / 1401, (2451 - y) / 1401)  # 横顔(3 倍)。(Y, Z)
F = lambda x, y: ((x - 600) / 1167.5, (2042.5 - y) / 1167.5)  # 正面(2.5 倍)。(X, Z)
R = lambda x, y: ((495 - x) / 1401, (1296 - y) / 1401)  # 背中(3 倍)。(X, Z)
W = lambda x, y: ((x - 1500) / 1868, (1868 - y) / 1868)  # 手首(4 倍)。(X, Z)


def center(p):
    return sum(a for a, _ in p) / len(p), sum(b for _, b in p) / len(p)


def side(name, px, depth, key, x, yaw=0.0, lean=0.0, conv=S, **k):
    """横から見た輪郭を、外向き(+X)に厚くする。yaw で正面側へ向ける。"""
    p = [conv(*q) for q in px]
    cy, cz = center(p)
    c, s = math.cos(yaw), math.sin(yaw)
    return slab(name, [((a - cy) / c, b - cz) for a, b in p], depth, key, (x, cy, cz), (c, -s, -lean), (s, c, 0), **k)


def front(name, px, depth, key, y, conv=F, tilt=0.0, **k):
    p = [conv(*q) for q in px]
    cx, cz = center(p)
    return slab(name, [(a - cx, b - cz) for a, b in p], depth, key, (cx, y, cz), (0, -1, tilt), (1, 0, 0), **k)


def rear(name, px, depth, key, y, tilt=0.0, turn=0.0, **k):
    p = [R(*q) for q in px]
    cx, cz = center(p)
    return slab(name, [(cx - a, b - cz) for a, b in p], depth, key, (cx, y, cz), (turn, 1, tilt), (-1, turn, 0), **k)


def mirror(objs):
    out = []
    for o in objs:
        me = o.data.copy()
        me.transform(Matrix.Scale(-1, 4, (1, 0, 0)))
        me.flip_normals()
        n = bpy.data.objects.new(o.name, me)
        bpy.context.collection.objects.link(n)
        out.append(n)
    return out


def bolt(at, axis, r=.0065, key="steel"):
    return lathe("bolt", [(r, 0), (r, .0025), (r * .7, .0045)], key, at, axis, 8)


# ---------- バイザー ----------

A, B, Z0 = .418, .412, 1.215


def arc(x):
    """正面から見た x を、曲面に沿った長さ(m)に直す。輪郭はこの長さで補間する。側面でも線がまっすぐ出る。"""
    return math.copysign(math.asin(min(1, abs(x) / A)) * .415, x)


def dome(u, z, lift=0.0):
    """バイザーの曲面。(曲面に沿った長さ, 高さ) の位置と、外向き。"""
    k = 1 - 3.0 * (z - Z0) ** 2
    s, c = math.sin(u / .415), math.cos(u / .415)
    n = V((s / A, -c / B, 1.1 * (z - Z0) / A)).normalized()
    return V((A * k * s, -B * k * c, z)) + n * lift, n


def soften(poly, d=.012):
    """角だけを短く丸める。辺はまっすぐのまま。"""
    out, n = [], len(poly)
    for i in range(n):
        a, b, c = V(poly[i - 1]), V(poly[i]), V(poly[(i + 1) % n])
        u, w = a - b, c - b
        p, q = b + u.normalized() * min(d, u.length * .4), b + w.normalized() * min(d, w.length * .4)
        out += [p, (p + q + b * 2) / 4, q]
    return out


def dense(loop, step=.028, count=None):
    out = []
    for i, a in enumerate(loop):
        b = loop[(i + 1) % len(loop)]
        c = count[i] if count else max(1, round((b - a).length / step))
        out += [a.lerp(b, k / c) for k in range(c)]
    return out


def _edge(line, x, pick):
    hits = []
    for a, b in zip(line, line[1:] + line[:1]):
        if (a[0] - x) * (b[0] - x) <= 0 and a[0] != b[0]:
            hits.append(a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0]))
    return pick(hits)


def patch(name, poly, key, lo, hi, cols=8, rows=1, uv=False):
    """曲面に沿う板。lo から hi までの厚みを持つ。"""
    if not uv:
        poly = [(arc(x), z) for x, z in poly]
    x0, x1 = min(p[0] for p in poly) + 1e-4, max(p[0] for p in poly) - 1e-4
    xs = sorted({round(x0 + (x1 - x0) * i / cols, 5) for i in range(cols + 1)} | {round(min(x1, max(x0, p[0])), 5) for p in poly})
    bm = bmesh.new()
    layer = bm.loops.layers.uv.new("UVMap") if uv else None
    grid, flat = [], {}
    for x in xs:
        a, b = _edge(poly, x, min), _edge(poly, x, max)
        col = []
        for j in range(rows + 1):
            z = a + (b - a) * j / rows
            v = bm.verts.new(dome(x, z, hi)[0])
            flat[v] = (x, z)
            col.append(v)
        grid.append(col)
    for a, b in zip(grid, grid[1:]):
        for j in range(rows):
            f = bm.faces.new((a[j], b[j], b[j + 1], a[j + 1]))
            if uv:
                for l in f.loops:
                    l[layer].uv = (flat[l.vert][0] / .92 + .5, (flat[l.vert][1] - 1.0325) / .35)
    if lo is not None:
        loop = [c[0] for c in grid] + grid[-1][1:] + [c[-1] for c in grid[-2::-1]] + grid[0][-2:0:-1]
        low = [bm.verts.new(dome(*flat[v], lo)[0]) for v in loop]
        for i in range(len(loop)):
            j = (i + 1) % len(loop)
            bm.faces.new((low[i], low[j], loop[j], loop[i]))
    return obj(name, bm, key, 40, recalc=False)


def stroke(name, pts, key, w=.0028, lift=.010, h=.0025):
    d, pts = [], [(arc(x), z) for x, z in pts]
    for a, b in zip(pts, pts[1:]):
        c = max(1, int(math.dist(a, b) / .035))
        d += [(a[0] + (b[0] - a[0]) * k / c, a[1] + (b[1] - a[1]) * k / c) for k in range(c)]
    q = [dome(x, z, lift) for x, z in d + [pts[-1]]]
    return sweep(name, [p for p, _ in q], [(-w, 0), (w, 0), (w, h), (-w, h)], key, [n for _, n in q])


def visor():
    outer = [(0, 1.386), (.1055, 1.386), (.233, 1.378), (.518, 1.337), (.546, 1.306), (.528, 1.166), (.489, 1.114), (.277, 1.042), (.200, 1.045), (.060, 1.118), (0, 1.123)]
    inner = [(0, 1.343), (.1005, 1.343), (.212, 1.340), (.455, 1.318), (.470, 1.296), (.466, 1.188), (.436, 1.143), (.281, 1.078), (.205, 1.082), (.066, 1.143), (0, 1.148)]
    full = lambda h: h + [(-x, z) for x, z in h[-2:0:-1]]
    a, b = soften(full(outer)), soften(full(inner))
    count = [max(1, round((a[(i + 1) % len(a)] - a[i]).length / .030)) for i in range(len(a))]
    a, b = dense(a, count=count), dense(b, count=count)
    # 枠の断面。外の壁、面取り、稜線、内側への落ち込み
    bm, rings = bmesh.new(), []
    for t, lift in ((.04, -.022), (0, .011), (.10, .022), (.55, .025), (.90, .015), (1.0, .003)):
        rings.append([bm.verts.new(dome(*p.lerp(q, t), lift)[0]) for p, q in zip(a, b)])
    n = len(a)
    for r0, r1 in zip(rings, rings[1:] + rings[:1]):
        for i in range(n):
            bm.faces.new((r0[i], r0[(i + 1) % n], r1[(i + 1) % n], r1[i]))
    made = [obj("visor_frame", bm, "slate", 24, weighted=True),
            patch("visor_screen", [tuple(p) for p in soften(full([(x * 1.012, z + (.004 if z > 1.2 else -.004)) for x, z in inner]))], "screen", None, .004, 26, 8, True)]
    # 眉間の板。暗い台、白い板、暗い差し込みの 3 段
    sym = lambda h: h + [(-x, z) for x, z in h[::-1]]
    made += [patch("brow_base", sym([(.143, 1.350), (.118, 1.318), (.060, 1.274)]), "slate", .003, .012, 10),
             patch("brow_shell", sym([(.143, 1.391), (.143, 1.381), (.119, 1.351), (.096, 1.327)]), "shell", .008, .029, 10),
             patch("brow_core", sym([(.097, 1.387), (.095, 1.383), (.074, 1.354)]), "dark", .026, .032, 8)]
    half = [patch("trim_top", [(.150, 1.386), (.2227, 1.379), (.226, 1.352), (.137, 1.354)], "glow", .018, .0285, 3),
            stroke("trim_low", [(.383, 1.150), (.366, 1.112), (.312, 1.082), (.309, 1.094)], "glow", .0042, .0225, .003),
            stroke("brow_led", [(.082, 1.361), (.068, 1.361)], "glow", .003, .032, .0015),
            stroke("line_a", [(.163, 1.334), (.124, 1.294), (.073, 1.294), (.0557, 1.274)], "glow", .0028, .0125),
            stroke("tick_a", [(.201, 1.332), (.1756, 1.303)], "amber"), stroke("tick_b", [(.1816, 1.332), (.156, 1.303)], "amber"),
            stroke("line_b", [(.300, 1.312), (.357, 1.299), (.363, 1.276)], "amber"), stroke("tick_c", [(.350, 1.290), (.338, 1.292)], "amber"),
            stroke("line_c", [(.356, 1.172), (.327, 1.152), (.314, 1.126), (.278, 1.110)], "amber"),
            stroke("tick_d", [(.2627, 1.118), (.250, 1.095)], "amber"),
            # こめかみの金具。白い六角、暗い差し込み、細い光
            side("bracket", [(350, 692), (430, 645), (560, 648), (560, 822), (432, 822), (350, 772)], .026, "shell", .406, .30, bevel=.006, top=.93),
            side("bracket_in", [(416, 700), (446, 684), (540, 684), (540, 782), (446, 782), (416, 752)], .009, "slate", .4305, .30, bevel=.004, top=.90),
            side("bracket_slot", [(454, 708), (462, 708), (462, 756), (454, 756)], .002, "dark", .4405, .30, bevel=0),
            side("bracket_led", [(369, 703), (384, 703), (384, 760), (369, 760)], .003, "glow", .4175, .30, bevel=0)]
    made += half + mirror(half)
    made.append(stroke("nose_line", [(-.0685, 1.158), (-.0445, 1.178), (.0445, 1.178), (.0685, 1.158)], "amber", .0026))
    return made


# ---------- ヘッドセット ----------

def headset():
    C, X = V((.394, .048, 1.193)), V((1, 0, 0))

    def arc(name, r, x, a0, a1, w, key, n=11):
        p = [C + V((x, r * math.cos(t), r * math.sin(t))) for t in (math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1))]
        return sweep(name, p, rect(w, .003), key, [X] * len(p))

    def on_skull(y, z, lift):
        w, f, b = (abs(v) * PX for v in look(SKULL_T, 997 - z / PX))
        x = w * max(0, 1 - (abs(y - (b - f) / 2) / ((b + f) / 2)) ** ROUND) ** (1 / ROUND)
        p, e = V((x, y, z)), .004
        n = V([skull_in(p + d) - skull_in(p - d) for d in (V((e, 0, 0)), V((0, e, 0)), V((0, 0, e)))]).normalized()
        return p + n * lift, n

    half = [
        lathe("cushion", [(.112, 0), (.1285, .008), (.1285, .034), (.121, .044), (.106, .046)], "dark", C, X, 24),
        lathe("ring", [(.1045, .042), (.1045, .062), (.099, .073), (.084, .076), (.079, .068)], "shell", C, X, 24),
        lathe("dial", [(.0775, .064), (.0775, .078), (.072, .083), (.052, .083), (.049, .080)], "dark", C, X, 20),
        arc("cup_led_a", .1095, .0455, 108, 200, .0036, "glow"), arc("cup_led_b", .1095, .0455, 212, 318, .0036, "glow"), arc("cup_led_c", .1095, .0455, -28, -4, .0036, "glow", 4),
        # 中心から右上へのびる白いつまみ
        side("pointer", [(650, 790), (662, 762), (728, 678), (790, 722), (712, 812), (684, 822), (660, 812)], .013, "shell", C.x + .080, bevel=.004, top=.95),
        side("pointer_slot", [(728, 706), (748, 684), (764, 696), (744, 738), (726, 730)], .0025, "steel", C.x + .0925, bevel=0),
        side("pointer_led", [(668, 784), (682, 776), (694, 788), (680, 802)], .003, "glow", C.x + .0925, bevel=0),
        side("notch", [(724, 622), (752, 612), (802, 650), (788, 676)], .058, "dark", C.x + .022, bevel=.003),
        side("notch_low", [(728, 834), (742, 826), (756, 838), (742, 852)], .004, "dark", C.x + .083, bevel=.001),
        # つり下げの留め具
        side("yoke", [(592, 566), (686, 554), (700, 612), (596, 626)], .034, "slate", C.x + .008, 0, .25, bevel=.005, top=.95),
        side("yoke_in", [(618, 572), (668, 566), (658, 588), (630, 592)], .003, "dark", C.x + .044, 0, .25, bevel=0),
        # アンテナ。暗い刃と、後ろの光る刃
        side("ant_base", [(750, 592), (764, 548), (868, 396), (896, 394), (836, 546), (854, 592), (806, 634), (764, 622)], .024, "slate", .452, 0, -.12, bevel=.004, top=.96),
        side("ant_glow", [(836, 548), (884, 384), (920, 334), (955, 350), (948, 384), (856, 580)], .014, "glow", .457, 0, -.12, bevel=.004, top=.94),
        bolt((.476, *S(793, 584)), X, .010), bolt((.480, *S(793, 584)), X, .005, "dark"),
    ]
    tube = [(.446, *S(862, 618)), (.447, *S(896, 650)), (.446, *S(900, 690)), (.440, *S(876, 726)), (.434, *S(846, 736))]
    half += [sweep("cable", curve(tube, 4), circle(.0082, 7), "tube", [X] * 17),
             lathe("cable_cap", [(.012, -.008), (.013, .010), (.010, .014)], "steel", tube[0], V(tube[1]) - V(tube[0]), 10),
             lathe("cable_cap", [(.012, -.010), (.013, .010), (.010, .014)], "steel", tube[-1], V(tube[-2]) - V(tube[-1]), 10)]
    # ここから下は耳の箱。耳の形が違う頭では隠せるように、別の節(ear_unit)にする
    cup, half = half, []
    # 頭の帯。留め具から耳の前の台まで
    line = [on_skull(y, z, .001) for y, z in (S(645, 560), S(634, 520), S(626, 480), S(616, 440))]
    half.append(sweep("strap", [p for p, _ in line], band(.030, .014), "ash", [n for _, n in line]))
    # 台と、耳の中へ入る箱
    p, n = on_skull(-.022, 1.480, -.004)
    down = V((.70, .10, -.72))
    half.append(slab("ear_plate", [(-.094, -.020), (-.080, -.050), (-.050, -.056), (.050, -.040), (.082, -.034), (.086, .036), (-.030, .044), (-.094, .036)], .021, "ash", p, n, down, bevel=.005, top=.94))
    m = frame(n, down)
    for u, v in ((-.076, -.030), (.066, -.022)):
        half.append(bolt(p + m @ V((u, v, .020)), n, .0065))
    # 箱。窓は正面でなく、外へ約 22 度向く。横から見ると、上面、窓、側面の 3 面が見える
    hood = [(866, 262), (885, 236), (950, 201), (1012, 236), (1026, 262), (1004, 346), (975, 352)]
    hn, hx = V((.376, -.927, 0)), V((.927, .376, 0))

    def hooded(name, px, depth, key, lift, **k):
        q = [V((x, (-25 + 26 * (u - 866) / 160) * PX, z)) for u, (x, z) in ((u, F(u, v)) for u, v in px)]
        c = sum(q, V()) / len(q)
        return slab(name, [((v - c).dot(hx), v.z - c.z) for v in q], depth, key, c + hn * lift, hn, hx, **k)

    cx, cz = sum(x for x, _ in hood) / 7, sum(y for _, y in hood) / 7
    inset = lambda k: [(cx + (x - cx) * k, cz + (y - cz) * k) for x, y in hood]
    half.append(hooded("hood", hood, .044, "ash", -.044, bevel=.006, top=.93))
    half.append(hooded("hood_rim", inset(.80), .002, "steel", -.0005, bevel=0))
    half.append(hooded("hood_in", inset(.72), .002, "dark", .0005, bevel=0))
    for k in range(3):
        x, y = 944 - k * 12, 236 + k * 16
        half.append(hooded("hood_led", [(x - 4, y - 3), (x, y - 7), (x + 48 - k * 6, y + 33 - k * 2), (x + 44 - k * 6, y + 38 - k * 2)], .002, "glow", .0020, bevel=0))
    unit, made = half + mirror(half), cup + mirror(cup)
    # 頭頂の帯。耳の間だけに出す
    top = []
    for i in range(10):
        a = math.radians(90 + (i / 9 - .5) * 47)
        q = skull_at(V((math.cos(a), .03, math.sin(a))))
        top.append((q, V((q.x * .9, 0, q.z - 1.20)).normalized()))
    made.append(sweep("top_band", [q + u * .001 for q, u in top], [(-.028, 0), (-.028, .015), (-.022, .022), (.022, .022), (.028, .015), (.028, 0)], "slate", [u for _, u in top]))
    # マイクは左だけ
    arm = [(.414, *S(536, 926)), (.408, *S(508, 962)), (.385, *S(456, 1004)), (.352, *S(396, 1028))]
    a, d = V((.356, *S(402, 1028))), V((-.058, -.062, .002))
    made += [side("mic_mount", [(520, 906), (556, 884), (600, 936), (560, 966)], .030, "dark", C.x + .004, bevel=.004),
             lathe("mic_joint", [(.016, -.014), (.019, -.010), (.019, .014), (.014, .020)], "slate", arm[0], V(arm[1]) - V(arm[0]), 12),
             sweep("mic_arm", curve(arm, 4), circle(.0105, 6), "dark"),
             lathe("mic", [(.012, 0), (.0195, .005), (.0205, .010), (.0205, .058), (.015, .066)], "slate", a, d, 14),
             lathe("mic_led", [(.0208, .015), (.0215, .016), (.0215, .0185), (.0208, .0195)], "amber", a, d, 14)]
    return made, unit


# ---------- バックパック ----------

Q = lambda u, v: ((675 - u) / 2335, (2160 - v) / 2335)  # 背中(5 倍)。(X, Z)
T = lambda x, y: ((x - 1005) * PX, (972 - y) * PX)  # 横の元画像。(Y, Z)


class Lean:
    """横から見た斜めの面。元画像の 2 点を通る。高さから奥行きを出す。"""

    def __init__(self, a, b):
        (y0, z0), (y1, z1) = T(*a), T(*b)
        self.k = (y1 - y0) / (z1 - z0)
        self.c = y0 - self.k * z0

    def __call__(self, z):
        return self.c + self.k * z


def wedge(name, near, far, lo, hi, key, bevel=.006, conv=Q):
    """体側と外側で、輪郭も傾きも違う箱。near と far は同じ数の点。"""
    bm = bmesh.new()
    lower = [bm.verts.new((x, lo(z), z)) for x, z in (conv(*q) for q in near)]
    upper = [bm.verts.new((x, hi(z), z)) for x, z in (conv(*q) for q in far)]
    bm.faces.new(lower)
    bm.faces.new(upper[::-1])
    n = len(near)
    for i in range(n):
        bm.faces.new((lower[i], upper[i], upper[(i + 1) % n], lower[(i + 1) % n]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bevel:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=1, profile=.6, affect="EDGES", clamp_overlap=True)
    return obj(name, bm, key, 50, weighted=True)


def backpack(trunk):
    inner, back = Lean((1090, 585), (1107, 710)), Lean((1135, 590), (1157, 665))  # 羽の体側と外側
    ridge = Lean((1155, 597), (1176, 662))  # 中央の板の外側

    def on(face, name, px, depth, key, lift=0.0, conv=Q, **k):
        """傾いた面に貼る板。"""
        p = [conv(*q) for q in px]
        cx, cz = center(p)
        n = V((0, 1, -face.k)).normalized()
        return slab(name, [(cx - a, (b - cz) * math.hypot(1, face.k)) for a, b in p], depth, key, V((cx, face(cz), cz)) + n * lift, n, (-1, 0, 0), **k)

    near = [(492, 190), (335, 215), (298, 250), (258, 580), (213, 700), (240, 815), (330, 845), (508, 845)]
    far = [(492, 235), (384, 262), (366, 300), (328, 600), (292, 632), (300, 655), (470, 728), (508, 742)]
    half = [
        wedge("wing", near, far, inner, back, "shell", .006),
        wedge("harness", [(486, 212), (335, 236), (292, 290), (262, 600), (236, 700), (262, 838), (330, 858), (500, 858)], [(486, 212), (335, 236), (292, 290), (262, 600), (236, 700), (262, 838), (330, 858), (500, 858)],
              Lean((1074, 580), (1094, 712)), Lean((1093, 585), (1110, 710)), "dark", .004),
        on(back, "vent", [(414, 322), (492, 296), (496, 522), (404, 468)], .005, "slate", -.001, bevel=.002),
        on(back, "vent_in", [(432, 334), (490, 314), (492, 502), (424, 458)], .002, "dark", .0035, bevel=0),
    ]
    for k in range(3):
        half.append(on(back, "vent_bar", [(438, 352 + k * 44), (446, 340 + k * 44), (490, 372 + k * 44), (490, 394 + k * 44)], .003, "steel", .0050, bevel=0))
    for k in range(2):
        half.append(on(back, "slot", [(350, 560 + k * 34), (358, 552 + k * 34), (440, 592 + k * 34), (434, 602 + k * 34)], .0015, "slate", .0002, bevel=0))
    half.append(slab("tag", rect(.0145, .0070), .0015, "slate", (.112, .2335, .8262), (0, .35, .94), (1, 0, 0), bevel=0))
    # 下の面。噴射口が出る、暗いくぼみ
    low = [V((Q(*q)[0], f(Q(*q)[1]), Q(*q)[1])) for q, f in ((near[5], inner), (near[7], inner), (far[7], back), (far[5], back))]
    m = sum(low, V()) / 4
    n = (low[1] - low[0]).cross(low[3] - low[0]).normalized()
    n = -n if n.z > 0 else n
    ax = (low[1] - low[0]).normalized()
    half.append(slab("jet_bay", [((q - m).dot(ax) * .82, (q - m).dot(n.cross(ax)) * .78) for q in low], .003, "dark", m, n, ax, bevel=0))
    # 横の面。丸い溝と、光る管
    corner = lambda q, face: V((Q(*q)[0], face(Q(*q)[1]), Q(*q)[1]))
    a, b, c, d = corner(near[2], inner), corner(near[3], inner), corner(far[2], back), corner(far[3], back)
    o, n = (a + b + c + d) / 4, ((c + d) - (a + b)).cross((b + d) - (a + c)).normalized()
    n = n if n.x > 0 else -n
    along = V((0, 1, 0)) - n * n.y
    along.normalize()

    def flank(x, y, lift=0.0):
        """横の元画像の点を、羽の横の面へ写す。"""
        q = V((0, *T(x, y)))
        q.x = o.x - (n.y * (q.y - o.y) + n.z * (q.z - o.z)) / n.x
        return q + n * lift

    def capsule(name, rad, depth, key, lift, bevel=0):
        e0, e1 = V((1113, 621)), V((1123, 657))
        axis = (e1 - e0).normalized()
        px = []
        for e, base in ((e1, 0), (e0, math.pi)):
            for i in range(7):
                t = base + math.pi * (i / 6 - .5)
                px.append(e + axis * rad * math.cos(t) + V((-axis.y, axis.x)) * rad * math.sin(t))
        pts = [flank(*q) for q in px]
        m, up = sum(pts, V()) / len(pts), n.cross(along)
        return slab(name, [((q - m).dot(along), (q - m).dot(up)) for q in pts], depth, key, m + n * lift, n, along, bevel=bevel)

    half += [capsule("groove", 17, .0055, "slate", -.001, .003), capsule("groove_in", 11.5, .002, "dark", .0035)]
    path = [flank(1114, 624, -.004), flank(1114.5, 627, .022), flank(1118, 639, .034), flank(1121.5, 651, .022), flank(1122, 654, -.004)]
    half += [sweep("pipe", curve(path, 3), circle(.0095, 7), "tube", [V((0, 1, 0))] * 13)]
    for e in ((1114, 624), (1122, 654)):
        half.append(lathe("pipe_cap", [(.0175, .003), (.0175, .010), (.0140, .015), (.0105, .015)], "slate", flank(*e), n, 12))
    # 噴射口。首、筋の入った筒、太い口金、奥の光
    a, d = V((.138, *T(1133, 685))), V((.24, .43, -.87)).normalized()
    half += [lathe("jet_neck", [(.047, -.022), (.047, .002), (.040, .004)], "dark", a, d, 16),
             lathe("jet", [(.037, .000), (.040, .006), (.040, .034), (.048, .038), (.050, .043), (.050, .072), (.047, .076), (.041, .076), (.036, .050)], "steel", a, d, 18),
             lathe("jet_led", [(.0365, .056), (.020, .048)], "glow", a, d, 16)]
    f = frame(d)
    for k in range(12):
        w = f @ V((math.cos(k * math.pi / 6), math.sin(k * math.pi / 6), 0))
        half.append(slab("jet_rib", rect(.0026, .011), .0022, "dark", a + d * .021 + w * .0390, w, d.cross(w), bevel=0))
    made = half + mirror(half)
    core = [(383, 122), (402, 106), (588, 106), (607, 122), (598, 300), (560, 338), (578, 424), (548, 432), (530, 388), (460, 388), (442, 432), (412, 424), (430, 338), (392, 300)]
    peak = [(418, 176), (430, 164), (560, 164), (572, 176), (564, 300), (544, 338), (556, 408), (544, 416), (526, 384), (464, 384), (446, 416), (434, 408), (446, 338), (426, 300)]
    made += [
        wedge("core_base", [(398, 150), (592, 150), (604, 440), (560, 542), (430, 542), (386, 440)], [(410, 190), (580, 190), (590, 432), (552, 534), (438, 534), (400, 432)], Lean((1090, 580), (1112, 712)), Lean((1141, 600), (1166, 682)), "dark", .006, R),
        wedge("core", core, peak, Lean((1105, 575), (1140, 690)), ridge, "shell", .005, R),
slab("cap", [T(*q) for q in [(1097, 580), (1103, 566), (1110, 566), (1142, 580), (1147, 592), (1120, 594)]], .104, "ash", (-.052, 0, 0), (1, 0, 0), (0, 1, 0), bevel=.006),
        on(Lean((1141, 600), (1166, 682)), "core_led", [(640, 662), (712, 662), (706, 686), (646, 686)], .004, "glow", 0, bevel=0),
        on(Lean((1141, 600), (1166, 682)), "grill", [(604, 784), (752, 784), (748, 880), (610, 880)], .010, "slate", -.004, bevel=.002),
    ]
    for k in range(4):
        made.append(on(Lean((1141, 600), (1166, 682)), "grill_bar", [(618, 798 + k * 20), (738, 798 + k * 20), (738, 808 + k * 20), (618, 808 + k * 20)], .002, "dark", .0055, bevel=0))
    lines = [on(ridge, "core_slit", [(608, 552), (624, 552), (624, 602), (608, 602)], .0025, "glow", 0, bevel=0),
             on(ridge, "panel_line", [(566, 302), (622, 328), (622, 398), (574, 414), (574, 409), (617, 394), (617, 331), (566, 307)], .001, "slate", 0, bevel=0)]
    made += lines + mirror(lines)
    for s in (-1, 1):  # 肩ひも。体の表面に沿わせる
        pts = []
        for i in range(36):
            t = 2 * math.pi * i / 36
            if math.sin(t) > .15:  # 肩の上
                goal = V((s * .135, 0, .76))
                far = goal + V((0, math.cos(t), math.sin(t)))
            else:  # 脇の下。横の見本の輪に合わせ、真横から体へ当てる
                goal = V((0, .026 + .158 * math.cos(t), .732 + .144 * math.sin(t)))
                far = goal + V((s * .6, 0, 0))
            hit = trunk.ray_cast(far, (goal - far).normalized())[0]
            pts.append(hit or trunk.find_nearest(goal + V((s * .10, 0, 0)))[0])
        for _ in range(3):  # ならしては体の表面へ戻す
            for _ in range(3):
                pts = [(pts[i - 1] + pts[i] * 2 + pts[(i + 1) % 36]) / 4 for i in range(36)]
            pts = [trunk.find_nearest(p)[0] for p in pts]
        ups = [trunk.find_nearest(p)[1] for p in pts]
        for _ in range(6):
            pts = [(pts[i - 1] + pts[i] * 4 + pts[(i + 1) % 36]) / 6 for i in range(36)]
            ups = [(ups[i - 1] + ups[i] * 2 + ups[(i + 1) % 36]).normalized() for i in range(36)]
        made.append(sweep("strap", [p + u * .003 for p, u in zip(pts, ups)], [(-.024, 0), (-.023, .013), (-.016, .010), (.016, .010), (.023, .013), (.024, 0)], "dark", ups, True))
        # 留め具。横の見本の位置に、いちばん近い点へ付ける
        for x, y, w, h, key in ((956, 657, .030, .012, "ash"), (1080, 684, .030, .014, "ash"), (948, 609, .022, .018, "ash")):
            at = V(T(x, y))
            i = min((i for i in range(36)), key=lambda i: (V((pts[i].y, pts[i].z)) - at).length + (9 if abs(pts[i].x) < .05 else 0))
            side_ = (pts[(i + 1) % 36] - pts[i - 1]).cross(ups[i])
            made.append(slab("clip", octo(w, h, .004), .010, key, pts[i] + ups[i] * .010, ups[i], side_, bevel=.003))
            if y == 609:
                made.append(slab("clip_led", rect(.008, .006), .002, "tube", pts[i] + ups[i] * .0195, ups[i], side_, bevel=0))
    return made


# ---------- 尻尾 ----------

TAIL = [V((0, .232, .415)), V((0, .290, .415)), V((-.026, .381, .293)), V((-.086, .460, .193)), V((-.203, .589, .161)), V((-.320, .690, .178))]


def tail():
    """節ごとに分けて返す。0 は付け根、1〜4 は関節から先。"""
    p, Y = TAIL, V((0, 1, 0))
    parts = [[lathe("root", [(.060, -.03), (.074, -.016), (.075, .004), (.069, .013), (.060, .015), (.055, .006)], "slate", p[0], Y, 28),
              lathe("root_in", [(.056, -.01), (.056, .004), (.040, .002)], "dark", p[0], Y, 24),
              lathe("root_core", [(.030, 0), (.028, .040)], "steel", p[0], Y, 14)]]
    for i in range(1, 5):
        a, b = p[i], p[i + 1]
        d, L = (b - a).normalized(), (b - a).length
        hinge = d.cross(V((0, 0, 1))).normalized()
        up = hinge.cross(d)
        r = .0345 - .0018 * i
        g = [lathe("drum", [(r * .82, -.034), (r, -.030), (r, .030), (r * .82, .034)], "slate", a, hinge, 18)]
        for q in (hinge, -hinge):
            g.append(lathe("cap", [(r * .66, .032), (r * .66, .037), (r * .52, .037), (r * .50, .0345), (r * .32, .0345), (r * .30, .038)], "steel", a, q, 14))
        g.append(lathe("core", [(.021, 0), (.021, L * .98 if i < 4 else .09)], "dark", a, d, 10))
        lo, hi = r * .72, L - r * .92
        if i < 4:
            for k in (1, -1):  # 上下 2 枚の白い殻。間に光がのぞく
                shell = [(-.034, .0075), (.034, .0075), (.036, .017), (.024, .035), (-.024, .035), (-.036, .017)]
                g.append(slab("shell", [(u, v * k) for u, v in shell], hi - lo, "shell", a + d * lo, d, hinge, bevel=.0045))
            for q in (hinge, -hinge):
                g.append(slab("led", rect((hi - lo) * .24, .0042), .004, "glow", a + d * (lo + hi) / 2 + q * .0215, q, d, bevel=0))
        else:
            g += [lathe("tip", [(.028, .018), (.037, .028), (.0405, .044), (.0405, .104), (.036, .114), (.034, .118), (.031, .114)], "slate", a, d, 20),
                  lathe("tip_ring", [(.0412, .096), (.0418, .098), (.0418, .102), (.0412, .104)], "steel", a, d, 20),
                  lathe("tip_led", [(.0305, .113), (.026, .122), (.012, .126)], "glow", a, d, 16)]
            for q in (up, hinge, -hinge):
                g.append(slab("tip_bar", rect(.018, .0042), .004, "glow", a + d * .068 + q * .0395, q, d, bevel=0))
        parts.append(g)
    return parts


# ---------- 手首 ----------

def cuff(s):
    """手首にまたがる鞍形の板。向こう側も同じ形。"""
    zc = .778

    def saddle(name, r, t, grow, key):
        rows = [(8, .439, .510), (26, .432, .520), (40, .412, .534), (47, .385, .578), (66, .372, .583), (90, .370, .583)]
        rows += [(180 - a, x0, x1) for a, x0, x1 in rows[-2::-1]]
        bm, up, lo = bmesh.new(), [], []
        for k, (a, x0, x1) in enumerate(rows):
            a = math.radians(a + (-6 if k == 0 else 6 if k == len(rows) - 1 else 0) * (grow > 0))
            x0, x1 = x0 - grow, x1 + grow
            for out, rr, e in ((up, r + t, .004), (lo, r, 0)):
                out.append([bm.verts.new((s * (x0 + e + (x1 - x0 - 2 * e) * j / 3), -rr * math.cos(a), zc + rr * math.sin(a))) for j in range(4)])
        for g in (up, lo):
            for p, q in zip(g, g[1:]):
                for j in range(3):
                    bm.faces.new((p[j], p[j + 1], q[j + 1], q[j]))
        ring = lambda g: g[0] + [x[-1] for x in g[1:]] + g[-1][-2::-1] + [x[0] for x in g[-2:0:-1]]
        p, q = ring(up), ring(lo)
        for i in range(len(p)):
            bm.faces.new((p[i], p[(i + 1) % len(p)], q[(i + 1) % len(p)], q[i]))
        return obj(name, bm, key, 40)

    loop, ups = [], []
    for i in range(28):
        t = 2 * math.pi * i / 28
        u = V((0, math.cos(t), math.sin(t)))
        loop.append(V((s * .474, u.y * .0765, zc + u.z * .0755)))
        ups.append(u)
    made = [sweep("band", loop, [(-.033, 0), (-.033, .009), (-.026, .0105), (.026, .0105), (.033, .009), (.033, 0)], "dark", ups, True),
            saddle("saddle_under", .078, .013, .008, "dark"), saddle("saddle", .090, .012, 0, "shell")]
    for q in (-1, 1):  # 留め金と、板の切れ込み
        for x, y, w, h in ((.474, .772, .036, .004), (.474, .744, .036, .004), (.440, .758, .004, .018), (.508, .758, .004, .018)):
            made.append(slab("buckle", rect(w, h), .007, "steel", (s * x, q * .0855, y), (0, q, 0), (-q, 0, 0), bevel=.0015))
        for x, k in ((.460, 1), (.489, -1)):
            made.append(slab("groove", [(-.0015 + k * .005, -.009), (.0015 + k * .005, -.009), (.0015 - k * .003, .009), (-.0015 - k * .003, .009)], .002, "slate", (s * x, q * .0955, .815), (0, q, .40), (s, 0, 0), bevel=0))
    return made


def holo():
    c, U = V((.503, 0, .864)), V((0, 0, 1))
    ring = lambda r, h=.088: [c + V((r * math.cos(t), r * math.sin(t), h)) for t in (2 * math.pi * i / 32 for i in range(32))]
    up = [U] * 32
    return cuff(1) + [
        lathe("emitter", [(.069, -.012), (.067, .006), (.055, .026), (.049, .029), (.045, .024)], "slate", c, U, 26),
        lathe("emitter_led", [(.0455, .023), (.036, .0265)], "glow", c, U, 24),
        lathe("holo_cone", [(.042, .030), (.095, .086)], "holo", c, U, 32, False),
        lathe("holo_disc", [(.095, .0868), (.004, .0868)], "holo", c, U, 32, False),
        sweep("holo_ring", ring(.097), rect(.0020, .0010), "glow", up, True),
        sweep("holo_mid", ring(.052), rect(.0010, .0008), "glow", up, True),
        sweep("holo_core", ring(.020), rect(.0045, .0008), "glow", up, True),
        slab("emitter_slot", rect(.013, .006), .005, "glow", (.503, -.0640, .872), (0, -1, .35), (1, 0, 0), bevel=.001),
        slab("plate_led", rect(.010, .0035), .003, "glow", (.405, -.050, .868), (0, -.55, 1), (1, 0, 0), bevel=0)]


def blade():
    w = dict(conv=W)
    return cuff(-1) + [
        front("block", [(500, 205), (560, 196), (632, 196), (672, 246), (664, 262), (500, 262)], .056, "slate", .022, bevel=.004, **w),
        front("barrel", [(328, 164), (505, 144), (520, 194), (350, 208)], .050, "slate", .018, bevel=.005, top=.92, **w),
        front("casing", [(500, 146), (520, 138), (684, 129), (770, 214), (764, 224), (690, 240), (632, 192), (506, 190)], .068, "dark", .028, bevel=.006, top=.93, **w),
        front("casing_led", [(668, 166), (686, 160), (718, 198), (712, 208), (700, 208)], .003, "glow", -.0405, bevel=0, **w),
        front("mark", [(568, 230), (612, 228), (612, 246), (568, 248)], .002, "dark", -.034, bevel=0, **w),
        front("blade", [(45, 202), (330, 184), (500, 204), (500, 250), (182, 275), (128, 262)], .012, "edge", .001, bevel=.004, **w),
        front("blade_core", [(122, 204), (330, 196), (496, 210), (496, 236), (188, 246)], .016, "glow", .003, bevel=.002, **w)]


# ---------- 書き出し ----------

def join(objs, name):
    """1 つの部品にまとめる。材質は 1 種類につき 1 つになる。"""
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active
    o.name = o.data.name = name
    return o


def shade(o, reach=.22, samples=72):
    """くぼみの陰を、頂点の色として焼き込む。"""
    me, tree = o.data, tree_of(o)
    golden, dirs, value = math.pi * (3 - math.sqrt(5)), [], []
    for i in range(samples):
        z = 1 - 2 * (i + .5) / samples
        r = math.sqrt(1 - z * z)
        dirs.append(V((r * math.cos(golden * i), r * math.sin(golden * i), z)))
    for v in me.vertices:
        hit = total = 0
        for d in dirs:
            w = d.dot(v.normal)
            if w > 0:
                total += w
                h = tree.ray_cast(v.co + v.normal * .006, d, reach)
                hit += w * (1 - h[3] / reach) if h[0] else 0
        value.append(1 - .62 * hit / max(total, 1e-6))
    near = [[] for _ in me.vertices]
    for e in me.edges:
        a, b = e.vertices
        near[a].append(b)
        near[b].append(a)
    for _ in range(3):
        value = [(x + sum(value[j] for j in near[i])) / (len(near[i]) + 1) for i, x in enumerate(value)]
    col = me.color_attributes.new("Color", "FLOAT_COLOR", "POINT")
    for i, x in enumerate(value):
        col.data[i].color = (x, x, x, 1)


def export(name, objs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=f"{OUT}/{name}.glb", export_format="GLB", use_selection=True, export_apply=False, export_yup=True,
                              export_vertex_color="ACTIVE", export_all_vertex_colors=False, export_animations=False, export_extras=True, export_influence_nb=4)


def shift(o, by):
    o.data.transform(Matrix.Translation(-by), shape_keys=True)


bpy.ops.wm.read_factory_settings(use_empty=True)
os.makedirs(OUT, exist_ok=True)
skull = head()
if EAR_OUT and not FLAP:
    ear_inner(skull)
if KIND != "cat":
    if PAINT_AT:
        paint(skull)
    tip = [nose(skull)] if NOSE_3D else [snout()] if SNOUT else []
    more = ([hood()] if HOOD else []) + ([horns()] if ACCENT else []) + ([locks()] if LOCKS else [])
    for o in [skull] + more:  # ヘッドセットのよけ方を、形ごとに決めておく
        way = "tuck" if TUCK and o.name in ("hood", "locks") else "turn" if TURN and o.name == "mesh_head" else "spin" if TURN and TURN[2] and o.name == "horns" else None
        if way:
            o.vertex_groups.new(name=way).add([v.index for v in o.data.vertices if way == "tuck" or not TURN[2] or v.co.z < high(TURN[2] + 25)], 1, "REPLACE")
    if more:
        skull = join([skull] + more, "mesh_head")
    if FLAP or TUFTS or TURN or TUCK:
        headset_fit(skull)
        skull.vertex_groups.clear()
    if not EAR_UNIT:
        skull["hidesEarUnit"] = True
    if not PRINT_NOSE:
        skull["hidesPrintNose"] = True
    if PAINT_AT:
        skull["paintedFace"] = PAINT_AT  # プリントの線の色を、塗った面に合わせる
    parts = [skull] + tip
    for o in parts:
        shade(o)
        shift(o, NECK)
    ahead = {"socket_face_eyes": V((0, -SHIFT[0], SHIFT[1])) * PX}  # 口元の出た頭では、バイザーを少し前と上へ
    export(f"head_cyber_{KIND}_01", parts + [socket(n, None, SOCKET[n] - NECK + ahead.get(n, V())) for n in RIG["modularSlots"]["head"]["sockets"]])
    with open(f"{OUT}/head_cyber_{KIND}_01.json", "w") as f:  # プリントの板の作り方
        json.dump({"shift": FACE_Y - SHIFT[1] * PX, "squash": MOUTH_H, "drop": MOUTH_DROP, "wide": MOUTH_W}, f)
    print("EXPORTED")
    sys.stdout.flush()
    os._exit(0)
# 口の段差を平らにする変形。プリントの口が「ω」でない表情で使う
skull.shape_key_add(name="Basis")
flat = skull.shape_key_add(name="mouth_flat")
for v, k in zip(skull.data.vertices, flat.data):
    x, y, z = v.co
    if y < -.05 and abs(x) < .13 and .90 < z < 1.12:
        k.co.y -= (relief(x, z, 1) - relief(x, z)) * step(-.05, -.22, y)
trunk, belly = body()
trunk_tree = tree_of(trunk)
gear = {
    "visor_cyber_01": (visor(), "socket_face_eyes"),
    "headset_cyber_01": (headset(), "socket_head_top"),
    "backpack_jet_01": (backpack(trunk_tree), "socket_back"),
    "wrist_holo_01": (holo(), "socket_hand_L"),
    "wrist_blade_01": (blade(), "socket_hand_R"),
}
links = tail()
shade(skull)
shade(trunk)
shift(skull, NECK)
marks = [socket(n, None, SOCKET[n] - NECK) for n in RIG["modularSlots"]["head"]["sockets"]]
export("head_cyber_cat_01", [skull] + marks)
for m in marks:
    bpy.data.objects.remove(m)
arm = armature()
for o in (trunk, belly):
    weigh(o)
    o.parent = arm
    o.modifiers.new("armature", "ARMATURE").object = arm
marks = [socket(n, arm) for n in RIG["modularSlots"]["body"]["sockets"]]
export("body_cyber_cat_01", [arm, trunk, belly] + marks)
for name, (parts, at) in gear.items():
    unit = None
    if isinstance(parts, tuple):
        parts, unit = parts
        unit = join(unit, "ear_unit")
        shift(unit, SOCKET[at])
    o = join(parts, name)
    shift(o, SOCKET[at])
    if unit:
        unit.parent = o
    if name.startswith("visor"):
        o["occludesFaceDecal"] = True
    export(name, [o] + ([unit] if unit else []))
# 尻尾は、関節を原点にした節を親子でつなぐ
chain, base = [], SOCKET["socket_tail"]
for i, g in enumerate(links):
    o = join(g, f"tail_{i:02d}" if i else "tail_mech_01")
    at = TAIL[i] if i else base
    shift(o, at)
    if i:
        o.parent = chain[-1]
        o.location = at - (TAIL[i - 1] if i > 1 else base)
    chain.append(o)
export("tail_mech_01", chain)
print("EXPORTED")
```

### ネコ以外の 11 体の寸法の表

`scripts/blender/cyber_animals.py`

```python
"""ネコ以外の頭の数値。三面図(1 m = 467 px、足裏 y=972)の px をそのまま書く。x は顔の中心から、s は横顔の前後(前がマイナス)。

SKULL    (y, 横の半幅, 前, 後ろ)。口元の出は含めない
FRONT    (y, 口元を含めた前の出)。鼻の出は含めない
MUZZLE_W 口元の横幅(m)と、広がり方の指数
NOSE     (y, 横の倍率, 縦の倍率, 出 m)。1 倍はネコの鼻。頭の面を押し出し、プリントの鼻を重ねる
NOSE_3D  立体の鼻。右半分の輪郭 (x, y) と、頭の面からの出(px)。プリントの鼻は、この裏に隠れる
EAR_UNIT False なら、ヘッドセットの耳の箱を隠す
FACE_Y   プリントの上下のずれ(m)。鼻の絵を、立体の鼻に合わせる
MOUTH_H  プリントの、鼻より下の縦の倍率。口元があごへ早く回り込む頭で、大きく開けた口をあごの手前に収める。無ければ 1
"""
import math

TOP = [(225, 0, 0, 0), (227.5, 34, -28, 34), (233, 62, -48, 60), (243, 88, -73, 84), (258, 114, -99, 111), (275, 135, -119, 132), (295, 153, -136, 148), (315, 167, -147, 159)]
LOW_B = [(455, 172), (475, 165), (495, 154), (515, 138), (535, 115), (551, 90), (562, 62), (568, 32)]


def low(widths, fronts):
    """あごまでの下半分。後ろの線は、どの動物も同じ。"""
    return [(y, w, f, b) for (y, b), w, f in zip(LOW_B, widths, fronts)] + [(570, 0, 0, 0)]


ANIMALS = {
    "fox": dict(
        SKULL=TOP + [(335, 177, -156, 167), (355, 184, -160, 173), (375, 188, -163, 178), (395, 191, -164, 180), (415, 193, -163, 179.5), (435, 194, -161, 177)]
        + low((194, 193, 190, 183, 158, 114, 84, 46), (-158, -154, -148, -138, -120, -98, -74, -42)),
        FRONT=[(405, 164), (422, 166), (434, 171), (446, 181), (458, 197), (470, 211), (482, 212), (494, 209), (506, 204), (518, 196), (530, 184), (542, 166), (554, 138), (566, 89)],
        MUZZLE_W=(.120, 1.7), NOSE_3D=([(0, 460), (14, 461), (24, 468), (20, 478), (10, 486), (0, 489)], 8), FACE_Y=-.020, MOUTH_H=.80,
        EAR_OUT=[(179, 147), (196, 168), (207, 218), (208, 262), (202, 310), (184, 356), (148, 338), (108, 290), (62, 236), (88, 203), (122, 172), (152, 153)],
        EAR_IN=[(175, 171), (186, 190), (194, 226), (194, 264), (187, 302), (172, 332), (147, 312), (122, 284), (102, 256), (118, 226), (142, 196), (162, 177)],
        EAR_N=(.52, -.854, .02), EAR_Y=-.069, EAR_BACK=(.245, .115, 1.3), EAR_DEEP=(.125, .030), EAR_SINK=.010,
        # 頬の毛。(先端 x, s, y)、(付け根 x, s, y)、付け根の前後の幅、上下の幅
        TUFTS=[((216, 33, 434), (178, 4, 450), 46, 23), ((221, 37, 472), (180, 6, 478), 48, 25), ((197, 25, 517), (169, 2, 501), 46, 24)],
    ),
    "dog": dict(
        SKULL=TOP[:5] + [(275, 133, -119, 132), (295, 149, -136, 148), (315, 161, -147, 159), (335, 169, -155, 167), (355, 175, -160, 173), (375, 180, -163, 178), (395, 183, -163, 180), (415, 184, -162, 179.5), (435, 184, -160, 177)]
        + low((183, 180, 173, 161, 139, 109, 82, 45), (-157, -153, -147, -137, -119, -97, -73, -42)),
        FRONT=[(405, 163), (422, 165), (434, 172), (446, 186), (458, 195), (470, 200), (482, 203), (494, 203), (506, 199), (518, 192), (530, 183), (542, 171), (554, 150), (566, 104)],
        MUZZLE_W=(.165, 2.2), NOSE_3D=([(0, 446), (18, 447), (31, 455), (32, 465), (23, 476), (11, 485), (0, 488)], 13), FACE_Y=.002,
        # 垂れた耳。(y, 前, 後ろ, 内の端, 外の端, 厚みの半分)。端は、正面から見た x
        # 外の端は、見本では 259 まで出る。頭の幅の上限 1.10 m に収めるため、257 で止める
        FLAP=[(239, 2, 36, 108, 137, 8), (246, -22, 56, 98, 153, 24), (262, -38, 72, 106, 177, 32), (285, -44, 84, 124, 198, 32), (305, -46, 93, 142, 213, 28), (330, -48, 105, 158, 238, 22), (350, -48, 111, 166, 251, 21), (366, -48, 113, 168, 256, 21),
              (385, -48, 110, 168, 257, 21), (405, -47, 97, 171, 255, 20), (425, -45, 80, 175, 251, 20), (445, -40, 63, 180, 246, 20), (462, -30, 48, 187, 242, 19), (475, -18, 35, 197, 237, 15), (483, -5, 23, 206, 229, 9), (487, 4, 13, 212, 222, 3)],
        EAR_UNIT=False,
    ),
    "rabbit": dict(
        SKULL=TOP[:4] + [(258, 112, -99, 111), (275, 130, -119, 132), (295, 147, -136, 148), (315, 159, -147, 159), (335, 168, -155, 167), (355, 177, -161, 174), (375, 182, -163, 178), (395, 187, -164, 180), (415, 191, -163, 179.5), (435, 195, -161, 177)]
        + low((196, 193, 185, 170, 147, 114, 84, 46), (-158, -154, -148, -138, -120, -98, -74, -42)),
        FRONT=[(405, 164), (422, 165), (434, 167), (446, 172), (458, 179), (470, 183), (482, 184), (494, 182), (506, 177), (518, 170), (530, 160), (542, 147), (554, 126), (566, 90)],
        MUZZLE_W=(.150, 2), NOSE=(463, .80, .80, .009), FACE_Y=.003,
        EAR_OUT=[(135, 57), (163, 71), (181, 108), (183, 150), (173, 204), (146, 282), (108, 292), (62, 262), (52, 214), (62, 160), (78, 106), (105, 68)],
        EAR_IN=[(136, 96), (149, 108), (156, 134), (154, 168), (145, 208), (125, 258), (109, 264), (92, 244), (87, 204), (91, 164), (101, 128), (119, 103)],
        EAR_N=(.35, -.935, .05), EAR_Y=-.022, EAR_BACK=(.135, .110, 1), EAR_DEEP=(.075, .030), EAR_SINK=0,
    ),
}


def ring(cx, cy, rx, ry, n=12):
    """耳の縁。上から、外側へ回る。"""
    return [(cx + rx * math.sin(2 * math.pi * i / n), cy - ry * math.cos(2 * math.pi * i / n)) for i in range(n)]


def skull(top, widths, lows):
    """頭の丸み。top は y=275 から 315 の半幅、widths は 335 から 435、lows は 455 から下の 8 行。"""
    rows = TOP[:5] + [(y, w, f, b) for (y, _, f, b), w in zip(TOP[5:], top)]
    rows += [(y, w, -f, b) for y, w, f, b in zip(range(335, 436, 20), widths, (156, 161, 164, 165, 165, 163), (167, 174, 178, 180, 179.5, 177))]
    return rows + low(lows, (-158, -154, -148, -138, -120, -98, -74, -42))


# ここから下は、2 組目の 8 体。足した項目は次のとおり。点は (x, s, y) か (x, s, y, 半径)で、半径は 1 つの数か (横, 前後, 上下)
#   BALLS      頭に溶け込ませる玉。x が 0 でなければ左右に写す
#   PAINT_AT   腹と同じ色で塗る所。"snout" は BALLS の範囲、"mask" は MASK の内側
#   PITS       面のくぼみ (x, y, 半径, 深さ)
#   HOOD       頭にかぶさる毛。SHELL は丸み、CUT は切り取る顔の側を横から見た形 (s, y)
#   ACCENT     角など。太さの変わる管。左右に写す。CREST は写さない。RIBS は筋の数
#   LOCKS      毛の束。(付け根から先への点の列, 幅, 厚み)
#   TIERS      後ろの毛。(付け根 y, 先 y, 先の浮き, 幅, 角度の始まり, 間隔)。角度は真横が 90、真後ろが 180
#   SNOUT      平たい鼻の右半分の輪郭
#   SHEET      折れた耳の、付け根から先までの点の並び
#   TURN       ヘッドセットを付けたとき、耳を後ろへ動かす (角度, 後ろへのずれ, この高さより下の角やひれも動かす)
#   TUCK       ヘッドセットを付けたとき、毛を耳当ての下へ寄せる
#   SHIFT      バイザーを付ける位置のずれ(前、上。px)
#   PRINT_NOSE False なら、プリントの鼻を消す
#   MOUTH_DROP プリントの口を下げる長さ(m)。MOUTH_W は、口の横の倍率
#   TRIS       頭の面の数。無ければ 15000
ANIMALS["bear"] = dict(
    SKULL=skull((135, 153, 167), (177, 181, 186, 190, 195, 199), (200, 197.5, 189.5, 175.5, 151.5, 122, 94, 50)),
    FRONT=[(395, 163), (415, 166), (430, 170), (445, 178), (460, 176), (500, 160), (530, 142), (545, 125), (566, 60)],
    MUZZLE_W=(.075, 2), NOSE_3D=([(0, 441), (16, 441), (27, 444), (27, 452), (17, 466), (7, 474), (0, 475)], 9), FACE_Y=.018,
    BALLS=[(0, -146, 485, (80, 47, 57))], PAINT_AT="snout",
    EAR_OUT=ring(146, 264, 65, 66), EAR_IN=ring(146, 267, 39, 40), EAR_N=(.265, -.964, 0), EAR_Y=-.040, EAR_BACK=(.150, .040, 1.1), EAR_DEEP=(.060, .010), EAR_SINK=0,
    EAR_UNIT=False, SHIFT=(4, 8), TRIS=14200,
)
ANIMALS["mouse"] = dict(
    SKULL=skull((130, 147, 160), (168, 175, 179, 181.5, 182.5, 189.5), (197, 197.5, 190, 177.5, 154, 123, 94, 50)),
    FRONT=[(405, 165), (425, 167), (435, 169), (445, 173), (455, 179), (465, 186), (475, 190), (485, 191), (495, 189), (505, 185), (515, 179), (525, 171), (535, 162), (545, 150), (556, 130), (566, 94)],
    MUZZLE_W=(.150, 2), NOSE_3D=([(0, 454), (12, 455), (21, 459), (22, 466), (14, 476), (6, 481), (0, 482)], 10), FACE_Y=.002,
    EAR_OUT=ring(200, 271, 86, 114)[:8] + [(112, 322), (84, 262), (106, 200), (148, 166)], EAR_IN=ring(197, 269, 68, 85), EAR_N=(.545, -.838, 0), EAR_Y=-.076, EAR_BACK=(.125, .010, 1), EAR_DEEP=(.055, 0), EAR_SINK=0,
    EAR_EDGE=.12, EAR_UNIT=False, TRIS=14600,
)
ANIMALS["sheep"] = dict(
    SKULL=skull((122, 134, 144), (150, 155, 158, 161, 164, 166), (167, 165, 159, 145, 125, 100, 75, 40)),
    FRONT=[(385, 165), (395, 165.7), (405, 167), (425, 169), (435, 171), (445, 175), (455, 183), (465, 189), (475, 190), (485, 189), (495, 188), (505, 184), (515, 178), (525, 172), (535, 164), (545, 152), (556, 131), (566, 89)],
    MUZZLE_W=(.150, 2), NOSE=(469, .85, .85, .007), FACE_Y=-.004,
    EAR_OUT=[(200, 353), (222, 359), (246, 371), (270, 382), (289, 394), (281, 410), (260, 423), (236, 428), (212, 423), (186, 410), (168, 385), (176, 360)],
    EAR_IN=[(205, 381), (224, 387), (246, 392), (264, 395), (275, 398), (266, 407), (250, 415), (234, 418), (216, 413), (198, 404), (186, 394), (193, 384)],
    EAR_N=(.15, -.85, -.5), EAR_Y=-.194, EAR_BACK=(.105, -.030, 1), EAR_DEEP=(.040, -.010), EAR_SINK=0,
    HOOD=dict(
        KEY="belly", TRIS=6000, SOFT=11,
        SHELL=[(225, 0, 0, 0), (230, 48, -40, 60), (243, 88, -73, 100), (258, 114, -99, 126), (275, 135, -119, 148), (295, 153, -136, 165), (315, 163, -147, 173), (335, 170, -156, 181), (355, 176, -160, 186), (375, 180, -163, 189), (395, 182, -164, 189.5),
               (415, 184, -163, 188), (435, 185, -161, 185), (455, 185, -158, 179), (475, 183, -154, 171), (495, 178, -148, 159), (515, 168, -138, 143), (535, 142, -120, 118), (551, 115, -98, 89), (562, 87, -74, 74), (568, 46, -42, 32), (570, 0, 0, 0)],
        CUT=[(-260, 150), (-90, 300), (-64, 345), (-48, 400), (-44, 470), (-48, 510), (-62, 540), (-92, 562), (-92, 620), (-260, 620)],
        BALLS=[(0, -135, 281, (53, 52, 52)), (78, -116, 273, (41, 46, 46)), (138, -76, 291, (33, 48, 49)), (0, -110, 215, (56, 46, 46)), (0, -36, 214, (54, 58, 57)), (66, -72, 221, (46, 52, 47)), (68, -5, 217, (44, 46, 44)), (0, 36, 216, (50, 46, 48)), (66, 58, 226, (44, 42, 42)),
               (0, 94, 233, (42, 36, 38)), (112, -28, 246, (42, 44, 42)), (106, 40, 262, (44, 44, 40)), (164, -34, 370, (24, 32, 40)), (169, -17, 439, (28, 34, 42)), (156, -20, 503, (25, 26, 30))],
    ),
    ACCENT=[[(106, -30, 243, 32), (138, 5, 222, 40), (174, 45, 221, 39), (208, 78, 244, 35), (226, 82, 282, 31), (229, 58, 310, 28), (214, 26, 320, 26), (197, -3, 309, 21), (190, -9, 286, 14), (192, -5, 264, 5)]], RIBS=9,
    EAR_EDGE=.05, EAR_UNIT=False, TURN=(40, 60, 0), TUCK=True, TRIS=6800,
)
ANIMALS["deer"] = dict(
    SKULL=skull((135, 151, 162), (169, 175.5, 179, 182, 185, 188), (188, 185.5, 178, 164.5, 141, 111.5, 82, 45)),
    FRONT=[(385, 165), (395, 165.5), (405, 167), (415, 168), (425, 170), (435, 174), (445, 182), (455, 191), (465, 198), (475, 202), (485, 202), (495, 201), (505, 198), (515, 191), (525, 183), (535, 172), (545, 158), (556, 135), (566, 96)],
    MUZZLE_W=(.122, 1.8), NOSE_3D=([(0, 463), (17, 464), (27, 468), (25, 476), (12, 486), (0, 489)], 7), FACE_Y=-.018, MOUTH_H=.85,
    EAR_OUT=[(225, 229), (258, 227), (284, 236), (287, 258), (276, 284), (260, 312), (236, 333), (206, 342), (172, 343), (150, 320), (150, 282), (185, 251)],
    EAR_IN=[(232, 248), (255, 241), (270, 245), (271, 262), (262, 283), (248, 304), (228, 322), (204, 327), (178, 324), (166, 312), (180, 293), (205, 268)],
    EAR_N=(.57, -.82, 0), EAR_Y=-.080, EAR_BACK=(.090, .010, 1), EAR_DEEP=(.060, .010), EAR_SINK=0,
    ACCENT=[[(100, -24, 268, 24), (108, -20, 240, 21), (128, -6, 219, 20), (158, 12, 204, 21), (180, 28, 180, 21), (186, 33, 152, 21), (182, 33, 135, 20)], [(118, -12, 226, 17), (110, -19, 200, 16), (108, -20, 168, 17)]],
    EAR_UNIT=False, TRIS=12600,
)
ANIMALS["dragon"] = dict(
    SKULL=skull((135, 153, 165), (170, 178, 182, 185, 187, 188), (187, 184, 177, 164, 142, 118, 91, 48)),
    FRONT=[(385, 165), (395, 166), (405, 168), (425, 170), (435, 174), (445, 185), (455, 198), (465, 204), (475, 206), (485, 206), (495, 205), (505, 201), (515, 196), (525, 189), (535, 180), (545, 168), (556, 149), (562, 132), (567, 100)],
    MUZZLE_W=(.155, 2.4), FACE_Y=-.010, PITS=[(33, 474, 7, 6)], PRINT_NOSE=False,
    BALLS=[(120, 28, 272, (46, 56, 28))],
    ACCENT=[[(114, 22, 268, 44), (133, 45, 243, 38), (155, 80, 223, 31), (172, 114, 205, 24), (180, 138, 185, 16), (178, 151, 169, 8)],
            [(172, 20, 394, (24, 38, 34)), (225, 84, 361, 10)], [(176, 24, 450, (24, 38, 29)), (229, 84, 445, 10)], [(166, 18, 502, (22, 34, 25)), (199, 51, 520, 11)]],
    CREST=[[(0, -64, 247, (30, 42, 30)), (0, -37, 202, 12)], [(0, 134, 288, (25, 28, 40)), (0, 173, 287, 11)], [(0, 160, 400, (25, 26, 43)), (0, 197, 398, 11)], [(0, 144, 484, (23, 26, 36)), (0, 168, 497, 12)]],
    EAR_UNIT=False, TURN=(20, 58, 340), TRIS=12200,
)
ANIMALS["pig"] = dict(
    SKULL=skull((135, 153, 166), (175, 179, 183, 186.5, 190.5, 195), (196.5, 194, 188, 176, 154.5, 125, 95, 50)),
    FRONT=[(395, 164), (415, 166), (450, 165), (480, 162), (505, 166), (515, 166), (525, 160), (535, 153), (545, 143), (556, 126), (566, 90)],
    MUZZLE_W=(.140, 2), FACE_Y=-.002, MOUTH_H=.85, MOUTH_W=.72, MOUTH_DROP=.066,
    SNOUT=[(0, 429), (26, 432), (47, 446), (60, 466), (64, 486), (57, 502), (40, 511), (0, 513)],
    SHEET=[[(98, 40, 262), (120, 55, 285), (145, 62, 308), (165, 58, 325), (178, 45, 336)], [(90, 30, 234), (130, 62, 235), (165, 72, 250), (192, 68, 268), (206, 50, 292)], [(103, 2, 216), (136, 8, 206), (165, 16, 219), (195, 26, 236), (217, 38, 256)],
           [(136, -28, 233), (150, -32, 236), (170, -28, 241), (194, -14, 250), (213, 10, 264)], [(158, -46, 270), (169, -51, 283), (182, -54, 288), (195, -49, 283), (206, -36, 273)]],
    EAR_UNIT=False, SHIFT=(12, 22), TRIS=12800,
)
ANIMALS["monkey"] = dict(
    SKULL=TOP[:3] + [(243, 93, -78, 90), (258, 119, -104, 115), (275, 139, -123, 134), (295, 156, -139, 148), (315, 168, -149, 159), (335, 177, -156, 167), (355, 184, -160, 174), (375, 187, -163, 178), (395, 190, -163, 180), (415, 191, -163, 179.5), (435, 190, -161, 177)]
    + low((188, 184, 176, 166, 146, 120.5, 93, 48), (-158, -154, -148, -138, -120, -98, -74, -42)),
    FRONT=[(405, 163), (425, 164), (435, 167), (445, 175), (455, 184), (465, 187), (475, 188), (485, 188), (495, 188), (505, 185), (515, 181), (525, 175), (535, 167), (545, 157), (556, 138), (566, 107)],
    MUZZLE_W=(.250, 3), NOSE=(461, .85, .65, .006), FACE_Y=.010,
    MASK=[(0, 343), (18, 334), (45, 319), (76, 313), (105, 317), (130, 331), (146, 350), (152, 385), (150, 412), (145, 432), (133, 454), (142, 465), (148, 482), (148, 505), (140, 525), (122, 542), (92, 556), (50, 563), (0, 565)], PAINT_AT="mask",
    EAR_OUT=ring(224, 415, 61, 82), EAR_IN=ring(218, 416, 40, 51), EAR_N=(.37, -.93, 0), EAR_Y=-.085, EAR_BACK=(.130, 0, 1), EAR_DEEP=(.055, 0), EAR_SINK=0,
    EAR_UNIT=False, TURN=(20, 62, 0), TRIS=14600,
)
ANIMALS["lion"] = dict(
    SKULL=skull((128, 142, 150), (155, 160, 164, 168, 171, 174), (175, 174, 169, 158, 138, 113, 86, 46)),
    FRONT=[(405, 164), (425, 166), (435, 171), (445, 178), (455, 184), (465, 186), (475, 184), (485, 178), (505, 170), (525, 163), (535, 157), (545, 145), (556, 124), (566, 90)],
    MUZZLE_W=(.105, 2), NOSE_3D=([(0, 460), (20, 460), (32, 464), (29, 472), (14, 482), (0, 488)], 9), FACE_Y=-.006,
    BALLS=[(34, -146, 498, (41, 39, 27))],
    EAR_OUT=ring(157, 268, 56, 59), EAR_IN=ring(157, 272, 37, 39), EAR_N=(.35, -.93, 0), EAR_Y=-.070, EAR_BACK=(.120, .030, 1.1), EAR_DEEP=(.055, .010), EAR_SINK=0,
    HOOD=dict(
        KEY="accent", TRIS=1700, BALLS=[],
        SHELL=[(200, 0, 0, 0), (206, 50, -44, 56), (218, 88, -84, 92), (236, 116, -110, 122), (256, 132, -124, 144), (275, 145, -132, 153), (295, 157, -140, 157), (315, 170, -151, 169), (335, 177, -159, 177), (355, 182, -163, 183), (375, 185, -165, 187), (395, 187, -166, 189),
               (415, 188, -165, 188), (435, 188, -163, 185), (455, 186, -160, 180), (475, 182, -156, 172), (495, 174, -150, 160), (515, 161, -140, 144), (535, 139, -122, 121), (551, 113, -100, 95), (562, 84, -76, 66), (568, 44, -43, 34), (570, 0, 0, 0)],
        CUT=[(-260, 291), (-128, 291), (-84, 300), (-62, 322), (-52, 360), (-42, 400), (-36, 450), (-36, 500), (-44, 540), (-50, 620), (-260, 620)],
    ),
    LOCKS=dict(
        CENTER=[([(0, -132, 297), (-2, -131, 250), (4, -106, 206), (24, -62, 182), (46, 0, 151)], 52, 24), ([(-38, -126, 284), (-68, -114, 248), (-84, -84, 212), (-80, -48, 192), (-66, -6, 170)], 38, 22), ([(38, -126, 285), (68, -114, 250), (92, -84, 218), (108, -40, 202), (120, 24, 191)], 38, 22),
                ([(0, -40, 208), (4, 10, 186), (0, 60, 184), (-6, 98, 184)], 46, 22), ([(-62, -20, 212), (-66, 30, 200), (-56, 80, 200), (-44, 124, 197)], 42, 22), ([(66, -10, 214), (70, 40, 206), (58, 90, 210), (40, 138, 194)], 42, 22)],
        MIRROR=[([(84, -106, 282), (112, -84, 262), (140, -48, 254), (165, -14, 260)], 19, 14), ([(104, -92, 294), (136, -66, 284), (162, -34, 284), (185, -3, 299)], 17, 14), ([(130, -70, 308), (164, -48, 328), (196, -8, 356), (216, 34, 368), (237, 62, 350)], 27, 18),
                ([(160, -46, 382), (184, -30, 398), (208, 8, 432), (222, 44, 458), (244, 76, 454)], 31, 20), ([(166, -38, 440), (188, -28, 462), (200, -4, 492), (202, 12, 518), (193, 20, 538)], 27, 18), ([(150, -36, 494), (166, -34, 518), (160, -34, 544), (140, -40, 564)], 22, 14)],
    ),
    TIERS=[(425, 566, 10, 36, 112, 22.7), (325, 462, 26, 42, 101, 26.3), (232, 356, 28, 40, 112, 22.7), (212, 318, 36, 38, 140, 40)],
    EAR_EDGE=.10, EAR_UNIT=False, TUCK=True, TRIS=7700,
)
```

### 配色の表

`demo/cyber/palette.js`

```js
// 配色。GLB は白い素体の 1 組だけを使い、色は実行時に替える。
// 動物ごとに 4 つの配色を持ち、1 つの配色は下の TOKENS の名前だけで書く。残りの材質の色は、ここから計算する。
import * as THREE from 'three';

/** 配色に書く名前と、色を塗る材質。skin と primary は、in-pals の colors と同じ名前 */
export const TOKENS = {
  skin: { label: '体', material: 'mat_skin' },
  primary: { label: '腹と耳の内側', material: 'mat_primary' },
  nose: { label: '鼻', material: 'mat_nose' }, // 立体の鼻を持つ頭だけ
  accent: { label: '角とたてがみ', material: 'mat_accent' }, // 角か毛を持つ頭だけ
  outfit: { label: '装備の外板', material: 'mat_outfit_primary' },
  trim: { label: '装備の縁', material: 'mat_outfit_accent' },
  glow: { label: '光', material: 'mat_emissive' },
  signal: { label: '差し色の光', material: 'mat_emissive_amber' },
};
export const VARIANTS = [['vinyl', 'ソフビ'], ['natural', '動物の色'], ['stealth', '黒'], ['pastel', 'パステル']];

/** GLB に入っている色。計算で決める色は、[元の名前, 元の配色での色] で書き、元の色との差を保つ */
export const MATERIALS = {
  mat_skin: '#f3f2f1', mat_primary: '#e0dfde', mat_nose: '#1c1b1c', mat_accent: '#d8d5d0',
  mat_outfit_primary: '#dfe2e6', mat_outfit_accent: '#4c5058',
  mat_outfit_ash: ['trim', '#74777c'], mat_outfit_slate: ['trim', '#7b838f'], mat_outfit_steel: ['trim', '#b3b9c1'],
  mat_emissive: '#58d3e2', mat_emissive_amber: '#ffb84a',
  mat_emissive_edge: ['glow', '#8ff1f8'], mat_emissive_tube: ['glow', '#4fb9c9'], mat_emissive_holo: ['glow', '#7feaf5'],
};
const SPILL = '#38d3e6'; // 頬、首、手へ落ちる光
/** 配色で変えない材質。画面の地の色と、顔の絵 */
export const FIXED = ['mat_visor_screen', 'mat_face_decal'];
export const SLOTS = Object.keys(MATERIALS);

const BASE = Object.fromEntries(Object.entries(TOKENS).map(([name, { material }]) => [name, MATERIALS[material]]));
const PALETTES = {
  cat: {
    vinyl: {},
    natural: { skin: '#e59a54', primary: '#faf3e8', glow: '#4ce8b8', signal: '#ff7a45' },
    stealth: { skin: '#2b2e36', primary: '#4a4f5c', outfit: '#23262e', glow: '#00f0ff', signal: '#ff3366' },
    pastel: { skin: '#c8c2e8', primary: '#f4f2fa', outfit: '#ffffff', glow: '#ff6bb5', signal: '#7ce8ff' },
  },
  fox: {
    vinyl: { skin: '#f2f4f7', primary: '#dce3ec', nose: '#3a404a' },
    natural: { skin: '#df6e32', primary: '#f7f1e8', nose: '#262120', outfit: '#2d323b', glow: '#ffb84a', signal: '#58d3e2' },
    stealth: { skin: '#25272e', primary: '#c8cdd6', nose: '#15161a', outfit: '#1f2229', glow: '#ff3b5c' },
    pastel: { skin: '#f6c89f', primary: '#fff9f2', nose: '#5c4338', outfit: '#f2f4f8', glow: '#7af0c4', signal: '#ff9e7d' },
  },
  dog: {
    vinyl: { primary: '#d9dde3', nose: '#2e323b', glow: '#4ca6ff' },
    natural: { skin: '#d9b382', primary: '#faf5ed', nose: '#362925', glow: '#52e896' },
    stealth: { skin: '#2e2b29', primary: '#b87a4b', nose: '#171514', outfit: '#262930', glow: '#ffa62b', signal: '#ff3b5c' },
    pastel: { skin: '#a8c6e8', primary: '#f2f7fc', nose: '#38485c', outfit: '#ffffff', glow: '#ffe047', signal: '#58d3e2' },
  },
  rabbit: {
    vinyl: { skin: '#f5f4f7', primary: '#f2c6d2', outfit: '#eaecef', glow: '#ff6b9d', signal: '#58d3e2' },
    natural: { skin: '#b89b82', primary: '#f5efea', glow: '#ffe066', signal: '#ff884d' },
    stealth: { skin: '#282630', primary: '#5e546e', outfit: '#201e26', glow: '#b967ff', signal: '#00f0ff' },
    pastel: { skin: '#b8efe0', primary: '#f2fcf9', outfit: '#ffffff', glow: '#4ce8ff', signal: '#ff7eb6' },
  },
  bear: {
    vinyl: { primary: '#e2e0dd', nose: '#2f3238' },
    natural: { skin: '#7a5238', primary: '#dec5a8', nose: '#241914', glow: '#ffb84a', signal: '#4ce8ff' },
    stealth: { skin: '#24272d', primary: '#454a54', nose: '#111317', outfit: '#1e2127', glow: '#3ce8a0' },
    pastel: { skin: '#f5c6d6', primary: '#fff5f8', nose: '#5e3a47', outfit: '#ffffff', glow: '#4ce8ff', signal: '#ffe066' },
  },
  mouse: {
    vinyl: { skin: '#f4f4f6', primary: '#f0d5dc', nose: '#e08a9e' },
    natural: { skin: '#9e9fa6', primary: '#f2ece9', nose: '#d98b9a', glow: '#ffe047', signal: '#ff7a33' },
    stealth: { skin: '#2a2d34', primary: '#5a5f6d', nose: '#ff4d79', outfit: '#22252c', glow: '#ff3366', signal: '#00f0ff' },
    pastel: { skin: '#fce3b4', primary: '#fffdf7', nose: '#e8909c', outfit: '#ffffff', glow: '#52f2a8' },
  },
  sheep: {
    vinyl: { skin: '#eceae4', primary: '#ffffff', accent: '#c8c2b6' },
    natural: { skin: '#3a3532', primary: '#f7f4eb', accent: '#b89f7d', glow: '#ffb84a', signal: '#4ce8b8' },
    stealth: { skin: '#22242a', primary: '#3d424d', accent: '#17191e', outfit: '#1b1e24', glow: '#a855f7', signal: '#00f0ff' },
    pastel: { skin: '#fff5f7', primary: '#ffd6e5', accent: '#e6c8ef', outfit: '#ffffff', signal: '#ff7eb6' },
  },
  deer: {
    vinyl: { primary: '#e4e2df', accent: '#c9c6c1' },
    natural: { skin: '#b87b4b', primary: '#faf2e6', accent: '#e6d7c3', outfit: '#2d323b', glow: '#3ce8a0' },
    stealth: { skin: '#262930', primary: '#474d59', accent: '#d4af37', outfit: '#1f2228', glow: '#00f5d4', signal: '#ff3b5c' },
    pastel: { skin: '#e6c9b8', primary: '#fff9f5', accent: '#fff0f5', outfit: '#ffffff', glow: '#7af0c4', signal: '#ff99c8' },
  },
  dragon: {
    vinyl: { skin: '#f2f4f3', primary: '#dde5e2', accent: '#dde5e2', glow: '#4ce8ff' },
    natural: { skin: '#3d7a68', primary: '#e8f2da', accent: '#e8f2da', outfit: '#2d323b', glow: '#72efdd', signal: '#ff9f1c' },
    stealth: { skin: '#212027', primary: '#4a2e3b', accent: '#4a2e3b', outfit: '#1a1920', glow: '#ff2a55' },
    pastel: { skin: '#bde0fe', primary: '#faf8ff', accent: '#faf8ff', outfit: '#ffffff', glow: '#cdb4db', signal: '#ffafcc' },
  },
  lion: {
    vinyl: { primary: '#e2dfdc' },
    natural: { skin: '#e6b566', primary: '#fdf6e7', accent: '#8c4a27', outfit: '#2d323b', glow: '#ffb84a', signal: '#4ce8ff' },
    stealth: { skin: '#2c2a29', primary: '#4d4946', accent: '#181716', outfit: '#202228', glow: '#ff5400', signal: '#00f0ff' },
    pastel: { skin: '#ffe5a5', primary: '#fffdf7', accent: '#ffb5a7', outfit: '#ffffff', glow: '#4ce8ff', signal: '#ffe066' },
  },
  pig: {
    vinyl: { skin: '#f5f3f4', primary: '#fadce4', nose: '#f2bac9' },
    natural: { skin: '#f4b8c4', primary: '#fff0f3', nose: '#e58b9e', glow: '#4ce8b8' },
    stealth: { skin: '#2b2628', primary: '#52464a', nose: '#d96b84', outfit: '#1f2229', glow: '#ff3366', signal: '#00f0ff' },
    pastel: { skin: '#ffe0e9', primary: '#ffffff', nose: '#ffa6c1', outfit: '#ffffff', glow: '#7ce8ff', signal: '#ffe066' },
  },
  monkey: {
    vinyl: { primary: '#e2e0dd' },
    natural: { skin: '#8c583a', primary: '#f2d5b8', outfit: '#2d323b', glow: '#ffb84a', signal: '#52e896' },
    stealth: { skin: '#262528', primary: '#59555e', outfit: '#1c1e24', glow: '#00f5d4', signal: '#ff3b5c' },
    pastel: { skin: '#f7c59f', primary: '#fff8f0', outfit: '#ffffff', glow: '#4ce8ff', signal: '#ff7eb6' },
  },
};
export const ANIMALS = Object.keys(PALETTES);
/** 配色 1 つを、すべての名前がそろった形で返す。書いていない名前は、白い素体の色になる */
export const paletteOf = (animal, variant) => {
  if (!PALETTES[animal]?.[variant]) throw new Error(`配色がない: ${animal} ${variant}`);
  return { ...BASE, ...PALETTES[animal][variant] };
};

const hsl = (color) => new THREE.Color(color).getHSL({}, THREE.SRGBColorSpace);
/** 元の配色での from と to の色の差を、別の色にも当てる */
function follow(color, from, to) {
  const [a, b, c] = [hsl(from), hsl(to), hsl(color)], clamp = THREE.MathUtils.clamp;
  const s = c.s < 0.02 ? 0 : clamp(c.s + b.s - a.s, 0, 1); // 色味の無い色には、色味を足さない
  return new THREE.Color().setHSL((c.h + b.h - a.h + 1) % 1, s, clamp(c.l + b.l - a.l, 0, 1), THREE.SRGBColorSpace);
}
/** 明るさの比(WCAG)。1 から 21 */
export function contrast(a, b) {
  const [x, y] = [a, b].map((c) => { const { r, g, b: blue } = new THREE.Color(c); return 0.2126 * r + 0.7152 * g + 0.0722 * blue + 0.05; });
  return Math.max(x, y) / Math.min(x, y);
}

const inkOn = (color) => (contrast('#000000', color) >= contrast(LIGHT_INK, color) ? '#000000' : LIGHT_INK);

/** 配色から、すべての材質の色と、目、照り返し、顔の線の色を決める */
export function resolve(palette) {
  const colors = {};
  for (const [name, rule] of Object.entries(MATERIALS)) {
    if (Array.isArray(rule)) colors[name] = follow(palette[rule[0]], BASE[rule[0]], rule[1]);
    else colors[name] = new THREE.Color(palette[Object.keys(TOKENS).find((t) => TOKENS[t].material === name)]);
  }
  const eye = colors.mat_emissive.clone().multiplyScalar(1.13);
  return {
    colors, eye, core: new THREE.Color(...eye.toArray().map((v) => Math.min(0.98, v + 0.35))),
    spill: follow(palette.glow, BASE.glow, SPILL),
    // 顔の線は、載る面との明るさの比が大きいほうを選ぶ。inkOnPrimary は、クマの口元やサルの顔のように、腹と同じ色の面に載る線
    ink: inkOn(palette.skin), inkOnPrimary: inkOn(palette.primary),
  };
}
export const LIGHT_INK = '#eef0f4';
```

### バイザーの表情 16 種の点の表

`demo/cyber/visor-faces.js`

```js
// バイザーの表情 16 種。見本のシートの点を 1 つずつ写したもの。# は点灯、+ は薄い点
// 左右の目を並べて書く。/ の右側が、見る人から見て右の目
const D = (s) => s.trim().split('\n').map((r) => r.trim().split('/'));
const SAME = (s) => D(s).map(([a]) => [a, a]);
const MIRROR = (s) => D(s).map(([a]) => [a, [...a].reverse().join('')]);

export const DOTS = {
  idle: SAME(`
    ..#####..
    .#######.
    #########
    #########
    #########
    #########
    #########
    #########
    #########
    .#######.
    ..#####..`),
  blink: SAME(`
    .............
    #############
    #############`),
  happy: SAME(`
    ...#####...
    ..#######..
    .#########.
    .###...###.
    ###.....###
    ##.......##
    ##.......##
    ##.......##`),
  angry: MIRROR(`
    #............
    ###..........
    #####........
    ..#####......
    ....#####....
    ....#######.#
    ....#########
    ....#########
    ....######...
    ....######...
    .....####....
    ......##.....`),
  sad: MIRROR(`
    ............#
    ...........##
    ........#####
    ......######.
    ...########..
    ###########..
    ####....###..
    ..##....###..
    ...##...###..
    ...#######...
    ....#####....`),
  surprised: SAME(`
    ....#####....
    ..#########..
    .###########.
    .####...####.
    ###.......###
    ###.......###
    ###.......###
    ###.......###
    ###.......###
    .####...####.
    .###########.
    ..#########..
    ....#####....`),
  wink: D(`
    ...#####.../........#.
    ..#######../......###.
    .#########./....#####.
    .###...###./..#####...
    ###.....###/#####.....
    ##.......##/####......
    ##.......##/#####.....
    ##.......##/..#####...
    .........../....#####.
    .........../......###.
    .........../........#.`),
  sleepy: MIRROR(`
    ............#
    #############
    .###########.
    ..#########..
    ...#######...
    .............
    ...........+.
    ..........+..
    ....++++++...`),
  smug: D(`
    ...#####...../.............
    .#########.../.............
    ##.....######/...........##
    ............./........#####
    ............./.....#######.
    +++++++++++++/##.########..
    ...#########./###########..
    ....#######../..#########..
    ....#######../...########..
    ....#######../...########..
    .....#####.../..##########.
    ......###..../.###.........`),
  confused: D(`
    ###........../..#......##..
    ######......./.........##..
    ..########.##/....##.......
    ...##########/###.##..##..#
    ....#######../..#..###..##.
    ....#######../....####.....
    ....#######../.+...##..##..
    ....#######../...##..##..##
    ....#######../##.###..+....
    .##########../..##....##...
    ........#####/.........##..`),
  love: SAME(`
    ..###...###..
    .#####.#####.
    ##++#########
    ##+##########
    #############
    #############
    .###########.
    ..#########..
    ...#######...
    ....#####....
    .....###.....
    ......#......`),
  error: SAME(`
    .+.......+.
    ###.....###
    ####...####
    .####.####.
    ..#######..
    ...#####...
    ...#####...
    ..#######..
    .####.####.
    ####...####
    ###.....###
    .+.......+.`),
};

const R = Math.hypot, TAU = Math.PI * 2, clamp = (x) => Math.max(0, Math.min(1, x));
/** 動き続ける表情は、式で描く。(x, y) は目の中心からのマス数で、x は顔の外側、y は上が正。t は秒 */
export const LIVE = {
  dizzy(x, y, t) {
    const r = R(x, y), a = Math.atan2(y, x) + t * 3.2;
    if (r > 7) return 0;
    const turn = ((r / 2.9 - a / TAU) % 1 + 1) % 1;
    return clamp(1.55 - Math.abs(turn - 0.5) * 6.4) * clamp(7 - r);
  },
  loading(x, y, t) {
    const r = R(x, y), a = ((Math.atan2(x, y) / TAU + 1) % 1) * 12, gap = Math.abs((a % 1) - 0.5) > 0.42;
    if (r < 3.6 || r > 6.8 || gap) return 0;
    const lag = ((t * 0.85 * 12 - Math.floor(a)) % 12 + 12) % 12;
    return 0.16 + 0.84 * clamp(1.15 - lag / 9);
  },
  talk_open: (x, y, t) => bars(x, y, t, 7.6, false),
  talk_half: (x, y, t) => bars(x, y + 1.5, t, 4.4, true),
};
/** 声の波形。1 マスおきの棒が、別々の速さで伸び縮みする */
function bars(x, y, t, tall, floor) {
  const i = Math.round(x);
  if (Math.abs(i) > 6 || i % 2) return 0;
  const shape = [1, 0.62, 0.66, 0.34][Math.abs(i) / 2] * (i === -2 ? 0.7 : 1);
  const voice = 0.62 + 0.24 * Math.sin(t * 9.1 + i * 1.7) + 0.20 * Math.sin(t * 14.3 + i * 0.9 + 2);
  const h = Math.max(1, tall * shape * voice);
  return floor ? (y < -0.5 ? 0 : clamp(h - y + 0.5)) : clamp(h - Math.abs(y) + 0.5);
}

/** 表情ごとの性質。look: 視線で動く量(マス)、blink: まばたきをするか */
export const TRAITS = {
  idle: { look: 1, blink: true }, blink: { look: 0 }, happy: { look: 0.5, bob: true }, angry: { look: 0.6, blink: true },
  sad: { look: 0.4, blink: true, tremble: true }, surprised: { look: 0.6, blink: true }, wink: { look: 0.3 }, sleepy: { look: 0.4, blink: true, droop: true },
  smug: { look: 0.6, blink: true }, confused: { look: 0, glitch: 1 }, love: { look: 0.2, beat: true }, dizzy: { look: 0 },
  error: { look: 0, glitch: 2 }, loading: { look: 0 }, talk_open: { look: 0 }, talk_half: { look: 0 },
};
```

### バイザーの動き

`demo/cyber/visor-eyes.js`

```js
// バイザーの目。64x17 個の点の明るさを毎フレーム計算し、シェーダーは点を描くだけにする。
// 表情は輪郭までの距離に直して混ぜるので、丸い目からハートへも、間の形を通って変わる。
import * as THREE from 'three';
import { DOTS, LIVE, TRAITS } from './visor-faces.js';

const COLS = 64, ROWS = 17, BOX = 19, MID = 9, EYE = 14; // EYE: 顔の中心から目の中心までのマス数
export const FACES = Object.keys(TRAITS);

const HEAD = /* glsl */ `
uniform sampler2D uDots;
uniform vec3 uEye, uCore; // 点の色と、中心の明るい色
vec3 visorEyes(vec2 uv) {
  const float STEP = .014; // 点の間隔(m)
  vec2 m = vec2((uv.x - .5) * .92, (1. - uv.y) * .35 + 1.0325 - 1.207) / STEP + vec2(32., 8.5);
  vec2 cell = floor(m), d = m - cell - .5;
  float w = fwidth(m.y) * .8 + .02, lit = 0., halo = 0.;
  for (int j = -2; j <= 2; j++) for (int i = -2; i <= 2; i++) {
    ivec2 c = ivec2(cell) + ivec2(i, j);
    if (c.x < 0 || c.y < 0 || c.x > 63 || c.y > 16) continue;
    float v = texelFetch(uDots, c, 0).r;
    vec2 q = d - vec2(float(i), float(j));
    halo += v * exp(-dot(q, q) * .55);
    if (i == 0 && j == 0) lit = v;
  }
  float edge = smoothstep(.46, .42, abs(uv.x - .5) * .92);
  float r = mix(.16, .47, smoothstep(0., .7, lit)), len = length(d);
  float disc = smoothstep(r + w, r - w, len);
  vec3 dot_ = mix(uEye, uCore, smoothstep(.42, .0, len) * lit) * (lit * 1.08 + .012);
  return (dot_ * disc + uEye * halo * .035) * edge;
}`;

/** 行き過ぎてから戻るばね */
class Spring {
  constructor(value, stiffness, damping) { Object.assign(this, { value, target: value, speed: 0, stiffness, damping }); }
  step(dt) {
    this.speed += ((this.target - this.value) * this.stiffness - this.speed * this.damping) * dt;
    this.value += this.speed * dt;
    return this.value;
  }
}
const mix = (a, b, t) => a + (b - a) * t, clamp = (x) => Math.max(0, Math.min(1, x));
const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };

/** 点の並びと、輪郭までの距離(内側が負)を、マスの表にする。y は上が正 */
function prepare(name, side) {
  const lit = new Float32Array(BOX * BOX), far = new Float32Array(BOX * BOX);
  if (LIVE[name]) {
    for (let j = 0; j < BOX; j++) for (let i = 0; i < BOX; i++) lit[j * BOX + i] = LIVE[name]((i - MID) * (side ? 1 : -1), j - MID, 0);
  } else {
    const rows = DOTS[name].map((r) => r[side]), h = rows.length, w = rows[0].length;
    rows.forEach((row, j) => [...row].forEach((c, i) => { lit[(MID + Math.floor(h / 2) - j) * BOX + MID - Math.floor(w / 2) + i] = c === '#' ? 1 : c === '+' ? 0.3 : 0; }));
  }
  for (let j = 0; j < BOX; j++) for (let i = 0; i < BOX; i++) {
    const on = lit[j * BOX + i] > 0.4;
    let best = 99;
    for (let v = 0; v < BOX; v++) for (let u = 0; u < BOX; u++) if ((lit[v * BOX + u] > 0.4) !== on) best = Math.min(best, Math.hypot(u - i, v - j));
    far[j * BOX + i] = on ? 0.5 - best : best - 0.5;
  }
  return { lit, far };
}
/** 表を、マスの途中の位置でも読む */
function read(map, x, y, out) {
  x += MID; y += MID;
  const i = Math.floor(x), j = Math.floor(y), u = x - i, v = y - j;
  const at = (a, b) => (a < 0 || b < 0 || a >= BOX || b >= BOX ? out : map[b * BOX + a]);
  return mix(mix(at(i, j), at(i + 1, j), u), mix(at(i, j + 1), at(i + 1, j + 1), u), v);
}
const noise = (n) => { const s = Math.sin(n * 127.1) * 43758.5453; return s - Math.floor(s); };

export class VisorEyes {
  constructor(root) {
    this.maps = Object.fromEntries(FACES.map((n) => [n, [prepare(n, 0), prepare(n, 1)]]));
    this.dots = new Float32Array(COLS * ROWS);
    this.bytes = new Uint8Array(COLS * ROWS);
    this.texture = new THREE.DataTexture(this.bytes, COLS, ROWS, THREE.RedFormat);
    this.texture.unpackAlignment = 1;
    this.eye = { value: new THREE.Color(0.13, 0.74, 0.86) };
    this.core = { value: new THREE.Color(0.46, 0.95, 0.98) };
    root.traverse((o) => {
      if (o.material?.name !== 'mat_visor_screen') return;
      const m = (o.material = o.material.clone());
      m.emissiveMap = null; // GLB に入れた静止画の目は、動く目に置き換える
      m.emissive.set(0);
      m.defines = { ...m.defines, USE_UV: '' };
      m.onBeforeCompile = (s) => {
        Object.assign(s.uniforms, { uDots: { value: this.texture }, uEye: this.eye, uCore: this.core });
        s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\n${HEAD}`).replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance += visorEyes(vUv);')
          .replace('#include <aomap_fragment>', '#include <aomap_fragment>\nreflectedLight.directSpecular *= .06; reflectedLight.indirectSpecular *= .5;'); // 照明の映り込みが目より目立たないようにする
      };
    });
    this.mood = this.from = 'idle';
    this.morph = 1;
    this.look = [new Spring(0, 260, 25), new Spring(0, 260, 25)];
    this.pop = new Spring(1, 230, 13); // 表情が変わるときの、伸び縮み
    this.pointer = null; // 見る相手。[-1..1, -1..1]。無ければ、あちこちを見る
    this.blink = 0;
    this.nextBlink = 1.6;
    this.nextGlance = 0.6;
    this.age = 0;
  }

  setMood(name) {
    if (!TRAITS[name] || name === this.mood) return;
    this.from = this.mood;
    this.mood = name;
    this.morph = 0;
    this.age = 0;
    this.pop.speed += 3.2;
  }

  /** 1 つの表情の、その場所の明るさと距離 */
  sample(name, side, x, y, time) {
    const map = this.maps[name][side];
    if (LIVE[name]) return [LIVE[name](side ? x : -x, y, time), read(map.far, x, y, 4)];
    return [read(map.lit, x, y, 0), read(map.far, x, y, 4)];
  }

  update(dt, time) {
    dt = Math.min(dt, 1 / 20);
    this.age += dt;
    const trait = TRAITS[this.mood];
    // まばたき。閉じるのは速く、開くのはゆっくり。ときどき 2 回続ける
    if ((this.nextBlink -= dt) < 0) {
      this.blink = 1;
      this.nextBlink = Math.random() < 0.22 ? 0.28 : 1.8 + Math.random() * 3.6;
    }
    this.blink = Math.max(0, this.blink - dt * 4.6);
    let lid = trait.blink ? 1 - Math.sin(this.blink ** 1.7 * Math.PI) * 0.86 : 1;
    if (trait.droop) lid *= 1 - 0.30 * smooth(0.55, 1, Math.sin(time * 0.9)); // うとうとする
    // 視線。止まっては、次の所へ素早く移る。止まる所は点の並びに合わせる
    if (this.pointer) [this.look[0].target, this.look[1].target] = [Math.round(this.pointer[0] * 3), Math.round(this.pointer[1] * 2)];
    else if ((this.nextGlance -= dt) < 0) {
      this.nextGlance = 0.6 + Math.random() * 2.2;
      const rest = Math.random() < 0.4;
      this.look[0].target = rest ? 0 : Math.round((Math.random() * 2 - 1) * 3);
      this.look[1].target = rest ? 0 : Math.round((Math.random() * 2 - 1) * 1.4);
      if (!rest && Math.random() < 0.35) this.nextBlink = Math.min(this.nextBlink, 0.05); // 大きく視線を移すときは、まばたきを挟む
    }
    let [gx, gy] = this.look.map((s) => s.step(dt) * trait.look);
    this.pop.target = 1;
    let size = this.pop.step(dt);
    if (trait.beat) size *= 1 + 0.13 * Math.max(0, Math.sin(time * 7)) ** 3 + 0.07 * Math.max(0, Math.sin(time * 7 - 1.1)) ** 3; // 鼓動
    if (trait.bob) gy += Math.round(Math.max(0, Math.sin(time * 5)) * 0.8);
    if (trait.tremble) gx += 0.22 * Math.sin(time * 23) * smooth(0.2, 0.9, Math.sin(time * 1.3));
    this.morph = Math.min(1, this.morph + dt / 0.34);
    const t = smooth(0, 1, this.morph), beat = Math.floor(time * 11);
    for (let j = 0; j < ROWS; j++) for (let i = 0; i < COLS; i++) {
      const side = i < COLS / 2 ? 0 : 1, k = j * COLS + i;
      let x = i + 0.5 - 32 - (side ? EYE + 0.5 : -EYE - 0.5) - gx, y = j - 8 - gy;
      if (trait.glitch && (trait.glitch === 2 || side === 1) && noise(beat * 3.7 + j) > (trait.glitch === 2 ? 0.93 : 0.72)) x += Math.round((noise(beat + j * 9.1) - 0.5) * 5); // 行ごとにずれる
      x /= size;
      y /= size * Math.max(0.1, lid);
      const [lit, far] = this.sample(this.mood, side, x, y, time);
      let goal = lit;
      if (t < 1) {
        const [, old] = this.sample(this.from, side, x, y, time);
        const between = smooth(0.55, -0.35, mix(old, far, clamp(t * 1.25 - noise(k) * 0.25)));
        goal = mix(between, lit, smooth(0.7, 1, t));
      }
      if (trait.glitch && lit > 0.4 && noise(k + beat * 1.3) > 0.94) goal *= 0.25;
      goal *= 0.93 + 0.07 * Math.sin(time * (1.4 + noise(k)) + k);
      const now = this.dots[k];
      this.dots[k] = now + (goal - now) * (1 - Math.exp(-dt * (goal > now ? 46 : 20 + 10 * noise(k + 5)))); // つくのは速く、消えるのは残像を引く
      this.bytes[k] = Math.round(clamp(this.dots[k]) * 255);
    }
    this.texture.needsUpdate = true;
  }
}
```

### 素体のプリントの切り替え

`demo/cyber/print-face.js`

```js
// 素体に貼る顔のプリント。4x4 の画像をずらして 16 の表情を切り替える。変わる前に、まばたきを 1 コマ挟む。
// 口が「ω」でない表情では、頭と板の「mouth_flat」を 1 にして、立体の口の段差を平らにする。
import * as THREE from 'three';
import { FACES } from './visor-eyes.js';

const OMEGA = ['idle', 'blink', 'happy', 'wink']; // 立体の口の段差に重なる表情
const at = (name) => { const i = FACES.indexOf(name); return [(i % 4) / 4, Math.floor(i / 4) / 4]; };

export class PrintFace {
  constructor(root, head) {
    this.molds = [];
    root.traverse((o) => { if (o.material?.name === 'mat_face_decal') this.mesh = o; });
    for (const x of [root, head]) x.traverse((o) => { if (o.morphTargetDictionary && 'mouth_flat' in o.morphTargetDictionary) this.molds.push([o, o.morphTargetDictionary.mouth_flat]); });
    const m = this.mesh.material;
    Object.assign(m, { transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
    m.map.anisotropy = 8;
    // まばたきでは、目だけを「まばたき」のマスから読む。鼻と口は、いまの表情のまま残す
    this.lid = { value: [0, 0] };
    // 絵の線は、縁が暗い紺、内側が黒。暗い体では、縁だけを明るい色(ink)に替える。舌などの色は残す
    this.ink = { value: new THREE.Color(0, 0, 0) };
    this.lip = { value: new THREE.Color(0, 0, 0) }; // 口の線
    // 立体の鼻がある頭では、裏に隠れる鼻の絵を、立体の鼻と同じ色にする。はみ出しても、二重に見えない
    this.nose = { value: new THREE.Vector4(0, 0, 0, 0) };
    // 鼻の絵が要らない頭(ドラゴン)では、鼻の絵を透明にする
    this.bare = { value: 0 };
    head.traverse((o) => { if (o.material?.name === 'mat_nose') this.solid = true; if (o.userData.hidesPrintNose) this.bare.value = 1; this.painted ??= o.userData.paintedFace; });
    m.onBeforeCompile = (shader) => {
      Object.assign(shader.uniforms, { lid: this.lid, ink: this.ink, lip: this.lip, nose: this.nose, bare: this.bare });
      shader.fragmentShader = `uniform vec2 lid;\nuniform vec3 ink;\nuniform vec3 lip;\nuniform vec4 nose;\nuniform float bare;\n${shader.fragmentShader}`.replace('#include <map_fragment>', `
        vec2 cell = fract(vMapUv * 4.0) * 512.0;
        bool mouth = cell.y > 280.0 || (cell.y > 228.0 && abs(cell.x - 256.0) < 44.0);
        vec4 print = textureGrad(map, vMapUv + (mouth ? vec2(0.0) : lid), dFdx(vMapUv), dFdy(vMapUv));
        vec3 seen = pow(print.rgb, vec3(1.0 / 2.2));
        float edge = smoothstep(0.15, 0.85, (seen.b - max(seen.r, seen.g)) / 0.13); // 紺の所が、線の縁
        print.rgb = mix(print.rgb, print.rrr, edge) + (mouth ? lip : ink) * edge;
        if (cell.y > 236.0 && cell.y < 292.0 && abs(cell.x - 256.0) < 46.0) { print.rgb = mix(print.rgb, nose.rgb, nose.a); print.a *= 1.0 - bare; }
        diffuseColor *= print;`);
    };
    this.on = false; // プリントが見えている間だけ、口を平らにする
    this.flat = 0;
    this.mood = 'idle';
    this.hold = 0;
    this.next = 2;
    this.show('idle');
  }

  /** 線の縁の色と、鼻の色(THREE.Color)を替える。onPrimary は、腹と同じ色に塗った面での線の色 */
  setInk(ink, onPrimary, nose) {
    this.ink.value.set(this.painted === 'mask' ? onPrimary : ink);
    this.lip.value.set(this.painted ? onPrimary : ink);
    this.nose.value.set(nose.r, nose.g, nose.b, this.solid ? 1 : 0);
  }

  show(name) {
    this.shown = name;
    this.mesh.material.map.offset.set(...at(name));
    this.lid.value = [0, 0];
  }

  blink(time) {
    this.hold = time;
    if (OMEGA.includes(this.mood)) return this.show('blink');
    this.show(this.mood);
    const [a, b] = at('blink'), [c, d] = at(this.mood);
    this.lid.value = [a - c, b - d];
  }

  setMood(name) {
    if (name === this.mood) return;
    this.mood = name;
    this.blink(0.1);
  }

  update(dt, time) {
    const goal = this.on && !OMEGA.includes(this.shown) ? 1 : 0;
    this.flat += (goal - this.flat) * Math.min(1, dt * 18);
    for (const [o, i] of this.molds) o.morphTargetInfluences[i] = this.flat;
    if (this.hold > 0) {
      if ((this.hold -= dt) <= 0) this.show(this.mood);
      return;
    }
    if (this.mood === 'talk_open' || this.mood === 'talk_half') { // 話す。口の開きを替え続ける
      this.show(Math.sin(time * 17) + Math.sin(time * 11) > 0 ? 'talk_open' : 'talk_half');
      return;
    }
    if (['idle', 'surprised', 'sad', 'angry'].includes(this.mood) && (this.next -= dt) < 0) {
      this.next = 1.8 + Math.random() * 3.4;
      this.blink(0.1);
    }
  }
}
```

### 尻尾の動き

`demo/cyber/tail-motion.js`

```js
// 尻尾の動き。関節ごとにばねを持ち、先の節ほど柔らかく、遅れてついてくる。
// 自分で揺れる動きと、体が動いたときの遅れを足す。関節は tail_01〜tail_04。
import * as THREE from 'three';

const LIMIT = 0.62;
const FLOOR = 0.046; // 節の太さの分。節の中心を、床(高さ 0)からこれだけ上に保つ
const TIP = new THREE.Vector3(-0.117, 0.017, -0.101); // 最後の関節から先端まで
const q = new THREE.Quaternion(), dq = new THREE.Quaternion(), e = new THREE.Euler(0, 0, 0, 'YXZ');
const at = new THREE.Vector3(), v = new THREE.Vector3(), push = new THREE.Vector3();
const from = new THREE.Vector3(), way = new THREE.Vector3(), goal = new THREE.Vector3(), back = new THREE.Vector3(), turn = new THREE.Quaternion(), above = new THREE.Quaternion();

/** 気分ごとの揺れ。横の幅、縦の幅、速さ、上げ具合 */
export const SWAYS = {
  calm: [0.20, 0.07, 1.7, 0.0],
  happy: [0.34, 0.10, 5.2, 0.16],
  alert: [0.07, 0.05, 2.6, 0.26],
  sleepy: [0.09, 0.03, 0.9, -0.06],
};

export class TailMotion {
  constructor(root) {
    this.root = root;
    this.joints = [1, 2, 3, 4].map((i) => {
      const node = root.getObjectByName(`tail_0${i}`);
      return { node, rest: node.quaternion.clone(), yaw: 0, pitch: 0, vy: 0, vp: 0 };
    });
    this.sway = [...SWAYS.calm];
    this.phase = 0;
    this.mood = 'calm';
    this.reset();
  }

  /** 瞬間移動のあとに呼ぶ */
  reset() {
    this.root.updateWorldMatrix(true, false);
    this.q = this.root.getWorldQuaternion(new THREE.Quaternion());
    this.at = this.root.getWorldPosition(new THREE.Vector3());
    this.v = new THREE.Vector3();
  }

  update(dt) {
    if (dt <= 0) return;
    dt = Math.min(dt, 1 / 20);
    SWAYS[this.mood].forEach((x, i) => { this.sway[i] += (x - this.sway[i]) * Math.min(1, dt * 2.5); });
    const [wide, high, speed, lift] = this.sway;
    this.phase += speed * dt;

    // 付け根が動いた分を、尻尾から見た向きで求める
    this.root.updateWorldMatrix(true, false);
    this.root.getWorldQuaternion(q);
    this.root.getWorldPosition(at);
    dq.copy(q).invert().multiply(this.q); // 前の姿勢へ戻る回転 = 取り残される分
    e.setFromQuaternion(dq);
    v.copy(at).sub(this.at).divideScalar(dt);
    push.copy(v).sub(this.v).applyQuaternion(dq.copy(q).invert()).clampLength(0, 1.2);
    this.q.copy(q);
    this.at.copy(at);
    this.v.copy(v);

    this.joints.forEach((j, i) => {
      const t = i / 3;
      const k = 74 - 40 * t, c = 9.5 - 4.2 * t; // 先ほど柔らかい
      const wave = this.phase - i * 0.78;
      const yaw = Math.sin(wave) * wide * (0.55 + 0.6 * t) + Math.sin(wave * 0.37 + 1) * wide * 0.25;
      const pitch = Math.sin(wave * 0.61 + 0.7) * high * (0.6 + t) + lift * (1 - 0.35 * t);
      j.yaw += e.y * (0.42 - 0.10 * i);
      j.pitch += e.x * (0.42 - 0.10 * i);
      j.vy += (yaw - j.yaw) * k * dt - j.vy * c * dt + push.x * 0.55;
      j.vp += (pitch - j.pitch) * k * dt - j.vp * c * dt + push.y * 0.55;
      j.yaw = THREE.MathUtils.clamp(j.yaw + j.vy * dt, -LIMIT, LIMIT);
      j.pitch = THREE.MathUtils.clamp(j.pitch + j.vp * dt, -LIMIT, LIMIT);
      j.node.quaternion.copy(j.rest).multiply(dq.setFromEuler(e2.set(j.pitch, j.yaw, 0)));
    });
    this.rest();
  }

  /** 床より下へ向かう節を、付け根の側から順に寝かせる。座ると腰が後ろへ倒れ、尻尾が真下を向くため */
  rest() {
    back.set(0, 1, -1).applyQuaternion(q); // 立っても座っても、水平の向きは体の後ろになる
    back.setY(0).normalize();
    this.joints.forEach(({ node }, i) => {
      node.updateWorldMatrix(!i, true);
      from.setFromMatrixPosition(node.matrixWorld);
      const next = this.joints[i + 1]?.node;
      way.copy(next ? goal.setFromMatrixPosition(next.matrixWorld) : goal.copy(TIP).applyMatrix4(node.matrixWorld)).sub(from);
      const long = way.length(), y = Math.min(0.9, (FLOOR - from.y) / long);
      way.divideScalar(long);
      if (way.y >= y) return;
      goal.copy(way).setY(0).addScaledVector(back, Math.min(1, (y - way.y) * 1.5)); // 深く沈むほど、後ろへ向ける
      goal.normalize().multiplyScalar(Math.sqrt(1 - y * y)).setY(y);
      node.parent.getWorldQuaternion(above);
      turn.setFromUnitVectors(way, goal).multiply(above).premultiply(above.invert());
      node.quaternion.premultiply(turn);
      node.updateWorldMatrix(false, true);
    });
  }
}
const e2 = new THREE.Euler(0, 0, 0, 'YXZ');
```

### 面を 1 つにまとめる

`demo/cyber/merge.js`

```js
// 描画の回数を減らすために、1 つの部品の中の面を、読み込んだあとで 1 つにまとめる。
// 頂点には、くぼみの陰、粗さ、金属、発光の強さと、材質の番号を持たせる。色は番号で配色の表(uniform)から読むので、面をまとめ直さずに替えられる。
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { SLOTS } from './palette.js';

const KEEP = /^mat_(visor_screen|face_decal|emissive_holo)$/; // 式で動く画面、絵、透ける面は、まとめない

/** 圧縮で整数になった値を、小数に戻す */
const floats = (a, size) => {
  const out = new Float32Array(a.count * size);
  for (let i = 0; i < a.count; i++) for (let c = 0; c < size; c++) out[i * size + c] = a.getComponent(i, c);
  return new THREE.BufferAttribute(out, size);
};
const fill = (count, values) => new THREE.BufferAttribute(Float32Array.from({ length: count * values.length }, (_, i) => values[i % values.length]), values.length);

/** すべての部品で同じ材質を使う。palette は、SLOTS の順に並べた THREE.Color */
export function sharedMaterial(palette) {
  const m = new THREE.MeshStandardMaterial({ name: 'mat_merged', vertexColors: true, roughness: 1, metalness: 1 });
  m.onBeforeCompile = (s) => {
    s.uniforms.uPalette = { value: palette };
    s.vertexShader = `uniform vec3 uPalette[${SLOTS.length}];\nattribute vec4 finish;\nvarying vec2 vFinish;\nvarying vec3 vGlow;\n${s.vertexShader}`
      .replace('#include <color_vertex>', '#include <color_vertex>\nvec3 slotColor = uPalette[int(finish.w + .5)];\nvColor.rgb *= slotColor;\nvFinish = finish.xy;\nvGlow = slotColor * finish.z;');
    s.fragmentShader = `varying vec2 vFinish;\nvarying vec3 vGlow;\n${s.fragmentShader}`
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = vFinish.x;')
      .replace('#include <metalnessmap_fragment>', 'float metalnessFactor = vFinish.y;')
      .replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance += vGlow;');
  };
  return m;
}

/** 発光の強さ。GLB の発光は、材質の色に強さを掛けた値になっている */
export const glowOf = (m) => Math.max(...m.emissive.toArray()) * m.emissiveIntensity / Math.max(...m.color.toArray());

/** root の中の面を 1 つにまとめる。節が動く部品(尻尾)は、節を骨として扱う */
export function mergePart(root, material) {
  root.updateMatrixWorld(true);
  const meshes = [];
  root.traverse((o) => { if (o.isMesh && !KEEP.test(o.material.name) && !o.geometry.morphAttributes.position) meshes.push(o); });
  if (meshes.length < 2) return;
  const own = meshes[0].isSkinnedMesh ? meshes[0] : null; // 体。もとの骨をそのまま使う
  const nodes = own ? [] : [...new Set(meshes.map((m) => m.parent))];
  const inverse = root.matrixWorld.clone().invert();
  const parts = meshes.map((mesh) => {
    const from = mesh.geometry, to = new THREE.BufferGeometry(), n = from.attributes.position.count, m = mesh.material;
    to.setAttribute('position', floats(from.attributes.position, 3));
    to.setAttribute('normal', floats(from.attributes.normal, 3));
    if (own) to.applyMatrix4(own.skeleton.boneInverses[0].clone().multiply(own.bindMatrix).invert().multiply(mesh.skeleton.boneInverses[0]).multiply(mesh.bindMatrix)); // 圧縮で面ごとに違う縮尺を、そろえる
    else to.applyMatrix4(new THREE.Matrix4().multiplyMatrices(inverse, mesh.matrixWorld));
    const slot = SLOTS.indexOf(m.name);
    if (slot < 0) throw new Error(`palette.js に無い材質: ${m.name}`);
    to.setAttribute('color', from.attributes.color ? floats(from.attributes.color, 3) : fill(n, [1, 1, 1]));
    to.setAttribute('finish', fill(n, [m.roughness, m.metalness, glowOf(m), slot]));
    if (own || nodes.length > 1) {
      to.setAttribute('skinIndex', own ? new THREE.BufferAttribute(Uint16Array.from(floats(from.attributes.skinIndex, 4).array), 4) : new THREE.BufferAttribute(Uint16Array.from(fill(n, [nodes.indexOf(mesh.parent), 0, 0, 0]).array), 4));
      to.setAttribute('skinWeight', own ? floats(from.attributes.skinWeight, 4) : fill(n, [1, 0, 0, 0]));
    }
    to.setIndex([...from.index.array]);
    return to;
  });
  const skinned = own || nodes.length > 1;
  const made = new (skinned ? THREE.SkinnedMesh : THREE.Mesh)(mergeGeometries(parts), material);
  made.name = `${root.name || 'part'}_merged`;
  made.frustumCulled = false;
  if (own) {
    made.position.copy(own.position); made.quaternion.copy(own.quaternion); made.scale.copy(own.scale);
    own.parent.add(made);
    made.bind(own.skeleton, own.bindMatrix);
  } else {
    root.add(made);
    if (skinned) {
      made.updateMatrixWorld(true);
      made.bind(new THREE.Skeleton(nodes), made.matrixWorld);
    }
  }
  meshes.forEach((m) => m.removeFromParent());
}
```

### 表示

`demo/cyber/viewer.js`

```js
// Cyberkemono の表示。体のソケットに頭と装備を付け、動き、目、尻尾を毎フレーム進める。
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { glowOf, mergePart, sharedMaterial } from './merge.js';
import { paletteOf, resolve, SLOTS } from './palette.js';
import { PrintFace } from './print-face.js';
import { TailMotion } from './tail-motion.js';
import { FACES, VisorEyes } from './visor-eyes.js';

export { FACES };

export const GEAR = [
  ['visor_cyber_01', 'socket_face_eyes', 'バイザー'], ['headset_cyber_01', 'socket_head_top', 'ヘッドセット'], ['backpack_jet_01', 'socket_back', 'バックパック'],
  ['tail_mech_01', 'socket_tail', '尻尾'], ['wrist_holo_01', 'socket_hand_L', 'ホログラム'], ['wrist_blade_01', 'socket_hand_R', 'ブレード'],
];
export const ANIMALS = [['cat', 'ネコ'], ['fox', 'キツネ'], ['dog', 'イヌ'], ['rabbit', 'ウサギ'], ['bear', 'クマ'], ['mouse', 'ネズミ'], ['sheep', 'ヒツジ'], ['deer', 'シカ'], ['dragon', 'ドラゴン'], ['lion', 'ライオン'], ['pig', 'ブタ'], ['monkey', 'サル']];
/** 動き、表示名、目の表情、尻尾の気分 */
export const MOTIONS = [
  ['idle', '待機', 'idle', 'calm'], ['walk', '歩く', 'idle', 'calm'], ['run', '走る', 'angry', 'alert'], ['cheer', '喜ぶ', 'happy', 'happy'],
  ['jump', '跳ぶ', 'surprised', 'alert'], ['sit', '座る', 'sleepy', 'sleepy'], ['spin', '回る', 'dizzy', 'happy'], ['', 'Tポーズ', 'happy', 'calm'],
];

export async function createViewer(box, modelsUrl) {
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.toneMapping = THREE.NeutralToneMapping;
  box.append(renderer.domElement);
  const scene = new THREE.Scene();
  scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.03).texture;
  scene.environmentIntensity = 0.54;
  const sun = new THREE.DirectionalLight('#fffaf4', 0.8);
  sun.position.set(-2.2, 4.2, 3.4);
  const rim = new THREE.DirectionalLight('#f4f7fa', 1.05);
  rim.position.set(2.5, 2, -3.5);
  scene.add(sun, rim);

  const camera = new THREE.PerspectiveCamera(26, 1, 0.1, 50);
  camera.position.set(1.75, 1.35, 4.6);
  const controls = new OrbitControls(camera, renderer.domElement);
  Object.assign(controls, { enableDamping: true, enablePan: false, enableZoom: false, minPolarAngle: 0.5, maxPolarAngle: 1.75 });
  controls.target.set(0, 0.82, 0);

  const data = await (await fetch(modelsUrl)).json();
  const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  const load = (id) => loader.parseAsync(Uint8Array.from(atob(data[id]), (c) => c.charCodeAt(0)).buffer, '');
  const [body, head, print, ...gear] = await Promise.all(['body_cyber_cat_01', 'head_cyber_cat_01', 'face_print_cat_01', ...GEAR.map(([id]) => id)].map(load));
  const inks = SLOTS.map(() => new THREE.Color()), coat = sharedMaterial(inks);
  for (const part of [body, ...gear]) mergePart(part.scene, coat); // 60 回だった描画が 13 回になる
  const pal = body.scene;
  scene.add(pal);
  pal.getObjectByName('socket_head').add(head.scene);
  pal.getObjectByName('socket_face').add(print.scene);
  GEAR.forEach(([, at], i) => pal.getObjectByName(at).add(gear[i].scene));
  pal.traverse((o) => { o.frustumCulled = false; if (o.material?.transparent) o.material.depthWrite = false; });
  // 光が肌に落ちる、淡い照り返し
  const spills = [];
  for (const [i, x, y, z, power] of [[1, 0.52, -0.38, 0.05, 0.05], [1, -0.52, -0.38, 0.05, 0.05], [4, 0, 0.12, 0, 0.05]]) {
    const l = new THREE.PointLight('#38d3e6', power, 0.6, 1.6);
    l.position.set(x, y, z);
    gear[i].scene.add(l);
    spills.push(l);
  }
  // 足元の影
  const c = Object.assign(document.createElement('canvas'), { width: 128, height: 128 }), g = c.getContext('2d');
  const fade = g.createRadialGradient(64, 64, 8, 64, 64, 64);
  fade.addColorStop(0, 'rgba(20,28,38,.42)');
  fade.addColorStop(1, 'rgba(20,28,38,0)');
  g.fillStyle = fade;
  g.fillRect(0, 0, 128, 128);
  const shadow = new THREE.Mesh(new THREE.PlaneGeometry(1.25, 0.95), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false }));
  shadow.rotation.x = -Math.PI / 2;
  shadow.position.y = 0.001;
  scene.add(shadow);

  const mixer = new THREE.AnimationMixer(pal);
  const eyes = new VisorEyes(gear[0].scene);
  // 頭とプリントは、動物ごとに 1 組。ネコ以外は、選んだときに読む
  const heads = { cat: { head: head.scene, print: print.scene, face: new PrintFace(print.scene, head.scene) } };
  /** 頭の形をヘッドセットに合わせ、合わない耳の箱を隠す */
  const fitHeadset = () => heads[kind].head.traverse((o) => {
    if (!o.isMesh) return;
    const i = o.morphTargetDictionary?.headset_fit;
    if (i !== undefined) o.morphTargetInfluences[i] = gear[1].scene.visible ? 1 : 0;
  });
  let kind = 'cat';
  print.scene.visible = false; // バイザーを付けている間は、プリントを隠す
  async function headOf(id) {
    if (heads[id]) return heads[id];
    const more = await (await fetch(modelsUrl.replace('models.json', `head_${id}.json`))).json(), open = async (name) => (await loader.parseAsync(Uint8Array.from(atob(more[name]), (c) => c.charCodeAt(0)).buffer, '')).scene;
    const [h, p] = await Promise.all([open(`head_cyber_${id}_01`), open(`face_print_${id}_01`)]);
    p.traverse((o) => { if (o.isMesh) o.material = heads.cat.face.mesh.material.clone(); }); // 絵は、どの頭も同じ 1 枚を使う
    for (const x of [h, p]) x.traverse((o) => { o.frustumCulled = false; });
    return (heads[id] ??= { head: h, print: p, face: new PrintFace(p, h) });
  }
  const tail = new TailMotion(gear[3].scene);
  // 分解、面の線、骨
  const homes = [head.scene, ...gear.map((g) => g.scene)];
  const APART = [[0, 0.30, 0], [0, 0.02, 0.55], [0, 0.42, 0], [0, 0.05, -0.55], [0, -0.05, -0.45], [0.34, 0.10, 0], [-0.34, 0.10, 0]];
  const bones = new THREE.SkeletonHelper(pal);
  Object.assign(bones.material, { linewidth: 2, depthTest: false });
  bones.visible = false;
  scene.add(bones);
  const lines = [], ink = new THREE.MeshBasicMaterial({ name: 'ink', color: '#2b4a63', wireframe: true, transparent: true, opacity: 0.55, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 });
  /** まとめていない面(頭、鼻、ホログラム)と、まとめた面、目、照り返し、顔の線に、同じ配色を塗る */
  const paint = () => {
    const { colors, eye, core, spill, ink: line, inkOnPrimary } = resolve(viewer.colors);
    SLOTS.forEach((name, i) => inks[i].copy(colors[name]));
    for (const root of [pal, heads[kind].head]) root.traverse((o) => {
      const m = o.material, color = colors[m?.name];
      if (!color) return;
      const glow = (m.userData.glow ??= glowOf(m)); // 発光の強さは、塗る前に 1 回だけ読む
      m.color.copy(color);
      m.emissive.copy(color).multiplyScalar(glow);
      m.emissiveIntensity = 1;
    });
    eyes.eye.value.copy(eye);
    eyes.core.value.copy(core);
    for (const l of spills) l.color.copy(spill);
    viewer.face.setInk(line, inkOnPrimary, colors.mat_nose);
  };
  let apart = 0, action, idle = 0, now = '';
  const viewer = {
    renderer, scene, camera, controls, pal, eyes, face: heads.cat.face, tail, gear, mixer, paused: false,
    variant: 'vinyl', colors: paletteOf('cat', 'vinyl'),
    /** 配色を替える。名前(vinyl、natural、stealth、pastel)か、一部の色({ skin: '#...' })を渡す */
    setPalette(next) {
      if (typeof next === 'string') {
        viewer.colors = paletteOf(kind, next);
        viewer.variant = next;
      } else {
        viewer.colors = { ...viewer.colors, ...next };
        viewer.variant = null; // 手で選んだ色は、動物を替えても残す
      }
      paint();
      viewer.oncolor?.(viewer.colors, viewer.variant);
    },
    play(id) {
      now = id;
      const [, , mood, sway] = MOTIONS.find((m) => m[0] === id);
      viewer.mood = mood;
      if (!viewer.fixed) viewer.express(mood, false);
      tail.mood = sway;
      idle = 0;
      const next = id ? mixer.clipAction(THREE.AnimationClip.findByName(body.animations, id)) : null;
      if (!next) mixer.stopAllAction();
      else {
        next.reset().play();
        if (action && action !== next) next.crossFadeFrom(action, 0.25);
      }
      action = next;
    },
    get animal() { return kind; },
    /** 頭を、別の動物に替える */
    async setAnimal(id) {
      viewer.want = id;
      const next = await headOf(id), last = heads[kind];
      if (viewer.want !== id || id === kind) return;
      const wired = viewer.wired, boned = bones.visible;
      viewer.wire(false);
      viewer.bones(false);
      lines.length = 0;
      last.head.removeFromParent();
      last.print.removeFromParent();
      next.head.position.copy(last.head.position);
      pal.getObjectByName('socket_head').add(next.head);
      pal.getObjectByName('socket_face').add(next.print);
      GEAR.forEach(([, at], i) => next.head.getObjectByName(at)?.add(gear[i].scene)); // バイザーとヘッドセットは、頭のソケットに付く
      next.print.visible = next.face.on = last.face.on;
      next.face.mood = last.face.mood;
      next.face.show(last.face.mood);
      homes[0] = next.head;
      viewer.face = next.face;
      kind = id;
      let hide = false;
      next.head.traverse((o) => { hide ||= !!o.userData.hidesEarUnit; });
      const unit = gear[1].scene.getObjectByName('ear_unit'); // まとめた面では、節を骨として使っている。もとの縮尺は、圧縮で 1 ではない
      if (unit) unit.scale.copy(unit.userData.size ??= unit.scale.clone()).multiplyScalar(hide ? 0 : 1);
      fitHeadset();
      viewer.setPalette(viewer.variant ?? {});
      if (wired) viewer.wire(true);
      if (boned) viewer.bones(true);
    },
    /** 表情を選ぶ。keep なら、動きを替えてもそのままにする */
    express(name, keep = true) {
      viewer.fixed = keep;
      eyes.setMood(name);
      viewer.face.setMood(name);
      viewer.onface?.(name);
    },
    show(i, on) {
      gear[i].scene.visible = on;
      if (i === 0) heads[kind].print.visible = viewer.face.on = !on;
      if (i === 1) fitHeadset();
    },
    apart: false,
    wire(on) {
      viewer.wired = on;
      if (!lines.length) pal.traverse((o) => { if (o.isMesh && o.material.name !== 'mat_face_decal') lines.push([o, o.clone(false)]); });
      for (const [o, line] of lines) { // 同じ形をもう 1 つ重ね、暗い線だけを描く
        line.material = ink;
        line.position.set(0, 0, 0);
        line.quaternion.identity();
        line.scale.setScalar(1);
        if (on) o.add(line);
        else o.remove(line);
      }
    },
    bones(on) {
      bones.visible = on;
      pal.traverse((o) => { if (o.isMesh && o.material !== ink && o.material.name !== 'mat_face_decal') Object.assign(o.material, { transparent: on || o.material.name === 'mat_emissive_holo', opacity: o.material.name === 'mat_emissive_holo' ? 0.26 : on ? 0.35 : 1, needsUpdate: true }); });
    },
    step(dt) {
      viewer.time = (viewer.time ?? 0) + dt;
      if (now === 'idle' && !viewer.fixed && (idle += dt) > (eyes.mood === 'idle' ? 4.5 : 1.8)) { // 待機中は、ときどき表情を変える
        idle = 0;
        viewer.express(eyes.mood === 'idle' ? ['happy', 'wink', 'love'][Math.floor(Math.random() * 3)] : 'idle', false);
      }
      if (Math.abs(apart - (viewer.apart ? 1 : 0)) > 0.0005) {
        apart += ((viewer.apart ? 1 : 0) - apart) * Math.min(1, dt * 6);
        homes.forEach((o, i) => o.position.fromArray(APART[i]).multiplyScalar(apart));
        controls.target.y = 0.82 + 0.24 * apart; // 広がった部品が画面に入るまで引く
        camera.zoom = 1 - 0.36 * apart;
        camera.updateProjectionMatrix();
      }
      mixer.update(dt);
      tail.update(dt);
      eyes.update(dt, viewer.time);
      viewer.face.update(dt, viewer.time);
      const hips = pal.getObjectByName('hips');
      if (hips) shadow.position.set(hips.position.x, 0.001, hips.position.z);
    },
    /** 三面図と同じ画角の 1 枚。元の絵と同じ 2000x1125、1 m = 467 px */
    drawSheet() {
      renderer.autoClear = false;
      renderer.clear();
      for (const [x, deg] of [[405, 0], [1005, 90], [1595, 180]]) {
        const r = THREE.MathUtils.degToRad(deg), w = 1000 / 467, h = 562.5 / 467, cam = new THREE.OrthographicCamera(-w, w, h, -h, 0.1, 20);
        cam.position.set(Math.sin(r) * 8, (972 - 562.5) / 467, Math.cos(r) * 8);
        cam.lookAt(0, cam.position.y, 0);
        cam.translateX((1000 - x) / 467);
        renderer.clearDepth();
        renderer.render(scene, cam);
      }
      renderer.autoClear = true;
    },
    draw() { renderer.render(scene, viewer.sheet ?? camera); },
  };
  const fit = () => {
    const { clientWidth: w, clientHeight: h } = box;
    if (!w || !h) return;
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.fov = Math.max(26, 26 * Math.min(1.9, 0.74 / camera.aspect));
    camera.updateProjectionMatrix();
  };
  new ResizeObserver(fit).observe(box);
  fit();
  box.addEventListener('pointermove', (ev) => {
    if (ev.pointerType === 'touch') return;
    const r = box.getBoundingClientRect(), turn = controls.getAzimuthalAngle();
    eyes.pointer = Math.abs(turn) > 1.2 ? null : [THREE.MathUtils.clamp((ev.clientX - r.left) / r.width * 2 - 1 - 0, -1, 1), THREE.MathUtils.clamp(1 - (ev.clientY - r.top) / r.height * 2, -1, 1)];
  });
  box.addEventListener('pointerleave', () => { eyes.pointer = null; });
  const timer = new THREE.Timer();
  let seen = true;
  new IntersectionObserver(([x]) => { seen = x.isIntersecting; }).observe(box);
  renderer.setAnimationLoop(() => {
    timer.update();
    if (!seen) return;
    if (!viewer.paused) viewer.step(Math.min(timer.getDelta(), 0.1));
    controls.update();
    viewer.draw();
  });
  viewer.setPalette('vinyl');
  viewer.play('idle');
  return viewer;
}
```

### 表情シートからプリントの画像を作る

`scripts/print-sheet.mjs`

```js
// 顔のプリントのシート(灰色の地、4x4)から地を抜き、板の顔に貼る透明の画像を作る
//   node scripts/print-sheet.mjs assets/source/faces/print.jpg <出力.png> [1 辺の px = 2048]
// マスは鼻の位置でそろえる。切り替えても鼻が動かない
// 閉じた線の中(白目、ハイライト)は白で塗る。どの体の色でも、目の中に体の色が出ない
// 線は、縁を暗い紺(EDGE)、縁より内側を黒にする。暗い体では、紺の所だけを明るい色に替える(print-face.js)
// 鼻と口は 1.15 倍、目は 19 px 上へ。頭の鼻、口の段差、目のくぼみに重ねるための値(1 マス 512 px のとき)
import sharp from 'sharp';

const [from, to, size = '2048'] = process.argv.slice(2);
const OUT = +size / 4;
const EDGE = [12, 12, 46];
const RIM = 10; // 縁の幅。目の輪郭の線と同じ太さ(1 マス 512 px のとき)
const { data, info } = await sharp(from).removeAlpha().raw().toBuffer({ resolveWithObject: true });
const k = info.width / 1932, SPAN = 360 * k; // 1 マスに入れる範囲
const NOSE_X = [270, 734, 1198, 1661], NOSE_Y = [302, 772, 1245, 1720];
const px = (x, y, c) => data[(Math.round(y) * info.width + Math.round(x)) * 3 + c];
const cells = [];

/** つながった形ごとに分け、鼻と口は広げ、目は上げて、置き直す */
async function place(cell) {
  const u = OUT / 512, eyes = Buffer.from(cell), mouth = Buffer.from(cell), seen = new Uint8Array(OUT * OUT);
  const on = (i) => cell[i * 4 + 3] > 8;
  for (let i = 0; i < OUT * OUT; i++) {
    if (!on(i)) { eyes[i * 4 + 3] = mouth[i * 4 + 3] = 0; continue; }
    if (seen[i]) continue;
    const stack = [i], part = [];
    let left = OUT, right = 0, bottom = 0;
    seen[i] = 1;
    while (stack.length) {
      const p = stack.pop(), x = p % OUT, y = (p / OUT) | 0;
      part.push(p);
      left = Math.min(left, x); right = Math.max(right, x); bottom = Math.max(bottom, y);
      for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
        const X = x + a, Y = y + b, q = Y * OUT + X;
        if (X >= 0 && Y >= 0 && X < OUT && Y < OUT && !seen[q] && on(q)) { seen[q] = 1; stack.push(q); }
      }
    }
    const isMouth = bottom > 284 * u && right > 215 * u && left < 300 * u;
    for (const p of part) (isMouth ? eyes : mouth)[p * 4 + 3] = 0;
  }
  const image = (b) => sharp(b, { raw: { width: OUT, height: OUT, channels: 4 } });
  const k = 1.15, big = Math.round(OUT * k), up = Math.round(19 * u);
  const lower = await image(mouth).resize(big, big, { kernel: 'lanczos3' }).extract({ left: Math.round(256 * u * (k - 1)), top: Math.round(268 * u * (k - 1)), width: OUT, height: OUT }).png().toBuffer();
  const upper = await image(eyes).extract({ left: 0, top: up, width: OUT, height: OUT - up }).extend({ bottom: up, background: { r: 26, g: 26, b: 26, alpha: 0 } }).png().toBuffer();
  return finish(await sharp(upper).composite([{ input: lower }]).raw().toBuffer());
}

/** 外の地からの距離を測り、線の中を白で埋め、縁より内側の線を黒くする */
function finish(cell) {
  const u = OUT / 512, far = new Float32Array(OUT * OUT).fill(1e9), stack = [];
  const visit = (i) => { if (far[i] && cell[i * 4 + 3] < 128) { far[i] = 0; stack.push(i); } };
  for (let i = 0; i < OUT; i++) [i, (OUT - 1) * OUT + i, i * OUT, i * OUT + OUT - 1].forEach(visit);
  while (stack.length) {
    const p = stack.pop(), x = p % OUT;
    if (x) visit(p - 1);
    if (x < OUT - 1) visit(p + 1);
    if (p >= OUT) visit(p - OUT);
    if (p < OUT * (OUT - 1)) visit(p + OUT);
  }
  // 上から下へ、下から上への 2 回で、外の地までの距離(px)を求める
  for (const way of [1, -1]) for (let n = 0; n < OUT * OUT; n++) {
    const i = way > 0 ? n : OUT * OUT - 1 - n, x = i % OUT, y = (i / OUT) | 0;
    for (const [a, b, d] of [[-1, 0, 1], [0, -1, 1], [-1, -1, Math.SQRT2], [1, -1, Math.SQRT2]]) {
      const X = x + a * way, Y = y + b * way;
      if (X >= 0 && Y >= 0 && X < OUT && Y < OUT) far[i] = Math.min(far[i], far[Y * OUT + X] + d);
    }
  }
  for (let i = 0; i < OUT * OUT; i++) {
    const o = i * 4;
    if (far[i] <= 3 * u) {
      if (Math.max(cell[o], cell[o + 1], cell[o + 2]) <= 40) EDGE.forEach((v, c) => { cell[o + c] = v; });
      continue;
    }
    const a = cell[o + 3] / 255, rim = Math.min(1, Math.max(0, (RIM + 1 - far[i] / u) / 2));
    const vivid = Math.max(cell[o], cell[o + 1], cell[o + 2]) > 40;
    for (let c = 0; c < 3; c++) cell[o + c] = Math.round((vivid ? cell[o + c] : EDGE[c] * rim) * a + 255 * (1 - a));
    cell[o + 3] = 255;
  }
  return sharp(cell, { raw: { width: OUT, height: OUT, channels: 4 } }).png().toBuffer();
}
for (let n = 0; n < 16; n++) {
  const left = Math.round(NOSE_X[n % 4] * k - SPAN / 2), top = Math.round(NOSE_Y[n >> 2] * k - SPAN * 185 / 360), w = Math.round(SPAN);
  const ground = [0, 1, 2].map((c) => (px(left + 4, top + 4, c) + px(left + w - 4, top + w - 4, c)) / 2);
  const out = Buffer.alloc(w * w * 4);
  for (let y = 0; y < w; y++) for (let x = 0; x < w; x++) {
    const rgb = [0, 1, 2].map((c) => px(left + x, top + y, c)), o = (y * w + x) * 4;
    const vivid = Math.min(1, Math.max(0, (Math.max(...rgb) - Math.min(...rgb) - 10) / 14)); // 舌と涙は、色のまま残す
    const dark = Math.min(1, Math.max(0, (1 - Math.min(...rgb.map((v, c) => v / ground[c])) - 0.05) / 0.80));
    const a = Math.max(dark, vivid);
    out.set([...rgb.map((v, c) => Math.round(26 + (v - 26) * vivid)), Math.round(a * 255)], o);
  }
  const cell = await sharp(out, { raw: { width: w, height: w, channels: 4 } }).resize(OUT, OUT, { kernel: 'lanczos3' }).raw().toBuffer();
  cells.push({ input: await place(cell), left: (n % 4) * OUT, top: (n >> 2) * OUT });
}
await sharp({ create: { width: OUT * 4, height: OUT * 4, channels: 4, background: { r: 26, g: 26, b: 26, alpha: 0 } } }).composite(cells).png().toFile(to);
```

### 頭の面に沿う板を作る

`scripts/decal-face.mjs`

```js
// 板の顔を作る。頭の表面に沿った板に、16 の表情を並べた画像(4x4)を貼る
//   npm run decal-face                                        既存の動物の頭に合う face_decal_01
//   npm run decal-face -- <頭.glb> <出力.glb> [表情の画像.png] [板の一辺 m = 0.46] [目の高さからの上下 m = 0] [鼻より下の縦の倍率 = 1] [口を下げる長さ m = 0] [口の横の倍率 = 1]    ほかの頭に合わせて作る
import { Document, NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS, EXTTextureWebP } from '@gltf-transform/extensions';
import { meshopt, prune } from '@gltf-transform/functions';
import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer';
import { statSync } from 'node:fs';
import sharp from 'sharp';
import * as THREE from 'three';
import { faceSheet } from './face-sheet.mjs';

const [head = 'registry/parts/head_cat_01.hi.glb', out = 'registry/parts/face_decal_01.glb', image, side = '0.46', shift = '0', squash = '1', drop = '0', wide = '1'] = process.argv.slice(2);
const HALF = +side / 2, OFFSET = 0.008, N = 40;

await MeshoptEncoder.ready;
await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });

// 頭の面。鼻(mat_fixed)は板の外に出すので、除く
const root = (await io.read(head)).getRoot();
const surface = new THREE.Group(), flat = new THREE.Group(); // flat は、口の段差を平らにした面
for (const node of root.listNodes()) {
  for (const prim of node.getMesh()?.listPrimitives() ?? []) {
    if (!['mat_skin', 'mat_primary'].includes(prim.getMaterial()?.getName())) continue;
    const position = prim.getAttribute('POSITION');
    const points = Array.from({ length: position.getCount() }, (_, i) => position.getElement(i, [])).flat();
    const add = (group, list) => {
      const geometry = new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(list, 3));
      geometry.setIndex([...prim.getIndices().getArray()]);
      geometry.applyMatrix4(new THREE.Matrix4().fromArray(node.getWorldMatrix()));
      group.add(new THREE.Mesh(geometry, new THREE.MeshBasicMaterial({ side: THREE.DoubleSide })));
    };
    add(surface, points);
    const move = prim.listTargets()[0]?.getAttribute('POSITION');
    if (move) add(flat, points.map((v, i) => v + move.getElement((i / 3) | 0, [])[i % 3]));
  }
}
const eyes = root.listNodes().find((n) => n.getName() === 'socket_face_eyes');
if (!eyes) throw new Error('頭に socket_face_eyes がない');
const middle = eyes.getWorldTranslation()[1] + +shift;

// 正面から光線を当てて、表面の位置を格子で取る
const ray = new THREE.Raycaster();
const hits = [], flats = [];
const NOSE = 0.55; // マスの上から、鼻の下の端まで。ここから下だけを縮める
const down = (v) => (v <= NOSE ? v : NOSE + (v - NOSE) * +squash + +drop / (2 * HALF));
for (let j = 0; j <= N; j++) for (let i = 0; i <= N; i++) {
  ray.set(new THREE.Vector3((-HALF + (2 * HALF * i) / N) * (j / N > NOSE ? +wide : 1), middle + HALF - 2 * HALF * down(j / N), 2), new THREE.Vector3(0, 0, -1));
  hits.push(ray.intersectObject(surface)[0]?.point);
  if (flat.children.length) flats.push(ray.intersectObject(flat)[0]?.point);
}
const used = new Map(), positions = [], moved = [], uvs = [], index = [];
const vertex = (k) => {
  if (!used.has(k)) {
    used.set(k, positions.length / 3);
    positions.push(...hits[k].toArray());
    moved.push(...(flats[k] ?? hits[k]).toArray());
    // 最初のマス(idle)だけを指す。表情は、画像をずらして切り替える
    uvs.push((k % (N + 1)) / N / 4, Math.floor(k / (N + 1)) / N / 4);
  }
  return used.get(k);
};
for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
  const a = j * (N + 1) + i, b = a + 1, c = a + N + 1, d = c + 1;
  if ([a, b, c, d].every((k) => hits[k])) index.push(...[a, c, b, b, c, d].map(vertex));
}
const lift = (list) => {
  const plate = new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(list, 3));
  plate.setIndex(index);
  plate.computeVertexNormals();
  const normals = plate.attributes.normal.array;
  return { normals, lifted: Float32Array.from(list, (v, i) => v + normals[i] * OFFSET) };
};
const { normals, lifted } = lift(positions);

const sheet = sharp(image ?? Buffer.from(faceSheet()));
const { width, height } = await sheet.metadata();
if (width !== height || ![1024, 2048].includes(width)) throw new Error(`表情の画像は 1024x1024 か 2048x2048 にする: ${width}x${height}`);

const doc = new Document();
const buffer = doc.createBuffer();
const accessor = (type, array) => doc.createAccessor().setType(type).setArray(array).setBuffer(buffer);
doc.createExtension(EXTTextureWebP).setRequired(true);
const texture = doc.createTexture('face_sheet').setMimeType('image/webp').setImage(await sheet.webp({ quality: 90, alphaQuality: 100 }).toBuffer());
const material = doc.createMaterial('mat_face_decal').setMetallicFactor(0).setRoughnessFactor(0.6).setAlphaMode('BLEND').setBaseColorTexture(texture);
const prim = doc.createPrimitive().setMaterial(material)
  .setIndices(accessor('SCALAR', new Uint16Array(index)))
  .setAttribute('POSITION', accessor('VEC3', lifted))
  .setAttribute('NORMAL', accessor('VEC3', new Float32Array(normals)))
  .setAttribute('TEXCOORD_0', accessor('VEC2', new Float32Array(uvs)));
const mesh = doc.createMesh('decal_face').addPrimitive(prim);
if (flats.length) { // 頭と同じ変形を持たせ、いつも面に沿わせる
  const to = lift(moved);
  prim.addTarget(doc.createPrimitiveTarget('mouth_flat')
    .setAttribute('POSITION', accessor('VEC3', to.lifted.map((v, i) => v - lifted[i])))
    .setAttribute('NORMAL', accessor('VEC3', Float32Array.from(to.normals, (v, i) => v - normals[i]))));
  mesh.setWeights([0]).setExtras({ targetNames: ['mouth_flat'] });
}
doc.createScene().addChild(doc.createNode('decal_face').setMesh(mesh));
await doc.transform(prune(), meshopt({ encoder: MeshoptEncoder }));
await io.write(out, doc);
console.log(out, statSync(out).size, 'bytes', index.length / 3, '枚');
```

### 圧縮し、動きを移す

`scripts/cyber-pack.mjs`

```js
// Blender が書き出した Cyberkemono の試作を圧縮し、体に既存の素体の動きを移す
//   node scripts/cyber-pack.mjs <GLB のフォルダー> <出力先>
// 出力先には、試作の画面が読む models.json(ネコと全部品を文字にしたもの)と head_<動物>.json(ほかの動物の頭とプリント。選んだときに読む)も置く。
// 顔のプリント face_print_*_01.glb は、先に出力先へ作っておく
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS, EXTTextureWebP } from '@gltf-transform/extensions';
import { meshopt, prune, weld } from '@gltf-transform/functions';
import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer';
import { mkdirSync, readdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import sharp from 'sharp';
import * as THREE from 'three';
import { DOTS } from '../demo/cyber/visor-faces.js';

const [from, to] = process.argv.slice(2);
await MeshoptEncoder.ready;
await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });
mkdirSync(to, { recursive: true });
// 目を動かせない環境でも笑った目が見えるように、静止画を 1 枚入れておく。1200 px = 1 m
const dots = [];
DOTS.happy.forEach((pair, j) => pair.forEach((row, side) => [...row].forEach((c, i) => {
  const x = ((side ? 14.5 : -14.5) + i - 5) * 0.014, y = (4 - j) * 0.014;
  if (c === '#') dots.push(`<circle cx="${(x + 0.46) * 1200}" cy="${(0.35 - (y + 1.207 - 1.0325)) * 1200}" r="7.4"/>`);
})));
const eyes = await sharp(Buffer.from(`<svg xmlns="http://www.w3.org/2000/svg" width="1104" height="420"><rect width="1104" height="420"/><g fill="#38c6d8">${dots.join('')}</g></svg>`)).webp({ quality: 88 }).toBuffer();
const models = {}, heads = {};
/** ネコ以外の頭とプリントは、動物ごとの入れ物に分ける */
const headOf = (file) => {
  const animal = file.match(/^(?:head_cyber|face_print)_(.+)_01\.glb$/)?.[1];
  return animal && animal !== 'cat' ? (heads[animal] ??= {}) : models;
};

/** 体のいちばん低い点が床より下に出るコマで、出た分だけ腰を上げる。動きの元の体とは、体型が違うため */
function ground(root) {
  const nodes = root.listNodes(), parts = nodes.filter((n) => n.getMesh() && n.getSkin()).map((n) => {
    const skin = n.getSkin(), inverse = skin.getInverseBindMatrices(), points = [];
    for (const p of n.getMesh().listPrimitives()) {
      const [at, joint, weight] = ['POSITION', 'JOINTS_0', 'WEIGHTS_0'].map((name) => p.getAttribute(name));
      for (let i = 0; i < at.getCount(); i++) points.push([new THREE.Vector3(...at.getElement(i, [])), joint.getElement(i, []), weight.getElement(i, [])]);
    }
    return { points, joints: skin.listJoints().map((node, i) => [node, new THREE.Matrix4().fromArray(inverse.getElement(i, []))]) };
  });
  const floats = (a) => Array.from({ length: a.getCount() }, (_, i) => a.getElement(i, [])).flat(); // 整数で圧縮された値を、小数に戻す
  const p = new THREE.Vector3(), sum = new THREE.Vector3();
  for (const clip of root.listAnimations()) {
    const tracks = clip.listChannels().map((c) => {
      const s = c.getSampler(), path = c.getTargetPath(), Track = path === 'rotation' ? THREE.QuaternionKeyframeTrack : THREE.VectorKeyframeTrack;
      return { node: c.getTargetNode(), path, output: s.getOutput(), times: floats(s.getInput()), read: new Track('x', floats(s.getInput()), floats(s.getOutput())).createInterpolant() };
    });
    const hips = tracks.find((t) => t.node.getName() === 'hips' && t.path === 'translation');
    if (!hips) throw new Error(`${clip.getName()} に、腰の移動がない`);
    let most = 0;
    hips.times.forEach((time, k) => {
      const pose = new Map(nodes.map((n) => [n, { translation: n.getTranslation(), rotation: n.getRotation(), scale: n.getScale() }]));
      for (const t of tracks) pose.get(t.node)[t.path] = [...t.read.evaluate(time)];
      const made = new Map(), world = (n) => {
        if (made.has(n)) return made.get(n);
        const { translation, rotation, scale } = pose.get(n), m = new THREE.Matrix4().compose(new THREE.Vector3(...translation), new THREE.Quaternion(...rotation), new THREE.Vector3(...scale));
        if (n.getParentNode()) m.premultiply(world(n.getParentNode()));
        made.set(n, m);
        return m;
      };
      let low = 0;
      for (const { points, joints } of parts) {
        const bones = joints.map(([node, inverse]) => new THREE.Matrix4().multiplyMatrices(world(node), inverse));
        for (const [at, joint, weight] of points) {
          sum.set(0, 0, 0);
          for (let i = 0; i < 4; i++) if (weight[i]) sum.addScaledVector(p.copy(at).applyMatrix4(bones[joint[i]]), weight[i]);
          low = Math.min(low, sum.y);
        }
      }
      const at = hips.output.getElement(k, []);
      hips.output.setElement(k, [at[0], at[1] - low, at[2]]);
      most = Math.max(most, -low);
    });
    if (most > 0.001) console.log(`  ${clip.getName()}: 腰を最大 ${(most * 1000).toFixed(0)} mm 上げた`);
  }
}
const motion = (await io.read('registry/bodies/pal_03.glb')).getRoot();

for (const file of readdirSync(from).filter((f) => f.endsWith('.glb'))) {
  const doc = await io.read(`${from}/${file}`);
  const root = doc.getRoot();
  if (file.startsWith('body_')) {
    const buffer = root.listBuffers()[0];
    const nodes = new Map(root.listNodes().map((n) => [n.getName(), n]));
    const copy = (a) => doc.createAccessor().setType(a.getType()).setArray(a.getArray().slice()).setNormalized(a.getNormalized()).setBuffer(buffer);
    for (const clip of motion.listAnimations()) {
      const made = doc.createAnimation(clip.getName());
      for (const c of clip.listChannels()) {
        const target = nodes.get(c.getTargetNode().getName());
        if (!target) throw new Error(`骨がない: ${c.getTargetNode().getName()}`);
        const s = c.getSampler();
        const sampler = doc.createAnimationSampler().setInput(copy(s.getInput())).setOutput(copy(s.getOutput())).setInterpolation(s.getInterpolation());
        made.addSampler(sampler).addChannel(doc.createAnimationChannel().setTargetNode(target).setTargetPath(c.getTargetPath()).setSampler(sampler));
      }
    }
    ground(root);
  }
  for (const m of root.listMaterials()) if (m.getName() === 'mat_visor_screen') {
    m.setEmissiveTexture(doc.createTexture('visor_eyes').setImage(eyes).setMimeType('image/webp')).setEmissiveFactor([1, 1, 1]);
    doc.createExtension(EXTTextureWebP).setRequired(true);
  }
  await doc.transform(weld(), prune({ keepLeaves: true, keepExtras: true }), meshopt({ encoder: MeshoptEncoder }));
  await io.write(`${to}/${file}`, doc);
  headOf(file)[file.slice(0, -4)] = readFileSync(`${to}/${file}`).toString('base64');
  const prims = root.listMeshes().flatMap((m) => m.listPrimitives());
  const tris = prims.reduce((n, p) => n + p.getIndices().getCount() / 3, 0);
  console.log(file.padEnd(28), String(tris).padStart(6), '三角形', String(Math.round(statSync(`${to}/${file}`).size / 1024)).padStart(4), 'KB', prims.length, '材質');
}
for (const file of readdirSync(to).filter((f) => /^face_print_.*\.glb$/.test(f))) {
  if (file.includes('_cat_')) models[file.slice(0, -4)] = readFileSync(`${to}/${file}`).toString('base64');
  else { // 絵はネコと同じなので、画面へ送る分からは外す
    const doc = await io.read(`${to}/${file}`);
    doc.getRoot().listTextures().forEach((t) => t.dispose());
    await doc.transform(prune({ keepAttributes: true, keepExtras: true }));
    headOf(file)[file.slice(0, -4)] = Buffer.from(await io.writeBinary(doc)).toString('base64');
  }
}
for (const [animal, parts] of Object.entries(heads)) writeFileSync(`${to}/head_${animal}.json`, JSON.stringify(parts, null, 1));
writeFileSync(`${to}/models.json`, JSON.stringify(models, null, 1));
```
