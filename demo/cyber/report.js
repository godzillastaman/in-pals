// 検査用の画像を描き、scripts/cyber.mjs へ送る。cyber.html#report?cat,dog で動く
import * as THREE from 'three';
import { FACES } from './visor-eyes.js';

const canvas = (w, h) => {
  const o = Object.assign(document.createElement('canvas'), { width: w, height: h });
  return [o, o.getContext('2d')];
};
const send = async (name, o) => fetch(`/report/${name}`, { method: 'POST', body: await new Promise((done) => o.toBlob(done)) });

export async function report(v, kinds) {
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
    c.fov = 11;
    c.updateProjectionMatrix();
    FACES.forEach((name, i) => {
      v.express(name);
      for (let k = 0; k < 40; k++) { v.face.next = 99; v.face.update(1 / 60, 0); }
      v.face.show(name); // 話す表情は動き続けるので、選んだ絵に戻す
      [0, 35].forEach((deg, r) => {
        const t = deg * Math.PI / 180;
        c.position.set(Math.sin(t) * 5, 1.25, Math.cos(t) * 5);
        c.lookAt(0, 1.22, 0);
        v.renderer.render(v.scene, c);
        f.drawImage(v.renderer.domElement, (i % 8) * F, (r * 2 + (i >> 3)) * F);
      });
    });
    await send(`${kind}_faces`, sheet);
  }
}
