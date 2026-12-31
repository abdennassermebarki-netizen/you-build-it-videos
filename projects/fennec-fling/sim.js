// The whole game without any drawing, so it can also be played by a script (see tools/balance.mjs).
import { World, Vec2, Box, Circle, Polygon, Edge } from 'planck';
import { LEVELS } from './levels.js';
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
export const DT = 1 / 120, G = 10, SLING = { x: -5.4, y: 2.35 }, PULL = 2.4, SPEED = 18.5;
export const FOX = {
  dash: { r: 0.42, density: 3.2, fur: '#f0a945', scarf: '#d9342c' }, trio: { r: 0.36, density: 3.4, fur: '#7fb7c4', scarf: '#ffd25e' },
  boom: { r: 0.5, density: 3.6, fur: '#8c2f22', scarf: '#2a2a30' }, stomp: { r: 0.47, density: 4, fur: '#f4ede2', scarf: '#7a3fa0' },
};
export const STUFF = { wood: { density: 0.9, friction: 0.6, hp: 9, pts: 100, color: '#b0713a' }, glass: { density: 0.8, friction: 0.35, hp: 3, pts: 80, color: '#8fe0e0' }, stone: { density: 1.9, friction: 0.7, hp: 26, pts: 200, color: '#c9a078' }, pepper: { density: 0.8, friction: 0.6, hp: 2.6, pts: 150, color: '#e2452a' }, drum: { density: 1.6, friction: 0.6, hp: Infinity, pts: 0, color: '#b0713a', bounce: 0.95 } };
export const sim = { state: 'menu', level: 0, t: 0, score: 0, bodies: [], flyers: [], queue: [], dates: [], blasts: [], used: 0, got: 0, kills: 0, pull: { x: 0, y: 0 }, since: 0, hitAt: 0, quiet: 0 };
export const fx = { emit() {} }; // the drawing part listens here
let world, hurt = [];
function addBody(o, def, shape, fix) { o.body = world.createBody(def); o.body.createFixture({ shape, ...fix }); o.body.setUserData(o); o.pv = Vec2(0, 0); sim.bodies.push(o); return o; }
export function load(i) {
  sim.bodies.forEach((o) => fx.emit('gone', o));
  world = new World({ gravity: Vec2(0, -G), allowSleep: true }); hurt = [];
  world.createBody().createFixture({ shape: new Edge(Vec2(-60, 0), Vec2(90, 0)), friction: 0.8 });
  world.on('post-solve', (c, imp) => { const n = Math.max(...imp.normalImpulses.slice(0, 2).map((v) => v || 0)); if (n > 0.9) hurt.push([c.getFixtureA().getBody().getUserData(), c.getFixtureB().getBody().getUserData(), n]); });
  Object.assign(sim, { state: 'aim', level: i, t: 0, score: 0, bodies: [], flyers: [], blasts: [], queue: [...LEVELS[i].foxes], dates: LEVELS[i].dates.map(([x, y]) => ({ x, y })), used: 0, got: 0, kills: 0, power: null, helped: false, pull: { x: 0, y: 0 }, since: 0, hitAt: 0, quiet: 0 });
  for (const p of LEVELS[i].parts) {
    if (p.cactus) { const pts = Array.from({ length: 8 }, (_, k) => { const a = (k + 0.5) * Math.PI / 4; return Vec2(Math.cos(a) * p.r * 1.08, Math.sin(a) * p.r * 1.08); }); addBody({ kind: 'cactus', r: p.r, king: p.king, hp: p.king ? 20 : 5 }, { type: 'dynamic', position: Vec2(p.x, p.y + p.r), angularDamping: 1.5 }, new Polygon(pts), { density: 1, friction: 0.7, restitution: 0.1 }); }
    else { const s = STUFF[p.m], hp = s.hp * clamp(Math.sqrt(p.w * p.h), 0.75, 1.3); addBody({ kind: 'block', m: p.m, w: p.w, h: p.h, hp, full: hp }, { type: 'dynamic', position: Vec2(p.x, p.y + p.h / 2) }, new Box(p.w / 2, p.h / 2), { density: s.density, friction: s.friction, restitution: 0.02 }); }
  }
  sim.bodies.forEach((o) => fx.emit('born', o)); fx.emit('load');
}
export const cactiLeft = () => sim.bodies.filter((o) => o.kind === 'cactus').length;
function remove(o) { const i = sim.bodies.indexOf(o); if (i < 0) return; world.destroyBody(o.body); sim.bodies.splice(i, 1); const f = sim.flyers.indexOf(o); if (f >= 0) sim.flyers.splice(f, 1); fx.emit('gone', o); }
function addFox(type, x, y, vx, vy, r = FOX[type].r) { const o = addBody({ kind: 'fox', type, r, born: sim.t, touched: 0 }, { type: 'dynamic', bullet: true, position: Vec2(x, y), linearVelocity: Vec2(vx, vy), angularDamping: 1.2 }, new Circle(r), { density: FOX[type].density, friction: 0.5, restitution: 0.32, filterGroupIndex: -1 }); sim.flyers.push(o); fx.emit('born', o); return o; }
export const shot = (p) => ({ x: SLING.x + p.x, y: SLING.y + p.y, vx: -p.x / PULL * SPEED, vy: -p.y / PULL * SPEED });
export function setPull(x, y) { const l = Math.hypot(x, y), k = l > PULL ? PULL / l : 1; sim.pull = { x: x * k, y: Math.max(y * k, 0.5 - SLING.y) }; }
export function launch() {
  const p = sim.pull; if (sim.state !== 'aim' || !sim.queue.length || Math.hypot(p.x, p.y) < 0.5) { sim.pull = { x: 0, y: 0 }; return false; }
  const type = sim.queue.shift(), s = shot(p); sim.used++; addFox(type, s.x, s.y, s.vx, s.vy); Object.assign(sim, { state: 'fly', since: 0, hitAt: 0, quiet: 0, kills: 0, power: type, pull: { x: 0, y: 0 } }); fx.emit('launch', s); return true;
}
export function usePower() {
  const o = sim.flyers[0]; if (sim.state !== 'fly' || !sim.power || !o) return; const type = sim.power, v = o.body.getLinearVelocity(), p = o.body.getPosition();
  if (type !== 'boom' && o.touched) return; sim.power = null;
  if (type === 'dash') { const l = v.length() || 1; o.body.setLinearVelocity(Vec2(v.x / l * 27, v.y / l * 27)); fx.emit('dash', p); }
  if (type === 'trio') { for (const a of [-0.17, 0.17]) { const c = Math.cos(a), s = Math.sin(a); addFox('trio', p.x, p.y + a * 2, v.x * c - v.y * s, v.x * s + v.y * c, 0.32); } fx.emit('split', p); }
  if (type === 'stomp') { o.stomp = true; o.body.setLinearVelocity(Vec2(v.x * 0.12, -27)); fx.emit('dash', p); }
  if (type === 'boom') { const at = p.clone(); remove(o); blast(at, 3, 17, 9); }
}
function blast(at, R, dmg, push) {
  fx.emit('boom', at, R);
  for (const b of [...sim.bodies]) { if (!sim.bodies.includes(b)) continue; const d = Vec2.sub(b.body.getPosition(), at), l = Math.max(d.length(), 0.3); if (l > R) continue; const k = 1 - l / R; b.body.setAwake(true); b.body.applyLinearImpulse(Vec2(d.x / l * k * push, (d.y / l * k + 0.25 * k) * push), b.body.getPosition()); if (b.hp) damage(b, k * dmg); }
}
function damage(o, n) {
  if (!o.hp || o.hp <= 0) return false; o.hp -= n; if (o.hp > 0) { fx.emit('crack', o); return false; }
  const pts = o.kind === 'cactus' ? (o.king ? 3000 : 1000) : STUFF[o.m].pts; sim.score += pts; if (o.kind === 'cactus') sim.kills++;
  if (o.m === 'pepper') sim.blasts.push({ at: o.body.getPosition().clone(), t: sim.t + 0.07 });
  fx.emit('break', o, pts); remove(o); return true;
}
export function helpFox(type = 'boom') { if (sim.state !== 'lost') return; sim.queue.push(type); Object.assign(sim, { state: 'aim', helped: true, power: null }); fx.emit('next'); } // the second chance after a loss
export function step() {
  if (sim.state === 'menu') return; sim.t += DT;
  for (const o of sim.bodies) o.pv.set(o.body.getLinearVelocity());
  world.step(DT, 8, 4);
  const list = hurt; hurt = [];
  if (sim.t > 0.8 || sim.used) for (const [a, b, n] of list) {
    const fox = a?.kind === 'fox' ? a : b?.kind === 'fox' ? b : null, other = fox === a ? b : a;
    if (fox && sim.bodies.includes(fox)) { if (!fox.touched) fox.touched = sim.t; if (!sim.hitAt) sim.hitAt = sim.t; if (fox.stomp) { fox.stomp = false; blast(fox.body.getPosition().clone(), 1.9, 8, 4); fx.emit('thud', fox); }
      if (other?.m === 'drum' && n > 4) { const p = fox.body.getPosition(), q = other.body.getPosition(), d = Vec2.sub(p, q), l = d.length() || 1, s = Math.min(16, fox.pv.length() * 0.95); if (sim.t - (other.beat ?? -1) > 0.15) { other.beat = sim.t; fox.body.setLinearVelocity(Math.abs(d.x) > other.w / 2 ? Vec2(Math.sign(d.x) * s * 0.8, s * 0.5) : Vec2(fox.pv.x * 0.7, d.y / l * s)); fx.emit('drum', other); } } }
    if (n > 3) fx.emit('knock', other ?? fox, n);
    for (const o of [a, b]) if (o?.hp > 0 && damage(o, (n - 0.9) * (fox ? 1 : 0.8)) && fox && sim.bodies.includes(fox)) fox.body.setLinearVelocity(Vec2(fox.pv.x * 0.68, fox.pv.y * 0.68)); // smash through what breaks
  }
  for (const b of sim.blasts.filter((b) => b.t <= sim.t)) { sim.blasts.splice(sim.blasts.indexOf(b), 1); blast(b.at, 2.6, 14, 7); }
  for (const f of sim.flyers) { const p = f.body.getPosition(); for (const d of [...sim.dates]) if (Math.hypot(d.x - p.x, d.y - p.y) < f.r + 0.42) { sim.dates.splice(sim.dates.indexOf(d), 1); sim.got++; sim.score += 50; fx.emit('date', d); } }
  for (const o of [...sim.bodies]) {
    if (!sim.bodies.includes(o)) continue; const p = o.body.getPosition(); if (p.x > 24 || p.x < -20 || p.y < -3) { if (o.kind === 'cactus') damage(o, 99); else remove(o); continue; }
    if (o.kind === 'fox') { if (sim.power === 'boom' && o.touched && sim.t - o.touched > 1.1) { sim.power = null; const at = p.clone(); remove(o); blast(at, 3, 17, 9); } else if (o.touched && (sim.t - o.touched > 4.5 || (sim.t - o.touched > 1 && o.body.getLinearVelocity().length() < 0.25))) { fx.emit('poof', p); remove(o); } }
  }
  if (sim.state === 'fly') {
    sim.since += DT; const busy = sim.blasts.length || sim.bodies.some((o) => o.body.isAwake() && o.body.getLinearVelocity().length() > 0.35); sim.quiet = busy ? 0 : sim.quiet + DT;
    if (!cactiLeft()) { sim.state = 'cheer'; sim.since = 0; fx.emit('cheer'); }
    else if (sim.queue.length ? (!sim.flyers.length || (sim.hitAt && sim.t - sim.hitAt > 2.6)) && sim.since > 1 : (!sim.flyers.length && sim.quiet > 0.6) || sim.since > 14) { if (sim.queue.length) { sim.state = 'aim'; sim.power = null; fx.emit('next'); } else { sim.state = 'lost'; fx.emit('lost'); } }
  } else if (sim.state === 'aim' && !cactiLeft()) { sim.state = 'cheer'; sim.since = 0; fx.emit('cheer'); }
  else if (sim.state === 'cheer') { sim.since += DT; if (sim.since > 1.5) { sim.score += sim.queue.length * 2000; sim.state = 'won'; fx.emit('won'); } }
}
export const starsFor = () => { const over = sim.used - LEVELS[sim.level].par; return over <= 0 ? 3 : over === 1 ? 2 : 1; };
