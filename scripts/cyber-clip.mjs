// めり込みの判定。測るのは demo/cyber/clip.js、動かすのは npm run cyber。
//   hit  離れている所(刃、筒、尻尾の先)が、体か頭へ入った深さ
//   fit  はめている所(腕輪、肩ひも、尻尾の付け根)が、基本の姿勢より深く沈んだ量
// 今ある超過は、docs/cyberkemono/clip.json に記録してある。記録に無い超過と、記録より深くなったものを不合格にする。
import { readFileSync, writeFileSync } from 'node:fs';

export const LIMIT = { hit: 10, fit: 80 }; // mm。hit は床の検査と同じ。fit は、標準の装備の最大(75)を収める
const SLACK = 10; // 記録からの余裕(mm)。点の打ち方だけで、数 mm は変わる
export const RECORD = 'docs/cyberkemono/clip.json';
const keyOf = (r) => `${r.part} ${r.kind} ${r.on} ${r.clip}`;
export const readRecord = () => JSON.parse(readFileSync(RECORD, 'utf8'));

/** 測った結果を記録と比べる。bad は不合格、better は記録より浅くなったもの */
export function judge(rows, record) {
  const bad = [], better = [];
  let known = 0;
  for (const r of rows) {
    const was = record[keyOf(r)], over = r.mm > LIMIT[r.kind];
    if (over && (was === undefined || r.mm > was + SLACK)) bad.push({ ...r, was });
    else if (over) known++;
    if (was !== undefined && r.mm < was - SLACK) better.push({ ...r, was });
  }
  return { bad, better, known };
}

/** 測った組み合わせだけ、記録を今の値に置き換える */
export function writeRecord(rows, record) {
  const next = { ...record };
  for (const r of rows) {
    if (r.mm > LIMIT[r.kind]) next[keyOf(r)] = Math.min(next[keyOf(r)] ?? Infinity, Math.ceil(r.mm)); // 今ある記録は、下げるだけ
    else delete next[keyOf(r)];
  }
  writeFileSync(RECORD, `${JSON.stringify(Object.fromEntries(Object.entries(next).sort(([a], [b]) => (a < b ? -1 : 1))), null, 1)}\n`);
  return Object.keys(next).length;
}

/** 報告の行 */
export function lines(rows, { bad, better, known }) {
  const on = (r) => (r.on === 'body' ? '体' : `頭(${r.on})`), out = ['めり込み(mm。部品ごとの、最も深い動き)'];
  for (const part of new Set(rows.map((r) => r.part))) out.push(`  ${part}: ${['hit', 'fit'].map((kind) => {
    const top = rows.filter((r) => r.part === part && r.kind === kind).reduce((a, b) => (b.mm > a.mm ? b : a));
    return top.mm < 1 ? `${kind} 0` : `${kind} ${top.mm.toFixed(0)} ${on(top)} ${top.clip} ${top.at.toFixed(1)} 秒`;
  }).join('、')}`);
  out.push(`記録済みの超過: ${known} 件(線は hit ${LIMIT.hit}、fit ${LIMIT.fit}。${RECORD})`);
  if (better.length) out.push(`記録より浅くなったもの: ${better.length} 件。npm run cyber -- <名前> --clip-record で、記録を下げられる`);
  for (const r of bad) out.push(`NG めり込み ${r.part} ${r.kind} ${on(r)} ${r.clip} ${r.at.toFixed(2)} 秒: ${r.mm.toFixed(0)} mm(${r.was === undefined ? `線 ${LIMIT[r.kind]}、記録なし` : `記録 ${r.was}`})`);
  return out;
}
