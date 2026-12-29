"""Guess the word! number 1. A picture-puzzle game between the lessons. Times in seconds. The graphics are in game.py."""
N, TITLE = 3, "Guess the word!"
DUR, FPS = 34.0, 24
# as in a lesson; the caption starts with x (wrong), v (right) or - (just talk)
LINES = [
 ("n1", "nour", .10, "Guess the word!", .95, "", 0),
 ("m1", "milo", 1.95, "Hot flower?", .85, "x HOT FLOWER", 0),
 ("l1", "lila", 3.65, "Sunflower!", .88, "v SUNFLOWER", 0),
 ("m2", "milo", 6.35, "Dirty butter?", .85, "x DIRTY BUTTER", 0),
 ("l2", "lila", 8.15, "Butterfly!", .88, "v BUTTERFLY", 0),
 ("m3", "milo", 9.35, "What?", .85, "- WHAT?!", 0),
 ("m4", "milo", 11.75, "Million?", .85, "x MILLION", 0),
 ("n2", "nour", 13.00, "Look again!", .90, "- LOOK AGAIN!", 0),
 ("l3", "lila", 14.90, "One in a million!", .85, "v ONE IN A MILLION", 0),
 ("l4", "lila", 18.85, "Head and heels?", .85, "x HEAD AND HEELS", 0),
 ("n3", "nour", 20.45, "So close!", .90, "- SO CLOSE!", 0),
 ("m5", "milo", 22.05, "Head over heels!", .85, "v HEAD OVER HEELS", 0),
 ("l5", "lila", 23.70, "Wow, Milo!", .90, "- WOW, MILO!", 0),
 ("m6", "milo", 26.90, "I can read?", .85, "x I CAN READ", 0),
 ("l6", "lila", 28.45, "Um.", .80, "- UM…", 0),
 ("n4", "nour", 29.75, "Do you know? / Tell us in the comments!", .92, "- DO *YOU* KNOW? / ", .12),
]
# puzzles: from, to, moment of the right answer (None = left for the viewer), drawing
GAME = [(0, 5.25, 3.65, "sun + cherry-blossom"), (5.25, 10.5, 8.15, "butter + fly"), (10.5, 17.2, 14.90, "=MILL1ON"), (17.2, 25.6, 22.05, "=HEAD/HEELS"), (25.6, 99, None, "=_/READ/_")]
END = 30.45
def C(t, x, yaw, d0, d1, z, aim, lens, **kw): return t, dict(x=x, yaw=yaw, d0=d0, d1=d1, z=z, aim=aim, lens=lens, **kw)
NX, MX, LX = -.40, .72, 1.84
WIDE = (.72, 0, 7.0, 6.8, 1.15, .72, 27)
CUTS = [
 C(0, *WIDE), C(3.55, LX, -.10, 4.0, 3.6, 1.30, 1.22, 34), C(5.25, *WIDE),
 C(9.25, MX, .08, 3.0, 2.6, 1.22, .98, 36, hand=1), C(10.5, *WIDE), C(16.15, MX, .06, 3.3, 2.7, 1.22, .98, 36),
 C(17.2, *WIDE), C(21.95, MX, -.06, 4.0, 3.6, 1.30, 1.24, 34), C(23.6, *WIDE), C(28.3, 1.28, 0, 4.9, 4.5, 1.25, 1.05, 31), C(29.65, *WIDE),
]
WHIP = []; PUNCH = [(1.95, .03), (3.65, .06), (8.15, .06), (9.35, .06), (14.9, .06), (22.05, .07), (26.9, .03)]
BOARD = [(0, "")]; TURN = (99, 99); PETAL = CARD = 99; SAY = CTA = ""
ACT = {
 "nour": [(0, "grin", dict(gx=0)), (1.3, "happy", dict(gx=.8)), (1.95, "smug", dict(gx=.7)), (3.65, "awe", dict(gx=.8)), (4.4, "happy", dict(gx=.8)), (5.5, "happy", dict(gx=0)), (6.4, "laugh", {}), (7.4, "happy", dict(gx=.8)), (8.2, "grin", dict(gx=.8)), (10.5, "happy", dict(gx=0)), (11.8, "smug", dict(gx=.7)), (13.0, "grin", dict(gx=.6)), (14.95, "laugh", {}), (17.2, "happy", dict(gx=.3)), (18.9, "curious", dict(gx=.8)), (20.4, "grin", dict(gx=.7)), (22.1, "awe", dict(gx=.8)), (23.7, "laugh", {}), (25.6, "smug", dict(gx=.4)), (27.0, "laugh", {}), (28.2, "happy", dict(gx=.8)), (29.65, "grin", dict(gx=0, brow=.03))],
 "milo": [(0, "curious", dict(gx=0, gz=-.7)), (1.0, "focus", dict(gx=0, gz=-.7)), (1.9, "grin", dict(gx=0)), (2.95, "happy", dict(gx=-.6)), (3.3, "worried", dict(gx=.3)), (3.7, "awe", dict(gx=.8)), (5.25, "focus", dict(gx=0, gz=-.7)), (6.3, "grin", dict(gx=0)), (7.3, "worried", dict(gx=-.5)), (8.2, "shock", dict(gx=.8)), (9.25, "shock", dict(gx=0)), (10.5, "focus", dict(gx=0, gz=-.7)), (11.7, "smug", dict(gx=0)), (12.6, "worried", dict(gx=-.6)), (13.8, "focus", dict(gx=0, gz=-.7)), (14.95, "awe", dict(gx=.8)), (16.15, "dread", dict(gx=0)),
          (17.2, "focus", dict(gx=0, gz=-.7)), (18.9, "curious", dict(gx=.8)), (21.3, "awe", dict(gx=0)), (21.95, "grin", dict(brow=.03)), (23.2, "shock", dict(gx=0)), (23.75, "laugh", {}), (25.6, "smug", dict(gx=0, gz=-.4)), (26.8, "grin", dict(gx=0)), (27.9, "worried", dict(gx=-.5)), (28.3, "curious", dict(gx=0, gz=-.7)), (29.65, "curious", dict(gx=-.6)), (31.0, "happy", dict(gx=0, gz=-.6))],
 "lila": [(0, "curious", dict(gx=-.2, gz=-.7)), (2.0, "smug", dict(gx=-.8)), (2.9, "laugh", {}), (3.55, "grin", dict(gx=-.1)), (5.25, "curious", dict(gx=-.2, gz=-.7)), (6.4, "laugh", {}), (7.5, "smug", dict(gx=0)), (8.1, "grin", dict(gx=0)), (9.3, "happy", dict(gx=-.8)), (10.5, "curious", dict(gx=-.2, gz=-.7)), (12.6, "focus", dict(gx=-.2, gz=-.7)), (14.6, "awe", dict(gx=0)), (15.0, "grin", {}), (17.2, "focus", dict(gx=-.2, gz=-.7)), (18.8, "curious", dict(gx=0)), (20.2, "worried", dict(gx=-.6)), (22.1, "shock", dict(gx=-.8)), (23.6, "laugh", {}), (25.6, "curious", dict(gx=-.2, gz=-.7)), (27.0, "laugh", {}), (28.2, "worried", dict(gx=-.1, gz=-.7)), (29.65, "curious", dict(gx=-.8)), (31.0, "happy", dict(gx=0))]}
REST = (.12, .14, .25, .1); UP = (.10, 2.45, 0, -.30); CHEER = (0, 2.5, 0, 0); OPEN = (.5, .9, .8, 0); CLASP = (1.1, -.05, 1.75, .35); POINT = (1.45, .10, .1, .1); DOWN = (.85, .05, .15, .1); FACE = (1.25, .30, 2.2, .55)
THINK = (1.1, -.1, 1.9, .7); HIPS = (-.25, .75, .9, .9); Z = (0, 0, 0)
BODY = {
 "nour": [(0, .1, dict(x=NX, yaw=.18, L=REST, R=DOWN, lean=.05)), (1.5, .25, dict(yaw=.45, L=HIPS, R=HIPS, lean=0)), (4.0, .2, dict(L=CLASP, R=CLASP)), (5.25, .1, dict(yaw=.2, L=REST, R=DOWN)), (6.4, .2, dict(yaw=.4, R=FACE, head=(.05, .1, 0))), (8.1, .2, dict(yaw=.5, R=OPEN, L=OPEN, head=Z)), (10.5, .1, dict(yaw=.2, L=REST, R=DOWN)), (12.0, .2, dict(yaw=.4, L=HIPS, R=HIPS)), (13.0, .18, dict(R=DOWN, lean=.10, head=(.03, .12, 0))), (14.9, .2, dict(L=CHEER, R=CHEER, lean=0, head=Z)), (16.15, .1, dict(L=REST, R=REST)), (17.2, .1, dict(yaw=.2, R=DOWN)), (18.9, .2, dict(yaw=.5, L=HIPS, R=HIPS)), (20.4, .2, dict(L=OPEN, R=OPEN, head=(0, .14, 0))), (23.6, .1, dict(L=CHEER, R=CHEER, head=Z)), (25.6, .2, dict(yaw=.25, L=HIPS, R=HIPS)), (27.0, .2, dict(R=FACE, head=(.06, .1, 0))), (29.65, .1, dict(yaw=0, L=REST, R=POINT, lean=.08, head=(0, .10, 0))), (30.5, .25, dict(R=DOWN))],
 "milo": [(0, .1, dict(x=MX, yaw=0, R=THINK, head=(.10, .10, 0))), (1.9, .18, dict(R=UP, head=(-.04, 0, 0))), (3.1, .25, dict(R=REST, head=(.02, -.08, 0))), (3.55, .1, dict(yaw=.35)), (5.25, .1, dict(yaw=0, L=THINK, head=(.10, -.10, 0))), (6.25, .18, dict(L=UP, head=(-.04, 0, 0))), (7.4, .25, dict(L=REST, yaw=-.2)), (8.2, .15, dict(yaw=.4, lean=-.06)), (9.25, .1, dict(yaw=0, lean=0, L=FACE, R=FACE, head=(-.04, 0, 0))), (10.5, .1, dict(L=REST, R=THINK, head=(.10, .10, 0))), (11.7, .18, dict(L=HIPS, R=HIPS, lean=-.05, head=(-.06, 0, 0))), (13.0, .2, dict(yaw=-.35, L=REST, R=REST, lean=0, head=Z)), (13.8, .25, dict(yaw=0, lean=.10, head=(.16, 0, 0))), (14.95, .2, dict(yaw=.35, lean=0, head=Z)), (16.15, .1, dict(yaw=0, L=FACE, R=FACE, shiver=1)),
          (17.2, .1, dict(L=REST, R=THINK, shiver=0, head=(.10, .10, 0))), (18.9, .2, dict(yaw=.35, head=Z)), (21.3, .15, dict(yaw=0, R=UP)), (21.95, .1, dict(L=OPEN, R=OPEN, head=(-.05, 0, 0))), (23.2, .15, dict(L=FACE, R=FACE)), (23.6, .1, dict(L=CHEER, R=CHEER)), (25.6, .2, dict(L=HIPS, R=HIPS)), (26.8, .18, dict(L=REST, R=UP)), (27.9, .2, dict(R=REST, yaw=-.2)), (28.3, .1, dict(yaw=0, R=THINK, head=(.10, .12, 0))), (29.65, .1, dict(yaw=-.4, R=REST, head=Z)), (30.9, .25, dict(yaw=0, R=DOWN, L=REST))],
 "lila": [(0, .1, dict(x=LX, yaw=-.18, L=THINK, R=REST, head=(.08, -.10, 0))), (2.0, .2, dict(yaw=-.45, head=Z)), (3.4, .2, dict(yaw=-.05, L=UP)), (4.5, .25, dict(L=CLASP, R=CLASP)), (5.25, .1, dict(yaw=-.18, L=THINK, R=REST, head=(.08, -.10, 0))), (6.4, .2, dict(yaw=-.4, L=FACE, head=(.05, 0, 0))), (7.9, .18, dict(yaw=-.05, L=UP, head=Z)), (9.25, .1, dict(L=REST, yaw=-.4)), (10.5, .1, dict(yaw=-.18, L=THINK, head=(.08, -.10, 0))), (14.6, .18, dict(yaw=-.05, L=UP, head=(-.04, 0, 0))), (15.5, .2, dict(L=CHEER, R=CHEER)), (17.2, .1, dict(yaw=-.18, L=THINK, R=REST, head=(.08, -.10, 0))), (18.7, .18, dict(yaw=-.05, L=UP, head=Z)), (20.3, .25, dict(L=REST, yaw=-.3)), (22.0, .2, dict(yaw=-.5)), (23.6, .1, dict(L=CLASP, R=CLASP)), (25.6, .2, dict(yaw=-.18, L=THINK, R=REST, head=(.08, -.10, 0))), (27.0, .2, dict(L=FACE, yaw=-.35)), (28.3, .1, dict(yaw=-.10, L=THINK, head=(.10, -.12, 0))), (29.65, .1, dict(yaw=-.4, L=REST, head=Z)), (30.9, .25, dict(yaw=0, L=DOWN))]}
JUMPS = [("lila", 3.72, .32), ("lila", 8.2, .32), ("lila", 15.5, .36), ("milo", 23.65, .42), ("nour", 23.7, .36)]
