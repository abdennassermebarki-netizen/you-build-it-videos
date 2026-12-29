"""Lesson 2: My name is…   Everything that belongs to this episode only. Times in seconds."""
N, TITLE = 2, "My name is…"
DUR, FPS = 40.0, 24
LINES = [
 ("n1", "nour", 0.10, "And you are?", .82, "AND YOU ARE…?", 0),
 ("m1", "milo", 1.55, "Hello?", .75, "*HELLO?*", 0),
 ("n2", "nour", 2.65, "No, no, no! / Your name!", .90, "NO, NO, NO! / YOUR *NAME!*", .15),
 ("m2", "milo", 5.05, "Um.", .8, "UM…", 0),
 ("n3", "nour", 6.10, "Listen! / My name is Nour.", .85, "LISTEN… / *MY NAME IS*|NOUR", .30),
 ("n4", "nour", 8.85, "Now, slowly. / My name, / is, / Nour.", .72, "NOW, SLOWLY… / *MY NAME*… / *IS*… / NOUR", .28),
 ("m3", "milo", 12.95, "My name is, Nour!", .85, "*MY NAME IS*|NOUR!", 0),
 ("n5", "nour", 14.95, "No! / I am Nour!", .90, "NO! / *I* AM NOUR!", .15),
 ("m4", "milo", 17.10, "Oh! / My name is Milo!", .85, "OH! / *MY NAME IS*|MILO!", .20),
 ("n6", "nour", 19.55, "Perfect!", .90, "PERFECT!", 0),
 ("n7", "nour", 20.95, "Now you! / Say your name!", .88, "NOW *YOU!* / SAY *YOUR NAME!*", .20),
 ("n8", "nour", 25.90, "Wonderful!", .90, "WONDERFUL!", 0),
 ("m5", "milo", 27.50, "Hello, flower! / My name is Milo!", .88, "HELLO, FLOWER! / *MY NAME IS*|MILO!", .15),
 ("l1", "lila", 32.10, "Hello!", .85, "*HELLO!*", 0),
 ("m6", "milo", 34.00, "Um. / Nour?", .85, "UM… / NOUR…?", .15),
 ("n9", "nour", 35.90, "Ask her! / Ask her name! / Lesson three, tomorrow!", .88, "ASK *HER!* / ASK HER *NAME!* / ", .10),
]
def C(t, x, yaw, d0, d1, z, aim, lens, **kw): return t, dict(x=x, yaw=yaw, d0=d0, d1=d1, z=z, aim=aim, lens=lens, **kw)      # camera circles the point (x, 0, aim); d = distance at start and end
NX, MX, LX = -.72, .70, 2.05
CUTS = [
 C(0, NX + .06, -.38, 3.3, 2.8, 1.24, 1.16, 40, hand=1),                        # yesterday's question
 C(1.35, MX, -.14, 2.9, 2.5, 1.24, 1.18, 42),                             # the only word he knows
 C(2.50, NX, -.34, 3.3, 2.8, 1.25, 1.17, 40),                             # no, no!
 C(4.70, MX, -.10, 2.6, 2.05, 1.24, 1.22, 44, hand=1),                    # um
 C(5.90, -.92, .20, 4.1, 3.8, 1.38, 1.34, 37),                              # teacher and board
 C(7.00, NX, -.24, 3.0, 2.6, 1.20, 1.10, 40),                             # hand on her heart
 C(8.25, MX, -.30, 3.1, 2.9, 1.24, 1.20, 40),                             # he listens
 C(8.80, -.92, .20, 4.0, 3.75, 1.38, 1.34, 37),                             # slowly, with the board
 C(10.30, NX, .10, 2.4, 1.95, 1.12, 1.10, 50),                            # watch her mouth
 C(12.65, MX, -.20, 3.0, 2.5, 1.10, 1.14, 40),                            # so proud, so wrong
 C(14.15, 0, 0, 6.0, 5.8, .95, 1.14, 33),                                 # silence
 C(14.85, NX, -.36, 3.0, 2.5, 1.26, 1.16, 40),                            # I am Nour!
 C(16.40, MX, -.14, 3.1, 2.8, 1.25, 1.20, 40),                            # he thinks
 C(17.75, MX, .14, 2.6, 2.2, 1.12, 1.14, 42),                             # his own name
 C(19.35, 0, .10, 5.9, 5.5, .60, 1.16, 32, roll=-.03),                    # perfect!
 C(20.75, NX, -.40, 3.2, 2.7, 1.26, 1.16, 40),                            # straight to the viewer
 C(22.80, 0, 0, 6.3, 5.7, 1.25, 1.16, 33),                                # both listen
 C(24.40, NX, -.06, 3.3, 3.0, 1.25, 1.24, 40),                            # what is your name?
 C(25.80, 0, -.10, 5.9, 5.5, .60, 1.16, 32, roll=.03),                    # wonderful!
 C(26.95, .34, -.30, 2.5, 2.3, .52, 1.02, 27, roll=-.05),                 # the flower's point of view
 C(28.45, .30, .32, 3.7, 3.4, .95, .98, 34),                              # he tells it his name
 C(29.75, 0, .08, 2.6, 2.25, .85, .80, 44),                               # the petal
 C(31.00, 0, -.06, 5.9, 5.5, .60, 1.12, 31, roll=.03),                    # wow
 C(31.95, LX, -.16, 3.4, 2.9, 1.20, 1.14, 40),                            # who is that?
 C(33.15, MX, .16, 3.0, 2.4, 1.24, 1.20, 42, hand=1),                     # um
 C(35.75, NX, -.30, 3.0, 2.7, 1.25, 1.17, 40),                            # ask her!
 C(37.35, 1.38, 0, 6.1, 5.6, 1.10, 1.16, 33),                             # she is waiting
]
WHIP = [2.50, 12.65, 20.75, 31.95]
PUNCH = [(2.65, .06), (4.70, .06), (14.95, .06), (17.10, .07), (19.55, .06), (20.95, .05), (25.90, .06), (30.20, .10), (32.10, .05), (35.90, .05)]
MARKS = [(5.20, 5.88, (.66, .20)), (14.25, 14.85, (.30, .24))]
BOARD = [(0, ""), (5.85, "My name is…"), (10.30, "")]
TURN = (22.95, 25.75)
PETAL = 30.20
CARD = 37.42
SAY = "*MY NAME IS*…"
NEW = "NEW HERE? START WITH LESSON 1!"        # small sign during the first seconds
CTA = "NEW? WATCH *LESSON 1*|30 DAYS, *30 LESSONS*"
WAVES = []
ACT = {
 "nour": [(0, "curious", dict(gx=.15)), (1.1, "happy", dict(gx=.5)), (2.55, "laugh", {}), (3.7, "grin", dict(gx=.4)), (4.65, "curious", dict(gx=.7)), (5.9, "happy", dict(brow=.03)), (7.0, "grin", {}), (8.1, "happy", dict(brow=.03)), (12.6, "awe", dict(gx=.7)), (14.0, "shock", dict(gx=.7)), (14.85, "grin", dict(brow=.03)), (16.2, "curious", dict(gx=.7)), (19.35, "laugh", {}), (20.7, "grin", dict(brow=.035)),
          (22.7, "curious", dict(gx=0, brow=.03, smile=.8)), (24.4, "happy", dict(brow=.04)), (25.8, "laugh", {}), (26.9, "happy", dict(gx=.6)), (30.1, "awe", dict(gx=.4)), (31.0, "laugh", {}), (31.6, "curious", dict(gx=.9)), (35.7, "smug", dict(gx=.6)), (36.1, "grin", dict(gx=.5))],
 "milo": [(0, "worried", dict(gx=-.6)), (1.35, "worried", dict(gx=-.4)), (2.2, "grin", dict(gx=-.4)), (2.9, "curious", dict(gx=-.6)), (4.65, "shock", dict(gx=0)), (5.0, "dread", dict(gx=0)), (5.5, "dread", dict(gx=-.8)), (5.9, "curious", dict(gx=-.6)), (8.2, "awe", dict(gx=-.5, mo=.03)), (8.8, "curious", dict(gx=-.6)), (12.6, "smug", dict(gx=0)), (13.0, "grin", {}), (14.6, "curious", dict(gx=-.7)),
          (16.4, "focus", dict(gx=.3, gz=.5)), (17.02, "awe", dict(gx=0)), (17.75, "grin", dict(brow=.03)), (19.35, "laugh", {}), (20.6, "happy", {}), (22.7, "happy", dict(brow=.03)), (24.4, "curious", dict(brow=.03, smile=.8)), (25.8, "laugh", {}), (26.9, "grin", dict(gx=-.6, gz=-.7)), (28.4, "happy", dict(gx=-.6, gz=-.7)), (30.05, "shock", dict(gx=-.6, gz=-.2)), (31.0, "laugh", {}), (31.7, "curious", dict(gx=.9)),
          (33.1, "awe", dict(gx=.9)), (33.7, "worried", dict(gx=.7)), (34.65, "dread", dict(gx=-.9)), (35.7, "worried", dict(gx=.8)), (38.2, "dread", dict(gx=0))],
 "lila": [(0, "happy", {}), (31.95, "happy", dict(gx=-.2)), (32.9, "grin", dict(gx=-.3)), (37.25, "happy", dict(gx=-.8)), (38.15, "curious", dict(gx=-.8, smile=.8))]}
# body: time, seconds to get there, what changes. Arms = (forward, outward, elbow forward, elbow inward); wL/wR = waving; head = (down, tilt, turn)
REST = (.12, .14, .25, .1); UP = (.10, 2.45, 0, -.30); CHEER = (0, 2.5, 0, 0); OPEN = (.5, .9, .8, 0); CLASP = (1.1, -.05, 1.75, .35); POINT = (1.45, .10, .1, .1); EAR = (1.25, .75, 2.1, .35); LIPS = (1.05, -.05, 1.55, .45); FIST = (.5, .25, 1.7, .1)
HEART = (.80, .05, .60, 1.90); THINK = (1.1, -.1, 1.9, .7); HIPS = (-.25, .75, .9, .9)
BODY = {
 "nour": [(0, .1, dict(x=NX, yaw=-.30, L=REST, R=POINT, lean=.12, head=(0, .10, 0))), (.6, .3, dict(head=(0, .20, 0), lean=.18)), (1.35, .1, dict(yaw=.5, R=REST, lean=0, head=(0, 0, 0))), (2.5, .1, dict(yaw=-.18, L=OPEN, R=OPEN, head=(0, 0, .22))), (2.85, .16, dict(head=(0, 0, -.22))), (3.1, .16, dict(head=(0, 0, .22))), (3.4, .16, dict(head=(0, 0, -.15))), (3.75, .18, dict(L=REST, R=POINT, lean=.12, head=(0, .10, 0))),
          (5.9, .1, dict(yaw=.12, R=REST, lean=0, head=(0, 0, 0))), (6.05, .22, dict(R=LIPS, lean=.05, head=(.02, .08, 0))), (7.0, .1, dict(yaw=-.16, R=REST)), (7.05, .2, dict(R=HEART, head=(-.03, -.08, 0))), (8.8, .1, dict(yaw=.12, R=LIPS, head=(.02, .10, 0))), (10.3, .1, dict(R=REST, head=(0, 0, 0), lean=.05)), (11.8, .2, dict(R=HEART, head=(-.03, -.06, 0))),
          (12.6, .1, dict(yaw=.6, L=CLASP, R=CLASP, lean=0, head=(0, 0, 0))), (14.15, .12, dict(L=OPEN, R=OPEN, lean=-.10)), (14.85, .1, dict(yaw=-.10, L=OPEN, R=OPEN, lean=.04, head=(0, 0, .15))), (15.45, .16, dict(R=HEART, L=HIPS, head=(-.05, -.06, 0))), (16.4, .1, dict(yaw=.55, L=CLASP, R=CLASP, head=(0, 0, 0), lean=0)), (19.35, .15, dict(yaw=.3, L=CHEER, R=CHEER, head=(-.05, 0, 0))),
          (20.75, .1, dict(yaw=-.36, L=REST, R=REST, head=(0, 0, 0))), (20.9, .18, dict(R=POINT, lean=.10, head=(.02, .06, 0))), (21.8, .25, dict(R=OPEN, L=OPEN, lean=.05, head=(-.04, -.06, 0))), (22.8, .12, dict(yaw=.06, R=REST, L=EAR, lean=.14, head=(.03, .20, -.12))), (24.6, .3, dict(head=(0, .10, 0), lean=.18)), (25.85, .18, dict(L=CHEER, R=CHEER, lean=0, head=(-.06, 0, 0))),
          (26.95, .1, dict(yaw=.6, L=CLASP, R=CLASP, head=(0, 0, 0))), (31.0, .15, dict(L=CHEER, R=CHEER)), (31.65, .2, dict(L=REST, R=REST, yaw=.9)), (35.75, .1, dict(yaw=.12, L=REST, R=(1.1, .55, .2, 0), lean=.08, head=(0, .08, 0)))],
 "milo": [(0, .1, dict(x=MX, yaw=-.35, L=CLASP, R=CLASP, head=(.03, .06, 0), shiver=.6)), (1.45, .2, dict(yaw=-.18, L=REST, R=UP, wR=.6, shiver=0)), (2.5, .1, dict(yaw=-.45, R=REST, wR=0, head=(0, .12, 0))), (4.70, .1, dict(yaw=-.10, lean=-.08, L=OPEN, R=OPEN, head=(-.03, 0, 0))), (5.0, .2, dict(L=CLASP, R=CLASP, lean=0, head=(.06, 0, 0), shiver=1)), (5.9, .1, dict(yaw=-.6, L=REST, R=REST, shiver=0, head=(0, 0, 0))),
          (12.65, .1, dict(yaw=-.10, L=HIPS, R=HIPS, lean=-.05, head=(-.06, 0, 0))), (13.45, .2, dict(R=HEART, head=(-.08, -.08, 0))), (14.55, .2, dict(yaw=-.45, head=(0, .16, 0), lean=0)), (16.4, .1, dict(yaw=-.12, L=REST, R=THINK, head=(-.08, .14, .15))), (17.0, .12, dict(R=UP, head=(-.04, 0, 0), wR=0)), (17.75, .1, dict(yaw=.05, R=HEART, L=REST)), (18.6, .15, dict(L=CHEER, head=(-.06, -.06, 0))),
          (19.4, .15, dict(L=CHEER, R=CHEER, yaw=-.3)), (20.7, .2, dict(yaw=-.08, L=REST, R=REST, head=(0, 0, 0))), (22.8, .15, dict(R=EAR, lean=.16, head=(.03, -.20, .12))), (25.85, .18, dict(L=CHEER, R=CHEER, lean=0, head=(-.06, 0, 0))), (26.95, .1, dict(x=.62, yaw=-.55, L=REST, R=UP, wR=1, lean=.22, head=(.22, 0, 0))), (28.4, .1, dict(R=HEART, wR=0, lean=.15, head=(.14, 0, 0))),
          (30.15, .12, dict(lean=-.12, L=OPEN, R=OPEN, head=(0, 0, 0))), (31.0, .1, dict(x=MX, yaw=-.4, L=CHEER, R=CHEER, lean=0)), (31.6, .2, dict(L=REST, R=REST, yaw=.8)), (33.15, .1, dict(yaw=.55, L=REST, R=REST, head=(0, 0, .1))), (33.6, .25, dict(L=CLASP, R=CLASP, shiver=.7, head=(.04, 0, 0))), (34.65, .2, dict(yaw=-.25, head=(.02, 0, -.25))), (37.35, .1, dict(yaw=.55, head=(0, 0, 0))), (38.2, .25, dict(yaw=.05, shiver=1, head=(.05, 0, 0)))],
 "lila": [(0, .1, dict(x=60., yaw=-.2)), (31.0, .1, dict(x=LX)), (31.95, .1, dict(yaw=-.10)), (32.0, .2, dict(R=UP, wR=1, head=(-.03, -.10, 0))), (33.15, .1, dict(R=REST, wR=0)), (37.35, .1, dict(yaw=-.5, L=REST, R=(.15, 2.2, 0, -.2), wR=1, head=(0, 0, 0))), (38.45, .3, dict(R=REST, wR=0, head=(0, .14, 0)))]}
JUMPS = [("milo", 17.12, .32), ("nour", 19.5, .4), ("milo", 19.6, .42), ("nour", 25.9, .4), ("milo", 25.95, .42), ("milo", 31.05, .4), ("nour", 31.1, .4)]
