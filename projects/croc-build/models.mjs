// Crocodile and zebra meshes built from signed distance fields with surface nets.
// Croc body frame (metres): x forward, y up, z to its left, belly at y = 0.
// Head frame: origin at the jaw hinge. Tail segments: origin at the segment's front, extending along -x.
// Leg meshes: joint at the origin, limb along -y. Zebra frame: ground at y = 0.
import { setOut, writeManifest, save, manifest, ell, rcone, smin, smax, sminAll, chain } from "./sdf-lib.mjs";

const OUT = new URL("./models/", import.meta.url).pathname;
setOut(OUT);
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const lerp = (a, b, t) => a + (b - a) * t;

export const HINGE = [1.0, .24, 0];
export const TAIL0 = -.75, TAILSEG = .32, NTAIL = 6;
export const tailR = (i) => lerp(.2, .045, i / NTAIL);

// ---------- Skull and jaw (head frame) ----------
function snout(x, y, z, k = 0) {
  const u = clamp((x - .05) / .8);
  return ell(x, y, z, .45, .02, 0, .43 + k, lerp(.075, .042, u) + k, lerp(.15, .065, u) + k);
}
function upperHead(x, y, z, k = 0, solid = false) {
  const az = Math.abs(z);
  let d = sminAll(.06,
    ell(x, y, z, .08, .055, 0, .2 + k, .095 + k, .19 + k),
    snout(x, y, z, k),
    ell(x, y, az, .14, .1, .075, .065 + k, .055 + k, .055 + k),        // raised eye bumps
    ell(x, y, z, .84, .055, 0, .05 + k, .035 + k, .05 + k));          // nostril knob on the tip
  d = smax(d, -(y + .02), .015);                                      // flat palate
  if (!solid) {
    d = smax(d, -ell(x, y, az, .14, .12, .08, .04, .04, .04), .012);   // eye sockets
    d = smax(d, -ell(x, y, az, -.02, .13, .06, .035, .03, .025), .01); // skull windows
    d = smax(d, -ell(x, y, z, .85, .09, 0, .025, .02, .03), .01);      // nasal opening
  }
  return d;
}
function lowerJaw(x, y, z, k = 0, solid = false) {
  const az = Math.abs(z);
  let d = sminAll(.03,
    chain(x, y, az, [[-.1, -.035, .17], [.15, -.05, .155], [.5, -.05, .1], [.84, -.04, .045]], [.038 + k, .036 + k, .03 + k, .028 + k]),
    ell(x, y, z, .82, -.045, 0, .06 + k, .03 + k, .06 + k));
  if (solid) d = smin(d, ell(x, y, z, .35, -.06, 0, .45, .025 + k, lerp(.15, .1, .5) + k), .04);
  return d;
}
save("skull", (x, y, z) => upperHead(x, y, z), [-.16, -.05, -.24], [.92, .2, .24], .006);
save("jaw", (x, y, z) => lowerJaw(x, y, z), [-.16, -.1, -.22], [.92, .0, .22], .005);
save("skinHead", (x, y, z) => upperHead(x, y, z, .018, true), [-.2, -.05, -.26], [.94, .22, .26], .007);
save("skinJaw", (x, y, z) => lowerJaw(x, y, z, .016, true), [-.18, -.12, -.24], [.94, .0, .24], .007);

// ---------- Skin: torso, tail, legs ----------
save("skinTorso", (x, y, z) => {
  const az = Math.abs(z);
  let d = sminAll(.16,
    ell(x, y, z, .15, .2, 0, .95, .2, .36),
    ell(x, y, z, .82, .22, 0, .3, .15, .22),
    ell(x, y, az, .6, .18, .3, .14, .1, .1),
    ell(x, y, az, -.5, .2, .3, .17, .12, .12),
    ell(x, y, z, -.8, .2, 0, .2, .17, .2));
  return smax(d, -y, .05);
}, [-1.05, -.02, -.5], [1.15, .45, .5], .012);
for (let i = 0; i < NTAIL; i++) {
  const r0 = tailR(i), r1 = tailR(i + 1);
  save("skinTail" + i, (x, y, z) => {
    const u = clamp(-x / TAILSEG), r = lerp(r0, r1, u);
    // tall, narrow tail with a double crest of scutes on top
    const crest = Math.max(0, .03 * (1 - u * .3) * (1 - i / NTAIL));
    return ell(x, y, z, -TAILSEG / 2, 0, 0, TAILSEG / 2 + .04, r * 1.05 + crest, r * .78);
  }, [-TAILSEG - .07, -.25, -.2], [.07, .28, .2], .009);
}
save("skinUpperLeg", (x, y, z) => rcone(x, y, z, [0, 0, 0], [0, -.26, 0], .075, .055), [-.1, -.32, -.1], [.1, .1, .1], .006);
save("skinLowerLeg", (x, y, z) => rcone(x, y, z, [0, 0, 0], [0, -.2, 0], .055, .04), [-.07, -.25, -.07], [.07, .07, .07], .005);
function foot(x, y, z, n, k = 0) {
  let d = ell(x, y, z, .03, -.015, 0, .07 + k, .025 + k, .06 + k);
  for (let i = 0; i < n; i++) {
    const a = (i / (n - 1) - .5) * 1.5;
    d = smin(d, chain(x, y, z, [[.03, -.015, 0], [.03 + Math.cos(a) * .1, -.02, Math.sin(a) * .1], [.03 + Math.cos(a) * .16, -.022, Math.sin(a) * .16]], [.02 + k, .016 + k, .012 + k]), .02);
  }
  return d;
}
save("footFront", (x, y, z) => foot(x, y, z, 5, .004), [-.08, -.06, -.2], [.22, .03, .2], .004);
save("footRear", (x, y, z) => foot(x, y, z, 4, .006), [-.08, -.06, -.2], [.22, .03, .2], .004);

// ---------- Heart (anatomy) ----------
save("heart", (x, y, z) => {
  const az = Math.abs(z);
  return sminAll(.04,
    ell(x, y, az, 0, .03, .035, .055, .06, .05),
    rcone(x, y, z, [0, .02, 0], [.02, -.1, 0], .06, .012),
    rcone(x, y, z, [-.01, .06, 0], [-.04, .13, .0], .022, .018));
}, [-.1, -.13, -.11], [.1, .16, .11], .004);

// ---------- Zebra (skin) ----------
save("zebraBody", (x, y, z) => sminAll(.14,
  ell(x, y, z, 0, 1.05, 0, .7, .3, .24),
  ell(x, y, z, .45, 1.02, 0, .3, .3, .22),
  ell(x, y, z, -.5, 1.1, 0, .32, .3, .25),
  ell(x, y, z, .62, 1.18, 0, .18, .2, .16)), [-.95, .6, -.32], [.95, 1.45, .32], .012);
save("zebraNeck", (x, y, z) => smin(chain(x, y, z, [[0, 0, 0], [.2, .22, 0], [.36, .44, 0]], [.17, .12, .095]),
  chain(x, y, z, [[-.08, .14, 0], [.12, .36, 0], [.3, .55, 0]], [.035, .04, .03]), .05), [-.25, -.2, -.2], [.5, .66, .2], .009);
save("zebraHead", (x, y, z) => {
  const az = Math.abs(z);
  return sminAll(.05,
    chain(x, y, z, [[0, 0, 0], [.22, -.08, 0], [.42, -.17, 0]], [.1, .08, .065]),
    ell(x, y, z, .44, -.19, 0, .07, .06, .06),
    rcone(x, y, az, [-.03, .06, .05], [-.05, .2, .07], .03, .012));
}, [-.14, -.28, -.15], [.54, .24, .15], .006);
save("zebraLeg", (x, y, z) => sminAll(.04,
  rcone(x, y, z, [0, 0, 0], [0, -.5, 0], .09, .045),
  ell(x, y, z, 0, -.52, 0, .05, .05, .045),
  rcone(x, y, z, [0, -.52, 0], [.0, -.95, 0], .035, .03),
  ell(x, y, z, .01, -.98, 0, .045, .035, .045)), [-.12, -1.03, -.12], [.12, .12, .12], .008);

writeManifest({ HINGE, TAIL0, TAILSEG, NTAIL });
console.log(Object.keys(manifest).length, "meshes");
