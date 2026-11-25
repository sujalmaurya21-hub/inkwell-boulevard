import express from 'express';
import fs from 'node:fs';
import path from 'node:path';
import { createServer as createViteServer } from 'vite';

const ROOT = process.cwd();
const PORT = Number(process.env.PORT || 3000);

function readTextSafe(relPath: string): string {
  const full = path.join(ROOT, relPath);
  return fs.existsSync(full) ? fs.readFileSync(full, 'utf-8') : '';
}

function readJsonSafe<T>(relPath: string, fallback: T): T {
  const txt = readTextSafe(relPath);
  if (!txt) return fallback;
  try {
    return JSON.parse(txt) as T;
  } catch {
    return fallback;
  }
}

interface CastJson {
  id: string;
  name: string;
  role?: string;
  kind?: string;
  group?: string;
  personality?: string;
  tags?: string[];
  signature?: { prop: string; desc: string };
}

function loadCastLibrary() {
  const groups: Array<{ dir: string; prefix: string }> = [
    { dir: 'library/core', prefix: '' },
    { dir: 'library/cast', prefix: '' },
    { dir: 'library/animals', prefix: 'anim_' },
  ];
  const sheetsDir = path.join(ROOT, 'library', 'sheets');
  const existingSheets = new Set(
    fs.existsSync(sheetsDir) ? fs.readdirSync(sheetsDir) : []
  );

  const items: Array<CastJson & { sheetUrl: string | null }> = [];
  for (const { dir, prefix } of groups) {
    const fullDir = path.join(ROOT, dir);
    if (!fs.existsSync(fullDir)) continue;
    for (const file of fs.readdirSync(fullDir).sort()) {
      if (!file.endsWith('.json')) continue;
      const data = readJsonSafe<CastJson | null>(path.join(dir, file), null);
      if (!data) continue;
      const sheetName = `${prefix}${data.id}.jpg`;
      items.push({
        ...data,
        sheetUrl: existingSheets.has(sheetName)
          ? `/media/library/sheets/${sheetName}`
          : null,
      });
    }
  }
  return items;
}

function loadSetsList() {
  const setsDir = path.join(ROOT, 'library', '_gen', 'sets');
  if (!fs.existsSync(setsDir)) return [];
  return fs
    .readdirSync(setsDir)
    .sort()
    .map((id) => {
      const dayCheck = readJsonSafe<Record<string, { issues?: string[]; render_s_50pct?: number }>>(
        `library/_gen/sets/${id}/day_check.json`,
        {}
      );
      const goldenCheck = readJsonSafe<Record<string, { issues?: string[] }>>(
        `library/_gen/sets/${id}/golden_check.json`,
        {}
      );
      const nightCheck = readJsonSafe<Record<string, { issues?: string[] }>>(
        `library/_gen/sets/${id}/night_check.json`,
        {}
      );
      const issueCount = [dayCheck, goldenCheck, nightCheck].reduce((sum, chk) => {
        return (
          sum +
          Object.values(chk).reduce(
            (s, cam) => s + (Array.isArray(cam.issues) ? cam.issues.length : 0),
            0
          )
        );
      }, 0);
      return {
        id,
        times: ['day', 'golden', 'night'],
        cameras: Object.keys(dayCheck),
        issueCount,
      };
    });
}

async function startServer() {
  const app = express();

  app.get('/api/health', (_req, res) => {
    res.json({ ok: true, project: 'short_decoy' });
  });

  app.get('/api/studio', (_req, res) => {
    const plan = readJsonSafe('examples/short_decoy/plan.json', null);
    const words = readJsonSafe('examples/short_decoy/words.json', { duration: 0, words: [] });
    const planMd = readTextSafe('examples/short_decoy/PLAN.md');
    const scriptTxt = readTextSafe('examples/short_decoy/script.txt');
    const handoffMd = readTextSafe('HANDOFF.md');
    const promptsMd = readTextSafe('_log/PROMPTS.md');
    const decisionsMd = readTextSafe('_log/DECISIONS.md');
    const cast = loadCastLibrary();
    const sets = loadSetsList();

    res.json({
      plan,
      words,
      planMd,
      scriptTxt,
      handoffMd,
      promptsMd,
      decisionsMd,
      cast,
      sets,
      media: {
        voiceUrl: fs.existsSync(path.join(ROOT, 'voice.wav')) ? '/media/voice.wav' : null,
        contactCastUrl: fs.existsSync(path.join(ROOT, 'library/contact_cast.jpg'))
          ? '/media/library/contact_cast.jpg'
          : null,
        contactSetsUrl: fs.existsSync(path.join(ROOT, 'library/contact_sets.jpg'))
          ? '/media/library/contact_sets.jpg'
          : null,
      },
    });
  });

  app.use('/media/library', express.static(path.join(ROOT, 'library')));
  app.get('/media/voice.wav', (_req, res) => {
    const wavPath = path.join(ROOT, 'voice.wav');
    if (!fs.existsSync(wavPath)) {
      res.status(404).end();
      return;
    }
    res.sendFile(wavPath);
  });

  if (process.env.NODE_ENV === 'production') {
    const distDir = path.join(ROOT, 'dist');
    app.use(express.static(distDir));
    app.get('*', (_req, res) => {
      res.sendFile(path.join(distDir, 'index.html'));
    });
  } else {
    const vite = await createViteServer({
      server: { middlewareMode: true, hmr: false },
      appType: 'spa',
    });
    app.use(vite.middlewares);
  }

  app.listen(PORT, '0.0.0.0', () => {
    console.log(`Inkwell Boulevard Studio running on http://0.0.0.0:${PORT}`);
  });
}

startServer().catch((err) => {
  console.error('Failed to start server:', err);
  process.exit(1);
});
