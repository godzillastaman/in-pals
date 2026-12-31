// 検査用の画像を描き、scripts/cyber.mjs へ送る。cyber.html#report?cat,dog で動く
import * as THREE from 'three';
import { VARIANTS } from './palette.js';
import { FACES } from './visor-eyes.js';

const CLIPS = ['idle', 'walk', 'run', 'cheer', 'jump', 'sit', 'spin'];
const at = new THREE.Vector3();
/** 面の、いちばん低い点の高さ(m)。先に scene.updateMatrixWorld() を呼ぶ */
function lowest(mesh) {
  let y = Infinity;
  for (let i = 0; i < mesh.geometry.attributes.position.count; i++) y = Math.min(y, mesh.getVertexPosition(i, at).applyMatrix4(mesh.matrixWorld).y);
  return y;
}

const canvas = (w, h) => {
  const o = Object.assign(document.createElement('canvas'), { width: w, height: h });
  return [o, o.getContext('2d')];
};
const send = async (name, o) => fetch(`/report/${name}`, { method: 'POST', body: await new Promise((done) => o.toBlob(done)) });

/** 動き 7 種を、通しで進める。1 秒 60 コマで 4 秒。画像は 8 コマずつ、いちばん低い点は 2 コマごとに測る */
async function motions(v, kind, low) {
  const S = 300, [sheet, g] = canvas(S * 8, S * CLIPS.length), c = new THREE.PerspectiveCamera(27, 1, 0.1, 20);
  g.fillStyle = '#dcdddd';
  g.fillRect(0, 0, S * 8, S * CLIPS.length);
  v.renderer.setSize(S, S, false);
  v.gear.forEach((_, i) => v.show(i, true));
  c.position.set(3.4, 1.1, 3.4);
  c.lookAt(0, 0.86, 0);
  v.fixed = false; // 表情を、動きに合わせて変える
  const meshes = {};
  v.pal.traverse((o) => { if (o.isSkinnedMesh) meshes[o.skeleton.bones.some((b) => b.name === 'hips') ? '体' : '尻尾'] = o; });
  for (const [r, clip] of CLIPS.entries()) {
    v.play(''); // 前の動きと混ぜない
    v.play(clip);
    const floor = {};
    for (let k = 0; k < 240; k++) {
      v.eyes.nextBlink = 99;
      v.step(1 / 60);
      if (low && k % 2 === 0) {
        v.scene.updateMatrixWorld(true);
        for (const [name, mesh] of Object.entries(meshes)) floor[name] = Math.min(floor[name] ?? 9, lowest(mesh));
      }
      if (k % 30 === 29) {
        v.renderer.render(v.scene, c);
        g.drawImage(v.renderer.domElement, ((k / 30) | 0) * S, r * S);
      }
    }
    if (low) low[clip] = floor;
  }
  await send(`${kind}_motion`, sheet);
}

/** 4 つの配色。左から、全装備の前と後ろ、素体、頭の後ろ、素顔 2 つ */
async function palettes(v, kind) {
  const S = 420, SHOTS = [[25, true, 'happy'], [150, true, 'happy'], [25, false, 'idle'], [205, false, 'idle', true], [0, false, 'idle', true], [35, false, 'love', true]];
  const [sheet, g] = canvas(S * SHOTS.length, S * VARIANTS.length);
  g.fillStyle = '#dcdddd';
  g.fillRect(0, 0, sheet.width, sheet.height);
  v.renderer.setSize(S, S, false);
  v.tail.joints.forEach((j) => j.node.quaternion.copy(j.rest));
  for (const [r, [variant]] of VARIANTS.entries()) {
    v.setPalette(variant);
    for (const [i, [deg, full, mood, near]] of SHOTS.entries()) {
      v.gear.forEach((_, n) => v.show(n, full));
      v.express(mood);
      for (let k = 0; k < 90; k++) { v.eyes.nextBlink = v.face.next = 99; v.eyes.update(1 / 60, 0); v.face.update(1 / 60, 0); }
      const t = deg * Math.PI / 180, y = near ? 1.34 : 0.93, c = new THREE.PerspectiveCamera(near ? 15 : 22.5, 1, 0.1, 20);
      c.position.set(Math.sin(t) * 5, y + 0.1, Math.cos(t) * 5);
      c.lookAt(0, y, 0);
      v.renderer.render(v.scene, c);
      g.drawImage(v.renderer.domElement, i * S, r * S);
    }
  }
  v.setPalette('vinyl');
  await send(`${kind}_palettes`, sheet);
}

export async function report(v, kinds) {
  const low = {};
  v.renderer.setAnimationLoop(null);
  v.play('');
  v.eyes.pointer = [0, 0];
  v.renderer.setPixelRatio(1);
  const settle = () => {
    v.express('happy');
    for (let k = 0; k < 90; k++) { v.eyes.nextBlink = v.face.next = 99; v.eyes.update(1 / 60, 0); v.face.update(1 / 60, 0); v.mixer.update(1 / 60); }
  };
  for (const kind of kinds) {
    await v.setAnimal(kind);
    if (v.animal !== kind) throw new Error(`頭を替えられない: ${kind}`);
    // 三面図と同じ構図。背景を透明のままにして、輪郭を正確に測れるようにする
    v.gear.forEach((_, i) => v.show(i, false));
    settle();
    v.face.mesh.visible = false;
    v.renderer.setSize(2000, 1125, false);
    v.drawSheet();
    const [bare, b] = canvas(2000, 1125);
    b.drawImage(v.renderer.domElement, 0, 0);
    await send(`${kind}_bare`, bare);
    v.face.mesh.visible = true;
    v.gear.forEach((_, i) => v.show(i, true)); // 資料に載せる、全装備の同じ構図。尻尾は基本の姿勢
    v.tail.joints.forEach((j) => j.node.quaternion.copy(j.rest));
    settle();
    v.drawSheet();
    b.clearRect(0, 0, 2000, 1125);
    b.drawImage(v.renderer.domElement, 0, 0);
    await send(`${kind}_gear`, bare);
    // 上は全装備、下はヘッドセットだけ。めり込みを 5 つの角度で見る
    const S = 500, [around, g] = canvas(S * 5, S * 2), c = new THREE.PerspectiveCamera(15.5, 1, 0.1, 20);
    g.fillStyle = '#dcdddd';
    g.fillRect(0, 0, S * 5, S * 2);
    v.renderer.setSize(S, S, false);
    [true, false].forEach((full, r) => {
      v.gear.forEach((_, i) => v.show(i, full || i === 1));
      settle();
      [0, 40, 90, 140, 180].forEach((deg, i) => {
        const t = deg * Math.PI / 180;
        c.position.set(Math.sin(t) * 5, 1.4, Math.cos(t) * 5);
        c.lookAt(0, 1.33, 0);
        v.renderer.render(v.scene, c);
        g.drawImage(v.renderer.domElement, i * S, r * S);
      });
    });
    await send(`${kind}_around`, around);
    // 表情 16 種。上の 2 行は正面、下の 2 行は斜め 35 度
    const F = 300, [sheet, f] = canvas(F * 8, F * 4);
    f.fillStyle = '#dcdddd';
    f.fillRect(0, 0, F * 8, F * 4);
    v.renderer.setSize(F, F, false);
    v.gear.forEach((_, i) => v.show(i, false));
    c.fov = 13.5;
    c.updateProjectionMatrix();
    FACES.forEach((name, i) => {
      v.express(name);
      for (let k = 0; k < 40; k++) { v.face.next = 99; v.face.update(1 / 60, 0); }
      v.face.show(name); // 話す表情は動き続けるので、選んだ絵に戻す
      [0, 35].forEach((deg, r) => {
        const t = deg * Math.PI / 180;
        c.position.set(Math.sin(t) * 5, 1.33, Math.cos(t) * 5);
        c.lookAt(0, 1.3, 0);
        v.renderer.render(v.scene, c);
        f.drawImage(v.renderer.domElement, (i % 8) * F, (r * 2 + (i >> 3)) * F);
      });
    });
    await send(`${kind}_faces`, sheet);
    v.play('');
    v.mixer.setTime(0);
    await palettes(v, kind);
    await motions(v, kind, kind === kinds[0] ? low : null); // 体と尻尾は、どの動物も共通なので、測るのは 1 回
    v.play('');
    v.mixer.setTime(0);
  }
  return low;
}
