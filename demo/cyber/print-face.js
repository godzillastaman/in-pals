// 素体に貼る顔のプリント。4x4 の画像をずらして 16 の表情を切り替える。変わる前に、まばたきを 1 コマ挟む。
// 口が「ω」でない表情では、頭と板の「mouth_flat」を 1 にして、立体の口の段差を平らにする。
import * as THREE from 'three';
import { FACES } from './visor-eyes.js';

const OMEGA = ['idle', 'blink', 'happy', 'wink']; // 立体の口の段差に重なる表情
const at = (name) => { const i = FACES.indexOf(name); return [(i % 4) / 4, Math.floor(i / 4) / 4]; };

export class PrintFace {
  constructor(root, head) {
    this.molds = [];
    root.traverse((o) => { if (o.material?.name === 'mat_face_decal') this.mesh = o; });
    for (const x of [root, head]) x.traverse((o) => { if (o.morphTargetDictionary && 'mouth_flat' in o.morphTargetDictionary) this.molds.push([o, o.morphTargetDictionary.mouth_flat]); });
    const m = this.mesh.material;
    Object.assign(m, { transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
    m.map.anisotropy = 8;
    // まばたきでは、目だけを「まばたき」のマスから読む。鼻と口は、いまの表情のまま残す
    this.lid = { value: [0, 0] };
    // 絵の線は、縁が暗い紺、内側が黒。暗い体では、縁だけを明るい色(ink)に替える。舌などの色は残す
    this.ink = { value: new THREE.Color(0, 0, 0) };
    this.lip = { value: new THREE.Color(0, 0, 0) }; // 口の線
    // 立体の鼻がある頭では、裏に隠れる鼻の絵を、立体の鼻と同じ色にする。はみ出しても、二重に見えない
    this.nose = { value: new THREE.Vector4(0, 0, 0, 0) };
    // 鼻の絵が要らない頭(ドラゴン)では、鼻の絵を透明にする
    this.bare = { value: 0 };
    head.traverse((o) => { if (o.material?.name === 'mat_nose') this.solid = true; if (o.userData.hidesPrintNose) this.bare.value = 1; this.painted ??= o.userData.paintedFace; });
    m.onBeforeCompile = (shader) => {
      Object.assign(shader.uniforms, { lid: this.lid, ink: this.ink, lip: this.lip, nose: this.nose, bare: this.bare });
      shader.fragmentShader = `uniform vec2 lid;\nuniform vec3 ink;\nuniform vec3 lip;\nuniform vec4 nose;\nuniform float bare;\n${shader.fragmentShader}`.replace('#include <map_fragment>', `
        vec2 cell = fract(vMapUv * 4.0) * 512.0;
        bool mouth = cell.y > 280.0 || (cell.y > 228.0 && abs(cell.x - 256.0) < 44.0);
        vec4 print = textureGrad(map, vMapUv + (mouth ? vec2(0.0) : lid), dFdx(vMapUv), dFdy(vMapUv));
        vec3 seen = pow(print.rgb, vec3(1.0 / 2.2));
        float edge = smoothstep(0.15, 0.85, (seen.b - max(seen.r, seen.g)) / 0.13); // 紺の所が、線の縁
        print.rgb = mix(print.rgb, print.rrr, edge) + (mouth ? lip : ink) * edge;
        if (cell.y > 236.0 && cell.y < 292.0 && abs(cell.x - 256.0) < 46.0) { print.rgb = mix(print.rgb, nose.rgb, nose.a); print.a *= 1.0 - bare; }
        diffuseColor *= print;`);
    };
    this.on = false; // プリントが見えている間だけ、口を平らにする
    this.flat = 0;
    this.mood = 'idle';
    this.hold = 0;
    this.next = 2;
    this.show('idle');
  }

  /** 線の縁の色と、鼻の色(THREE.Color)を替える。onPrimary は、腹と同じ色に塗った面での線の色 */
  setInk(ink, onPrimary, nose) {
    this.ink.value.set(this.painted === 'mask' ? onPrimary : ink);
    this.lip.value.set(this.painted ? onPrimary : ink);
    this.nose.value.set(nose.r, nose.g, nose.b, this.solid ? 1 : 0);
  }

  show(name) {
    this.shown = name;
    this.mesh.material.map.offset.set(...at(name));
    this.lid.value = [0, 0];
  }

  blink(time) {
    this.hold = time;
    if (OMEGA.includes(this.mood)) return this.show('blink');
    this.show(this.mood);
    const [a, b] = at('blink'), [c, d] = at(this.mood);
    this.lid.value = [a - c, b - d];
  }

  setMood(name) {
    if (name === this.mood) return;
    this.mood = name;
    this.blink(0.1);
  }

  update(dt, time) {
    const goal = this.on && !OMEGA.includes(this.shown) ? 1 : 0;
    this.flat += (goal - this.flat) * Math.min(1, dt * 18);
    for (const [o, i] of this.molds) o.morphTargetInfluences[i] = this.flat;
    if (this.hold > 0) {
      if ((this.hold -= dt) <= 0) this.show(this.mood);
      return;
    }
    if (this.mood === 'talk_open' || this.mood === 'talk_half') { // 話す。口の開きを替え続ける
      this.show(Math.sin(time * 17) + Math.sin(time * 11) > 0 ? 'talk_open' : 'talk_half');
      return;
    }
    if (['idle', 'surprised', 'sad', 'angry'].includes(this.mood) && (this.next -= dt) < 0) {
      this.next = 1.8 + Math.random() * 3.4;
      this.blink(0.1);
    }
  }
}
