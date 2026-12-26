// Don't Eat With Dirty Hands! 19.2s seamless loop, 40 beats at 125 BPM (one beat = 0.48s).
// Everything is a pure function of t. Order of washing: wet, soap (tap off), rub, rinse.
import { ExplainerStage } from "/core/runtime/stage.js";
import { c, setCtx, INK, TAU, PI, sin, cos, abs, min, max, lerp, seg, ramp, hash, back, boing, kf, kf2, mix, paint, ell, rr, line, limb, at, star, sparkle, blobs, bubble, bristo, momoBody, momoHead, bib, germ, SKIN } from "../bristo-momo/cast.js";

const DUR = 19.2, B = 0.48, MUD = "#8a5a34", MUD_D = "#6d4425";
const beat = (t, n = 1) => sin((TAU * t) / (B * n));
const within = (t, a, b) => t >= a && t < b;

/* ---------- TIMELINE ---------- */
const T = { reach: 1.5, yank: 2.2, slap: 2.4, look: 3.84, tapOn: 5.76, tapOff: 6.72, pump: 7.2, rub: 7.68, rinse: 13.44, dry: 14.4, take: 15.84, bite: 16.32, bonk: 17.76, splat: 18.24 };
const POP = [8.64, 9.6, 10.56, 11.52, 12.0, 12.48];           // germs caught, on the beat
const GCOL = [["#a6e01b", "#6ba30c"], ["#ff8a2b", "#d25f0c"], ["#ff5a86", "#cf2d5c"]].map(([c, d]) => ({ c, d }));
const SPOT = [[-42, -36], [40, -30], [0, 46]];
const CAM = [[0, 520, 1050, 1.17], [1.5, 520, 1050, 1.17], [2.3, 520, 1060, 1.14], [3.3, 540, 1040, 1.12], [4.0, 540, 940, 1.36], [5.1, 540, 940, 1.4], [5.7, 560, 1010, 1.1], [7.6, 560, 1020, 1.12], [8.5, 540, 1060, 1.2], [12.9, 540, 1060, 1.24], [13.5, 560, 1010, 1.1], [14.3, 560, 1010, 1.1], [14.8, 540, 960, 1.14], [15.6, 540, 1010, 1.06], [16.3, 540, 930, 1.18], [17.0, 540, 930, 1.18], [17.6, 540, 960, 1.0], [18.2, 540, 960, 1.0], [18.8, 520, 1050, 1.17], [19.2, 520, 1050, 1.17]];

const mudAt = (t) => (t >= T.splat ? back(seg(t, T.splat, T.splat + 0.2)) : 1 - 0.4 * ramp(t, 5.95, 6.7) - 0.6 * ramp(t, 8.2, 10.4));
const foamAt = (t) => ramp(t, 7.7, 9.8) * (1 - ramp(t, 13.55, 14.2));
const waterAt = (t) => max(within(t, T.tapOn, T.tapOff + 0.15) ? min(seg(t, T.tapOn, T.tapOn + 0.12), 1 - seg(t, T.tapOff, T.tapOff + 0.15)) : 0, within(t, T.rinse, T.dry + 0.15) ? min(seg(t, T.rinse, T.rinse + 0.12), 1 - seg(t, T.dry, T.dry + 0.15)) : 0);
const scaredAt = (t) => within(t, T.tapOn, 14);

/* ---------- HANDS ---------- */
const HL = [[0, 325, 1170, -0.15], [1.45, 325, 1170, -0.15], [1.8, 300, 1070, -0.5], [2.4, 250, 1445, -2.9], [3.3, 250, 1445, -2.9], [3.84, 365, 1040, -0.1], [5.3, 365, 1040, -0.1], [5.85, 465, 1200, 0.2], [14.3, 465, 1200, 0.2], [14.7, 290, 1040, -0.2], [15.4, 290, 1040, -0.2], [15.84, 415, 1560, 0.5], [16.22, 375, 905, 0.5], [16.95, 375, 905, 0.5], [17.45, 325, 1170, -0.15], [18.0, 425, 1130, 0.2], [18.24, 440, 1165, 0.35], [18.75, 325, 1170, -0.15], [19.2, 325, 1170, -0.15]];
const HR = [[0, 755, 1170, 0.15], [3.3, 755, 1170, 0.15], [3.84, 715, 1040, 0.1], [5.3, 715, 1040, 0.1], [5.85, 625, 1200, -0.2], [14.3, 625, 1200, -0.2], [14.7, 790, 1040, 0.2], [15.4, 790, 1040, 0.2], [15.9, 755, 1170, 0.15], [17.45, 755, 1170, 0.15], [18.0, 655, 1130, -0.2], [18.24, 640, 1165, -0.35], [18.75, 755, 1170, 0.15], [19.2, 755, 1170, 0.15]];
function handState(t, s) {
  let [x, y, r] = kf2(t, s < 0 ? HL : HR);
  y += 9 * beat(t + (s < 0 ? 0 : 0.24), 2) * (within(t, 2.3, 3.4) ? 0 : 1);
  if (within(t, 0, 1.5) || t > 18.75) r += 0.07 * beat(t, 1) * s;
  const k = ramp(t, 7.55, 7.95) * (1 - ramp(t, 14.0, 14.35)); // together and rubbing
  if (k > 0) {
    const circ = ramp(t, 9.5, 9.75) * (1 - ramp(t, 11.4, 11.65)), fast = ramp(t, 11.4, 11.65);
    const a = (TAU * t) / B, rubX = s * 62 + 20 * s * cos(a) * circ, rubY = s * lerp(40, 26, fast) * sin(fast > 0.5 ? a * 2 : a);
    x = lerp(x, 545 + rubX, k); y = lerp(y, 1190 + rubY, k); r = lerp(r, -s * (0.42 + 0.16 * sin(a) * s), k);
  }
  return { x, y, r, s };
}
const HAND_S = 1.32;
const toWorld = (h, p) => { const a = h.r, q = [p[0] * HAND_S, p[1] * HAND_S]; return [h.x + q[0] * cos(a) - q[1] * sin(a), h.y + q[0] * sin(a) + q[1] * cos(a)]; };
function arm(h) {
  const sx = 540 + h.s * 318, sy = 1010, w = toWorld(h, [0, 62]);
  limb([[sx, sy], [(sx + w[0]) / 2 + h.s * 75, (sy + w[1]) / 2 + 70], w], 88, SKIN, 10);
}
function hand(h, mud, t) {
  const s = h.s, parts = [[-52, -84, 31, 50, -0.26], [0, -98, 32, 54, 0], [52, -84, 31, 50, 0.26], [-s * 88, -14, 28, 46, -s * 0.95], [0, 0, 86, 82, 0]];
  at(h.x, h.y, h.r, HAND_S, HAND_S, () => {
    c.fillStyle = INK; for (const [x, y, a, b, r] of parts) { ell(x, y, a + 9, b + 9, r); c.fill(); }
    c.fillStyle = SKIN; for (const [x, y, a, b, r] of parts) { ell(x, y, a, b, r); c.fill(); }
    c.fillStyle = "#e6d4ff"; ell(0, 10, 55, 48); c.fill(); for (const [x, y, a, b, r] of parts.slice(0, 4)) { ell(x * 1.03, y * 1.06, a * 0.58, b * 0.5, r); c.fill(); }
    if (mud > 0.01) {
      c.save(); c.beginPath(); for (const [x, y, a, b, r] of parts) { c.moveTo(x + a * cos(r), y + a * sin(r)); c.ellipse(x, y, a, b, r, 0, TAU); } c.clip();
      for (const [x, y, r] of [[-46, 26, 44], [-10, 48, 34], [52, -10, 38], [58, 30, 26], [-54, -98, 30], [2, -128, 24], [54, -72, 25], [-s * 96, -20, 26], [-12, -34, 23]]) { ell(x, y, r * mud, r * mud * 0.88); c.fillStyle = MUD_D; c.fill(); ell(x - 3, y - 4, r * mud * 0.82, r * mud * 0.68); c.fillStyle = MUD; c.fill(); ell(x - r * 0.28, y - r * 0.34, r * mud * 0.2, r * mud * 0.11, -0.5); c.fillStyle = "#b98457"; c.fill(); }
      c.restore();
    }
  });
}
const germPos = (t, k) => toWorld(handState(t, k < 3 ? -1 : 1), SPOT[k % 3]);
const gt = (t) => (t * TAU * 40) / DUR / 13; // germ jiggle completes whole cycles per loop
function germsOnHands(t) {
  for (let k = 0; k < 6; k++) {
    let u = 1;
    if (t >= T.splat) u = back(seg(t, T.splat + 0.12 + k * 0.06, T.splat + 0.34 + k * 0.06)); else if (t >= POP[k]) continue;
    if (u <= 0.02) continue;
    const [x, y] = germPos(t, k), hop = abs(beat(t + k * 0.16, 2)) * 12;
    germ(x, y - hop, 45 * u, GCOL[(k * 2 + (k > 2 ? 1 : 0)) % 3], gt(t), k * 2, scaredAt(t));
  }
}
function germsCaught(t) {
  for (let k = 0; k < 6; k++) {
    const u = seg(t, POP[k], POP[k] + 1.9); if (u <= 0 || u >= 1) continue;
    const [x0, y0] = germPos(POP[k], k), s = k % 2 ? 1 : -1, x = x0 + s * (330 * u + 70 * sin(u * PI)) + 16 * sin(t * 5 + k), y = y0 - 420 * u - 760 * u * u;
    germ(x, y, 45, GCOL[(k * 2 + (k > 2 ? 1 : 0)) % 3], gt(t), k * 2, true); bubble(x, y, 90 * back(seg(u, 0, 0.12)), 1);
  }
}

/* ---------- SET ---------- */
function kitchen(t) {
  c.fillStyle = "#ffc79c"; c.fillRect(-900, -500, 2900, 1800);
  for (let i = -8; i < 17; i++) for (let j = -4; j < 9; j++) { rr(i * 130 + 8, j * 130 + 8, 114, 114, 18); c.fillStyle = (i + j) % 2 ? "#ffd9b5" : "#ffeed8"; c.fill(); }
  // window onto the garden
  rr(-60, 40, 290, 330, 30); paint("#fff", 10); rr(-36, 64, 242, 282, 16); paint("#8fdcff", 7); c.save(); c.clip();
  ell(150, 130, 42); c.fillStyle = "#ffe14d"; c.fill(); ell(30, 350, 160, 80); c.fillStyle = "#6fd25a"; c.fill(); ell(210, 370, 130, 80); c.fillStyle = "#4fb944"; c.fill();
  const cx = 60 + 14 * beat(t, 8); c.fillStyle = "#fff"; for (const [x, y, r] of [[0, 0, 24], [28, -8, 28], [58, 2, 22]]) { ell(cx + x, 150 + y, r); c.fill(); } c.restore();
  line([[85, 64], [85, 346]], 12, "#fff"); line([[-36, 205], [206, 205]], 12, "#fff");
  // shelf with fruit jars
  rr(850, 300, 420, 30, 12); paint("#c9743d", 9);
  for (const [x, col, lid] of [[900, "#ff6f7f", "#3aa7ff"], [1010, "#6fd25a", "#ffd23a"], [1120, "#ffb52e", "#ff6fa8"]]) { rr(x - 38, 196, 84, 104, 18); paint("#e9fbff", 8); rr(x - 28, 234, 64, 58, 12); c.fillStyle = col; c.fill(); rr(x - 34, 174, 76, 28, 9); paint(lid, 8); }
}
function table() {
  c.fillStyle = "#e9fff6"; c.fillRect(-900, 1130, 2900, 640); c.fillStyle = "#c8f3e2"; c.fillRect(-900, 1130, 2900, 26);
  c.fillStyle = "#fff"; for (const [x, y, w] of [[-300, 1240, 220], [60, 1200, 120], [930, 1230, 160], [80, 1700, 200], [720, 1722, 150], [1250, 1500, 220]]) { rr(x, y, w, 12, 6); c.fill(); }
  line([[-900, 1130], [2000, 1130]], 10, INK);
  c.fillStyle = "#52c9a5"; c.fillRect(-900, 1770, 2900, 900); line([[-900, 1770], [2000, 1770]], 10, INK);
}
const shadow = (x, y, w) => { ell(x, y, w, w * 0.19); c.fillStyle = "rgba(20,60,70,.16)"; c.fill(); };
function sink(t) {
  ell(545, 1372, 262, 88); paint("#ffffff", 10); ell(545, 1366, 222, 64); paint("#9fd8ea", 8); c.save(); c.clip(); ell(545, 1396, 200, 54); c.fillStyle = "#6fc0dc"; c.fill();
  const w = waterAt(t); if (w) for (let i = 0; i < 3; i++) { const u = (t * 2.2 + i / 3) % 1; ell(545, 1384, 40 + 130 * u, 10 + 34 * u); c.globalAlpha = (1 - u) * w; c.lineWidth = 6; c.strokeStyle = "#fff"; c.stroke(); } c.restore();
}
function tap(t) {
  const pipe = () => { c.beginPath(); c.moveTo(880, 1330); c.lineTo(880, 1090); c.bezierCurveTo(880, 930, 545, 910, 545, 1035); };
  shadow(880, 1338, 80);
  for (const [w, col] of [[66, INK], [46, "#ffd23a"]]) { pipe(); c.lineWidth = w; c.strokeStyle = col; c.lineCap = "butt"; c.lineJoin = "round"; c.stroke(); }
  c.beginPath(); c.moveTo(868, 1320); c.lineTo(868, 1090); c.lineWidth = 9; c.strokeStyle = "rgba(255,255,255,.75)"; c.lineCap = "round"; c.stroke();
  rr(507, 1026, 76, 36, 12); paint("#ffb21c", 9); rr(832, 1312, 96, 36, 14); paint("#ffb21c", 9);
  const on = max(ramp(t, T.tapOn - 0.02, T.tapOn + 0.12) - ramp(t, T.tapOff - 0.1, T.tapOff + 0.05), ramp(t, T.rinse - 0.02, T.rinse + 0.12) - ramp(t, T.dry - 0.1, T.dry + 0.05));
  at(862, 990 + on * 16, 0.12, 1, 1, () => { rr(-14, -6, 28, 44, 8); paint("#ffb21c", 8); rr(-66, -30, 132, 36, 18); paint("#ff5a6e", 9); rr(-48, -22, 60, 9, 4); c.fillStyle = "rgba(255,255,255,.6)"; c.fill(); });
}
function stream(t) {
  const w = waterAt(t); if (!w) return;
  const y1 = 1062 + 310 * w, j = 5 * sin(t * 40);
  c.beginPath(); c.moveTo(520, 1060); c.quadraticCurveTo(516 + j, 1200, 508, y1); c.lineTo(582, y1); c.quadraticCurveTo(574 - j, 1200, 570, 1060); c.closePath(); c.fillStyle = "#4bb9f0"; c.fill(); c.lineWidth = 7; c.strokeStyle = INK; c.stroke();
  for (let i = 0; i < 4; i++) { const u = (t * 3 + i / 4) % 1; line([[532 + i * 9, 1070 + u * 250 * w], [532 + i * 9, 1100 + u * 250 * w]], 7, "#d6f4ff"); }
}
function drop(x, y, r, col = "#4bb9f0") { c.beginPath(); c.moveTo(x, y - r * 1.7); c.quadraticCurveTo(x + r * 1.2, y - r * 0.2, x + r * 0.8, y + r * 0.5); c.arc(x, y + r * 0.35, r * 0.85, 0.2, PI - 0.2); c.quadraticCurveTo(x - r * 1.2, y - r * 0.2, x, y - r * 1.7); c.closePath(); paint(col, 5); }
function splashes(t) {
  const w = waterAt(t); if (!w) return;
  for (let i = 0; i < 10; i++) { const p = t * 2.1 + hash(i), n = Math.floor(p), u = p - n, a = lerp(-1, 1, hash(i * 3.7 + n)); drop(545 + a * 60 + a * 210 * u, 1130 - sin(u * PI) * (90 + 90 * hash(i + n * 2)) + 150 * u * u, 12 * w * (1 - u * 0.4)); }
}
function burst(t, t0, x, y, n, col, R = 260, g = 420) {
  const u = seg(t, t0, t0 + 0.7); if (u <= 0 || u >= 1) return;
  for (let i = 0; i < n; i++) { const a = -PI * (0.08 + (0.84 * (i + hash(i * 5.1 + t0))) / n), v = R * (0.6 + 0.6 * hash(i * 2.3 + t0)); drop(x + cos(a) * v * u, y + sin(a) * v * u + g * u * u, (9 + 9 * hash(i)) * (1 - u * 0.6), col); }
}

/* ---------- PROPS ---------- */
const PX = [[0, 250], [T.yank, 250], [2.5, 560], [15.9, 560], [16.6, 250], [19.2, 250]];
function melon(x, y, rot, s, bites = 0) {
  at(x, y, rot, s, s, () => {
    c.save(); // cut the bites out of the top edge
    if (bites) { c.beginPath(); c.rect(-200, -200, 400, 400); for (const bx of [40, -20, -74].slice(0, bites)) { c.moveTo(bx + 42, -46); c.arc(bx, -46, 42, 0, TAU); } c.clip("evenodd"); }
    const half = (r) => { c.beginPath(); c.arc(0, -46, r, 0, PI); c.closePath(); };
    half(118); paint("#2fa84a", 9); half(99); c.fillStyle = "#e7ffd0"; c.fill(); half(86); c.fillStyle = "#ff4d63"; c.fill();
    for (const [sx, sy] of [[-48, -22], [-16, -4], [20, -20], [50, -26], [2, 22]]) { ell(sx, sy, 6, 9, sx * 0.01); c.fillStyle = INK; c.fill(); }
    line([[-60, -38], [-20, -38]], 7, "rgba(255,255,255,.6)"); c.restore();
    if (bites) { c.save(); half(118); c.clip(); for (const bx of [40, -20, -74].slice(0, bites)) { ell(bx, -46, 42); c.lineWidth = 8; c.strokeStyle = INK; c.stroke(); } c.restore(); }
  });
}
function plate(t) {
  const x = kf(t, PX), y = 1580, tilt = 0.12 * boing(t, 2.5, 4, 6) + 0.05 * boing(t, 17.62, 5, 7);
  shadow(x, y + 22, 165);
  at(x, y, tilt, 1, 1, () => {
    ell(0, 0, 158, 42); paint("#ffffff", 9); ell(0, -5, 116, 26); c.fillStyle = "#cfe6ff"; c.fill();
    const u = seg(t, 17.2, 17.62), sq = 1 + 0.2 * boing(t, 17.62, 5, 7);
    if (t < T.take) melon(0, -54, 0.04, 1); else if (u >= 1) at(0, 14, 0, 1 / sq, sq, () => melon(0, -68, 0.04, 1));
    if (u > 0 && u < 1) melon(lerp(-420, 0, u), -54 - 330 * sin(u * PI), 0.04 - TAU * (1 - u), 1);
  });
}
function bottle(t) {
  const sq = 1 - 0.0 * t, press = max(pumpAt(t, T.pump), pumpAt(t, T.rub));
  shadow(945, 1628, 86);
  at(945, 1625, 0, 1, sq, () => {
    rr(-9, -270 + press * 34, 18, 60, 4); paint("#fff", 7); rr(-86, -292 + press * 34, 118, 32, 14); paint("#fff", 8);
    rr(-40, -222, 80, 34, 10); paint("#ff5a6e", 8); rr(-70, -194, 140, 194, 38); paint("#ff8fc0", 9);
    c.save(); c.clip(); c.fillStyle = "rgba(160,20,90,.18)"; c.fillRect(34, -200, 60, 220); c.restore();
    for (const [x, y, r] of [[-16, -88, 26], [22, -108, 17], [16, -62, 14]]) { ell(x, y, r); paint("#e7fbff", 5); ell(x - r * 0.3, y - r * 0.35, r * 0.25); c.fillStyle = "#fff"; c.fill(); }
    rr(-54, -168, 11, 70, 5); c.fillStyle = "rgba(255,255,255,.7)"; c.fill();
  });
}
const pumpAt = (t, t0) => ramp(t, t0 - 0.02, t0 + 0.07) * (1 - ramp(t, t0 + 0.14, t0 + 0.3));
function soapShots(t) {
  for (const t0 of [T.pump, T.rub]) { const u = seg(t, t0 + 0.05, t0 + 0.45); if (u > 0 && u < 1) { const x = lerp(850, 560, u), y = lerp(1355, 1170, u) - 190 * sin(u * PI); blobs([[x, y, 30], [x + 24, y + 12, 18], [x - 14, y - 16, 16]], "#fff", "#ffc4de", 7); } burst(t, t0 + 0.44, 555, 1160, 7, "#ffffff", 170); }
}
function handFoam(t) {
  const f = foamAt(t); if (f < 0.02) return;
  const L = []; const slide = ramp(t, 13.55, 14.2) * 130;
  for (let i = 0; i < 17; i++) { const a = i * 2.4, q = Math.sqrt((i + 0.5) / 17), k = back(seg(f, i / 24, i / 24 + 0.3)); if (k > 0.05) L.push([545 + cos(a) * 178 * q + 9 * sin((TAU * t) / B + i), 1205 + sin(a) * 88 * q + 7 * cos((TAU * t) / B + i * 2) + slide, (34 + 20 * hash(i)) * k]); }
  if (L.length) blobs(L, "#ffffff", "#c9ecff", 8);
}
function floatBubbles(t) {
  const a = ramp(t, 8, 9) * (1 - ramp(t, 14.6, 15.4)); if (!a) return;
  for (let i = 0; i < 13; i++) { const u = (t * (0.22 + 0.12 * hash(i)) + hash(i * 9.1)) % 1; bubble(545 + (hash(i * 4.3) - 0.5) * 860 + 22 * sin(t * 2 + i), 1330 - 1150 * u, (12 + 24 * hash(i * 1.7)) * sin(u * PI), 0.8 * a); }
}
function splat(t) { // muddy print on the table, wiped by the sliding soap
  const s = back(seg(t, T.slap, T.slap + 0.14)) * (1 - ramp(t, 9.35, 9.6)); if (s <= 0.01 || t < T.slap) return;
  at(250, 1590, 0, s, s * 0.42, () => { c.fillStyle = MUD_D; for (let i = 0; i < 9; i++) { const a = (i / 9) * TAU; ell(cos(a) * 92, sin(a) * 92, 26 + 16 * hash(i)); c.fill(); } ell(0, 0, 100); c.fill(); ell(-8, -10, 78); c.fillStyle = MUD; c.fill(); });
}
const HEAD_TOP = 176;
function ball(t) {
  if (!within(t, 17.3, 19)) return;
  let x, y, sq = 1;
  if (t < T.bonk) { const u = seg(t, 17.3, T.bonk); x = lerp(1190, 560, u); y = lerp(-140, HEAD_TOP - 78, u * u); }
  else if (t < T.splat) { const u = seg(t, T.bonk, T.splat); x = lerp(560, 540, u); y = lerp(HEAD_TOP - 78, 1085, u) - 260 * sin(u * PI) * (1 - u * 0.5); sq = 1 - 0.3 * (1 - seg(u, 0, 0.12)); }
  else { const u = seg(t, T.splat + 0.1, 18.95); x = lerp(540, -330, u); y = lerp(1085, 700, u) - 330 * sin(u * PI); sq = t < T.splat + 0.1 ? 0.76 : 1; }
  at(x, y, t * 7, 1, 1, () => { at(0, 0, -t * 7, 1 / Math.sqrt(sq), sq, () => { ell(0, 0, 82); paint("#fff", 10); });
    c.save(); ell(0, 0, 77); c.clip(); for (let i = 0; i < 5; i++) { const a = (i / 5) * TAU; star(cos(a) * 60, sin(a) * 60, 26, 5, 0.8); c.fillStyle = "#3a8df0"; c.fill(); }
    for (const [mx, my, r] of [[-30, 28, 34], [38, -20, 28], [10, -56, 20], [44, 44, 22]]) { ell(mx, my, r, r * 0.85); c.fillStyle = MUD; c.fill(); } c.restore(); });
}

/* ---------- ACTING ---------- */
const hop = (t, a, b, p, q, h) => { const u = seg(t, a, b); return [lerp(p[0], q[0], u), lerp(p[1], q[1], u) - h * sin(u * PI), u]; };
const G0 = [590, 1690], G1 = [765, 1690], TAP = [862, 975], PUMP = [918, 1372];
function run(t, dir) { const a = t * 26; return { fl: [-26 + 34 * sin(a), -max(0, cos(a)) * 30], fr: [26 - 34 * sin(a), -max(0, -cos(a)) * 30], rot: dir * 0.14 }; }
const land = (t, t0) => 1 - 0.3 * exp0(t - t0) * cos((t - t0) * 22);
const exp0 = (u) => (u < 0 ? 0 : Math.exp(-u * 9));
function shocked(t) { const f = beat(t, 1); return { x: G0[0], y: G0[1], s: 0.9, face: "oh", eye: 1.2, brow: 1, spread: 1, look: [-0.7, -0.6], hl: [-104 - 8 * f, -252 + 22 * f], hr: [104 - 8 * f, -252 - 22 * f], rot: 0.03 * f }; }
function bristoState(t) {
  const f = beat(t, 1), h = beat(t, 2), air = { face: "open", fl: [-46, -26], fr: [46, -10], hl: [-112, -238], hr: [112, -238], brow: -0.4 };
  if (t < T.reach) return shocked(t);
  if (t < T.yank) { const u = ramp(t, T.reach, 2.12); return { x: lerp(G0[0], 445, u), y: G0[1], s: 0.9, face: "strain", brow: -1, look: [-1, 0], hl: [-128, lerp(-150, -96, u)], hr: [70, -70], ...run(t, -1) }; }
  if (t < 2.62) { const u = ramp(t, T.yank, 2.5); return { x: lerp(445, G1[0], u), y: G1[1], s: 0.9, face: "strain", brow: -1, look: [-1, 0], hl: [-128, -96], hr: [-104, -120], fl: [-60, 0], fr: [4, 0], rot: 0.24 * (1 - seg(t, 2.5, 2.62)) }; }
  if (t < T.look) return { x: G1[0], y: G1[1], s: 0.9, sq: land(t, 2.62), face: "worry", brow: -1, look: [-0.8, -0.8], hl: [-66, -110], hr: [100 + 26 * sin((TAU * t) / 0.32), -268] };
  if (t < 5.28) return { x: G1[0], y: G1[1] - 10 * abs(f), s: 0.9, face: "oh", brow: 0.5, look: [-0.8, -1], hl: [-116, -262 + 14 * f], hr: [70, -108] };
  if (t < T.tapOn) { const [x, y, u] = hop(t, 5.28, T.tapOn, G1, TAP, 170); return { x, y, s: lerp(0.9, 0.66, u), ...air }; }
  if (t < T.tapOff) return { x: TAP[0], y: TAP[1] + 16, s: 0.66, sq: land(t, T.tapOn), face: "open", look: [-0.9, 0.8], brow: -0.3, hl: [-112, -228 + 18 * f], hr: [112, -228 - 18 * f] };
  if (t < T.pump) { const [x, y, u] = hop(t, T.tapOff, T.pump, TAP, PUMP, 210); return { x, y, s: lerp(0.66, 0.74, u), ...air, rot: TAU * ramp(u, 0, 1) }; }
  if (t < 8.12) { const k = max(pumpAt(t, T.pump), pumpAt(t, T.rub)), j = within(t, 7.46, T.rub) ? sin(seg(t, 7.46, T.rub) * PI) * 70 : 0; return { x: PUMP[0], y: PUMP[1] + 34 * k - j, s: 0.74, sq: 1 - 0.2 * k, face: "open", look: [-1, -0.3], brow: -0.4, hl: [-114, -200], hr: [114, -200] }; }
  if (t < 8.64) { const [x, y, u] = hop(t, 8.12, 8.64, PUMP, [800, 1672], 150); return { x, y, s: lerp(0.74, 0.9, u), ...air }; }
  if (t < 12.48) { // surfing the soap bar, never touching the hands
    const a = (TAU * (t - 8.64)) / 1.92, x = soapX(t); return { x, y: 1672 - 14 * abs(f), s: 0.9, sq: 1 + 0.05 * f, rot: 0.13 * sin(a), face: "open", eye: abs(h) > 0.93 ? 0 : 1, look: [0, -0.8], brow: -0.3, fl: [-44, 0], fr: [44, 0], hl: [-108, -190 + 62 * h], hr: [108, -190 - 62 * h], blow: 0.7 * sin(a) };
  }
  if (t < 12.96) return { x: 800, y: 1672, s: 0.9, sq: 1 - 0.16 * ramp(t, 12.7, 12.96), face: "smile", look: [0.3, -1], fl: [-44, 0], fr: [44, 0] };
  if (t < T.rinse) { const [x, y, u] = hop(t, 12.96, T.rinse, [800, 1672], TAP, 170); return { x, y, s: lerp(0.9, 0.66, u), ...air }; }
  if (t < T.dry) return { x: TAP[0], y: TAP[1] + 16, s: 0.66, sq: land(t, T.rinse), face: "open", look: [-0.9, 0.8], brow: -0.3, hl: [-112, -228 + 18 * f], hr: [112, -228 - 18 * f] };
  if (t < 14.88) { const [x, y, u] = hop(t, T.dry, 14.88, TAP, G1, 200); return { x, y, s: lerp(0.66, 0.9, u), ...air, rot: -TAU * ramp(u, 0, 1) }; }
  if (t < 15.9) return { x: G1[0], y: G1[1] - 46 * abs(f) * (1 - ramp(t, 15.5, 15.8)), s: 0.9, sq: land(t, 14.88), face: "open", eye: t < 15.4 ? 0 : 1, look: [-0.8, -0.2], hl: t < 15.4 ? [-104, -250] : [-126, -130], hr: [104, -250 + (t < 15.4 ? 0 : 140)] };
  if (t < 16.6) return { x: kf(t, PX) + 198, y: G1[1], s: 0.9, face: "smile", look: [-0.8, 0], hl: [-120, -112], hr: [-92, -128], ...run(t, -1) };
  if (t < 17.15) return { x: lerp(448, G0[0], ramp(t, 16.6, 17.15)), y: G0[1], s: 0.9, face: "open", look: [0, -1], hl: [-90, -120], hr: [90, -120], ...run(t, 1) };
  if (t < T.bonk) return { x: G0[0], y: G0[1] - 26 * abs(f), s: 0.9, face: "open", eye: 0, hl: [-104, -240], hr: [104, -240] };
  if (t < T.splat) return { x: G0[0], y: G0[1], s: 0.9, face: "oh", eye: 1.1, brow: 0.6, look: [-0.2, -1], hl: [-88, -110], hr: [88, -110] };
  const k = ramp(t, T.splat, T.splat + 0.14), q = shocked(t), g = (a, b) => [lerp(a[0], b[0], k), lerp(a[1], b[1], k)];
  return { ...q, y: q.y - 60 * sin(seg(t, T.splat, T.splat + 0.3) * PI), spread: k, hl: g([-88, -110], q.hl), hr: g([88, -110], q.hr) };
}
const soapX = (t) => (t < 8.64 ? lerp(1300, 800, ramp(t, 8.15, 8.6)) : t < 12.48 ? 530 + 270 * cos((TAU * (t - 8.64)) / 1.92) : lerp(800, 1300, ramp(t, 13, 13.5)));
function soapBar(t) {
  if (!within(t, 8.15, 13.5)) return; const x = soapX(t); shadow(x, 1712, 96);
  if (within(t, 8.64, 12.6)) blobs([0, 1, 2, 3].map((i) => [soapX(t - 0.07 * (i + 1)), 1706 + 5 * sin(i * 2 + t * 9), 22 - i * 4]), "#fff", "#c9ecff", 6);
  rr(x - 88, 1664, 176, 46, 22); paint("#ff8fc0", 9); rr(x - 62, 1674, 84, 10, 5); c.fillStyle = "rgba(255,255,255,.75)"; c.fill();
}
function momoState(t) {
  const blink = (a) => 1 - sin(seg(t, a, a + 0.2) * PI), lookX = kf(t, [[0, -0.6], [2.3, -0.7], [2.65, 0.1], [3.5, 0.2], [3.9, -0.8], [4.25, -0.8], [4.4, 0.8], [4.6, 0.8], [4.75, 0], [5.2, 0], [5.5, 0.7], [7.0, 0.7], [7.6, 0], [15.3, 0], [15.7, 0], [17.3, 0.1], [17.6, 0.6], [17.76, 0], [18.3, 0], [18.8, -0.6]]);
  const lookY = kf(t, [[0, 1], [3.4, 1], [3.9, 0.9], [5.2, 0.9], [5.6, 0.4], [7.6, 1], [14.3, 1], [14.6, 0], [15.4, 0.8], [16.2, 0.6], [17.2, 0], [17.6, -1], [17.85, -0.6], [18.24, 1], [19.2, 1]]);
  const o = kf(t, [[0, 0.5], [1.4, 0.5], [2.2, 0.72], [2.5, 0.72], [2.75, 0.2], [4.3, 0.16], [4.55, 0.16], [4.72, 0.9], [5.25, 0.8], [5.7, 0.26], [7.6, 0.26], [8.1, 0.42], [13.4, 0.42], [14.5, 0.5], [15.7, 0.4], [16.08, 0.86], [16.26, 0.86], [16.34, 0.12], [16.52, 0.12], [16.68, 0.7], [16.8, 0.12], [17.5, 0.12], [17.7, 0.4], [18.24, 0.4], [18.4, 0.7], [18.85, 0.5], [19.2, 0.5]]);
  const chew = within(t, 16.34, 17.6) ? abs(sin((TAU * t) / 0.48)) : 0, happy = within(t, 8.1, 13.3) || within(t, 14.7, 15.4) || within(t, 16.8, 17.4) ? 1 : 0;
  const brow = kf(t, [[0, 0.3], [2.4, 0.3], [2.7, 1], [5.3, 1], [5.8, 0.3], [7.8, 0], [17.5, 0], [17.8, 0.9], [18.5, 0.9], [18.9, 0.3]]);
  const bonk = t >= T.bonk ? 34 * exp0(t - T.bonk) : 0, groove = within(t, 7.9, 13.5) ? 1 : 0.35;
  return { dx: 0, dy: 7 * beat(t, 1) * groove + bonk, rot: 0.035 * beat(t, 4) * groove + 0.09 * (ramp(t, 2.6, 2.85) - ramp(t, 3.3, 3.7)), o, happy, brow, dark: 0, clean: [1, 1, 1, 1, 1, 1], look: [lookX, lookY], eye: min(blink(1.0), blink(3.1), blink(6.5), blink(14.45)), pl: 0.9 * chew, pr: chew ? 0.9 * (1 - chew) : 0, ear: 0.12 * boing(t, T.bonk, 4, 4) };
}
const MS = 0.72; // Momo is drawn smaller than in the toothbrush film so the hands can be the stars
const inMomo = (fn) => at(540, 130, 0, MS, MS, () => { c.translate(-540, -250); fn(); });

function scene(t) {
  kitchen(t);
  const m = momoState(t);
  inMomo(() => { momoBody(); bib(); momoHead(m); });
  table(); sink(t); tap(t); stream(t); splat(t);
  const b = bristoState(t), onTap = b.s < 0.72 || (b.y < 1300 && t < 15);
  const L = handState(t, -1), R = handState(t, 1), mud = mudAt(t);
  const holding = within(t, T.take, 16.98), bites = t < T.bite ? 0 : t < 16.8 ? 1 : 2;
  if (onTap) bristo(b);
  plate(t);
  arm(L); arm(R);
  hand(L, mud, t); hand(R, mud, t);
  if (holding) { melon(L.x + lerp(145, 170, ramp(t, T.take, 16.1)), L.y - lerp(34, 104, ramp(t, T.take, 16.1)) - 26 * boing(t, T.bite, 4, 7) - 50 * ramp(t, 16.8, 16.98), -0.12 * ramp(t, T.take, 16.1), 1.12 * (1 - ramp(t, 16.8, 16.98)) + 0.01, bites); }
  handFoam(t); germsOnHands(t); splashes(t);
  bottle(t); soapBar(t);
  if (!onTap) { if (b.y > 1500) shadow(b.x, 1698, 66); bristo(b); }
  soapShots(t); germsCaught(t); floatBubbles(t);
  burst(t, T.slap, 250, 1560, 11, MUD, 300); burst(t, T.dry + 0.2, 545, 1150, 12, "#4bb9f0", 420, 300); burst(t, T.bite, 520, 800, 8, "#ff4d63", 220); burst(t, 16.8, 520, 800, 7, "#ff4d63", 200); burst(t, T.splat, 540, 1120, 16, MUD, 420);
  if (within(t, 14.6, 17.2)) [[L, -70, -120], [L, 40, 20], [R, 70, -120], [R, -40, 20], [R, 10, -150]].forEach(([h, x, y], i) => { const p = toWorld(h, [x, y]); sparkle(p[0], p[1], 40 * max(0, sin((TAU * (t + i * 0.19)) / 0.96)) * (1 - ramp(t, 16.8, 17.2))); });
  ball(t);
}

const stage = new ExplainerStage({ id: "dirty-hands", title: "Don't Eat With Dirty Hands!", duration: DUR, fps: 30, aspect: "9:16", chapters: [], captions: [], events: [] });
stage.start((screenT, st) => {
  const t = ((screenT % DUR) + DUR) % DUR;
  setCtx(st.ctx); c.clearRect(0, 0, st.W, st.H); c.save();
  const [x, y, z] = kf2(t, CAM), base = st.isPortrait ? 1 : 0.6;
  c.translate(st.W / 2, st.H / 2); c.scale(z * base, z * base); c.translate(-x, -y);
  scene(t); c.restore();
});
