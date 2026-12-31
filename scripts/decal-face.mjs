// 板の顔を作る。頭の表面に沿った板に、16 の表情を並べた画像(4x4)を貼る
//   npm run decal-face                                        既存の動物の頭に合う face_decal_01
//   npm run decal-face -- <頭.glb> <出力.glb> [表情の画像.png] [板の一辺 m = 0.46] [目の高さからの上下 m = 0] [鼻より下の縦の倍率 = 1] [口を下げる長さ m = 0] [口の横の倍率 = 1]    ほかの頭に合わせて作る
import { Document, NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS, EXTTextureWebP } from '@gltf-transform/extensions';
import { meshopt, prune } from '@gltf-transform/functions';
import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer';
import { statSync } from 'node:fs';
import sharp from 'sharp';
import * as THREE from 'three';
import { faceSheet } from './face-sheet.mjs';

const [head = 'registry/parts/head_cat_01.hi.glb', out = 'registry/parts/face_decal_01.glb', image, side = '0.46', shift = '0', squash = '1', drop = '0', wide = '1'] = process.argv.slice(2);
const HALF = +side / 2, OFFSET = 0.008, N = 40;

await MeshoptEncoder.ready;
await MeshoptDecoder.ready;
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.encoder': MeshoptEncoder, 'meshopt.decoder': MeshoptDecoder });

// 頭の面。鼻(mat_fixed)は板の外に出すので、除く
const root = (await io.read(head)).getRoot();
const surface = new THREE.Group(), flat = new THREE.Group(); // flat は、口の段差を平らにした面
for (const node of root.listNodes()) {
  for (const prim of node.getMesh()?.listPrimitives() ?? []) {
    if (!['mat_skin', 'mat_primary'].includes(prim.getMaterial()?.getName())) continue;
    const position = prim.getAttribute('POSITION');
    const points = Array.from({ length: position.getCount() }, (_, i) => position.getElement(i, [])).flat();
    const add = (group, list) => {
      const geometry = new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(list, 3));
      geometry.setIndex([...prim.getIndices().getArray()]);
      geometry.applyMatrix4(new THREE.Matrix4().fromArray(node.getWorldMatrix()));
      group.add(new THREE.Mesh(geometry, new THREE.MeshBasicMaterial({ side: THREE.DoubleSide })));
    };
    add(surface, points);
    const move = prim.listTargets()[0]?.getAttribute('POSITION');
    if (move) add(flat, points.map((v, i) => v + move.getElement((i / 3) | 0, [])[i % 3]));
  }
}
const eyes = root.listNodes().find((n) => n.getName() === 'socket_face_eyes');
if (!eyes) throw new Error('頭に socket_face_eyes がない');
const middle = eyes.getWorldTranslation()[1] + +shift;

// 正面から光線を当てて、表面の位置を格子で取る
const ray = new THREE.Raycaster();
const hits = [], flats = [];
const NOSE = 0.55; // マスの上から、鼻の下の端まで。ここから下だけを縮める
const down = (v) => (v <= NOSE ? v : NOSE + (v - NOSE) * +squash + +drop / (2 * HALF));
for (let j = 0; j <= N; j++) for (let i = 0; i <= N; i++) {
  ray.set(new THREE.Vector3((-HALF + (2 * HALF * i) / N) * (j / N > NOSE ? +wide : 1), middle + HALF - 2 * HALF * down(j / N), 2), new THREE.Vector3(0, 0, -1));
  hits.push(ray.intersectObject(surface)[0]?.point);
  if (flat.children.length) flats.push(ray.intersectObject(flat)[0]?.point);
}
const used = new Map(), positions = [], moved = [], uvs = [], index = [];
const vertex = (k) => {
  if (!used.has(k)) {
    used.set(k, positions.length / 3);
    positions.push(...hits[k].toArray());
    moved.push(...(flats[k] ?? hits[k]).toArray());
    // 最初のマス(idle)だけを指す。表情は、画像をずらして切り替える
    uvs.push((k % (N + 1)) / N / 4, Math.floor(k / (N + 1)) / N / 4);
  }
  return used.get(k);
};
for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) {
  const a = j * (N + 1) + i, b = a + 1, c = a + N + 1, d = c + 1;
  if ([a, b, c, d].every((k) => hits[k])) index.push(...[a, c, b, b, c, d].map(vertex));
}
const lift = (list) => {
  const plate = new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(list, 3));
  plate.setIndex(index);
  plate.computeVertexNormals();
  const normals = plate.attributes.normal.array;
  return { normals, lifted: Float32Array.from(list, (v, i) => v + normals[i] * OFFSET) };
};
const { normals, lifted } = lift(positions);

const sheet = sharp(image ?? Buffer.from(faceSheet()));
const { width, height } = await sheet.metadata();
if (width !== height || ![1024, 2048].includes(width)) throw new Error(`表情の画像は 1024x1024 か 2048x2048 にする: ${width}x${height}`);

const doc = new Document();
const buffer = doc.createBuffer();
const accessor = (type, array) => doc.createAccessor().setType(type).setArray(array).setBuffer(buffer);
doc.createExtension(EXTTextureWebP).setRequired(true);
const texture = doc.createTexture('face_sheet').setMimeType('image/webp').setImage(await sheet.webp({ quality: 90, alphaQuality: 100 }).toBuffer());
const material = doc.createMaterial('mat_face_decal').setMetallicFactor(0).setRoughnessFactor(0.6).setAlphaMode('BLEND').setBaseColorTexture(texture);
const prim = doc.createPrimitive().setMaterial(material)
  .setIndices(accessor('SCALAR', new Uint16Array(index)))
  .setAttribute('POSITION', accessor('VEC3', lifted))
  .setAttribute('NORMAL', accessor('VEC3', new Float32Array(normals)))
  .setAttribute('TEXCOORD_0', accessor('VEC2', new Float32Array(uvs)));
const mesh = doc.createMesh('decal_face').addPrimitive(prim);
if (flats.length) { // 頭と同じ変形を持たせ、いつも面に沿わせる
  const to = lift(moved);
  prim.addTarget(doc.createPrimitiveTarget('mouth_flat')
    .setAttribute('POSITION', accessor('VEC3', to.lifted.map((v, i) => v - lifted[i])))
    .setAttribute('NORMAL', accessor('VEC3', Float32Array.from(to.normals, (v, i) => v - normals[i]))));
  mesh.setWeights([0]).setExtras({ targetNames: ['mouth_flat'] });
}
doc.createScene().addChild(doc.createNode('decal_face').setMesh(mesh));
await doc.transform(prune(), meshopt({ encoder: MeshoptEncoder }));
await io.write(out, doc);
console.log(out, statSync(out).size, 'bytes', index.length / 3, '枚');
