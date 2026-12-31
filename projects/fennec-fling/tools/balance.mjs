// Plays levels with rough random aim to measure difficulty. Usage: node tools/balance.mjs [first] [last] [seconds per level]
import { sim, load, step, setPull, launch, usePower, cactiLeft } from '../sim.js'; import { LEVELS } from '../levels.js';
const [a = 1, b = LEVELS.length, secs = 4] = process.argv.slice(2).map(Number);
let s = 7; const R = () => { s = (s + 0x6d2b79f5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
for (let L = a - 1; L < b; L++) {
  load(L); const n0 = cactiLeft(), at = sim.bodies.map((o) => o.body.getPosition().clone()), all = [...sim.bodies]; for (let k = 0; k < 480; k++) step();
  const drift = Math.max(...all.map((o, i) => sim.bodies.includes(o) ? Math.hypot(o.body.getPosition().x - at[i].x, o.body.getPosition().y - at[i].y) : 9)), hist = {}; let n = 0, wins = 0, stuck = 0; const t0 = Date.now();
  while (Date.now() - t0 < secs * 1000) { n++; load(L); for (let k = 0; k < 100; k++) step(); let g = 0;
    while (g++ < 9000 && !['won', 'lost'].includes(sim.state)) { if (sim.state === 'aim') { const ang = -0.02 + R() * 0.85, l = 1.9 + R() * 0.5, w = 40 + R() * 140; setPull(-Math.cos(ang) * l, -Math.sin(ang) * l); launch(); for (let k = 0; k < w && sim.state === 'fly'; k++) step(); usePower(); } step(); }
    if (g >= 9000) stuck++; if (sim.state === 'won') { wins++; hist[sim.used] = (hist[sim.used] || 0) + 1; } }
  console.log(`${String(L + 1).padStart(2)} cacti ${n0} foxes ${LEVELS[L].foxes.length} par ${LEVELS[L].par} drift ${drift.toFixed(2)}${drift > 0.15 ? ' UNSTABLE' : ''} games ${n} win ${Math.round(wins / n * 100)}% by foxes used ${JSON.stringify(Object.fromEntries(Object.entries(hist).map(([k, v]) => [k, Math.round(v / n * 100)])))}${stuck ? ' STUCK ' + stuck : ''}`);
}
