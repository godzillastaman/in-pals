// 動いている間に、装備が体と頭へめり込む深さを測る。
// 装備の面に約 1.5 cm おきの点を打ち、体か頭の中へ入った点から、いちばん近い面までの距離を深さとする。
// 装備は、はめるために始めから少し重ねてある。基本の姿勢(T ポーズ)での深さを点ごとに引き、動いて増えた分だけを数える。
// 点は 2 種類に分ける。fit は、基本の姿勢で体か頭に接している点(腕輪、肩ひも、尻尾の付け根)。hit は、離れている点(刃、筒、尻尾の先)。
import * as THREE from 'three';
import { MeshBVH } from 'three-mesh-bvh';
import { GEAR_SETS, SOCKETS } from './gear-sets.js';
import { SWAYS } from './tail-motion.js';

const GRID = 0.015; // 点の間隔(m)
const LUMP = 0.045; // 点をまとめる大きさ(m)。面から離れた固まりは、1 回で調べ終える
const WORN = 0.02; // 基本の姿勢で、面からこの距離までの点を fit とする(m)
const LEAST = 0.001; // これより小さい増え方は、0 とみなす(m)
const EVERY = 4; // 1 秒 60 コマのうち、何コマおきに測るか
const FRAMES = 240; // 1 つの動きを測る長さ。4 秒
const p = new THREE.Vector3(), q = new THREE.Vector3(), m = new THREE.Matrix4(), near = {};

/** 部品の面に点を打つ。動く節ごとに、節から見た位置で持つ。透ける光の面には打たない */
function dots(root) {
  const made = new Map();
  root.traverse((o) => {
    if (!o.isMesh || o.material.name === 'mat_emissive_holo') return;
    const { position, skinIndex } = o.geometry.attributes, ix = o.geometry.index;
    // まとめた部品は、頂点が 1 つの節にだけ付く
    const home = (i) => (skinIndex ? [o.skeleton.bones[skinIndex.getX(i)], m.multiplyMatrices(o.skeleton.boneInverses[skinIndex.getX(i)], o.bindMatrix)] : [o, m.identity()]);
    const add = (node, local) => {
      const world = q.copy(local).applyMatrix4(node.matrixWorld), own = made.get(node) ?? made.set(node, new Map()).get(node);
      const key = [world.x, world.y, world.z].map((x) => Math.floor(x / GRID)).join();
      if (!own.has(key)) own.set(key, local.toArray());
    };
    for (let i = 0; i < position.count; i++) { // 先に頂点。とがった先を落とさない
      const [node, to] = home(i);
      add(node, p.fromBufferAttribute(position, i).applyMatrix4(to));
    }
    const [a, b, c] = [0, 0, 0].map(() => new THREE.Vector3()), scale = o.getWorldScale(new THREE.Vector3()).x;
    for (let t = 0; t < ix.count; t += 3) {
      const [node, to] = home(ix.getX(t));
      [a, b, c].forEach((x, j) => x.fromBufferAttribute(position, ix.getX(t + j)).applyMatrix4(to));
      const size = Math.max(a.distanceTo(b), b.distanceTo(c), c.distanceTo(a)) * (skinIndex ? node.getWorldScale(q).x : scale), n = Math.ceil(size / GRID);
      for (let i = 1; i < n; i++) for (let j = 0; j <= n - i; j++) add(node, p.set(0, 0, 0).addScaledVector(a, i / n).addScaledVector(b, j / n).addScaledVector(c, (n - i - j) / n));
    }
  });
  const lumps = [];
  for (const [node, own] of made) {
    const cells = new Map();
    for (const [key, local] of own) {
      const cell = key.split(',').map((x) => Math.floor(x * GRID / LUMP)).join();
      (cells.get(cell) ?? cells.set(cell, []).get(cell)).push(local);
    }
    for (const local of cells.values()) {
      const middle = new THREE.Box3().setFromArray(local.flat()).getCenter(new THREE.Vector3()), at = middle.clone().applyMatrix4(node.matrixWorld);
      lumps.push({ node, local, middle, reach: Math.max(...local.map((x) => q.fromArray(x).applyMatrix4(node.matrixWorld).distanceTo(at))) + 1e-4 });
    }
  }
  return lumps;
}

/**
 * 点が面の中かを、巻き数(点から見た面の立体角の合計。中なら 1、外なら 0)で決める。たてがみのように、縁の開いた面でも使える。
 * 遠い面は、まとめて 1 つの向きつきの面とみなす(Barill ほか、Fast Winding Numbers for Soups and Clouds、2018)。
 */
class Winding {
  constructor(at, index) {
    const n = index.length / 3, middle = Float32Array.from({ length: n * 3 }, (_, i) => { const t = ((i / 3) | 0) * 3, c = i % 3; return (at[index[t] * 3 + c] + at[index[t + 1] * 3 + c] + at[index[t + 2] * 3 + c]) / 3; });
    const order = Uint32Array.from({ length: n }, (_, i) => i);
    this.nodes = []; // [始め, 終わり, 右の子]。左の子は、すぐ次
    const split = (from, to) => {
      const id = this.nodes.push([from, to, 0]) - 1;
      if (to - from <= 8) return id;
      const size = [0, 1, 2].map((c) => { let lo = Infinity, hi = -Infinity; for (let i = from; i < to; i++) { const x = middle[order[i] * 3 + c]; lo = Math.min(lo, x); hi = Math.max(hi, x); } return hi - lo; });
      const c = size.indexOf(Math.max(...size)), half = (from + to) >> 1;
      order.subarray(from, to).sort((x, y) => middle[x * 3 + c] - middle[y * 3 + c]);
      split(from, half);
      this.nodes[id][2] = split(half, to);
      return id;
    };
    split(0, n);
    this.at = at;
    this.index = Uint32Array.from({ length: n * 3 }, (_, i) => index[order[(i / 3) | 0] * 3 + (i % 3)]);
    this.sums = new Float64Array(this.nodes.length * 8); // 中心 3、面の向き 3、半径、面積
    this.refresh();
  }

  /** 面が動いたあとに呼ぶ */
  refresh() {
    const { at, index: ix, sums, nodes } = this;
    for (let id = nodes.length - 1; id >= 0; id--) {
      const [from, to, right] = nodes[id], o = id * 8;
      let area = 0, x = 0, y = 0, z = 0, nx = 0, ny = 0, nz = 0;
      if (right) for (const s of [(id + 1) * 8, right * 8]) {
        const w = sums[s + 7];
        area += w; x += sums[s] * w; y += sums[s + 1] * w; z += sums[s + 2] * w;
        nx += sums[s + 3]; ny += sums[s + 4]; nz += sums[s + 5];
      } else for (let i = from * 3; i < to * 3; i += 3) {
        const a = ix[i] * 3, b = ix[i + 1] * 3, c = ix[i + 2] * 3;
        const ux = at[b] - at[a], uy = at[b + 1] - at[a + 1], uz = at[b + 2] - at[a + 2], vx = at[c] - at[a], vy = at[c + 1] - at[a + 1], vz = at[c + 2] - at[a + 2];
        const px = (uy * vz - uz * vy) / 2, py = (uz * vx - ux * vz) / 2, pz = (ux * vy - uy * vx) / 2, w = Math.sqrt(px * px + py * py + pz * pz);
        area += w; nx += px; ny += py; nz += pz;
        x += w * (at[a] + at[b] + at[c]) / 3; y += w * (at[a + 1] + at[b + 1] + at[c + 1]) / 3; z += w * (at[a + 2] + at[b + 2] + at[c + 2]) / 3;
      }
      const w = area || 1;
      x /= w; y /= w; z /= w;
      let reach = 0;
      if (right) for (const s of [(id + 1) * 8, right * 8]) reach = Math.max(reach, Math.hypot(sums[s] - x, sums[s + 1] - y, sums[s + 2] - z) + sums[s + 6]);
      else for (let i = from * 3; i < to * 3; i++) reach = Math.max(reach, Math.hypot(at[ix[i] * 3] - x, at[ix[i] * 3 + 1] - y, at[ix[i] * 3 + 2] - z));
      sums[o] = x; sums[o + 1] = y; sums[o + 2] = z; sums[o + 3] = nx; sums[o + 4] = ny; sums[o + 5] = nz; sums[o + 6] = reach; sums[o + 7] = area;
    }
  }

  /** 立体角の合計 / 2。id の下の面だけを足す */
  angle(id, x, y, z) {
    const { at, index: ix, sums } = this, o = id * 8, dx = sums[o] - x, dy = sums[o + 1] - y, dz = sums[o + 2] - z, d2 = dx * dx + dy * dy + dz * dz;
    if (d2 > (2 * sums[o + 6]) ** 2) return (sums[o + 3] * dx + sums[o + 4] * dy + sums[o + 5] * dz) / (2 * d2 * Math.sqrt(d2));
    const [from, to, right] = this.nodes[id];
    if (right) return this.angle(id + 1, x, y, z) + this.angle(right, x, y, z);
    let sum = 0;
    for (let i = from * 3; i < to * 3; i += 3) {
      const a = ix[i] * 3, b = ix[i + 1] * 3, c = ix[i + 2] * 3;
      const ax = at[a] - x, ay = at[a + 1] - y, az = at[a + 2] - z, bx = at[b] - x, by = at[b + 1] - y, bz = at[b + 2] - z, cx = at[c] - x, cy = at[c + 1] - y, cz = at[c + 2] - z;
      const la = Math.sqrt(ax * ax + ay * ay + az * az), lb = Math.sqrt(bx * bx + by * by + bz * bz), lc = Math.sqrt(cx * cx + cy * cy + cz * cz);
      sum += Math.atan2(ax * (by * cz - bz * cy) + ay * (bz * cx - bx * cz) + az * (bx * cy - by * cx), la * lb * lc + (ax * bx + ay * by + az * bz) * lc + (bx * cx + by * cy + bz * cz) * la + (cx * ax + cy * ay + cz * az) * lb);
    }
    return sum;
  }

  of({ x, y, z }) { return this.angle(0, x, y, z) / (2 * Math.PI); }
}
const around = ({ box, wind }, point) => (box.containsPoint(point) ? wind.of(point) : 0);
/** 中か外かが、はっきりしているか。開いた縁の近くでは、面を横切らなくても巻き数がなだらかに変わる */
const clear = (turns) => Math.abs(turns - 0.5) > 0.3;

/** 骨で動く体。refresh() で、今の姿勢の面に直す */
function bodyOf(pal) {
  let mesh;
  pal.traverse((o) => { if (o.isSkinnedMesh && o.skeleton.bones.some((b) => b.name === 'hips')) mesh = o; });
  const { position } = mesh.geometry.attributes, [xyz, joint, weight] = ['position', 'skinIndex', 'skinWeight'].map((n) => mesh.geometry.attributes[n].array), { bones, boneInverses } = mesh.skeleton;
  const now = new THREE.BufferAttribute(new Float32Array(position.count * 3), 3), shape = new THREE.BufferGeometry().setAttribute('position', now);
  shape.setIndex([...mesh.geometry.index.array]);
  const mats = bones.map(() => new THREE.Matrix4()), box = new THREE.Box3();
  let bvh, wind, moved = 0;
  return {
    box, get bvh() { return bvh; }, get wind() { return wind; },
    /** 面が動いた量の合計。どの点も、これより多くは動いていない */
    get moved() { return moved; },
    refresh() {
      bones.forEach((b, i) => mats[i].multiplyMatrices(b.matrixWorld, boneInverses[i]).multiply(mesh.bindMatrix));
      const out = now.array, last = out.slice();
      out.fill(0);
      for (let i = 0; i < position.count; i++) {
        const x = xyz[i * 3], y = xyz[i * 3 + 1], z = xyz[i * 3 + 2];
        for (let j = i * 4; j < i * 4 + 4; j++) {
          const w = weight[j];
          if (!w) continue;
          const e = mats[joint[j]].elements;
          out[i * 3] += w * (e[0] * x + e[4] * y + e[8] * z + e[12]);
          out[i * 3 + 1] += w * (e[1] * x + e[5] * y + e[9] * z + e[13]);
          out[i * 3 + 2] += w * (e[2] * x + e[6] * y + e[10] * z + e[14]);
        }
      }
      let far = 0;
      for (let i = 0; i < out.length; i += 3) far = Math.max(far, (out[i] - last[i]) ** 2 + (out[i + 1] - last[i + 1]) ** 2 + (out[i + 2] - last[i + 2]) ** 2);
      moved += Math.sqrt(far);
      if (bvh) {
        bvh.refit();
        wind.refresh();
      } else {
        wind = new Winding(now.array, shape.index.array); // MeshBVH は面の並びを替えるので、先に写す
        bvh = new MeshBVH(shape);
      }
      box.setFromBufferAttribute(now);
    },
  };
}

/** 頭は形が変わらないので、頭から見た向きのまま 1 回だけ作る */
function headOf(root) {
  const xyz = [], index = [], inverse = root.matrixWorld.clone().invert(), walk = (o) => {
    if (SOCKETS.includes(o.name) || o.name === 'socket_face') return;
    if (o.isMesh) {
      const base = xyz.length / 3, to = new THREE.Matrix4().multiplyMatrices(inverse, o.matrixWorld);
      for (let i = 0; i < o.geometry.attributes.position.count; i++) xyz.push(...o.getVertexPosition(i, p).applyMatrix4(to).toArray());
      for (const i of o.geometry.index.array) index.push(base + i);
    }
    o.children.forEach(walk);
  };
  walk(root);
  const shape = new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(xyz, 3)).setIndex(index);
  const wind = new Winding(shape.attributes.position.array, shape.index.array);
  return { moved: 0, wind, bvh: new MeshBVH(shape), box: new THREE.Box3().setFromBufferAttribute(shape.attributes.position) };
}

/**
 * 組と頭の、すべての組み合わせを測る。
 * rows は { set, part, on(body か動物), clip, kind(hit か fit), mm, at(秒) }。worst は、部品と kind ごとに最も深い場面
 */
export async function clipping(v, sets, kinds, clips) {
  const { pal } = v, rows = [], worst = [], body = bodyOf(pal), heads = {};
  const still = () => { // 基本の姿勢。尻尾の揺れも、始めに戻す
    v.play('');
    v.mixer.setTime(0);
    v.tail.joints.forEach((j) => { j.node.quaternion.copy(j.rest); j.yaw = j.pitch = j.vy = j.vp = 0; });
    v.tail.phase = 0;
    v.scene.updateMatrixWorld(true);
  };
  v.gear.forEach((_, i) => v.show(i, true));
  const seat = pal.getObjectByName('socket_head');
  const root = () => seat.children.find((o) => o.getObjectByName('socket_head_top'));
  still();
  for (const kind of kinds) {
    await v.setAnimal(kind);
    if (v.animal !== kind) throw new Error(`頭を替えられない: ${kind}`);
    v.scene.updateMatrixWorld(true);
    heads[kind] = headOf(root());
  }
  for (const set of sets) {
    await v.setGear(set);
    if (v.gearSet !== set) throw new Error(`装備を替えられない: ${set}`);
    still();
    body.refresh();
    const nodes = [];
    pal.traverse((o) => nodes.push(o));
    const parts = v.gear.map((g, i) => {
      const lumps = dots(g.scene), count = lumps.reduce((n, x) => n + x.local.length, 0);
      // バイザーとヘッドセットは頭に固定なので、頭とは測らない
      return { name: GEAR_SETS[set].parts[i][0], lumps, count, on: ['body', ...(i < 2 ? [] : kinds)].map((on) => ({ on, base: new Float32Array(count), worn: new Uint8Array(count), least: null, free: lumps.map(() => null), seen: lumps.map(() => null), hit: { top: 0 }, fit: { top: 0 } })) };
    });
    /** 今の姿勢で、体か頭の中にある点の深さを読む。cut なら、これまでの最も深い値を超えない点を飛ばす */
    const each = (use, cut = false, only = null) => {
      const inverse = root().matrixWorld.clone().invert(), world = new THREE.Vector3(), local = new THREE.Vector3(), middle = new THREE.Vector3();
      for (const part of parts) for (const target of part.on) {
        if (only && only !== target) continue;
        const own = target.on === 'body', shape = own ? body : heads[target.on];
        let first = 0;
        for (const [n, { node, local: list, middle: home, reach }] of part.lumps.entries()) {
          const start = first;
          first += list.length;
          middle.copy(home).applyMatrix4(node.matrixWorld);
          if (!own) middle.applyMatrix4(inverse);
          if (shape.box.distanceToPoint(middle) > reach) continue;
          const seen = target.free[n]; // 前に外だった固まりは、面までの余裕より動くまで、外のまま
          if (seen && seen.at.distanceTo(middle) + shape.moved - seen.moved < seen.room) continue;
          target.free[n] = null;
          // 固まりの中で、いちばん浅くて済む深さ。前に測った距離に動いた量を足しても届かなければ、測らない
          const least = cut ? Math.min(target.least[n * 2] + target.hit.top, target.least[n * 2 + 1] + target.fit.top) - reach : -1, old = target.seen[n];
          if (cut && old && old.gap + old.at.distanceTo(middle) + shape.moved - old.moved <= least) continue;
          // 面までの距離の半分までなら、中と外は入れ替わらない。固まりが収まるときは、まとめて決める
          const gap = shape.bvh.closestPointToPoint(middle, near).distance;
          target.seen[n] = { at: middle.clone(), moved: shape.moved, gap };
          if (gap <= least) continue;
          const turns = around(shape, middle), whole = gap / 2 > reach && clear(turns);
          if (whole && turns < 0.5) {
            target.free[n] = { at: middle.clone(), moved: shape.moved, room: gap / 2 - reach };
            continue;
          }
          let last = Infinity, lx = 0, ly = 0, lz = 0;
          const known = []; // 判定を終えた点。近い隣の点は、同じ側にある
          for (let i = 0; i < list.length; i++) {
            local.fromArray(list[i]).applyMatrix4(node.matrixWorld);
            world.copy(local);
            if (!own) local.applyMatrix4(inverse);
            const need = target.base[start + i] + (cut ? Math.max(LEAST, target[target.worn[start + i] ? 'fit' : 'hit'].top) : LEAST);
            // 直前の点の距離と、固まりの中心の距離から、この点の距離の上限がわかる
            if (Math.min(last + Math.hypot(local.x - lx, local.y - ly, local.z - lz), gap + local.distanceTo(middle)) <= need) continue;
            const d = shape.bvh.closestPointToPoint(local, near).distance;
            last = d; lx = local.x; ly = local.y; lz = local.z;
            if (d <= need) continue; // 中にあっても、増えていない
            let side = !whole ? known.find((k) => (k.x - local.x) ** 2 + (k.y - local.y) ** 2 + (k.z - local.z) ** 2 < (k.d / 2) ** 2)?.side : true;
            if (side === undefined) {
              const w = around(shape, local);
              side = w > 0.5;
              if (clear(w)) known.push({ x: local.x, y: local.y, z: local.z, d, side });
            }
            if (side) use(part, target, start + i, d, world);
          }
        }
      }
    };
    each((_, target, i, d) => { target.base[i] = d; });
    for (const part of parts) for (const target of part.on) {
      let i = 0;
      for (const { node, local } of part.lumps) for (const xyz of local) {
        p.fromArray(xyz).applyMatrix4(node.matrixWorld);
        if (target.on !== 'body') p.applyMatrix4(m.copy(root().matrixWorld).invert());
        const shape = target.on === 'body' ? body : heads[target.on];
        target.worn[i] = target.base[i] || (shape.box.distanceToPoint(p) < WORN && shape.bvh.closestPointToPoint(p, near, 0, WORN)) ? 1 : 0;
        i++;
      }
    }
    for (const part of parts) for (const target of part.on) { // 固まりごとの、始めの深さの最小。[hit, fit] の順
      let i = 0;
      target.least = part.lumps.flatMap(({ local }) => {
        const low = [Infinity, Infinity];
        for (const end = i + local.length; i < end; i++) low[target.worn[i]] = Math.min(low[target.worn[i]], target.base[i]);
        return low;
      });
    }
    const KINDS = ['hit', 'fit'], all = (use) => { for (const part of parts) for (const target of part.on) for (const kind of KINDS) use(part, target, kind); };
    for (const part of parts) part.worst = { hit: { mm: 0 }, fit: { mm: 0 } };
    for (const clip of clips) {
      still();
      v.play(clip);
      v.tail.sway = [...SWAYS[v.tail.mood]];
      v.mixer.update(0);
      v.tail.reset();
      all((_, target, kind) => { target[kind] = { top: 0, at: 0 }; });
      for (let k = 0; k < FRAMES; k++) {
        v.mixer.update(1 / 60);
        v.tail.update(1 / 60);
        if (k % EVERY) continue;
        v.scene.updateMatrixWorld(true);
        body.refresh();
        const deeper = new Set();
        each((part, target, i, d) => {
          const own = target[target.worn[i] ? 'fit' : 'hit'];
          own.top = d - target.base[i];
          own.at = k / 60;
          deeper.add(own);
        }, true);
        if (deeper.size) all((part, target, kind) => {
          const mm = target[kind].top * 1000;
          if (deeper.has(target[kind]) && mm > part.worst[kind].mm) part.worst[kind] = { set, kind, part: part.name, target, on: target.on, clip, mm, at: k / 60, dots: [], pose: nodes.map((o) => [o, o.position.clone(), o.quaternion.clone()]) };
        });
      }
      all((part, target, kind) => rows.push({ set, part: part.name, on: target.on, clip, kind, mm: +(target[kind].top * 1000).toFixed(1), at: +target[kind].at.toFixed(2) }));
    }
    for (const part of parts) for (const kind of KINDS) {
      const w = part.worst[kind];
      if (!w.mm) continue;
      strike(w.pose); // 最も深い姿勢に戻し、画像に付ける点を全部測る
      v.scene.updateMatrixWorld(true);
      body.refresh();
      each((_, target, i, d, world) => { if ((target.worn[i] ? 'fit' : 'hit') === kind) w.dots.push(world.x, world.y, world.z, d - target.base[i]); }, false, w.target);
      worst.push(w);
    }
    still();
  }
  return { rows, worst };
}

const strike = (pose) => { for (const [o, at, turn] of pose) if (o.parent) { o.position.copy(at); o.quaternion.copy(turn); } };

/** 部品ごとに最も深い場面を、2 つの角度で撮る。赤い点が、増えた分の深い所 */
export async function drawWorst(v, worst, set, canvas, send) {
  const S = 420, own = worst.filter((w) => w.set === set && w.mm >= 5), [sheet, g] = canvas(S * Math.max(1, own.length), S * 2);
  g.fillStyle = '#dcdddd';
  g.fillRect(0, 0, sheet.width, sheet.height);
  g.font = '18px sans-serif';
  v.renderer.setSize(S, S, false);
  await v.setGear(set);
  for (const [i, w] of own.entries()) {
    const label = `${w.part} ${w.kind} ${w.mm.toFixed(0)} mm`;
    {
      await v.setAnimal(w.on === 'body' ? 'cat' : w.on);
      v.play('');
      strike(w.pose);
      const deep = [], mid = new THREE.Vector3();
      let top = 0;
      for (let j = 0; j < w.dots.length; j += 4) {
        deep.push(...w.dots.slice(j, j + 3));
        if (w.dots[j + 3] > top) { top = w.dots[j + 3]; mid.fromArray(w.dots, j); }
      }
      const red = new THREE.Points(new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(deep, 3)), new THREE.PointsMaterial({ color: '#ff0033', size: 5, sizeAttenuation: false, depthTest: false }));
      red.renderOrder = 99;
      v.scene.add(red);
      const hips = v.pal.getObjectByName('hips').getWorldPosition(new THREE.Vector3()), out = Math.atan2(mid.x - hips.x, mid.z - hips.z);
      [-0.6, 0.6].forEach((side, r) => {
        const c = new THREE.PerspectiveCamera(24, 1, 0.1, 20), a = out + side;
        c.position.set(mid.x + Math.sin(a) * 2.6, mid.y + 0.7, mid.z + Math.cos(a) * 2.6);
        c.lookAt(mid);
        v.renderer.render(v.scene, c);
        g.drawImage(v.renderer.domElement, i * S, r * S);
      });
      v.scene.remove(red);
    }
    g.fillStyle = 'rgba(255,255,255,.8)';
    g.fillRect(i * S, 0, S, 56);
    g.fillStyle = '#111';
    g.fillText(label, i * S + 8, 24);
    g.fillText(`${w.on} ${w.clip} ${w.at.toFixed(2)} 秒`, i * S + 8, 48);
  }
  v.play('');
  v.mixer.setTime(0);
  await send(`${set}_clip`, sheet);
}
