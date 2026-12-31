// Cyberkemono の表示。体のソケットに頭と装備を付け、動き、目、尻尾を毎フレーム進める。
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { GEAR_SETS, SOCKETS } from './gear-sets.js';
import { glowOf, mergePart, sharedMaterial } from './merge.js';
import { paletteOf, resolve, SLOTS } from './palette.js';
import { PrintFace } from './print-face.js';
import { TailMotion } from './tail-motion.js';
import { FACES, VisorEyes } from './visor-eyes.js';

export { FACES, GEAR_SETS };

export const ANIMALS = [['cat', 'ネコ'], ['fox', 'キツネ'], ['dog', 'イヌ'], ['rabbit', 'ウサギ'], ['bear', 'クマ'], ['mouse', 'ネズミ'], ['sheep', 'ヒツジ'], ['deer', 'シカ'], ['dragon', 'ドラゴン'], ['lion', 'ライオン'], ['pig', 'ブタ'], ['monkey', 'サル']];
/** 動き、表示名、目の表情、尻尾の気分 */
export const MOTIONS = [
  ['idle', '待機', 'idle', 'calm'], ['walk', '歩く', 'idle', 'calm'], ['run', '走る', 'angry', 'alert'], ['cheer', '喜ぶ', 'happy', 'happy'],
  ['jump', '跳ぶ', 'surprised', 'alert'], ['sit', '座る', 'sleepy', 'sleepy'], ['spin', '回る', 'dizzy', 'happy'], ['', 'Tポーズ', 'happy', 'calm'],
];

const DARK = new THREE.Color(0, 0, 0), RIGHT = new THREE.Vector3(1, 0, 0);
/** 頭だけの高さ。ソケットに付けた装備は入れない */
function heightOf(head) {
  const box = new THREE.Box3(), walk = (o) => {
    if (SOCKETS.includes(o.name)) return;
    if (o.isMesh) box.union(new THREE.Box3().setFromBufferAttribute(o.geometry.attributes.position).applyMatrix4(o.matrixWorld));
    o.children.forEach(walk);
  };
  head.updateWorldMatrix(true, true);
  walk(head);
  return box.max.y - head.getWorldPosition(new THREE.Vector3()).y;
}
const HALO = 0.83; // 頭の上に浮く物を、そのままの高さで置ける頭の高さ(首の付け根から、m)

export async function createViewer(box, modelsUrl) {
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.toneMapping = THREE.NeutralToneMapping;
  box.append(renderer.domElement);
  const scene = new THREE.Scene();
  scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.03).texture;
  scene.environmentIntensity = 0.54;
  const sun = new THREE.DirectionalLight('#fffaf4', 0.8);
  sun.position.set(-2.2, 4.2, 3.4);
  const rim = new THREE.DirectionalLight('#f4f7fa', 1.05);
  rim.position.set(2.5, 2, -3.5);
  scene.add(sun, rim);

  const camera = new THREE.PerspectiveCamera(26, 1, 0.1, 50);
  camera.position.set(1.75, 1.35, 4.6);
  const controls = new OrbitControls(camera, renderer.domElement);
  Object.assign(controls, { enableDamping: true, enablePan: false, enableZoom: false, minPolarAngle: 0.5, maxPolarAngle: 1.75 });
  controls.target.set(0, 0.82, 0);

  const data = await (await fetch(modelsUrl)).json();
  const loader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
  const load = (id) => loader.parseAsync(Uint8Array.from(atob(data[id]), (c) => c.charCodeAt(0)).buffer, '');
  const [body, head, print, ...gear] = await Promise.all(['body_cyber_cat_01', 'head_cyber_cat_01', 'face_print_cat_01', ...GEAR_SETS.neo.parts.map(([id]) => id)].map(load));
  const inks = SLOTS.map(() => new THREE.Color()), coat = sharedMaterial(inks);
  for (const part of [body, ...gear]) mergePart(part.scene, coat); // 60 回だった描画が 13 回になる
  const pal = body.scene;
  scene.add(pal);
  pal.getObjectByName('socket_head').add(head.scene);
  pal.getObjectByName('socket_face').add(print.scene);
  SOCKETS.forEach((at, i) => pal.getObjectByName(at).add(gear[i].scene));
  const clear = (root) => root.traverse((o) => { o.frustumCulled = false; if (o.material?.transparent) o.material.depthWrite = false; });
  clear(pal);
  // 光が肌に落ちる、淡い照り返し
  const spills = [];
  for (const [i, x, y, z, power] of [[1, 0.52, -0.38, 0.05, 0.05], [1, -0.52, -0.38, 0.05, 0.05], [4, 0, 0.12, 0, 0.05]]) {
    const l = new THREE.PointLight('#38d3e6', power, 0.6, 1.6);
    l.position.set(x, y, z);
    gear[i].scene.add(l);
    spills.push([i, l]);
  }
  // 足元の影
  const c = Object.assign(document.createElement('canvas'), { width: 128, height: 128 }), g = c.getContext('2d');
  const fade = g.createRadialGradient(64, 64, 8, 64, 64, 64);
  fade.addColorStop(0, 'rgba(20,28,38,.42)');
  fade.addColorStop(1, 'rgba(20,28,38,0)');
  g.fillStyle = fade;
  g.fillRect(0, 0, 128, 128);
  const shadow = new THREE.Mesh(new THREE.PlaneGeometry(1.25, 0.95), new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false }));
  shadow.rotation.x = -Math.PI / 2;
  shadow.position.y = 0.001;
  scene.add(shadow);

  const mixer = new THREE.AnimationMixer(pal);
  const eyes = new VisorEyes();
  eyes.attach(gear[0].scene);
  // 頭とプリントは、動物ごとに 1 組。ネコ以外は、選んだときに読む
  const heads = { cat: { head: head.scene, print: print.scene, face: new PrintFace(print.scene, head.scene) } };
  /** 頭の形をヘッドセットに合わせ、合わない耳の箱を隠す */
  const fitHeadset = () => {
    let hide = false;
    heads[kind].head.traverse((o) => {
      hide ||= !!o.userData.hidesEarUnit;
      const i = o.morphTargetDictionary?.headset_fit;
      if (o.isMesh && i !== undefined) o.morphTargetInfluences[i] = gear[1].scene.visible ? 1 : 0;
    });
    const unit = gear[1].scene.getObjectByName('ear_unit'); // まとめた面では、節を骨として使っている。もとの縮尺は、圧縮で 1 ではない
    if (unit) unit.scale.copy(unit.userData.size ??= unit.scale.clone()).multiplyScalar(hide ? 0 : 1);
    const float = gear[1].scene.getObjectByName('float_unit'); // 頭の上に浮く物は、耳や角の上まで上げる
    if (float) {
      const { head } = heads[kind], top = (head.userData.top ??= heightOf(head));
      float.userData.home ??= float.position.clone();
      float.position.copy(float.userData.home);
      float.position.y += Math.max(0, top - HALO) / float.parent.getWorldScale(new THREE.Vector3()).y;
    }
  };
  /** 手の代わりに付く装備では、手を手首の中へ縮める。装備は、縮めた分を戻して、同じ所に置く */
  const fitHands = () => [4, 5].forEach((i) => {
    const { scene: part } = gear[i], socket = pal.getObjectByName(SOCKETS[i]);
    let instead = false;
    part.traverse((o) => { instead ||= !!o.userData.replacesHand; });
    const s = instead && part.visible ? 0.05 : 1;
    socket.parent.scale.setScalar(s);
    part.scale.setScalar(1 / s);
    part.userData.fist = socket.position.clone().multiplyScalar(1 / s - 1);
    part.position.copy(part.userData.fist);
  });
  const chest = pal.getObjectByName('chest'), turnOf = new THREE.Quaternion(), armOf = new THREE.Quaternion(), along = new THREE.Vector3();
  /** 横へ張り出す手首の装備は、腕を真横から動かすにつれて、腕輪ごと腕のまわりに回り、外へ傾く。2 つの角度(度)は、部品の swivel に書く */
  const swivel = () => [4, 5].forEach((i) => {
    const { scene: part } = gear[i], full = (part.userData.way ??= (() => { let a = [0, 0]; part.traverse((o) => { a = o.userData.swivel ?? a; }); return a; })());
    if (!full.some(Boolean)) return;
    chest.getWorldQuaternion(turnOf).invert().multiply(pal.getObjectByName(SOCKETS[i]).getWorldQuaternion(armOf));
    const down = THREE.MathUtils.radToDeg(along.set(1, 0, 0).applyQuaternion(turnOf).angleTo(RIGHT)); // 腕を真横へ伸ばした姿勢からの角度
    const [roll, out, up = 0] = full.map((a) => THREE.MathUtils.degToRad(a) * THREE.MathUtils.smoothstep(down, 8, 40));
    part.rotation.set(roll, out, up, 'ZYX');
  });
  let kind = 'cat';
  print.scene.visible = false; // バイザーを付けている間は、プリントを隠す
  async function headOf(id) {
    if (heads[id]) return heads[id];
    const more = await (await fetch(modelsUrl.replace('models.json', `head_${id}.json`))).json(), open = async (name) => (await loader.parseAsync(Uint8Array.from(atob(more[name]), (c) => c.charCodeAt(0)).buffer, '')).scene;
    const [h, p] = await Promise.all([open(`head_cyber_${id}_01`), open(`face_print_${id}_01`)]);
    p.traverse((o) => { if (o.isMesh) o.material = heads.cat.face.mesh.material.clone(); }); // 絵は、どの頭も同じ 1 枚を使う
    for (const x of [h, p]) x.traverse((o) => { o.frustumCulled = false; });
    return (heads[id] ??= { head: h, print: p, face: new PrintFace(p, h) });
  }
  let tail = new TailMotion(gear[3].scene), set = 'neo';
  const sets = { neo: [...gear] };
  async function setOf(id) {
    if (sets[id]) return sets[id];
    const more = await (await fetch(modelsUrl.replace('models.json', `gear_${id}.json`))).json();
    const made = await Promise.all(GEAR_SETS[id].parts.map(([name]) => loader.parseAsync(Uint8Array.from(atob(more[name]), (c) => c.charCodeAt(0)).buffer, '')));
    if (sets[id]) return sets[id];
    for (const { scene: part } of made) {
      mergePart(part, coat);
      clear(part);
    }
    eyes.attach(made[0].scene);
    return (sets[id] = made);
  }
  // 分解、面の線、骨
  const homes = [head.scene, ...gear.map((g) => g.scene)];
  const APART = [[0, 0.30, 0], [0, 0.02, 0.55], [0, 0.42, 0], [0, 0.05, -0.55], [0, -0.05, -0.45], [0.34, 0.10, 0], [-0.34, 0.10, 0]];
  const bones = new THREE.SkeletonHelper(pal);
  Object.assign(bones.material, { linewidth: 2, depthTest: false });
  bones.visible = false;
  scene.add(bones);
  const lines = [], ink = new THREE.MeshBasicMaterial({ name: 'ink', color: '#2b4a63', wireframe: true, transparent: true, opacity: 0.55, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 });
  /** まとめていない面(頭、鼻、ホログラム)と、まとめた面、目、照り返し、顔の線に、同じ配色を塗る */
  const paint = () => {
    const { colors, eyes: tint, spill, ink: line, inkOnPrimary } = resolve(viewer.colors);
    SLOTS.forEach((name, i) => inks[i].copy(colors[name]));
    for (const root of [pal, heads[kind].head]) root.traverse((o) => {
      const m = o.material, color = colors[m?.name];
      if (!color) return;
      const glow = (m.userData.glow ??= glowOf(m)); // 発光の強さは、塗る前に 1 回だけ読む
      m.color.copy(color);
      m.emissive.copy(color).multiplyScalar(glow);
      m.emissiveIntensity = 1;
    });
    (GEAR_SETS[set].eyes ?? []).forEach((name, i) => {
      eyes.eye.value[i].copy(tint[name]?.eye ?? DARK);
      eyes.core.value[i].copy(tint[name]?.core ?? DARK);
    });
    for (const [, l] of spills) l.color.copy(spill);
    viewer.face.setInk(line, inkOnPrimary, colors.mat_nose);
  };
  let apart = 0, action, idle = 0, now = '';
  const viewer = {
    renderer, scene, camera, controls, pal, eyes, face: heads.cat.face, gear, mixer, paused: false,
    variant: 'vinyl', colors: paletteOf('cat', 'vinyl'),
    /** 配色を替える。名前(vinyl、natural、stealth、pastel)か、一部の色({ skin: '#...' })を渡す */
    setPalette(next) {
      if (typeof next === 'string') {
        viewer.colors = { ...paletteOf(kind, next), ...(next === 'vinyl' ? GEAR_SETS[set].colors : {}) };
        viewer.variant = next;
      } else {
        viewer.colors = { ...viewer.colors, ...next };
        viewer.variant = null; // 手で選んだ色は、動物を替えても残す
      }
      paint();
      viewer.oncolor?.(viewer.colors, viewer.variant);
    },
    play(id) {
      now = id;
      const [, , mood, sway] = MOTIONS.find((m) => m[0] === id);
      viewer.mood = mood;
      if (!viewer.fixed) viewer.express(mood, false);
      tail.mood = sway;
      idle = 0;
      const next = id ? mixer.clipAction(THREE.AnimationClip.findByName(body.animations, id)) : null;
      if (!next) mixer.stopAllAction();
      else {
        next.reset().play();
        if (action && action !== next) next.crossFadeFrom(action, 0.25);
      }
      action = next;
    },
    get animal() { return kind; },
    get tail() { return tail; },
    get gearSet() { return set; },
    /** 装備の組を替える。体も頭も、そのまま使う */
    async setGear(id) {
      viewer.wantGear = id;
      const next = await setOf(id);
      if (viewer.wantGear !== id || id === set) return;
      const wired = viewer.wired, boned = bones.visible;
      viewer.wire(false);
      viewer.bones(false);
      lines.length = 0;
      SOCKETS.forEach((at, i) => {
        const last = gear[i].scene;
        last.removeFromParent();
        gear[i] = next[i];
        gear[i].scene.visible = last.visible;
        pal.getObjectByName(at).add(gear[i].scene);
        homes[i + 1] = gear[i].scene;
      });
      for (const [i, l] of spills) gear[i].scene.add(l);
      const { mood } = tail;
      tail = new TailMotion(gear[3].scene);
      tail.mood = mood;
      set = id;
      fitHeadset();
      fitHands();
      viewer.setPalette(viewer.variant ?? {});
      if (wired) viewer.wire(true);
      if (boned) viewer.bones(true);
    },
    /** 頭を、別の動物に替える */
    async setAnimal(id) {
      viewer.want = id;
      const next = await headOf(id), last = heads[kind];
      if (viewer.want !== id || id === kind) return;
      const wired = viewer.wired, boned = bones.visible;
      viewer.wire(false);
      viewer.bones(false);
      lines.length = 0;
      last.head.removeFromParent();
      last.print.removeFromParent();
      next.head.position.copy(last.head.position);
      pal.getObjectByName('socket_head').add(next.head);
      pal.getObjectByName('socket_face').add(next.print);
      SOCKETS.forEach((at, i) => next.head.getObjectByName(at)?.add(gear[i].scene)); // バイザーとヘッドセットは、頭のソケットに付く
      next.print.visible = next.face.on = last.face.on;
      next.face.mood = last.face.mood;
      next.face.show(last.face.mood);
      homes[0] = next.head;
      viewer.face = next.face;
      kind = id;
      fitHeadset();
      viewer.setPalette(viewer.variant ?? {});
      if (wired) viewer.wire(true);
      if (boned) viewer.bones(true);
    },
    /** 表情を選ぶ。keep なら、動きを替えてもそのままにする */
    express(name, keep = true) {
      viewer.fixed = keep;
      eyes.setMood(name);
      viewer.face.setMood(name);
      viewer.onface?.(name);
    },
    show(i, on) {
      gear[i].scene.visible = on;
      if (i === 0) heads[kind].print.visible = viewer.face.on = !on;
      if (i === 1) fitHeadset();
      if (i > 3) fitHands();
    },
    apart: false,
    wire(on) {
      viewer.wired = on;
      if (!lines.length) pal.traverse((o) => { if (o.isMesh && o.material.name !== 'mat_face_decal') lines.push([o, o.clone(false)]); });
      for (const [o, line] of lines) { // 同じ形をもう 1 つ重ね、暗い線だけを描く
        line.material = ink;
        line.position.set(0, 0, 0);
        line.quaternion.identity();
        line.scale.setScalar(1);
        if (on) o.add(line);
        else o.remove(line);
      }
    },
    bones(on) {
      bones.visible = on;
      pal.traverse((o) => { if (o.isMesh && o.material !== ink && o.material.name !== 'mat_face_decal') Object.assign(o.material, { transparent: on || o.material.name === 'mat_emissive_holo', opacity: o.material.name === 'mat_emissive_holo' ? 0.26 : on ? 0.35 : 1, needsUpdate: true }); });
    },
    /** 体の動きと、それに付いて動く装備(尻尾、腕のまわりに回る物)だけを進める */
    move(dt) {
      mixer.update(dt);
      swivel();
      tail.update(dt);
    },
    step(dt) {
      viewer.time = (viewer.time ?? 0) + dt;
      if (now === 'idle' && !viewer.fixed && (idle += dt) > (eyes.mood === 'idle' ? 4.5 : 1.8)) { // 待機中は、ときどき表情を変える
        idle = 0;
        viewer.express(eyes.mood === 'idle' ? ['happy', 'wink', 'love'][Math.floor(Math.random() * 3)] : 'idle', false);
      }
      if (Math.abs(apart - (viewer.apart ? 1 : 0)) > 0.0005) {
        apart += ((viewer.apart ? 1 : 0) - apart) * Math.min(1, dt * 6);
        homes.forEach((o, i) => { o.position.fromArray(APART[i]).multiplyScalar(apart * o.scale.x); if (o.userData.fist) o.position.add(o.userData.fist); });
        controls.target.y = 0.82 + 0.24 * apart; // 広がった部品が画面に入るまで引く
        camera.zoom = 1 - 0.36 * apart;
        camera.updateProjectionMatrix();
      }
      viewer.move(dt);
      eyes.update(dt, viewer.time);
      viewer.face.update(dt, viewer.time);
      const hips = pal.getObjectByName('hips');
      if (hips) shadow.position.set(hips.position.x, 0.001, hips.position.z);
    },
    /** 三面図と同じ画角の 1 枚。元の絵と同じ 2000x1125、1 m = 467 px */
    drawSheet() {
      renderer.autoClear = false;
      renderer.clear();
      for (const [x, deg] of [[405, 0], [1005, 90], [1595, 180]]) {
        const r = THREE.MathUtils.degToRad(deg), w = 1000 / 467, h = 562.5 / 467, cam = new THREE.OrthographicCamera(-w, w, h, -h, 0.1, 20);
        cam.position.set(Math.sin(r) * 8, (972 - 562.5) / 467, Math.cos(r) * 8);
        cam.lookAt(0, cam.position.y, 0);
        cam.translateX((1000 - x) / 467);
        renderer.clearDepth();
        renderer.render(scene, cam);
      }
      renderer.autoClear = true;
    },
    draw() { renderer.render(scene, viewer.sheet ?? camera); },
  };
  const fit = () => {
    const { clientWidth: w, clientHeight: h } = box;
    if (!w || !h) return;
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.fov = Math.max(26, 26 * Math.min(1.9, 0.74 / camera.aspect));
    camera.updateProjectionMatrix();
  };
  new ResizeObserver(fit).observe(box);
  fit();
  box.addEventListener('pointermove', (ev) => {
    if (ev.pointerType === 'touch') return;
    const r = box.getBoundingClientRect(), turn = controls.getAzimuthalAngle();
    eyes.pointer = Math.abs(turn) > 1.2 ? null : [THREE.MathUtils.clamp((ev.clientX - r.left) / r.width * 2 - 1 - 0, -1, 1), THREE.MathUtils.clamp(1 - (ev.clientY - r.top) / r.height * 2, -1, 1)];
  });
  box.addEventListener('pointerleave', () => { eyes.pointer = null; });
  const timer = new THREE.Timer();
  let seen = true;
  new IntersectionObserver(([x]) => { seen = x.isIntersecting; }).observe(box);
  renderer.setAnimationLoop(() => {
    timer.update();
    if (!seen) return;
    if (!viewer.paused) viewer.step(Math.min(timer.getDelta(), 0.1));
    controls.update();
    viewer.draw();
  });
  viewer.setPalette('vinyl');
  viewer.play('idle');
  return viewer;
}
