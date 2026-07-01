const http = require('http');
const path = require('path');
const fs = require('fs');
const { URL } = require('url');
const {
  ADMIN_DIR,
  generateSite,
  readPosts,
  savePost,
  slugify
} = require('./lib/blog-core');

const HOST = '127.0.0.1';
const PORT = Number(process.env.BLOG_ADMIN_PORT || 8787);
const MAX_BODY_BYTES = 3 * 1024 * 1024;

const MIME_TYPES = {
  '.html': 'text/html; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.webp': 'image/webp'
};

function sendJson(response, statusCode, payload) {
  response.writeHead(statusCode, {
    'Content-Type': 'application/json; charset=utf-8',
    'Cache-Control': 'no-store'
  });
  response.end(JSON.stringify(payload, null, 2));
}

function sendText(response, statusCode, contents, contentType = 'text/plain; charset=utf-8') {
  response.writeHead(statusCode, {
    'Content-Type': contentType,
    'Cache-Control': 'no-store'
  });
  response.end(contents);
}

function readRequestBody(request) {
  return new Promise((resolve, reject) => {
    let bytes = 0;
    const chunks = [];

    request.on('data', (chunk) => {
      bytes += chunk.length;
      if (bytes > MAX_BODY_BYTES) {
        reject(new Error('Request body is too large.'));
        request.destroy();
        return;
      }
      chunks.push(chunk);
    });

    request.on('end', () => {
      const rawBody = Buffer.concat(chunks).toString('utf8');
      if (!rawBody) {
        resolve({});
        return;
      }

      try {
        resolve(JSON.parse(rawBody));
      } catch (error) {
        reject(new Error('Invalid JSON body.'));
      }
    });

    request.on('error', reject);
  });
}

function resolveStaticPath(urlPathname) {
  const pathname = urlPathname === '/' ? '/index.html' : urlPathname;
  const filePath = path.resolve(ADMIN_DIR, `.${decodeURIComponent(pathname)}`);
  if (!filePath.startsWith(`${ADMIN_DIR}${path.sep}`) && filePath !== path.join(ADMIN_DIR, 'index.html')) {
    return null;
  }
  return filePath;
}

function serveStatic(request, response, url) {
  const filePath = resolveStaticPath(url.pathname);
  if (!filePath || !fs.existsSync(filePath) || !fs.statSync(filePath).isFile()) {
    sendText(response, 404, 'Not found');
    return;
  }

  const contentType = MIME_TYPES[path.extname(filePath).toLowerCase()] || 'application/octet-stream';
  response.writeHead(200, {
    'Content-Type': contentType,
    'Cache-Control': 'no-store'
  });
  fs.createReadStream(filePath).pipe(response);
}

async function handleApi(request, response, url) {
  if (request.method === 'GET' && url.pathname === '/api/posts') {
    sendJson(response, 200, { posts: readPosts() });
    return;
  }

  if (request.method === 'POST' && url.pathname === '/api/posts') {
    const body = await readRequestBody(request);
    const post = savePost(body.post || {}, body.originalSlug || '');
    sendJson(response, 200, { post });
    return;
  }

  if (request.method === 'POST' && url.pathname === '/api/slug') {
    const body = await readRequestBody(request);
    sendJson(response, 200, { slug: slugify(body.value || '') });
    return;
  }

  if (request.method === 'POST' && url.pathname === '/api/generate') {
    const result = generateSite(new Date());
    sendJson(response, 200, result);
    return;
  }

  sendJson(response, 404, { error: 'API route not found.' });
}

const server = http.createServer(async (request, response) => {
  try {
    const url = new URL(request.url, `http://${HOST}:${PORT}`);

    if (url.pathname.startsWith('/api/')) {
      await handleApi(request, response, url);
      return;
    }

    serveStatic(request, response, url);
  } catch (error) {
    sendJson(response, 500, { error: error.message || 'Unexpected server error.' });
  }
});

server.listen(PORT, HOST, () => {
  console.log(`8 West IT blog admin running at http://${HOST}:${PORT}`);
  console.log('Press Ctrl+C to stop.');
});
