// Cyberkemono の GLB が、共通の規格(docs/cyberkemono/rig_manifest.json)を守っているかを調べる
//   npm run cyber:check                    demo/public/drafts/cyber/ の全部
//   npm run cyber:check -- <フォルダー>
//   npm run cyber:check -- --spec-approved  規格の変更を、運営者が承認したあとに使う
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { MeshoptDecoder } from 'meshoptimizer';
import { execFileSync, spawnSync } from 'node:child_process';
import { readdirSync, readFileSync, statSync } from 'node:fs';
import { BONES, HEAD_LIMIT_CYBER, MAX_PART_BYTES } from './rig.mjs';

const SPEC = 'docs/cyberkemono/rig_manifest.json';
/** 基準になるファイル。変えると、検査に通る条件そのものが変わる */
const GUARDED = [SPEC, 'docs/cyberkemono/SPEC.md', 'docs/rig.md', 'scripts/rig.mjs', 'scripts/validate.mjs', 'scripts/cyber-check.mjs'];
/** 規格と今の形が食い違っていて、どちらに合わせるかが決まっていないもの。値は、これ以上広げない上限 */
const KNOWN = { baseTris: 29_602, missingClips: ['wave'] };

const args = process.argv.slice(2), dir = args.find((a) => !a.startsWith('--')) ?? 'demo/public/drafts/cyber';
const spec = JSON.parse(readFileSync(SPEC, 'utf8')), gate = spec.qaGates;
const errors = [], open = [];
const need = (ok, message) => ok || errors.push(message);
await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder });

// 規格の変更は、main と比べて見つける(新しく足したファイルは除く)。規格とモデルを一緒に変えても、ここで分かる
const git = (...list) => execFileSync('git', list, { encoding: 'utf8' }).trim();
let changed = [];
try {
  const base = git('merge-base', 'HEAD', 'origin/main');
  changed = git('diff', '--name-only', '--diff-filter=MD', base, '--', ...GUARDED).split('\n').filter(Boolean);
} catch {
  errors.push('origin/main と比べられない。規格が変わっていないことを確かめられない');
}
if (changed.length && !args.includes('--spec-approved')) errors.push(`共通の規格か検査が変わっている。運営者の承認が要る: ${changed.join('、')}`);

// 同じ値を 2 か所に持つので、そろっていることを確かめる
need(spec.bones.length === BONES.length && BONES.every(([name, parent]) => spec.bones.some((b) => b.name === name && b.parent === parent)), 'rig.mjs と rig_manifest.json の骨が違う');
const size = gate.headMaxSizeMeters;
need(size.width === HEAD_LIMIT_CYBER.width && size.height === HEAD_LIMIT_CYBER.height && size.depth === HEAD_LIMIT_CYBER.depth && size.belowOrigin === HEAD_LIMIT_CYBER.below && gate.headMaxBytes === MAX_PART_BYTES, 'rig.mjs と rig_manifest.json の頭の上限が違う');

const files = readdirSync(dir).filter((f) => f.endsWith('.glb'));
const heads = files.filter((f) => f.startsWith('head_cyber_')), bodies = files.filter((f) => f.startsWith('body_cyber_'));
need(heads.length && bodies.length, `${dir} に、頭か体がない`);
for (const [list, flag] of [[heads, []], [bodies, ['--body']]]) {
  if (!list.length) continue;
  const r = spawnSync('node', ['scripts/validate.mjs', ...flag, ...list.map((f) => `${dir}/${f}`)], { encoding: 'utf8' });
  need(r.status === 0, `validate.mjs が不合格\n${r.stdout}${r.stderr}`);
}

const near = (a, b) => a.every((v, i) => Math.abs(v - b[i]) < 1e-3);
const tris = {};
console.log('ファイル                      三角形    バイト');
for (const file of files) {
  const root = (await io.read(`${dir}/${file}`)).getRoot(), bytes = statSync(`${dir}/${file}`).size;
  const at = (name) => root.listNodes().find((n) => n.getName() === name)?.getWorldTranslation();
  tris[file] = root.listMeshes().flatMap((m) => m.listPrimitives()).reduce((n, p) => n + p.getIndices().getCount() / 3, 0);
  console.log(file.padEnd(26), String(tris[file]).padStart(9), String(bytes).padStart(9));
  if (bodies.includes(file)) {
    need(bytes <= gate.bodyMaxBytes, `${file}: 容量が上限 ${gate.bodyMaxBytes} を超えた`);
    for (const { name, position } of [...spec.bones, ...spec.sockets.filter((s) => spec.modularSlots.body.sockets.includes(s.name))]) {
      const p = at(name);
      need(p && near(p, position), `${file}: ${name} の位置が規格と違う(規格 ${position}、今 ${p?.map((v) => +v.toFixed(4)) ?? 'なし'})`);
    }
    const clips = root.listAnimations().map((a) => a.getName()), none = spec.animations.filter((c) => !clips.includes(c));
    need(none.every((c) => KNOWN.missingClips.includes(c)), `${file}: 動きがない: ${none}`);
    if (none.length) open.push(`規格にある動き ${none} が、体にない`);
  } else if (heads.includes(file)) {
    for (const name of spec.modularSlots.head.sockets) need(at(name), `${file}: ${name} がない`);
    need(near(at('socket_face') ?? [1, 1, 1], [0, 0, 0]), `${file}: socket_face が首の付け根にない`);
  } else if (!file.startsWith('face_')) {
    need(tris[file] <= gate.accessoryMaxTris, `${file}: 三角形が上限 ${gate.accessoryMaxTris} を超えた`);
    need(bytes <= gate.accessoryMaxBytes, `${file}: 容量が上限 ${gate.accessoryMaxBytes} を超えた`);
  }
}
const base = Math.max(...bodies.map((f) => tris[f])) + Math.max(...heads.map((f) => tris[f])), most = gate.baseMeshTrisRange[1];
need(base <= KNOWN.baseTris, `体と頭の三角形の合計 ${base} が、${KNOWN.baseTris} を超えた`);
if (base > most) open.push(`体と頭の三角形の合計 ${base} が、規格の上限 ${most} を超えている`);

for (const line of open) console.log(`未決 ${line}`);
console.log(errors.length ? `NG\n  ${errors.join('\n  ')}` : 'OK 規格の検査');
process.exit(errors.length ? 1 : 0);
