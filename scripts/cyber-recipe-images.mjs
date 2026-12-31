// 資料に載せる 4 体の画像を、npm run cyber が撮った画像から作る
//   node scripts/cyber-recipe-images.mjs
import sharp from 'sharp';

const REPORT = 'build/cyber/report', OUT = 'docs/cyberkemono/recipe', KINDS = ['cat', 'fox', 'dog', 'rabbit'], BACK = '#dcdddd';
const cut = (file, left, top, width, height) => sharp(file).extract({ left, top, width, height }).flatten({ background: BACK }).toBuffer();
async function save(name, parts, width, height, size, background = BACK) {
  const whole = await sharp({ create: { width, height, channels: 3, background } }).composite(parts).png().toBuffer();
  const { width: w, height: h } = await sharp(whole).resize(size).webp({ quality: 84 }).toFile(`${OUT}/${name}.webp`);
  console.log(name, w, h);
}

{ // 上が見本、下が 3D。正面と横の頭だけ
  const parts = [];
  let left = 0;
  for (const kind of KINDS.slice(1)) for (const [x, wide] of [[125, 560], [815, 380]]) {
    for (const [i, file] of [`assets/source/${kind}/turnaround.webp`, `${REPORT}/${kind}_bare.png`].entries()) parts.push({ input: await cut(file, x, 0, wide, 540), left, top: i * 546 });
    left += wide + 6;
  }
  await save('animals-compare', parts, left - 6, 1086, 1800, '#4c5058');
}
{ // 全部の装備を付けた正面
  const parts = await Promise.all(KINDS.map(async (kind, i) => ({ input: await cut(`${REPORT}/${kind}_gear.png`, 60, 0, 690, 1030), left: i * 690, top: 0 })));
  await save('animals-gear', parts, 2760, 1030, 1600);
}
{ // 配色 4 つ。全装備と素体
  const S = 420, parts = [];
  for (const [n, kind] of KINDS.entries()) for (const [i, column] of [0, 2].entries()) parts.push({ input: await cut(`${REPORT}/${kind}_palettes.png`, column * S, 0, S, S * 4), left: (n * 2 + i) * S, top: 0 });
  await save('animals-palettes', parts, S * 8, S * 4, 1800);
}
{ // 表情 5 種、ヘッドセットだけ、走る姿
  const { TRAITS } = await import('../demo/cyber/visor-faces.js'), names = Object.keys(TRAITS), S = 300, parts = [];
  for (const [r, kind] of KINDS.entries()) {
    const shots = [['idle', 1], ['angry', 0], ['surprised', 1], ['love', 1], ['sad', 0]].map(([name, turned]) => {
      const i = names.indexOf(name);
      if (i < 0) throw new Error(`表情がない: ${name}`);
      return cut(`${REPORT}/${kind}_faces.png`, (i % 8) * S, (turned * 2 + (i >> 3)) * S, S, S);
    });
    shots.push(sharp(await cut(`${REPORT}/${kind}_around.png`, 500, 500, 500, 500)).resize(S).toBuffer(), cut(`${REPORT}/${kind}_motion.png`, 3 * S, 2 * S, S, S));
    for (const [i, input] of (await Promise.all(shots)).entries()) parts.push({ input, left: i * S, top: r * S });
  }
  await save('animals-faces', parts, S * 7, S * 4, 1800);
}
