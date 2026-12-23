// Anatomical elephant meshes (bones + muscles), built from SDFs with surface nets.
// Elephant coordinates in metres: x forward, y up, z to its left, ground at y = 0.
// Leg meshes use a local frame with the joint at the origin and the limb along -y.
import fs from "node:fs";
import { setOut, writeManifest, save, manifest, ell, rcone, cyl, smin, smax, sminAll, chain, worley } from "./sdf-lib.mjs";

const OUT = new URL("./models/", import.meta.url).pathname;
setOut(OUT);

// Reuse the skinned elephant, mouse, whale and bone meshes made for the 3D test.
const OLD = new URL("../elephant-weight-3d/models/", import.meta.url).pathname;
const old = JSON.parse(fs.readFileSync(OLD + "models.json", "utf8"));
for (const name of ["eleBody","legUpperF","legUpperR","legLowerF","legLowerR","nail","ear","tusk","tail","longBone","vertebra","skull","spongyDisk","mouseBody","mouseLeg","mouseTail","whale"]) {
  fs.copyFileSync(OLD + name + ".bin", OUT + name + ".bin");
  manifest[name] = old.meshes[name];
}

// ---------- Bones ----------
save("skullFull", (x, y, z) => {
  const az = Math.abs(z);
  let d = sminAll(.18,
    ell(x, y, z, 0, .25, 0, .55, .62, .5),
    ell(x, y, z, .25, -.1, 0, .42, .55, .42),
    ell(x, y, az, .32, -.45, .22, .16, .32, .14),
    ell(x, y, z, -.05, -.55, 0, .32, .25, .3));
  d = smax(d, -ell(x, y, az, .38, .05, .44, .14, .12, .2), .05);   // eye orbits
  d = smax(d, -ell(x, y, z, .62, -.05, 0, .12, .2, .12), .04);    // nasal opening
  return d;
}, [-.65, -.9, -.62], [.82, .95, .62], .012);
save("scapula", (x, y, z) => smin(ell(x, y, z, 0, 0, 0, .3, .5, .045), rcone(x, y, z, [.02, .38, .03], [0, -.42, .03], .03, .02) , .03), [-.36, -.56, -.1], [.36, .56, .12], .01);
save("pelvis", (x, y, z) => {
  const az = Math.abs(z);
  return sminAll(.1,
    ell(x, y, az, 0, .1, .55, .22, .42, .12),
    ell(x, y, z, -.1, .25, 0, .45, .12, .28),
    rcone(x, y, az, [0, -.2, .48], [-.28, -.48, .3], .09, .06));
}, [-.5, -.7, -.8], [.35, .6, .8], .014);
save("sternum", (x, y, z) => rcone(x, y, z, [0, 0, 0], [-.85, -.12, 0], .09, .06), [-1, -.25, -.12], [.12, .12, .12], .012);
// foot bones in the lower-leg frame (knee at origin, sole at y = -1): carpals and
// five digits sloping down to the toenails, so the heel stands raised on the pad
save("footBones", (x, y, z) => {
  let d = sminAll(.03, ell(x, y, z, .0, -.76, 0, .14, .06, .17), ell(x, y, z, .04, -.83, 0, .14, .05, .2));
  for (let i = 0; i < 5; i++) {
    const zz = (i - 2)*.085, xs = .09 + .02*(2 - Math.abs(i - 2));
    d = Math.min(d, chain(x, y, z, [[.04, -.84, zz*.8], [.15, -.9, zz], [xs + .14, -.95, zz*1.05], [xs + .22, -.97, zz*1.08]], [.035, .03, .026, .022]));
  }
  return d;
}, [-.2, -1.02, -.3], [.42, -.68, .3], .007);
save("fatPad", (x, y, z) => smin(ell(x, y, z, -.04, -.92, 0, .27, .085, .28), ell(x, y, z, .12, -.95, 0, .2, .05, .25), .05), [-.35, -1.02, -.33], [.36, -.8, .33], .01);

// ---------- Muscles ----------
save("mFrontUpper", (x, y, z) => sminAll(.08,
  ell(x, y, z, -.1, -.45, 0, .29, .46, .27), ell(x, y, z, .12, -.3, 0, .19, .34, .22),
  rcone(x, y, z, [-.05, -.05, 0], [-.05, -.86, 0], .21, .11)), [-.5, -1.0, -.36], [.4, .25, .36], .014);
save("mFrontLower", (x, y, z) => sminAll(.06,
  ell(x, y, z, -.08, -.27, 0, .19, .31, .19), ell(x, y, z, .08, -.22, 0, .13, .25, .15),
  rcone(x, y, z, [0, -.1, 0], [0, -.64, 0], .13, .06)), [-.32, -.72, -.26], [.28, .12, .26], .012);
save("mRearUpper", (x, y, z) => sminAll(.1,
  ell(x, y, z, -.14, -.38, 0, .4, .56, .33), ell(x, y, z, .14, -.46, 0, .25, .42, .27),
  rcone(x, y, z, [-.1, .05, 0], [-.05, -.9, 0], .29, .13)), [-.6, -1.05, -.42], [.46, .35, .42], .015);
save("mRearLower", (x, y, z) => sminAll(.06,
  ell(x, y, z, -.1, -.3, 0, .21, .35, .21), rcone(x, y, z, [-.05, -.1, 0], [0, -.66, 0], .14, .06)), [-.36, -.74, -.27], [.25, .12, .27], .012);
save("mShoulder", (x, y, z) => sminAll(.1, ell(x, y, z, 1.1, 2.35, .84, .44, .6, .15), ell(x, y, z, 1.25, 2.0, .8, .3, .34, .19)), [.55, 1.55, .55], [1.65, 3.0, 1.05], .016);
save("mHip", (x, y, z) => sminAll(.12, ell(x, y, z, -1.35, 2.45, .68, .58, .55, .21), ell(x, y, z, -1.55, 2.1, .62, .4, .44, .24)), [-2.05, 1.55, .3], [-.7, 3.05, .95], .016);
save("mBack", (x, y, z) => {
  const az = Math.abs(z);
  return chain(x, y, az, [[1.25, 2.78, .2], [.5, 2.83, .22], [-.4, 2.78, .22], [-1.3, 2.76, .22], [-1.75, 2.62, .18]], [.15, .18, .17, .17, .12]);
}, [-2.0, 2.45, -.45], [1.45, 3.05, .45], .016);
save("mNeck", (x, y, z) => {
  const az = Math.abs(z);
  return sminAll(.12,
    rcone(x, y, az, [1.88, 2.95, .2], [1.15, 2.8, .3], .22, .3),
    rcone(x, y, az, [1.9, 2.45, .2], [1.2, 2.3, .32], .2, .27));
}, [.85, 1.95, -.7], [2.15, 3.25, .7], .016);
save("mBelly", (x, y, z) => {
  const az = Math.abs(z);
  return chain(x, y, az, [[1.0, 1.52, .42], [.0, 1.36, .58], [-1.0, 1.62, .5]], [.14, .19, .15]);
}, [-1.25, 1.1, -.85], [1.2, 1.85, .85], .016);
save("mTemple", (x, y, z) => ell(x, y, z, 0, 0, 0, .3, .27, .1), [-.33, -.3, -.13], [.33, .3, .13], .012);

writeManifest({ hips: { FL: [1.05, 1.95, .5], FR: [1.05, 1.95, -.5], RL: [-1.3, 2.0, .5], RR: [-1.3, 2.0, -.5] } });
console.log(Object.keys(manifest).length, "meshes");
