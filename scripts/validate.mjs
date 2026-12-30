// 体と頭の GLB が in-pals-rig-1 の決まりを守っているかを調べる
//   npm run validate                     registry の全部
//   npm run validate -- path/to/head.glb  作った頭を 1 つ
//   npm run validate -- --body path.glb   作った体を 1 つ
import { NodeIO, getBounds } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { MeshoptDecoder } from 'meshoptimizer';
import { readFileSync, statSync } from 'node:fs';
import { basename } from 'node:path';
import { BODY_SOCKETS, BONES, CLIPS, EXTRA_BONE, HEAD_LIMIT, HEAD_LIMIT_CYBER, HEAD_SOCKETS, MAX_PART_BYTES, RIG } from './rig.mjs';

await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder });
const near = (a, b) => a.every((v, i) => Math.abs(v - b[i]) < 1e-3);

async function check(file, kind) {
  const root = (await io.read(file)).getRoot();
  const nodes = root.listNodes();
  const find = (name) => nodes.filter((n) => n.getName() === name);
  const errors = [];
  const need = (ok, message) => ok || errors.push(message);

  for (const m of root.listMaterials()) need(m.getName().startsWith('mat_'), `材質の名前は mat_ で始める: ${m.getName()}`);
  // 基準になるノードには拡大を付けない(かぶる物の倍率を持つ socket_head_top は除く)
  for (const n of nodes) {
    if (!n.getMesh() && n.getName() !== 'socket_head_top') need(near(n.getScale(), [1, 1, 1]), `拡大の指定がある: ${n.getName()}`);
  }

  if (kind === 'body') {
    for (const [name, parent] of BONES) {
      const bone = find(name)[0];
      need(bone, `骨がない: ${name}`);
      if (!bone) continue;
      need(bone.getParentNode()?.getName() === (parent ?? 'rig'), `親の骨が違う: ${name}`);
      need(near(bone.getRotation(), [0, 0, 0, 1]), `基本の姿勢に回転がある: ${name}`);
    }
    for (const skin of root.listSkins()) {
      for (const j of skin.listJoints()) {
        const name = j.getName();
        if (BONES.some(([bone]) => bone === name)) continue;
        need(EXTRA_BONE.test(name), `決まりにない骨: ${name}`);
        need(near(j.getRotation(), [0, 0, 0, 1]), `基本の姿勢に回転がある: ${name}`);
        const parent = j.getParentNode()?.getName() ?? '';
        need(BONES.some(([bone]) => bone === parent) || EXTRA_BONE.test(parent), `追加の骨は、決まりの骨の下につなぐ: ${name}`);
      }
    }
    for (const [name, bone] of Object.entries(BODY_SOCKETS)) need(find(name)[0]?.getParentNode()?.getName() === bone, `${name} は ${bone} の下に置く`);
    const clips = root.listAnimations().map((a) => a.getName());
    for (const c of CLIPS) need(clips.includes(c), `動きがない: ${c}`);
    need(root.listMaterials().some((m) => m.getName() === 'mat_skin'), 'mat_skin がない');
    // 体の面(mat_skin)は閉じている(穴がない)。どの辺も、2 枚の面が使う
    const edges = new Map();
    for (const prim of root.listMeshes().flatMap((m) => m.listPrimitives()).filter((p) => p.getMaterial().getName() === 'mat_skin')) {
      const index = prim.getIndices(), position = prim.getAttribute('POSITION');
      const key = (i) => position.getElement(index.getScalar(i), []).map((v) => v.toFixed(4)).join();
      for (let i = 0; i < index.getCount(); i += 3) {
        for (let k = 0; k < 3; k++) {
          const edge = [key(i + k), key(i + ((k + 1) % 3))].sort().join('|');
          edges.set(edge, (edges.get(edge) ?? 0) + 1);
        }
      }
    }
    const open = [...edges.values()].filter((n) => n === 1).length;
    need(!open, `体の面に穴がある(開いた辺 ${open} 本)`);
  } else {
    need(!root.listSkins().length, '部品に骨の重みを付けない');
    if (kind === 'face') {
      for (const m of root.listMaterials().filter((x) => x.getName() === 'mat_face_decal')) need(m.getBaseColorTexture()?.getSize()?.every((v) => v === 1024 || v === 2048), 'mat_face_decal に 1024x1024 か 2048x2048 の表情の画像を貼る');
      for (const n of nodes) for (const prim of n.getMesh()?.listPrimitives() ?? []) {
        if (prim.getMaterial()?.getName() !== 'mat_face_decal') continue;
        need(n.getName() === 'decal_face', `板の顔のノードの名前は decal_face にする: ${n.getName()}`);
        const uv = prim.getAttribute('TEXCOORD_0');
        need(uv && Math.min(...uv.getMinNormalized([])) >= -1e-3 && Math.max(...uv.getMaxNormalized([])) <= 0.251, '板の UV は、画像の左上のマス(0〜0.25)だけを指す');
      }
    }
    if (kind === 'head') for (const name of HEAD_SOCKETS) need(find(name).length === 1, `${name} が 1 つ必要`);
    const open = find('eyes_open')[0];
    if (open) {
      for (const name of ['eye_L', 'eye_R']) {
        const eye = find(name)[0];
        need(eye?.getParentNode() === open && !eye.getMesh(), `${name} は eyes_open の下の、形を持たないノードにする`);
      }
    }
    const size = statSync(file).size;
    need(size <= MAX_PART_BYTES, `ファイルが大きい: ${size} bytes`);
  }
  if (kind === 'head') {
    const { min, max } = getBounds(root.listScenes()[0]);
    const [w, h, d] = max.map((v, i) => v - min[i]);
    const limit = basename(file).startsWith('head_cyber_') ? HEAD_LIMIT_CYBER : HEAD_LIMIT;
    need(w <= limit.width && h <= limit.height && d <= limit.depth, `大きすぎる: 幅 ${w.toFixed(2)} 高さ ${h.toFixed(2)} 奥行 ${d.toFixed(2)}`);
    need(min[1] >= -limit.below, `原点(首の付け根)より下にはみ出している: ${min[1].toFixed(2)}`);
  }
  console.log(errors.length ? `NG ${file}\n  ${errors.join('\n  ')}` : `OK ${file}`);
  return errors.length === 0;
}

const asBody = process.argv.includes('--body');
const given = process.argv.slice(2).filter((a) => a !== '--body');
let targets = given.map((file) => [file, asBody ? 'body' : 'head']);
if (!given.length) {
  const registry = JSON.parse(readFileSync('registry/registry.json', 'utf8'));
  targets = [...registry.bodies.map((x) => [x, 'body']), ...registry.parts.map((x) => [x, x.slot])].flatMap(([x, kind]) => {
    if (x.rig !== RIG) throw new Error(`${x.id} の rig が ${RIG} でない`);
    return ['', ...(x.tiers ?? []).map((t) => `.${t}`)].map((t) => [`registry/${x.file.replace(/\.glb$/, `${t}.glb`)}`, kind]);
  });
}
const results = [];
for (const [file, kind] of targets) results.push(await check(file, kind));
process.exit(results.every(Boolean) ? 0 : 1);
