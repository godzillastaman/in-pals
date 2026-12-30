// お腹の当て布。体の面を楕円で切り抜き、縁を丸く盛り上げる。座標は KayKit のもの
import { smooth } from './chubby-body.mjs';

const CENTER_Y = 0.66, RX = 0.235, RY = 0.255;
/** 負なら当て布の内側 */
const outside = (p) => (p[2] > 0.08 ? Math.hypot(p[0] / RX, (p[1] - CENTER_Y) / RY) - 1 : 1);

const mix = (a, b, t) => {
  const weights = {};
  for (const [bone, w] of a.w) weights[bone] = (weights[bone] ?? 0) + w * (1 - t);
  for (const [bone, w] of b.w) weights[bone] = (weights[bone] ?? 0) + w * t;
  const n = a.n.map((v, i) => v + (b.n[i] - v) * t);
  const length = Math.hypot(...n);
  return {
    p: a.p.map((v, i) => v + (b.p[i] - v) * t),
    n: n.map((v) => v / length),
    w: Object.entries(weights).sort((x, y) => y[1] - x[1]).slice(0, 4),
  };
};

export function belly({ positions, normals, index, lists }) {
  const vertex = (i) => ({ p: positions[i], n: normals[i], w: lists[i] });
  // 楕円の線で三角形を切る
  let triangles = [];
  for (let t = 0; t < index.length; t += 3) {
    const corners = index.slice(t, t + 3).map(vertex);
    const polygon = [];
    corners.forEach((a, k) => {
      const b = corners[(k + 1) % 3];
      const fa = outside(a.p), fb = outside(b.p);
      if (fa <= 0) polygon.push(a);
      if (fa <= 0 !== fb <= 0) polygon.push(mix(a, b, fa / (fa - fb)));
    });
    for (let k = 1; k + 1 < polygon.length; k++) triangles.push([polygon[0], polygon[k], polygon[k + 1]]);
  }
  // 縁の丸みが出るように、面を細かくする
  for (let pass = 0; pass < 1; pass++) {
    triangles = triangles.flatMap(([a, b, c]) => {
      const ab = mix(a, b, 0.5), bc = mix(b, c, 0.5), ca = mix(c, a, 0.5);
      return [[a, ab, ca], [ab, b, bc], [ca, bc, c], [ab, bc, ca]];
    });
  }
  const seen = new Map();
  const out = { positions: [], normals: [], index: [], lists: [] };
  for (const corner of triangles.flat()) {
    const key = corner.p.map((v) => v.toFixed(4)).join();
    if (!seen.has(key)) {
      seen.set(key, out.positions.length);
      const lift = 0.002 + 0.014 * Math.sqrt(smooth(0, 0.3, -outside(corner.p)));
      out.positions.push(corner.p.map((v, i) => v + corner.n[i] * lift));
      out.normals.push(corner.n);
      out.lists.push(corner.w);
    }
    out.index.push(seen.get(key));
  }
  // 盛り上げた後の形から、法線を作り直す
  const normal = out.positions.map(() => [0, 0, 0]);
  for (let t = 0; t < out.index.length; t += 3) {
    const [a, b, c] = out.index.slice(t, t + 3);
    const u = out.positions[b].map((v, i) => v - out.positions[a][i]), w = out.positions[c].map((v, i) => v - out.positions[a][i]);
    const face = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]];
    for (const i of [a, b, c]) face.forEach((v, k) => (normal[i][k] += v));
  }
  out.normals = normal.map((n) => {
    const length = Math.hypot(...n) || 1;
    return n.map((v) => v / length);
  });
  return out;
}
