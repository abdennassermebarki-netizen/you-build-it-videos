"""Lesson 5: Please. Thank you.   Everything that belongs to this episode only. Times in seconds."""
N, TITLE = 5, "Please. Thank you."
DUR, FPS = 37.4, 24
LINES = [
 ("m1", "milo", 0.10, "Cookie!", .85, "*COOKIE!*", 0),
 ("l1", "lila", 1.10, "No! / My cookie!", .90, "NO! / *MY* COOKIE!", .08),
 ("n1", "nour", 2.76, "Milo! / What do you say?", .92, "MILO! / WHAT DO|*YOU SAY?*", .10),
 ("m2", "milo", 4.50, "Nice to meet you?", .84, "NICE TO|*MEET* YOU?", 0),
 ("n2", "nour", 6.60, "No, Milo! / Please! / Cookie, please!", .88, "NO, MILO! / *PLEASE!* / COOKIE,|*PLEASE!*", .18),
 ("n3", "nour", 10.05, "Now, slowly. / Cookie... / please.", .84, "NOW, SLOWLY… / COOKIE… / *PLEASE.*", .36),
 ("m3", "milo", 13.40, "Cookie, please!", .84, "COOKIE,|*PLEASE!*", 0),
 ("l2", "lila", 14.80, "Yes! / Here!", .88, "YES! / HERE!", .15),
 ("n4", "nour", 16.90, "And now? / Thank you!", .88, "AND NOW? / *THANK YOU!*", .20),
 ("m4", "milo", 18.95, "Thank you!", .84, "*THANK YOU!*", 0),
 ("n5", "nour", 20.10, "Yes! Now you!", .90, "YES! NOW *YOU!*", 0),
 ("l3", "lila", 24.25, "Here!", .86, "HERE!", 0),
 ("m5", "milo", 28.76, "Cookie! / Cookie! / Cookie!", .92, "COOKIE! / COOKIE! / COOKIE!", .06),
 ("n6", "nour", 32.85, "Oh, Milo! / My water!", .88, "OH, MILO! / MY *WATER!*", .15),
 ("n7", "nour", 34.75, "Lesson six, tomorrow!", .90, "", 0),
]
def C(t, x, yaw, d0, d1, z, aim, lens, **kw): return t, dict(x=x, yaw=yaw, d0=d0, d1=d1, z=z, aim=aim, lens=lens, **kw)      # camera circles the point (x, 0, aim); d = distance at start and end
NX, MX, LX = -.72, .70, 2.05
HM, HL = dict(x=.85, y=.22, yaw=1.30), dict(x=1.87, y=-.24, yaw=-1.30)        # places for the cookie: right hand to right hand
CUTS = [
 C(0, 1.32, 0, 4.4, 4.0, 1.10, 1.10, 34),                                 # he wants the cookie
 C(1.02, 1.86, -.10, 4.2, 3.8, 1.25, 1.24, 40),                             # my cookie!
 C(2.66, NX, -.24, 3.1, 2.7, 1.26, 1.16, 40),                             # what do you say?
 C(4.36, MX, .18, 2.8, 2.4, 1.22, 1.18, 42),                              # nice to meet you?
 C(5.80, LX, -.20, 2.9, 2.6, 1.16, 1.13, 41),                             # what?
 C(6.52, NX, -.24, 3.1, 2.8, 1.26, 1.16, 40),                             # no, Milo!
 C(7.52, -.92, .20, 4.1, 3.8, 1.38, 1.34, 37),                            # the board
 C(9.32, MX, -.12, 2.9, 2.7, 1.22, 1.20, 41),                             # he thinks
 C(9.98, -.92, .20, 4.0, 3.8, 1.38, 1.34, 37),                            # slowly
 C(11.32, NX, .10, 2.4, 2.0, 1.12, 1.10, 50),                             # watch her mouth
 C(13.25, MX, .22, 3.1, 2.5, 1.12, 1.15, 40),                             # he can say it
 C(14.66, LX, -.16, 3.1, 2.8, 1.16, 1.10, 40),                            # yes!
 C(15.36, 1.36, 0, 4.4, 4.0, 1.12, 1.12, 34),                             # she gives it
 C(16.10, 1.36, -.06, 2.6, 2.3, .95, .80, 42),                            # the hands
 C(16.80, NX, -.30, 3.1, 2.8, 1.25, 1.17, 40),                            # and now?
 C(17.64, -.92, .20, 4.1, 3.8, 1.38, 1.34, 37),                           # the board
 C(18.80, MX, .16, 3.1, 2.5, 1.12, 1.12, 40),                             # thank you!
 C(20.02, NX, -.40, 3.2, 2.7, 1.26, 1.16, 40),                            # now you!
 C(21.40, LX, -.05, 4.5, 4.1, 1.25, 1.20, 36),                            # the viewer asks
 C(24.16, LX, -.05, 4.3, 3.9, 1.25, 1.20, 36),                            # here!
 C(27.35, .20, .08, 3.5, 3.05, .95, .68, 41),                             # the petal, and the watering can
 C(28.70, .78, 0, 5.3, 4.9, 1.15, 1.30, 32),                               # cookie dance
 C(30.98, .40, .10, 3.5, 3.1, 1.00, .34, 38, hand=1),                      # the can falls
 C(31.90, MX, .10, 2.8, 2.3, 1.22, 1.20, 43, hand=1),                     # oh no
 C(32.75, NX, -.24, 3.1, 2.7, 1.25, 1.16, 40),                            # my water!
 C(34.66, .64, 0, 6.9, 6.5, 1.70, .74, 29),                              # what does he say now?
]
WHIP = [1.02, 5.80, 13.25, 31.90]
PUNCH = [(.12, .05), (1.15, .06), (2.78, .05), (4.55, .05), (6.65, .06), (7.62, .07), (13.4, .05), (14.85, .06), (17.75, .07), (18.95, .05), (20.15, .06), (24.3, .05), (28.0, .10), (31.2, .08), (32.0, .07), (32.9, .06)]
MARKS = [(5.86, 6.5, (.50, .19)), (9.38, 9.96, (.50, .19))]
BOARD = [(0, ""), (7.52, "Please"), (11.32, ""), (17.64, "Thank you"), (18.80, "")]
CLEAR = [(7.52, 11.32), (17.64, 18.80)]      # no lesson label over the board
QUIET = [(30.98, 31.9)]                       # no caption over the falling can
TURNS = [(22.45, 24.05, "COOKIE, *PLEASE!*"), (26.0, 27.3, "*THANK YOU!*")]
TURN = TURNS[0][:2]
PETAL = 28.00
CARD = 34.72
NEW = "NEW HERE? START WITH LESSON 1!"        # small sign during the first seconds
CTA = "NEW? WATCH *LESSON 1*|30 DAYS, *30 LESSONS*"
WAVES = []
HOLD = [(15.36, 16.10, 0, 1), (16.10, 16.80, .012, 9)]                        # the hands meet
COOKIES = [("lila", 0, 16.80, 0), ("milo", 16.80, 28.70, 0), ("milo", 28.70, 99, 1), ("lila", 21.40, 99, 0)]        # who holds a cookie, from, to, bitten
CAN = dict(at=(.52, -.50), since=27.35, fall=31.08, to=(.30, -.95))           # the watering can: place, from when, when it falls, which way
ACT = {
 "nour": [(0, "happy", dict(gx=.8)), (2.66, "grin", dict(gx=.6, brow=.03)), (3.3, "curious", dict(gx=.5)), (4.36, "happy", dict(gx=.8)), (6.52, "laugh", {}), (7.0, "happy", dict(brow=.03)), (7.52, "grin", {}), (9.98, "happy", dict(brow=.03)), (13.25, "curious", dict(gx=.8)), (16.8, "smug", dict(gx=.6)), (17.64, "grin", {}), (18.8, "happy", dict(gx=.8)), (20.02, "laugh", {}), (20.55, "grin", dict(brow=.035)),
          (27.35, "happy", dict(gx=.6)), (28.7, "laugh", {}), (30.2, "happy", dict(gx=.7)), (31.12, "shock", dict(gx=.6, gz=-.6)), (32.75, "shock", dict(gx=.6, gz=-.7)), (33.55, "sad", dict(gx=.5, gz=-.5)), (34.66, "sad", dict(gx=.7, gz=-.5)), (35.9, "curious", dict(gx=.8))],
 "milo": [(0, "awe", dict(gx=.8, gz=-.2)), (4.36, "worried", dict(gx=.6)), (4.55, "grin", dict(gx=.6)), (5.5, "happy", dict(gx=.7)), (9.32, "curious", dict(gx=-.6, gz=.4)), (13.25, "focus", dict(gx=.4)), (13.45, "grin", dict(gx=.6)), (14.66, "awe", dict(gx=.6)), (15.36, "awe", dict(gx=.7, gz=-.6)), (18.8, "awe", dict(gx=.2, gz=-.7)), (18.98, "grin", dict(gx=.7)), (19.65, "laugh", {}),
          (28.7, "laugh", {}), (31.12, "shock", dict(gx=-.3, gz=-.8)), (31.9, "shock", dict(gx=-.4, gz=-.8)), (32.35, "dread", dict(gx=-.7)), (34.66, "dread", dict(gx=-.8)), (35.6, "worried", dict(gx=0)), (36.4, "worried", dict(gx=-.8))],
 "lila": [(0, "shock", dict(gx=-.7)), (1.02, "angry", dict(gx=-.6, mo=.05)), (1.9, "smug", dict(gx=-.7)), (5.8, "curious", dict(gx=-.6)), (14.66, "laugh", {}), (15.2, "grin", dict(gx=-.4)), (15.36, "happy", dict(gx=-.7, gz=-.4)), (21.4, "happy", dict(brow=.03)), (22.3, "curious", dict(brow=.03, smile=.8)), (24.16, "grin", dict(brow=.03)), (24.9, "happy", dict(brow=.03)),
          (28.7, "laugh", {}), (31.12, "shock", dict(gx=-.7, gz=-.6)), (34.66, "worried", dict(gx=-.8, gz=-.4))]}
# body: time, seconds to get there, what changes. Arms = (forward, outward, elbow forward, elbow inward); L is everybody's right arm; head = (down, tilt, turn)
REST = (.12, .14, .25, .1); CHEER = (0, 2.5, 0, 0); OPEN = (.5, .9, .8, 0); CLASP = (1.1, -.05, 1.75, .35); POINT = (1.45, .10, .1, .1); LIPS = (1.05, -.05, 1.55, .45)
THINK = (1.1, -.1, 1.9, .7); HIPS = (-.25, .75, .9, .9); SHAKE = (1.35, .05, .12, 0); GIVE = (1.15, .05, .30, 0); HIGH = (.25, 2.62, .1, 0); SHOW = (.85, .30, 1.25, .1)
AWAY = dict(x=LX, y=0, yaw=-.55, L=GIVE, R=REST, lean=0, head=(0, 0, 0))
BODY = {
 "nour": [(0, .1, dict(x=NX, yaw=.6, L=REST, R=REST)), (2.66, .1, dict(yaw=.10, L=OPEN, lean=.05, head=(0, .08, 0))), (3.3, .2, dict(L=REST, R=HIPS, head=(0, -.12, 0))), (4.36, .1, dict(yaw=.6, L=CLASP, R=CLASP, lean=0, head=(0, 0, 0))), (6.52, .1, dict(yaw=-.05, L=OPEN, R=OPEN, head=(0, 0, .22))), (6.78, .16, dict(head=(0, 0, -.22))), (7.05, .16, dict(head=(0, 0, .18))), (7.3, .16, dict(head=(0, 0, 0))), (7.52, .1, dict(yaw=.10, L=REST, R=LIPS)), (8.35, .2, dict(R=OPEN, head=(-.03, .12, 0))),
          (9.98, .1, dict(yaw=.12, R=LIPS, head=(.02, .10, 0))), (11.32, .1, dict(R=REST, head=(0, 0, 0), lean=.05)), (12.3, .25, dict(head=(-.03, .10, 0))), (13.25, .1, dict(yaw=.6, L=CLASP, R=CLASP, lean=0, head=(0, 0, 0))), (16.8, .1, dict(yaw=.10, L=REST, R=HIPS, head=(0, .12, 0), lean=.06)), (17.64, .1, dict(R=OPEN, lean=0, head=(-.03, .10, 0))), (18.8, .1, dict(yaw=.6, L=CLASP, R=CLASP, head=(0, 0, 0))),
          (20.02, .1, dict(yaw=-.2, L=CHEER, R=CHEER, head=(-.05, 0, 0))), (20.55, .18, dict(yaw=-.36, L=REST, R=POINT, lean=.10, head=(.02, .06, 0))), (21.4, .1, dict(yaw=.7, L=CLASP, R=CLASP, head=(0, 0, 0), lean=0)), (28.7, .1, dict(yaw=.35, L=CHEER, R=CHEER, head=(-.05, 0, 0))), (30.0, .2, dict(L=CLASP, R=CLASP)), (31.14, .14, dict(L=OPEN, R=OPEN, lean=-.08)), (32.75, .1, dict(yaw=.30, L=CLASP, R=CLASP, lean=0, head=(.05, 0, 0))), (33.5, .2, dict(L=(1.2, .3, .3, 0), R=OPEN, lean=.08, head=(.10, .10, 0))), (34.66, .1, dict(yaw=.55, L=HIPS, R=HIPS, lean=0, head=(.06, 0, 0)))],
 "milo": [(0, .1, dict(x=.88, yaw=1.0, L=SHAKE, R=SHAKE, lean=.14, head=(-.05, 0, -.35))), (1.02, .1, dict(x=MX, lean=0, L=REST, R=REST, yaw=.55, head=(0, 0, 0))), (4.36, .1, dict(yaw=.30, R=THINK, head=(0, .14, 0))), (4.55, .2, dict(R=OPEN, L=OPEN, lean=.06, head=(0, -.10, 0))), (5.8, .1, dict(yaw=.55, L=REST, R=REST, lean=0, head=(0, 0, 0))), (9.32, .1, dict(yaw=-.35, R=THINK, head=(-.05, .16, 0))), (13.25, .1, dict(yaw=.30, R=REST, head=(.03, 0, 0))), (13.42, .2, dict(L=CLASP, R=CLASP, lean=.06, head=(-.05, .12, 0))),
          (15.36, .1, dict(HM, L=REST, R=REST, lean=.10, head=(0, 0, -.62))), (15.42, .22, dict(L=SHAKE)), (18.8, .1, dict(x=MX, y=0, yaw=.22, lean=0, L=SHOW, R=REST, head=(.10, .06, 0))), (18.95, .18, dict(yaw=.35, lean=.06, R=OPEN, head=(-.04, .10, 0))), (20.02, .1, dict(lean=0)),
          (28.7, .1, dict(x=1.10, y=.10, yaw=-.2, L=HIGH, R=CHEER, head=(-.06, .10, 0), wR=.6)), (29.05, .75, dict(yaw=6.0)), (29.05, .3, dict(head=(-.06, -.12, 0))), (29.95, .7, dict(x=.72, y=-.20, yaw=-.1 + 12.566, head=(-.06, .12, 0))), (31.12, .14, dict(L=OPEN, R=OPEN, lean=-.08, wR=0, head=(.10, 0, 0))), (31.9, .1, dict(x=MX, y=.10, yaw=0, L=SHOW, R=OPEN, lean=-.04, head=(.16, 0, 0))), (32.3, .15, dict(R=CLASP, shiver=1, head=(0, 0, -.25))),
          (32.75, .1, dict(x=.82, y=.12, yaw=-.45, L=SHOW, R=CLASP, shiver=1, head=(.08, 0, 0))), (35.55, .25, dict(yaw=0, head=(.03, .10, 0))), (36.4, .3, dict(yaw=-.45, head=(.06, 0, 0)))],
 "lila": [(0, .1, dict(x=1.80, y=0, yaw=-1.00, L=GIVE, R=REST, lean=.05, head=(-.04, 0, .30))), (.45, .2, dict(lean=-.10)), (1.02, .1, dict(AWAY, yaw=-.30, L=GIVE)), (1.08, .2, dict(L=HIGH, R=OPEN, lean=-.05, head=(0, .06, -.2))), (2.66, .1, AWAY), (5.8, .1, dict(yaw=-.25, L=CLASP, head=(0, .20, 0))), (6.52, .1, AWAY), (14.66, .1, dict(yaw=-.15, L=SHOW, R=OPEN, head=(-.05, .08, 0))), (15.36, .1, dict(HL, L=REST, R=REST, lean=.10, head=(0, 0, .62))), (15.38, .22, dict(L=SHAKE)),
          (16.8, .1, AWAY), (21.4, .1, dict(yaw=.02, L=SHOW, R=REST, head=(0, -.08, 0))), (22.4, .25, dict(head=(0, .16, 0))), (24.16, .1, dict(head=(0, 0, 0))), (24.25, .22, dict(L=(1.30, -.06, .10, .1), lean=.10)), (25.9, .25, dict(head=(0, .14, 0))), (28.7, .1, dict(AWAY, x=2.0, yaw=-.35, L=SHOW, R=CHEER)), (31.14, .14, dict(R=OPEN, lean=-.08)), (32.75, .1, dict(x=1.95, lean=0, yaw=-.55, L=SHOW, R=LIPS, head=(.05, .05, 0)))]}
JUMPS = [("milo", .12, .30), ("milo", 13.9, .34), ("nour", 20.12, .34), ("milo", 19.55, .30), ("milo", 28.8, .34), ("milo", 29.5, .34), ("milo", 30.2, .34), ("lila", 29.2, .34), ("milo", 32.0, .26)]
