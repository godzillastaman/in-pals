// in-pals-rig-1 の定義。変換と検査が使う
export const RIG = 'in-pals-rig-1';

/** [骨, 親] の順。親が先に来る */
export const BONES = [
  ['hips', null], ['spine', 'hips'], ['chest', 'spine'], ['head', 'chest'],
  ...['left', 'right'].flatMap((s) => [
    [`${s}UpperArm`, 'chest'], [`${s}LowerArm`, `${s}UpperArm`], [`${s}Hand`, `${s}LowerArm`],
    [`${s}UpperLeg`, 'hips'], [`${s}LowerLeg`, `${s}UpperLeg`], [`${s}Foot`, `${s}LowerLeg`], [`${s}Toes`, `${s}Foot`],
  ]),
];
export const BODY_SOCKETS = { socket_head: 'head', socket_back: 'chest', socket_hand_L: 'leftHand', socket_hand_R: 'rightHand' };
/** 足してよい骨。尻尾と耳。番号の順につなぐ */
export const EXTRA_BONE = /^(tail|ear_L|ear_R)_\d{2}$/;
export const HEAD_SOCKETS = ['socket_head_top', 'socket_face_eyes', 'socket_face_mouth'];
export const CLIPS = ['idle', 'walk', 'run', 'cheer', 'jump', 'sit', 'spin'];
/** 頭の大きさの上限(m)。原点は首の付け根 */
export const HEAD_LIMIT = { width: 0.95, height: 0.85, depth: 0.8, below: 0.05 };
/** Cyberkemono の頭(head_cyber_*)。長い耳、横へ張る耳と角、たてがみ、出た口元が入る大きさ */
export const HEAD_LIMIT_CYBER = { width: 1.25, height: 1.12, depth: 0.9, below: 0.05 };
export const MAX_PART_BYTES = 150_000;

/** 面の細かさ。keep は残す面の割合、error は形がずれてよい幅(大きさに対する比)。'' が標準 */
export const TIERS = {
  '.hi': { body: { keep: 0.7, error: 0.005 }, head: { keep: 0.48, error: 0.005 } },
  '': { body: { keep: 0.35, error: 0.01 }, head: { keep: 0.2, error: 0.01 } },
  '.low': { body: { keep: 0.12, error: 0.05 }, head: { keep: 0.07, error: 0.05 } },
};
