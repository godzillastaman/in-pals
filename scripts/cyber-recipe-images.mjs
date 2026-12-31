// 資料に載せる動物の画像を、npm run cyber が撮った画像から作る
//   node scripts/cyber-recipe-images.mjs
import sharp from 'sharp';
import { GEAR_SETS } from '../demo/cyber/gear-sets.js';
import { ANIMALS as KINDS } from '../demo/cyber/palette.js';

const REPORT = 'build/cyber/report', OUT = 'docs/cyberkemono/recipe', BACK = '#dcdddd';
const cut = (file, left, top, width, height) => sharp(file).extract({ left, top, width, height }).flatten({ background: BACK }).toBuffer();
async function save(name, parts, width, height, size, background = BACK) {
  const whole = await sharp({ create: { width, height, channels: 3, background } }).composite(parts).png().toBuffer();
  const { width: w, height: h } = await sharp(whole).resize(size).webp({ quality: 84 }).toFile(`${OUT}/${name}.webp`);
  console.log(name, w, h);
}

{ // 上が見本、下が 3D。正面と横の頭だけ。横に 4 体ずつ
  const parts = [], W = 952, H = 1098;
  for (const [n, kind] of KINDS.entries()) for (const [x, wide, at] of [[125, 560, 0], [815, 380, 566]]) {
    for (const [i, file] of [`assets/source/${kind}/turnaround.webp`, `${REPORT}/${kind}_bare.png`].entries()) parts.push({ input: await cut(file, x, 50, wide, 540), left: (n % 4) * W + at, top: (n >> 2) * H + i * 546 });
  }
  await save('animals-compare', parts, W * 4 - 6, H * 3 - 12, 2000, '#4c5058');
}
{ // 全部の装備を付けた正面
  const parts = await Promise.all(KINDS.map(async (kind, i) => ({ input: await cut(`${REPORT}/${kind}_gear.png`, 60, 90, 690, 920), left: (i % 6) * 690, top: Math.floor(i / 6) * 920 })));
  await save('animals-gear', parts, 690 * 6, 920 * 2, 1800);
}
{ // 配色 4 つの素体。横に 6 体ずつ
  const S = 420, W = 330, parts = [];
  for (const [n, kind] of KINDS.entries()) parts.push({ input: await cut(`${REPORT}/${kind}_palettes.png`, 2 * S + (S - W) / 2, 0, W, S * 4), left: (n % 6) * W, top: Math.floor(n / 6) * S * 4 });
  await save('animals-palettes', parts, W * 6, S * 8, 1500);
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
  await save('animals-faces', parts, S * 7, S * KINDS.length, 1500);
}
{ // 装備の組。上が見本、下が今
  const sets = Object.keys(GEAR_SETS).filter((s) => s !== 'neo'), parts = [];
  for (const [i, set] of sets.entries()) parts.push({ input: `${REPORT}/${set}_compare.jpg`, left: (i % 2) * 2010, top: (i >> 1) * 1936 });
  await save('gear-sets', parts, 4010, 1936 * Math.ceil(sets.length / 2) - 10, 2000, '#4c5058');
}
