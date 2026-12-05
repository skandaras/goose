/**
 * Swaps the app's icons for the Void glyph set without touching call sites.
 *
 * - `lucide-react` resolves to a generated module that re-exports lucide and
 *   then overrides every name that has a glyph (plus its `…Icon` and `Lucide…`
 *   spellings). Icons with no glyph stay lucide.
 * - The app's own icon files (components/icons/*.tsx and the tool-call icons)
 *   resolve to a generated module exporting the glyph under both the default
 *   export and the file's name, sized like the original SVG.
 *
 * Used by vite.renderer.config.mts and vitest.config.ts.
 */
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import type { Plugin } from 'vite';

const desktop = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const glyphModule = path.join(desktop, 'src/distro/icons/glyph.tsx');
const glyphData = path.join(desktop, 'src/distro/icons/glyphs.json');
const localIconDirs = [
  path.join(desktop, 'src/components/icons'),
  path.join(desktop, 'src/components/icons/toolcalls'),
];

const LUCIDE_ID = '\0distro:lucide-react';
const LOCAL_PREFIX = '\0distro:icon:';

export function distroOverrides(): Plugin {
  const aliases: Record<string, string> = JSON.parse(readFileSync(glyphData, 'utf8')).aliases;
  const lucideNames = new Set(
    Object.keys(createRequire(path.join(desktop, 'package.json'))('lucide-react'))
  );
  const glyphImport = JSON.stringify(glyphModule);

  const lucideModule = () => {
    const lines = ["export * from 'lucide-react';", `import { createGlyph } from ${glyphImport};`];
    for (const [name, id] of Object.entries(aliases)) {
      if (!lucideNames.has(name)) continue;
      lines.push(`export const ${name} = createGlyph(${JSON.stringify(id)}, '${name}');`);
      for (const spelling of [`${name}Icon`, `Lucide${name}`]) {
        if (lucideNames.has(spelling) && !(spelling in aliases)) {
          lines.push(`export { ${name} as ${spelling} };`);
        }
      }
    }
    return lines.join('\n');
  };

  const localModule = (file: string) => {
    const name = path.basename(file, '.tsx');
    const width = /<svg[^>]*?\swidth="([^"]+)"/s.exec(readFileSync(file, 'utf8'))?.[1] ?? '24';
    const size = /^\d+(\.\d+)?$/.test(width) ? Number(width) : JSON.stringify(width);
    return [
      `import { createGlyph } from ${glyphImport};`,
      `const ${name} = createGlyph(${JSON.stringify(aliases[name])}, '${name}', ${size});`,
      `export { ${name} };`,
      `export default ${name};`,
    ].join('\n');
  };

  return {
    name: 'distro-overrides',
    enforce: 'pre',
    async resolveId(source, importer, options) {
      if (source === 'lucide-react') {
        return importer === LUCIDE_ID ? null : LUCIDE_ID;
      }
      if (!importer || importer.startsWith('\0') || !source.startsWith('.')) return null;
      const resolved = await this.resolve(source, importer, { ...options, skipSelf: true });
      if (!resolved) return null;
      const file = resolved.id.split('?')[0];
      const name = path.basename(file, '.tsx');
      if (localIconDirs.includes(path.dirname(file)) && name in aliases) {
        return LOCAL_PREFIX + file;
      }
      return null;
    },
    load(id) {
      if (id === LUCIDE_ID) return lucideModule();
      if (id.startsWith(LOCAL_PREFIX)) return localModule(id.slice(LOCAL_PREFIX.length));
      return null;
    },
  };
}
