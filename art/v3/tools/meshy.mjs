// Meshy API helper cho pilot v3 (KEY3). Dùng:
//   node m.mjs balance
//   node m.mjs post <endpoint> <body.json>         → in task id, lưu tasks.log
//   node m.mjs wait <endpoint> <id> <out.json>     → poll tới xong, lưu task json
//   node m.mjs get  <path>                         → GET thô
import fs from 'node:fs';
const env = fs.readFileSync('/Users/phongdo/Downloads/pagoda/.env', 'utf8');
const KEY = (env.match(/^MESHY_API_KEY3=(.+)$/m) || [])[1]?.trim();
if (!KEY) { console.error('no KEY3'); process.exit(1); }
const API = 'https://api.meshy.ai/openapi/v1';
const H = { Authorization: `Bearer ${KEY}`, 'Content-Type': 'application/json' };
async function api(method, url, body) {
  const r = await fetch(API + url, { method, headers: H, body: body && JSON.stringify(body) });
  const t = await r.text();
  let d; try { d = JSON.parse(t); } catch { d = t; }
  if (!r.ok) throw new Error(`Meshy ${r.status}: ${t.slice(0, 600)}`);
  return d;
}
const [cmd, a, b, c] = process.argv.slice(2);
const LOG = '/Users/phongdo/Downloads/pagoda/server-hero-tam-quoc/art/v3/work/meshy/tasks.log';
if (cmd === 'balance') console.log(JSON.stringify(await api('GET', '/balance')));
else if (cmd === 'get') console.log(JSON.stringify(await api('GET', a), null, 1));
else if (cmd === 'post') {
  const body = JSON.parse(fs.readFileSync(b, 'utf8'));
  const before = (await api('GET', '/balance')).balance;
  const r = await api('POST', '/' + a, body);
  fs.appendFileSync(LOG, `${new Date().toISOString()} POST ${a} ${r.result} balance_before=${before}\n`);
  console.log(r.result);
} else if (cmd === 'wait') {
  let t;
  for (;;) {
    t = await api('GET', `/${a}/${b}`);
    process.stdout.write(`\r${t.status} ${t.progress ?? 0}%  `);
    if (['SUCCEEDED', 'FAILED', 'CANCELED'].includes(t.status)) break;
    await new Promise((r) => setTimeout(r, 8000));
  }
  console.log();
  fs.writeFileSync(c, JSON.stringify(t, null, 1));
  const bal = (await api('GET', '/balance')).balance;
  fs.appendFileSync(LOG, `${new Date().toISOString()} DONE ${a} ${b} ${t.status} consumed=${t.consumed_credits} balance=${bal}\n`);
  console.log(`status=${t.status} consumed=${t.consumed_credits} balance=${bal}`);
  if (t.task_error) console.log(JSON.stringify(t.task_error));
}
