// Guards the pages Westalytics is allowed to edit automatically. It scans the
// exact file areas approved in the Westalytics repository mapping and fails on
// damage an automated text edit could plausibly cause: undecodable UTF-8,
// duplicate or missing <title>/<h1>, a lost meta description, an unbalanced
// HTML comment, or an internal link between these pages that no longer
// resolves. Node built-ins only; run from anywhere: node scripts/validate-westalytics-surface.mjs
import { existsSync, readdirSync, readFileSync, statSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { posix } from 'node:path';

const repositoryRoot = resolve(import.meta.dirname, '..');

const fixedPages = [
  'index.html',
  'start-here/index.html',
  'business-signup/index.html',
  'family-signup/index.html',
  'central/index.html',
  'plenipo/index.html',
  '8-west-it-365/index.html',
  'trail/index.html',
  'services.html',
  'service-area.html',
  'pricing.html',
  'privacy.html',
  'signin.html',
  '404.html',
  'blog/index.html',
];
const postsRoot = 'blog/posts';

const failures = [];

function collectPages() {
  const pages = [];
  for (const page of fixedPages) {
    if (existsSync(join(repositoryRoot, page))) {
      pages.push(page);
    } else {
      failures.push(`${page}: allowlisted page is missing`);
    }
  }
  const postsDirectory = join(repositoryRoot, postsRoot);
  if (!existsSync(postsDirectory)) {
    failures.push(`${postsRoot}: allowlisted directory is missing`);
    return pages;
  }
  const walk = (relative) => {
    for (const entry of readdirSync(join(repositoryRoot, relative))) {
      const child = `${relative}/${entry}`;
      if (statSync(join(repositoryRoot, child)).isDirectory()) {
        walk(child);
      } else if (child.endsWith('.html')) {
        pages.push(child);
      }
    }
  };
  walk(postsRoot);
  return pages;
}

function decodeStrictUtf8(page) {
  const bytes = readFileSync(join(repositoryRoot, page));
  try {
    return new TextDecoder('utf-8', { fatal: true }).decode(bytes);
  } catch {
    failures.push(`${page}: not valid UTF-8`);
    return null;
  }
}

function checkSingletonTags(page, source) {
  const titles = source.match(/<title[\s>]/gi) || [];
  if (titles.length !== 1) {
    failures.push(`${page}: expected exactly one <title>, found ${titles.length}`);
  } else {
    const text = source.match(/<title[^>]*>([\s\S]*?)<\/title>/i);
    if (!text || !text[1].trim()) {
      failures.push(`${page}: <title> is empty or unclosed`);
    }
  }
  const headings = source.match(/<h1[\s>]/gi) || [];
  if (headings.length !== 1) {
    failures.push(`${page}: expected exactly one <h1>, found ${headings.length}`);
  }
  const descriptions = source.match(/<meta\b[^>]*name\s*=\s*["']description["'][^>]*>/gi) || [];
  if (descriptions.length !== 1) {
    failures.push(`${page}: expected exactly one meta description, found ${descriptions.length}`);
  } else {
    const content = descriptions[0].match(/content\s*=\s*(?:"([^"]*)"|'([^']*)')/i);
    if (!content || !(content[1] || content[2] || '').trim()) {
      failures.push(`${page}: meta description has no content`);
    }
  }
}

function checkBalancedComments(page, source) {
  let position = 0;
  let open = -1;
  while (position < source.length) {
    const nextOpen = source.indexOf('<!--', position);
    const nextClose = source.indexOf('-->', position);
    if (nextOpen === -1 && nextClose === -1) {
      break;
    }
    if (nextClose === -1 || (nextOpen !== -1 && nextOpen < nextClose)) {
      if (open !== -1) {
        failures.push(`${page}: HTML comment opened again before the one at offset ${open} closed`);
        return;
      }
      open = nextOpen;
      position = nextOpen + 4;
    } else {
      if (open === -1) {
        failures.push(`${page}: stray comment close at offset ${nextClose}`);
        return;
      }
      open = -1;
      position = nextClose + 3;
    }
  }
  if (open !== -1) {
    failures.push(`${page}: HTML comment at offset ${open} never closes`);
  }
}

function checkInternalLinks(page, source) {
  for (const match of source.matchAll(/href\s*=\s*["']([^"']+)["']/gi)) {
    const raw = match[1].trim();
    if (/^(https?:)?\/\//i.test(raw) || /^(mailto:|tel:|data:|javascript:|#)/i.test(raw)) {
      continue;
    }
    const withoutFragment = raw.split('#')[0].split('?')[0];
    if (!withoutFragment) {
      continue;
    }
    let target = withoutFragment.startsWith('/')
      ? withoutFragment.slice(1)
      : posix.join(posix.dirname(page), withoutFragment);
    target = posix.normalize(target).replace(/\/+$/, '');
    if (target.startsWith('..')) {
      continue;
    }
    // The site is fully static, so every internal URL must map to a file:
    // directory links serve index.html, and .htaccess lets extensionless
    // links serve the matching .html file.
    const candidates =
      target === '.' || target === ''
        ? ['index.html']
        : withoutFragment.endsWith('/')
          ? [`${target}/index.html`]
          : posix.basename(target).includes('.')
            ? [target]
            : [`${target}/index.html`, `${target}.html`, target];
    if (!candidates.some((candidate) => existsSync(join(repositoryRoot, candidate)))) {
      failures.push(`${page}: internal link "${raw}" resolves to missing ${candidates[0]}`);
    }
  }
}

const pages = collectPages();
for (const page of pages) {
  const source = decodeStrictUtf8(page);
  if (source === null) {
    continue;
  }
  checkSingletonTags(page, source);
  checkBalancedComments(page, source);
  checkInternalLinks(page, source);
}

if (failures.length > 0) {
  process.stderr.write(`${failures.join('\n')}\n`);
  process.exitCode = 1;
} else {
  process.stdout.write(
    `PASS: ${pages.length} pages checked (single title/h1/meta description, balanced comments, internal links resolve).\n`
  );
}
