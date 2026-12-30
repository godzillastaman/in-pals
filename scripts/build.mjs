// KayKit の骨と動きを in-pals-rig-1 に組み直し、体、頭、ひな形を書き出す
import { Document, NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { meshopt, prune, resample, simplify, weld } from '@gltf-transform/functions';
import { MeshoptDecoder, MeshoptEncoder, MeshoptSimplifier } from 'meshoptimizer';
import { mkdirSync, statSync } from 'node:fs';
import * as THREE from 'three';
import { belly } from './belly.mjs';
import { shape } from './chubby-body.mjs';
import { BODY_SOCKETS, BONES, HEAD_LIMIT, TIERS } from './rig.mjs';

const KAYKIT = 'third_party/kaykit/Knight.glb';
const SCALE = 0.7; // KayKit の単位から m への倍率
const FPS = 30;
const CLIP_SOURCE = { idle: 'Idle', walk: 'Walking_A', run: 'Running_A', cheer: 'Cheer', jump: 'Jump_Full_Short', sit: 'Sit_Floor_Idle', spin: '2H_Melee_Attack_Spin' };
// 骨ごとの KayKit の名前。[位置を取る骨, 向きを取る骨]
const SOURCE = { hips: ['hips'], spine: ['spine'], chest: ['chest'], head: ['head'] };
const ALIAS = { hips: 'hips', spine: 'spine', chest: 'chest', head: 'head' }; // 重みの読み替え
for (const [s, k] of [['left', 'l'], ['right', 'r']]) {
  for (const [bone, from, turn] of [['UpperArm', 'upperarm'], ['LowerArm', 'lowerarm'], ['Hand', 'wrist', 'hand'], ['UpperLeg', 'upperleg'], ['LowerLeg', 'lowerleg'], ['Foot', 'foot'], ['Toes', 'toes']]) {
    SOURCE[s + bone] = [`${from}.${k}`, `${turn ?? from}.${k}`];
    ALIAS[`${from}.${k}`] = s + bone;
  }
}

await MeshoptEncoder.ready;
await MeshoptDecoder.ready;
await MeshoptSimplifier.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });

/** KayKit の姿勢を、時刻を指定して調べる */
function poser(doc) {
  const root = doc.getRoot();
  const nodes = root.listNodes();
  const byName = new Map(nodes.map((n) => [n.getName(), n]));
  return (clip, time) => {
    const local = new Map();
    for (const channel of clip?.listChannels() ?? []) {
      const sampler = channel.getSampler();
      const times = sampler.getInput().getArray();
      const out = sampler.getOutput();
      let i = times.findIndex((t) => t > time);
      i = i < 0 ? times.length - 1 : Math.max(1, i) - 1;
      const next = Math.min(times.length - 1, i + 1);
      const k = sampler.getInterpolation() === 'STEP' || next === i ? 0 : Math.min(1, Math.max(0, (time - times[i]) / (times[next] - times[i])));
      const a = out.getElement(i, []), b = out.getElement(next, []);
      const value = channel.getTargetPath() === 'rotation'
        ? new THREE.Quaternion(...a).slerp(new THREE.Quaternion(...b), k).toArray()
        : a.map((v, j) => v + (b[j] - v) * k);
      const target = channel.getTargetNode();
      local.set(target, { ...local.get(target), [channel.getTargetPath()]: value });
    }
    const cache = new Map();
    const world = (node) => {
      if (!cache.has(node)) {
        const p = local.get(node) ?? {};
        const m = new THREE.Matrix4().compose(
          new THREE.Vector3(...(p.translation ?? node.getTranslation())),
          new THREE.Quaternion(...(p.rotation ?? node.getRotation())),
          new THREE.Vector3(...node.getScale()),
        );
        const parent = node.getParentNode();
        cache.set(node, parent ? world(parent).clone().multiply(m) : m);
      }
      return cache.get(node);
    };
    return (name) => {
      const position = new THREE.Vector3(), rotation = new THREE.Quaternion(), scale = new THREE.Vector3();
      world(byName.get(name)).decompose(position, rotation, scale);
      return { position, rotation };
    };
  };
}

const source = await io.read(KAYKIT);
const pose = poser(source);
const rest = pose(null, 0);
const joint = Object.fromEntries(BONES.map(([name]) => [name, rest(SOURCE[name][0]).position.multiplyScalar(SCALE)]));

/** 回転のない T ポーズの骨を作る */
function skeleton(doc, scene) {
  const rig = doc.createNode('rig');
  scene.addChild(rig);
  const nodes = {};
  for (const [name, parent] of BONES) {
    const at = joint[name].clone().sub(parent ? joint[parent] : new THREE.Vector3());
    nodes[name] = doc.createNode(name).setTranslation(at.toArray());
    (nodes[parent] ?? rig).addChild(nodes[name]);
  }
  return nodes;
}

/** 体の面と、お腹の当て布。重みは in-pals-rig-1 の骨に読み替える */
function bodyMesh(doc, buffer, skinned) {
  const accessor = (type, array) => doc.createAccessor().setType(type).setArray(array).setBuffer(buffer);
  const material = (name, color) => doc.createMaterial(name).setMetallicFactor(0).setRoughnessFactor(0.6).setBaseColorFactor(color);
  const order = BONES.map(([name]) => name);
  const primitive = ({ positions, normals, index, lists }, mat) => {
    const prim = doc.createPrimitive().setMaterial(mat)
      .setIndices(accessor('SCALAR', new Uint16Array(index)))
      .setAttribute('POSITION', accessor('VEC3', new Float32Array(positions.flatMap((p) => p.map((v) => v * SCALE)))))
      .setAttribute('NORMAL', accessor('VEC3', new Float32Array(normals.flat())));
    if (!skinned) return prim;
    const joints = new Uint16Array(lists.length * 4), weights = new Float32Array(lists.length * 4);
    lists.forEach((list, v) => {
      const merged = {};
      for (const [bone, w] of list) merged[ALIAS[bone]] = (merged[ALIAS[bone]] ?? 0) + w;
      const total = Object.values(merged).reduce((a, b) => a + b, 0);
      Object.entries(merged).forEach(([bone, w], i) => {
        joints[v * 4 + i] = order.indexOf(bone);
        weights[v * 4 + i] = w / total;
      });
    });
    return prim.setAttribute('JOINTS_0', accessor('VEC4', joints)).setAttribute('WEIGHTS_0', accessor('VEC4', weights));
  };
  const mesh = doc.createMesh('body')
    .addPrimitive(primitive(shape(), material('mat_skin', [0.92, 0.76, 0.59, 1])))
    .addPrimitive(primitive(belly(shape()), material('mat_primary', [1, 0.93, 0.83, 1])));
  return { mesh, accessor, order };
}

async function save(doc, path, detail) {
  if (detail) await doc.transform(weld(), simplify({ simplifier: MeshoptSimplifier, ratio: detail.keep, error: detail.error }));
  await doc.transform(weld(), resample(), prune({ keepLeaves: true }), meshopt({ encoder: MeshoptEncoder }));
  await io.write(`registry/${path}.glb`, doc);
  console.log(path, statSync(`registry/${path}.glb`).size, 'bytes');
}

// 体
for (const [tier, detail] of Object.entries(TIERS)) {
  const doc = new Document();
  const buffer = doc.createBuffer();
  const scene = doc.createScene();
  const nodes = skeleton(doc, scene);
  for (const [name, bone] of Object.entries(BODY_SOCKETS)) {
    const offset = { socket_back: [0, 0, -0.217], socket_hand_L: [0.063, 0, 0.007], socket_hand_R: [-0.063, 0, 0.007] }[name];
    nodes[bone].addChild(doc.createNode(name).setTranslation(offset ?? [0, 0, 0]));
  }
  const { mesh, accessor, order } = bodyMesh(doc, buffer, true);
  const skin = doc.createSkin().setInverseBindMatrices(accessor('MAT4', new Float32Array(
    order.flatMap((name) => new THREE.Matrix4().makeTranslation(joint[name].clone().negate()).toArray()),
  )));
  for (const name of order) skin.addJoint(nodes[name]);
  scene.addChild(doc.createNode('body').setMesh(mesh).setSkin(skin));

  // 動き。KayKit の世界での回転の変化を、回転のない骨に移す
  for (const [clipName, sourceName] of Object.entries(CLIP_SOURCE)) {
    const clip = source.getRoot().listAnimations().find((a) => a.getName() === sourceName);
    const end = Math.max(...clip.listSamplers().map((s) => s.getInput().getMax([])[0]));
    const count = Math.round(end * FPS) + 1;
    const times = Float32Array.from({ length: count }, (_, i) => Math.min(end, i / FPS));
    const rotations = Object.fromEntries(order.map((n) => [n, new Float32Array(count * 4)]));
    const hips = new Float32Array(count * 3);
    times.forEach((time, i) => {
      const now = pose(clip, time);
      const turned = {};
      for (const [name, parent] of BONES) {
        const from = SOURCE[name][1] ?? SOURCE[name][0];
        turned[name] = now(from).rotation.multiply(rest(from).rotation.invert());
        const local = parent ? turned[parent].clone().invert().multiply(turned[name]) : turned[name];
        rotations[name].set(local.toArray(), i * 4);
      }
      const move = now('hips').position.sub(rest('hips').position).multiplyScalar(SCALE);
      hips.set(joint.hips.clone().add(move).toArray(), i * 3);
    });
    const animation = doc.createAnimation(clipName);
    const input = accessor('SCALAR', times);
    const add = (node, path, type, data) => {
      const sampler = doc.createAnimationSampler().setInput(input).setOutput(accessor(type, data));
      animation.addSampler(sampler).addChannel(doc.createAnimationChannel().setTargetNode(node).setTargetPath(path).setSampler(sampler));
    };
    for (const name of order) add(nodes[name], 'rotation', 'VEC4', rotations[name]);
    add(nodes.hips, 'translation', 'VEC3', hips);
  }
  await save(doc, `bodies/pal_03${tier}`, detail.body);
}

/** 拡大の指定をなくし、倍率を位置と頂点に焼き込む */
function flatten(doc, factor) {
  const visit = (node, above) => {
    const total = above * node.getScale()[0];
    node.setTranslation(node.getTranslation().map((v) => v * above)).setScale([1, 1, 1]);
    for (const prim of node.getMesh()?.listPrimitives() ?? []) {
      const position = prim.getAttribute('POSITION').clone();
      position.setArray(Float32Array.from(position.getArray(), (v) => v * total));
      prim.setAttribute('POSITION', position);
    }
    for (const child of node.listChildren()) visit(child, total);
  };
  for (const node of doc.getRoot().listScenes()[0].listChildren()) visit(node, factor);
}

const find = (doc, name) => doc.getRoot().listNodes().find((n) => n.getName() === name);
/** かぶる物の位置と倍率は、頭ごとにソケットで決める */
function sockets(doc, parent, top, fit, eyes, mouth) {
  const get = (name) => {
    if (!find(doc, name)) parent.addChild(doc.createNode(name));
    return find(doc, name);
  };
  get('socket_head_top').setTranslation(top).setScale([fit, fit, fit]);
  get('socket_face_eyes').setTranslation(eyes);
  get('socket_face_mouth').setTranslation(mouth);
}

// 今の頭(Blender が書き出したもの)
for (const [tier, detail] of Object.entries(TIERS)) {
  const doc = await io.read('build/head_pal_01.glb');
  const eyes = find(doc, 'socket_face_eyes').getTranslation().map((v) => v * 1.15 * SCALE);
  flatten(doc, 1.15 * SCALE);
  sockets(doc, doc.getRoot().listScenes()[0], [0, 0.74 * 1.15 * SCALE, 0], 1, eyes, [0, eyes[1] - 0.09, eyes[2]]);
  await save(doc, `parts/head_pal_01${tier}`, detail.head);
}

// 動物の頭。ソケットの位置は Blender 側で決めたものを使う
for (const id of ['head_bear_01', 'head_cat_01', 'head_dog_01']) {
  for (const [tier, detail] of Object.entries(TIERS)) {
    const doc = await io.read(`build/${id}.glb`);
    const at = (name) => find(doc, name).getTranslation().map((v) => v * 1.15 * SCALE);
    const top = at('socket_head_top'), eyes = at('socket_face_eyes');
    flatten(doc, 1.15 * SCALE);
    sockets(doc, doc.getRoot().listScenes()[0], top, 1, eyes, [0, eyes[1] - 0.09, eyes[2]]);
    await save(doc, `parts/${id}${tier}`, detail.head);
  }
}

// 顔とアクセサリー。原点が付ける位置なので、大きさだけ合わせる
for (const id of ['face_cute_01', 'face_cool_01', 'face_lazy_01', 'face_jock_01', 'face_mature_01', 'bangs_01', 'ribbon_01', 'beanie_01', 'headphones_01', 'glasses_01']) {
  const doc = await io.read(`build/${id}.glb`);
  flatten(doc, 1.15 * SCALE);
  await save(doc, `parts/${id}`);
}

// 頭のひな形。原点が首の付け根で、そのまま作って書き出せる(Blender で読めるように圧縮しない)
{
  const doc = new Document();
  const buffer = doc.createBuffer();
  const scene = doc.createScene();
  const { mesh } = bodyMesh(doc, buffer, false);
  scene.addChild(doc.createNode('guide_body').setMesh(mesh).setTranslation(joint.head.clone().negate().toArray()));
  const { width: w, height: h, depth: d, below } = HEAD_LIMIT;
  const corners = Array.from({ length: 8 }, (_, i) => [(i & 1 ? w : -w) / 2, i & 2 ? h - below : -below, (i & 4 ? d : -d) / 2]);
  const edges = corners.flatMap((_, i) => [1, 2, 4].filter((bit) => !(i & bit)).flatMap((bit) => [i, i | bit]));
  const accessor = (type, array) => doc.createAccessor().setType(type).setArray(array).setBuffer(buffer);
  const box = doc.createPrimitive().setMode(1).setIndices(accessor('SCALAR', new Uint16Array(edges))).setAttribute('POSITION', accessor('VEC3', new Float32Array(corners.flat())));
  scene.addChild(doc.createNode('guide_head_limit').setMesh(doc.createMesh('guide_head_limit').addPrimitive(box)));
  scene.addChild(doc.createNode('socket_head_top').setTranslation([0, 0.75, 0]));
  scene.addChild(doc.createNode('socket_face_eyes').setTranslation([0, 0.3, 0.38]));
  scene.addChild(doc.createNode('socket_face_mouth').setTranslation([0, 0.18, 0.38]));
  mkdirSync('registry/templates', { recursive: true });
  await io.write('registry/templates/head-template.glb', doc);
}
