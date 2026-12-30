import react from '@vitejs/plugin-react';
import { cpSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { defineConfig } from 'vite';

// CLI の add と同じように、registry のモデルを public に置く
const at = (p: string) => fileURLToPath(new URL(p, import.meta.url));
for (const dir of ['bodies', 'parts']) cpSync(at(`../registry/${dir}`), at(`./public/in-pals/${dir}`), { recursive: true });

export default defineConfig({ plugins: [react()], server: { fs: { allow: [at('..')] } } });
