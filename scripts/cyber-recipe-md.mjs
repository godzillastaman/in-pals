// 資料の本文(md)の後ろに、値の入ったスクリプトを全文で足し、1 つで完結する md にする
//   node scripts/cyber-recipe-md.mjs <本文.md> <出力.md>
import { readFileSync, writeFileSync } from 'node:fs';

const [from, to] = process.argv.slice(2);
const FILES = [['scripts/blender/cyber_cat.py', '形を作るスクリプト'], ['scripts/blender/cyber_animals.py', 'ネコ以外の 11 体の寸法の表'], ['scripts/blender/cyber_gear.py', '標準のほかの装備 4 組'], ['demo/cyber/gear-sets.js', '装備の組の表'], ['demo/cyber/palette.js', '配色の表'], ['demo/cyber/visor-faces.js', 'バイザーの表情 16 種の点の表'], ['demo/cyber/visor-eyes.js', 'バイザーの動き'],
  ['demo/cyber/print-face.js', '素体のプリントの切り替え'], ['demo/cyber/tail-motion.js', '尻尾の動き'], ['demo/cyber/merge.js', '面を 1 つにまとめる'], ['demo/cyber/viewer.js', '表示'],
  ['scripts/print-sheet.mjs', '表情シートからプリントの画像を作る'], ['scripts/decal-face.mjs', '頭の面に沿う板を作る'], ['scripts/cyber-pack.mjs', '圧縮し、動きを移す']];
const text = (f) => readFileSync(f, 'utf8').replace(/\r\n/g, '\n').trimEnd();
const parts = FILES.map(([f, name]) => `### ${name}\n\n\`${f}\`\n\n\`\`\`${f.endsWith('.py') ? 'python' : 'js'}\n${text(f)}\n\`\`\``);
writeFileSync(to, `${text(from).replaceAll('このページの', 'この資料の')}\n\n## スクリプトの全文\n\n${parts.join('\n\n')}\n`);
