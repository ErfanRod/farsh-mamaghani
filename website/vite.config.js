import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const sharedProductsDir = path.resolve(__dirname, '../products');

const MIME_TYPES = {
  '.json': 'application/json; charset=utf-8',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.png': 'image/png',
  '.webp': 'image/webp',
  '.svg': 'image/svg+xml',
  '.gif': 'image/gif',
};

function sharedProductsPlugin() {
  return {
    name: 'shared-products-bridge',
    configureServer(server) {
      server.middlewares.use('/products', (req, res, next) => {
        const cleanUrl = (req.url || '/').split('?')[0];
        const decodedPath = decodeURIComponent(cleanUrl).replace(/^\/+/, '');
        const fullPath = path.resolve(sharedProductsDir, decodedPath);

        if (!fullPath.startsWith(sharedProductsDir)) {
          res.statusCode = 403;
          res.end('Forbidden');
          return;
        }

        if (fs.existsSync(fullPath) && fs.statSync(fullPath).isFile()) {
          const ext = path.extname(fullPath).toLowerCase();
          res.setHeader('Content-Type', MIME_TYPES[ext] || 'application/octet-stream');
          res.setHeader('Cache-Control', 'no-store, no-cache, must-revalidate');
          fs.createReadStream(fullPath).pipe(res);
          return;
        }
        next();
      });
    },
    closeBundle() {
      const targetDir = path.resolve(__dirname, 'dist/products');
      if (fs.existsSync(sharedProductsDir)) {
        fs.mkdirSync(targetDir, { recursive: true });
        fs.cpSync(sharedProductsDir, targetDir, { recursive: true, force: true });
      }
    },
  };
}

export default defineConfig({
  base: './',
  plugins: [react(), sharedProductsPlugin()],
});