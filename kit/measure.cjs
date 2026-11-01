// First-screen measurements for the 8westit.com redesign spec (SPEC.md section 0, "Budget rule").
// For each page, viewport and analytics-prompt state, records where the signup controls sit relative to the
// viewport and the prompt, plus horizontal overflow, the Inter check, the last stylesheet, Google Fonts requests,
// header height and H1 size. Writes metrics.json into $OUT. Runs inside claude-pw-php:1.62.0, no network.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const BASE = process.env.BASE || 'http://127.0.0.1';
const OUT = process.env.OUT;
const ONLY = process.env.ONLY ? process.env.ONLY.split(',') : null;
const CONSENT_KEY = '8westit.analytics-consent.v1';
const PAGES = [
  ['home', '/'], ['free-trial', '/start-here/'], ['business-signup', '/business-signup/'], ['family-signup', '/family-signup/'],
  ['pricing', '/pricing.html'], ['it365', '/8-west-it-365/'], ['services', '/services.html'], ['service-area', '/service-area.html'],
  ['privacy', '/privacy.html'], ['404', '/404.html'], ['signin', '/signin.html'], ['trail', '/trail/'], ['blog', '/blog/'],
  ['milepost', '/milepost/'], ['plenipo', '/plenipo/'],
].filter(([name]) => !ONLY || ONLY.includes(name));
const SIZES = [[1440, 900], [820, 1180], [390, 844], [375, 667], [360, 740], [360, 640], [320, 568]];
const CTA = 'a[href*="business-signup"],a[href*="family-signup"],a[href*="customer-signup.php"],a[href*="signup.php?plan="],'
  + 'a[href="#pricing"],a[href$="#pricing"],a[href*="#msp-plans"],a[href="/start-here/"],a[href="#start"],a[href="#plans"],a[href="#packages"]';

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const fontCss = fs.existsSync('/fonts/inter.css') ? fs.readFileSync('/fonts/inter.css') : null;
  const browser = await chromium.launch();
  const rows = [];
  for (const [w, h] of SIZES) {
    for (const prompt of ['open', 'closed']) {
      const ctx = await browser.newContext({ viewport: { width: w, height: h }, deviceScaleFactor: 1, isMobile: w < 500, hasTouch: w < 500, reducedMotion: 'reduce' });
      let googleFonts = 0;
      await ctx.route((url) => !url.href.startsWith(BASE), async (route) => {
        const u = route.request().url();
        if (/fonts\.(googleapis|gstatic)\.com/.test(u)) {
          googleFonts++;
          if (fontCss && u.startsWith('https://fonts.googleapis.com/css2')) return route.fulfill({ body: fontCss, contentType: 'text/css' });
          const p = path.join('/fonts/gstatic', new URL(u).pathname);
          if (fs.existsSync(p)) return route.fulfill({ path: p, contentType: 'font/woff2', headers: { 'access-control-allow-origin': '*' } });
        }
        return route.abort();
      });
      if (prompt === 'closed') await ctx.addInitScript((key) => { try { localStorage.setItem(key, 'denied'); } catch (e) {} }, CONSENT_KEY);
      const page = await ctx.newPage();
      for (const [name, url] of PAGES) {
        googleFonts = 0;
        const resp = await page.goto(BASE + url, { waitUntil: 'networkidle', timeout: 30000 }).catch(() => null);
        await page.evaluate(() => document.fonts && document.fonts.ready);
        await page.waitForTimeout(150);
        const m = await page.evaluate(({ sel, vh }) => {
          const visible = (el) => { const r = el.getBoundingClientRect(); const s = getComputedStyle(el); return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none' && s.opacity !== '0'; };
          const consent = document.querySelector('.analytics-consent');
          const c = consent && visible(consent) ? consent.getBoundingClientRect() : null;
          const ctas = [...document.querySelectorAll(sel)].filter(visible).map((a) => {
            const r = a.getBoundingClientRect();
            return { text: (a.innerText || a.getAttribute('aria-label') || '').replace(/\s+/g, ' ').trim().slice(0, 48), href: a.getAttribute('href'),
              top: Math.round(r.top), bottom: Math.round(r.bottom), inHeader: !!a.closest('header') };
          });
          const first = ctas.filter((x) => x.top < vh && !x.inHeader);
          const head = document.querySelector('header');
          const h1 = document.querySelector('h1');
          const sheets = [...document.querySelectorAll('head link[rel="stylesheet"]')].map((l) => l.getAttribute('href'));
          return {
            consentTop: c ? Math.round(c.top) : null, consentHeight: c ? Math.round(c.height) : null,
            firstScreen: first, headerCtas: ctas.filter((x) => x.inHeader && x.top < vh),
            minGap: c && first.length ? Math.min(...first.map((x) => Math.round(c.top - x.bottom))) : null,
            overflowX: document.documentElement.scrollWidth - document.documentElement.clientWidth,
            // document.fonts.check() is also true when no Inter face is declared at all, so report real loads.
            inter: document.fonts ? [...document.fonts].some((f) => f.family.replace(/["']/g, '') === 'Inter' && f.status === 'loaded') : null,
            bodyFont: getComputedStyle(document.body).fontFamily.slice(0, 60),
            lastSheet: sheets[sheets.length - 1] || null,
            headerHeight: head ? Math.round(head.getBoundingClientRect().height) : null,
            h1Size: h1 ? getComputedStyle(h1).fontSize : null,
          };
        }, { sel: CTA, vh: h });
        rows.push({ page: name, size: `${w}x${h}`, prompt, status: resp ? resp.status() : 0, googleFonts, ...m });
      }
      await ctx.close();
    }
  }
  fs.writeFileSync(path.join(OUT, 'metrics.json'), JSON.stringify(rows, null, 1));
  await browser.close();
  console.log(`measured ${rows.length} page states into ${OUT}/metrics.json`);
})().catch((e) => { console.error(e); process.exit(1); });
