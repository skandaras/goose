#!/usr/bin/env node
/**
 * Serves the Void harness with the renderer's Vite config, screenshots it and
 * runs axe-core against it in normal, prefers-contrast: more and forced-colors
 * modes. Exits non-zero on any axe violation.
 *
 *   node distro/harness/check.mjs <out-dir> [path/to/axe.min.js]
 *
 * axe-core is not a dependency of the app: pass its axe.min.js (for example from
 * `npm pack axe-core`) or install it somewhere Node can resolve it.
 */
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';

const desktop = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const require = createRequire(path.join(desktop, 'package.json'));
const [outDir = '.', axePath] = process.argv.slice(2);
const axeSource = fs.readFileSync(axePath ?? require.resolve('axe-core/axe.min.js'), 'utf8');

const { createServer } = await import(require.resolve('vite'));
const { chromium } = require('playwright');

const server = await createServer({
  configFile: path.join(desktop, 'vite.renderer.config.mts'),
  root: desktop,
  server: { port: 0, strictPort: false },
  logLevel: 'error',
});
await server.listen();
const url = `${server.resolvedUrls.local[0]}distro/harness/index.html`;

const executablePath = fs.existsSync('/opt/pw-browsers/chromium')
  ? '/opt/pw-browsers/chromium'
  : undefined;
const browser = await chromium.launch({ executablePath });
let failures = 0;

for (const mode of ['normal', 'more-contrast', 'forced-colors']) {
  const page = await browser.newPage({
    viewport: { width: 1120, height: 900 },
    deviceScaleFactor: 1,
  });
  await page.emulateMedia({
    reducedMotion: 'reduce',
    contrast: mode === 'more-contrast' ? 'more' : 'no-preference',
    forcedColors: mode === 'forced-colors' ? 'active' : 'none',
  });
  page.on('pageerror', (e) => console.error(`[${mode}] page error:`, e.message));
  await page.goto(url, { waitUntil: 'networkidle' });
  await page.waitForSelector('main');
  await page.getByTestId('focus-me').focus();
  await page.screenshot({ path: path.join(outDir, `void-${mode}.png`), fullPage: true });

  await page.addScriptTag({ content: axeSource });
  const result = await page.evaluate(() =>
    window.axe.run(document, {
      runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag22aa'] },
    })
  );
  for (const v of result.violations) {
    failures += 1;
    console.log(`[${mode}] ${v.id}: ${v.help}`);
    for (const n of v.nodes.slice(0, 5))
      console.log(`    ${n.target.join(' ')} — ${n.failureSummary}`);
  }
  console.log(
    `[${mode}] ${result.violations.length} violations, ${result.passes.length} passing rules`
  );
  await page.close();
}

await browser.close();
await server.close();
process.exit(failures ? 1 : 0);
