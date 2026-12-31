// 配色(demo/cyber/palette.js)が、決まりを守っているかを調べる。決まりは docs/cyberkemono/PALETTE.md
//   npm run cyber:palette [-- <フォルダー>]
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { MeshoptDecoder } from 'meshoptimizer';
import { readdirSync } from 'node:fs';
import * as THREE from 'three';
import { GEAR_SETS, setOf } from '../demo/cyber/gear-sets.js';
import { ANIMALS, contrast, FIXED, MATERIALS, paletteOf, resolve, SLOTS, TOKENS, VARIANTS } from '../demo/cyber/palette.js';

const LINE = 3; // 線と光の、下地との明るさの比。WCAG 2.2 の 1.4.11(文字でない物)と同じ
const dir = process.argv[2] ?? 'demo/public/drafts/cyber', errors = [], need = (ok, message) => ok || errors.push(message);

// GLB の材質が、すべて配色の表にあり、色も同じか。新しい部品が、色の替わらない材質を持ち込むのを防ぐ
await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder });
const files = readdirSync(dir).filter((f) => f.endsWith('.glb'));
need(files.length, `${dir} に GLB がない`);
for (const file of files) for (const m of (await io.read(`${dir}/${file}`)).getRoot().listMaterials()) {
  const name = m.getName(), rule = MATERIALS[name];
  if (FIXED.includes(name)) continue;
  if (!rule) { errors.push(`${file}: 配色の表に無い材質 ${name}`); continue; }
  const want = Array.isArray(rule) ? rule[1] : rule, now = `#${new THREE.Color(...m.getBaseColorFactor().slice(0, 3)).getHexString()}`;
  need(now === want, `${file}: ${name} の色 ${now} が、配色の表の ${want} と違う`);
}
// 頭と配色が、組でそろっているか
const heads = files.map((f) => f.match(/^head_cyber_(.+)_01\.glb$/)?.[1]).filter(Boolean);
for (const a of heads) need(ANIMALS.includes(a), `${a} の配色がない`);

const seen = new Map();
let worst = [99, ''];
for (const animal of ANIMALS) for (const [variant] of VARIANTS) {
  const at = `${animal} ${variant}`;
  let palette;
  try { palette = paletteOf(animal, variant); } catch (e) { errors.push(e.message); continue; }
  const extra = Object.keys(palette).filter((k) => !TOKENS[k]), bad = Object.entries(palette).filter(([, c]) => !/^#[0-9a-f]{6}$/.test(c));
  need(!extra.length, `${at}: 知らない名前 ${extra}`);
  need(!bad.length, `${at}: 色は #rrggbb の小文字で書く: ${bad}`);
  if (extra.length || bad.length) continue;
  const { colors, ink, inkOnPrimary } = resolve(palette);
  need(SLOTS.every((s) => colors[s]), `${at}: 色の決まらない材質がある`);
  for (const [what, ratio] of [['顔の線と体', contrast(ink, palette.skin)], ['顔の線と、腹と同じ色の面', contrast(inkOnPrimary, palette.primary)], ['目の光と画面', contrast(palette.glow, '#0b1220')], ['差し色の光と画面', contrast(palette.signal, '#0b1220')]]) {
    need(ratio >= LINE, `${at}: ${what}の明るさの比 ${ratio.toFixed(2)} が ${LINE} に足りない`);
    if (ratio < worst[0]) worst = [ratio, `${at} の${what}`];
  }
  const same = JSON.stringify([animal, palette]);
  need(!seen.has(same), `${at}: ${seen.get(same)} と同じ`);
  seen.set(same, variant);
}
// 組が持つ色と、組の名前の付いた部品
for (const [id, { colors, eyes = [] }] of Object.entries(GEAR_SETS)) {
  const palette = { ...paletteOf('cat', 'vinyl'), ...colors }, bad = Object.entries(colors).filter(([k, c]) => !['outfit', 'trim', 'glow', 'signal'].includes(k) || !/^#[0-9a-f]{6}$/.test(c));
  need(!bad.length, `装備の組 ${id}: 使えない名前か、書き方の違う色 ${bad}`);
  for (const name of new Set(eyes.filter(Boolean))) {
    const ratio = contrast(palette[name], '#0b1220');
    need(ratio >= LINE, `装備の組 ${id}: 目の光と画面の明るさの比 ${ratio.toFixed(2)} が ${LINE} に足りない`);
  }
}
for (const file of files) need(/^(body|head|face_print)_/.test(file) || setOf(file.slice(0, -4)), `${file}: gear-sets.js に無い装備`);
console.log(`配色 ${ANIMALS.length} 体 x ${VARIANTS.length}、材質 ${SLOTS.length} 種。明るさの比の最小 ${worst[0].toFixed(2)}(${worst[1]})`);
console.log(errors.length ? `NG\n  ${errors.join('\n  ')}` : 'OK 配色の検査');
process.exit(errors.length ? 1 : 0);
