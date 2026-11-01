// Screenshots the 8westit.com pages served at 127.0.0.1:8080 at desktop, tablet and phone width,
// in viewport-sized slices, and writes report.json with links, overflow, errors and page weight.
// Runs inside claude-pw-php:1.62.0 with --network none; Google Fonts are served from /fonts.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const BASE = process.env.BASE || 'http://127.0.0.1:8080';
const OUT = process.env.OUT;
const ONLY = process.env.ONLY ? process.env.ONLY.split(',') : null;
const FONT_CSS = fs.readFileSync('/fonts/inter.css');
const CONSENT_KEY = '8westit.analytics-consent.v1';

const PAGES = [
  ['home', '/'], ['free-trial', '/start-here/'], ['business-signup', '/business-signup/'],
  ['family-signup', '/family-signup/'], ['pricing', '/pricing.html'], ['services', '/services.html'],
  ['service-area', '/service-area.html'], ['it365', '/8-west-it-365/'], ['trail', '/trail/'],
  ['plenipo', '/plenipo/'], ['signin', '/signin.html'], ['privacy', '/privacy.html'], ['404', '/404.html'],
  ['blog', '/blog/'], ['milepost', '/milepost/'], ['safeharbor', '/safeharbor/'], ['coastmark', '/coastmark/'],
  ['logbook', '/logbook/'], ['cloudline', '/cloudline/'], ['control-panel', '/control-panel/'],
  ['id', '/8-west-id/'], ['central', '/central/'],
].filter(([name]) => !ONLY || ONLY.includes(name));

const WIDTHS = [
  { name: 'desktop', width: 1440, height: 900, scale: 1 },
  { name: 'tablet', width: 820, height: 1180, scale: 1 },
  { name: 'phone', width: 390, height: 844, scale: 2, mobile: true },
];

async function newContext(browser, w, firstVisit) {
  const ctx = await browser.newContext({
    viewport: { width: w.width, height: w.height }, deviceScaleFactor: w.scale,
    isMobile: !!w.mobile, hasTouch: !!w.mobile, reducedMotion: 'reduce',
  });
  await ctx.route((url) => !url.href.startsWith(BASE), async (route) => {
    const u = route.request().url();
    if (u.startsWith('https://fonts.googleapis.com/css2')) return route.fulfill({ body: FONT_CSS, contentType: 'text/css' });
    if (u.startsWith('https://fonts.gstatic.com/')) {
      const p = path.join('/fonts/gstatic', new URL(u).pathname);
      if (fs.existsSync(p)) return route.fulfill({ path: p, contentType: 'font/woff2', headers: { 'access-control-allow-origin': '*' } });
    }
    return route.abort();
  });
  if (!firstVisit) await ctx.addInitScript((key) => { try { localStorage.setItem(key, 'denied'); } catch (e) {} }, CONSENT_KEY);
  return ctx;
}

async function settle(page) {
  await page.evaluate(() => document.fonts && document.fonts.ready);
  await page.evaluate(async () => {
    for (let y = 0; y < document.documentElement.scrollHeight; y += 500) {
      window.scrollTo(0, y);
      await new Promise((r) => setTimeout(r, 40));
    }
    document.querySelectorAll('.reveal').forEach((el) => el.classList.add('is-visible'));
    window.scrollTo(0, 0);
  });
  await page.waitForTimeout(250);
}

async function slices(page, file, w) {
  const total = await page.evaluate(() => Math.ceil(document.documentElement.scrollHeight));
  const names = [];
  for (let y = 0, i = 1; y < total && i <= 40; y += w.height, i++) {
    const name = `${file}-${String(i).padStart(2, '0')}.png`;
    await page.screenshot({ path: path.join(OUT, name), fullPage: true, clip: { x: 0, y, width: w.width, height: Math.min(w.height, total - y) } });
    names.push(name);
  }
  return { total, names };
}

async function facts(page, w) {
  return page.evaluate((vh) => {
    const visible = (el) => { const r = el.getBoundingClientRect(); const s = getComputedStyle(el); return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none'; };
    const text = (el) => (el.innerText || el.getAttribute('aria-label') || '').replace(/\s+/g, ' ').trim().slice(0, 80);
    const links = [...document.querySelectorAll('a[href]')];
    const idLinks = links.filter((a) => a.href.includes('id.8westit.com') || a.href.includes('/business-signup') || a.href.includes('/family-signup') || a.href.includes('/start-here'))
      .map((a) => ({ text: text(a), href: a.getAttribute('href'), visible: visible(a), y: Math.round(a.getBoundingClientRect().top + window.scrollY) }));
    const fold = [...document.querySelectorAll('a[href], button')].filter((el) => visible(el) && el.getBoundingClientRect().top < vh)
      .map((el) => ({ text: text(el), href: el.getAttribute('href') || '(button)' })).filter((x) => x.text);
    const res = performance.getEntriesByType('resource').map((r) => ({ name: r.name.replace(location.origin, ''), bytes: r.encodedBodySize || 0 }));
    const nav = performance.getEntriesByType('navigation')[0];
    return {
      title: document.title, h1: [...document.querySelectorAll('h1')].map(text),
      overflowX: document.documentElement.scrollWidth - document.documentElement.clientWidth,
      bytes: res.reduce((a, r) => a + r.bytes, 0) + (nav ? nav.encodedBodySize : 0),
      heaviest: res.sort((a, b) => b.bytes - a.bytes).slice(0, 5),
      signupLinks: idLinks, aboveFold: fold.slice(0, 25),
    };
  }, w.height);
}

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch();
  const report = [];
  for (const w of WIDTHS) {
    const ctx = await newContext(browser, w, false);
    const page = await ctx.newPage();
    for (const [name, url] of PAGES) {
      const errors = [];
      const onError = (e) => errors.push(String(e).slice(0, 200));
      const onConsole = (m) => { if (m.type() === 'error' && !/ERR_FAILED|net::/.test(m.text())) errors.push(m.text().slice(0, 200)); };
      page.on('pageerror', onError); page.on('console', onConsole);
      const resp = await page.goto(BASE + url, { waitUntil: 'networkidle', timeout: 30000 }).catch(() => null);
      await settle(page);
      const shot = await slices(page, `${name}--${w.name}`, w);
      report.push({ page: name, url, width: w.name, status: resp ? resp.status() : 0, height: shot.total, slices: shot.names, errors, ...(await facts(page, w)) });
      if (w.mobile && ['home', 'pricing', 'free-trial'].includes(name)) {
        const toggle = await page.$('.nav-toggle');
        if (toggle && await toggle.isVisible()) {
          await toggle.click();
          await page.waitForTimeout(250);
          await page.screenshot({ path: path.join(OUT, `${name}--${w.name}-menu-open.png`) });
          await toggle.click().catch(() => {});
        }
      }
      page.off('pageerror', onError); page.off('console', onConsole);
    }
    await ctx.close();
    if (!ONLY || ONLY.includes('home')) {
      const first = await newContext(browser, w, true);
      const p = await first.newPage();
      await p.goto(BASE + '/', { waitUntil: 'networkidle' }).catch(() => null);
      await p.evaluate(() => document.fonts && document.fonts.ready);
      await p.waitForTimeout(300);
      await p.screenshot({ path: path.join(OUT, `home-first-visit--${w.name}.png`) });
      await first.close();
    }
  }
  fs.writeFileSync(path.join(OUT, 'report.json'), JSON.stringify(report, null, 1));
  await browser.close();
  console.log(`captured ${report.length} page renders into ${OUT}`);
})().catch((e) => { console.error(e); process.exit(1); });
