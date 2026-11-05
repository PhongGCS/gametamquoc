#!/usr/bin/env node
/* Tạo SFX bằng ElevenLabs Sound Generation từ tools/sfx-plan.json.
 *
 *   set -a; . ./.env; set +a; node tools/elevenlabs-sfx.mjs [name ...] [--force]
 *
 * - Đọc ELEVENLABS_API_KEY từ môi trường; KHÔNG in / ghi key ra đâu cả.
 * - Bỏ qua file đã có (trừ khi --force) để tránh tốn credit.
 * - Ghi nhật ký (prompt, thời lượng, header trả về, số lần thử) vào <out_dir>/_log.json.
 */
import fs from 'node:fs';
import path from 'node:path';

const args = process.argv.slice(2);
const force = args.includes('--force');
const only = args.filter(a => !a.startsWith('--'));
const plan = JSON.parse(fs.readFileSync('tools/sfx-plan.json', 'utf8'));
const outDir = plan.out_dir;
fs.mkdirSync(outDir, { recursive: true });
const logPath = path.join(outDir, '_log.json');
const log = fs.existsSync(logPath) ? JSON.parse(fs.readFileSync(logPath, 'utf8')) : {};

const key = process.env.ELEVENLABS_API_KEY;
if (!key) { console.error('Thiếu ELEVENLABS_API_KEY'); process.exit(2); }

let fails = 0;
for (const s of plan.sfx) {
  if (only.length && !only.includes(s.name)) continue;
  const out = path.join(outDir, s.name + '.mp3');
  if (fs.existsSync(out) && !force) { console.log('skip', s.name); continue; }
  const pi = s.prompt_influence ?? plan.default_prompt_influence ?? 0.5;
  const body = { text: s.text, duration_seconds: s.duration, prompt_influence: pi };
  const res = await fetch('https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128', {
    method: 'POST',
    headers: { 'xi-api-key': key, 'Content-Type': 'application/json', Accept: 'audio/mpeg' },
    body: JSON.stringify(body),
  });
  const headers = {};
  for (const [k, v] of res.headers) if (/character|cost|request-id|model|credit|usage/i.test(k)) headers[k] = v;
  const entry = log[s.name] || { attempts: 0 };
  entry.attempts += 1;
  Object.assign(entry, { text: s.text, duration_seconds: s.duration, prompt_influence: pi, headers, status: res.status, at: new Date().toISOString() });
  if (!res.ok) {
    entry.error = (await res.text()).slice(0, 300);
    console.error('FAIL', s.name, res.status, entry.error);
    fails++;
  } else {
    delete entry.error;
    const buf = Buffer.from(await res.arrayBuffer());
    fs.writeFileSync(out, buf);
    console.log('ok', s.name, buf.length, JSON.stringify(headers));
  }
  log[s.name] = entry;
  fs.writeFileSync(logPath, JSON.stringify(log, null, 2));
}
process.exit(fails ? 1 : 0);
