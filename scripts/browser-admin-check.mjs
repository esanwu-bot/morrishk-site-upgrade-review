// Headless browser check for Keycloak Admin Console (KC-02/KC-03).
// Uses an existing Playwright Core installation and cached Chromium headless shell;
// no secret is printed or written to evidence.
import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const ROOT = path.resolve(__dirname, '..');
const EVIDENCE = path.join(ROOT, 'evidence');
const SECRET_FILE = 'F:\\DsBit-Keycloak\\secrets\\local-secrets.env';
const BASE = 'http://127.0.0.1:8081';

function loadEnv(file) {
  const out = {};
  for (const line of fs.readFileSync(file, 'utf8').split(/\r?\n/)) {
    if (!line.trim() || line.trim().startsWith('#') || !line.includes('=')) continue;
    const i = line.indexOf('=');
    out[line.slice(0, i).trim()] = line.slice(i + 1).trim();
  }
  return out;
}

function loadPlaywrightCore() {
  const candidates = [
    process.env.PLAYWRIGHT_CORE_PATH,
    path.join(os.homedir(), 'AppData', 'Roaming', 'npm', 'node_modules', '@playwright', 'cli', 'node_modules', 'playwright-core'),
    'E:\\workspace\\pomacms\\mech_exam_system\\e2e\\node_modules\\playwright-core',
  ].filter(Boolean);
  for (const c of candidates) {
    try { return createRequire(path.join(c, 'package.json'))(c); } catch (_) { /* try next */ }
  }
  throw new Error('playwright-core not found in known locations; set PLAYWRIGHT_CORE_PATH');
}

function findChromium() {
  const candidates = [
    process.env.DSBIT_CHROMIUM_EXECUTABLE,
    path.join(os.homedir(), 'AppData', 'Local', 'ms-playwright'),
  ];
  const direct = candidates[0];
  if (direct && fs.existsSync(direct)) return direct;
  const base = candidates[1];
  if (fs.existsSync(base)) {
    for (const name of fs.readdirSync(base)) {
      if (!name.startsWith('chromium_headless_shell-')) continue;
      const exe = path.join(base, name, 'chrome-headless-shell-win64', 'chrome-headless-shell.exe');
      if (fs.existsSync(exe)) return exe;
    }
  }
  return undefined;
}

async function main() {
  const secrets = loadEnv(SECRET_FILE);
  const username = secrets.KC_BOOTSTRAP_ADMIN_USERNAME;
  const password = secrets.KC_BOOTSTRAP_ADMIN_PASSWORD;
  if (!username || !password) throw new Error('local admin credentials missing from protected secret file');
  fs.mkdirSync(EVIDENCE, { recursive: true });
  const result = { base_url: BASE, checks: {} };
  const { chromium } = loadPlaywrightCore();
  const executablePath = findChromium();
  const browser = await chromium.launch({ headless: true, executablePath });
  try {
    const context = await browser.newContext({ viewport: { width: 1440, height: 900 } });
    const page = await context.newPage();
    const resp = await page.goto(`${BASE}/admin/`, { waitUntil: 'networkidle', timeout: 60000 });
    result.checks['KC-02'] = {
      http_status: resp ? resp.status() : null,
      url_after_navigation: page.url(),
      title: await page.title(),
      body_has_keycloak: (await page.content()).toLowerCase().includes('keycloak'),
      screenshot: 'evidence/KC-02_admin_login_page.png',
    };
    await page.screenshot({ path: path.join(EVIDENCE, 'KC-02_admin_login_page.png'), fullPage: true });

    await page.fill('#username', username);
    await page.fill('#password', password);
    await page.click('#kc-login');
    await page.waitForURL('**/admin/master/console/**', { timeout: 60000 });
    await page.waitForLoadState('networkidle', { timeout: 60000 }).catch(() => {});
    await page.waitForTimeout(1500);
    const bodyText = await page.locator('body').innerText();
    result.checks['KC-03'] = {
      url_after_login: page.url(),
      title: await page.title(),
      logged_in: page.url().includes('/admin/master/console'),
      body_excerpt: bodyText.replace(/\s+/g, ' ').slice(0, 500),
      screenshot: 'evidence/KC-03_admin_console_logged_in.png',
    };
    await page.screenshot({ path: path.join(EVIDENCE, 'KC-03_admin_console_logged_in.png'), fullPage: true });
    await context.close();
  } finally {
    await browser.close();
  }
  result.ok = Boolean(result.checks['KC-02'].http_status === 200 && result.checks['KC-03'].logged_in);
  fs.writeFileSync(path.join(EVIDENCE, 'browser_admin_check.json'), JSON.stringify(result, null, 2) + '\n', 'utf8');
  console.log(JSON.stringify({ ok: result.ok, kc02_status: result.checks['KC-02'].http_status, kc03_logged_in: result.checks['KC-03'].logged_in }));
  if (!result.ok) process.exit(1);
}

main().catch((err) => { console.error(err.stack || String(err)); process.exit(2); });