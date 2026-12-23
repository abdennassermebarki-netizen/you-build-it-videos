// Camel meshes built from signed distance fields with surface nets.
// Camel frame in metres: x forward, y up, z to its left, ground at y = 0.
// Neck meshes use the neck frame (pivot at the base of the neck), head meshes the
// head frame (pivot at the poll), leg meshes a joint at the origin with the limb along -y.
import fs from "node:fs";
import { setOut, writeManifest, save, manifest, ell, rcone, smin, smax, sminAll, chain } from "./sdf-lib.mjs";

const OUT = new URL("./models/", import.meta.url).pathname;
setOut(OUT);
const OLD = new URL("../elephant-anatomy/models/", import.meta.url).pathname;
const old = JSON.parse(fs.readFileSync(OLD + "models.json", "utf8"));
for (const name of ["longBone", "vertebra"]) { fs.copyFileSync(OLD + name + ".bin", OUT + name + ".bin"); manifest[name] = old.meshes[name]; }

export const NECK_BASE = [1.0, 1.55, 0];
export const NECK_PTS = [[-.1, .05], [.3, -.02], [.56, .2], [.7, .55], [.74, .9]];
export const POLL = [.76, .96];             // head pivot in the neck frame
export const SHOULDER = { FL: [.72, 1.38, .26], FR: [.72, 1.38, -.26], RL: [-.82, 1.38, .25], RR: [-.82, 1.38, -.25] };
export const UPPER = .7, LOWER = .6;        // segment lengths; the foot frame sits at the end of the lower leg

// ---------- Bones ----------
save("camelSkull", (x, y, z) => {
  const az = Math.abs(z);
  let d = sminAll(.05,
    ell(x, y, z, .02, -.01, 0, .13, .11, .1),                 // braincase
    rcone(x, y, z, [.08, -.03, 0], [.44, -.12, 0], .085, .045), // face and snout
    ell(x, y, az, .14, -.06, .085, .1, .035, .03),             // cheek arch
    rcone(x, y, z, [.0, -.12, 0], [.42, -.19, 0], .035, .028)); // lower jaw
  d = smax(d, -ell(x, y, az, .15, -.0, .1, .045, .04, .05), .02);   // eye sockets
  d = smax(d, -ell(x, y, az, .44, -.1, .03, .05, .025, .03), .015);  // nasal openings
  return d;
}, [-.14, -.25, -.16], [.52, .13, .16], .005);

// ---------- Skin (shown at the end) ----------
save("skinTorso", (x, y, z) => {
  const az = Math.abs(z);
  return sminAll(.22,
    ell(x, y, z, 0, 1.5, 0, 1.0, .36, .36),
    ell(x, y, z, .66, 1.44, 0, .42, .4, .34),
    ell(x, y, z, -.74, 1.55, 0, .38, .32, .33),
    smax(ell(x, y, z, -.02, 1.86, 0, .5, .44, .3), -(y - 1.7), .1),  // hump
    rcone(x, y, az, [.72, 1.4, .25], [.72, 1.04, .23], .17, .1),
    rcone(x, y, az, [-.82, 1.42, .24], [-.78, .98, .21], .2, .12));
}, [-1.3, .8, -.55], [1.25, 2.4, .55], .014);
save("skinNeck", (x, y, z) => chain(x, y, z, NECK_PTS.map(p => [p[0], p[1], 0]), [.24, .16, .13, .115, .11]),
  [-.4, -.3, -.3], [1.15, 1.05, .3], .012);
save("skinHead", (x, y, z) => {
  const az = Math.abs(z);
  let d = sminAll(.07,
    ell(x, y, z, .04, .0, 0, .15, .12, .12),
    rcone(x, y, z, [.1, -.02, 0], [.42, -.1, 0], .1, .07),
    ell(x, y, z, .45, -.15, 0, .07, .05, .06),               // lower lip
    ell(x, y, az, .47, -.08, .03, .055, .05, .045),           // split upper lip
    ell(x, y, az, -.02, .1, .075, .03, .06, .02));            // ears
  d = smax(d, -ell(x, y, az, .5, -.055, .035, .022, .01, .012), .01);  // nostril slits
  return d;
}, [-.18, -.24, -.2], [.58, .2, .2], .006);
save("skinUpperF", (x, y, z) => sminAll(.08, rcone(x, y, z, [0, 0, 0], [0, -UPPER, 0], .14, .075), ell(x, y, z, -.02, -.2, 0, .13, .24, .12)), [-.22, -.82, -.2], [.2, .2, .2], .01);
save("skinUpperR", (x, y, z) => sminAll(.1, rcone(x, y, z, [0, 0, 0], [0, -UPPER, 0], .17, .075), ell(x, y, z, -.04, -.18, 0, .17, .26, .14)), [-.26, -.82, -.22], [.22, .22, .22], .01);
save("skinLower", (x, y, z) => sminAll(.04, rcone(x, y, z, [0, 0, 0], [0, -LOWER, 0], .065, .045), ell(x, y, z, 0, 0, 0, .075, .07, .07), ell(x, y, z, 0, -LOWER + .02, 0, .06, .05, .055)), [-.1, -.7, -.1], [.1, .1, .1], .007);

// ---------- Feet, hump fat ----------
// foot frame: origin at the fetlock, sole at y = -.08. Two toes on one wide leathery pad.
save("footPad", (x, y, z) => {
  const az = Math.abs(z);
  return sminAll(.04,
    ell(x, y, az, .08, -.05, .055, .13, .035, .075),
    ell(x, y, z, -.03, -.045, 0, .12, .04, .11),
    rcone(x, y, z, [0, 0, 0], [.02, -.04, 0], .05, .07));
}, [-.18, -.1, -.16], [.24, .06, .16], .006);
save("toeNail", (x, y, z) => smax(ell(x, y, z, 0, 0, 0, .04, .025, .025), -(x + .005), .01), [-.02, -.03, -.03], [.045, .03, .03], .003);
save("humpFat", (x, y, z) => smax(ell(x, y, z, 0, 0, 0, .48, .42, .29), -y, .06), [-.5, -.02, -.31], [.5, .44, .31], .012);

writeManifest({ NECK_BASE, NECK_PTS, POLL, SHOULDER, UPPER, LOWER });
console.log(Object.keys(manifest).length, "meshes");
