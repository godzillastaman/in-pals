// 尻尾の動き。関節ごとにばねを持ち、先の節ほど柔らかく、遅れてついてくる。
// 自分で揺れる動きと、体が動いたときの遅れを足す。関節は tail_01〜tail_04。
// 標準と長さの違う尻尾は、tail_04 の extras に、先端の位置(tip)と、節の中心を床から上に保つ高さ(floor)を持つ。
// 始めから上へ巻いている尻尾は、持ち上げると頭に当たるので、持ち上げる量の倍率(lift。負なら外へ開く)と、頭の側へ曲げてよい角度(bend)も持つ。
import * as THREE from 'three';

const LIMIT = 0.62;
const FLOOR = 0.046; // 節の太さの分。節の中心を、床(高さ 0)からこれだけ上に保つ
const TIP = new THREE.Vector3(-0.117, 0.017, -0.101); // 最後の関節から先端まで
const q = new THREE.Quaternion(), dq = new THREE.Quaternion(), e = new THREE.Euler(0, 0, 0, 'YXZ');
const at = new THREE.Vector3(), v = new THREE.Vector3(), push = new THREE.Vector3();
const from = new THREE.Vector3(), way = new THREE.Vector3(), goal = new THREE.Vector3(), back = new THREE.Vector3(), turn = new THREE.Quaternion(), above = new THREE.Quaternion();

/** 気分ごとの揺れ。横の幅、縦の幅、速さ、上げ具合 */
export const SWAYS = {
  calm: [0.20, 0.07, 1.7, 0.0],
  happy: [0.34, 0.10, 5.2, 0.16],
  alert: [0.07, 0.05, 2.6, 0.26],
  sleepy: [0.09, 0.03, 0.9, -0.06],
};

export class TailMotion {
  constructor(root) {
    this.root = root;
    this.joints = [1, 2, 3, 4].map((i) => {
      const node = root.getObjectByName(`tail_0${i}`);
      return { node, rest: node.quaternion.clone(), yaw: 0, pitch: 0, vy: 0, vp: 0 };
    });
    const { tip, floor, lift, bend } = this.joints[3].node.userData;
    this.lift = lift ?? 1;
    this.bend = bend ?? LIMIT;
    this.tip = tip ? new THREE.Vector3(...tip) : TIP;
    this.floor = floor ?? FLOOR;
    this.sway = [...SWAYS.calm];
    this.phase = 0;
    this.mood = 'calm';
    this.reset();
  }

  /** 瞬間移動のあとに呼ぶ */
  reset() {
    this.root.updateWorldMatrix(true, false);
    this.q = this.root.getWorldQuaternion(new THREE.Quaternion());
    this.at = this.root.getWorldPosition(new THREE.Vector3());
    this.v = new THREE.Vector3();
  }

  update(dt) {
    if (dt <= 0) return;
    dt = Math.min(dt, 1 / 20);
    SWAYS[this.mood].forEach((x, i) => { this.sway[i] += (x - this.sway[i]) * Math.min(1, dt * 2.5); });
    const [wide, high, speed, lift] = this.sway;
    this.phase += speed * dt;

    // 付け根が動いた分を、尻尾から見た向きで求める
    this.root.updateWorldMatrix(true, false);
    this.root.getWorldQuaternion(q);
    this.root.getWorldPosition(at);
    dq.copy(q).invert().multiply(this.q); // 前の姿勢へ戻る回転 = 取り残される分
    e.setFromQuaternion(dq);
    v.copy(at).sub(this.at).divideScalar(dt);
    push.copy(v).sub(this.v).applyQuaternion(dq.copy(q).invert()).clampLength(0, 1.2);
    this.q.copy(q);
    this.at.copy(at);
    this.v.copy(v);

    this.joints.forEach((j, i) => {
      const t = i / 3;
      const k = 74 - 40 * t, c = 9.5 - 4.2 * t; // 先ほど柔らかい
      const wave = this.phase - i * 0.78;
      const yaw = Math.sin(wave) * wide * (0.55 + 0.6 * t) + Math.sin(wave * 0.37 + 1) * wide * 0.25;
      const pitch = Math.sin(wave * 0.61 + 0.7) * high * (0.6 + t) + lift * this.lift * (1 - 0.35 * t);
      j.yaw += e.y * (0.42 - 0.10 * i);
      j.pitch += e.x * (0.42 - 0.10 * i);
      j.vy += (yaw - j.yaw) * k * dt - j.vy * c * dt + push.x * 0.55;
      j.vp += (pitch - j.pitch) * k * dt - j.vp * c * dt + push.y * 0.55;
      j.yaw = THREE.MathUtils.clamp(j.yaw + j.vy * dt, -LIMIT, LIMIT);
      j.pitch = THREE.MathUtils.clamp(j.pitch + j.vp * dt, -LIMIT, this.bend);
      j.node.quaternion.copy(j.rest).multiply(dq.setFromEuler(e2.set(j.pitch, j.yaw, 0)));
    });
    this.rest();
  }

  /** 床より下へ向かう節を、付け根の側から順に寝かせる。座ると腰が後ろへ倒れ、尻尾が真下を向くため */
  rest() {
    back.set(0, 1, -1).applyQuaternion(q); // 立っても座っても、水平の向きは体の後ろになる
    back.setY(0).normalize();
    this.joints.forEach(({ node }, i) => {
      node.updateWorldMatrix(!i, true);
      from.setFromMatrixPosition(node.matrixWorld);
      const next = this.joints[i + 1]?.node;
      way.copy(next ? goal.setFromMatrixPosition(next.matrixWorld) : goal.copy(this.tip).applyMatrix4(node.matrixWorld)).sub(from);
      const long = way.length(), y = Math.min(0.9, (this.floor - from.y) / long);
      way.divideScalar(long);
      if (way.y >= y) return;
      goal.copy(way).setY(0).addScaledVector(back, Math.min(1, (y - way.y) * 1.5)); // 深く沈むほど、後ろへ向ける
      goal.normalize().multiplyScalar(Math.sqrt(1 - y * y)).setY(y);
      node.parent.getWorldQuaternion(above);
      turn.setFromUnitVectors(way, goal).multiply(above).premultiply(above.invert());
      node.quaternion.premultiply(turn);
      node.updateWorldMatrix(false, true);
    });
  }
}
const e2 = new THREE.Euler(0, 0, 0, 'YXZ');
