// 描画の回数を減らすために、1 つの部品の中の面を、読み込んだあとで 1 つにまとめる。
// 頂点には、くぼみの陰、粗さ、金属、発光の強さと、材質の番号を持たせる。色は番号で配色の表(uniform)から読むので、面をまとめ直さずに替えられる。
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { SLOTS } from './palette.js';

const KEEP = /^mat_(visor_screen|face_decal|emissive_holo)$/; // 式で動く画面、絵、透ける面は、まとめない

/** 圧縮で整数になった値を、小数に戻す */
const floats = (a, size) => {
  const out = new Float32Array(a.count * size);
  for (let i = 0; i < a.count; i++) for (let c = 0; c < size; c++) out[i * size + c] = a.getComponent(i, c);
  return new THREE.BufferAttribute(out, size);
};
const fill = (count, values) => new THREE.BufferAttribute(Float32Array.from({ length: count * values.length }, (_, i) => values[i % values.length]), values.length);

/** すべての部品で同じ材質を使う。palette は、SLOTS の順に並べた THREE.Color */
export function sharedMaterial(palette) {
  const m = new THREE.MeshStandardMaterial({ name: 'mat_merged', vertexColors: true, roughness: 1, metalness: 1 });
  m.onBeforeCompile = (s) => {
    s.uniforms.uPalette = { value: palette };
    s.vertexShader = `uniform vec3 uPalette[${SLOTS.length}];\nattribute vec4 finish;\nvarying vec2 vFinish;\nvarying vec3 vGlow;\n${s.vertexShader}`
      .replace('#include <color_vertex>', '#include <color_vertex>\nvec3 slotColor = uPalette[int(finish.w + .5)];\nvColor.rgb *= slotColor;\nvFinish = finish.xy;\nvGlow = slotColor * finish.z;');
    s.fragmentShader = `varying vec2 vFinish;\nvarying vec3 vGlow;\n${s.fragmentShader}`
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = vFinish.x;')
      .replace('#include <metalnessmap_fragment>', 'float metalnessFactor = vFinish.y;')
      .replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance += vGlow;');
  };
  return m;
}

/** 発光の強さ。GLB の発光は、材質の色に強さを掛けた値になっている */
export const glowOf = (m) => Math.max(...m.emissive.toArray()) * m.emissiveIntensity / Math.max(...m.color.toArray());

/** root の中の面を 1 つにまとめる。節が動く部品(尻尾)は、節を骨として扱う */
export function mergePart(root, material) {
  root.updateMatrixWorld(true);
  const meshes = [];
  root.traverse((o) => { if (o.isMesh && !KEEP.test(o.material.name) && !o.geometry.morphAttributes.position) meshes.push(o); });
  if (meshes.length < 2) return;
  const own = meshes[0].isSkinnedMesh ? meshes[0] : null; // 体。もとの骨をそのまま使う
  const nodes = own ? [] : [...new Set(meshes.map((m) => m.parent))];
  const inverse = root.matrixWorld.clone().invert();
  const parts = meshes.map((mesh) => {
    const from = mesh.geometry, to = new THREE.BufferGeometry(), n = from.attributes.position.count, m = mesh.material;
    to.setAttribute('position', floats(from.attributes.position, 3));
    to.setAttribute('normal', floats(from.attributes.normal, 3));
    if (own) to.applyMatrix4(own.skeleton.boneInverses[0].clone().multiply(own.bindMatrix).invert().multiply(mesh.skeleton.boneInverses[0]).multiply(mesh.bindMatrix)); // 圧縮で面ごとに違う縮尺を、そろえる
    else to.applyMatrix4(new THREE.Matrix4().multiplyMatrices(inverse, mesh.matrixWorld));
    const slot = SLOTS.indexOf(m.name);
    if (slot < 0) throw new Error(`palette.js に無い材質: ${m.name}`);
    to.setAttribute('color', from.attributes.color ? floats(from.attributes.color, 3) : fill(n, [1, 1, 1]));
    to.setAttribute('finish', fill(n, [m.roughness, m.metalness, glowOf(m), slot]));
    if (own || nodes.length > 1) {
      to.setAttribute('skinIndex', own ? new THREE.BufferAttribute(Uint16Array.from(floats(from.attributes.skinIndex, 4).array), 4) : new THREE.BufferAttribute(Uint16Array.from(fill(n, [nodes.indexOf(mesh.parent), 0, 0, 0]).array), 4));
      to.setAttribute('skinWeight', own ? floats(from.attributes.skinWeight, 4) : fill(n, [1, 0, 0, 0]));
    }
    to.setIndex([...from.index.array]);
    return to;
  });
  const skinned = own || nodes.length > 1;
  const made = new (skinned ? THREE.SkinnedMesh : THREE.Mesh)(mergeGeometries(parts), material);
  made.name = `${root.name || 'part'}_merged`;
  made.frustumCulled = false;
  if (own) {
    made.position.copy(own.position); made.quaternion.copy(own.quaternion); made.scale.copy(own.scale);
    own.parent.add(made);
    made.bind(own.skeleton, own.bindMatrix);
  } else {
    root.add(made);
    if (skinned) {
      made.updateMatrixWorld(true);
      made.bind(new THREE.Skeleton(nodes), made.matrixWorld);
    }
  }
  meshes.forEach((m) => m.removeFromParent());
}
