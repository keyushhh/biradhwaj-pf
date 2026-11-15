import { defineConfig } from 'vite';
import { readFileSync, existsSync } from 'node:fs';
import { resolve } from 'node:path';

// Use the same directory-index routing in development and production preview.
// Framer's compiled modules are served verbatim rather than bundled again.
function publicationRoutes(directory, homeFile) {
  const root = resolve(directory);
  const redirects = JSON.parse(readFileSync('content/redirects.json', 'utf8'));
  return (req, res, next) => {
    let url;
    try { url = new URL(req.url, 'http://localhost'); } catch { return next(); }
    let pathname;
    try { pathname = decodeURIComponent(url.pathname); } catch { return next(); }
    const route = pathname.replace(/\/index\.html$/, '').replace(/\/$/, '') || '/';
    const destination = redirects[route] || (pathname !== route ? route : null);
    const file = route === '/' ? homeFile : resolve(root, '.' + route, 'index.html');
    if (route !== '/' && !file.startsWith(root + '/')) return next();
    if (!existsSync(file)) return next();
    if (destination) {
      res.statusCode = 308;
      res.setHeader('Location', destination + url.search);
      return res.end();
    }
    res.setHeader('Content-Type', 'text/html; charset=utf-8');
    res.end(readFileSync(file));
  };
}

export default defineConfig({
  appType: 'mpa',
  plugins: [{
    name: 'nudge-static-routes',
    configureServer(server) {
      server.middlewares.use(publicationRoutes('public', resolve('index.html')));
    },
    configurePreviewServer(server) {
      server.middlewares.use(publicationRoutes('dist', resolve('dist/index.html')));
    },
    generateBundle() {
      this.emitFile({type: 'asset', fileName: 'index.html', source: readFileSync('index.html', 'utf8')});
    },
  }],
  build: { rollupOptions: { input: 'scripts/build-entry.js' } },
});
