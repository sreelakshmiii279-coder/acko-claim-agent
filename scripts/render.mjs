// Screenshot each deck slide and export the PDFs. Usage: node scripts/render.mjs
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath, pathToFileURL } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const mod = createRequire(path.join(root, 'tests/caller/run.mjs'))('puppeteer-core');
const puppeteer = mod.default || mod;
const url = (f) => pathToFileURL(path.join(root, 'docs', f)).href;
const shots = path.join(root, 'private/shots');
fs.mkdirSync(shots, { recursive: true });

const browser = await puppeteer.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true });
const page = await browser.newPage();
await page.setViewport({ width: 1320, height: 900 });
await page.goto(url('deck.html'), { waitUntil: 'networkidle0' });
const over = await page.$$eval('.s', (all) => all.map((e, i) => [i + 1, e.scrollHeight, e.scrollWidth]).filter((x) => x[1] > 720 || x[2] > 1280));
console.log('overflowing slides:', JSON.stringify(over));
let i = 0;
for (const s of await page.$$('.s')) await s.screenshot({ path: path.join(shots, `${++i}.png`) });
await page.pdf({ path: path.join(root, 'docs/deck.pdf'), width: '1280px', height: '720px', printBackground: true });
if (fs.existsSync(path.join(root, 'docs/one-pager.html'))) {
  await page.goto(url('one-pager.html'), { waitUntil: 'networkidle0' });
  await page.screenshot({ path: path.join(shots, 'one-pager.png'), fullPage: true });
  await page.pdf({ path: path.join(root, 'docs/one-pager.pdf'), format: 'A4', printBackground: true });
}
await browser.close();
console.log('slides:', i);
