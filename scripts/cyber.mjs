// Cyberkemono を作り、検査し、撮影し、見本と並べる。結果は build/cyber/report/ に置く
//   npm run cyber                 12 体と装備の全部
//   npm run cyber -- dog fox      選んだ頭だけ。cat を選ぶと、体と装備も作り直す
//   npm run cyber -- seraph       装備の組 1 つ。ネコに付けて見本と比べ、12 体にも付けて見る
//   npm run cyber -- --look dog   作り直さず、今ある GLB を検査して撮影する
// Blender と Edge の場所は、環境変数 BLENDER と BROWSER で替えられる
import { spawn } from 'node:child_process';
import { mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';
import sharp from 'sharp';
import { createServer } from 'vite';
import { GEAR_SETS } from '../demo/cyber/gear-sets.js';
import { ANIMALS } from '../demo/cyber/palette.js';

const BLENDER = process.env.BLENDER ?? 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe';
const BROWSER = process.env.BROWSER ?? 'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe';
const AT_ONCE = 3; // Blender を同時に動かす数。1 本で約 1 GB を使う
const GLB = 'build/cyber/glb', OUT = 'demo/public/drafts/cyber', REPORT = 'build/cyber/report';
const args = process.argv.slice(2), look = args.includes('--look'), approved = args.filter((a) => a === '--spec-approved');
const given = args.filter((a) => a !== '--look' && a !== '--spec-approved');
const SETS = Object.keys(GEAR_SETS).filter((s) => s !== 'neo'), ALL = [...ANIMALS, ...SETS];
const wrong = given.filter((a) => !ALL.includes(a));
if (wrong.length) throw new Error(`知らない名前: ${wrong.join()}。使えるのは ${ALL.join('、')}`);
const jobs = given.length ? given : ALL, kinds = jobs.filter((a) => ANIMALS.includes(a)), sets = jobs.filter((a) => SETS.includes(a));
for (const dir of [GLB, OUT, REPORT]) mkdirSync(dir, { recursive: true });

const log = [];
const say = (line) => { log.push(line); console.log(line); };
/** 動かして、終了コードと出力を返す。must なら、失敗したところで止める */
const run = (command, list, { must = true, timeout = 300_000 } = {}) => new Promise((done, fail) => {
  const p = spawn(command, list, { timeout }), out = [];
  p.stdout.on('data', (d) => out.push(d));
  p.stderr.on('data', (d) => out.push(d));
  p.on('error', fail);
  p.on('close', (code) => {
    const text = Buffer.concat(out).toString();
    if (must && code !== 0) fail(new Error(`${command} ${list.join(' ')} が終了コード ${code} で止まった\n${text.slice(-3000)}`));
    else done({ code, text });
  });
});

// ---------- 作る ----------

if (!look) {
  const queue = [...jobs];
  await Promise.all(Array.from({ length: AT_ONCE }, async () => {
    for (let a; (a = queue.shift());) await run(BLENDER, ['-b', '--python-exit-code', '1', '-P', 'scripts/blender/cyber_cat.py', '--', GLB, ...(a === 'cat' ? [] : [sets.includes(a) ? `gear:${a}` : a])]);
  }));
  const sheet = 'build/cyber/print_sheet.png';
  await run('node', ['scripts/print-sheet.mjs', 'assets/source/faces/print.jpg', sheet]);
  // プリントの板の上下は、ネコの -0.0495 に、頭ごとのずれを足す
  await Promise.all(kinds.map((a) => {
    const own = a === 'cat' ? { shift: 0, squash: 1, drop: 0, wide: 1 } : JSON.parse(readFileSync(`${GLB}/head_cyber_${a}_01.json`, 'utf8'));
    return run('node', ['scripts/decal-face.mjs', `${GLB}/head_cyber_${a}_01.glb`, `${OUT}/face_print_${a}_01.glb`, sheet, '0.594', (-0.0495 + own.shift).toFixed(4), ...[own.squash, own.drop, own.wide].map(String)]);
  }));
  await run('node', ['scripts/cyber-pack.mjs', GLB, OUT]);
  say(`作成: ${jobs.join('、')}`);
}

// ---------- 検査 ----------

const [checked, tinted] = await Promise.all([run('node', ['scripts/cyber-check.mjs', ...approved], { must: false }), run('node', ['scripts/cyber-palette.mjs'], { must: false })]);
say(checked.text.trim());
say(`node ${['scripts/cyber-check.mjs', ...approved].join(' ')} の終了コード: ${checked.code}`);
say(tinted.text.trim());
say(`node scripts/cyber-palette.mjs の終了コード: ${tinted.code}`);

// ---------- 撮影 ----------

/** ページが描き終えた画像を受け取る。時間で待たないので、読み込みの途中は撮れない */
async function shoot() {
  let end;
  const ended = new Promise((done) => { end = done; });
  const receive = {
    name: 'report',
    configureServer(server) {
      server.middlewares.use('/report/', (request, response) => {
        const chunks = [], name = request.url.slice(1);
        request.on('data', (d) => chunks.push(d));
        request.on('end', () => {
          const body = Buffer.concat(chunks);
          if (name === 'end') end(body.toString());
          else if (/^[a-z]+_(bare|gear|around|faces|palettes|motion|animals)$/.test(name)) writeFileSync(`${REPORT}/${name}.png`, body);
          response.end();
        });
      });
    },
  };
  for (const a of jobs) for (const n of ['bare', 'gear', 'around', 'faces', 'palettes', 'motion', 'animals']) rmSync(`${REPORT}/${a}_${n}.png`, { force: true });
  const server = await createServer({ root: 'demo', configFile: 'demo/vite.config.ts', logLevel: 'error', plugins: [receive], server: { host: '127.0.0.1', port: 5198, strictPort: false, hmr: false } });
  await server.listen();
  const browser = spawn(BROWSER, ['--headless=new', '--disable-extensions', '--no-first-run', `--user-data-dir=${resolve('build/cyber/edge-report')}`, '--remote-debugging-port=0', `${server.resolvedUrls.local[0]}cyber.html#report?${jobs.join()}`], { stdio: 'ignore' });
  const failed = new Promise((_, fail) => {
    browser.on('error', fail);
    const limit = 60 + 30 * jobs.length;
    setTimeout(() => fail(new Error(`${limit} 秒たっても、撮影が終わらない`)), limit * 1000).unref();
  });
  try {
    const said = JSON.parse(await Promise.race([ended, failed]));
    if (said.error) throw new Error(`撮影できない: ${said.error}`);
    return said.low;
  } finally {
    browser.kill();
    await server.close();
  }
}

// ---------- 見本との比較 ----------

const VIEWS = [['正面', 405, 20, 740], ['横', 1005, 760, 1235], ['背中', 1595, 1260, 1980]];
/** 頭の高さの各行で、輪郭の左端と右端を測る */
async function outline(file, drawn) {
  const { data, info } = await (drawn ? sharp(file).extractChannel('alpha') : sharp(file).removeAlpha().greyscale().blur(1)).raw().toBuffer({ resolveWithObject: true });
  const at = (x, y) => data[(y * info.width + x) * info.channels], limit = drawn ? 127 : 3;
  const edge = (y, from, to) => {
    const d = Math.sign(to - from), bg = at(from, y);
    for (let x = from, n = 0; x !== to; x += d) {
      n = Math.abs(at(x, y) - bg) > limit ? n + 1 : 0;
      if (n === 3) return x - 2 * d;
    }
    return null;
  };
  return VIEWS.map(([, middle, x0, x1]) => {
    // 左右を中心で分ける。片方の耳だけが残る行で、反対の耳を拾わない
    const rows = Array.from({ length: 505 }, (_, i) => [edge(50 + i, x0, middle), edge(50 + i, x1, middle)]);
    if (drawn) return rows;
    // 見本は、白い面と背景の明るさが同じ所で読み違える。上下 6 行の中央値から 20 px 以上離れた値は使わない
    return rows.map((row, y) => row.map((x, side) => {
      const around = rows.slice(Math.max(0, y - 6), y + 7).map((r) => r[side]).filter((n) => n !== null).sort((p, q) => p - q);
      return x === null || Math.abs(x - around[around.length >> 1]) >= 20 ? null : x;
    }));
  });
}
async function compare(kind, bare) {
  const sample = `assets/source/${kind}/turnaround.webp`;
  const [a, b] = await Promise.all([outline(sample, false), outline(bare, true)]);
  VIEWS.forEach(([view, middle], i) => {
    const gaps = [];
    a[i].forEach((row, y) => row.forEach((x, side) => { if (x !== null && b[i][y][side] !== null) gaps.push([Math.abs(x - b[i][y][side]), y + 50, x - middle, b[i][y][side] - middle]); }));
    if (!gaps.length) throw new Error(`${kind} の${view}の輪郭を測れない`);
    const mean = gaps.reduce((n, g) => n + g[0], 0) / gaps.length, worst = gaps.reduce((m, g) => (g[0] > m[0] ? g : m));
    say(`  ${view}: 平均 ${mean.toFixed(1)} px、最大 ${worst[0]} px(y=${worst[1]}、見本 ${worst[2]}、今 ${worst[3]})、測れた端 ${gaps.length}`);
  });
  const parts = [];
  let left = 0;
  for (const [x, w] of [[0, 810], [770, 440], [1240, 710]]) {
    for (const [file, top] of [[sample, 0], [bare, 566]]) parts.push({ input: await sharp(file).flatten({ background: '#dcdddd' }).extract({ left: x, top: 50, width: w, height: 560 }).toBuffer(), left, top });
    left += w + 4;
  }
  await sharp({ create: { width: left, height: 1126, channels: 3, background: '#222' } }).composite(parts).jpeg({ quality: 90 }).toFile(`${REPORT}/${kind}_compare.jpg`);
}

/** 装備の組。見本の三面図の下に、ネコに付けた姿を同じ画角で並べる */
async function beside(set) {
  const parts = [];
  for (const [file, top] of [[`assets/source/gear/${set}.webp`, 0], [`${REPORT}/${set}_gear.png`, 966]]) parts.push({ input: await sharp(file).flatten({ background: '#dcdddd' }).extract({ left: 0, top: 60, width: 2000, height: 960 }).toBuffer(), left: 0, top });
  await sharp({ create: { width: 2000, height: 1926, channels: 3, background: '#222' } }).composite(parts).jpeg({ quality: 90 }).toFile(`${REPORT}/${set}_compare.jpg`);
}

const low = await shoot();
await Promise.all(sets.map(beside));
say('動きごとの、いちばん低い点(mm。0 が床)');
for (const [clip, parts] of Object.entries(low)) say(`  ${clip}: ${Object.entries(parts).map(([name, y]) => `${name} ${(y * 1000).toFixed(0)}`).join('、')}`);
const sunk = Object.entries(low).filter(([, parts]) => Object.values(parts).some((y) => y < -0.01)).map(([clip]) => clip);
if (sunk.length) say(`NG 床より 10 mm 以上、下へ出る動き: ${sunk.join('、')}`);
if (kinds.length) say('輪郭の差(頭。467 px = 1 m)');
for (const a of kinds) {
  say(a);
  await compare(a, `${REPORT}/${a}_bare.png`);
}
if (sets.length) say(`装備の画像: ${REPORT}/ の <組>_compare.jpg(上が見本、下が今)と <組>_around.png(5 つの角度)、<組>_animals.png(12 体)、<組>_palettes.png、<組>_motion.png`);
if (kinds.length) say(`画像: ${REPORT}/ の <名前>_compare.jpg(上が見本、下が今)と <名前>_around.png(上が全装備、下がヘッドセットだけ)、<名前>_faces.png(表情 16 種)、<名前>_palettes.png(配色 4 つ)、<名前>_motion.png(動き 7 種)`);
writeFileSync(`${REPORT}/report.txt`, `${log.join('\n')}\n`);
process.exit(checked.code || tinted.code || (sunk.length ? 1 : 0));
