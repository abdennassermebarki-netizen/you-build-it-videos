"""Lesson 3: What's your name?   Everything that belongs to this episode only. Times in seconds."""
N, TITLE = 3, "What's your name?"
DUR, FPS = 38.4, 24
LINES = [
 ("n1", "nour", .10, "Milo wants her name! / But how?", .95, "MILO WANTS|*HER NAME!* / BUT *HOW?*", .12),
 ("m1", "milo", 2.70, "Hello! / My name is Milo!", .88, "HELLO! / *MY NAME IS*|MILO!", .12),
 ("l1", "lila", 4.95, "Hello, Milo!", .90, "HELLO, MILO!", 0),
 ("m2", "milo", 6.25, "Your name is Nour?", .82, "YOUR NAME IS|NOUR?", 0),
 ("l2", "lila", 7.90, "No!", .85, "NO!", 0),
 ("n2", "nour", 8.90, "Listen! / What's your name?", .85, "LISTEN… / *WHAT'S*|*YOUR NAME?*", .30),
 ("n3", "nour", 11.40, "Now, slowly. / What's, / your, / name?", .74, "NOW, SLOWLY… / *WHAT'S*… / *YOUR*… / *NAME?*", .28),
 ("m3", "milo", 15.20, "What's my name?", .85, "WHAT'S *MY* NAME?", 0),
 ("l3", "lila", 16.70, "Milo!", .85, "MILO!", 0),
 ("n4", "nour", 17.70, "No, Milo! / Your name!", .90, "NO, MILO! / *YOUR* NAME!", .15),
 ("m4", "milo", 19.75, "Oh! / What's your name?", .85, "OH! / *WHAT'S*|*YOUR NAME?*", .20),
 ("n5", "nour", 21.80, "Now you! / Ask her name!", .88, "NOW *YOU!* / ASK HER *NAME!*", .20),
 ("l4", "lila", 26.20, "My name is Lila!", .85, "*MY NAME IS*|LILA!", 0),
 ("m5", "milo", 27.80, "Hello, Lila!", .88, "HELLO, LILA!", 0),
 ("l5", "lila", 31.20, "Nice to meet you!", .85, "NICE TO|MEET YOU!", 0),
 ("m6", "milo", 33.00, "Um.", .8, "UM…", 0),
 ("n6", "nour", 34.30, "Your hand, Milo! / Lesson four, tomorrow!", .90, "YOUR *HAND,* MILO! / ", .12),
]
def C(t, x, yaw, d0, d1, z, aim, lens, **kw): return t, dict(x=x, yaw=yaw, d0=d0, d1=d1, z=z, aim=aim, lens=lens, **kw)      # camera circles the point (x, 0, aim); d = distance at start and end
NX, MX, LX = -.72, .70, 2.05
CUTS = [
 C(0, MX, .22, 2.7, 2.25, 1.24, 1.20, 44, hand=1),                        # he stares at her
 C(1.36, NX, -.38, 3.1, 2.7, 1.25, 1.17, 40),                             # but how?
 C(2.55, 1.38, 0, 5.9, 5.6, 1.05, 1.14, 33),                              # the two of them
 C(3.42, MX, .24, 3.0, 2.6, 1.20, 1.15, 41),                              # my name is Milo!
 C(4.85, LX, -.24, 3.2, 2.8, 1.20, 1.16, 40),                             # hello, Milo!
 C(6.12, MX, .20, 2.8, 2.4, 1.24, 1.19, 42),                              # a wild guess
 C(7.68, LX, -.14, 3.0, 2.6, 1.10, 1.15, 40),                             # no!
 C(8.70, -.92, .20, 4.1, 3.8, 1.38, 1.34, 37),                            # teacher and board
 C(9.84, NX, -.22, 3.0, 2.6, 1.20, 1.12, 40),                             # the question
 C(11.30, -.92, .20, 4.0, 3.8, 1.38, 1.34, 37),                           # slowly, with the board
 C(12.35, NX, .10, 2.4, 1.95, 1.12, 1.10, 50),                            # watch her mouth
 C(14.85, MX, .16, 3.0, 2.5, 1.10, 1.14, 40),                             # so close, so wrong
 C(16.40, LX, -.20, 2.9, 2.6, 1.22, 1.17, 41),                            # Milo!
 C(17.60, NX, -.34, 3.1, 2.7, 1.26, 1.16, 40),                            # your name!
 C(19.55, MX, -.10, 3.2, 3.0, 1.22, 1.20, 40),                            # oh!
 C(20.33, MX, .26, 2.6, 2.2, 1.14, 1.15, 42),                             # he asks
 C(21.65, NX, -.40, 3.2, 2.7, 1.26, 1.16, 40),                            # straight to the viewer
 C(23.45, 1.38, 0, 5.9, 5.4, 1.25, 1.16, 33),                             # both listen to you
 C(24.85, LX, -.06, 3.2, 2.9, 1.25, 1.22, 40),                            # she heard you
 C(26.05, LX, .14, 2.9, 2.4, 1.08, 1.13, 41),                             # the answer
 C(27.60, MX, .20, 3.0, 2.7, 1.20, 1.15, 40),                             # hello, Lila!
 C(28.75, 0, .08, 2.6, 2.25, .85, .80, 44),                               # the petal
 C(30.10, .66, 0, 7.3, 7.0, .70, 1.05, 27),                              # three friends
 C(31.05, LX, -.22, 3.3, 2.9, 1.14, 1.08, 38),                            # her hand
 C(32.75, MX, .14, 2.8, 2.2, 1.24, 1.20, 43, hand=1),                     # um
 C(34.12, NX, -.30, 3.1, 2.8, 1.25, 1.17, 40),                            # your hand, Milo!
 C(35.48, 1.27, 0, 5.8, 5.2, 1.10, 1.16, 33),                             # the hand is still waiting
]
WHIP = [4.85, 14.85, 21.65, 31.05]
PUNCH = [(1.42, .05), (4.95, .05), (7.90, .07), (9.88, .05), (16.70, .06), (17.75, .06), (19.75, .07), (21.80, .05), (26.20, .05), (29.50, .10), (33.0, .06), (34.30, .05)]
MARKS = [(1.75, 2.5, (.42, .20)), (33.15, 34.1, (.50, .19))]
BOARD = [(0, ""), (8.65, "What's\nyour name?"), (12.35, "")]
TURN = (23.55, 26.0)
PETAL = 29.50
CARD = 35.52
SAY = "*WHAT'S YOUR NAME?*"
NEW = "NEW HERE? START WITH LESSON 1!"        # small sign during the first seconds
CTA = "NEW? WATCH *LESSON 1*|30 DAYS, *30 LESSONS*"
WAVES = []
ACT = {
 "nour": [(0, "happy", dict(gx=.8)), (1.36, "curious", dict(gx=0, brow=.03, smile=.6)), (2.5, "happy", dict(gx=.8)), (8.7, "happy", dict(brow=.03)), (9.84, "grin", {}), (11.3, "happy", dict(brow=.03)), (14.8, "curious", dict(gx=.8)), (17.6, "laugh", {}), (18.75, "grin", dict(gx=.5)), (21.65, "grin", dict(brow=.035)), (23.4, "happy", dict(gx=.8)),
          (28.7, "happy", dict(gx=.6)), (29.45, "awe", dict(gx=.4)), (30.2, "laugh", {}), (34.1, "grin", dict(gx=.6)), (35.0, "smug", dict(gx=.6))],
 "milo": [(0, "awe", dict(gx=.85)), (.75, "worried", dict(gx=.2)), (2.5, "happy", dict(gx=.8)), (3.42, "grin", dict(gx=.5)), (4.7, "happy", dict(gx=.8)), (6.1, "curious", dict(gx=.6)), (7.25, "grin", dict(gx=.7)), (8.6, "curious", dict(gx=-.6)), (14.8, "smug", dict(gx=.4)), (15.15, "grin", dict(gx=.5)), (16.3, "happy", dict(gx=.7)), (19.5, "focus", dict(gx=-.5, gz=.3)), (19.72, "awe", dict(gx=0)),
          (20.33, "grin", dict(gx=.6, brow=.03)), (23.4, "curious", dict(gx=0, brow=.03, smile=.8)), (26.0, "awe", dict(gx=.8)), (27.6, "laugh", dict()), (28.1, "grin", dict(gx=.6)), (28.7, "happy", dict(gx=-.6, gz=-.5)), (29.45, "shock", dict(gx=-.6, gz=-.2)), (30.1, "laugh", {}), (31.0, "happy", dict(gx=.8)), (32.75, "curious", dict(gx=.8, gz=-.8)), (33.0, "worried", dict(gx=.7, gz=-.8)), (33.7, "dread", dict(gx=0)), (35.4, "dread", dict(gx=.8, gz=-.6)), (36.6, "dread", dict(gx=0))],
 "lila": [(0, "happy", dict(gx=-.8)), (4.85, "grin", dict(gx=-.4)), (6.0, "curious", dict(gx=-.7)), (7.68, "laugh", {}), (8.45, "grin", dict(gx=-.4)), (8.7, "happy", dict(gx=-.8)), (16.4, "curious", dict(gx=-.5)), (16.66, "laugh", {}), (17.3, "grin", dict(gx=-.4)), (19.5, "happy", dict(gx=-.8)), (23.4, "curious", dict(gx=0, brow=.03, smile=.8)), (24.85, "happy", dict(brow=.04)), (25.6, "awe", {}), (26.1, "grin", {}), (27.5, "happy", dict(gx=-.8)),
          (30.1, "laugh", {}), (31.05, "grin", dict(gx=-.4)), (32.6, "happy", dict(gx=-.8)), (35.4, "happy", dict(gx=-.8)), (36.6, "curious", dict(gx=-.8, smile=.5))]}
# body: time, seconds to get there, what changes. Arms = (forward, outward, elbow forward, elbow inward); wL/wR = waving; head = (down, tilt, turn)
REST = (.12, .14, .25, .1); UP = (.10, 2.45, 0, -.30); CHEER = (0, 2.5, 0, 0); OPEN = (.5, .9, .8, 0); CLASP = (1.1, -.05, 1.75, .35); POINT = (1.45, .10, .1, .1); EAR = (1.25, .75, 2.1, .35); LIPS = (1.05, -.05, 1.55, .45); FIST = (.5, .25, 1.7, .1)
HEART = (.80, .05, .60, 1.90); THINK = (1.1, -.1, 1.9, .7); HIPS = (-.25, .75, .9, .9); SHAKE = (1.35, .05, .12, 0)
BODY = {
 "nour": [(0, .1, dict(x=NX, yaw=.5, L=REST, R=REST)), (1.36, .1, dict(yaw=-.30, head=(0, .12, 0))), (1.42, .2, dict(L=OPEN, R=OPEN, head=(-.04, .16, 0))), (2.55, .1, dict(yaw=.6, L=REST, R=REST, head=(0, 0, 0))), (8.7, .1, dict(yaw=.12)), (8.85, .22, dict(R=LIPS, lean=.05, head=(.02, .08, 0))), (9.84, .1, dict(yaw=-.14, R=REST)), (9.9, .2, dict(R=OPEN, head=(-.03, .14, 0))),
          (11.3, .1, dict(yaw=.12, R=LIPS, head=(.02, .10, 0))), (12.35, .1, dict(R=REST, head=(0, 0, 0), lean=.05)), (13.7, .25, dict(head=(-.03, .10, 0))), (14.85, .1, dict(yaw=.6, L=CLASP, R=CLASP, lean=0, head=(0, 0, 0))), (17.6, .1, dict(yaw=-.05, L=OPEN, R=OPEN, head=(0, 0, .2))), (17.85, .16, dict(head=(0, 0, -.2))), (18.15, .16, dict(head=(0, 0, .15))), (18.75, .18, dict(L=REST, R=(1.2, .6, .2, 0), lean=.08, yaw=.10, head=(0, .10, 0))),
          (21.65, .1, dict(yaw=-.36, L=REST, R=REST, lean=0, head=(0, 0, 0))), (21.75, .18, dict(R=POINT, lean=.10, head=(.02, .06, 0))), (22.75, .25, dict(R=OPEN, L=OPEN, lean=.05, head=(-.04, -.06, 0))), (23.45, .1, dict(yaw=.7, L=CLASP, R=CLASP, head=(0, 0, 0), lean=0)), (30.1, .12, dict(yaw=.25, L=CHEER, R=CHEER, head=(-.05, 0, 0))), (34.12, .1, dict(yaw=.10, L=REST, R=REST, head=(0, .08, 0))), (34.25, .18, dict(R=SHAKE, lean=.08)), (34.8, .25, dict(head=(0, .18, 0)))],
 "milo": [(0, .1, dict(x=MX, yaw=.45, L=CLASP, R=CLASP, head=(0, .06, 0))), (.75, .2, dict(yaw=.10, shiver=.6)), (2.55, .1, dict(yaw=.55, L=REST, R=REST, shiver=0)), (2.65, .18, dict(L=UP, wL=1, head=(-.03, 0, 0))), (3.42, .1, dict(yaw=.30, L=REST, wL=0, R=HEART, head=(-.06, 0, 0))), (4.85, .1, dict(yaw=.6, R=REST, head=(0, 0, 0))), (6.12, .1, dict(yaw=.32, R=THINK, head=(0, .14, 0))), (6.85, .18, dict(R=POINT, head=(0, .05, 0))), (7.68, .1, dict(R=REST, yaw=.6)),
          (8.7, .1, dict(yaw=-.5, head=(0, 0, 0))), (14.85, .1, dict(yaw=.26, L=HIPS, R=HIPS, lean=-.05, head=(-.06, 0, 0))), (15.55, .2, dict(R=HEART, head=(-.08, -.08, 0))), (16.4, .1, dict(yaw=.55, L=REST, R=REST, lean=0, head=(0, 0, 0))), (19.55, .1, dict(yaw=-.14, R=THINK, head=(-.06, .14, .1))), (19.72, .1, dict(R=UP, head=(-.04, 0, 0))), (20.33, .1, dict(yaw=.36, R=OPEN, lean=.08, head=(0, .10, 0))), (21.65, .1, dict(yaw=.5, R=REST, lean=0, head=(0, 0, 0))),
          (23.45, .1, dict(yaw=.05, L=EAR, lean=.14, head=(.03, .20, -.12))), (26.05, .1, dict(yaw=.5, L=CLASP, R=CLASP, lean=0, head=(0, 0, 0))), (27.6, .1, dict(yaw=.30, L=REST, R=UP, wR=1, head=(-.04, 0, 0))), (28.75, .1, dict(yaw=-.45, R=REST, wR=0, head=(.06, 0, 0))), (29.45, .12, dict(lean=-.12, L=OPEN, R=OPEN, head=(0, 0, 0))), (30.1, .1, dict(yaw=.05, L=CHEER, R=CHEER, lean=0)), (31.05, .1, dict(yaw=.6, L=REST, R=REST)),
          (32.75, .1, dict(yaw=.35, head=(.18, .06, .12))), (33.65, .2, dict(yaw=.12, L=CLASP, R=CLASP, shiver=1, head=(.03, 0, 0))), (35.48, .1, dict(yaw=.55, shiver=0, head=(.16, 0, 0))), (36.55, .25, dict(yaw=.05, shiver=1, head=(.04, 0, 0)))],
 "lila": [(0, .1, dict(x=LX, yaw=-.55, L=REST, R=REST)), (4.85, .1, dict(yaw=-.34)), (4.9, .2, dict(R=UP, wR=1, head=(-.03, -.10, 0))), (6.12, .1, dict(R=REST, wR=0, yaw=-.55, head=(0, 0, 0))), (7.68, .1, dict(yaw=-.2, L=OPEN, R=OPEN, head=(0, 0, .22))), (7.95, .15, dict(head=(0, 0, -.22))), (8.2, .15, dict(head=(0, 0, .2))), (8.7, .1, dict(yaw=-.55, L=REST, R=REST, head=(0, 0, 0))), (16.4, .1, dict(yaw=-.30, head=(0, .12, 0))), (16.7, .16, dict(R=POINT, head=(-.03, 0, 0))),
          (17.6, .1, dict(R=REST, yaw=-.55, head=(0, 0, 0))), (23.45, .1, dict(yaw=-.05, R=EAR, lean=.14, head=(.03, -.20, .12))), (25.55, .2, dict(R=REST, lean=0, head=(-.03, 0, 0))), (26.05, .1, dict(yaw=.06)), (26.15, .2, dict(R=HEART, head=(-.04, -.08, 0))), (27.6, .1, dict(yaw=-.55, R=REST, head=(0, 0, 0))), (30.1, .1, dict(yaw=-.15, L=CHEER, R=CHEER)), (31.05, .1, dict(yaw=-.55, L=REST, R=REST)), (31.2, .22, dict(R=SHAKE, lean=.06, head=(0, -.08, 0))),
          (35.48, .1, dict(x=1.80, yaw=-1.40, lean=.14, head=(-.08, 0, .55))), (36.9, .3, dict(head=(-.04, .16, .65)))]}
JUMPS = [("milo", 19.76, .32), ("nour", 30.15, .4), ("milo", 30.25, .42), ("lila", 30.2, .4)]
