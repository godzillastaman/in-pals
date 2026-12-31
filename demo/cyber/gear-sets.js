// 装備の組。どの組も、同じ 6 つのソケットに 1 点ずつ付く。形は scripts/blender/cyber_cat.py(標準)と cyber_gear.py(ほか)で作る。
export const SOCKETS = ['socket_face_eyes', 'socket_head_top', 'socket_back', 'socket_tail', 'socket_hand_L', 'socket_hand_R'];

/**
 * parts   SOCKETS の順の、部品の名前と表示名
 * colors  組が持つ色。配色が vinyl(白いソフビ)のときだけ使う。ほかの配色では、動物の配色に合わせる
 * eyes    画面の左右の目の色(見る人から見た左、右)。null の側には目を出さない。画面の無いバイザーには書かない
 */
export const GEAR_SETS = {
  neo: {
    label: '標準',
    parts: [['visor_cyber_01', 'バイザー'], ['headset_cyber_01', 'ヘッドセット'], ['backpack_jet_01', 'バックパック'], ['tail_mech_01', '尻尾'], ['wrist_holo_01', 'ホログラム'], ['wrist_blade_01', 'ブレード']],
    colors: {}, eyes: ['glow', 'glow'],
  },
  seraph: {
    label: 'セラフィム',
    parts: [['visor_seraph_hud_01', '片目のスコープ'], ['headset_seraph_halo_01', '光の輪'], ['backpack_seraph_quad_01', '液の筒 4 本'], ['tail_seraph_stinger_01', '結晶の針'], ['wrist_seraph_aegis_01', '六角の盾'], ['wrist_seraph_prong_01', '二又の刃']],
    colors: { outfit: '#e3e6e9', trim: '#545e6f', glow: '#3ce8a0', signal: '#3ce8a0' }, eyes: [null, 'glow'],
  },
  siege: {
    label: '重機',
    parts: [['visor_siege_cage_01', '太い枠のバイザー'], ['headset_siege_beacon_01', '警告灯'], ['backpack_siege_turbine_01', 'タービン'], ['tail_siege_pincer_01', 'はさみ'], ['wrist_siege_saw_01', '丸のこ'], ['wrist_siege_crusher_01', '爪']],
    colors: { outfit: '#cdd2d8', trim: '#565f6e', glow: '#ffb84a', signal: '#ffb84a' }, eyes: ['glow', 'glow'],
  },
  oni: {
    label: '鬼',
    parts: [['visor_oni_fang_01', '鬼の面'], ['headset_oni_blade_01', '刃の耳当て'], ['backpack_oni_xwing_01', '4 枚の羽'], ['tail_oni_scythe_01', '鎌'], ['wrist_oni_shuriken_01', '手裏剣'], ['wrist_oni_katar_01', 'カタール']],
    colors: { outfit: '#c3c7cd', trim: '#4d5462', glow: '#ff2a55', signal: '#ff2a55' },
  },
  retro: {
    label: '80 年代',
    parts: [['visor_retro_cartridge_01', 'カートリッジのバイザー'], ['headset_retro_eq_01', '棒グラフの耳当て'], ['backpack_retro_boombox_01', 'ラジカセ'], ['tail_retro_jack_01', '音声プラグ'], ['wrist_retro_turntable_01', 'ターンテーブル'], ['wrist_retro_blaster_01', '連装の筒']],
    colors: { outfit: '#dad5c8', trim: '#4f5560', glow: '#ff7a33', signal: '#4ce8ff' }, eyes: ['glow', 'signal'],
  },
};
/** 部品の名前から、組の名前を返す。装備でなければ undefined */
export const setOf = (part) => Object.keys(GEAR_SETS).find((id) => GEAR_SETS[id].parts.some(([name]) => name === part));
