// KayKit の骨に、丸い「肉」をかぶせた裸の体。球とカプセルをなめらかに溶かして 1 枚の面にする
export const smooth = (a, b, x) => {
  const t = Math.min(1, Math.max(0, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
};

/** 骨の列に沿って重みを配る。joints は [骨の名前, 次の骨へ移る位置] の順 */
function chain(joints, value, blend) {
  const w = {};
  let rest = 1;
  joints.forEach(([name, edge], i) => {
    const next = i < joints.length - 1 ? smooth(edge - blend, edge + blend, value) : 0;
    w[name] = rest * (1 - next);
    rest *= next;
  });
  return Object.entries(w).filter(([, v]) => v > 0.001).sort((a, b) => b[1] - a[1]).slice(0, 4);
}

const STEP = 0.028;
const FROM = [-1.05, -0.12, -0.52], TO = [1.05, 1.42, 0.56];

const ellipsoid = (c, r) => (p) => (Math.hypot((p[0] - c[0]) / r[0], (p[1] - c[1]) / r[1], (p[2] - c[2]) / r[2]) - 1) * Math.min(...r);
const capsule = (a, b, ra, rb) => (p) => {
  const ab = b.map((v, i) => v - a[i]), ap = p.map((v, i) => v - a[i]);
  const t = Math.min(1, Math.max(0, ap.reduce((s, v, i) => s + v * ab[i], 0) / ab.reduce((s, v) => s + v * v, 0)));
  return Math.hypot(...ap.map((v, i) => v - ab[i] * t)) - (ra + (rb - ra) * t);
};
/** なめらかな和。k が大きいほど、つなぎ目が丸くなる */
const blend = (a, b, k) => {
  const h = Math.max(0, k - Math.abs(a - b)) / k;
  return Math.min(a, b) - h * h * k * 0.25;
};

const belly = ellipsoid([0, 0.66, 0.025], [0.40, 0.40, 0.35]);
const bust = ellipsoid([0, 1.00, 0], [0.30, 0.32, 0.27]);
const torso = (p) => blend(belly(p), bust(p), 0.22);
const limbs = [1, -1].flatMap((s) => {
  const hand = ellipsoid([s * 0.80, 1.10, 0.01], [0.135, 0.125, 0.13]);
  const arm = capsule([s * 0.24, 1.07, 0], [s * 0.74, 1.11, 0], 0.135, 0.095);
  const leg = capsule([s * 0.17, 0.46, 0], [s * 0.185, 0.14, 0], 0.175, 0.13);
  const foot = ellipsoid([s * 0.19, 0.09, 0.045], [0.145, 0.095, 0.19]);
  return [
    { side: s, kind: 'arm', k: 0.09, sdf: (p) => blend(arm(p), hand(p), 0.07) },
    { side: s, kind: 'leg', k: 0.13, sdf: (p) => blend(leg(p), foot(p), 0.09) },
  ];
});
// 手足は胴とだけ溶かす。左右の脚どうしは、水かきができないようにつなげない
const body = (p) => {
  const t = torso(p);
  return Math.min(...limbs.map((l) => blend(t, l.sdf(p), l.k)));
};

/** 面を作る(surface nets) */
function mesh() {
  const size = [0, 1, 2].map((i) => Math.ceil((TO[i] - FROM[i]) / STEP) + 1);
  const [nx, ny, nz] = size;
  const at = (x, y, z) => x + nx * (y + ny * z);
  const point = (x, y, z) => [FROM[0] + x * STEP, FROM[1] + y * STEP, FROM[2] + z * STEP];
  const field = new Float32Array(nx * ny * nz);
  for (let z = 0; z < nz; z++) for (let y = 0; y < ny; y++) for (let x = 0; x < nx; x++) field[at(x, y, z)] = body(point(x, y, z));

  const positions = [], cell = new Int32Array(nx * ny * nz).fill(-1);
  const corners = Array.from({ length: 8 }, (_, i) => [i & 1, (i >> 1) & 1, (i >> 2) & 1]);
  const edges = corners.flatMap((a, i) => [1, 2, 4].filter((bit) => !(i & bit)).map((bit) => [a, corners[i | bit]]));
  for (let z = 0; z < nz - 1; z++) for (let y = 0; y < ny - 1; y++) for (let x = 0; x < nx - 1; x++) {
    const sum = [0, 0, 0];
    let count = 0;
    for (const [a, b] of edges) {
      const va = field[at(x + a[0], y + a[1], z + a[2])], vb = field[at(x + b[0], y + b[1], z + b[2])];
      if (va < 0 === vb < 0) continue;
      const t = va / (va - vb);
      for (let k = 0; k < 3; k++) sum[k] += a[k] + (b[k] - a[k]) * t;
      count++;
    }
    if (!count) continue;
    cell[at(x, y, z)] = positions.length;
    positions.push(point(x + sum[0] / count, y + sum[1] / count, z + sum[2] / count));
  }

  const normals = positions.map((p) => {
    const n = [0, 1, 2].map((k) => {
      const a = [...p], b = [...p];
      a[k] += 0.004;
      b[k] -= 0.004;
      return body(a) - body(b);
    });
    const length = Math.hypot(...n) || 1;
    return n.map((v) => v / length);
  });

  const index = [];
  const triangle = (a, b, c) => {
    const u = positions[b].map((v, i) => v - positions[a][i]), w = positions[c].map((v, i) => v - positions[a][i]);
    const face = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]];
    const out = face.reduce((s, v, i) => s + v * (normals[a][i] + normals[b][i] + normals[c][i]), 0);
    index.push(a, ...(out < 0 ? [c, b] : [b, c]));
  };
  for (let z = 1; z < nz - 1; z++) for (let y = 1; y < ny - 1; y++) for (let x = 1; x < nx - 1; x++) {
    for (let axis = 0; axis < 3; axis++) {
      const next = [x, y, z];
      next[axis]++;
      if (field[at(x, y, z)] < 0 === field[at(...next)] < 0) continue;
      const u = (axis + 1) % 3, v = (axis + 2) % 3;
      const quad = [[1, 1], [0, 1], [0, 0], [1, 0]].map(([du, dv]) => {
        const c = [x, y, z];
        c[u] -= du;
        c[v] -= dv;
        return cell[at(...c)];
      });
      if (quad.includes(-1)) continue;
      triangle(quad[0], quad[1], quad[2]);
      triangle(quad[0], quad[2], quad[3]);
    }
  }
  return { positions, normals, index };
}

/** 骨の重み。近い部位ほど強くして、隣の点とならす */
function weigh(positions, index) {
  let weights = positions.map((p) => {
    const groups = [{ d: torso(p), bones: chain([['hips', 0.52], ['spine', 0.9], ['chest', 9]], p[1], 0.16) }];
    for (const { side, kind, sdf } of limbs) {
      const s = side > 0 ? 'l' : 'r';
      const bones = kind === 'arm'
        ? chain([[`upperarm.${s}`, 0.45], [`lowerarm.${s}`, 0.71], [`wrist.${s}`, 9]], p[0] * side, 0.09)
        : chain([[`upperleg.${s}`, -0.29], [`lowerleg.${s}`, -0.15], [`foot.${s}`, 9]], -p[1], 0.06);
      // 腕は肩より内側、脚は腰より上で、胴にゆずる
      const inside = kind === 'arm' ? 1 - smooth(0.2, 0.4, p[0] * side) : smooth(0.3, 0.55, p[1]);
      groups.push({ d: sdf(p) + inside * 0.12, bones });
    }
    const nearest = Math.min(...groups.map((g) => g.d));
    const out = {};
    for (const g of groups) {
      const share = Math.exp(-(g.d - nearest) / 0.035);
      for (const [bone, w] of g.bones) out[bone] = (out[bone] ?? 0) + w * share;
    }
    const total = Object.values(out).reduce((s, v) => s + v, 0);
    for (const bone in out) out[bone] /= total;
    return out;
  });
  const near = positions.map(() => new Set());
  for (let i = 0; i < index.length; i += 3) {
    for (let k = 0; k < 3; k++) {
      near[index[i + k]].add(index[i + ((k + 1) % 3)]).add(index[i + ((k + 2) % 3)]);
    }
  }
  for (let pass = 0; pass < 6; pass++) {
    weights = weights.map((own, v) => {
      const out = {};
      for (const [bone, w] of Object.entries(own)) out[bone] = w * 0.5;
      for (const n of near[v]) for (const [bone, w] of Object.entries(weights[n])) out[bone] = (out[bone] ?? 0) + (w * 0.5) / near[v].size;
      return out;
    });
  }
  return weights.map((w) => Object.entries(w).sort((a, b) => b[1] - a[1]).slice(0, 4));
}

let cached;
/** 面と重み。座標と骨の名前は KayKit のもの(変換は build.mjs) */
export function shape() {
  if (!cached) {
    const data = mesh();
    cached = { ...data, lists: weigh(data.positions, data.index) };
  }
  return cached;
}
