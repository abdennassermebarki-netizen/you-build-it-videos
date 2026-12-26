// "+1 push-up every day of 2027". One set of shots, two cuts: short.html (about 30 s) and minute.html (over 60 s).
// Story: see it first -> easy -> it bites -> do it right -> smart trick -> bad day -> result -> your number.
import { film as kit } from "../series/film.js";
export const film = (cut) => kit(cut, { id: "one-more", title: "+1 push-up every day for a year", base: import.meta.url, days: 365 }, ({ L, BEAT, FY, X0, WW, YEL, WHITE, BLUE, G, add, cnt, title, panel, tag, big, jarShot, room, shade, wob, side, stand, sleep, xray, cam, W2, bf, back, fmt, clamp, lerp, Easing, addHud }) => {
  const { ctx, on, at, ell, front, glow, hash, io, lg, line, rr, wave, word, INK, RED, GREEN, HOT } = G;
  add("hook", [
    [0, (e, t, l) => { const v = clamp(e / l, 0, 1), d = Math.round(lerp(1, 170, v * v)), u = wave(t + 0.1, BEAT); side(t, d, u, [572, 925, 0.97, 0], { pain: 1, sweat: 1, shake: 0.7, angry: 1, m: { chest: 0.8, tri: 0.9 } }); title(9, "+1 PUSH-UP", "EVERY DAY"); }],
    [0.52, (e, t, l) => { const v = clamp(e / l, 0, 1), d = Math.round(lerp(170, 365, Math.min(1, v * 1.25))); stand(t, d, v > 0.55 ? "win" : "ready", v > 0.55 ? "flex" : "hip", [540, 960, 1.02, 0]); title(e, "FOR 1 YEAR."); }]]);
  add("d1", [
    [0, (e, t, l) => { const v = clamp((e - 0.1) / (l * 0.8), 0, 1); side(t, 1, v < 0.45 ? io(v / 0.45) : 1 - io((v - 0.5) / 0.4), [572, 925, 0.97, 0], { m: { chest: 0.5, tri: 0.5 } }); title(e, "DAY 1"); panel(1, v > 0.85 ? 1 : 0, 1); }],
    [0.6, (e, t) => { stand(t, 1, "win", "hip", [540, 640, 1.75, -0.03]); title(e, "TOO EASY.", "", YEL); }]]);
  add("d10", [
    [0, (e, t, l) => { const c = cnt(e, Math.min(BEAT * 0.5, (l * 0.94) / 10), 0, 10); side(t, 10, c.u, [572, 925, 0.97, 0], { m: { chest: 0.6, tri: 0.6 } }); title(e, "DAY 10"); panel(10, c.n, 10); }],
    [0.62, (e, t) => { jarShot(t, e, 10); title(e, "1 BALL = 1 DAY", "", YEL); }]]);
  add("d30", [
    [0, (e, t, l) => { const c = cnt(e, 0.42, 22, 26); side(t, 30, c.u * 0.8, [572, 925, 0.97, 0], { pain: 1, sweat: 1, shake: 1, angry: 1, m: { chest: 0.9, tri: 1 } }); title(e, "DAY 30"); panel(30, c.n, 30, "#FF8A7A"); }],
    [0.4, (e, t) => { side(t, 30, 0.35 + 0.12 * wave(t, 0.4), [800, 1090, 2.0 + 0.1 * e, -0.05], { pain: 1, sweat: 1, shake: 1.2, m: { chest: 0.9, tri: 1 } }); title(e, "ARMS SHAKING.", "", "#FF7466"); }],
    [0.76, (e, t) => { stand(t, 30, "pain", "slump", [540, 600, 2.1, 0.04], { shake: 1, warm: 0.1 }); title(e, "LAST ONE.", "", WHITE); }]]);
  add("sleep", [
    [0, (e, t) => { xray(t, 0.3 + 0.4 * wave(t, BEAT * 2), [700, 1090, 1.6, 0]); title(e, "MUSCLE", "WAKES UP.", BLUE, WHITE); }],
    [0.5, (e, t) => { sleep(t, e); title(e, "SLEEP BUILDS IT.", "", YEL); }]]);
  add("form", [
    [0, (e, t) => { side(t, 30, 0.12 * wave(t, BEAT * 2), [572, 925, 0.97, 0], { m: { abs: 0.9, glutes: 0.9 }, after: (p) => { const A = W2(p.P(700, 0)), S = W2(p.P(-10, 0)), v = clamp(e / 0.35, 0, 1), B = [lerp(A[0], S[0], v), lerp(A[1], S[1], v)]; line([A, B], WHITE, 20); line([A, B], GREEN, 12); for (const q of [A, B]) ell(q[0], q[1], 17, 17, GREEN, 6, WHITE); } }); title(e, "BODY STRAIGHT.", "", GREEN); }],
    [0.48, (e, t, l) => { const u = io(e / (l * 0.6)); side(t, 30, u, [720, 1060, 1.32, 0], { m: { chest: 0.4 + 0.6 * u, tri: 0.6 }, after: (p) => { const c = W2(p.P(70, -70)); if (u > 0.4) { line([[c[0], c[1] + 4], [c[0], FY + 10]], WHITE, 16); line([[c[0], c[1] + 4], [c[0], FY + 10]], GREEN, 9); } tag("CHEST", W2(p.P(80, -40)), [c[0] - 260, FY + 130], HOT, on(t - 0, t - e + 0.2), 36); } }); title(e, "CHEST LOW.", "", GREEN); }]]);
  add("d60", [
    [0, (e, t) => { side(t, 60, clamp(0.7 + 0.3 * io(e / 0.5), 0, 1) - 0.1 * Math.max(0, Math.sin((e - 0.9) * 7)) * (e > 0.9), [572, 925, 0.97 + 0.03 * e, 0], { pain: 1, sweat: 1, puff: 1, shake: e < 0.9 ? 1 : 0.35, angry: 1, m: { tri: 1, chest: 0.8 } }); title(e, "DAY 60"); panel(60, 41, 60, "#FF8A7A"); }],
    [0.42, (e, t) => { stand(t, 60, "shock", "slump", [540, 620, 1.95, 0.03]); title(e, "STUCK.", "", "#FF7466"); }],
    [0.76, (e, t) => { stand(t, 60, "ready", "hip", [540, 720, 1.45, 0]); title(e, "SO SPLIT IT.", "", YEL); }]]);
  const sets = (n, e) => addHud(() => { for (let i = 0; i < 10; i++) { const x = 90 + (i % 5) * 184, y = 1424 + Math.floor(i / 5) * 92, full = i < n; rr(x, y, 166, 76, 18, full ? GREEN : "rgba(21,18,28,.86)", 6, full ? WHITE : "rgba(255,255,255,.5)"); word("10", x + 83, y + 41, 46, full ? INK : "rgba(255,255,255,.55)"); } });
  add("split", [
    [0, (e, t) => { const c = cnt(e, 0.24, 0, 99); side(t, 100, c.u, [572, 925, 0.97, 0], { m: { chest: 0.8, tri: 0.8 } }); title(e, "DAY 100"); sets(0, e); }],
    ...[[0.34, "MORNING", 4, { warm: 0.12 }], [0.56, "LUNCH", 7, {}], [0.78, "NIGHT", 10, { night: 1, lit: 1 }]].map(([f, s, n, o], i) => [f, (e, t) => { side(t, 100, wave(t, 0.24), [572, 925 + i * 14, 0.97, (i - 1) * 0.02], { m: { chest: 0.8, tri: 0.8 }, ...o }); title(e, s, "", i === 2 ? BLUE : YEL); sets(Math.min(n, n - 3 + Math.floor(e / 0.12)), e); }])]);
  add("bad", [
    [0, (e, t) => { stand(t, 150, "worry", "slump", [540, 960, 1.0, 0], { rain: 1 }); title(e, "DAY 150"); }],
    [0.36, (e, t) => { stand(t, 150, "worry", "slump", [540 + 6 * e, 610, 2.0, 0.03], { rain: 1 }); title(e, "BAD DAY.", "", "#FF7466"); }],
    [0.7, (e, t) => { side(t, 150, 0.98, [572, 925, 0.97, 0], { rain: 1, sweat: 0, pain: 1 }); title(e, "NOT FEELING IT.", "", WHITE); panel(150, 12, 150, "#FF8A7A"); }]]);
  add("knees", [
    [0, (e, t) => { side(t, L.bad ? 150 : 200, wave(e, BEAT * 2), [575, 930, 0.99, 0], { kn: 1, m: { chest: 0.7, tri: 0.7 }, after: (p) => tag("KNEES DOWN", W2(p.K), [330, FY - 330], GREEN, on(e, 0.1), 44) }); title(e, "TOO HARD?", "", WHITE); }],
    [0.5, (e, t) => { side(t, L.bad ? 150 : 200, wave(t, BEAT * 2), [650, 1070, 1.45, -0.02], { kn: 1, puff: 1, m: { chest: 0.8, tri: 0.8 } }); title(e, "KEEP GOING.", "", GREEN); }]]);
  function pull(t, u, c, mood) { cam(...c, () => { const by = FY - 860; room(t, 180); rr(130, by - 60, 40, 1010, 8, "#24346F", 8); rr(910, by - 60, 40, 1010, 8, "#24346F", 8); ell(540, FY + 130, 170, 20, "rgba(20,15,40,.3)"); const loc = lerp(-545, -262, u), k = 0.7; rr(120, by - 11, 840, 22, 11, "#C9D2DE", 7); at(540, by - loc * k, k, k, 0, () => front(bf(180), 180, mood, { bar: loc })); }); }
  add("back", [
    [0, (e, t) => { pull(t, wave(e, BEAT * 3), [540, 755, 1.0, 0], "ready"); title(e, "PULL TOO.", "", YEL); }],
    [0.52, (e, t) => { pull(t, wave(e + BEAT * 0.8, BEAT * 3), [540, 590, 1.35, -0.02], "win"); title(e, "STRONG BACK.", "", GREEN); }]]);
  add("rest", [
    [0, (e, t) => { stand(t, 200, "pain", "hip", [540, 860, 1.22, 0], { after: () => { ctx.save(); ctx.globalAlpha = 0.65 + 0.35 * Math.sin(t * 12); glow(540 + 0.7 * 158, FY - 430 - 0.7 * 130, 110, "255,40,40", 1); ctx.restore(); wob(540 + 0.7 * 158, FY - 430 - 0.7 * 130, 74, t, RED); } }); title(e, "IT HURTS?", "", "#FF7466"); }],
    [0.42, (e, t) => { sleep(t, e); title(e, "REST.", "THEN COME BACK.", WHITE, YEL); }]]);
  add("d300", [
    [0, (e, t) => { stand(t, 300, "ready", "hip", [540, 930, 1.06, 0]); title(e, "DAY 300"); }],
    [0.34, (e, t, l) => { ctx.fillStyle = lg(0, 0, 0, 1920, "#FFB347", "#FF7A1A"); ctx.fillRect(X0, -900, WW, 3800); at(540, 1010, 1, 1, 0.02 * Math.sin(t * 3), () => { rr(-360, -560, 720, 1120, 74, INK, 10); rr(-332, -530, 664, 1060, 52, "#EAF1F8"); rr(-332, -530, 664, 120, 50, "#24346F"); word("GYM BROS", 0, -468, 46, WHITE); [["Bro??", -1], ["What are you TAKING?", -1], ["Tell me the secret!", -1], ["+1 a day.", 1]].forEach(([s, k], i) => { const a = i * (l / 4.6), q = back((e - a) / 0.2); if (e < a) return; ctx.font = "800 46px Inter, system-ui, sans-serif"; const w = ctx.measureText(s).width + 60, y = -330 + i * 190; at(k < 0 ? -300 : 300, y, q, q, 0, () => { rr(k < 0 ? 0 : -w, -52, w, 104, 34, k < 0 ? WHITE : GREEN, 7); word(s, k < 0 ? w / 2 : -w / 2, 3, 46, INK); }); }); }); title(e, "THEY NOTICE.", "", WHITE); }]]);
  add("d365", [
    [0, (e, t) => { const c = cnt(e, 0.2, 358, 365); side(t, 365, c.u, [572, 925, 0.97, 0], { night: 1, lit: 1, fire: 1, m: { chest: 0.6, tri: 0.6 } }); title(e, "DAY 365", "", YEL); panel(365, c.n, 365); }],
    [0.38, (e, t) => { cam(540, 960, 1, 0, () => { room(t, 365, { night: 1, fire: 1 }); shade({ night: 1 }); for (const [d, m, a, x, k] of [[1, "worry", "slump", 270, 0.62], [365, "win", "flex", 780, 0.66]]) { glow(x, FY - 330, 420, d > 1 ? "255,208,46" : "127,212,255", 0.45); at(x, FY - 380 - (d > 1 ? 14 * Math.abs(Math.sin(t * 6)) : 0), k * 0.92, k, 0, () => front(bf(d), d, m, a)); } }); addHud(() => { big("DAY 1", 270, 1450, 78, BLUE); big("DAY 365", 790, 1450, 78, YEL); }); title(e, "SAME GUY.", "", WHITE); }],
    [0.76, (e, t) => { stand(t, 365, "win", "flex", [540, 760, 1.32 + 0.06 * e, 0], { night: 1, lit: 1, fire: 1 }); title(e, "SAME ROOM.", "", YEL); }]]);
  add("total", [[0, (e, t, l) => { const v = Easing.easeOutCubic(clamp(e / (l * 0.72), 0, 1)); const f = Math.max(0, e - l * 0.72), z = 1 + 0.03 * e + 0.05 * Math.exp(-f * 6) * (f > 0); at(540, 1010, z, z, 0.012 * Math.sin(t * 9) * (f > 0), () => at(-540, -1010, 1, 1, 0, () => jarShot(t, 9, Math.max(1, Math.round(365 * v))))); if (f > 0) for (let i = 0; i < 40; i++) ell(540 + (hash(i) - 0.5) * 1000 + 30 * Math.sin(t * 4 + i), 560 + ((hash(i + 40) * 500 + f * 700) % 1100) - 60, 13, 9, ["#FFD02E", "#FF7A1A", "#3E8BFF", "#2BD673"][i % 4], 4); title(9, fmt(66795 * v), "PUSH-UPS.", YEL, WHITE); }]]);
  add("honest", [
    [0, (e, t) => { side(t, 364, wave(e, BEAT * 3), [572, 925, 0.97, 0], { warm: 0.12, m: { chest: 0.6, tri: 0.6 } }); title(e, "NO MAGIC.", "", WHITE); }],
    [0.42, (e, t) => { side(t, 365, wave(t, BEAT * 3), [700, 1020, 1.32, 0], { warm: 0.12, num: e > 0.35 ? 365 : 364, m: { chest: 0.6, tri: 0.6 } }); title(e, "JUST +1.", "", YEL); }]]);
  add("cta", [
    [0, (e, t) => { stand(t, 1, "ready", "hip", [540, 770, 1.3, 0], { num: "?" }); title(e, "HOW MANY", "CAN YOU DO?", WHITE, YEL); }],
    [0.55, (e, t) => { stand(t, 1, "ready", "hip", [540, 770, 1.3, 0], { num: "?" }); title(e, "COMMENT", "YOUR NUMBER", WHITE, YEL); addHud(() => { const q = back(e / 0.22); at(540, 1500, q, q, 0, () => { rr(-400, -66, 800, 132, 66, WHITE, 9); ell(-326, 0, 42, 42, YEL, 6); ctx.font = "800 52px Inter, system-ui, sans-serif"; ctx.textAlign = "left"; ctx.textBaseline = "middle"; ctx.fillStyle = INK; const s = "I can do " + ["2", "5", "12", "20", "31"][Math.floor(e / 0.32) % 5]; ctx.fillText(s, -262, 3); if (Math.floor(t * 4) % 2) ctx.fillRect(-262 + ctx.measureText(s).width + 8, -28, 6, 56); }); }); }]]);
  return { d1: ["pop", "good"], d10: ["pop", "drop"], d30: ["pop", "bad", "hit"], sleep: ["whoosh", "soft"], form: ["pop", "good"], d60: ["bad", "hit", "good"], split: ["pop", "rep", "rep", "win"], bad: ["bad", "hit", "whoosh"], knees: ["whoosh", "good"], rest: ["bad", "soft"], back: ["whoosh", "good"], d300: ["pop", "whoosh"], d365: ["cheer", "whoosh", "hit"], total: ["whoosh"], honest: ["whoosh", "good"], cta: ["pop", "good"], hook: ["hit", "whoosh"] };
});
