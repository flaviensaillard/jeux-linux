import { defineConfig, type Plugin } from 'vite';
import react from '@vitejs/plugin-react';
import fs from 'node:fs';
import path from 'node:path';

/**
 * Middleware optionnel pour Linux Mint :
 * Si l'utilisateur lance le jeu en local avec CORRUPTED_SCHOOL_DIR et/ou CLUB_LIBERTE_DIR,
 * /api/local-video?source=academy|club&rel=... diffuse directement ses fichiers vidéo (.mp4/.webm)
 * sans jamais devoir les copier dans le dépôt Git.
 */
function localVideoPlugin(): Plugin {
  return {
    name: 'local-video-streamer',
    configureServer(server) {
      server.middlewares.use('/api/local-video', (req, res) => {
        try {
          const reqUrl = new URL(req.url || '', 'http://localhost');
          const source = reqUrl.searchParams.get('source');
          const rel = reqUrl.searchParams.get('rel') || '';
          const customBase = reqUrl.searchParams.get('base');
          const envBase =
            source === 'academy'
              ? process.env.CORRUPTED_SCHOOL_DIR
              : source === 'club'
                ? process.env.CLUB_LIBERTE_DIR
                : '';
          const baseDir = customBase || envBase;
          if (!baseDir) {
            res.statusCode = 404;
            res.end(JSON.stringify({ error: 'Local folder not configured' }));
            return;
          }
          const resolvedBase = path.resolve(baseDir);
          const target = path.resolve(resolvedBase, rel);
          if (!target.startsWith(resolvedBase) || !fs.existsSync(target) || fs.statSync(target).isDirectory()) {
            res.statusCode = 404;
            res.end('Not found');
            return;
          }
          const ext = path.extname(target).toLowerCase();
          const mime =
            ext === '.webm'
              ? 'video/webm'
              : ext === '.mp4'
                ? 'video/mp4'
                : ext === '.ogv'
                  ? 'video/ogg'
                  : 'application/octet-stream';
          const stat = fs.statSync(target);
          const range = req.headers.range;
          if (range) {
            const [startStr, endStr] = range.replace(/bytes=/, '').split('-');
            const start = parseInt(startStr, 10);
            const end = endStr ? parseInt(endStr, 10) : stat.size - 1;
            res.writeHead(206, {
              'Content-Range': `bytes ${start}-${end}/${stat.size}`,
              'Accept-Ranges': 'bytes',
              'Content-Length': end - start + 1,
              'Content-Type': mime,
            });
            fs.createReadStream(target, { start, end }).pipe(res);
          } else {
            res.writeHead(200, {
              'Content-Length': stat.size,
              'Content-Type': mime,
            });
            fs.createReadStream(target).pipe(res);
          }
        } catch {
          res.statusCode = 500;
          res.end('Stream error');
        }
      });
    },
  };
}

export default defineConfig({
  plugins: [react(), localVideoPlugin()],
  server: {
    host: '0.0.0.0',
    port: 5173,
    allowedHosts: true,
  },
  preview: {
    host: '0.0.0.0',
    port: 4173,
    allowedHosts: true,
  },
});
