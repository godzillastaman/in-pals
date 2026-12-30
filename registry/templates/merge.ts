// 描画の命令を減らすために、同じ親の下にある同じ質感の面を 1 つにまとめる。色は頂点に持たせる。
// 部品のファイルは mat_* で分かれたままなので、部品を作る側の決まりは変わらない
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';

export interface MergedMesh {
  mesh: THREE.Mesh;
  /** 'soft' か 'gloss'。それ以外は、source の質感をそのまま使う */
  finish: string;
  source: THREE.MeshStandardMaterial;
  ranges: { name: string; color: THREE.Color; tint: Float32Array; start: number }[];
}

/** 質感は、マット(soft)とツヤ(gloss)の 2 つにそろえる。光る面と透ける面だけは、部品の質感を残す */
function finishOf(m: THREE.MeshStandardMaterial) {
  if (m.emissive.getHex() || m.opacity < 1) return m.uuid;
  return m.roughness >= 0.5 ? 'soft' : 'gloss';
}

/** 圧縮で整数になった属性を小数に戻す。まとめる面どうしで型をそろえる */
function floats(source: THREE.BufferAttribute | THREE.InterleavedBufferAttribute, size: number) {
  const array = new Float32Array(source.count * size);
  for (let i = 0; i < source.count; i++) for (let c = 0; c < size; c++) array[i * size + c] = source.getComponent(i, c);
  return new THREE.BufferAttribute(array, size);
}

export function mergeMeshes(root: THREE.Object3D): MergedMesh[] {
  const groups = new Map<string, THREE.Mesh[]>();
  root.traverse((obj) => {
    // 目は、まばたきと表情でノードを動かすので、まとめない
    if (!(obj instanceof THREE.Mesh) || /^eyes?_/.test(obj.name) || obj.children.length || Array.isArray(obj.material)) return;
    const material = obj.material as THREE.MeshStandardMaterial;
    if (material.map || material.emissiveMap) return;
    const skin = obj instanceof THREE.SkinnedMesh ? `${obj.skeleton.bones[0].uuid}:${obj.bindMatrix.elements.join()}` : '';
    const key = `${obj.parent!.uuid}|${skin}|${finishOf(material)}`;
    groups.set(key, [...(groups.get(key) ?? []), obj]);
  });

  return [...groups.values()].map((meshes) => {
    const first = meshes[0];
    const skinned = first instanceof THREE.SkinnedMesh;
    const ranges: MergedMesh['ranges'] = [];
    let start = 0;
    const geometries = meshes.map((mesh) => {
      const from = mesh.geometry;
      const to = new THREE.BufferGeometry();
      const count = from.attributes.position.count;
      to.setAttribute('position', floats(from.attributes.position, 3));
      to.setAttribute('normal', floats(from.attributes.normal, 3));
      to.setAttribute('color', new THREE.BufferAttribute(new Float32Array(count * 3), 3));
      to.setIndex(from.index!.clone());
      if (skinned) {
        to.setAttribute('skinIndex', new THREE.Uint16BufferAttribute(floats(from.attributes.skinIndex, 4).array, 4));
        to.setAttribute('skinWeight', floats(from.attributes.skinWeight, 4));
      } else {
        mesh.updateMatrix();
        to.applyMatrix4(mesh.matrix);
      }
      const material = mesh.material as THREE.MeshStandardMaterial;
      const tint = from.attributes.color ? (floats(from.attributes.color, 3).array as Float32Array) : new Float32Array(count * 3).fill(1);
      ranges.push({ name: material.name, color: material.color, tint, start });
      start += count;
      return to;
    });

    const geometry = mergeGeometries(geometries)!;
    const source = first.material as THREE.MeshStandardMaterial;
    let mesh: THREE.Mesh;
    if (first instanceof THREE.SkinnedMesh) {
      const skin = new THREE.SkinnedMesh(geometry, source);
      skin.position.copy(first.position);
      skin.quaternion.copy(first.quaternion);
      skin.scale.copy(first.scale);
      skin.bind(first.skeleton, first.bindMatrix);
      mesh = skin;
    } else mesh = new THREE.Mesh(geometry, source);
    // 骨で動くと範囲の計算がずれるので、画面外の判定を切る
    mesh.frustumCulled = !skinned;
    first.parent!.add(mesh);
    meshes.forEach((m) => m.removeFromParent());
    return { mesh, finish: finishOf(source), source, ranges };
  });
}

/** 利用者の色を頂点に塗る。slots にない名前は、部品の色のまま */
export function paint({ mesh, ranges }: MergedMesh, slots: Record<string, string>) {
  const colors = mesh.geometry.attributes.color as THREE.BufferAttribute;
  const target = new THREE.Color();
  for (const range of ranges) {
    if (slots[range.name]) target.set(slots[range.name]);
    else target.copy(range.color);
    for (let i = 0; i * 3 < range.tint.length; i++) {
      colors.setXYZ(range.start + i, target.r * range.tint[i * 3], target.g * range.tint[i * 3 + 1], target.b * range.tint[i * 3 + 2]);
    }
  }
  colors.needsUpdate = true;
}
