import { ContactShadows } from '@react-three/drei';
import { Canvas, useFrame } from '@react-three/fiber';
import { Suspense, useRef, useState } from 'react';
import { createRoot } from 'react-dom/client';
import * as THREE from 'three';
import { Avatar, AvatarLights, AvatarModel } from '../registry/templates/Avatar';
import { AvatarConfigSchema, EXPRESSIONS, type AvatarConfig, type Expression } from '../registry/templates/avatar-config';

const HEADS = [
  ['head_pal_01', 'ロボ'],
  ['head_bear_01', 'クマ'],
  ['head_cat_01', 'ネコ'],
  ['head_dog_01', 'イヌ'],
] as const;
const MOTIONS = [['idle', '待機'], ['walk', '歩く'], ['run', '走る'], ['cheer', '喜ぶ'], ['jump', '跳ぶ'], ['sit', '座る'], ['spin', '回る']] as const;

// 体の色と、お腹の色の組
const PALETTES = [
  { skin: '#f7ddbd', primary: '#fff6e9', accent: '#ffc233' },
  { skin: '#8fdcc4', primary: '#eafff5', accent: '#fff0a8' },
  { skin: '#b9a7f5', primary: '#f1ecff', accent: '#ff8fb8' },
  { skin: '#ffd166', primary: '#fff5d6', accent: '#ff5d73' },
  { skin: '#3a3f55', primary: '#f4f1ea', accent: '#38d0c4' },
];

const FACES = [['face_cute_01', 'キュート'], ['face_cool_01', 'クール'], ['face_lazy_01', 'のんびり'], ['face_jock_01', 'ハキハキ'], ['face_mature_01', 'オトナ'], ['face_decal_01', '板の顔']] as const;
const TOPS = [[null, 'なし'], ['bangs_01', '前髪'], ['ribbon_01', 'リボン'], ['beanie_01', 'ニット帽'], ['headphones_01', 'ヘッドホン']] as const;
const HAIR = ['#b9a7f5', '#ff8fb8', '#7a4a36', '#2f2a3d', '#ffd166', '#8fdcc4'];

const TIERS = [['.hi', 'hi'], ['', '標準'], ['.low', 'low']] as const;

/** 直近 1 秒の描画の回数と速さを出す */
function Stats({ out }: { out: React.RefObject<HTMLParagraphElement | null> }) {
  const seen = useRef({ frames: 0, time: 0 });
  useFrame(({ gl }, delta) => {
    gl.info.autoReset = false;
    const s = seen.current;
    s.frames++;
    s.time += delta;
    if (s.time >= 1 && out.current) {
      out.current.textContent = `描画の命令 ${gl.info.render.calls} 回、三角形 ${gl.info.render.triangles}、${Math.round(s.frames / s.time)} fps`;
      s.frames = s.time = 0;
    }
    gl.info.reset();
  });
  return null;
}

function Crowd({ count, config, models, motion, expression, out }: { expression: Expression; count: number; config: AvatarConfig; models: Record<string, string>; motion: string; out: React.RefObject<HTMLParagraphElement | null> }) {
  return (
    <div className="stage">
      <Canvas dpr={[1, 2]} gl={{ toneMapping: THREE.NeutralToneMapping }} key={count} camera={count === 1 ? { position: [0, 1.3, 4], fov: 18 } : count === 5 ? { position: [0, 1.2, 9], fov: 22 } : { position: [0, 2.6, 9], fov: 30 }} onCreated={({ camera }) => camera.lookAt(0, count === 1 ? 1.26 : count === 5 ? 0.8 : 0.6, 0)}>
        <AvatarLights />
        <Suspense fallback={null}>
          {Array.from({ length: count }, (_, i) => (
            <AvatarModel
              key={i}
              config={{
                ...config,
                colors: count < 10 ? config.colors : { ...PALETTES[i % PALETTES.length], hair: PALETTES[i % PALETTES.length].skin },
                parts: count === 1 ? config.parts : { ...config.parts, face: FACES[i % FACES.length][0] },
              }}
              models={models}
              motion={motion}
              expression={expression}
              position={count === 1 ? [0, 0, 0] : [((i % 5) - 2) * 1.25, 0, count === 5 ? 0 : i < 5 ? 0.9 : -1]}
              interactive={count < 10 ? 'none' : 'look-at-cursor'}
            />
          ))}
        </Suspense>
        <ContactShadows position={[0, -0.01, 0]} scale={8} far={0.7} resolution={1024} blur={2} opacity={0.6} color="#4a2f55" />
        <Stats out={out} />
      </Canvas>
    </div>
  );
}

function App() {
  const [count, setCount] = useState(1);
  const [close, setClose] = useState(false);
  const stats = useRef<HTMLParagraphElement>(null);
  const [tier, setTier] = useState<string>('');
  const models = {
    'bodies/pal_03': `/in-pals/bodies/pal_03${tier}.glb`,
    ...Object.fromEntries([...FACES, ...TOPS.slice(1), ['glasses_01']].map(([id]) => [`parts/${id}`, `/in-pals/parts/${id}.glb`])),
    ...Object.fromEntries(HEADS.map(([id]) => [`parts/${id}`, `/in-pals/parts/${id}${tier}.glb`])),
  };
  const [config, setConfig] = useState<AvatarConfig>(() => AvatarConfigSchema.parse({ parts: { head: 'head_bear_01' } }));
  const wear = (parts: Partial<AvatarConfig['parts']>) => setConfig((c) => ({ ...c, parts: { ...c.parts, ...parts } }));
  const [motion, setMotion] = useState<string>('idle');
  const [expression, setExpression] = useState<Expression>('idle');

  return (
    <>
      {count === 1 && !close ? (
        <Avatar className="stage" config={config} models={models} interactive="orbit" motion={motion} expression={expression} />
      ) : (
        <Crowd count={count} config={config} models={models} motion={motion} expression={expression} out={stats} />
      )}
      {count === 1 ? <p className="hint">ドラッグで回転、ホイールで拡大</p> : <p className="hint" ref={stats}>計測中</p>}
      <div className="panel">
        <div className="row">
          <span>頭</span>
          {HEADS.map(([id, label]) => (
            <button key={id} aria-pressed={config.parts.head === id} onClick={() => setConfig((c) => ({ ...c, parts: { ...c.parts, head: id } }))}>
              {label}
            </button>
          ))}
        </div>
        <div className="row">
          <span>顔</span>
          {FACES.map(([id, label]) => (
            <button key={id} aria-pressed={config.parts.face === id} onClick={() => wear({ face: id })}>
              {label}
            </button>
          ))}
        </div>
        {config.parts.face === 'face_decal_01' && (
          <div className="row">
            <span>表情</span>
            {EXPRESSIONS.map((id) => (
              <button key={id} aria-pressed={expression === id} onClick={() => setExpression(id)}>
                {id}
              </button>
            ))}
          </div>
        )}
        <div className="row">
          <span>頭の上</span>
          {TOPS.map(([id, label]) => (
            <button key={label} aria-pressed={config.parts.head_top === id} onClick={() => wear({ head_top: id })}>
              {label}
            </button>
          ))}
          <button aria-pressed={config.parts.face_eyes === 'glasses_01'} onClick={() => wear({ face_eyes: config.parts.face_eyes ? null : 'glasses_01' })}>
            メガネ
          </button>
        </div>
        <div className="row">
          <span>髪の色</span>
          {HAIR.map((hair) => (
            <button key={hair} className="swatch" aria-label={`髪の色 ${hair}`} aria-pressed={config.colors.hair === hair} style={{ background: hair }} onClick={() => setConfig((c) => ({ ...c, colors: { ...c.colors, hair } }))} />
          ))}
        </div>
        <div className="row">
          <span>動き</span>
          {MOTIONS.map(([id, label]) => (
            <button key={id} aria-pressed={motion === id} onClick={() => setMotion(id)}>
              {label}
            </button>
          ))}
        </div>
        <div className="row">
          <span>面</span>
          {TIERS.map(([id, label]) => (
            <button key={label} aria-pressed={tier === id} onClick={() => setTier(id)}>
              {label}
            </button>
          ))}
        </div>
        <div className="row">
          <span>体の数</span>
          <button aria-pressed={close} onClick={() => { setCount(1); setClose(!close); }}>
            顔アップ
          </button>
          {[1, 5, 10].map((n) => (
            <button key={n} aria-pressed={count === n} onClick={() => { setCount(n); setClose(false); }}>
              {n}
            </button>
          ))}
        </div>
        <div className="row">
          <span>色</span>
          {PALETTES.map((colors) => (
            <button
              key={colors.skin}
              className="swatch"
              aria-label={`配色 ${colors.skin}`}
              aria-pressed={config.colors.skin === colors.skin}
              style={{ background: `radial-gradient(circle, ${colors.primary} 38%, ${colors.skin} 42%)` }}
              onClick={() => setConfig((c) => ({ ...c, colors: { ...colors, hair: colors.skin } }))}
            />
          ))}
          <button onClick={() => setConfig((c) => ({ ...c, style: c.style === 'clay' ? 'toon' : 'clay' }))}>質感: {config.style}</button>
        </div>
      </div>
    </>
  );
}

createRoot(document.getElementById('root')!).render(<App />);
