// "Hold this plank until the video ends": the viewer planks with him. The clock runs 30 real seconds. One cut: short.html (about 45 s).
import { film as kit } from "../series/film.js";
export const film = (cut) => kit(cut, { id: "plank-along", title: "Hold this plank until the video ends", base: import.meta.url, days: 30, body: (d) => 0.06 + 0.36 * ((d - 1) / 29), look: { wall: ["#5B7BF0", "#B9CBFF"], mat: ["#FF7A1A", "#E4600F", "#7E3208"] } }, ({ L, FY, YEL, WHITE, BLUE, G, add, title, tag, room, shade, side, stand, cam, W2, bf, back, big, clamp, lerp, TAU, addHud }) => {
  const { ctx, on, at, ell, rr, line, glow, hash, io, wave, GREEN, HOT, INK } = G, RED = "#FF7466", C = [596, 1000, 0.95, 0], D = 12, T0 = L.a.scene, left = (t) => clamp(30 - (t - T0), 0, 30), sec = (t) => Math.ceil(left(t) - 1e-6);
  const core = (a, g = 0) => ({ abs: a, glutes: g }), hold = (t, c, o = {}) => side(t, D, o.u || 0, c, { pl: 1, num: "+1", m: core(0.7), ...o, sag: (o.sag || 0) + 7 * Math.sin(t * 4.4) });
  // the countdown: a ring that empties, and the seconds in the middle
  const clock = (t, k = 1, y = 1500) => addHud(() => { const v = left(t), n = sec(t), hot = v <= 5, b = 1 + 0.1 * Math.exp(-((30 - v) % 1) * 9) * (v < 30 ? 1 : 0), c = hot ? "#FF4D3A" : v <= 10 ? HOT : YEL; at(540, y, k * b, k * b, 0, () => { ell(0, 0, 196, 196, "rgba(21,18,28,.92)", 0); ctx.beginPath(); ctx.arc(0, 0, 164, -Math.PI / 2, -Math.PI / 2 + TAU * Math.max(0.001, v / 30)); ctx.strokeStyle = c; ctx.lineWidth = 34; ctx.lineCap = "round"; ctx.stroke(); big(String(n), 0, 8, 190, hot ? RED : WHITE); }); });
  const you = (p, e, c = YEL) => { const q = back(e / 0.2), h = W2(p.P(-150, 60)); if (q > 0) at(h[0] - 10, h[1] - 190 + 8 * Math.sin(e * 7), q, q, 0, () => { line([[0, 50], [0, 100]], INK, 22); line([[0, 50], [0, 100]], c, 11); big("YOU", 0, 0, 100, c); }); };
  const conf = (t, e) => { for (let i = 0; i < 70; i++) ell(540 + (hash(i) - 0.5) * 1080 + 30 * Math.sin(t * 4 + i), ((hash(i + 40) * 1900 + e * 700) % 2000) - 60, 13, 9, [YEL, HOT, "#3E8BFF", GREEN, WHITE][i % 5], 4); };
  // his belly has a face: happy, worried or angry
  const belly = (p, t, m, k = 1) => { const q = W2(p.P(215, -8)); at(q[0], q[1], k, k, p.th * -1, () => { const a = m === "angry"; ell(0, 0, 66, 54, a ? "#FF3B2F" : "#FF8A3C", 7); for (const s of [-1, 1]) { ell(s * 24, -10, 15, 16, WHITE, 5); ell(s * 24 + 3, -8, 6, 7, INK); if (a) line([[s * 44, -36], [s * 10, -24]], INK, 9); } if (a) { rr(-24, 14, 48, 22, 8, WHITE, 5); line([[-8, 15], [-8, 35]], INK, 4); line([[8, 15], [8, 35]], INK, 4); } else { ctx.beginPath(); ctx.arc(0, 12, 16, 0.2, Math.PI - 0.2); ctx.strokeStyle = INK; ctx.lineWidth = 7; ctx.stroke(); } }); if (m === "angry") for (let i = 0; i < 3; i++) { const v = (t * 1.6 + i / 3) % 1; for (const s of [-1, 1]) ell(q[0] + s * (70 + v * 70), q[1] - 40 - v * 90, 20 * (1 - v) + 6, 16 * (1 - v) + 5, `rgba(255,255,255,${0.9 * (1 - v)})`, 0); } };
  add("hook", [
    [0, (e, t) => { hold(t, C, { sweat: 1, after: (p) => you(p, e + 0.3) }); title(9, "HOLD THIS PLANK", "UNTIL THE VIDEO ENDS"); clock(T0); }],
    [0.52, (e, t) => { const u = e < 0.5 ? 0 : clamp((e - 0.5) / 0.16, 0, 1) ** 2; side(t, 1, u, C, { pl: 1, num: 1, pain: 1, sweat: 1, shake: e < 0.5 ? 1.2 : 0, puff: e > 0.6, m: core(e < 0.5 ? 1 : 0), sag: 7 * Math.sin(t * 4.4) }); title(e, "DAY 1:", "DOWN AT 12", WHITE, RED); }],
    [0.78, (e, t) => { stand(t, D, "ready", "hip", [540, 770, 1.3, 0], { num: "?" }); title(e, "CAN YOU", "BEAT HIM?", WHITE, YEL); }]]);
  add("go", [
    [0, (e, t) => { hold(t, C, { u: 1 - io(e / 0.4), m: {} }); title(e, "GET DOWN!", "", YEL); }],
    ...[["3", 0.245], ["2", 0.422], ["1", 0.57]].map(([n, f], i) => [f, (e, t) => { hold(t, [596 + i * 40, 1000 + i * 20, 0.95 + i * 0.08, 0], { m: {} }); addHud(() => big(n, 540, 520, 430, [WHITE, YEL, HOT][i], back((e + 0.06) / 0.16))); }]),
    [0.68, (e, t) => { hold(t, C, { m: core(0.6) }); addHud(() => big("HOLD!", 540, 480, 260, GREEN, back((e + 0.06) / 0.16))); clock(T0); }]]);
  add("a", [
    [0, (e, t) => { hold(t, C, { num: ' ', m: core(0.4), after: (p) => { you(p, 9); belly(p, t, "happy", back((e - 0.2) / 0.25)); } }); title(e, "EASY, RIGHT?", "", WHITE); clock(t); }],
    [0.45, (e, t) => { hold(t, [620, 1040, 1.12, 0], { m: core(0.7, 0.7), after: (p) => { const A = W2(p.P(700, 0)), S = W2(p.P(-10, 0)); line([A, S], WHITE, 18); line([A, S], GREEN, 10); } }); title(e, "HIPS UP.", "BELLY TIGHT.", GREEN, WHITE); clock(t); }]]);
  add("b", [
    [0, (e, t) => { const q = wave(e, 2.4); hold(t, [860, 1080, 1.45 + 0.04 * q, 0], { sweat: 1, puff: q > 0.5, m: {} }); title(e, q > 0.5 ? "...AND OUT." : "BREATHE IN...", "", BLUE); clock(t); }],
    [0.6, (e, t) => { hold(t, C, { num: ' ', sweat: 1, m: core(0.7), after: (p) => { you(p, 9); belly(p, t, "happy"); for (let i = 0; i < 6; i++) { const v = (t * 0.9 + i / 6) % 1, h = W2(p.P(100 + i * 90, 60)); big("♥", h[0] + 20 * Math.sin(v * 6 + i), h[1] - 40 - v * 230, 62 * (1 - v * 0.5), "#FF5A7A"); } } }); title(e, "LOOKING GREAT!", "", YEL); clock(t); }]]);
  add("c", [
    [0, (e, t) => { hold(t, C, { pain: 1, sweat: 1, shake: 0.7, m: core(0.9) }); title(e, "20 SECONDS LEFT", "", YEL); clock(t); }],
    [0.34, (e, t) => { hold(t, [596, 1000 + 9 * Math.sin(t * 52), 0.95, 0.008 * Math.sin(t * 47)], { pain: 1, sweat: 1, shake: 1.2, m: core(1), look: 1 }); title(e, "FLOOR SHAKING?", "", WHITE); clock(t); }],
    [0.72, (e, t) => { hold(t, [680, 1050, 1.2, 0], { pain: 1, sweat: 1, shake: 1.5, m: core(1), after: (p) => you(p, e, RED) }); title(e, "NO. THAT'S YOU.", "", RED); clock(t); }]]);
  add("d", [
    [0, (e, t) => { hold(t, C, { pain: 1, sweat: 1, shake: 1.1, angry: 1, m: core(1) }); title(e, "TOO HARD?", "", WHITE); clock(t); }],
    [0.24, (e, t) => { side(t, D, 0, [560, 1020, 1.05, 0], { kn: 1, pl: 1, num: "+1", sweat: 1, sag: 5 * Math.sin(t * 4.4), m: core(0.8), after: (p) => tag("KNEES DOWN", W2(p.K), [330, FY - 300], GREEN, on(e, 0.05), 46) }); title(e, "KNEES DOWN.", "DON'T STOP!", GREEN, WHITE); clock(t); }]]);
  add("e", [
    [0, (e, t) => { hold(t, C, { pain: 1, sweat: 1, shake: 1.3, angry: 1, night: 0.6, lit: 1, m: core(1) }); title(e, "10 SECONDS!", "", HOT); clock(t); }],
    [0.32, (e, t) => { hold(t, [560, 1090, 1.6 + 0.03 * e, 0], { num: ' ', night: 0.6, lit: 1, pain: 1, sweat: 1, shake: 1.2, m: core(1), after: (p) => belly(p, t, "angry", 1.15 + 0.06 * Math.sin(t * 18)) }); title(e, "ANGRY BELLY.", "GOOD!", RED, GREEN); clock(t); }]]);
  add("f", [0, 1, 2, 3, 4].map((i) => [i / 5, (e, t) => { hold(t, [596 + (i % 2 ? 40 : 0), 1050, 1.0 + 0.07 * i, (i % 2 ? 1 : -1) * 0.02], { pain: 1, sweat: 1, shake: 1.4 + i * 0.15, angry: 1, night: 0.7, lit: 1, fire: 1, num: i > 2 ? ' ' : '+1', m: core(1, 0.8), after: (p) => i > 2 && belly(p, t, "angry", 1.05) }); title(9, i < 2 ? "5 SECONDS!" : "DON'T DROP!", "", i < 2 ? YEL : RED); clock(t, 1.05 + 0.03 * i); }]));
  add("done", [
    [0, (e, t) => { stand(t, D, "win", "flex", [540, 800, 1.25 + 0.03 * e, 0], { num: "+1" }); conf(t, e); title(e, "YOU DID IT!", "", YEL); }],
    [0.3, (e, t) => { stand(t, D, "win", "hip", [540, 770, 1.3, 0], { num: "+1" }); title(e, "COMMENT", "\"I DID IT\"", WHITE, GREEN); box(t, e, () => "I DID IT!"); }],
    [0.62, (e, t) => { hold(t, C, { u: clamp(e / 0.16, 0, 1) ** 2, pain: 1, puff: 1, m: {}, after: (p) => you(p, e) }); title(e, "DROPPED?", "HOW MANY SECONDS?", WHITE, YEL); box(t, e, (n) => "I held " + ["9", "14", "22", "27"][n % 4] + " sec"); }]]);
  function box(t, e, f) { addHud(() => { const q = back(e / 0.22); at(540, 1500, q, q, 0, () => { rr(-400, -66, 800, 132, 66, WHITE, 9); ell(-326, 0, 42, 42, YEL, 6); ctx.font = "800 52px Inter, system-ui, sans-serif"; ctx.textAlign = "left"; ctx.textBaseline = "middle"; ctx.fillStyle = INK; const s = f(Math.floor(e / 0.4)); ctx.fillText(s, -262, 3); if (Math.floor(t * 4) % 2) ctx.fillRect(-262 + ctx.measureText(s).width + 8, -28, 6, 56); }); }); }
  return { ev: [1, 2, 3, 4, 5].map((i) => ({ t: T0 + 24 + i, s: "rep" })), hook: ["hit", "bad", "whoosh"], go: ["pop", "rep", "rep", "rep", "good"], a: ["pop", "good"], b: ["soft", "good"], c: ["pop", "hit", "bad"], d: ["pop", "good"], e: ["hit", "bad"], f: ["pop", "soft", "soft", "soft", "soft"], done: ["cheer", "good", "pop"] };
});
