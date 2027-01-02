// "+1 squat every day": one squat on day 1, a hundred on day 100. One cut: short.html (about 30 s).
// Story: 1, 2, 100 -> day 1 is easy -> do it right -> sore legs vs the stairs -> chair version -> strong legs -> one hundred -> your number.
import { film as kit } from "../series/film.js";
export const film = (cut) => kit(cut, { id: "squat", title: "+1 squat every day for 100 days", base: import.meta.url, days: 100, body: (d) => 0.04 + 0.8 * ((d - 1) / 99), look: { wall: ["#8C7BE0", "#C3B8F5"], mat: ["#2BB673", "#1E9A5E", "#0F5F3A"] } }, ({ BEAT, FY, X0, WW, YEL, WHITE, BLUE, G, add, title, panel, tag, big, room, shade, wob, angry, stand, cam, bf, back, clamp, lerp, TAU, addHud }) => {
  const { ctx, on, at, ell, rr, poly, line, lg, glow, front, squat, setBody, hash, io, wave, word, GREEN, HOT, INK } = G, RED = "#FF7466", C = [540, 804, 1, 0], legs = (a = 1) => ({ quads: a, glutes: a * 0.5 });
  // side-view squat in the room; X is where his heel stands
  const X = 500, W = (p, k = 0.9, x = X) => [p[0] * k + x, p[1] * k + FY + 14];
  const sq = (t, d, u, c, o = {}) => cam(...c, () => { room(t, d, o); setBody(bf(d)); shade(o); const x = o.x ?? X, j = o.shake ? 4 * Math.sin(t * 66) * o.shake : 0; o.before?.(); let p; at(x + j, FY + 14, 0.9, 0.9, 0, () => { ell(30, 6, 210, 18, "rgba(20,15,40,.35)"); p = squat(u, t, { num: d, ...o }); }); if (o.shake) wob(...W(p.K, 0.9, x), 74, t); o.after?.(p); });
  const conf = (t, e) => { for (let i = 0; i < 60; i++) ell(540 + (hash(i) - 0.5) * 1080 + 30 * Math.sin(t * 4 + i), ((hash(i + 40) * 1900 + e * 700) % 2000) - 60, 13, 9, [YEL, HOT, "#3E8BFF", GREEN, WHITE][i % 5], 4); };
  const arrow = (a, b, c) => { const g = Math.atan2(b[1] - a[1], b[0] - a[0]); for (const [k, w] of [[WHITE, 24], [c, 13]]) for (const s of [0, -0.6, 0.6]) line(s ? [[b[0] - 38 * Math.cos(g + s), b[1] - 38 * Math.sin(g + s)], b] : [a, b], k, w); };
  const chair = () => { const x = X - 190, y = FY + 14, s = y - 236; for (const a of [-92, 82]) line([[x + a, s + 10], [x + a * 1.06, y]], INK, 30), line([[x + a, s + 10], [x + a * 1.06, y]], "#C98A4B", 17); rr(x - 118, s - 300, 32, 320, 12, "#A56B3C", 8); rr(x - 118, s - 290, 32, 110, 12, "#C98A4B", 8); rr(x - 118, s, 224, 34, 12, "#C98A4B", 8); };
  const count = (e, l, a, b) => Math.min(b, Math.floor(lerp(a, b + 0.99, clamp(e / l, 0, 1)))), SQ = BEAT;
  add("hook", [
    [0, (e, t, l) => { sq(t, 1, wave(e, l * 0.95), C, { m: legs(0.6) }); title(e + 0.4, "1 TODAY", "", WHITE); panel(1, e > l * 0.45 ? 1 : 0, 1); }],
    [0.29, (e, t, l) => { sq(t, 2, wave(e, l / 2), C, { m: legs(0.7) }); title(e, "2 TOMORROW", "", YEL); panel(2, Math.min(2, Math.floor(e / (l / 2) + 0.55)), 2); }],
    [0.52, (e, t, l) => { sq(t, 100, wave(e, SQ), C, { m: legs(), sweat: 1, night: 1, fire: 1 }); title(e, "DAY 100?!", "", HOT); panel(100, count(e, l, 71, 99), 100); }],
    [0.78, (e, t) => { sq(t, 100, 0.35 + 0.35 * wave(e, SQ), [585, 1000, 2 + 0.1 * e, 0], { m: legs() }); title(e, "THOSE LEGS.", "", YEL); }]]);
  add("d1", [
    [0, (e, t, l) => { sq(t, 1, wave(e, l), C, { m: legs(0.5) }); title(e, "DAY 1"); panel(1, e > l * 0.55 ? 1 : 0, 1); }],
    [0.55, (e, t) => { stand(t, 1, "win", "flex", [540, 770, 1.3 + 0.03 * e, 0]); title(e, "TOO EASY!", "", GREEN); }]]);
  add("form", [
    [0, (e, t) => { stand(t, 5, "ready", "hip", [540, 850, 1.08, 0], { after: () => { const w = 118 * back(e / 0.3); for (const k of [-1, 1]) { line([[540 + k * 88, FY - 520], [540 + k * 88, FY + 70]], "rgba(43,214,115,.75)", 9); arrow([540 + k * 100, FY + 150], [540 + k * (100 + w), FY + 150], GREEN); } } }); title(e, "FEET: SHOULDER", "WIDE", WHITE, GREEN); }],
    [0.28, (e, t, l) => { sq(t, 5, io(e / (l * 0.6)), [500, 840, 1.06, 0], { m: { glutes: 1 }, after: (p) => { const q = W(p.Hp); arrow([q[0] - 90, q[1]], [q[0] - 210 - 12 * Math.sin(t * 9), q[1] + 30], GREEN); } }); title(e, "HIPS BACK.", "", GREEN); }],
    [0.64, (e, t, l) => { const h = e < l * 0.42 ? io(e / 0.25) : 1 - io((e - l * 0.42) / 0.2), bad = h > 0.5; sq(t, 5, 0.75, [520, 1110, 2.1, 0], { heel: h, m: {}, after: (p) => { const q = W(p.A); ctx.save(); ctx.globalAlpha = bad ? 0.75 : 0; glow(q[0] - 50, q[1] + 34, 110, "255,40,40", 1); ctx.restore(); arrow([q[0] - 130, q[1] - 110], [q[0] - 84, q[1] - 6], bad ? "#FF3B3B" : GREEN); } }); title(e, bad ? "HEELS UP? NO." : "HEELS DOWN.", "", bad ? RED : GREEN); }]]);
  const steps = (t, e, x, y, u, o) => { ctx.fillStyle = lg(0, 0, 0, 1920, "#FF9A5A", "#FFD08A"); ctx.fillRect(X0, -900, WW, 3800); for (let i = 8; i >= -4; i--) { const sx = 520 + i * 190, sy = 1130 + i * 120; rr(sx - 190, sy, 200, 2000, 0, i % 2 ? "#6C5CC4" : "#7A6AD6", 9); rr(sx - 196, sy - 4, 212, 30, 8, "#F3E7D2", 8); } setBody(bf(20)); let p; at(x + (o.shake ? 5 * Math.sin(t * 60) : 0), y, 0.78, 0.78, 0, () => { p = squat(u, t, { num: 20, pain: 1, ...o }); }); return p; };
  add("d20", [
    [0, (e, t) => { sq(t, 20, 0.1 + 0.06 * wave(t, 0.5), C, { pain: 1, shake: 1, arms: 0, after: (p) => { const q = W(p.K); ctx.save(); ctx.globalAlpha = 0.55 + 0.35 * Math.sin(t * 12); glow(q[0] - 10, q[1] - 90, 150, "255,60,40", 1); ctx.restore(); } }); title(e, "DAY 20", "SO SORE", WHITE, RED); }],
    [0.5, (e, t) => { cam(560, 750, 0.98, 0, () => { const p = steps(t, e, 380, 1010, 0.12, { shake: 1, arms: 1.1 }); wob(380 + p.K[0] * 0.78, 1010 + p.K[1] * 0.78, 66, t); angry(545, 300, 0.9); }); title(e, "STAIRS.", "", RED); }],
    [0.76, (e, t) => { const n = Math.floor(e / 0.26), f = (e / 0.26) % 1, k = Math.min(n + io(f), 9), hop = -46 * Math.sin(Math.PI * f); cam(560 + k * 190, 960 + k * 120, 1, 0, () => { ctx.save(); ctx.translate(k > 0 ? Math.floor(k) * 190 : 0, Math.floor(k) * 120); const i = Math.floor(k), r = k - i; steps(t, e, 470 + r * 190, 1255 + r * 120 + hop, 1, { arms: 2.1, lean: -0.5 }); ctx.restore(); }); title(e, "NEW PLAN.", "", YEL); }]]);
  add("easy", [
    [0, (e, t, l) => { sq(t, 22, 0.97 * io(e / (l * 0.8)), C, { before: chair, m: legs(0.7) }); title(e, "TOO HARD?", "USE A CHAIR", WHITE, GREEN); }],
    [0.6, (e, t, l) => { sq(t, 22, 0.97 * (1 - io(e / (l * 0.75))), C, { before: chair, m: legs() }); title(e, "STAND UP.", "", GREEN); }]]);
  add("d60", [
    [0, (e, t, l) => { sq(t, 60, wave(e, SQ), C, { m: legs(), sweat: 1 }); title(e, "DAY 60"); addHud(() => { const n = Math.min(3, Math.floor((e / l) * 3.4)); for (let i = 0; i < 3; i++) { const x = 250 + i * 290, d = i < n; rr(x - 130, 1445, 260, 116, 24, d ? GREEN : "rgba(21,18,28,.86)", 7, WHITE); word(d ? "20 ✓" : "20", x, 1505, 58, WHITE); } }); }],
    [0.58, (e, t) => { sq(t, 60, 0.5 + 0.12 * wave(e, 1), [585, 1010, 2 + 0.12 * e, 0], { m: legs() }); title(e, "STRONG LEGS.", "", GREEN); }]]);
  add("d100", [
    [0, (e, t, l) => { sq(t, 100, wave(e, SQ), C, { m: legs(), sweat: 1, night: 1, fire: 1 }); title(e, "DAY 100", "", YEL); panel(100, count(e, l * 0.9, 88, 100), 100); }],
    [0.52, (e, t) => { stand(t, 100, "win", "flex", [540, 800, 1.25 + 0.04 * e, 0], { night: 1, lit: 1, fire: 1 }); conf(t, e); title(e, "100 SQUATS!", "", YEL); }],
    [0.77, (e, t) => { cam(540, 960, 1, 0, () => { room(t, 100, { night: 1, fire: 1 }); shade({ night: 1 }); for (const [d, x] of [[1, 260], [100, 740]]) { glow(x, FY - 330, 420, d > 1 ? "255,208,46" : "127,212,255", 0.45); setBody(bf(d)); at(x, FY + 14, 0.78, 0.78, 0, () => squat(d > 1 ? 0.5 * wave(e, 0.9) : 0.04, t, { num: d, m: d > 1 ? legs() : {} })); } }); addHud(() => { big("DAY 1", 270, 1450, 96, BLUE); big("DAY 100", 780, 1450, 96, YEL); }); title(e, "SAME GUY.", "", WHITE); }]]);
  add("cta", [
    [0, (e, t) => { sq(t, 1, wave(e, 1.1), C, { num: "?", m: legs(0.6) }); title(e, "HOW MANY", "CAN YOU DO?", WHITE, YEL); }],
    [0.5, (e, t) => { stand(t, 1, "ready", "hip", [540, 770, 1.3, 0], { num: "?" }); title(e, "COMMENT", "YOUR NUMBER", WHITE, YEL); addHud(() => { const q = back(e / 0.22); at(540, 1500, q, q, 0, () => { rr(-400, -66, 800, 132, 66, WHITE, 9); ell(-326, 0, 42, 42, YEL, 6); ctx.font = "800 52px Inter, system-ui, sans-serif"; ctx.textAlign = "left"; ctx.textBaseline = "middle"; ctx.fillStyle = INK; const s = "I can do " + ["5", "12", "25", "40", "100"][Math.floor(e / 0.32) % 5]; ctx.fillText(s, -262, 3); if (Math.floor(t * 4) % 2) ctx.fillRect(-262 + ctx.measureText(s).width + 8, -28, 6, 56); }); }); }]]);
  return { hook: ["hit", "pop", "whoosh", "hit"], d1: ["pop", "good"], form: ["pop", "good", "bad"], d20: ["pop", "bad", "drop"], easy: ["pop", "good"], d60: ["pop", "good"], d100: ["whoosh", "cheer", "whoosh"], cta: ["pop", "good"] };
});
