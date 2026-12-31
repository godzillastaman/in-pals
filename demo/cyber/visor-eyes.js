// バイザーの目。64x17 個の点の明るさを毎フレーム計算し、シェーダーは点を描くだけにする。
// 表情は輪郭までの距離に直して混ぜるので、丸い目からハートへも、間の形を通って変わる。
import * as THREE from 'three';
import { DOTS, LIVE, TRAITS } from './visor-faces.js';

const COLS = 64, ROWS = 17, BOX = 19, MID = 9, EYE = 14; // EYE: 顔の中心から目の中心までのマス数
export const FACES = Object.keys(TRAITS);

const HEAD = /* glsl */ `
uniform sampler2D uDots;
uniform vec3 uEye[2], uCore[2]; // 左右の、点の色と、中心の明るい色
vec3 visorEyes(vec2 uv) {
  const float STEP = .014; // 点の間隔(m)
  vec2 m = vec2((uv.x - .5) * .92, (1. - uv.y) * .35 + 1.0325 - 1.207) / STEP + vec2(32., 8.5);
  vec2 cell = floor(m), d = m - cell - .5;
  float w = fwidth(m.y) * .8 + .02, lit = 0., halo = 0.;
  for (int j = -2; j <= 2; j++) for (int i = -2; i <= 2; i++) {
    ivec2 c = ivec2(cell) + ivec2(i, j);
    if (c.x < 0 || c.y < 0 || c.x > 63 || c.y > 16) continue;
    float v = texelFetch(uDots, c, 0).r;
    vec2 q = d - vec2(float(i), float(j));
    halo += v * exp(-dot(q, q) * .55);
    if (i == 0 && j == 0) lit = v;
  }
  int side = uv.x > .5 ? 1 : 0;
  vec3 eye = uEye[side], core = uCore[side];
  float edge = smoothstep(.46, .42, abs(uv.x - .5) * .92);
  float r = mix(.16, .47, smoothstep(0., .7, lit)), len = length(d);
  float disc = smoothstep(r + w, r - w, len);
  vec3 dot_ = mix(eye, core, smoothstep(.42, .0, len) * lit) * (lit * 1.08 + .012);
  return (dot_ * disc + eye * halo * .035) * edge;
}`;

/** 行き過ぎてから戻るばね */
class Spring {
  constructor(value, stiffness, damping) { Object.assign(this, { value, target: value, speed: 0, stiffness, damping }); }
  step(dt) {
    this.speed += ((this.target - this.value) * this.stiffness - this.speed * this.damping) * dt;
    this.value += this.speed * dt;
    return this.value;
  }
}
const mix = (a, b, t) => a + (b - a) * t, clamp = (x) => Math.max(0, Math.min(1, x));
const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };

/** 点の並びと、輪郭までの距離(内側が負)を、マスの表にする。y は上が正 */
function prepare(name, side) {
  const lit = new Float32Array(BOX * BOX), far = new Float32Array(BOX * BOX);
  if (LIVE[name]) {
    for (let j = 0; j < BOX; j++) for (let i = 0; i < BOX; i++) lit[j * BOX + i] = LIVE[name]((i - MID) * (side ? 1 : -1), j - MID, 0);
  } else {
    const rows = DOTS[name].map((r) => r[side]), h = rows.length, w = rows[0].length;
    rows.forEach((row, j) => [...row].forEach((c, i) => { lit[(MID + Math.floor(h / 2) - j) * BOX + MID - Math.floor(w / 2) + i] = c === '#' ? 1 : c === '+' ? 0.3 : 0; }));
  }
  for (let j = 0; j < BOX; j++) for (let i = 0; i < BOX; i++) {
    const on = lit[j * BOX + i] > 0.4;
    let best = 99;
    for (let v = 0; v < BOX; v++) for (let u = 0; u < BOX; u++) if ((lit[v * BOX + u] > 0.4) !== on) best = Math.min(best, Math.hypot(u - i, v - j));
    far[j * BOX + i] = on ? 0.5 - best : best - 0.5;
  }
  return { lit, far };
}
/** 表を、マスの途中の位置でも読む */
function read(map, x, y, out) {
  x += MID; y += MID;
  const i = Math.floor(x), j = Math.floor(y), u = x - i, v = y - j;
  const at = (a, b) => (a < 0 || b < 0 || a >= BOX || b >= BOX ? out : map[b * BOX + a]);
  return mix(mix(at(i, j), at(i + 1, j), u), mix(at(i, j + 1), at(i + 1, j + 1), u), v);
}
const noise = (n) => { const s = Math.sin(n * 127.1) * 43758.5453; return s - Math.floor(s); };

export class VisorEyes {
  constructor() {
    this.maps = Object.fromEntries(FACES.map((n) => [n, [prepare(n, 0), prepare(n, 1)]]));
    this.dots = new Float32Array(COLS * ROWS);
    this.bytes = new Uint8Array(COLS * ROWS);
    this.texture = new THREE.DataTexture(this.bytes, COLS, ROWS, THREE.RedFormat);
    this.texture.unpackAlignment = 1;
    this.eye = { value: [new THREE.Color(), new THREE.Color()] };
    this.core = { value: [new THREE.Color(), new THREE.Color()] };
    this.mood = this.from = 'idle';
    this.morph = 1;
    this.look = [new Spring(0, 260, 25), new Spring(0, 260, 25)];
    this.pop = new Spring(1, 230, 13); // 表情が変わるときの、伸び縮み
    this.pointer = null; // 見る相手。[-1..1, -1..1]。無ければ、あちこちを見る
    this.blink = 0;
    this.nextBlink = 1.6;
    this.nextGlance = 0.6;
    this.age = 0;
  }

  /** バイザーの画面に、動く目を映す */
  attach(root) {
    root.traverse((o) => {
      if (o.material?.name !== 'mat_visor_screen') return;
      const m = (o.material = o.material.clone());
      m.emissiveMap = null; // GLB に入れた静止画の目は、動く目に置き換える
      m.emissive.set(0);
      m.defines = { ...m.defines, USE_UV: '' };
      m.onBeforeCompile = (s) => {
        Object.assign(s.uniforms, { uDots: { value: this.texture }, uEye: this.eye, uCore: this.core });
        s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\n${HEAD}`).replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance += visorEyes(vUv);')
          .replace('#include <aomap_fragment>', '#include <aomap_fragment>\nreflectedLight.directSpecular *= .06; reflectedLight.indirectSpecular *= .5;'); // 照明の映り込みが目より目立たないようにする
      };
    });
  }

  setMood(name) {
    if (!TRAITS[name] || name === this.mood) return;
    this.from = this.mood;
    this.mood = name;
    this.morph = 0;
    this.age = 0;
    this.pop.speed += 3.2;
  }

  /** 1 つの表情の、その場所の明るさと距離 */
  sample(name, side, x, y, time) {
    const map = this.maps[name][side];
    if (LIVE[name]) return [LIVE[name](side ? x : -x, y, time), read(map.far, x, y, 4)];
    return [read(map.lit, x, y, 0), read(map.far, x, y, 4)];
  }

  update(dt, time) {
    dt = Math.min(dt, 1 / 20);
    this.age += dt;
    const trait = TRAITS[this.mood];
    // まばたき。閉じるのは速く、開くのはゆっくり。ときどき 2 回続ける
    if ((this.nextBlink -= dt) < 0) {
      this.blink = 1;
      this.nextBlink = Math.random() < 0.22 ? 0.28 : 1.8 + Math.random() * 3.6;
    }
    this.blink = Math.max(0, this.blink - dt * 4.6);
    let lid = trait.blink ? 1 - Math.sin(this.blink ** 1.7 * Math.PI) * 0.86 : 1;
    if (trait.droop) lid *= 1 - 0.30 * smooth(0.55, 1, Math.sin(time * 0.9)); // うとうとする
    // 視線。止まっては、次の所へ素早く移る。止まる所は点の並びに合わせる
    if (this.pointer) [this.look[0].target, this.look[1].target] = [Math.round(this.pointer[0] * 3), Math.round(this.pointer[1] * 2)];
    else if ((this.nextGlance -= dt) < 0) {
      this.nextGlance = 0.6 + Math.random() * 2.2;
      const rest = Math.random() < 0.4;
      this.look[0].target = rest ? 0 : Math.round((Math.random() * 2 - 1) * 3);
      this.look[1].target = rest ? 0 : Math.round((Math.random() * 2 - 1) * 1.4);
      if (!rest && Math.random() < 0.35) this.nextBlink = Math.min(this.nextBlink, 0.05); // 大きく視線を移すときは、まばたきを挟む
    }
    let [gx, gy] = this.look.map((s) => s.step(dt) * trait.look);
    this.pop.target = 1;
    let size = this.pop.step(dt);
    if (trait.beat) size *= 1 + 0.13 * Math.max(0, Math.sin(time * 7)) ** 3 + 0.07 * Math.max(0, Math.sin(time * 7 - 1.1)) ** 3; // 鼓動
    if (trait.bob) gy += Math.round(Math.max(0, Math.sin(time * 5)) * 0.8);
    if (trait.tremble) gx += 0.22 * Math.sin(time * 23) * smooth(0.2, 0.9, Math.sin(time * 1.3));
    this.morph = Math.min(1, this.morph + dt / 0.34);
    const t = smooth(0, 1, this.morph), beat = Math.floor(time * 11);
    for (let j = 0; j < ROWS; j++) for (let i = 0; i < COLS; i++) {
      const side = i < COLS / 2 ? 0 : 1, k = j * COLS + i;
      let x = i + 0.5 - 32 - (side ? EYE + 0.5 : -EYE - 0.5) - gx, y = j - 8 - gy;
      if (trait.glitch && (trait.glitch === 2 || side === 1) && noise(beat * 3.7 + j) > (trait.glitch === 2 ? 0.93 : 0.72)) x += Math.round((noise(beat + j * 9.1) - 0.5) * 5); // 行ごとにずれる
      x /= size;
      y /= size * Math.max(0.1, lid);
      const [lit, far] = this.sample(this.mood, side, x, y, time);
      let goal = lit;
      if (t < 1) {
        const [, old] = this.sample(this.from, side, x, y, time);
        const between = smooth(0.55, -0.35, mix(old, far, clamp(t * 1.25 - noise(k) * 0.25)));
        goal = mix(between, lit, smooth(0.7, 1, t));
      }
      if (trait.glitch && lit > 0.4 && noise(k + beat * 1.3) > 0.94) goal *= 0.25;
      goal *= 0.93 + 0.07 * Math.sin(time * (1.4 + noise(k)) + k);
      const now = this.dots[k];
      this.dots[k] = now + (goal - now) * (1 - Math.exp(-dt * (goal > now ? 46 : 20 + 10 * noise(k + 5)))); // つくのは速く、消えるのは残像を引く
      this.bytes[k] = Math.round(clamp(this.dots[k]) * 255);
    }
    this.texture.needsUpdate = true;
  }
}
