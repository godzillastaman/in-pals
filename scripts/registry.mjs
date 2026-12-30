// 配布用の shadcn レジストリを build/r に書き出す。
// shadcn はファイルの中身を文字列で持つので、GLB は base64 の .ts にする
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';

const registry = JSON.parse(readFileSync('registry/registry.json', 'utf8'));
const pkg = JSON.parse(readFileSync('package.json', 'utf8'));
const all = { ...pkg.dependencies, ...pkg.devDependencies };
const pin = (names) => names.map((n) => `${n}@${all[n]}`);
const file = (name, content) => ({ path: `in-pals/${name}`, type: 'registry:file', target: `~/src/in-pals/${name}`, content });
// 細かさが違っても中の key は同じ。利用者は import するファイルを選ぶだけで入れ替えられる
const model = (key, tier = '') =>
  file(`models/${key.split('/')[1]}${tier}.ts`, `const model: Record<string, string> = {\n  '${key}': 'data:model/gltf-binary;base64,${readFileSync(`registry/${key}${tier}.glb`).toString('base64')}',\n};\nexport default model;\n`);
const item = (name, files, more = {}) => {
  const json = { $schema: 'https://ui.shadcn.com/schema/registry-item.json', name, type: 'registry:item', ...more, files };
  writeFileSync(`build/r/${name}.json`, JSON.stringify(json, null, 2));
  console.log(`build/r/${name}.json`, JSON.stringify(json).length, 'bytes');
};

mkdirSync('build/r', { recursive: true });
const code = ['Avatar.tsx', 'avatar-config.ts', 'merge.ts'].map((n) => file(n, readFileSync(`registry/templates/${n}`, 'utf8')));
item('avatar', [...code, ...registry.bodies.map((b) => model(`bodies/${b.id}`))], {
  dependencies: pin(['three', '@react-three/fiber', '@react-three/drei', 'maath', 'zod']),
});
const name = (id, tier = '') => `${id}${tier}`.replace(/[_.]/g, '-');
for (const part of registry.parts) item(name(part.id), [model(`parts/${part.id}`)]);
for (const [kind, list] of [['bodies', registry.bodies], ['parts', registry.parts]]) {
  for (const x of list) for (const tier of x.tiers ?? []) item(name(x.id, `.${tier}`), [model(`${kind}/${x.id}`, `.${tier}`)]);
}
