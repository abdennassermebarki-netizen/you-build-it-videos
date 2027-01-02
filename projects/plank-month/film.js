// "30 days of planks: what really happens", the long film (wide, about 5 and a half minutes). One cut: long.html.
// Chapters: the bet -> day 1 -> how to do one -> easier versions -> week one -> the belt -> day 10 -> the day he quits -> back pain -> day 20 and the six pack -> blood pressure -> day 30 -> the plan -> your number.
import { film as kit } from "../series/film.js";
const DAY = { h: 0, a: 1, f: 2, l: 2, m1: 3, m2: 4, m3: 5, m4: 5, m5: 6, c: 8, d: 10, b1: 14, b2: 14, b3: 15, b4: 15, b5: 15, p: 17, e: 20, s: 22, t: 25, y: 30 };
export const film = (cut) => kit(cut, { id: "plank-month", title: "30 days of planks: what really happens", base: import.meta.url, days: 30, wide: true, body: (d) => 0.06 + 0.36 * ((d - 1) / 29), look: { wall: ["#3FA796", "#8ED6C4"], mat: ["#E5533D", "#C8382F", "#7E1F1C"] }, overlay: ({ G, L, clamp }, t) => {
  const l = Object.values(L).filter((q) => q.scene <= t + 1e-6).at(-1), d = l && (DAY[l.id] ?? DAY[l.id[0]]); if (!d) return; const { rr, ctx } = G, w = 330;
  rr(48, 44, w, 92, 26, "rgba(21,18,28,.86)"); ctx.textBaseline = "middle"; ctx.textAlign = "left"; ctx.font = "900 44px Inter, system-ui, sans-serif"; ctx.fillStyle = "#FFD02E"; ctx.fillText("DAY " + d, 72, 82); ctx.textAlign = "right"; ctx.font = "800 28px Inter, system-ui, sans-serif"; ctx.fillStyle = "rgba(255,255,255,.7)"; ctx.fillText("/ 30", 48 + w - 24, 84); rr(72, 114, w - 48, 10, 5, "rgba(255,255,255,.22)"); rr(72, 114, Math.max(10, (w - 48) * clamp(d / 30, 0, 1)), 10, 5, "#FFD02E"); } },
({ BEAT, FY, X0, WW, YEL, WHITE, BLUE, G, add, title, tag, big, room, shade, wob, side, stand, sleep, xray, cam, W2, bf, back, mmss, clamp, lerp, Easing, TAU, addHud }) => {
  const { ctx, on, at, ell, front, face, glow, hash, io, lg, line, poly, rr, wave, word, man, setBody, INK, GREEN, HOT } = G, RED = "#FF7466", T = title, V = [560, 1030, 1.28, 0], R = { x: 1360, y: 430, z: 128 }, NEAR = [700, 640, 1.6, 0], RN = { ...R, x: 1440, max: 800 }, SKY = { x: 1290, y: 430, z: 128, max: 980 };
  const core = (a, g = 0, b = 0) => ({ abs: a, glutes: g, back: b }), P = (t, d, c = V, o = {}) => side(t, d, o.u || 0, c, { pl: 1, m: core(0.7), ...o, sag: (o.sag || 0) + 6 * Math.sin(t * 4.4) }), who = (t, d, mood, act, o = {}, c = [800, 890, 1.04, 0]) => stand(t, d, mood, act, c, o);
  const up = (e, l, a, b) => Math.min(b, Math.floor(lerp(a, b + 0.99, clamp(e / l, 0, 1)))), fall = (e, k = 0.16) => clamp(e / k, 0, 1) ** 2;
  const bg = (a, b, t = 0) => { ctx.fillStyle = lg(0, 400, 0, 1520, a, b); ctx.fillRect(X0, -400, WW, 2800); for (let i = 0; i < 24; i += 2) { const q = (i / 24) * TAU + t * 0.03; poly([[540, 960], [540 + Math.cos(q) * 2600, 960 + Math.sin(q) * 2600], [540 + Math.cos(q + 0.13) * 2600, 960 + Math.sin(q + 0.13) * 2600]], "rgba(255,255,255,.07)"); } };
  const pop = (e, a, x, y, fn, k = 1) => { const q = back((e - a) / 0.22) * k; if (e >= a && q > 0.01) at(x, y, q, q, 0, fn); };
  const conf = (t, e, n = 70) => { for (let i = 0; i < n; i++) ell(960 + (hash(i) - 0.5) * 1920 + 30 * Math.sin(t * 4 + i), ((hash(i + 40) * 1100 + e * 420) % 1160) - 40, 12, 8, [YEL, HOT, "#3E8BFF", GREEN, WHITE][i % 5], 4); };
  // the stopwatch: seconds held, out of one minute
  const clock = (n, c = WHITE, o = {}) => addHud(() => at(o.x ?? 960, o.y ?? 950, 1, 1, 0, () => { const done = n >= 60; rr(-250, -80, 500, 160, 80, "rgba(21,18,28,.9)", 0); ell(-172, 0, 58, 58, "#2A2536", 0); ctx.beginPath(); ctx.arc(-172, 0, 48, -Math.PI / 2, -Math.PI / 2 + TAU * clamp(n / 60, 0.001, 1)); ctx.strokeStyle = done ? GREEN : YEL; ctx.lineWidth = 15; ctx.lineCap = "round"; ctx.stroke(); at(-172, 0, 1, 1, (n / 60) * TAU, () => line([[0, 5], [0, -28]], WHITE, 7)); ctx.font = "900 128px Inter, system-ui, sans-serif"; ctx.textAlign = "center"; ctx.textBaseline = "middle"; ctx.fillStyle = done ? GREEN : c; ctx.fillText(mmss(n), 68, 7); }));
  const cross = (x, y, k, c = "#FF3B3B") => at(x, y, k, k, 0, () => { for (const [q, w] of [[WHITE, 44], [c, 28]]) { line([[-60, -60], [60, 60]], q, w); line([[60, -60], [-60, 60]], q, w); } }), check = (x, y, k) => at(x, y, k, k, 0, () => { for (const [q, w] of [[WHITE, 44], [GREEN, 28]]) { ctx.lineCap = "round"; line([[-62, 0], [-18, 46]], q, w); line([[-18, 46], [66, -52]], q, w); } });
  const arrow = (a, b, c = GREEN) => { const g = Math.atan2(b[1] - a[1], b[0] - a[0]); for (const [k, w] of [[WHITE, 22], [c, 12]]) { line([a, b], k, w); for (const z of [-0.6, 0.6]) line([[b[0] - 34 * Math.cos(g + z), b[1] - 34 * Math.sin(g + z)], b], k, w); } };
  const guy = (d, mood, act, x, y, k, num = d) => at(x, y, k, k, 0, () => front(bf(Math.max(1, d)), num, mood, act));
  const straight = (p, c = GREEN) => { const A = W2(p.P(700, 0)), S = W2(p.P(-10, 0)); line([A, S], WHITE, 18); line([A, S], c, 10); for (const q of [A, S]) ell(q[0], q[1], 16, 16, c, 6, WHITE); };
  const bubble = (x, y, str, k, c = WHITE, z = 52) => at(x, y, k, k, 0, () => { ctx.font = `800 ${z}px Inter, system-ui, sans-serif`; const w = ctx.measureText(str).width + 70; rr(-w / 2, -z * 1.05, w, z * 2.1, z * 0.8, c, 8); word(str, 0, 3, z, INK); });
  const dust = (e, x = 560) => { if (e > 0.12) for (let i = 0; i < 8; i++) { const a = (i / 8) * Math.PI, r = 60 + 260 * on(e, 0.12, 0.5), k = 1 - on(e, 0.12, 0.6); ell(x + Math.cos(a) * r * 1.5, 1236 - Math.sin(a) * r * 0.35, 34 * k, 26 * k, "rgba(255,255,255,.8)"); } };
  const belly = (p, t, k = 1) => { const q = W2(p.P(215, -8)); at(q[0], q[1], k, k, -p.th, () => { ell(0, 0, 66, 54, "#FF3B2F", 7); for (const s of [-1, 1]) { ell(s * 24, -10, 15, 16, WHITE, 5); ell(s * 24 + 3, -8, 6, 7, INK); line([[s * 44, -36], [s * 10, -24]], INK, 9); } rr(-24, 14, 48, 22, 8, WHITE, 5); line([[-8, 15], [-8, 35]], INK, 4); line([[8, 15], [8, 35]], INK, 4); }); for (let i = 0; i < 3; i++) { const v = (t * 1.6 + i / 3) % 1; for (const s of [-1, 1]) ell(q[0] + s * (70 + v * 70), q[1] - 40 - v * 90, 20 * (1 - v) + 6, 16 * (1 - v) + 5, `rgba(255,255,255,${0.9 * (1 - v)})`, 0); } };
  const bags = (y = FY - 236) => { for (const k of [-1, 1]) at(540 + k * 122, y, 1, 1, 0, () => { ctx.beginPath(); ctx.arc(0, 8, 30, Math.PI, 0); ctx.strokeStyle = INK; ctx.lineWidth = 15; ctx.stroke(); ctx.strokeStyle = WHITE; ctx.lineWidth = 6; ctx.stroke(); line([[-26, 14], [-40, -44]], "#3E9B4C", 16); ell(20, 0, 24, 22, "#FF4D3A", 6); poly([[-66, 10], [66, 10], [56, 150], [-56, 150]], k < 0 ? "#E9C68F" : "#F4F1EA", 8); word("FOOD", 0, 84, 36, INK); }); };
  // a side plank: the front figure laid down on one elbow
  const sidePlank = (t, d, c = [560, 1010, 1.2, 0]) => cam(...c, () => { room(t, d); ell(520, FY + 24, 430, 18, "rgba(20,15,40,.35)"); at(480, FY + 26 - 286 * 0.68 + 3 * Math.sin(t * 5), 0.68, 0.68, 1.36, () => front(bf(d), d, "ready", "side")); });
  const sofa = (t, c = [600, 960, 1.12, 0]) => { let p; cam(...c, () => { room(t, 2); setBody(bf(2)); rr(640, FY - 330, 520, 340, 46, "#2F66D8", 10); rr(1100, FY - 250, 100, 270, 40, "#1F4FB5", 10); ctx.save(); ctx.translate(88, FY + 14); ell(300, 4, 330, 16, "rgba(20,15,40,.3)"); ctx.rotate(-0.262); p = man(0, t, { num: 2, pl: 1, m: core(0.5) }); ctx.restore(); rr(610, FY - 158, 520, 178, 34, "#3E7BF0", 10); line([[640, FY - 108], [1100, FY - 108]], "rgba(0,20,80,.35)", 6); }); return p; };
  const wallBoard = (t, e, rows) => { bg("#8ED6C4", "#3FA796", t); addHud(() => { rr(1010, 250, 720, 640, 22, "#FFF6DC", 11); word("MY PLANK", 1370, 330, 70, INK); line([[1070, 385], [1670, 385]], INK, 6); rows.forEach(([a, b], i) => pop(e, 0.4 + i * 0.35, 1370, 480 + i * 110, () => { word(a, -170, 0, 60, "#2F66D8"); word(b, 160, 0, 66, "#D8433B"); })); }); };
  // ---------- the bet ----------
  add("h1", [
    [0, (e, t) => { P(t, 1, V, { m: core(0.6) }); T(9, "1 MINUTE PLANK?", "CAN YOU?", WHITE, YEL); clock(up(e, 3, 0, 5)); }],
    [0.66, (e, t) => { who(t, 1, "ready", "flex"); if (e > 0.72) T(e - 0.72, "\"EASY!\"", "", YEL, WHITE, R); }]]);
  add("h2", [
    [0, (e, t) => { P(t, 1, V, { pain: 1, sweat: 1, shake: 1.2, angry: 1, m: core(1) }); T(e, "12 SECONDS", "", RED); clock(12); }],
    [0.4, (e, t) => { P(t, 1, V, { u: fall(e), pain: 1, puff: 1, m: {} }); dust(e); T(9, "12 SECONDS", "", RED); clock(12, RED); }]]);
  add("h3", [
    [0, (e, t, l) => { const d = Math.round(lerp(1, 30, clamp(e / l, 0, 1))); P(t, d, V, { sweat: 1, m: core(0.9) }); T(e, "30 DAYS", "1 PLANK A DAY", WHITE, YEL); clock(up(e, l, 12, 58)); }],
    [0.55, (e, t) => { xray(t, 0, [640, 1040, 1.4, 0], { pl: 1, pain: 0, m: core(0.5 + 0.5 * wave(t, 0.9), 0.7, 0.5) }); T(e, "WHAT HAPPENS INSIDE?", "", BLUE); }]]);
  add("h4", [
    [0, (e, t) => { who(t, 14, "worry", "slump", { night: 1 }); T(e, "DAY 14:", "HE QUITS", WHITE, RED, R); }],
    [0.38, (e, t) => { bg("#2F66D8", "#1B3C96", t); addHud(() => { ["COUNT", "HALF", "+5 SEC", "HARDER"].forEach((q, i) => pop(e, 0.12 + i * 0.22, 330 + i * 420, 600, () => { rr(-180, -200, 360, 400, 40, WHITE, 10); word(String(i + 1), 0, -60, 170, "#2F66D8"); ctx.save(); ctx.filter = "blur(9px)"; word(q, 0, 110, 52, INK); ctx.restore(); })); }); T(e, "A BETTER PLAN", "", YEL); }]]);
  add("h5", [
    [0, (e, t) => { who(t, 1, "win", "hip", { num: "+1" }); T(e, "GET DOWN", "WITH HIM!", YEL, WHITE, R); }],
    [0.6, (e, t) => { P(t, 1, V, { u: 1 - io(e / 0.4), num: "+1", m: {} }); T(e, "LET'S GO!", "", GREEN); }]]);
  // ---------- day one ----------
  add("a1", [
    [0, (e, t) => { who(t, 1, "ready", "hip"); T(e, "DAY 1", "", YEL, WHITE, R); }],
    [0.3, (e, t) => { P(t, 1, [820, 1050, 1.7, 0], { u: 1 - io(e / 0.35), m: {}, after: (p) => { const x = W2(p.E); arrow([x[0], x[1] - 230], [x[0], x[1] - 70 + 8 * Math.sin(t * 9)], GREEN); } }); T(e, "ELBOWS DOWN", "", GREEN); }],
    [0.68, (e, t) => { P(t, 1); T(e, "HOLD!", "", YEL); clock(up(e, 1.2, 0, 2)); }]]);
  add("a2", [
    [0, (e, t) => { P(t, 1, V, { m: core(0.5) }); T(e, "EASY!", "", GREEN); clock(5); }],
    [0.34, (e, t) => { P(t, 1, [640, 1040, 1.45, 0], { sweat: 1, shake: 0.4, m: core(0.8) }); T(e, "HMM...", "", YEL); clock(8); }],
    [0.6, (e, t) => { P(t, 1, [560, 1030 + 9 * Math.sin(t * 50), 1.28, 0.007 * Math.sin(t * 45)], { pain: 1, sweat: 1, shake: 1.3, look: 1, m: core(1) }); T(e, "WHY IS THE FLOOR SHAKING?", "", RED, WHITE, { z: 104 }); clock(10); }]]);
  add("a3", [
    [0, (e, t) => { P(t, 1, [760, 1040, 1.6, 0.02], { pain: 1, sweat: 1, shake: 1.6, angry: 1, m: core(1) }); T(e, "12!", "", RED, WHITE, { z: 190, y: 160 }); clock(12, RED); }],
    [0.3, (e, t) => { P(t, 1, [560, 1030 + (e > 0.16 ? 14 * Math.exp(-(e - 0.16) * 8) * Math.abs(Math.sin((e - 0.16) * 24)) : 0), 1.28, 0], { u: fall(e), pain: 1, puff: 1, m: {} }); dust(e); T(e, "FACE FIRST.", "", WHITE); clock(12, RED); }]]);
  add("a4", [[0, (e, t) => { stand(t, 1, "worry", "slump", NEAR, { shake: 1.2 }); T(e, "THAT WAS", "HIM.", WHITE, YEL, RN); }]]);
  add("a5", [[0, (e, t) => { wallBoard(t, e, [["DAY 1", "12 SEC"]]); at(150, 1100, 0.9, 0.9, 0, () => front(bf(1), 1, "ready", "hip")); T(e, "HIS START", "", WHITE, WHITE, { x: 700, y: 130, max: 700 }); }]]);
  // ---------- how to do one ----------
  const wrong = (t, c = V, o = {}) => P(t, 2, c, { sag: 82, m: {}, ...o });
  add("f1", [
    [0, (e, t) => { P(t, 2, V, { sag: 82 * io((e - 0.5) / 0.5), m: core(0.4) }); T(e, "DAY 2"); clock(up(e, 2, 3, 9)); }],
    [0.48, (e, t) => { wrong(t); T(e, "SEE THE MISTAKE?", "", RED); addHud(() => { const k = 1 + 0.06 * Math.sin(t * 6); at(1610, 560, k, k, 0, () => big("?", 0, 0, 260, YEL, back(e / 0.2))); }); }]]);
  add("f2", [
    [0, (e, t) => { wrong(t, V, { after: (p) => { const a = W2(p.P(700, 0)), h = W2(p.P(300, 0)), s = W2(p.P(0, 0)); ctx.beginPath(); ctx.moveTo(...a); ctx.quadraticCurveTo(h[0], h[1] + 90, ...s); for (const [c, w] of [[WHITE, 18], ["#FF3B3B", 10]]) { ctx.strokeStyle = c; ctx.lineWidth = w; ctx.stroke(); } } }); T(e, "LIKE AN OLD BRIDGE", "", RED); }],
    [0.52, (e, t) => { wrong(t, [660, 1040, 1.55, 0], { pain: 1, after: (p) => { const q = W2(p.P(230, 56)); glow(q[0], q[1], 150, "255,40,40", 0.75 + 0.25 * Math.sin(t * 12)); tag("LOWER BACK", q, [q[0] - 60, q[1] - 170], "#FF3B3B", on(e, 0.2), 40); } }); T(e, "THE BACK DOES ALL THE WORK", "", RED, WHITE, { z: 100 }); }]]);
  const NAMES = ["ELBOWS", "STRAIGHT", "SQUEEZE", "BREATHE"], checks = (n, e) => addHud(() => NAMES.forEach((q, i) => { const x = 270 + i * 460, k = i === n ? 1 + 0.12 * Math.exp(-e * 8) : 1; at(x, 970, k, k, 0, () => { rr(-215, -52, 430, 104, 30, i < n ? GREEN : i === n ? YEL : "rgba(21,18,28,.82)", 7, i <= n ? WHITE : "rgba(255,255,255,.4)"); word(i + 1 + "  " + q, 0, 3, 44, i <= n ? INK : "rgba(255,255,255,.75)"); }); }));
  add("f3", [[0, (e, t) => { who(t, 2, "ready", "hip"); T(e, "4 CHECKS", "DO THEM WITH ME", YEL, WHITE, R); checks(-1, e); }]]);
  add("f4", [[0, (e, t) => { P(t, 2, [800, 1070, 1.6, 0], { m: {}, after: (p) => { const s = W2(p.S), x = [s[0] + 14, FY]; line([s, x], WHITE, 20); line([s, x], GREEN, 11); for (const q of [s, x]) ell(q[0], q[1], 17, 17, GREEN, 6, WHITE); } }); T(e, "1. ELBOWS UNDER SHOULDERS", "", GREEN, WHITE, { z: 104 }); checks(0, e); }]]);
  add("f5", [[0, (e, t) => { const s = 82 * (1 - io((e - 0.7) / 0.5)); P(t, 2, V, { sag: s, m: core(0.5), after: (p) => straight(p, s > 25 ? "#FF3B3B" : GREEN) }); T(e, "2. ONE STRAIGHT LINE", "", GREEN); checks(1, e); }]]);
  add("f6", [
    [0, (e, t) => { P(t, 2, [560, 1050, 1.5, 0], { m: core(1, 1), after: (p) => { tag("BUTT", W2(p.P(320, 56)), [W2(p.P(310, 0))[0] - 60, FY - 330], HOT, on(e, 0.1), 40); tag("BELLY", W2(p.P(200, -46)), [W2(p.P(200, 0))[0] + 40, FY - 390], HOT, on(e, 0.7), 40); } }); T(e, "3. SQUEEZE!", "", HOT); checks(2, e); }],
    [0.52, (e, t) => { const q = wave(e, 0.9); P(t, 2, [620, 1060, 1.7, 0], { sweat: 1, m: core(1), after: (p) => { const b = W2(p.P(205, -62)), y = b[1] + 74 - 34 * q; at(b[0], y, 1, 1, 0, () => { rr(-30, 30, 60, 190, 26, G.SK[1], 8); rr(-15, -30, 30, 90, 15, G.SK[0], 7); }); if (q > 0.8) wob(b[0], b[1] + 10, 44, t); } }); T(e, "POKE!", "", YEL); checks(2, e + 9); }]]);
  add("f7", [[0, (e, t) => { const q = wave(e, 1.8); P(t, 2, [900, 1070, 1.75 + 0.03 * q, 0], { puff: q > 0.45, m: {}, after: (p) => { const h = W2(p.P(-190, -40)); if (e < 1.4) arrow([h[0] + 10, h[1] + 30], [h[0] + 26, FY - 10], GREEN); } }); T(e, "4. LOOK DOWN + BREATHE", "", BLUE, WHITE, { z: 108 }); checks(3, e); }]]);
  add("f8", [[0, (e, t) => { P(t, 2, V, { sweat: 1, shake: 0.6, num: " ", m: core(1, 0.8), after: (p) => belly(p, t) }); T(e, "HARDER = WORKING", "", YEL); checks(4, e); }]]);
  // ---------- easier versions ----------
  add("l1", [[0, (e, t) => { const w = e < 1.4; who(t, 2, w ? "worry" : "ready", w ? "slump" : "hip"); T(e, "TOO HARD?", "YOU HAVE OPTIONS", WHITE, GREEN, { ...R, z: 116 }); }]]);
  add("l2", [[0, (e, t) => { side(t, 2, 0, V, { kn: 1, pl: 1, sag: 5 * Math.sin(t * 4.4), m: core(0.7), after: (p) => tag("KNEES DOWN", W2(p.K), [330, FY - 320], GREEN, on(e, 0.15), 42) }); T(e, "EASIER: KNEES", "", GREEN); }]]);
  add("l3", [
    [0, (e, t) => { sofa(t); T(e, "EVEN EASIER: SOFA", "", GREEN); }],
    [0.68, (e, t) => { sofa(t, [700, 960, 1.35, 0]); T(e, "HIGHER = EASIER", "", YEL); }]]);
  add("l4", [
    [0, (e, t) => { bg("#25A08D", "#127566", t); addHud(() => { ["SOFA", "KNEES", "FLOOR"].forEach((q, i) => pop(e, 0.2 + i * 0.3, 480 + i * 430, 520 + i * 140, () => { rr(-210, -72, 420, 144, 32, [GREEN, YEL, HOT][i], 9); word(q, 0, 4, 72, INK); })); }); T(e, "WHERE CAN YOU HOLD 10?", "", WHITE, WHITE, { z: 108 }); }],
    [0.55, (e, t) => { who(t, 2, "win", "flex"); T(e, "THAT'S", "YOUR LEVEL", WHITE, YEL, R); }]]);
  // ---------- week one ----------
  add("m1", [
    [0, (e, t) => { stand(t, 3, "win", "hip", NEAR); addHud(() => bubble(1400, 480, "HA HA HA!", back((e - 0.1) / 0.2) * (1 + 0.05 * Math.sin(t * 20)), WHITE, 90)); T(e, "DAY 3", "", WHITE, WHITE, { x: 1400, y: 210, z: 128, max: 700 }); }],
    [0.6, (e, t) => { stand(t, 3, "pain", "slump", NEAR, { shake: 1.2, after: () => glow(540, FY - 330, 150, "255,60,40", 0.6 + 0.3 * Math.sin(t * 12)) }); T(e, "BIG", "MISTAKE!", WHITE, RED, RN); }]]);
  add("m2", [
    [0, (e, t) => { stand(t, 4, "pain", "slump", [720, 720, 1.5, 0], { after: () => glow(540, FY - 330, 140, "255,60,40", 0.7) }); T(e, "SO SORE!", "NORMAL.", RED, GREEN, RN); }],
    [0.45, (e, t) => { bg("#4B6BD8", "#2A3F96", t); at(140, 1140, 0.86, 0.86, 0, () => front(bf(4), 4, e > 1.6 ? "win" : "worry", "slump")); addHud(() => ["DAY 1", "DAY 2", "DAY 3", "DAY 4"].forEach((q, i) => { const h = [330, 390, 170, 40][i] * on(e, 0.2 + i * 0.3, 0.4), x = 960 + i * 220; rr(x - 70, 860 - h, 140, h + 4, 14, ["#FF7A1A", "#FF4D3A", "#FFC61F", GREEN][i], 8); word(q, x, 910, 42, WHITE); })); T(e, "SORENESS FADES", "", WHITE); }]]);
  add("m3", [
    [0, (e, t, l) => { P(t, 5, V, { sweat: 1, shake: 0.5, m: core(0.9) }); T(e, "DAY 5", "", YEL); clock(up(e, l * 0.8, 10, 20)); }],
    [0.48, (e, t) => { stand(t, 5, "shock", "slump", NEAR); T(e, "SO FAST?", "", YEL, WHITE, RN); addHud(() => big("12 → 20", 1440, 640, 150, GREEN, back((e - 0.3) / 0.2))); }]]);
  add("m4", [
    [0, (e, t) => { bg("#4B6BD8", "#2A3F96", t); guy(1, "worry", "flex", 180, 1060, 0.72); guy(5, "worry", "flex", 900, 1060, 0.72); addHud(() => big("=", 960, 560, 260, WHITE, back((e - 0.3) / 0.2))); T(e, "SAME MUSCLES", "", WHITE); }],
    [0.48, (e, t) => { xray(t, 0, [700, 1040, 1.4, 0], { pl: 1, pain: 0, num: 5, m: core(0.3 + 0.7 * wave(t, 0.8), 0.5), after: (p) => { const h = W2(p.P(-134, 14)), a = W2(p.P(0, 0)), b = W2(p.P(230, 0)); glow(h[0], h[1], 170, "127,212,255", 0.8); for (let i = 0; i < 6; i++) { const v = (t * 1.3 + i / 6) % 1, q = v < 0.4 ? [lerp(h[0], a[0], v / 0.4), lerp(h[1], a[1], v / 0.4)] : [lerp(a[0], b[0], (v - 0.4) / 0.6), lerp(a[1], b[1], (v - 0.4) / 0.6)]; ell(q[0], q[1], 13, 13, YEL, 5, WHITE); } } }); T(e, "HIS BRAIN LEARNED", "", BLUE); }]]);
  add("m5", [[0, (e, t) => { bg("#25A08D", "#127566", t); [[-60, 3], [540, 6], [1140, 9]].forEach(([x, d], i) => guy(6, "win", i === 1 ? "flex" : "hip", x, 1130 - 26 * Math.abs(Math.sin(t * 5 + i)), 0.72, 6)); addHud(() => ["FRONT", "SIDES", "BACK"].forEach((q, i) => big(q, 360 + i * 600, 990, 90, [YEL, WHITE, GREEN][i]))); T(e, "ONE TEAM", "", YEL); }]]);
  // ---------- the belt ----------
  const pack = (x, y, k) => at(x, y, k, k, 0, () => { for (const a of [-1, 1]) for (let i = 0; i < 3; i++) rr(a * 74 - 62, -170 + i * 116, 124, 100, 34, "#E9A06A", 9); });
  add("c1", [
    [0, (e, t) => { who(t, 8, "ready", "hip"); T(e, "NOT JUST", "THE SIX PACK", WHITE, YEL, R); }],
    [0.52, (e, t) => { bg("#FFB347", "#FF7A1A", t); addHud(() => { pack(960, 600, 1.3 * back(e / 0.2)); if (e > 0.5) cross(960, 600, 2.4 * back((e - 0.5) / 0.2)); }); T(e, "ONLY THIS?", "", WHITE); }]]);
  add("c2", [
    [0, (e, t) => { stand(t, 8, "ready", "hip", NEAR, { after: () => glow(540, FY - 350, 130, "255,120,30", 0.85) }); T(e, "FRONT", "", HOT, WHITE, RN); }],
    [0.32, (e, t) => { stand(t, 8, "ready", "hip", NEAR, { after: () => { for (const k of [-1, 1]) glow(540 + k * 88, FY - 350, 90, "255,208,46", 0.95); } }); T(e, "SIDES", "", YEL, WHITE, RN); }],
    [0.52, (e, t) => { P(t, 8, [620, 1040, 1.5, 0], { m: core(0, 0.5, 1) }); T(e, "BACK", "", GREEN); }],
    [0.72, (e, t) => { stand(t, 8, "ready", "flex", NEAR, { after: () => { const y = FY - 318; rr(540 - 96, y - 34, 192, 68, 16, "#8A5A35", 8); rr(540 - 40, y - 42, 80, 84, 14, YEL, 8); rr(540 - 18, y - 20, 36, 40, 6, "#8A5A35", 6); } }); T(e, "LIKE A", "BELT!", WHITE, YEL, RN); }]]);
  add("c3", [
    [0, (e, t) => { bg("#4FB9F2", "#C9ECFB", t); const h = 40 * Math.abs(Math.sin(t * 9)); ctx.fillStyle = "#61BD64"; ctx.fillRect(X0, 1420, WW, 900); for (let i = 0; i < 9; i++) line([[-1100 + ((i * 420 - t * 900) % 3780 + 3780) % 3780, 1520], [-960 + ((i * 420 - t * 900) % 3780 + 3780) % 3780, 1520]], "rgba(255,255,255,.7)", 14); at(60, 1000 - h, 0.72, 0.72, 0.05 * Math.sin(t * 9), () => front(bf(8), 8, "ready", Math.sin(t * 9) > 0 ? "hip" : "flex")); T(e, "KEEPS YOU", "STEADY", WHITE, YEL, { x: 1420, y: 430, z: 120, max: 860 }); }],
    [0.38, (e, t) => { bg("#4FB9F2", "#C9ECFB", t); ctx.fillStyle = "#61BD64"; ctx.fillRect(X0, 1420, WW, 900); const v = (e * 1.1) % 1; ell(60, 1500, 190 - 90 * Math.sin(v * Math.PI), 20, "rgba(20,60,30,.35)", 0); at(60, 1010 - 220 * Math.sin(v * Math.PI), 0.72, 0.72, 0, () => front(bf(8), 8, "win", "flex")); T(e, "JUMP!", "", YEL, WHITE, { x: 1420, y: 430, z: 120, max: 860 }); }],
    [0.6, (e, t) => { stand(t, 8, "pain", "slump", [760, 800, 1.35, 0.02 * Math.sin(t * 5)], { sweat: 1, after: () => bags() }); T(e, "ALL THE BAGS", "ONE TRIP!", WHITE, YEL, RN); }]]);
  // ---------- day 10 ----------
  const trio = (n) => addHud(() => [0, 1, 2].forEach((i) => { rr(430 + i * 370, 890, 320, 130, 30, i < n ? GREEN : "rgba(21,18,28,.86)", 8, i < n ? WHITE : "rgba(255,255,255,.5)"); word("10 SEC", 590 + i * 370, 958, 62, i < n ? INK : WHITE); }));
  add("d1", [
    [0, (e, t, l) => { P(t, 10, V, { sweat: 1, m: core(0.8) }); T(e, "DAY 10", "", YEL); clock(up(e, l, 8, 30)); }],
    [0.42, (e, t) => { P(t, 10, V, { sag: 82 * io(e / 1), pain: 1, sweat: 1, shake: 1, m: core(0.4) }); T(e, "THE LAST 10: UGLY", "", RED); clock(up(e, 2.6, 20, 30), RED); }]]);
  add("d2", [
    [0, (e, t) => { who(t, 10, "ready", "hip"); T(e, "SMART!", "3 × 10", YEL, WHITE, R); }],
    ...[0.34, 0.56, 0.78].map((f, i) => [f, (e, t) => { P(t, 10, [560, 1030, 1.28, (i - 1) * 0.015], { m: core(0.8, 0.6) }); T(e, "10 + REST", "", [WHITE, YEL, GREEN][i]); trio(i + (e > 0.35 ? 1 : 0)); }])]);
  add("d3", [[0, (e, t) => { P(t, 10, V, { m: core(0.9, 0.8), after: (p) => straight(p) }); T(e, "30 GOOD SECONDS", "", GREEN); addHud(() => check(1690, 440, back((e - 1.2) / 0.2))); }]]);
  add("d4", [
    [0, (e, t) => { P(t, 10, V, { sag: 82 * io((e - 0.6) / 0.5), pain: 1, m: {} }); T(e, "HIPS DROP?", "", RED); if (e > 1.2) addHud(() => cross(960, 900, 1.2 * back((e - 1.2) / 0.2))); }],
    [0.56, (e, t) => { bg("#D8433B", "#8E1F1C", t); addHud(() => { big("BAD SECONDS", 960, 480, 190, WHITE, back(e / 0.2)); big("= 0", 960, 730, 260, YEL, back((e - 0.5) / 0.2)); }); }]]);
  // ---------- the day he quits ----------
  add("b1", [
    [0, (e, t) => { who(t, 14, "worry", "slump", { night: 1 }); T(e, "DAY 14", "SO TIRED", WHITE, BLUE, R); }],
    [0.55, (e, t) => { cam(540, 960 - 10 * e, 1.05, 0, () => { room(t, 14, { night: 1 }); rr(700, FY - 250, 60, 300, 16, "#8A5A35", 9); rr(730, FY - 130, 760, 120, 24, "#F2F0EA", 9); rr(730, FY - 40, 760, 70, 10, "#8A5A35", 9); rr(760, FY - 190, 220, 90, 40, WHITE, 8); rr(960, FY - 176, 520, 130, 40, "#FF8E3C", 9); shade({ night: 1 }); glow(1080, FY - 160, 330, "255,220,140", 0.35 + 0.1 * Math.sin(t * 4)); guy(14, "worry", "slump", 300, 860, 0.68); }); addHud(() => bubble(1240, 430, "COME HERE...", back((e - 0.5) / 0.2), WHITE, 64)); T(e, "THE BED...", "", YEL, WHITE, { x: 1290, y: 190, z: 128, max: 800 }); }]]);
  add("b2", [[0, (e, t) => { sleep(t, e); T(e, "\"JUST ONE", "DAY OFF\"", WHITE, YEL, SKY); }]]);
  add("b3", [
    [0, (e, t) => { who(t, 15, "worry", "slump", { rain: 1 }); T(e, "\"I RUINED IT\"", "", WHITE, WHITE, { ...R, z: 110 }); }],
    [0.62, (e, t) => { stand(t, 15, "worry", "slump", [540, 600, 1.9 + 0.05 * e, 0], { rain: 1 }); T(e, "\"I QUIT.\"", "", RED, WHITE, { x: 960, y: 960, z: 130 }); }]]);
  const cal = (e, miss, x0 = 460) => { for (let i = 0; i < 30; i++) { const c = i % 10, r = Math.floor(i / 10), x = x0 + c * 112, y = 400 + r * 150, m = i === 13; pop(e, i * 0.02, x, y, () => { rr(-48, -58, 96, 116, 18, m ? "#FF4D3A" : miss && i > 13 ? "rgba(255,255,255,.25)" : GREEN, 7); word(String(i + 1), 0, 2, 44, INK); }); } };
  add("b4", [
    [0, (e, t) => { bg("#25A08D", "#127566", t); addHud(() => cal(e, 0)); T(e, "1 MISSED DAY = NOTHING", "", WHITE, WHITE, { z: 108 }); }],
    [0.55, (e, t) => { bg("#5A6478", "#2C3344", t); addHud(() => cal(e + 1, 1)); T(e, "QUITTING = EVERYTHING", "", RED, WHITE, { z: 108 }); }]]);
  add("b5", [
    [0, (e, t) => { who(t, 15, "ready", "hip"); T(e, "THE RULE", "NEVER MISS 2", YEL, WHITE, R); }],
    [0.6, (e, t) => { P(t, 15, V, { u: 1 - io(e / 0.4), m: core(0.7) }); T(e, "HE'S BACK!", "", GREEN); clock(up(e, 1.6, 0, 6)); }]]);
  // ---------- back pain ----------
  add("p1", [[0, (e, t) => { P(t, 17, [620, 1040, 1.45, 0], { sag: 70, pain: 1, m: {}, after: (p) => { const q = W2(p.P(230, 60)); glow(q[0], q[1], 150, "255,40,40", 0.7 + 0.3 * Math.sin(t * 13)); wob(q[0], q[1], 70, t, "#FF3B3B"); } }); T(e, "OUCH! HIS BACK!", "", RED); }]]);
  add("p2", [[0, (e, t, l) => { bg("#2B3A7E", "#141C4A", t); addHud(() => { pop(e, 0.1, 530, 600, () => { rr(-380, -260, 760, 540, 50, "#1E8F55", 10, WHITE); word("BELLY BURNS", 0, -170, 76, WHITE); check(0, -10, 1.3); word("KEEP GOING", 0, 200, 64, YEL); }); pop(e, l * 0.38, 1390, 600, () => { rr(-380, -260, 760, 540, 50, "#B5322C", 10, WHITE); word("BACK HURTS", 0, -170, 76, WHITE); cross(0, -10, 1.2, INK); word("STOP + REST", 0, 200, 64, YEL); }); }); T(e, "KNOW THE DIFFERENCE"); }]]);
  add("p3", [
    [0, (e, t) => { side(t, 17, 0, V, { kn: 1, pl: 1, sag: 5 * Math.sin(t * 4.4), m: core(0.8) }); T(e, "TRY KNEES DOWN", "", GREEN); }],
    [0.55, (e, t) => { bg("#4FB9F2", "#2F66D8", t); addHud(() => { pop(e, 0.05, 960, 600, () => { rr(-230, -230, 460, 460, 60, WHITE, 11); rr(-50, -160, 100, 320, 16, "#FF4D3A", 0); rr(-160, -50, 320, 100, 16, "#FF4D3A", 0); }); }); T(e, "STILL HURTS? SEE A DOCTOR", "", WHITE, WHITE, { z: 104 }); }]]);
  // ---------- day 20, the six pack ----------
  add("e1", [[0, (e, t, l) => { P(t, 20, V, { sweat: 1, m: core(0.8) }); T(e, "DAY 20", "", YEL); clock(up(e, l * 0.6, 28, 45)); }]]);
  add("e2", [
    [0, (e, t) => { who(t, 20, "win", "hip", { after: () => arrow([760, FY - 60], [760, FY - 780 + 12 * Math.sin(t * 5)], GREEN) }); T(e, "STANDS", "TALLER", WHITE, GREEN, R); }],
    [0.3, (e, t) => { stand(t, 20, "win", "slump", [760, 800, 1.35, 0], { after: () => bags() }); T(e, "NO FIGHT", "", GREEN, WHITE, RN); }],
    [0.68, (e, t) => { P(t, 20, [760, 1050, 1.6, 0], { m: core(0.7) }); T(e, "NO SHAKING!", "", GREEN); }]]);
  add("e3", [
    [0, (e, t) => { bg("#8ED6C4", "#3FA796", t); at(100, 1040 - 30 * Math.abs(Math.sin(t * 10)), 0.8, 0.8, 0.06 * Math.sin(t * 10), () => front(bf(20), 20, "win", "flex")); T(e, "TO THE", "MIRROR!", WHITE, YEL, { x: 1420, y: 430, z: 120, max: 860 }); }],
    [0.3, (e, t, l) => { const s = e > l * 0.42; cam(540, 900, 1.12, 0, () => { room(t, 20); rr(150, 470, 780, 800, 30, "#C98A4B", 10); rr(184, 504, 712, 732, 18, "#DDF1FA", 7); ctx.save(); ctx.beginPath(); ctx.roundRect(184, 504, 712, 732, 18); ctx.clip(); at(540, 950, 1.04, 1.04, 0, () => front(bf(20), 20, s ? "shock" : "win", s ? "slump" : "hip")); poly([[184, 900], [500, 504], [580, 504], [184, 1010]], "rgba(255,255,255,.28)"); ctx.restore(); }); if (s) T(e - l * 0.42, "WHERE IS", "MY SIX PACK?", WHITE, RED, { x: 1610, y: 430, z: 112, max: 580 }); }]]);
  add("e4", [
    [0, (e, t) => { stand(t, 20, "worry", "hip", [760, 770, 1.4, 0], { after: () => { for (const [c, w] of [[WHITE, 16], [HOT, 9]]) { ctx.beginPath(); ctx.ellipse(540, FY - 285, 96 + 6 * Math.sin(t * 8), 62, 0, 0, TAU); ctx.strokeStyle = c; ctx.lineWidth = w; ctx.stroke(); } } }); T(e, "THE TRUTH", "IT WON'T MELT FAT", WHITE, RED, { ...R, x: 1420, z: 112, max: 820 }); }],
    [0.55, (e, t) => { bg("#FF8A5C", "#D8433B", t); addHud(() => { pop(e, 0.1, 600, 600, () => { rr(-300, -200, 600, 400, 46, WHITE, 10); big("1:00", 0, -40, 190, INK, 1, WHITE); word("PLANK", 0, 130, 64, INK); }); pop(e, 0.6, 1330, 600, () => { rr(-300, -200, 600, 400, 46, WHITE, 10); big("A FEW", 0, -40, 150, "#D8433B"); word("CALORIES", 0, 130, 64, INK); }); }); T(e, "THE MATH"); }]]);
  add("e5", [[0, (e, t, l) => { bg("#4B6BD8", "#2A3F96", t); addHud(() => { pop(e, 0.1, 560, 620, () => { rr(-350, -240, 700, 480, 46, WHITE, 10); word("PLANK", 0, -160, 72, "#2F66D8"); pack(0, 30, 0.62); word("builds it", 0, 200, 48, INK); }); pop(e, l * 0.46, 1360, 620, () => { rr(-350, -240, 700, 480, 46, WHITE, 10); word("FOOD", 0, -160, 72, "#1E8F55"); ell(0, 20, 130, 118, "#F2F0EA", 8); ell(-34, 0, 42, 34, "#C9742E", 6); ell(44, 14, 36, 36, "#3E9B4C", 6); ell(0, 66, 40, 24, "#FFC21F", 6); word("shows it", 0, 200, 48, INK); }); }); T(e, "YOU NEED BOTH", "", YEL); }]]);
  const FOOD = { PROTEIN: () => { ell(0, 20, 92, 66, WHITE, 8); ell(8, 14, 36, 32, "#FFC21F", 6); }, VEGETABLES: () => { rr(-20, 10, 40, 80, 14, "#8ED07A", 8); for (const [x, y] of [[-50, -10], [50, -10], [0, -46], [-20, 0], [24, 2]]) ell(x, y, 44, 40, "#3E9B4C", 7); }, SLEEP: () => { ell(0, 0, 76, 76, "#FFF3C4", 8); ell(-28, -14, 60, 60, "#2A3F96"); word("Z", 60, -50, 60, "#2A3F96"); } };
  add("e6", [
    [0, (e, t, l) => { bg("#FFD36B", "#FF9A3C", t); addHud(() => Object.entries(FOOD).forEach(([n, f], i) => pop(e, 0.3 + i * l * 0.3, 450 + i * 510, 600 + 12 * Math.sin(t * 3 + i), () => { ell(0, 0, 180, 180, "rgba(255,255,255,.92)", 9); f(); word(n, 0, 240, 56, INK); }))); T(e, "THE BORING PART", "", WHITE); }],
    [0.68, (e, t) => { who(t, 20, "win", "flex"); T(e, "BORING?", "IT WORKS!", WHITE, GREEN, R); }]]);
  // ---------- blood pressure ----------
  const beat = (t) => 1 + 0.13 * Math.max(0, Math.sin(t * 7)) ** 6, heart = (x, y, k) => at(x, y, k, k, 0, () => { G.inkP(new Path2D("M0 90C-150 -10 -120 -120 -50 -120C-20 -120 0 -96 0 -76C0 -96 20 -120 50 -120C120 -120 150 -10 0 90Z"), "#FF4D5A", 7); ctx.beginPath(); ctx.ellipse(-56, -76, 18, 26, 0.6, 0, TAU); ctx.fillStyle = "rgba(255,255,255,.6)"; ctx.fill(); });
  const src = () => addHud(() => word("Edwards et al., 2023, British Journal of Sports Medicine", 960, 1026, 38, WHITE));
  add("s1", [
    [0, (e, t, l) => { bg("#3B4C8F", "#1C2756", t); addHud(() => { const n = Math.round(270 * io(e / (l * 0.7))); for (let i = 0; i < 20; i++) if (i < n / 13.5) rr(430 + 8 * Math.sin(i * 2.1), 860 - i * 24, 380, 26, 5, i % 3 ? WHITE : "#DDE6FF", 5); big(String(n), 1330, 520, 300, YEL); word("STUDIES", 1330, 740, 90, WHITE); }); T(e, "THIS IS COOL"); }],
    [0.6, (e, t) => { bg("#3B4C8F", "#1C2756", t); addHud(() => { heart(620, 600, 1.7 * beat(t)); big("BLOOD", 1300, 520, 170, WHITE); big("PRESSURE", 1300, 690, 170, RED); }); src(); }]]);
  const sit = (t, d, c) => cam(...c, () => { room(t, d); const x = 660, K = 0.9, w = x - 288 * K; ctx.fillStyle = "#F6E8CF"; ctx.fillRect(-1500, -1400, w + 1500, FY + 1414); ctx.fillStyle = "#E2CDA8"; ctx.fillRect(w - 26, -1400, 26, FY + 1414); line([[w, -1400], [w, FY + 14]], INK, 9); setBody(bf(d)); at(x, FY + 14, K, K, 0, () => { ell(-90, 6, 250, 16, "rgba(20,15,40,.35)"); G.squat(1 + 0.012 * Math.sin(t * 4.2), t, { num: d, wall: 1, arms: 0.52, sweat: 1, m: { quads: 1, glutes: 0.4 } }); }); });
  add("s2", [
    [0, (e, t) => { sit(t, 22, [740, 900, 1.15, 0]); T(e, "HOLDING STILL", "LIKE A WALL SIT", WHITE, YEL, { ...R, x: 1390, z: 110 }); }],
    [0.42, (e, t) => { bg("#3B4C8F", "#1C2756", t); addHud(() => { const v = on(e, 0.2, 1.4, Easing.easeInOutCubic), a = lerp(0.9, -0.5, v); for (let i = 0; i < 5; i++) { ctx.beginPath(); ctx.arc(960, 820, 330, Math.PI + (i * Math.PI) / 5, Math.PI + ((i + 1) * Math.PI) / 5); ctx.strokeStyle = [GREEN, "#A7E05A", YEL, HOT, "#FF3B3B"][i]; ctx.lineWidth = 80; ctx.lineCap = "butt"; ctx.stroke(); } at(960, 820, 1, 1, a, () => { line([[0, 20], [0, -300]], INK, 34); line([[0, 20], [0, -300]], WHITE, 18); }); ell(960, 820, 44, 44, INK); }); src(); T(e, "BLOOD PRESSURE: LOWER", "", GREEN, WHITE, { z: 108 }); }],
    [0.74, (e, t) => { bg("#3B4C8F", "#1C2756", t); addHud(() => { [[405, 494, "HOLDS", YEL, "8.2"], [775, 362, "MIX", GREEN, "6.0"], [1145, 273, "WEIGHTS", BLUE, "4.6"], [1515, 269, "CARDIO", WHITE, "4.5"]].forEach(([x, h, n, c, v], i) => { const q = h * on(e, 0.1 + i * 0.1, 0.4); rr(x - 160, 930 - q, 320, q + 4, 16, c, 9); if (q > 100) word(n, x, 930 - q / 2 - 34, 54, INK); if (q > 180) word("-" + v, x, 930 - q / 2 + 44, 72, INK); }); word("mmHg, top number, on average", 1300, 330, 46, WHITE); }); src(); T(e, "THEY CAME OUT ON TOP", "", YEL, WHITE, { z: 108 }); }]]);
  add("s3", [
    [0, (e, t) => { P(t, 22, V, { m: core(0.8, 0.6) }); T(e, "STILL = REAL EXERCISE", "", GREEN, WHITE, { z: 108 }); }],
    [0.42, (e, t) => { bg("#4FB9F2", "#2F66D8", t); addHud(() => { heart(640, 600, 1.5 * beat(t)); pop(e, 0.3, 1300, 600, () => { rr(-330, -150, 660, 300, 60, WHITE, 11); word("HIGH BLOOD PRESSURE?", 0, -44, 52, INK); word("ASK YOUR DOCTOR", 0, 50, 62, "#D8433B"); }); }); T(e, "ONE THING FIRST"); }]]);
  // ---------- friends ----------
  add("t1", [
    [0, (e, t, l) => { P(t, 25, V, { m: core(0.6), look: -1 }); T(e, "DAY 25", "", YEL); clock(up(e, l * 0.9, 38, 52)); }],
    [0.6, (e, t) => { P(t, 25, [900, 1050, 1.7, 0], { m: {}, look: -1 }); addHud(() => bubble(1180, 380, "la la la...", back((e - 0.1) / 0.2), WHITE, 70)); T(e, "WHAT CLOCK?", "", GREEN); }]]);
  add("t2", [
    [0, (e, t) => { cam(540, 870, 1.05, 0, () => { room(t, 25); guy(1, "ready", "hip", 10, 920, 0.64, "?"); guy(25, "win", "hip", 1070, 900, 0.68); }); addHud(() => bubble(960, 330, "How hard can it be?", back((e - 0.5) / 0.2))); T(e, "HIS FRIEND", "", WHITE, WHITE, { x: 960, y: 170, z: 100 }); }],
    [0.5, (e, t) => { P(t, 1, V, { num: "?", u: e < 0.9 ? 0 : fall(e - 0.9), pain: 1, sweat: 1, shake: e < 0.9 ? 1.5 : 0, puff: e > 1, m: core(e < 0.9 ? 1 : 0) }); if (e > 0.9) dust(e - 0.9); T(e, e < 0.9 ? "..." : "9 SECONDS!", "", RED); clock(e < 0.9 ? up(e, 0.9, 5, 9) : 9, RED); }]]);
  // ---------- day 30 ----------
  const N = { night: 1, lit: 1, fire: 1 };
  add("y1", [[0, (e, t) => { who(t, 30, "ready", "hip", { warm: 0.12 }, [800, 890, 1.04 + 0.03 * e, 0]); T(e, "DAY", "30", WHITE, YEL, { ...R, z: 190 }); }]]);
  add("y2", [
    [0, (e, t) => { P(t, 30, V, { ...N, m: core(0.6) }); T(e, "SMOOTH", "", GREEN); clock(up(e, 1.8, 12, 20)); }],
    [0.45, (e, t) => { P(t, 30, [640, 1040, 1.45, 0], { ...N, sweat: 1, shake: 0.4, m: core(1, 0.6) }); T(e, "HERE COMES THE FIRE", "", HOT); clock(up(e, 1.6, 34, 41)); }]]);
  add("y3", [
    [0, (e, t) => { P(t, 30, [820, 1050, 1.6, 0.01], { ...N, pain: 1, sweat: 1, shake: 1.4, m: core(1) }); T(e, "50! SHAKING!", "", RED); clock(up(e, 1.8, 50, 54)); }],
    [0.48, (e, t) => { P(t, 30, V, { ...N, sag: 40 * Math.sin(Math.min(e * 2.4, Math.PI)), pain: 1, sweat: 1, shake: 1.5, angry: 1, m: core(1, 1) }); T(e, "HIPS UP! HIPS UP!", "", YEL); clock(up(e, 1.6, 55, 57)); }]]);
  add("y4", [
    [0, (e, t) => { P(t, 30, [700, 1040, 1.5, -0.015], { ...N, num: " ", pain: 1, sweat: 1, shake: 1.7, m: core(1, 1), after: (p) => belly(p, t, 1.05) }); T(e, "58...", "", WHITE, WHITE, { z: 200, y: 160 }); clock(58); }],
    [0.2, (e, t) => { P(t, 30, [760, 1045, 1.65, 0.015], { ...N, pain: 1, sweat: 1, shake: 1.8, angry: 1, m: core(1, 1) }); T(e, "59...", "", HOT, WHITE, { z: 200, y: 160 }); clock(59); }],
    [0.42, (e, t) => { stand(t, 30, "win", "flex", [800, 850, 1.12 + 0.03 * e, 0], N); T(e, "1 FULL", "MINUTE!", YEL, WHITE, { ...R, z: 150 }); clock(60, WHITE, { x: 1400, y: 820 }); addHud(() => conf(t, e)); }]]);
  add("y5", [
    [0, (e, t) => { bg("#25A08D", "#127566", t); addHud(() => { for (const [x, h, n, c] of [[660, 110, "12", BLUE], [1260, 550, "60", YEL]]) { const v = h * on(e, x > 900 ? 0.9 : 0.2, 0.9); rr(x - 150, 900 - v, 300, v + 4, 22, c, 10); big(n, x, 820 - v, 150, WHITE); } word("DAY 1", 660, 960, 60, WHITE); word("DAY 30", 1260, 960, 60, WHITE); }); T(e, "SECONDS"); }],
    [0.42, (e, t) => { who(t, 30, "win", "flex"); T(e, "5 TIMES", "LONGER", YEL, WHITE, { ...R, z: 150 }); }],
    [0.7, (e, t) => { P(t, 30, V, { m: core(0.7) }); T(e, "ON HIS BEDROOM FLOOR"); }]]);
  add("y6", [[0, (e, t) => { cam(540, 870, 1.05, 0, () => { room(t, 30, { night: 1, fire: 1 }); shade({ night: 1 }); for (const [d, m, a, x] of [[1, "worry", "slump", 40], [30, "win", "flex", 1040]]) { glow(x, FY - 330, 430, d > 1 ? "255,208,46" : "127,212,255", 0.5); guy(d, m, a, x, 860 - (d > 1 ? 14 * Math.abs(Math.sin(t * 6)) : 0), 0.68); } }); addHud(() => { big("12 SEC", 440, 960, 100, BLUE); big("60 SEC", 1480, 960, 100, YEL); }); T(e, "SAME", "GUY", WHITE, YEL, { x: 960, y: 420, z: 110, max: 560 }); }]]);
  // ---------- the plan ----------
  add("z1", [[0, (e, t, l) => { bg("#4B6BD8", "#2A3F96", t); at(120, 1130, 0.86, 0.86, 0, () => front(bf(30), 30, e > l * 0.6 ? "ready" : "worry", "hip")); addHud(() => { ["2:00", "5:00", "10:00"].forEach((q, i) => pop(e, 0.4 + i * 0.5, 1340, 380 + i * 190, () => { rr(-250, -78, 500, 156, 40, WHITE, 9); word(q, 0, 5, 104, INK); if (e > l * 0.55) line([[-270, 40], [lerp(-270, 270, clamp((e - l * 0.55 - i * 0.1) / 0.2, 0, 1)), -30]], "#FF3B3B", 24); })); }); T(e, "LONGER?", "", WHITE); }]]);
  add("z2", [
    [0, (e, t) => { P(t, 30, V, { m: core(0.6) }); T(e, "1 CLEAN MINUTE", "", GREEN); clock(60); }],
    [0.55, (e, t) => { P(t, 30, V, { lift: io((e - 0.1) / 0.4), m: core(1, 1) }); T(e, "DON'T GO LONGER", "GO HARDER", WHITE, YEL); }]]);
  const STEPS = [["COUNT", "how long is your clean plank?"], ["HALF", "3 times, 3 or 4 days a week"], ["+5 SECONDS", "every week"], ["HARDER", "at 1 minute: lift one foot"]];
  const plan = (n, e) => addHud(() => STEPS.forEach(([a, b], i) => { if (i > n) return; const k = i === n ? back(e / 0.25) : 1, y = 300 + i * 178; if (k > 0.01) at(1420, y, k, k, 0, () => { rr(-420, -76, 840, 152, 34, i === n ? YEL : WHITE, 9); ell(-338, 0, 52, 52, i === n ? INK : "#2F66D8", 0); word(String(i + 1), -338, 3, 62, WHITE); ctx.textAlign = "left"; ctx.fillStyle = INK; ctx.font = "900 58px Inter, system-ui, sans-serif"; ctx.fillText(a, -260, -24); ctx.font = "700 36px Inter, system-ui, sans-serif"; ctx.fillText(b, -260, 36); }); }));
  const mini = (t, n, e, str, o = {}) => { P(t, 20, [1130, 880, 0.85, 0], { ...o }); ctx.fillStyle = "rgba(16,22,74,.35)"; ctx.fillRect(X0, -400, WW, 2800); P(t, 20, [1130, 880, 0.85, 0], { ...o, lit: 1 }); plan(n, e); T(9, "THE PLAN", "", WHITE, WHITE, { x: 700, y: 120, z: 110, max: 700 }); addHud(() => big(str, 520, 330, 170, YEL)); };
  add("z3", [[0, (e, t, l) => mini(t, e > l * 0.2 ? 0 : -1, e - l * 0.2, e > l * 0.45 ? up(e - l * 0.45, l * 0.45, 0, 20) + " SEC" : " ", { num: "?" })]]);
  add("z4", [[0, (e, t) => mini(t, 1, e, e > 0.8 ? "20 → 10" : "20", { num: "½" })]]);
  add("z5", [[0, (e, t, l) => mini(t, 2, e, ["10", "15", "20"][Math.min(2, Math.floor(e / (l / 3)))] + " SEC", { num: "+5" })]]);
  add("z6", [
    [0, (e, t) => mini(t, 3, e, "1:00!", { num: 60 })],
    [0.36, (e, t) => { P(t, 30, V, { lift: io((e - 0.1) / 0.4), m: core(1, 1), after: (p) => tag("FOOT UP", [W2(p.P(440, 0))[0] - 380, W2(p.P(440, 0))[1] - 130], [300, FY - 420], GREEN, on(e, 0.4), 44) }); T(e, "LIFT ONE FOOT", "", YEL); }],
    [0.68, (e, t) => { sidePlank(t, 30); T(e, "SIDE PLANK", "", YEL); }]]);
  add("z7", [
    [0, (e, t) => { cam(660, 880, 1.1, 0, () => { room(t, 30); setBody(bf(30)); at(520, FY + 14, 0.9, 0.9, 0, () => G.squat(wave(e, 1.4), t, { num: 30, m: { quads: 1, glutes: 0.7 } })); }); T(e, "+ SQUATS", "", GREEN, WHITE, { ...R, x: 1380 }); }],
    [0.28, (e, t) => { side(t, 30, wave(e, 1.3), V, { m: { chest: 0.9, tri: 0.9 } }); T(e, "+ PUSH-UPS", "", GREEN); }],
    [0.54, (e, t) => { bg("#2F66D8", "#1B3C96", t); at(140, 1080, 0.9, 0.9, 0, () => front(bf(30), 30, "win", "flex")); plan(4, 9); T(e, "THE WHOLE PLAN", "", YEL, WHITE, { x: 1420, y: 140, z: 90, max: 840 }); }]]);
  // ---------- your number ----------
  add("w1", [
    [0, (e, t) => { P(t, 30, V, { m: core(0.8) }); T(e, "NOT STRONG AT FIRST"); }],
    [0.42, (e, t) => { P(t, 1, V, { u: e < 0.8 ? 0 : fall(e - 0.8), pain: 1, sweat: 1, shake: e < 0.8 ? 1.4 : 0, puff: e > 0.9, m: core(e < 0.8 ? 1 : 0) }); if (e > 0.8) dust(e - 0.8); T(e, "JUST 12 SECONDS", "", YEL); clock(12, RED); }]]);
  add("w2", [[0, (e, t, l) => { who(t, 1, e > l * 0.75 ? "win" : "ready", "hip", { num: "?" }); T(e, "YOUR NUMBER?", "", YEL, WHITE, R); addHud(() => { const q = back((e - l * 0.3) / 0.22); if (e > l * 0.3) at(1360, 660, q, q, 0, () => { rr(-400, -66, 800, 132, 66, WHITE, 9); ell(-326, 0, 42, 42, YEL, 6); ctx.font = "800 52px Inter, system-ui, sans-serif"; ctx.textAlign = "left"; ctx.textBaseline = "middle"; ctx.fillStyle = INK; const c = "I held " + ["5", "9", "14", "22", "40", "60"][Math.floor(e / 0.45) % 6] + " seconds"; ctx.fillText(c, -262, 3); if (Math.floor(t * 4) % 2) ctx.fillRect(-262 + ctx.measureText(c).width + 8, -28, 6, 56); }); }); }]]);
  add("w3", [
    [0, (e, t) => { side(t, 1, wave(e, 1.4), V, { pain: 1, shake: 0.8, m: { chest: 1, tri: 1 } }); T(e, "+1 PUSH-UP A DAY", "", YEL); }],
    [0.55, (e, t) => { stand(t, 30, "shock", "slump", [540, 610, 1.7 + 0.1 * e, 0.02], { num: 365 }); T(e, "FOR A YEAR?!", "", RED); }]]);
  // end screen: two empty places for YouTube's own video and subscribe buttons
  add("w4", [[0, (e, t) => { bg("#25A08D", "#127566", t); addHud(() => { rr(110, 330, 860, 484, 34, "rgba(10,40,36,.55)", 8, WHITE); ell(1500, 560, 190, 190, "rgba(10,40,36,.55)", 8, WHITE); }); at(700, 1290, 0.5, 0.5, 0, () => front(bf(30), "+1", "win", "flex")); T(e, "WATCH THIS NEXT", "", YEL); }]]);
  return { h1: ["hit", "pop"], h2: ["bad", "hit"], h4: ["bad", "win"], h5: ["good", "pop"], a1: ["hit", "pop", "good"], a2: ["pop", "soft", "bad"], a3: ["pop", "hit"], a4: ["pop"], a5: ["good"], f1: ["pop", "bad"], f2: ["bad", "hit"], f3: ["good"], f4: ["pop"], f5: ["pop"], f6: ["pop", "pop"], f7: ["soft"], f8: ["win"], l1: ["pop"], l2: ["good"], l3: ["good", "pop"], l4: ["pop", "good"], m1: ["pop", "hit"], m2: ["bad", "good"], m3: ["pop", "good"], m4: ["pop", "whoosh"], m5: ["win"], c1: ["pop", "bad"], c2: ["pop", "pop", "pop", "good"], c3: ["whoosh", "pop", "hit"], d1: ["pop", "bad"], d2: ["good", "rep", "rep", "rep"], d3: ["good"], d4: ["bad", "hit"], b1: ["soft", "soft"], b2: ["soft"], b3: ["soft", "bad"], b4: ["good", "bad"], b5: ["good", "win"], p1: ["hit"], p2: ["pop"], p3: ["good", "pop"], e1: ["pop"], e2: ["good", "good", "good"], e3: ["whoosh", "pop"], e4: ["bad", "pop"], e5: ["pop"], e6: ["pop", "good"], s1: ["whoosh", "soft"], s2: ["pop", "good", "win"], s3: ["good", "pop"], t1: ["pop", "soft"], t2: ["pop", "bad"], y1: ["hit"], y2: ["soft", "bad"], y3: ["bad", "hit"], y4: ["rep", "rep", "cheer"], y5: ["whoosh", "win", "soft"], y6: ["win"], z1: ["pop"], z2: ["good", "good"], z3: ["good"], z4: ["pop"], z5: ["pop"], z6: ["pop", "good", "good"], z7: ["good", "pop", "win"], w1: ["soft", "bad"], w2: ["good"], w3: ["pop", "hit"], w4: ["win"] };
});
