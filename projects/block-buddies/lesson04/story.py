"""Lesson 4: Nice to meet you!   Everything that belongs to this episode only. Times in seconds."""
N, TITLE = 4, "Nice to meet you!"
DUR, FPS = 37.2, 24
LINES = [
 ("n1", "nour", 0.10, "Quick, Milo! / Your hand!", .95, "QUICK, MILO! / YOUR *HAND!*", .10),
 ("l1", "lila", 2.25, "Nice to meet you!", .88, "NICE TO|MEET YOU!", 0),
 ("m1", "milo", 3.95, "Nice to eat you?", .85, "NICE TO|*EAT* YOU?", 0),
 ("l2", "lila", 5.55, "What? / Eat me?", .85, "WHAT?! / *EAT* ME?!", .12),
 ("n2", "nour", 7.35, "No, Milo! / Meet! / Nice to meet you!", .88, "NO, MILO! / *MEET!* / *NICE TO*|*MEET YOU!*", .18),
 ("n3", "nour", 10.75, "Now, slowly. / Nice... / to meet... / you!", .84, "NOW, SLOWLY… / *NICE*… / *TO MEET*… / *YOU!*", .36),
 ("m2", "milo", 15.00, "Nice to meet you!", .82, "NICE TO|*MEET* YOU!", 0),
 ("n4", "nour", 16.60, "Yes! / Now you! / Shake her hand!", .90, "YES! / NOW *YOU!* / SHAKE HER *HAND!*", .16),
 ("l3", "lila", 22.75, "Nice to meet you, too!", .86, "NICE TO MEET|YOU, *TOO!*", 0),
 ("m3", "milo", 24.55, "Nice to meet you, Lila!", .86, "*NICE TO MEET*|*YOU,* LILA!", 0),
 ("l4", "lila", 29.05, "Milo? / My hand!", .88, "MILO? / MY *HAND!*", .20),
 ("l5", "lila", 31.45, "Cookie?", .85, "COOKIE?", 0),
 ("m4", "milo", 32.65, "Um.", .80, "UM…", 0),
 ("n5", "nour", 33.70, "What do you say? / Lesson five, tomorrow!", .90, "WHAT DO|*YOU SAY?* / ", .14),
]
def C(t, x, yaw, d0, d1, z, aim, lens, **kw): return t, dict(x=x, yaw=yaw, d0=d0, d1=d1, z=z, aim=aim, lens=lens, **kw)      # camera circles the point (x, 0, aim); d = distance at start and end
NX, MX, LX = -.72, .70, 2.05
HM, HL = dict(x=.85, y=.22, yaw=1.30), dict(x=1.87, y=-.24, yaw=-1.30)        # places for the handshake: right hand to right hand
CUTS = [
 C(0, 1.27, 0, 4.7, 4.3, 1.10, 1.10, 33, hand=1),                         # the hand is still waiting
 C(1.02, NX, -.34, 3.0, 2.6, 1.25, 1.16, 40),                             # your hand!
 C(2.10, LX, -.22, 3.3, 2.9, 1.18, 1.10, 40),                             # nice to meet you!
 C(3.80, MX, .18, 2.8, 2.4, 1.22, 1.18, 42),                              # nice to eat you?
 C(5.40, LX, .10, 3.2, 2.5, 1.12, 1.14, 40),                              # what?!
 C(7.20, NX, -.24, 3.1, 2.7, 1.26, 1.16, 40),                             # no, Milo!
 C(8.50, -.92, .20, 4.1, 3.8, 1.38, 1.34, 37),                            # the board
 C(10.02, MX, -.12, 2.9, 2.7, 1.22, 1.20, 41),                            # he thinks
 C(10.68, -.92, .20, 4.0, 3.8, 1.38, 1.34, 37),                           # slowly
 C(11.98, NX, .10, 2.4, 1.95, 1.12, 1.10, 50),                            # watch her mouth
 C(14.75, MX, .22, 3.1, 2.5, 1.12, 1.15, 40),                             # he can say it
 C(16.50, NX, -.40, 3.2, 2.7, 1.26, 1.16, 40),                            # now you!
 C(19.45, LX, -.05, 4.5, 4.0, 1.25, 1.20, 36),                            # her hand is for the viewer
 C(22.60, LX, .16, 2.9, 2.5, 1.08, 1.13, 41),                             # you, too!
 C(24.35, 1.36, 0, 4.5, 4.0, 1.12, 1.14, 34),                             # the handshake
 C(25.90, 1.36, -.06, 2.5, 2.2, .92, .76, 40),                            # the hands
 C(26.55, 0, .08, 2.6, 2.25, .85, .80, 44),                               # the petal
 C(27.85, .66, 0, 7.0, 6.6, .70, 1.05, 27),                               # still shaking
 C(28.90, 1.42, -.06, 4.0, 3.6, 1.16, 1.14, 35, hand=1),                   # my hand!
 C(30.68, MX, .16, 2.7, 2.3, 1.20, 1.16, 42),                             # oh
 C(31.30, LX, -.20, 3.1, 2.7, 1.16, 1.08, 39),                            # cookie?
 C(32.50, MX, .14, 2.7, 2.3, 1.22, 1.20, 43, hand=1),                     # um
 C(33.55, NX, -.30, 3.1, 2.8, 1.25, 1.17, 40),                            # what do you say?
 C(34.66, 1.27, 0, 5.6, 5.0, 1.10, 1.16, 33),                             # the cookie is waiting
]
WHIP = [2.10, 5.40, 14.75, 31.30]
PUNCH = [(.98, .05), (4.55, .06), (5.55, .08), (7.35, .06), (8.57, .07), (15.0, .05), (17.45, .06), (18.4, .05), (22.75, .05), (24.55, .05), (27.2, .10), (29.05, .05), (29.86, .07), (31.45, .05), (32.65, .05), (33.70, .05)]
MARKS = [(10.1, 10.66, (.50, .19)), (32.75, 33.5, (.50, .19))]
BOARD = [(0, ""), (8.50, "Nice to\nmeet you!"), (11.98, "")]
CLEAR = [(8.50, 11.98)]                       # no lesson label here: it covered the words on the board
TURN = (20.5, 22.55)
PETAL = 27.20
CARD = 34.70
SAY = "*NICE TO MEET YOU!*"
NEW = "NEW HERE? START WITH LESSON 1!"        # small sign during the first seconds
CTA = "NEW? WATCH *LESSON 1*|30 DAYS, *30 LESSONS*"
WAVES = []
HOLD = [(24.75, 25.90, .035, 13), (25.90, 27.85, .06, 15), (27.85, 28.90, .10, 19), (28.90, 30.68, .085, 19)]       # the hands hold each other: from, to, how high they shake, how fast
COOKIE = 31.30                                # from now on Lila has a cookie in her right hand
ACT = {
 "nour": [(0, "happy", dict(gx=.8)), (1.02, "grin", dict(gx=.6, brow=.03)), (2.1, "happy", dict(gx=.8)), (7.2, "laugh", {}), (7.95, "happy", dict(brow=.03)), (8.5, "grin", {}), (10.68, "happy", dict(brow=.03)), (14.75, "curious", dict(gx=.8)), (16.5, "laugh", {}), (17.3, "grin", dict(brow=.035)), (19.4, "happy", dict(gx=.8)),
          (26.6, "happy", dict(gx=.6)), (27.85, "laugh", {}), (28.6, "curious", dict(gx=.8)), (33.55, "smug", dict(gx=.6)), (33.7, "grin", dict(gx=.5, brow=.03))],
 "milo": [(0, "dread", dict(gx=.8, gz=-.5)), (3.8, "worried", dict(gx=.5)), (4.0, "grin", dict(gx=.6)), (5.1, "happy", dict(gx=.7)), (10.02, "curious", dict(gx=-.6, gz=.4)), (14.75, "focus", dict(gx=.2)), (15.0, "grin", dict(gx=.5)), (16.3, "awe", dict(gx=0)), (24.35, "grin", dict(gx=.6)), (25.9, "laugh", {}), (28.9, "laugh", {}), (30.0, "grin", dict(gx=.6)), (30.68, "awe", dict(gx=.7, gz=-.7)), (30.95, "shock", dict(gx=0)),
          (31.3, "happy", dict(gx=.8)), (32.5, "awe", dict(gx=.8, gz=-.4)), (32.65, "worried", dict(gx=.6, gz=-.3)), (33.3, "dread", dict(gx=0)), (34.66, "dread", dict(gx=.8, gz=-.4)), (35.9, "dread", dict(gx=0))],
 "lila": [(0, "happy", dict(gx=-.8)), (2.1, "grin", dict(gx=-.4)), (3.5, "happy", dict(gx=-.7)), (5.4, "shock", dict(gx=-.3)), (6.9, "dread", dict(gx=-.6)), (8.5, "happy", dict(gx=-.8)), (19.45, "grin", dict(brow=.03)), (20.3, "happy", dict(brow=.03)), (22.6, "grin", {}), (23.0, "laugh", {}), (23.5, "grin", {}), (24.35, "happy", dict(gx=-.6)), (25.9, "happy", dict(gx=-.6)), (27.85, "worried", dict(gx=-.6)), (28.9, "worried", dict(gx=-.6)), (29.8, "shock", dict(gx=-.6, gz=-.5)), (30.6, "worried", dict(gx=-.6)),
          (31.3, "grin", dict(gx=-.3)), (32.4, "happy", dict(gx=-.8)), (34.66, "happy", dict(gx=-.8)), (36.0, "curious", dict(gx=-.8, smile=.5))]}
# body: time, seconds to get there, what changes. Arms = (forward, outward, elbow forward, elbow inward); L is everybody's right arm; head = (down, tilt, turn)
REST = (.12, .14, .25, .1); UP = (.10, 2.45, 0, -.30); CHEER = (0, 2.5, 0, 0); OPEN = (.5, .9, .8, 0); CLASP = (1.1, -.05, 1.75, .35); POINT = (1.45, .10, .1, .1); LIPS = (1.05, -.05, 1.55, .45)
HEART = (.80, .05, .60, 1.90); THINK = (1.1, -.1, 1.9, .7); HIPS = (-.25, .75, .9, .9); SHAKE = (1.35, .05, .12, 0); GIVE = (1.15, .05, .30, 0)
AWAY = dict(x=LX, y=0, yaw=-.55, L=REST, R=REST, lean=0, head=(0, 0, 0))
BODY = {
 "nour": [(0, .1, dict(x=NX, yaw=.6, L=REST, R=REST)), (1.02, .1, dict(yaw=.05)), (1.06, .18, dict(L=SHAKE, lean=.08, head=(0, .10, 0))), (2.1, .1, dict(yaw=.6, L=CLASP, R=CLASP, lean=0, head=(0, 0, 0))), (7.2, .1, dict(yaw=-.05, L=OPEN, R=OPEN, head=(0, 0, .22))), (7.5, .16, dict(head=(0, 0, -.22))), (7.8, .16, dict(head=(0, 0, .18))), (8.1, .16, dict(head=(0, 0, 0))), (8.5, .1, dict(yaw=.10, L=REST, R=LIPS)), (8.98, .2, dict(R=OPEN, head=(-.03, .12, 0))),
          (10.68, .1, dict(yaw=.12, R=LIPS, head=(.02, .10, 0))), (11.98, .1, dict(R=REST, head=(0, 0, 0), lean=.05)), (13.95, .25, dict(head=(-.03, .10, 0))), (14.75, .1, dict(yaw=.6, L=CLASP, R=CLASP, lean=0, head=(0, 0, 0))), (16.5, .1, dict(yaw=-.2, L=CHEER, R=CHEER, head=(-.05, 0, 0))), (17.32, .18, dict(yaw=-.36, L=REST, R=POINT, lean=.10, head=(.02, .06, 0))), (18.35, .2, dict(R=REST, L=SHAKE, head=(-.02, -.08, 0))),
          (19.45, .1, dict(yaw=.7, L=CLASP, R=CLASP, head=(0, 0, 0), lean=0)), (27.85, .1, dict(yaw=.45, L=CHEER, R=CHEER, head=(-.05, 0, 0))), (28.9, .1, dict(L=REST, R=REST, head=(0, 0, 0))), (33.55, .1, dict(yaw=.10, R=HIPS, head=(0, .10, 0))), (33.7, .18, dict(L=(1.2, .6, .2, 0), lean=.08)), (34.66, .1, dict(yaw=.6, L=REST, R=REST, lean=0, head=(0, 0, 0)))],
 "milo": [(0, .1, dict(x=MX, yaw=.55, L=CLASP, R=CLASP, shiver=1, head=(.04, 0, 0))), (3.8, .1, dict(yaw=.30, shiver=0, L=REST, R=THINK, head=(0, .14, 0))), (4.0, .2, dict(R=OPEN, L=OPEN, lean=.06, head=(0, -.08, 0))), (5.4, .1, dict(yaw=.55, L=REST, R=REST, lean=0, head=(0, 0, 0))), (10.02, .1, dict(yaw=-.35, R=THINK, head=(-.05, .16, 0))), (14.75, .1, dict(yaw=.30, R=REST, head=(.03, 0, 0))), (15.0, .2, dict(R=OPEN, L=OPEN, lean=.06, head=(-.05, .10, 0))), (16.3, .1, dict(L=CLASP, R=CLASP, lean=0)),
          (24.35, .1, dict(HM, L=REST, R=REST, lean=.10, head=(0, 0, -.62))), (24.6, .22, dict(L=SHAKE)), (27.85, .1, dict(head=(-.06, 0, -.62))), (30.68, .1, dict(x=MX, y=0, yaw=.45, lean=0, L=GIVE, R=REST, head=(.20, .06, 0))), (30.95, .16, dict(L=OPEN, R=OPEN, lean=-.10, head=(-.05, 0, -.2))), (31.3, .1, dict(yaw=.6, L=REST, R=REST, lean=0, head=(0, 0, 0))), (32.5, .1, dict(yaw=.35, L=CLASP, R=CLASP, lean=.06, head=(.05, .06, .10))), (33.3, .2, dict(yaw=.10, shiver=1, lean=0, head=(.03, 0, 0))),
          (34.66, .1, dict(yaw=.55, shiver=0, head=(.10, 0, 0))), (35.85, .25, dict(yaw=.05, shiver=1, head=(.04, 0, 0)))],
 "lila": [(0, .1, dict(x=1.80, yaw=-1.10, L=SHAKE, lean=.12, head=(-.06, 0, .40))), (2.1, .1, dict(AWAY, L=SHAKE, lean=.06, head=(0, -.08, 0))), (3.8, .1, dict(lean=0)), (5.4, .1, dict(yaw=-.10, L=SHAKE, head=(0, 0, 0))), (5.5, .14, dict(L=CLASP, R=CLASP, lean=-.12, head=(-.05, 0, 0))), (6.85, .2, dict(shiver=.7, head=(.03, .08, -.25))), (7.2, .1, dict(AWAY, shiver=0)), (19.45, .1, dict(yaw=.02, L=REST, R=REST, head=(0, -.08, 0))), (19.6, .25, dict(L=(1.30, -.10, .10, .15), lean=.10)), (22.6, .1, dict(yaw=.10, L=HEART, lean=0, head=(-.04, .10, 0))),
          (24.35, .1, dict(HL, L=REST, R=REST, lean=.10, head=(0, 0, .62))), (24.55, .22, dict(L=SHAKE)), (28.9, .1, dict(lean=.04, head=(0, .08, .70))), (29.8, .15, dict(R=OPEN, head=(.10, 0, .70))), (30.68, .1, AWAY), (31.3, .1, dict(yaw=-.18)), (31.35, .22, dict(L=GIVE, lean=.05, head=(0, -.10, 0))), (32.5, .1, dict(lean=0)), (34.66, .1, dict(x=1.80, yaw=-1.00, L=GIVE, lean=.12, head=(-.06, 0, .30))), (36.1, .3, dict(head=(-.04, .16, .40)))]}
JUMPS = [("nour", 16.62, .34), ("lila", 5.5, .26), ("nour", 27.9, .4), ("milo", 30.95, .26)]
