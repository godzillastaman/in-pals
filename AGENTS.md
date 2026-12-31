# エージェントの作業の決まり

in-pals で作業する AI エージェントは、この決まりに従います。人が作業するときも、検査と証拠の決まりは同じです。

## 始める前

- issue か指示から、目的、制約、受入基準、成果物を書き出す。足りないものは、始める前に聞く
- 要件(変えてはいけないこと)と、仮説(今試している解き方)を分ける。要件を変える必要が出たら、止まって報告する
- [docs/cyberkemono/rejected.md](docs/cyberkemono/rejected.md) を読む。一度捨てた方法は、条件が変わったときだけ試し、変わった点を書く
- Cyberkemono の作業では、[SPEC.md](docs/cyberkemono/SPEC.md) と [rig.md](docs/rig.md) も読む

## 変えてはいけないこと

- 共通の規格: `docs/cyberkemono/rig_manifest.json`、`docs/cyberkemono/SPEC.md`、`docs/rig.md`
- 検査の基準: `scripts/rig.mjs`、`scripts/validate.mjs`、`scripts/cyber-check.mjs`。通らないときは、形を直す。基準を緩めたり、検査を消したりしない
- `registry/` の既存の部品
- GLB の手での編集。形、重み、ソケットは、必ずスクリプトで変える。`scripts/` から作り直せない GLB は、成果物にしない
- 作業に関係のない部品とコード。整理や書式の変更を混ぜない

規格か基準が間違っていると判断したら、理由を書いて、承認を求めます。

## 直し方

1. 直す前に、`npm run cyber -- --look <名前>` で今の状態を記録し、問題を画像か数値で確かめる
2. 直す
3. `npm run cyber -- <名前>` で作り直し、検査し、見本と比べる
4. 局所の修正が終わったら、`npm run cyber` で 12 体と、装備の 4 組の全部を確かめる

失敗したら、環境の問題(Blender の場所、ポート、権限、依存)か、形やコードの問題かを、先に分けます。

同じ方法で 2 回続けて進まないときは、止まります。進んだかどうかは、不合格の数、輪郭の差の平均、見本と並べた画像で判断します。止まったら、前提、仮説、環境のどれかを見直すか、人に聞きます。

## 証拠

「直した」「通った」には、実行したコマンド、終了コード、結果を添えます。

| 変えたもの | 要る証拠 |
| --- | --- |
| すべて | `npm run build` と `npm run validate` の終了コード |
| Cyberkemono の形、配置、材質 | `npm run cyber` の `report.txt`(三角形、容量、骨の位置、輪郭の差)と、下の 6 種類の画像を見た結果 |
| 動き | `npm run cyber` の床からの高さと、`_motion.png` を見た結果。再生して見たかどうかも書く |

画像は `build/cyber/report/` に出ます。検査に通っただけでは、終わりにしません。

- `<名前>_compare.jpg`: 三面図と同じ画角で、上が見本、下が今。輪郭を最も重く見る
- `<名前>_around.png`: 5 つの角度から、上が全装備、下がヘッドセットだけ。めり込みを見る
- `<名前>_faces.png`: 表情 16 種を、正面と斜めから。絵の切れと、鼻や口の段差とのずれを見る
- `<名前>_gear.png`: 三面図と同じ構図の、全装備。資料の画像に使う(`node scripts/cyber-recipe-images.mjs`)
- `<名前>_palettes.png`: 配色 4 つ。上から vinyl、natural、stealth、pastel。色の境目と、暗い体での顔の読みやすさを見る。決まりは [PALETTE.md](docs/cyberkemono/PALETTE.md)
- `<名前>_motion.png`: 動き 7 種を、0.5 秒ごとに 8 コマ。体と尻尾が床より 10 mm 以上、下へ出ると不合格になる

装備の組(`npm run cyber -- seraph` など)では、`_compare.jpg` の見本が `assets/source/gear/` の絵になり、`_faces.png` の代わりに `_animals.png` が出ます。12 体に付けた姿で、耳や角とのめり込みを見ます。

輪郭の差は、前と後を比べるための数値です。合格の線は決めていません。小さくなっても、画像で悪くなっていれば採りません。

## 記録

作業の間は、次の 5 つを `build/state-<issue番号>.md` に書き、会話が切れても続けられるようにします。このファイルは Git に入れません。

- `phase`: Investigate、Reproduce、Implement、Verify、Delivery のどれか
- `confirmed`: 証拠で確かめた事実
- `rejected`: 捨てた仮説と、その根拠
- `next`: 次にすること
- `unverified`: 確かめていないことと、リスク

ほかの作業でも役に立つ `rejected` は、同じ PR で [rejected.md](docs/cyberkemono/rejected.md) に移します。

## 承認が要るとき

次のときだけ、止まって承認を求めます。

- 共通の規格か、検査の基準を変える
- 合格している部品を、作業の範囲を超えて変える、または消す
- 見本の画像などを、外部の生成サービスへ送る
- `main` へのマージ、モデルやパッケージの公開

部品の中の試行錯誤、コミット、PR の作成は、承認を待たずに進めます。PR の本文が、マージの承認の依頼になります。ほかの承認も、[PR のひな形](.github/pull_request_template.md)と同じ 5 項目で求めます。

承認を得て規格を変えたときは、`npm run cyber` と `npm run cyber:check` に `-- --spec-approved` を付け、承認の場所を PR に書きます。承認の前に、このオプションを使いません。

## 外部への操作

- `main` へ直接 push しない。1 つの issue に 1 つのブランチと 1 つの PR。ブランチ名は `<種類>/<issue番号>-<名前>`
- PR の作成や push が失敗したか、時間切れになったら、やり直す前に、GitHub の今の状態を確かめる

## 終わりの報告

次のどれかを、はっきり書きます。

- `Success`: 受入基準を、証拠つきですべて満たした
- `Blocked`: 権限や情報が足りない、または仕様が矛盾していて進めない
- `Stall`: 進まないので止めた
