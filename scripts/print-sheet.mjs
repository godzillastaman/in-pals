// 顔のプリントのシート(灰色の地、4x4)から地を抜き、板の顔に貼る透明の画像を作る
//   node scripts/print-sheet.mjs assets/source/faces/print.jpg <出力.png> [1 辺の px = 2048]
// マスは鼻の位置でそろえる。切り替えても鼻が動かない
// 鼻と口は 1.15 倍、目は 19 px 上へ。頭の鼻、口の段差、目のくぼみに重ねるための値(1 マス 512 px のとき)
import sharp from 'sharp';

const [from, to, size = '2048'] = process.argv.slice(2);
const OUT = +size / 4;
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
  return sharp(upper).composite([{ input: lower }]).png().toBuffer();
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
