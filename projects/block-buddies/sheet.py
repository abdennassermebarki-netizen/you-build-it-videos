"""3D expression sheet: sheet.py OUTDIR nour|milo   (one still per expression)"""
import sys; out, who = sys.argv[1:3]; sys.argv = ["film.py"]
import film as F, bpy
from mathutils import Vector
NAMES = ["happy", "laugh", "awe", "wink", "curious", "smug", "worried", "sad", "cry", "shock", "angry", "dread"]
F.sc.render.resolution_x = F.sc.render.resolution_y = 420; F.sc.render.resolution_percentage = 100
b, x = (F.nour, -.88) if who == "nour" else (F.milo, .85); o = F.milo if who == "nour" else F.nour
F.frame(.1); F.can.location = (9, -9, 0)
for m in o.root.children_recursive + F.potE.children_recursive: m.hide_render = True
for i, n in enumerate(NAMES):
    k = 1 if who == "nour" else -1; ud = {"laugh": -.10, "sad": .12, "cry": .10, "dread": .05, "angry": .08}.get(n, 0); tl = {"curious": .16, "wink": -.14, "smug": .08}.get(n, 0)
    arms = dict(awe=(1.1, -.05, 1.75, .35), shock=(.5, .9, .8, 0), laugh=(.1, 2.4, 0, 0), angry=(-.2, .5, 1.2, .7)).get(n, (.1, .15, .25, .1))
    b.pose(x, 0, 0, .22 * k, head=(ud, tl, 0), L=arms, R=arms, e=F.FC.expr(n), t=.35)
    c = F.cam; c.location = (x, -3.6, 1.28); c.rotation_euler = (Vector((x, 0, 1.24)) - c.location).to_track_quat("-Z", "Y").to_euler(); F.cd.lens = 58; F.cd.dof.focus_distance = 3.25; F.cd.dof.aperture_fstop = 2.4
    F.r.filepath = f"{out}/{who}_{i:02d}.png"; bpy.ops.render.render(write_still=True)
