// 配色。GLB は白い素体の 1 組だけを使い、色は実行時に替える。
// 動物ごとに 4 つの配色を持ち、1 つの配色は下の TOKENS の名前だけで書く。残りの材質の色は、ここから計算する。
import * as THREE from 'three';

/** 配色に書く名前と、色を塗る材質。skin と primary は、in-pals の colors と同じ名前 */
export const TOKENS = {
  skin: { label: '体', material: 'mat_skin' },
  primary: { label: '腹と耳の内側', material: 'mat_primary' },
  nose: { label: '鼻', material: 'mat_nose' }, // 立体の鼻を持つ頭だけ
  accent: { label: '角とたてがみ', material: 'mat_accent' }, // 角か毛を持つ頭だけ
  outfit: { label: '装備の外板', material: 'mat_outfit_primary' },
  trim: { label: '装備の縁', material: 'mat_outfit_accent' },
  glow: { label: '光', material: 'mat_emissive' },
  signal: { label: '差し色の光', material: 'mat_emissive_amber' },
};
export const VARIANTS = [['vinyl', 'ソフビ'], ['natural', '動物の色'], ['stealth', '黒'], ['pastel', 'パステル']];

/** GLB に入っている色。計算で決める色は、[元の名前, 元の配色での色] で書き、元の色との差を保つ */
export const MATERIALS = {
  mat_skin: '#f3f2f1', mat_primary: '#e0dfde', mat_nose: '#1c1b1c', mat_accent: '#d8d5d0',
  mat_outfit_primary: '#dfe2e6', mat_outfit_accent: '#4c5058',
  mat_outfit_ash: ['trim', '#74777c'], mat_outfit_slate: ['trim', '#7b838f'], mat_outfit_steel: ['trim', '#b3b9c1'],
  mat_emissive: '#58d3e2', mat_emissive_amber: '#ffb84a',
  mat_emissive_edge: ['glow', '#8ff1f8'], mat_emissive_tube: ['glow', '#4fb9c9'], mat_emissive_holo: ['glow', '#7feaf5'],
};
const SPILL = '#38d3e6'; // 頬、首、手へ落ちる光
/** 配色で変えない材質。画面の地の色と、顔の絵 */
export const FIXED = ['mat_visor_screen', 'mat_face_decal'];
export const SLOTS = Object.keys(MATERIALS);

const BASE = Object.fromEntries(Object.entries(TOKENS).map(([name, { material }]) => [name, MATERIALS[material]]));
const PALETTES = {
  cat: {
    vinyl: {},
    natural: { skin: '#e59a54', primary: '#faf3e8', glow: '#4ce8b8', signal: '#ff7a45' },
    stealth: { skin: '#2b2e36', primary: '#4a4f5c', outfit: '#23262e', glow: '#00f0ff', signal: '#ff3366' },
    pastel: { skin: '#c8c2e8', primary: '#f4f2fa', outfit: '#ffffff', glow: '#ff6bb5', signal: '#7ce8ff' },
  },
  fox: {
    vinyl: { skin: '#f2f4f7', primary: '#dce3ec', nose: '#3a404a' },
    natural: { skin: '#df6e32', primary: '#f7f1e8', nose: '#262120', outfit: '#2d323b', glow: '#ffb84a', signal: '#58d3e2' },
    stealth: { skin: '#25272e', primary: '#c8cdd6', nose: '#15161a', outfit: '#1f2229', glow: '#ff3b5c' },
    pastel: { skin: '#f6c89f', primary: '#fff9f2', nose: '#5c4338', outfit: '#f2f4f8', glow: '#7af0c4', signal: '#ff9e7d' },
  },
  dog: {
    vinyl: { primary: '#d9dde3', nose: '#2e323b', glow: '#4ca6ff' },
    natural: { skin: '#d9b382', primary: '#faf5ed', nose: '#362925', glow: '#52e896' },
    stealth: { skin: '#2e2b29', primary: '#b87a4b', nose: '#171514', outfit: '#262930', glow: '#ffa62b', signal: '#ff3b5c' },
    pastel: { skin: '#a8c6e8', primary: '#f2f7fc', nose: '#38485c', outfit: '#ffffff', glow: '#ffe047', signal: '#58d3e2' },
  },
  rabbit: {
    vinyl: { skin: '#f5f4f7', primary: '#f2c6d2', outfit: '#eaecef', glow: '#ff6b9d', signal: '#58d3e2' },
    natural: { skin: '#b89b82', primary: '#f5efea', glow: '#ffe066', signal: '#ff884d' },
    stealth: { skin: '#282630', primary: '#5e546e', outfit: '#201e26', glow: '#b967ff', signal: '#00f0ff' },
    pastel: { skin: '#b8efe0', primary: '#f2fcf9', outfit: '#ffffff', glow: '#4ce8ff', signal: '#ff7eb6' },
  },
  bear: {
    vinyl: { primary: '#e2e0dd', nose: '#2f3238' },
    natural: { skin: '#7a5238', primary: '#dec5a8', nose: '#241914', glow: '#ffb84a', signal: '#4ce8ff' },
    stealth: { skin: '#24272d', primary: '#454a54', nose: '#111317', outfit: '#1e2127', glow: '#3ce8a0' },
    pastel: { skin: '#f5c6d6', primary: '#fff5f8', nose: '#5e3a47', outfit: '#ffffff', glow: '#4ce8ff', signal: '#ffe066' },
  },
  mouse: {
    vinyl: { skin: '#f4f4f6', primary: '#f0d5dc', nose: '#e08a9e' },
    natural: { skin: '#9e9fa6', primary: '#f2ece9', nose: '#d98b9a', glow: '#ffe047', signal: '#ff7a33' },
    stealth: { skin: '#2a2d34', primary: '#5a5f6d', nose: '#ff4d79', outfit: '#22252c', glow: '#ff3366', signal: '#00f0ff' },
    pastel: { skin: '#fce3b4', primary: '#fffdf7', nose: '#e8909c', outfit: '#ffffff', glow: '#52f2a8' },
  },
  sheep: {
    vinyl: { skin: '#eceae4', primary: '#ffffff', accent: '#c8c2b6' },
    natural: { skin: '#3a3532', primary: '#f7f4eb', accent: '#b89f7d', glow: '#ffb84a', signal: '#4ce8b8' },
    stealth: { skin: '#22242a', primary: '#3d424d', accent: '#17191e', outfit: '#1b1e24', glow: '#a855f7', signal: '#00f0ff' },
    pastel: { skin: '#fff5f7', primary: '#ffd6e5', accent: '#e6c8ef', outfit: '#ffffff', signal: '#ff7eb6' },
  },
  deer: {
    vinyl: { primary: '#e4e2df', accent: '#c9c6c1' },
    natural: { skin: '#b87b4b', primary: '#faf2e6', accent: '#e6d7c3', outfit: '#2d323b', glow: '#3ce8a0' },
    stealth: { skin: '#262930', primary: '#474d59', accent: '#d4af37', outfit: '#1f2228', glow: '#00f5d4', signal: '#ff3b5c' },
    pastel: { skin: '#e6c9b8', primary: '#fff9f5', accent: '#fff0f5', outfit: '#ffffff', glow: '#7af0c4', signal: '#ff99c8' },
  },
  dragon: {
    vinyl: { skin: '#f2f4f3', primary: '#dde5e2', accent: '#dde5e2', glow: '#4ce8ff' },
    natural: { skin: '#3d7a68', primary: '#e8f2da', accent: '#e8f2da', outfit: '#2d323b', glow: '#72efdd', signal: '#ff9f1c' },
    stealth: { skin: '#212027', primary: '#4a2e3b', accent: '#4a2e3b', outfit: '#1a1920', glow: '#ff2a55' },
    pastel: { skin: '#bde0fe', primary: '#faf8ff', accent: '#faf8ff', outfit: '#ffffff', glow: '#cdb4db', signal: '#ffafcc' },
  },
  lion: {
    vinyl: { primary: '#e2dfdc' },
    natural: { skin: '#e6b566', primary: '#fdf6e7', accent: '#8c4a27', outfit: '#2d323b', glow: '#ffb84a', signal: '#4ce8ff' },
    stealth: { skin: '#2c2a29', primary: '#4d4946', accent: '#181716', outfit: '#202228', glow: '#ff5400', signal: '#00f0ff' },
    pastel: { skin: '#ffe5a5', primary: '#fffdf7', accent: '#ffb5a7', outfit: '#ffffff', glow: '#4ce8ff', signal: '#ffe066' },
  },
  pig: {
    vinyl: { skin: '#f5f3f4', primary: '#fadce4', nose: '#f2bac9' },
    natural: { skin: '#f4b8c4', primary: '#fff0f3', nose: '#e58b9e', glow: '#4ce8b8' },
    stealth: { skin: '#2b2628', primary: '#52464a', nose: '#d96b84', outfit: '#1f2229', glow: '#ff3366', signal: '#00f0ff' },
    pastel: { skin: '#ffe0e9', primary: '#ffffff', nose: '#ffa6c1', outfit: '#ffffff', glow: '#7ce8ff', signal: '#ffe066' },
  },
  monkey: {
    vinyl: { primary: '#e2e0dd' },
    natural: { skin: '#8c583a', primary: '#f2d5b8', outfit: '#2d323b', glow: '#ffb84a', signal: '#52e896' },
    stealth: { skin: '#262528', primary: '#59555e', outfit: '#1c1e24', glow: '#00f5d4', signal: '#ff3b5c' },
    pastel: { skin: '#f7c59f', primary: '#fff8f0', outfit: '#ffffff', glow: '#4ce8ff', signal: '#ff7eb6' },
  },
};
export const ANIMALS = Object.keys(PALETTES);
/** 配色 1 つを、すべての名前がそろった形で返す。書いていない名前は、白い素体の色になる */
export const paletteOf = (animal, variant) => {
  if (!PALETTES[animal]?.[variant]) throw new Error(`配色がない: ${animal} ${variant}`);
  return { ...BASE, ...PALETTES[animal][variant] };
};

const hsl = (color) => new THREE.Color(color).getHSL({}, THREE.SRGBColorSpace);
/** 元の配色での from と to の色の差を、別の色にも当てる */
function follow(color, from, to) {
  const [a, b, c] = [hsl(from), hsl(to), hsl(color)], clamp = THREE.MathUtils.clamp;
  const s = c.s < 0.02 ? 0 : clamp(c.s + b.s - a.s, 0, 1); // 色味の無い色には、色味を足さない
  return new THREE.Color().setHSL((c.h + b.h - a.h + 1) % 1, s, clamp(c.l + b.l - a.l, 0, 1), THREE.SRGBColorSpace);
}
/** 明るさの比(WCAG)。1 から 21 */
export function contrast(a, b) {
  const [x, y] = [a, b].map((c) => { const { r, g, b: blue } = new THREE.Color(c); return 0.2126 * r + 0.7152 * g + 0.0722 * blue + 0.05; });
  return Math.max(x, y) / Math.min(x, y);
}

const inkOn = (color) => (contrast('#000000', color) >= contrast(LIGHT_INK, color) ? '#000000' : LIGHT_INK);

/** 配色から、すべての材質の色と、目、照り返し、顔の線の色を決める */
export function resolve(palette) {
  const colors = {};
  for (const [name, rule] of Object.entries(MATERIALS)) {
    if (Array.isArray(rule)) colors[name] = follow(palette[rule[0]], BASE[rule[0]], rule[1]);
    else colors[name] = new THREE.Color(palette[Object.keys(TOKENS).find((t) => TOKENS[t].material === name)]);
  }
  const eye = (name) => {
    const color = colors[name].clone().multiplyScalar(1.13);
    return { eye: color, core: new THREE.Color(...color.toArray().map((v) => Math.min(0.98, v + 0.35))) };
  };
  return {
    colors, eyes: { glow: eye('mat_emissive'), signal: eye('mat_emissive_amber') }, // 画面の目の、点の色と、中心の明るい色
    spill: follow(palette.glow, BASE.glow, SPILL),
    // 顔の線は、載る面との明るさの比が大きいほうを選ぶ。inkOnPrimary は、クマの口元やサルの顔のように、腹と同じ色の面に載る線
    ink: inkOn(palette.skin), inkOnPrimary: inkOn(palette.primary),
  };
}
export const LIGHT_INK = '#eef0f4';
