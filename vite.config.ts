import { defineConfig, type Plugin } from 'vite';
import react from '@vitejs/plugin-react';
import fs from 'node:fs';
import path from 'node:path';
import type { IncomingMessage } from 'node:http';

function readJsonBody(req: IncomingMessage): Promise<Record<string, unknown>> {
  return new Promise((resolve, reject) => {
    const chunks: Buffer[] = [];
    req.on('data', (c: Buffer) => chunks.push(c));
    req.on('end', () => {
      try {
        const text = Buffer.concat(chunks).toString('utf8');
        resolve(text ? (JSON.parse(text) as Record<string, unknown>) : {});
      } catch (err) {
        reject(err);
      }
    });
    req.on('error', reject);
  });
}

function resolveGirlpacksDir(customDir?: string | null): string {
  const raw = customDir?.trim() || './girlpacks';
  return path.isAbsolute(raw) ? path.resolve(raw) : path.resolve(process.cwd(), raw);
}

/**
 * Middleware local pour Linux Mint & Développement :
 * 1. /api/local-video : diffuse les vidéos locales (.mp4/.webm) sans jamais les copier dans Git
 * 2. /api/girlpacks : lit, sauvegarde et exporte les fiches éditables `girlpacks/<id>/fiche.json`
 * 3. /api/girlpack-asset : sert les portraits locaux placés dans `girlpacks/<id>/portraits/`
 */
function localGameBridgePlugin(): Plugin {
  return {
    name: 'local-game-bridge',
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
          const baseDir =
            source === 'girlpacks'
              ? resolveGirlpacksDir(customBase)
              : customBase || envBase;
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

      // 1b. Liste intelligente et bidirectionnelle des vidéos locales d'une fille
      server.middlewares.use('/api/girl-videos', (req, res) => {
        res.setHeader('Content-Type', 'application/json; charset=utf-8');
        try {
          const reqUrl = new URL(req.url || '', 'http://localhost');
          const girlId = reqUrl.searchParams.get('girlId') || '';
          const diskFolder = reqUrl.searchParams.get('diskFolder') || girlId;
          const fullName = reqUrl.searchParams.get('fullName') || '';
          const context = reqUrl.searchParams.get('context') === 'academy' ? 'academy' : 'club';
          const otherContext = context === 'academy' ? 'club' : 'academy';
          const hint = (reqUrl.searchParams.get('hint') || '').toLowerCase();

          const gpDir = resolveGirlpacksDir(reqUrl.searchParams.get('girlpacksDir'));
          const acadBase = reqUrl.searchParams.get('academyDir') || process.env.CORRUPTED_SCHOOL_DIR || '';
          const clubBase = reqUrl.searchParams.get('clubDir') || process.env.CLUB_LIBERTE_DIR || '';

          const videoExts = new Set(['.mp4', '.webm', '.ogv', '.mov', '.m4v']);
          const collectVideos = (rootDir: string, scanDir: string, source: string, baseParam: string, side: string) => {
            const out: Array<{ url: string; name: string; side: string; score: number }> = [];
            if (!scanDir || !fs.existsSync(scanDir)) return out;
            const walk = (cur: string) => {
              for (const entry of fs.readdirSync(cur, { withFileTypes: true })) {
                const full = path.join(cur, entry.name);
                // Support symlinks vers vidéos ou dossiers
                let isDir = entry.isDirectory();
                let isFile = entry.isFile();
                if (entry.isSymbolicLink()) {
                  try {
                    const st = fs.statSync(full);
                    isDir = st.isDirectory();
                    isFile = st.isFile();
                  } catch {
                    continue;
                  }
                }
                if (isDir) {
                  walk(full);
                } else if (isFile && videoExts.has(path.extname(entry.name).toLowerCase())) {
                  const rel = path.relative(path.resolve(rootDir), full);
                  const lower = rel.toLowerCase();
                  const score = hint && lower.includes(hint) ? 2 : side === context ? 1 : 0;
                  const params = new URLSearchParams({ source, rel, base: baseParam });
                  out.push({
                    url: `/api/local-video?${params.toString()}`,
                    name: entry.name,
                    side,
                    score,
                  });
                }
              }
            };
            walk(scanDir);
            return out;
          };

          const all: Array<{ url: string; name: string; side: string; score: number }> = [];
          const safeFolder = diskFolder.replace(/[^a-zA-Z0-9_-]/g, '_');

          // 1. Dossier fusionné girlpacks/<id>/videos/<context> puis <otherContext>
          all.push(
            ...collectVideos(gpDir, path.join(gpDir, safeFolder, 'videos', context), 'girlpacks', gpDir, context),
            ...collectVideos(gpDir, path.join(gpDir, safeFolder, 'videos', otherContext), 'girlpacks', gpDir, otherContext),
          );

          // 2. Repli direct vers les dossiers d'origine CorruptedSchool & Club-liberté
          if (acadBase && fs.existsSync(acadBase)) {
            const normId = girlId.replace(/^(street|custom)_/, '');
            for (const sub of ['girls', 'mothers']) {
              const cand = path.join(acadBase, sub, normId, 'vids');
              all.push(...collectVideos(acadBase, cand, 'academy', acadBase, 'academy'));
            }
          }
          if (clubBase && fs.existsSync(clubBase)) {
            const gpRoots = [path.join(clubBase, 'Girlpacks')];
            for (const entry of fs.readdirSync(clubBase, { withFileTypes: true })) {
              if (entry.isDirectory() && entry.name.endsWith('_Data')) {
                gpRoots.push(path.join(clubBase, entry.name, 'Girlpacks'));
              }
            }
            const normTarget = fullName.toLowerCase().replace(/[^a-z0-9]/g, '');
            for (const gpRoot of gpRoots) {
              if (!fs.existsSync(gpRoot)) continue;
              for (const gEntry of fs.readdirSync(gpRoot, { withFileTypes: true })) {
                if (!gEntry.isDirectory()) continue;
                const normDir = gEntry.name.toLowerCase().replace(/[^a-z0-9]/g, '');
                if (normDir === normTarget || (normTarget && normDir.includes(normTarget))) {
                  all.push(
                    ...collectVideos(clubBase, path.join(gpRoot, gEntry.name, 'videos'), 'club', clubBase, 'club'),
                  );
                }
              }
            }
          }

          // Dédupliquer et trier par pertinence (hint puis côté principal puis repli)
          const seen = new Set<string>();
          const unique = all
            .sort((a, b) => b.score - a.score)
            .filter((item) => {
              if (seen.has(item.url)) return false;
              seen.add(item.url);
              return true;
            });

          res.end(JSON.stringify({ videos: unique }));
        } catch (err) {
          res.statusCode = 500;
          res.end(JSON.stringify({ videos: [], error: err instanceof Error ? err.message : 'Scan error' }));
        }
      });

      server.middlewares.use('/api/girlpack-asset', (req, res) => {
        try {
          const reqUrl = new URL(req.url || '', 'http://localhost');
          const baseDir = resolveGirlpacksDir(reqUrl.searchParams.get('dir'));
          const girlFolder = reqUrl.searchParams.get('girl') || '';
          const relFile = reqUrl.searchParams.get('file') || '';
          const girlBase = path.resolve(baseDir, girlFolder);
          const target = path.resolve(girlBase, relFile);
          if (!target.startsWith(girlBase) || !fs.existsSync(target) || fs.statSync(target).isDirectory()) {
            res.statusCode = 404;
            res.end('Asset not found');
            return;
          }
          const ext = path.extname(target).toLowerCase();
          const mime =
            ext === '.webp'
              ? 'image/webp'
              : ext === '.png'
                ? 'image/png'
                : ext === '.jpg' || ext === '.jpeg'
                  ? 'image/jpeg'
                  : 'application/octet-stream';
          res.writeHead(200, { 'Content-Type': mime });
          fs.createReadStream(target).pipe(res);
        } catch {
          res.statusCode = 500;
          res.end('Asset error');
        }
      });

      server.middlewares.use('/api/girlpacks', async (req, res) => {
        res.setHeader('Content-Type', 'application/json; charset=utf-8');
        try {
          const reqUrl = new URL(req.url || '', 'http://localhost');
          const subPath = reqUrl.pathname;

          if (req.method === 'GET' && (subPath === '/' || subPath === '')) {
            const baseDir = resolveGirlpacksDir(reqUrl.searchParams.get('dir'));
            if (!fs.existsSync(baseDir)) {
              res.end(JSON.stringify({ dir: baseDir, exists: false, packs: [] }));
              return;
            }
            const entries = fs.readdirSync(baseDir, { withFileTypes: true });
            const packs: Array<{ folder: string; raw: string; localPortraits: Record<string, string> }> = [];

            for (const entry of entries) {
              if (!entry.isDirectory()) continue;
              const folderPath = path.join(baseDir, entry.name);
              const fichePath = path.join(folderPath, 'fiche.json');
              const fallbackConfig = path.join(folderPath, 'girl_config.json');
              const fallbackDesc = path.join(folderPath, 'Description.json');
              const targetFile = fs.existsSync(fichePath)
                ? fichePath
                : fs.existsSync(fallbackConfig)
                  ? fallbackConfig
                  : fs.existsSync(fallbackDesc)
                    ? fallbackDesc
                    : null;
              if (!targetFile) continue;

              const raw = fs.readFileSync(targetFile, 'utf8');
              const localPortraits: Record<string, string> = {};
              const portraitsDir = path.join(folderPath, 'portraits');
              if (fs.existsSync(portraitsDir)) {
                const walk = (cur: string, relPrefix: string) => {
                  for (const item of fs.readdirSync(cur, { withFileTypes: true })) {
                    if (item.isDirectory()) {
                      walk(path.join(cur, item.name), `${relPrefix}${item.name}/`);
                    } else if (/\.(webp|png|jpe?g)$/i.test(item.name)) {
                      const key = item.name.replace(/\.(webp|png|jpe?g)$/i, '').toLowerCase();
                      const url = `/api/girlpack-asset?dir=${encodeURIComponent(baseDir)}&girl=${encodeURIComponent(entry.name)}&file=${encodeURIComponent(`portraits/${relPrefix}${item.name}`)}`;
                      localPortraits[key] = url;
                    }
                  }
                };
                walk(portraitsDir, '');
              }

              packs.push({ folder: entry.name, raw, localPortraits });
            }

            res.end(JSON.stringify({ dir: baseDir, exists: true, packs }));
            return;
          }

          if (req.method === 'POST' && subPath === '/save') {
            const body = await readJsonBody(req);
            const baseDir = resolveGirlpacksDir(typeof body.dir === 'string' ? body.dir : undefined);
            const girl = body.girl as Record<string, unknown> | undefined;
            if (!girl || typeof girl.id !== 'string') {
              res.statusCode = 400;
              res.end(JSON.stringify({ error: 'Objet girl invalide' }));
              return;
            }
            const safeFolder = String(girl.diskFolder || girl.id).replace(/[^a-zA-Z0-9_-]/g, '_');
            const targetDir = path.join(baseDir, safeFolder);
            fs.mkdirSync(path.join(targetDir, 'portraits', 'academy'), { recursive: true });
            fs.mkdirSync(path.join(targetDir, 'portraits', 'club'), { recursive: true });
            fs.mkdirSync(path.join(targetDir, 'videos', 'academy'), { recursive: true });
            fs.mkdirSync(path.join(targetDir, 'videos', 'club'), { recursive: true });
            const payload = {
              format: 'corrupted-club-unified-v2',
              updatedAt: new Date().toISOString(),
              note: 'Modifiez librement age, height (cm), eyeColor, hairColor, bustType, bodyType, skinComplexion, traits, bio, etc. puis cliquez sur Recharger depuis le disque dans le jeu.',
              girl: { ...girl, diskFolder: safeFolder },
            };
            const fichePath = path.join(targetDir, 'fiche.json');
            fs.writeFileSync(fichePath, JSON.stringify(payload, null, 2), 'utf8');
            res.end(JSON.stringify({ ok: true, path: fichePath, folder: safeFolder }));
            return;
          }

          if (req.method === 'POST' && subPath === '/export-all') {
            const body = await readJsonBody(req);
            const baseDir = resolveGirlpacksDir(typeof body.dir === 'string' ? body.dir : undefined);
            const girls = Array.isArray(body.girls) ? (body.girls as Array<Record<string, unknown>>) : [];
            fs.mkdirSync(baseDir, { recursive: true });
            let count = 0;
            for (const g of girls) {
              if (!g || typeof g.id !== 'string') continue;
              const safeFolder = String(g.diskFolder || g.id).replace(/[^a-zA-Z0-9_-]/g, '_');
              const targetDir = path.join(baseDir, safeFolder);
              fs.mkdirSync(path.join(targetDir, 'portraits', 'academy'), { recursive: true });
              fs.mkdirSync(path.join(targetDir, 'portraits', 'club'), { recursive: true });
              fs.mkdirSync(path.join(targetDir, 'videos', 'academy'), { recursive: true });
              fs.mkdirSync(path.join(targetDir, 'videos', 'club'), { recursive: true });
              const payload = {
                format: 'corrupted-club-unified-v2',
                updatedAt: new Date().toISOString(),
                note: 'Modifiez librement age, height (cm), eyeColor, hairColor, bustType, bodyType, skinComplexion, traits, bio, etc. puis cliquez sur Recharger depuis le disque dans le jeu.',
                girl: { ...g, diskFolder: safeFolder },
              };
              fs.writeFileSync(path.join(targetDir, 'fiche.json'), JSON.stringify(payload, null, 2), 'utf8');
              count++;
            }
            res.end(JSON.stringify({ ok: true, dir: baseDir, count }));
            return;
          }

          res.statusCode = 404;
          res.end(JSON.stringify({ error: 'Unknown girlpacks endpoint' }));
        } catch (err) {
          res.statusCode = 500;
          res.end(JSON.stringify({ error: err instanceof Error ? err.message : 'Server error' }));
        }
      });

      // 4. Test de connexion Alpaca / Ollama local
      server.middlewares.use('/api/ai-status', async (req, res) => {
        res.setHeader('Content-Type', 'application/json; charset=utf-8');
        try {
          const reqUrl = new URL(req.url || '', 'http://localhost');
          const baseUrl = (reqUrl.searchParams.get('baseUrl') || 'http://127.0.0.1:11434').replace(/\/+$/, '');
          const controller = new AbortController();
          const timer = setTimeout(() => controller.abort(), 3500);
          try {
            const r = await fetch(`${baseUrl}/api/tags`, { signal: controller.signal });
            clearTimeout(timer);
            if (!r.ok) {
              res.end(JSON.stringify({ online: false, models: [], error: `HTTP ${r.status}` }));
              return;
            }
            const json = (await r.json()) as { models?: Array<{ name?: string }> };
            const models = (json.models || []).map((m) => m.name).filter(Boolean);
            res.end(JSON.stringify({ online: true, models }));
          } catch (err) {
            clearTimeout(timer);
            res.end(
              JSON.stringify({
                online: false,
                models: [],
                error: err instanceof Error ? err.message : 'Connexion impossible',
              }),
            );
          }
        } catch {
          res.end(JSON.stringify({ online: false, models: [], error: 'Erreur interne' }));
        }
      });

      // 5. Proxy dialogue vers Alpaca / Ollama local (/api/chat puis fallback /v1/chat/completions)
      server.middlewares.use('/api/ai-dialogue', async (req, res) => {
        res.setHeader('Content-Type', 'application/json; charset=utf-8');
        if (req.method !== 'POST') {
          res.statusCode = 405;
          res.end(JSON.stringify({ ok: false, error: 'Method not allowed' }));
          return;
        }
        try {
          const body = await readJsonBody(req);
          const baseUrl = String(body.baseUrl || 'http://127.0.0.1:11434').replace(/\/+$/, '');
          const model = String(body.model || 'llama3.1:8b');
          const temperature = Number(body.temperature ?? 0.8);
          const maxTokens = Math.min(300, Math.max(60, Number(body.maxTokens ?? 115)));
          const messages = Array.isArray(body.messages) ? body.messages : [];

          const controller = new AbortController();
          const timer = setTimeout(() => controller.abort(), 35000);

          try {
            const payloadBase: Record<string, unknown> = {
              model,
              messages,
              stream: false,
              keep_alive: '15m',
              options: {
                temperature,
                num_ctx: 2048,
                num_predict: maxTokens,
              },
            };

            let ollamaRes = await fetch(`${baseUrl}/api/chat`, {
              method: 'POST',
              headers: { 'Content-Type': 'application/json' },
              signal: controller.signal,
              body: JSON.stringify(
                /qwen3/i.test(model) ? { ...payloadBase, think: false } : payloadBase,
              ),
            });

            // Si une ancienne version d'Ollama rejette `think: false`, retenter sans ce champ
            if (!ollamaRes.ok && /qwen3/i.test(model) && ollamaRes.status === 400) {
              ollamaRes = await fetch(`${baseUrl}/api/chat`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                signal: controller.signal,
                body: JSON.stringify(payloadBase),
              });
            }

            clearTimeout(timer);
            if (ollamaRes.ok) {
              const data = (await ollamaRes.json()) as { message?: { content?: string } };
              const rawReply = data.message?.content ?? '';
              const reply = rawReply.replace(/<think>[\s\S]*?<\/think>/gi, '').trim();
              if (reply) {
                res.end(JSON.stringify({ ok: true, reply, provider: 'ollama' }));
                return;
              }
            }

            // Fallback OpenAI-compatible (/v1/chat/completions)
            const oaRes = await fetch(`${baseUrl}/v1/chat/completions`, {
              method: 'POST',
              headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify({ model, messages, temperature }),
            });
            if (oaRes.ok) {
              const oa = (await oaRes.json()) as {
                choices?: Array<{ message?: { content?: string } }>;
              };
              const reply = oa.choices?.[0]?.message?.content?.trim();
              if (reply) {
                res.end(JSON.stringify({ ok: true, reply, provider: 'openai-compat' }));
                return;
              }
            }

            res.statusCode = 502;
            res.end(JSON.stringify({ ok: false, error: `Réponse invalide d'Alpaca (${ollamaRes.status})` }));
          } catch (err) {
            clearTimeout(timer);
            res.statusCode = 503;
            res.end(
              JSON.stringify({
                ok: false,
                error: err instanceof Error ? err.message : 'Alpaca non joignable',
              }),
            );
          }
        } catch (err) {
          res.statusCode = 400;
          res.end(JSON.stringify({ ok: false, error: err instanceof Error ? err.message : 'Bad request' }));
        }
      });
    },
  };
}

export default defineConfig({
  plugins: [react(), localGameBridgePlugin()],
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
