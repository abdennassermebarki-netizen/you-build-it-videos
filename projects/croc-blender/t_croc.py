import sys, time; from lib import *; import lib
reset(); lib.G["FRONT"] = 1.0
for k, l in dict(HOLE=(0,0,-99), HEADCUT=(99,0,0), SWEEP=(-99,0,0), WFLOW=(0,0,0)).items(): G[k] = empty(k, None, l)
import croc; t = time.time(); R = croc.build(); print("build", time.time() - t)
mode = sys.argv[1]
if mode == "skin": G["SWEEP"].location.x = 99
sc = bpy.context.scene; sc.render.engine = "CYCLES"; sc.cycles.samples = 16; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.render.resolution_x, sc.render.resolution_y = 1100, 520
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.45, .6, .8, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .8
s = bpy.data.lights.new("s", "SUN"); s.energy = 4; s.angle = .05; so = link(bpy.data.objects.new("s", s)); so.rotation_euler = (.75, .35, 0)
for o in R["sec"]: o.hide_render = True
for g, sd in R["eyes"]: g.location = (.20, -.10 * sd, .165); g.rotation_euler = (-.35 * sd, 0, 0)
for g, sd in R["nost"]: g.location = (.985, -.026 * sd, .082)
R["newtooth"].hide_render = True; R["jaw"].rotation_euler.y = .1
R["root"].location.z = 2
for k, (h, kn, f, sd, fr) in R["legs"].items(): h.rotation_euler = (-.5 * sd, .3 if fr else .5, 0); kn.rotation_euler = (.3 * sd, -.5, 0)
c = bpy.data.cameras.new("c"); co = link(bpy.data.objects.new("c", c)); sc.camera = co
def look(e, t, l): co.location = e; co.rotation_euler = (Vector(t) - Vector(e)).to_track_quat("-Z", "Y").to_euler(); c.lens = l
for nm, e, tg, l in (("full", (1.2, -7, 3.2), (-.55, 0, 2.25), 55), ("head", (2.3, -2.6, 2.9), (1.4, 0, 2.27), 65)):
    look(e, tg, l); sc.render.filepath = f"/tmp/claude-0/s/991423776420/scratchpad/cs/bl_{mode}_{nm}.jpg"; sc.render.image_settings.file_format = "JPEG"; t = time.time(); bpy.ops.render.render(write_still=True); print(nm, time.time() - t)
