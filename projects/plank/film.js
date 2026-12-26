// "Plank every day for 30 days": 12 seconds on day 1, one full minute on day 30. Two cuts: short.html (about 30 s), minute.html (over 60 s).
// Story: see it first -> fails fast -> do it right -> easier version -> missed day -> honest answer -> one minute -> your time.
import { film as kit } from "../series/film.js";
export const film = (cut) => kit(cut, { id: "plank", title: "Plank every day for 30 days", base: import.meta.url, days: 30, body: (d) => 0.06 + 0.36 * ((d - 1) / 29), look: { wall: ["#3FA796", "#8ED6C4"], mat: ["#E5533D", "#C8382F", "#7E1F1C"] } }, ({ L, BEAT, FY, YEL, WHITE, BLUE, G, add, title, timer, tag, jarShot, room, shade, side, stand, sleep, cam, W2, bf, back, big, clamp, lerp, TAU, addHud }) => {
  const { ctx, on, at, ell, rr, line, glow, front, hash, io, wave, GREEN, HOT, INK } = G, RED = "#FF7466", C = [596, 950, 0.95, 0], core = (a, g = 0) => ({ abs: a, glutes: g });
  const up = (e, l, a, b) => Math.min(b, Math.floor(lerp(a, b + 0.99, clamp(e / l, 0, 1)))), hold = (t, d, c, o = {}) => side(t, d, o.u ? o.u - 0.05 * wave(t, 0.7) * (o.u > 0.95) : 0, c, { pl: 1, m: core(0.7), ...o, sag: (o.sag || 0) + 7 * Math.sin(t * 4.4) });
  const conf = (t, e) => { for (let i = 0; i < 60; i++) ell(540 + (hash(i) - 0.5) * 1080 + 30 * Math.sin(t * 4 + i), ((hash(i + 40) * 1900 + e * 700) % 2000) - 60, 13, 9, [YEL, HOT, "#3E8BFF", GREEN, WHITE][i % 5], 4); };
  const arrow = (a, b, c) => { const g = Math.atan2(b[1] - a[1], b[0] - a[0]); for (const [k, w] of [[WHITE, 24], [c, 13]]) { line([a, b], k, w); line([[b[0] - 38 * Math.cos(g - 0.6), b[1] - 38 * Math.sin(g - 0.6)], b], k, w); line([[b[0] - 38 * Math.cos(g + 0.6), b[1] - 38 * Math.sin(g + 0.6)], b], k, w); } };
  add("hook", [
    [0, (e, t, l) => { const v = clamp(e / l, 0, 1), d = Math.round(lerp(1, 30, v)); hold(t, d, C, { pain: 1, sweat: 1, shake: 1.1, angry: 1, m: core(1, 0.6) }); title(9, "PLANK", "EVERY DAY"); timer(t, up(e, l, 12, 59), 60); }],
    [0.55, (e, t) => { stand(t, 30, "win", "flex", [540, 960, 1.02, 0]); title(e, "FOR 30 DAYS."); }]]);
  add("d1", [
    [0, (e, t, l) => { hold(t, 1, C, { pain: e > l * 0.4, sweat: 1, shake: 0.3 + e * 0.6, m: core(0.9) }); title(e, "DAY 1"); timer(t, up(e, l * 0.95, 3, 12), 60); }],
    [0.58, (e, t) => { const u = clamp(e / 0.16, 0, 1) ** 2, b = e > 0.16 ? 12 * Math.exp(-(e - 0.16) * 9) * Math.abs(Math.sin((e - 0.16) * 24)) : 0; hold(t, 1, [596, 950 + b, 0.95 + 0.02 * e, 0], { u, pain: 1, puff: 1, m: {} }); title(e, "AND DOWN.", "", RED); timer(t, 12, 60, RED); if (e > 0.12) for (let i = 0; i < 8; i++) { const a = (i / 8) * Math.PI, r = 60 + 260 * on(e, 0.12, 0.5); ell(560 + Math.cos(a) * r * 1.5, 1236 - Math.sin(a) * r * 0.35, 34 * (1 - on(e, 0.12, 0.6)), 26 * (1 - on(e, 0.12, 0.6)), "rgba(255,255,255,.8)"); } }]]);
  add("form", [
    [0, (e, t) => { hold(t, 3, [820, 1060, 1.42, 0], { m: {}, after: (p) => { const s = W2(p.S), x = W2(p.E); line([s, [s[0] + 14, FY + 2]], WHITE, 20); line([s, [s[0] + 14, FY + 2]], GREEN, 11); ell(s[0], s[1], 17, 17, GREEN, 6, WHITE); ell(x[0], x[1], 17, 17, GREEN, 6, WHITE); } }); title(e, "ELBOWS UNDER", "SHOULDERS", GREEN, WHITE); }],
    [0.4, (e, t) => { hold(t, 3, [640, 1060, 1.35, 0], { m: core(1), after: (p) => tag("SQUEEZE", W2(p.P(200, -40)), [W2(p.P(200, 0))[0] - 20, FY + 120], HOT, 1, 40) }); title(e, "BELLY TIGHT.", "", GREEN); }],
    [0.7, (e, t) => { const s = e < 0.35 ? 62 * io(e / 0.3) : 62 * (1 - io((e - 0.45) / 0.3)); hold(t, 3, C, { sag: s, m: core(0.6, 0.9), after: (p) => { const A = W2(p.P(700, 0)), S = W2(p.P(-10, 0)); line([A, S], WHITE, 18); line([A, S], s > 25 ? "#FF3B3B" : GREEN, 10); } }); title(e, s > 25 ? "NOT LOW." : "HIPS UP.", "", s > 25 ? RED : GREEN); }]]);
  add("d2", [
    [0, (e, t) => { stand(t, 2, "win", "hip", [540, 760, 1.35, 0]); title(e, "DAY 2"); addHud(() => { const q = back(e / 0.2); at(790, 640, q, q, 0.08, () => { rr(-150, -62, 300, 124, 40, WHITE, 8); G.word("HA HA!", 0, 4, 60, INK); }); }); }],
    [0.52, (e, t) => { stand(t, 2, "pain", "slump", [540, 720, 1.5, 0.02], { shake: 1, after: () => { ctx.save(); ctx.globalAlpha = 0.6 + 0.3 * Math.sin(t * 12); glow(540, FY - 330, 130, "255,60,40", 1); ctx.restore(); } }); title(e, "DON'T LAUGH.", "", RED); }]]);
  add("d5", [
    [0, (e, t, l) => { hold(t, 5, C, { pain: 1, sweat: 1, shake: 0.9, angry: 1, m: core(1) }); title(e, "DAY 5"); timer(t, up(e, l * 0.9, 9, 20), 60); }],
    [0.6, (e, t) => { jarShot(t, e, 5); title(e, "1 BALL = 1 DAY", "", YEL); }]]);
  add("breathe", [
    [0, (e, t) => { hold(t, 7, [900, 1060, 1.6, 0], { pain: 1, sweat: 1, m: {} }); title(e, "HOLDING BREATH?", "", RED); }],
    [0.45, (e, t) => { const q = wave(e, 1.4); hold(t, 7, [900, 1060, 1.6 + 0.03 * q, 0], { puff: q > 0.35 ? 1 : 0, m: {} }); title(e, "BREATHE.", "", BLUE); }]]);
  add("d10", [
    [0, (e, t, l) => { hold(t, 10, C, { sweat: 1, shake: 0.5, m: core(0.9) }); title(e, "DAY 10"); timer(t, up(e, l * 0.95, 16, 30), 60); }],
    [0.56, (e, t) => { side(t, 10, 0, [560, 960, 1.05, 0], { kn: 1, pl: 1, sweat: 1, m: core(0.8), after: (p) => tag("KNEES DOWN", W2(p.K), [330, FY - 300], GREEN, on(e, 0.05), 44) }); title(e, "TOO HARD?", "", WHITE); timer(t, up(e, 1.6, 0, 15), 30); }]]);
  add("hurt", [
    [0, (e, t) => { hold(t, 12, [600, 1010, 1.15, 0], { sag: 70, pain: 1, m: {}, after: (p) => { const q = W2(p.P(230, 60)); ctx.save(); ctx.globalAlpha = 0.7 + 0.3 * Math.sin(t * 13); glow(q[0], q[1], 130, "255,40,40", 1); ctx.restore(); } }); title(e, "BACK HURTS?", "", RED); }],
    [0.45, (e, t) => { hold(t, 12, [600, 1010, 1.15, 0], { u: 0.9 * (1 - io((e - 0.5) / 0.4)), m: core(0.9, 0.9), after: (p) => { if (e > 0.5) { const q = W2(p.P(400, 80)); arrow([q[0], q[1] - 30], [q[0], q[1] - 150 - 14 * Math.sin(t * 8)], GREEN); } } }); title(e, e < 0.5 ? "STOP." : "HIPS UP.", "", e < 0.5 ? RED : GREEN); }]]);
  add("bad", [
    [0, (e, t) => { sleep(t, e); title(e, "DAY 14", "MISSED IT.", WHITE, RED); }],
    [0.55, (e, t) => { stand(t, 15, "ready", "hip", [540, 760, 1.35, 0]); title(e, "HE CAME BACK.", "", GREEN); }]]);
  add("d20", [
    [0, (e, t, l) => { hold(t, 20, C, { sweat: 1, m: core(0.8) }); title(e, "DAY 20"); timer(t, up(e, l * 0.95, 31, 45), 60); }],
    [0.58, (e, t) => { hold(t, 20, [820, 1060, 1.5 + 0.05 * e, 0.02], { m: core(0.6) }); title(e, "LESS SHAKING.", "", GREEN); }]]);
  add("d25", [
    [0, (e, t, l) => { hold(t, 25, [500, 930, 0.95, 0], { look: -1, m: core(0.6) }); title(e, "DAY 25"); timer(t, up(e, l * 1.6, 41, 54), 60); }],
    [0.55, (e, t) => { stand(t, 25, "shock", "slump", [540, 640, 1.8, 0]); title(e, "ALREADY?!", "", YEL); }]]);
  add("truth", [
    [0, (e, t) => { stand(t, 26, "worry", "hip", [540, 740, 1.5, 0], { after: () => { const q = 74 + 6 * Math.sin(t * 8); for (const [c, w] of [[WHITE, 18], [HOT, 10]]) { ctx.beginPath(); ctx.ellipse(540, FY - 285, q * 1.25, q * 0.8, 0, 0, TAU); ctx.strokeStyle = c; ctx.lineWidth = w; ctx.stroke(); } } }); title(e, "MELTS BELLY FAT?", "", WHITE); }],
    [0.42, (e, t) => { stand(t, 26, "ready", "hip", [540, 740, 1.5, 0]); addHud(() => { const q = back(e / 0.18); at(540, 1280, q, q, 0, () => { for (const [c, w] of [[WHITE, 74], ["#FF3B3B", 48]]) { line([[-130, -130], [130, 130]], c, w); line([[130, -130], [-130, 130]], c, w); } }); }); title(e, "NOPE.", "", RED); }],
    [0.6, (e, t) => { hold(t, 26, [600, 1010, 1.12, 0], { m: { abs: 1, glutes: 0.8, back: 0.0 } }); title(e, "STRONG MIDDLE.", "", GREEN); }]]);
  add("d30", [
    [0, (e, t, l) => { hold(t, 30, C, { sweat: 1, night: 1, lit: 1, fire: 1, m: core(0.8) }); title(e, "DAY 30", "", YEL); timer(t, up(e, l * 0.93, 55, 60), 60); }],
    [0.46, (e, t) => { stand(t, 30, "win", "flex", [540, 800, 1.25 + 0.04 * e, 0], { night: 1, lit: 1, fire: 1 }); conf(t, e); title(e, "1 FULL MINUTE!", "", YEL); timer(t, 60, 60, WHITE, 1640); }],
    [0.72, (e, t) => { cam(540, 960, 1, 0, () => { room(t, 30, { night: 1, fire: 1 }); shade({ night: 1 }); for (const [d, m, a, x] of [[1, "worry", "slump", 270], [30, "win", "flex", 780]]) { glow(x, FY - 330, 420, d > 1 ? "255,208,46" : "127,212,255", 0.45); at(x, FY - 380 - (d > 1 ? 14 * Math.abs(Math.sin(t * 6)) : 0), 0.6, 0.65, 0, () => front(bf(d), d, m, a)); } }); addHud(() => { big("12 SEC", 270, 1450, 84, BLUE); big("60 SEC", 790, 1450, 84, YEL); }); title(e, "SAME GUY.", "", WHITE); }]]);
  add("more", [
    [0, (e, t) => { hold(t, 30, C, { m: core(0.5) }); timer(t, 60 + Math.floor(e * 30), 60); title(e, "DON'T GO LONGER.", "", RED); }],
    [0.48, (e, t) => { hold(t, 31, [525, 930, 0.9, 0], { lift: io((e - 0.1) / 0.4), m: core(1, 1), after: (p) => tag("FOOT UP", [W2(p.P(440, 0))[0] - 380, W2(p.P(440, 0))[1] - 130], [300, FY - 400], GREEN, on(e, 0.5), 44) }); title(e, "GO HARDER.", "", GREEN); }]]);
  add("cta", [
    [0, (e, t) => { stand(t, 1, "ready", "hip", [540, 770, 1.3, 0], { num: "?" }); title(e, "HOW LONG", "CAN YOU HOLD?", WHITE, YEL); }],
    [0.5, (e, t) => { stand(t, 1, "ready", "hip", [540, 770, 1.3, 0], { num: "?" }); title(e, "COMMENT", "YOUR TIME", WHITE, YEL); addHud(() => { const q = back(e / 0.22); at(540, 1500, q, q, 0, () => { rr(-400, -66, 800, 132, 66, WHITE, 9); ell(-326, 0, 42, 42, YEL, 6); ctx.font = "800 52px Inter, system-ui, sans-serif"; ctx.textAlign = "left"; ctx.textBaseline = "middle"; ctx.fillStyle = INK; const s = "I can hold " + ["8 sec", "20 sec", "45 sec", "1 min", "2 min"][Math.floor(e / 0.32) % 5]; ctx.fillText(s, -262, 3); if (Math.floor(t * 4) % 2) ctx.fillRect(-262 + ctx.measureText(s).width + 8, -28, 6, 56); }); }); }]]);
  return { hook: ["hit", "win"], d1: ["pop", "hit"], form: ["pop", "good", "good"], d2: ["pop", "bad"], d5: ["pop", "drop"], breathe: ["bad", "soft"], d10: ["pop", "good"], hurt: ["bad", "good"], bad: ["soft", "good"], d20: ["pop", "good"], d25: ["pop", "hit"], truth: ["pop", "bad", "good"], d30: ["whoosh", "cheer", "whoosh"], more: ["bad", "good"], cta: ["pop", "good"] };
});
