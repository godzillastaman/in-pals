// Blender が書き出した Cyberkemono の試作を圧縮し、体に既存の素体の動きを移す
//   node scripts/cyber-pack.mjs <GLB のフォルダー> <出力先>
// 出力先には、試作の画面が読む models.json(ネコと全部品を文字にしたもの)と、選んだときに読む head_<動物>.json(ほかの動物の頭とプリント)、gear_<組>.json(ほかの組の装備)も置く。
// 顔のプリント face_print_*_01.glb は、先に出力先へ作っておく
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS, EXTTextureWebP } from '@gltf-transform/extensions';
import { meshopt, prune, weld } from '@gltf-transform/functions';
import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer';
import { mkdirSync, readdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import sharp from 'sharp';
import * as THREE from 'three';
import { GEAR_SETS, setOf } from '../demo/cyber/gear-sets.js';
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
const models = {}, heads = {}, sets = {};
/** ネコ以外の頭とプリントは動物ごと、標準のほかの装備は組ごとの入れ物に分ける */
const boxOf = (file) => {
  const set = setOf(file.slice(0, -4));
  if (set && set !== 'neo') return (sets[set] ??= {});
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
  boxOf(file)[file.slice(0, -4)] = readFileSync(`${to}/${file}`).toString('base64');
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
    boxOf(file)[file.slice(0, -4)] = Buffer.from(await io.writeBinary(doc)).toString('base64');
  }
}
for (const [animal, parts] of Object.entries(heads)) writeFileSync(`${to}/head_${animal}.json`, JSON.stringify(parts, null, 1));
for (const [set, parts] of Object.entries(sets)) {
  const none = GEAR_SETS[set].parts.filter(([name]) => !parts[name]);
  if (none.length) throw new Error(`${set} の装備が足りない: ${none.map(([name]) => name)}`);
  writeFileSync(`${to}/gear_${set}.json`, JSON.stringify(parts, null, 1));
}
writeFileSync(`${to}/models.json`, JSON.stringify(models, null, 1));
