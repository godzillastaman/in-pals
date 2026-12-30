import { ContactShadows, Environment, Lightformer, OrbitControls, useGLTF } from '@react-three/drei';
import { Canvas, createPortal, useFrame, useThree } from '@react-three/fiber';
import { easing } from 'maath';
import { Suspense, useEffect, useLayoutEffect, useMemo, useRef, useState } from 'react';
import * as THREE from 'three';
import { clone } from 'three/examples/jsm/utils/SkeletonUtils.js';
import { EXPRESSIONS, type AvatarConfig, type Expression } from './avatar-config';
import { mergeMeshes, paint } from './merge';

export interface AvatarProps {
  config: AvatarConfig;
  basePath?: string;
  /** モデルをコードに含める場合の対応表。例: { 'bodies/pal_03': 'data:...' }。ないものは basePath から読む */
  models?: Record<string, string>;
  interactive?: 'none' | 'look-at-cursor' | 'orbit';
  /** 体に入っている動きの名前。idle, walk, run, cheer, jump, sit, spin */
  motion?: string;
  /** 板の顔と、表情を映すバイザーの表情。立体の顔には使わない */
  expression?: Expression;
  className?: string;
  onClick?: () => void;
}

const MAX_TURN = 0.4;

// トゥーンの 3 階調
const toonSteps = new THREE.DataTexture(new Uint8Array([90, 170, 255]), 3, 1, THREE.RedFormat);
toonSteps.needsUpdate = true;

/** 表情を並べた画像(4x4)。1 体ごとに別の表情にできるように、質感と画像の設定を複製する */
function expressionSheets(root: THREE.Object3D) {
  const sheets: THREE.Texture[] = [];
  const materials: THREE.Material[] = [];
  root.traverse((obj) => {
    if (!(obj instanceof THREE.Mesh) || Array.isArray(obj.material) || !/^mat_(face_decal|emissive)$/.test(obj.material.name)) return;
    const material = (obj.material as THREE.MeshStandardMaterial).clone();
    for (const key of ['map', 'emissiveMap'] as const) {
      const sheet = material[key]?.clone();
      if (sheet) sheets.push((material[key] = sheet));
    }
    // 頭の面とのちらつきを防ぐ
    if (material.name === 'mat_face_decal') Object.assign(material, { depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 });
    obj.material = material;
    materials.push(material);
  });
  return { sheets, materials };
}

/** キャッシュ共有のシーンを複製し、面をまとめて、利用者の色と質感を付ける */
function useStyledClone(url: string, config: AvatarConfig) {
  // Draco は使わない。Meshopt のデコーダーは drei が設定する
  const { scene } = useGLTF(url, false, true);
  const { copy, merged } = useMemo(() => {
    const copy = clone(scene);
    return { copy, merged: mergeMeshes(copy) };
  }, [scene]);
  const { style } = config;
  const { skin, primary, accent, hair } = config.colors;

  useEffect(() => () => merged.forEach(({ mesh }) => mesh.geometry.dispose()), [merged]);

  useLayoutEffect(() => {
    // クレイでは、体はマット、小物はツヤありにして、質感の差を出す
    const finish: Record<string, THREE.MeshPhysicalMaterialParameters> = {
      soft: { roughness: 0.65, sheen: 0.5, sheenRoughness: 0.6, sheenColor: '#ffe3d6' },
      gloss: { roughness: 0.2, clearcoat: 1, clearcoatRoughness: 0.15 },
    };
    // まぶたは、体の色を少し濃くする
    const shade = `#${new THREE.Color(skin).multiplyScalar(0.82).getHexString()}`;
    const made = merged.map((part) => {
      paint(part, { mat_skin: skin, mat_primary: primary, mat_accent: accent, mat_hair: hair, mat_shade: shade });
      let material: THREE.Material;
      if (!finish[part.finish]) {
        const kept = part.source.clone();
        kept.color.set('#ffffff');
        kept.vertexColors = true;
        material = kept;
      } else if (style === 'toon') material = new THREE.MeshToonMaterial({ gradientMap: toonSteps, vertexColors: true });
      else material = new THREE.MeshPhysicalMaterial({ vertexColors: true, ...finish[part.finish] });
      part.mesh.material = material;
      return material;
    });
    return () => made.forEach((m) => m.dispose());
  }, [merged, style, skin, primary, accent, hair]);

  return copy;
}

interface PartProps {
  url: string;
  socket: THREE.Object3D;
  config: AvatarConfig;
  /** 表情の画像を登録する先 */
  sheets: Set<THREE.Texture>;
  /** 顔が付いているソケット */
  face?: THREE.Object3D;
  /** この部品が持つソケットに付ける部品 */
  nested?: { slot: string; url: string }[];
}

function Part({ url, socket, config, sheets, face, nested = [] }: PartProps) {
  const part = useStyledClone(url, config);

  useLayoutEffect(() => {
    const own = expressionSheets(part);
    own.sheets.forEach((s) => sheets.add(s));
    return () => {
      own.sheets.forEach((s) => (sheets.delete(s), s.dispose()));
      own.materials.forEach((m) => m.dispose());
    };
  }, [part, sheets]);

  // 中が見えないバイザーを付けたら、下の顔を隠す
  useLayoutEffect(() => {
    let covers = false;
    part.traverse((obj) => (covers ||= obj.userData.occludesFaceDecal === true));
    if (!covers || !face) return;
    face.visible = false;
    return () => void (face.visible = true);
  }, [part, face]);

  return (
    <>
      {createPortal(<primitive object={part} />, socket)}
      {nested.map((n) => {
        const inner = part.getObjectByName(`socket_${n.slot}`);
        return inner ? (
          <Suspense key={n.url} fallback={null}>
            <Part url={n.url} socket={inner} config={config} sheets={sheets} face={part.getObjectByName('socket_face')} />
          </Suspense>
        ) : null;
      })}
    </>
  );
}

export type AvatarModelProps = Omit<AvatarProps, 'className'> & {
  position?: [number, number, number];
  scale?: number;
};

/** 自分の Canvas の中に置く形。何体も並べるときはこれを使う(ブラウザは Canvas を多く持てない) */
export function AvatarModel({ config, basePath = '/in-pals', models, interactive = 'look-at-cursor', motion = 'idle', expression = 'idle', onClick, position, scale }: AvatarModelProps) {
  const modelUrl = (key: string) => models?.[key] ?? `${basePath}/${key}.glb`;
  const body = useStyledClone(modelUrl(`bodies/${config.body}`), config);
  const look = useRef<THREE.Group>(null!);
  const jump = useRef<THREE.Group>(null!);
  const squash = useRef<THREE.Group>(null!);
  const pointer = useRef(new THREE.Vector2());
  const tappedAt = useRef(-Infinity);
  const clock = useRef(0);
  const blinkAt = useRef(2);
  const [sheets] = useState(() => new Set<THREE.Texture>());
  const canvas = useThree((s) => s.gl.domElement);

  // 動きは体のファイルに入っている
  const { animations } = useGLTF(modelUrl(`bodies/${config.body}`), false, true);
  const mixer = useMemo(() => new THREE.AnimationMixer(body), [body]);
  const clip = animations.find((a) => a.name === motion);
  useEffect(() => {
    if (!clip) return;
    const action = mixer.clipAction(clip).reset().fadeIn(0.25).play();
    return () => void action.fadeOut(0.25);
  }, [mixer, clip]);

  // キャンバスの外にあるカーソルも追う
  useEffect(() => {
    const move = (e: PointerEvent) => {
      const r = canvas.getBoundingClientRect();
      pointer.current.set(
        THREE.MathUtils.clamp((e.clientX - (r.left + r.width / 2)) / r.width, -1, 1),
        THREE.MathUtils.clamp((e.clientY - (r.top + r.height / 2)) / r.height, -1, 1),
      );
    };
    window.addEventListener('pointermove', move);
    return () => window.removeEventListener('pointermove', move);
  }, [canvas]);

  useFrame((_, delta) => {
    const now = (clock.current += delta);
    const follow = interactive === 'look-at-cursor' ? 1 : 0;
    const { x, y } = pointer.current;
    easing.dampE(look.current.rotation, [y * MAX_TURN * 0.35 * follow, x * MAX_TURN * follow, -x * 0.05 * follow], 0.25, delta);

    // クリックされたら、しゃがむ、跳ぶ、着地でつぶれる
    const t = now - tappedAt.current;
    mixer.update(delta);
    let height = 0;
    let stretch = 0;
    if (t < 0.12) stretch -= 0.2 * Math.sin((t / 0.12) * (Math.PI / 2));
    else if (t < 0.6) {
      const k = (t - 0.12) / 0.48;
      height += 0.34 * 4 * k * (1 - k);
      stretch += 0.16 * Math.abs(1 - 2 * k) * (1 - k * 0.5);
    } else if (t < 1.6) stretch -= 0.2 * Math.exp(-7 * (t - 0.6)) * Math.cos(20 * (t - 0.6));
    jump.current.position.y = height;
    // 体積が変わらないように、縦に伸びたら横は縮める
    squash.current.scale.set(1 - stretch * 0.6, 1 + stretch, 1 - stretch * 0.6);

    const smiling = t < 1.4;
    const find = (name: string) => squash.current.getObjectByName(name);
    const open = find('eyes_open');
    const happy = find('eyes_happy');
    const closed = find('eyes_closed');
    if (now > blinkAt.current + 0.14) blinkAt.current = now + 1.8 + Math.random() * 3;
    const blinking = now > blinkAt.current;
    // 絵の顔は、閉じた目の線に切り替える。立体の目は、縦につぶす
    if (open) open.visible = !smiling && !(closed && blinking);
    if (happy) happy.visible = smiling;
    if (closed) closed.visible = !smiling && blinking;
    // 板の顔は、画像をずらして表情を切り替える
    const cell = EXPRESSIONS.indexOf(smiling ? 'happy' : blinking && expression === 'idle' ? 'blink' : expression);
    sheets.forEach((s) => s.offset.set((cell % 4) / 4, Math.floor(cell / 4) / 4));
    const eyes = [find('eye_L'), find('eye_R')];
    eyes.forEach((eye) => eye && (eye.scale.y = blinking && !closed ? 0.12 : 1));
    const gaze = closed ? 0.45 : 1;
    // 目だけ少し先にカーソルへ寄せる
    eyes.forEach((eye) => {
      if (!eye) return;
      const rest = (eye.userData.rest ??= eye.position.clone()) as THREE.Vector3;
      easing.damp3(eye.position, [rest.x + x * 0.022 * gaze * follow, rest.y - y * 0.016 * gaze * follow, rest.z], 0.12, delta);
    });
  });

  return (
    <group position={position} scale={scale}>
    <group
      ref={look}
      onClick={(e) => {
        e.stopPropagation();
        if (e.delta > 4) return;
        tappedAt.current = clock.current;
        onClick?.();
      }}
      onPointerOver={() => (canvas.style.cursor = 'pointer')}
      onPointerOut={() => (canvas.style.cursor = '')}
    >
      <group ref={jump}>
        <group ref={squash}>
          <primitive object={body} />
          {Object.entries(config.parts).map(([slot, id]) => {
            const socket = id && body.getObjectByName(`socket_${slot}`);
            if (!socket) return null;
            const url = (part: string) => modelUrl(`parts/${part}`);
            // 頭の上と目の部品は、選んだ頭のソケットに付ける
            const nested =
              slot === 'head'
                ? (['face', 'head_top', 'face_eyes', 'face_mouth'] as const).flatMap((s) => (config.parts[s] ? [{ slot: s, url: url(config.parts[s]) }] : []))
                : [];
            return (
              <Suspense key={`${slot}:${url(id)}`} fallback={null}>
                <Part url={url(id)} socket={socket} config={config} sheets={sheets} nested={nested} />
              </Suspense>
            );
          })}
        </group>
      </group>
    </group>
    </group>
  );
}

/** Avatar と同じ光。自分の Canvas に置くときに使う */
export function AvatarLights() {
  return (
    <>
      <hemisphereLight args={['#fff4ea', '#b9a6c9', 1.1]} />
      <directionalLight position={[3, 5, 4]} intensity={1.7} color="#fff1e0" />
      {/* 後ろからの色の付いた光で、輪郭を背景から浮かせる */}
      <directionalLight position={[-4, 3, -3]} intensity={2.6} color="#9db8ff" />
      <directionalLight position={[4, 1, -3]} intensity={1.4} color="#ff9fc0" />
      {/* 外部の HDR を読まずに、ツヤに映る光を作る */}
      <Environment resolution={256}>
        <Lightformer position={[-2, 3, 4]} scale={[3, 2, 1]} intensity={1.4} />
        <Lightformer position={[4, 1, 1]} scale={[1, 4, 1]} intensity={0.8} />
        <Lightformer position={[0, 5, 0]} rotation-x={Math.PI / 2} scale={4} intensity={0.6} />
      </Environment>
    </>
  );
}

export function Avatar({ config, basePath = '/in-pals', models, interactive = 'look-at-cursor', motion = 'idle', expression, className, onClick }: AvatarProps) {
  return (
    <div className={className}>
      <Canvas
        dpr={[1, 2]}
        gl={{ toneMapping: THREE.NeutralToneMapping }}
        camera={{ position: [0, 1.15, 5], fov: 27 }}
        onCreated={({ camera }) => camera.lookAt(0, 0.84, 0)}
      >
        <AvatarLights />
        <Suspense fallback={null}>
          <AvatarModel config={config} basePath={basePath} models={models} interactive={interactive} motion={motion} expression={expression} onClick={onClick} />
        </Suspense>
        <ContactShadows position={[0, -0.01, 0]} scale={2.6} far={0.7} resolution={512} blur={2} opacity={0.75} color="#4a2f55" />
        {interactive === 'orbit' && <OrbitControls target={[0, 0.84, 0]} enablePan={false} />}
      </Canvas>
    </div>
  );
}
