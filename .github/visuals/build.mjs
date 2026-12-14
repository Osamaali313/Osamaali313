// Renders the HTML templates in a headless browser (so their small layout scripts run),
// then writes standalone, themed SVGs to assets/dark and assets/light.
// Usage: node .github/visuals/build.mjs      (set BROWSER to a Chromium/Edge binary if needed)
import { execFileSync } from 'node:child_process';
import { mkdirSync, writeFileSync, mkdtempSync, existsSync, readFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve, dirname } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const root = resolve(here, '..', '..');
const candidates = [
  process.env.BROWSER,
  'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
  'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
  '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser',
].filter(Boolean);
const browser = candidates.find(existsSync);
if (!browser) throw new Error('No Chromium-based browser found. Set BROWSER.');

const { themes: THEMES, fonts: FONTS } = JSON.parse(readFileSync(join(here, 'themes.json'), 'utf8'));

const header = (n, t, c, g, l, extra = '') =>
  ({ tpl: 'Header', q: `n=${n}&t=${encodeURIComponent(t)}&c=${c}&g=${g}&l=${encodeURIComponent(l)}${extra}` });
const JOBS = {
  hero: { tpl: 'Hero' },
  badges: { tpl: 'BadgeRow' },
  'h1-agents': header('01', 'Agentic systems', 'lime', 'ring', 'LOOP · TOOLS · MEMORY', '&live=1&run=1'),
  'h2-finetune': header('02', 'Fine-tuning', 'coral', 'curve', 'DATA · TRAIN · EVAL', '&run=1'),
  'h3-harness': header('03', 'Agent harnesses', 'cyan', 'grid', 'ORCHESTRATE · GUARD · TRACE', '&run=1'),
  'h4-signal': header('04', 'Signal', 'lime', 'pulse', 'ACTIVITY · COMMITS', '&run=1'),
  'h5-writing': header('05', 'Writing', 'cyan', 'pen', 'NOTES · POSTS', '&run=1'),
  'h6-connect': header('06', 'Connect', 'coral', 'link', 'OPEN TO CONVERSATION', '&run=1'),
  'agent-loop': { tpl: 'AgentLoop' },
  'multi-agent': { tpl: 'MultiAgent' },
  finetune: { tpl: 'FinetunePipeline' },
  'harness-stack': { tpl: 'HarnessStack' },
  'agent-trace': { tpl: 'AgentTrace' },
  capabilities: { tpl: 'Capabilities' },
  stack: { tpl: 'Stack' },
  footer: { tpl: 'Footer' },
  'btn-linkedin': { tpl: 'Button', q: 'l=LinkedIn&c=cyan&solid=1' },
  'btn-x': { tpl: 'Button', q: 'l=X%20%2F%20Twitter&c=lime' },
  'btn-mail': { tpl: 'Button', q: 'l=Email&c=coral' },
  'btn-blog': { tpl: 'Button', q: 'l=Blog&c=lime' },
  'btn-book': { tpl: 'Button', q: 'l=Book%2030%20min&c=cyan' },
};

const profile = mkdtempSync(join(tmpdir(), 'vis-'));
function dump(job) {
  const url = pathToFileURL(join(here, 'templates', `${job.tpl}.html`)).href + (job.q ? `?${job.q}` : '');
  return execFileSync(browser, ['--headless=new', '--disable-gpu', '--no-first-run', `--user-data-dir=${profile}`,
    '--virtual-time-budget=1500', '--dump-dom', url], { encoding: 'utf8', maxBuffer: 1 << 26, stdio: ['ignore', 'pipe', 'ignore'] });
}

function extract(html) {
  html = html.replace(/<script[\s\S]*?<\/script>/g, '');
  const style = (html.match(/<style>([\s\S]*?)<\/style>/) || [, ''])[1]
    .replace(/^\s*html,body\{[^}]*\}\s*$/m, '').replace(/^\s*svg\{display:block[^}]*\}\s*$/m, '').trim();
  const m = html.match(/<svg\b[\s\S]*<\/svg>/);
  if (!m) throw new Error('no <svg> in rendered DOM');
  let svg = m[0];
  const vb = svg.match(/viewBox="0 0 ([\d.]+) ([\d.]+)"/);
  const label = (svg.match(/aria-label="([^"]*)"/) || [, ''])[1];
  svg = svg.replace(/<svg\b/, `<svg xmlns="http://www.w3.org/2000/svg" width="${vb[1]}" height="${vb[2]}"`)
    .replace(/&nbsp;/g, '&#160;')
    .replace(/<rect class="(frame|edge)"/g, '<rect rx="16" class="$1"');
  const inner = svg.replace(/^(<svg\b[^>]*>)/, `$1<title>${label}</title>`);
  return { style, svg: inner };
}

function theme(name) {
  const v = { ...THEMES[name], ...FONTS };
  return ':root{' + Object.entries(v).map(([k, x]) => `--${k}:${x}`).join(';') + '}';
}

const only = process.argv.slice(2);
for (const t of Object.keys(THEMES)) mkdirSync(join(root, 'assets', t), { recursive: true });
for (const [name, job] of Object.entries(JOBS)) {
  if (only.length && !only.includes(name)) continue;
  const { style, svg } = extract(dump(job));
  for (const t of Object.keys(THEMES)) {
    const out = svg.replace(/^(<svg\b[^>]*>)(<title>[\s\S]*?<\/title>)/, `$1$2<style>${theme(t)}\n${style}</style>`);
    writeFileSync(join(root, 'assets', t, `${name}.svg`), out);
  }
  console.log('built', name);
}
