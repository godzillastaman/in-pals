// 板の顔に貼る 16 の表情を、1024x1024 の SVG で描く。1 マスは 256x256 で、頭の幅 0.46m にあたる
/** 左上から右へ、上の段から下の段への順 */
export const EXPRESSIONS = [
  'idle', 'blink', 'happy', 'angry',
  'sad', 'surprised', 'wink', 'sleepy',
  'smug', 'confused', 'love', 'dizzy',
  'error', 'loading', 'talk_open', 'talk_half',
];

const INK = '#241429', IRIS = '#5a3350', MOUTH = '#5c2038', TONGUE = '#ff8f98', BLUSH = '#ff7d8f';
const L = 43, R = 213, EYE = 126, LIP = 188;
const line = (d, w = 7, color = INK) => `<path d="${d}" fill="none" stroke="${color}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"/>`;
const both = (draw) => draw(L, -1) + draw(R, 1);

const open = (x, size = 1) => `<g transform="translate(${x} ${EYE}) scale(${size})"><ellipse rx="27" ry="32" fill="#fdfbff"/><ellipse rx="20" ry="26" fill="${IRIS}"/><ellipse rx="14" ry="19" fill="${INK}"/><circle cx="-7" cy="-11" r="7" fill="#fff"/><circle cx="8" cy="9" r="4" fill="#fff"/><path d="M-28 -14Q0 -46 28 -14" fill="none" stroke="${INK}" stroke-width="8" stroke-linecap="round"/></g>`;
/** 上のまぶたを平らに下げた目。tilt は外側を下げる量 */
const half = (x, s, tilt = 0) => `<path d="M${x - 24} ${EYE}a24 27 0 0 0 48 0z" fill="${IRIS}"/><path d="M${x - 14} ${EYE}a14 19 0 0 0 28 0z" fill="${INK}"/>${line(`M${x - s * 30} ${EYE - tilt}L${x + s * 30} ${EYE + tilt}`, 8)}`;
const closed = (x) => line(`M${x - 25} ${EYE}Q${x} ${EYE + 20} ${x + 25} ${EYE}`, 8);
const smile = (x) => line(`M${x - 24} ${EYE + 10}Q${x} ${EYE - 28} ${x + 24} ${EYE + 10}`, 9);
const brow = (x, s, inner = 0, outer = 0) => line(`M${x - s * 18} ${70 + inner}Q${x} ${64 + (inner + outer) / 2} ${x + s * 18} ${70 + outer}`, 6);
const blush = both((x, s) => `<ellipse cx="${x - s * 4}" cy="172" rx="15" ry="8" fill="${BLUSH}" opacity="0.55"/>`);

const cat = line(`M104 ${LIP}Q116 ${LIP + 12} 128 ${LIP}Q140 ${LIP + 12} 152 ${LIP}`, 6);
const flat = line(`M112 ${LIP + 4}H144`, 6);
const frown = line(`M108 ${LIP + 10}Q128 ${LIP - 8} 148 ${LIP + 10}`, 6);
const wavy = line(`M102 ${LIP + 4}q9 -10 17 0t17 0t17 0`, 6);
const mouth = (rx, ry) => `<ellipse cx="128" cy="${LIP + 6}" rx="${rx}" ry="${ry}" fill="${MOUTH}"/><ellipse cx="128" cy="${LIP + 6 + ry * 0.5}" rx="${rx * 0.65}" ry="${ry * 0.4}" fill="${TONGUE}"/>`;
const heart = (x) => `<path transform="translate(${x} ${EYE})" d="M0 26C-38 -2 -26 -30 -10 -26C-4 -25 0 -18 0 -14C0 -18 4 -25 10 -26C26 -30 38 -2 0 26Z" fill="#ff4d6d"/>`;
const spiral = (x) => line(`M${x} ${EYE}c5 -7 13 0 9 8c-5 10 -22 7 -23 -7c-1 -17 22 -25 34 -10c10 14 2 34 -16 36`, 6);
const cross = (x) => line(`M${x - 18} ${EYE - 18}l36 36m0 -36l-36 36`, 9);
const dots = (x) => [-20, 0, 20].map((d, i) => `<circle cx="${x + d}" cy="${EYE}" r="7" fill="${INK}" opacity="${[1, 0.65, 0.35][i]}"/>`).join('');

const eyes = both((x) => open(x)), brows = both((x, s) => brow(x, s));
const DRAW = {
  idle: eyes + brows + blush + cat,
  blink: both(closed) + brows + blush + cat,
  happy: both(smile) + brows + blush + mouth(18, 13),
  angry: both((x, s) => half(x, s, -9) + brow(x, s, 22, -6)) + frown,
  sad: both((x, s) => open(x, 0.92) + brow(x, s, -8, 12)) + frown,
  surprised: both((x, s) => open(x, 1.12) + brow(x, s, -14, -14)) + mouth(11, 15),
  wink: open(L) + smile(R) + brows + blush + cat,
  sleepy: both((x, s) => half(x, s, 4)) + flat,
  smug: both((x, s) => half(x, s) + brow(x, s, 6, -4)) + line(`M108 ${LIP + 2}Q134 ${LIP + 16} 150 ${LIP - 6}`, 6),
  confused: open(L) + open(R, 0.8) + brow(L, -1, 10, 4) + brow(R, 1, -12, -6) + wavy,
  love: both(heart) + brows + blush + mouth(18, 13),
  dizzy: both(spiral) + wavy,
  error: both(cross) + flat,
  loading: both(dots) + flat,
  talk_open: eyes + brows + blush + mouth(16, 15),
  talk_half: eyes + brows + blush + mouth(14, 7),
};

export const faceSheet = () => `<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024">${EXPRESSIONS.map((name, i) => `<svg x="${(i % 4) * 256}" y="${Math.floor(i / 4) * 256}" width="256" height="256">${DRAW[name]}</svg>`).join('')}</svg>`;
