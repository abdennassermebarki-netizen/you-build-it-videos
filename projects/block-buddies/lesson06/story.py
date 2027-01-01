"""Lesson 6: I'm sorry. It's OK.   Everything that belongs to this episode only. Times in seconds.
The last picture is the moment before the first one: the video runs round in a loop."""
N, TITLE = 6, "I'm sorry. It's OK."
DUR, FPS = 29.0, 24
LINES = [
 ("m1", "milo", 0.35, "Oh, no!", .88, "OH, *NO!*", 0),
 ("n1", "nour", 1.20, "Milo! / What do you say?", .94, "MILO! / WHAT DO|*YOU SAY?*", .08),
 ("m2", "milo", 2.85, "Thank you?", .84, "*THANK YOU?*", 0),
 ("l1", "lila", 3.92, "Thank you?", .88, "*THANK YOU?!*", 0),
 ("n2", "nour", 4.95, "No, Milo! / I'm sorry! / I'm sorry!", .88, "NO, MILO! / *I'M SORRY!* / *I'M SORRY!*", .18),
 ("n3", "nour", 8.22, "Now, slowly. / I'm sorry.", .80, "NOW, SLOWLY… / *I'M SORRY.*", .34),
 ("m3", "milo", 10.85, "I'm sorry!", .80, "*I'M SORRY!*", 0),
 ("n4", "nour", 12.05, "It's OK, Milo! / It's OK!", .86, "*IT'S OK,*|MILO! / *IT'S OK!*", .16),
 ("n5", "nour", 14.42, "Now you!", .90, "NOW *YOU!*", 0),
 ("n6", "nour", 17.15, "It's OK!", .88, "*IT'S OK!*", 0),
 ("m4", "milo", 18.35, "I'm sorry!", .84, "*I'M SORRY!*", 0),
 ("m5", "milo", 21.88, "I'm sorry, flower!", .84, "*I'M SORRY,*|FLOWER!", 0),
 ("d1", "door", 24.85, "Hello? / Hello!", .88, "HELLO? / ", .30),
 ("n7", "nour", 26.88, "Lesson seven, tomorrow!", .95, "", 0),
]
def C(t, x, yaw, d0, d1, z, aim, lens, **kw): return t, dict(x=x, yaw=yaw, d0=d0, d1=d1, z=z, aim=aim, lens=lens, **kw)      # camera circles the point (x, 0, aim); d = distance at start and end
NX, MX, LX = -.72, .70, 2.05
CUTS = [
 C(0, .40, .10, 4.4, 4.0, 1.00, .38, 38),                         # the can falls
 C(1.12, NX, -.24, 3.1, 2.7, 1.26, 1.16, 40),                             # Milo!
 C(2.74, MX, .18, 2.9, 2.5, 1.20, 1.14, 42),                              # thank you?
 C(3.82, LX, -.16, 2.9, 2.5, 1.16, 1.13, 41),                             # thank you?!
 C(4.86, NX, -.24, 3.1, 2.8, 1.26, 1.16, 40),                             # no, Milo!
 C(5.94, -.92, .20, 4.1, 3.8, 1.38, 1.34, 37),                            # the board
 C(7.56, MX, -.12, 2.9, 2.7, 1.22, 1.20, 41),                             # he thinks
 C(8.14, -.92, .20, 4.0, 3.8, 1.38, 1.34, 37),                            # slowly
 C(9.56, NX, .10, 2.4, 2.0, 1.12, 1.10, 50),                              # watch her mouth
 C(10.72, MX, .10, 3.1, 2.6, 1.14, 1.10, 40),                             # he says sorry
 C(11.95, NX, -.26, 3.0, 2.6, 1.25, 1.16, 41),                            # it's OK, Milo!
 C(13.30, -.92, .20, 4.1, 3.9, 1.38, 1.34, 37),                           # the board
 C(14.32, NX, -.40, 3.1, 2.8, 1.26, 1.16, 40),                            # now you!
 C(15.25, NX, .05, 4.9, 4.6, 1.25, 1.34, 36),                             # the viewer says sorry
 C(17.06, NX, .05, 3.3, 2.9, 1.22, 1.16, 40),                             # it's OK!
 C(18.24, MX, -.04, 4.7, 4.4, 1.25, 1.34, 36),                            # he says sorry to the viewer
 C(21.75, .32, .06, 3.9, 3.4, 1.10, .92, 40),                             # sorry, flower: the petal
 C(24.30, .66, 0, 6.3, 6.0, 1.35, 1.00, 29),                              # all is well. Hello?
 C(25.72, MX, .05, 3.0, 2.5, 1.22, 1.20, 42, hand=1),                     # who is that?
 C(26.44, .66, 0, 6.2, 5.8, 1.40, .96, 29),                               # lesson seven
 C(28.56, .40, .10, 4.45, 4.4, 1.00, .38, 38),                            # one step back...
]
WHIP = [3.82, 10.72, 18.24, 25.72]
PUNCH = [(.20, .08), (1.25, .07), (2.95, .05), (4.0, .07), (5.0, .05), (6.02, .07), (10.9, .05), (12.1, .06), (13.38, .07), (14.5, .05), (17.2, .08), (18.4, .05), (21.1, .07), (23.5, .10), (24.9, .05), (25.95, .08)]
MARKS = [(2.80, 3.78, (.50, .19)), (7.58, 8.12, (.50, .19))]
BOARD = [(0, ""), (5.94, "I'm sorry"), (9.56, ""), (13.30, "It's OK"), (14.32, "")]
CLEAR = [(5.94, 9.56), (13.30, 14.32), (28.56, 99)]      # no lesson label over the board
QUIET = []
TURNS = [(15.75, 17.05, "*I'M SORRY!*"), (19.80, 21.0, "*IT'S OK!*")]
LEAD = .50                                    # "your turn" this long before the words
TURN = TURNS[0][:2]
PETAL = 23.50
CARD, CARD_END, CARD_STEPS = 26.46, 28.56, (.42, .80)
NEW = "NEW HERE? START WITH LESSON 1!"        # small sign during the first seconds
CTA = "NEW? WATCH *LESSON 1*|30 DAYS, *30 LESSONS*"
WAVES = []
COOKIES = [("milo", 0, 4.86, 1), ("milo", 24.30, 99, 1), ("lila", 0, 99, 0)]
CAN = dict(at=(.52, -.50), since=0, fall=.06, to=(.30, -.95), reset=18.24)      # falls at once; later it stands again, ready for the loop
ACT = {
 "nour": [(0, "shock", dict(gx=.6, gz=-.6)), (1.12, "angry", dict(gx=.6)), (1.95, "curious", dict(gx=.6)), (2.74, "curious", dict(gx=.8)), (4.86, "laugh", {}), (5.4, "happy", dict(brow=.03)), (5.94, "grin", {}), (8.14, "happy", dict(brow=.03)), (10.72, "curious", dict(gx=.8)), (11.95, "happy", dict(gx=.6)), (12.1, "grin", dict(gx=.6, brow=.03)), (13.30, "grin", {}), (14.32, "grin", dict(brow=.035)),
          (15.25, "smug", dict(gx=0)), (16.4, "curious", dict(gx=0)), (17.06, "laugh", {}), (18.24, "happy", dict(gx=.8)), (24.30, "laugh", {}), (25.05, "shock", dict(gx=.9)), (26.44, "curious", dict(gx=.9))],
 "milo": [(0, "shock", dict(gx=-.3, gz=-.8)), (.75, "dread", dict(gx=-.3, gz=-.8)), (2.74, "worried", dict(gx=-.5)), (2.9, "grin", dict(gx=-.5)), (3.82, "happy", dict(gx=-.5)), (7.56, "curious", dict(gx=-.6, gz=.4)), (10.72, "sad", dict(gx=-.4, gz=-.3)), (11.95, "sad", dict(gx=-.6)), (18.24, "sad", dict(gz=.1)), (21.02, "awe", {}), (21.35, "laugh", {}), (21.75, "sad", dict(gx=-.7, gz=.1)), (23.45, "awe", dict(gx=-.7, gz=.3)), (24.30, "laugh", {}), (25.05, "curious", dict(gx=.8)), (25.72, "curious", dict(gx=.8)), (25.95, "shock", dict(gx=.8)), (26.44, "worried", dict(gx=.8)), (28.56, "shock", dict(gx=.6))],
 "lila": [(0, "shock", dict(gx=-.7, gz=-.6)), (3.82, "shock", dict(gx=-.6)), (4.5, "curious", dict(gx=-.6)), (10.72, "happy", dict(gx=-.8)), (24.30, "laugh", {}), (25.05, "shock", dict(gx=.8)), (26.44, "curious", dict(gx=.8))]}
# body: time, seconds to get there, what changes. Arms = (forward, outward, elbow forward, elbow inward); L is everybody's right arm; head = (down, tilt, turn)
REST = (.12, .14, .25, .1); CHEER = (0, 2.5, 0, 0); OPEN = (.5, .9, .8, 0); CLASP = (1.1, -.05, 1.75, .35); POINT = (1.45, .10, .1, .1); LIPS = (1.05, -.05, 1.55, .45)
THINK = (1.1, -.1, 1.9, .7); HIPS = (-.25, .75, .9, .9); HEART = (.80, .05, .60, 1.90); SHOW = (.85, .30, 1.25, .1); GIVE = (1.15, .05, .30, 0)
STEP = dict(x=.74, y=-.20, yaw=-.1, L=OPEN, R=OPEN, lean=-.08, head=(.10, 0, 0))          # first and last picture
BODY = {
 "nour": [(0, .1, dict(x=NX, yaw=.5, L=OPEN, R=OPEN, lean=-.06)), (1.12, .1, dict(yaw=.15, L=HIPS, R=HIPS, lean=.08, head=(.04, 0, 0))), (1.95, .18, dict(head=(0, .14, 0))), (2.74, .1, dict(yaw=.6, lean=0, head=(0, 0, 0))), (4.86, .1, dict(yaw=-.05, L=OPEN, R=OPEN, head=(0, 0, .22))), (5.1, .16, dict(head=(0, 0, -.22))), (5.36, .16, dict(head=(0, 0, .18))), (5.62, .16, dict(head=(0, 0, 0))), (5.94, .1, dict(yaw=.10, L=HEART, R=REST)), (6.9, .2, dict(head=(.06, .12, 0))),
          (8.14, .1, dict(yaw=.12, L=REST, R=LIPS, head=(.02, .10, 0))), (9.56, .1, dict(L=HEART, R=REST, head=(0, 0, 0), lean=.05)), (9.75, .25, dict(head=(.06, .10, 0))), (10.72, .1, dict(yaw=.6, L=HIPS, R=HIPS, lean=0, head=(0, 0, 0))), (11.95, .1, dict(yaw=.20, L=CLASP, R=CLASP, head=(0, .14, 0))), (12.1, .2, dict(L=OPEN, R=OPEN, lean=.06)), (13.30, .1, dict(yaw=.10, L=REST, R=OPEN, lean=0, head=(-.03, .10, 0))), (14.32, .1, dict(yaw=-.36, L=REST, R=POINT, lean=.10, head=(.02, .06, 0))),
          (15.25, .1, dict(yaw=.02, L=HIPS, R=HIPS, lean=0, head=(0, -.10, 0))), (16.3, .25, dict(head=(0, .12, 0), lean=.05))    , (17.06, .1, dict(yaw=0, L=CHEER, R=CHEER, lean=0, head=(-.05, 0, 0))), (18.24, .1, dict(yaw=.6, L=CLASP, R=CLASP, head=(0, 0, 0))), (24.30, .1, dict(yaw=.35, L=CHEER, R=CHEER)), (25.02, .16, dict(L=CLASP, R=CLASP, yaw=.9, head=(0, 0, .3))), (26.44, .1, dict(yaw=.9, L=REST, R=HIPS, head=(0, .08, .3)))],
 "milo": [(0, .1, dict(STEP)), (.55, .2, dict(R=CLASP, lean=0, shiver=.8)), (1.12, .1, dict(x=MX, y=.10, yaw=-.5, shiver=0)), (2.74, .1, dict(yaw=-.15, L=SHOW, R=REST, head=(0, .12, 0))), (2.9, .2, dict(L=GIVE, R=OPEN, lean=.06, head=(0, -.10, 0))), (3.82, .1, dict(yaw=-.3, L=REST, R=REST, lean=0, head=(0, 0, 0))), (7.56, .1, dict(yaw=-.35, R=THINK, head=(-.05, .16, 0))), (10.72, .1, dict(y=0, yaw=-.22, L=REST, R=REST, head=(.10, 0, 0))), (10.85, .28, dict(L=HEART, lean=.16, head=(.22, .06, 0))), (11.95, .1, dict(lean=.05)),
          (18.24, .1, dict(yaw=0, L=CLASP, R=CLASP, lean=.05, head=(.10, .10, 0))), (19.4, .3, dict(head=(.04, -.12, 0))), (21.02, .15, dict(L=CHEER, R=CHEER, lean=0, head=(-.05, 0, 0))), (21.75, .1, dict(x=.74, y=.05, yaw=-.95, L=HEART, R=REST, lean=.12, head=(.12, .08, 0))), (23.45, .18, dict(L=CLASP, R=CLASP, lean=-.02, head=(-.08, 0, 0))), (24.30, .1, dict(x=MX, yaw=-.1, L=CHEER, R=CHEER, head=(-.05, .08, 0))), (25.04, .18, dict(L=REST, R=REST, yaw=.7, head=(0, 0, .25))),
          (25.72, .1, dict(yaw=.45, L=CLASP, R=CLASP)), (25.95, .12, dict(L=OPEN, R=OPEN, lean=-.08)), (26.44, .1, dict(yaw=.75, L=CLASP, R=CLASP, lean=0, shiver=.6, head=(0, 0, .2))), (28.56, .1, dict(x=.74, y=-.20, yaw=.25, shiver=0, L=REST, R=REST, lean=.04, head=(0, 0, .2))), (28.62, .30, dict(STEP))],
 "lila": [(0, .1, dict(x=2.0, y=0, yaw=-.45, L=SHOW, R=OPEN, lean=-.05)), (3.82, .1, dict(x=LX, yaw=-.20, L=SHOW, R=OPEN, lean=0, head=(0, 0, 0))), (4.5, .2, dict(R=REST, head=(0, .18, 0))), (4.86, .1, dict(yaw=-.55, head=(0, 0, 0))), (24.30, .1, dict(x=2.0, yaw=-.35, L=SHOW, R=CHEER)), (25.02, .16, dict(yaw=.7, R=REST, head=(0, 0, .35))), (26.44, .1, dict(yaw=.75, head=(0, .10, .35)))]}
JUMPS = [("nour", 17.15, .34), ("milo", 21.08, .34), ("milo", 24.35, .32), ("lila", 24.5, .32), ("milo", 25.95, .26), ("nour", 1.2, .22)]
