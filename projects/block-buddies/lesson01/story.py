"""Lesson 1: Hello! / Bye!   Everything that belongs to this episode only. Times in seconds."""
N, TITLE = 1, "Hello! & Bye!"
DUR, FPS = 35.6, 24
# id, who, start, text ("/" = a teacher's pause), speed, captions for each part ("*" = key word, "|" = new line), length of the pauses
LINES = [
 ("n1", "nour", .10, "This is Milo! / He speaks zero English!", .92, "THIS IS *MILO* / HE SPEAKS|*ZERO* ENGLISH", .12),
 ("n2", "nour", 3.20, "Hello!", .85, "*HELLO!*", 0),
 ("m1", "milo", 5.30, "Um.", .8, "UM…", 0),
 ("n3", "nour", 6.45, "Listen! / Hello!", .85, "LISTEN… / *HELLO!*", .30),
 ("n4", "nour", 8.75, "Now, slowly. / Hel, lo.", .76, "NOW, SLOWLY… / *HEL · LO*", .30),
 ("m2", "milo", 11.30, "Hello?", .70, "*HELLO?*", 0),
 ("n5", "nour", 12.45, "Very good!", .92, "VERY GOOD!", 0),
 ("n6", "nour", 13.70, "Now you! / Say hello!", .88, "NOW *YOU!* / SAY *HELLO!*", .20),
 ("n7", "nour", 18.40, "Excellent!", .90, "EXCELLENT!", 0),
 ("m3", "milo", 19.95, "Hello, flower!", .88, "*HELLO,* FLOWER!", 0),
 ("m4", "milo", 22.75, "Wow!", .90, "WOW!", 0),
 ("n8", "nour", 23.95, "And now! / Bye-bye!", .88, "AND NOW… / *BYE-BYE!*", .20),
 ("m5", "milo", 26.05, "Bye-bye!", .85, "*BYE-BYE!*", 0),
 ("n9", "nour", 28.05, "Wait!", .92, "WAIT!", 0),
 ("n10", "nour", 28.95, "And, you are?", .85, "AND YOU ARE…?", 0),
 ("m6", "milo", 31.15, "Hello?", .75, "*HELLO?*", 0),
 ("n11", "nour", 32.35, "Oh no! / Lesson two, tomorrow! / Bye!", .92, " /  / ", .10),
]
def C(t, x, yaw, d0, d1, z, aim, lens, **kw): return t, dict(x=x, yaw=yaw, d0=d0, d1=d1, z=z, aim=aim, lens=lens, **kw)      # camera circles the point (x, 0, aim); d = distance at start and end
NX, MX = -.72, .70
CUTS = [
 C(0, MX, -.10, 2.20, 2.05, 1.24, 1.20, 50, hand=1),                      # eyes only
 C(.95, MX, -.25, 3.6, 3.0, .55, 1.02, 34, roll=.05),                     # who is this? low, alone
 C(3.0, NX, -.36, 3.5, 3.1, 1.25, 1.17, 41),                               # Hello!
 C(4.05, MX, -.14, 3.0, 2.6, 1.28, 1.20, 40),                            # shock
 C(4.95, .28, -.62, 3.7, 3.5, 1.45, 1.12, 30),                            # over Nour's shoulder
 C(6.25, NX, .20, 4.1, 3.75, 1.38, 1.34, 37),                             # teacher and board
 C(8.12, MX, -.30, 3.1, 2.9, 1.24, 1.20, 40),                             # he listens
 C(8.72, NX, .16, 2.35, 1.95, 1.12, 1.10, 50),                            # watch her mouth
 C(11.0, MX, -.20, 2.8, 2.35, 1.22, 1.18, 40),                            # he tries
 C(12.25, 0, 0, 6.2, 5.9, .95, 1.14, 33),                                 # very good!
 C(13.45, NX, -.40, 3.2, 2.7, 1.26, 1.16, 40),                             # straight to the viewer
 C(15.60, 0, 0, 6.3, 5.6, 1.25, 1.16, 33),                                # both listen
 C(17.0, MX, .06, 3.3, 3.0, 1.25, 1.24, 40),                              # can he hear you?
 C(18.30, 0, .10, 5.9, 5.5, .60, 1.16, 32, roll=-.03),                     # excellent!
 C(19.40, .34, -.30, 2.5, 2.3, .52, 1.02, 27, roll=-.05),                 # the flower's point of view
 C(20.95, 0, .08, 2.6, 2.25, .85, .80, 44),                               # the petal
 C(22.45, 0, -.06, 5.9, 5.4, .60, 1.12, 31, roll=.03),                    # wow
 C(23.75, NX, .20, 4.1, 3.75, 1.38, 1.34, 37),                            # teacher and board
 C(25.85, MX, -.14, 3.0, 2.7, 1.25, 1.18, 40),                            # bye-bye
 C(26.95, .80, .50, 3.9, 3.9, 1.05, 1.02, 34, x1=1.75, ease="lin"),      # walking with him
 C(28.75, NX, -.38, 3.1, 2.5, 1.24, 1.16, 40),                             # and you are?
 C(30.25, 1.75, -.18, 3.3, 3.0, 1.22, 1.15, 40),                          # turns round
 C(31.95, 1.75, -.10, 2.75, 2.05, 1.24, 1.24, 44, hand=1),                # stuck
 C(34.15, NX, -.36, 3.2, 2.95, 1.25, 1.22, 40),                           # the teacher says goodbye
]
WHIP = [3.0, 11.0, 13.45, 28.75]                                          # blurred swish between shots
PUNCH = [(3.2, .05), (4.05, .07), (12.45, .05), (13.7, .05), (18.4, .06), (21.55, .10), (28.05, .05), (31.95, .06)]   # quick push on a strong word
MARKS = [(5.1, 6.2, (.66, .20))]                                          # question marks: start, end, place on screen
BOARD = [(0, ""), (6.2, "Hello!"), (12.2, ""), (23.7, "Bye-bye!"), (25.8, "")]    # empty when only half of the word would be in the picture
TURN = (15.65, 18.25)          # silence for the viewer
PETAL = 21.55                  # today's petal opens
CARD = 32.35
SAY = "*HELLO!*"
CTA = "FOLLOW!|30 DAYS, *30 LESSONS*"
WAVES = [3.1, 7.6, 24.9, 26.0, 34.2]
ACT = {
 "nour": [(0, "happy", dict(gx=.7)), (2.9, "grin", dict(gx=.45)), (4.0, "curious", dict(gx=.8)), (6.2, "happy", dict(brow=.03)), (7.45, "grin", {}), (8.6, "happy", dict(brow=.03)), (11.0, "curious", dict(gx=.7)), (12.35, "laugh", {}), (13.4, "grin", dict(brow=.035)), (15.5, "curious", dict(gx=0, brow=.03, smile=.8)), (17.0, "happy", dict(brow=.04)),
          (18.3, "laugh", {}), (19.4, "happy", dict(gx=.6)), (21.4, "awe", dict(gx=.4)), (23.2, "laugh", {}), (23.7, "happy", dict(brow=.03)), (24.8, "grin", {}), (25.8, "happy", dict(gx=.7)), (27.9, "shock", dict(gx=.6, mo=.05)), (28.7, "curious", dict(gx=.15)), (30.0, "smug", dict(gx=.3)), (33.8, "grin", {}), (35.1, "wink", {})],
 "milo": [(0, "dread", dict(gx=-.9)), (.38, "dread", dict(gx=.9)), (.72, "dread", dict(gx=0)), (1.0, "worried", dict(gx=-.3)), (1.9, "worried", dict(gx=.4, gz=-.3)), (2.6, "sad", dict(well=.4, gx=0)), (3.4, "shock", dict(gx=-.4)), (4.9, "worried", dict(gx=-.6)), (5.8, "dread", dict(gx=0)), (6.6, "curious", dict(gx=-.5)), (8.0, "awe", dict(gx=-.5, mo=.03)), (8.7, "curious", {}), (11.05, "focus", dict(gx=0, ang=-.5, tilt=-.1, open=.9, brow=.01)),
          (12.15, "worried", dict(gx=-.6, sweat=0)), (12.55, "awe", dict(gx=-.4)), (13.0, "laugh", {}), (13.6, "happy", {}), (15.5, "happy", dict(brow=.03)), (16.9, "curious", dict(brow=.03, smile=.8)), (18.3, "laugh", {}), (19.3, "grin", dict(gx=-.6, gz=-.7)), (20.9, "happy", dict(gx=-.6, gz=-.8)), (21.4, "shock", dict(gx=-.6, gz=-.2)), (22.5, "awe", dict(gx=-.6, gz=-.1)), (23.2, "laugh", {}), (23.7, "happy", dict(gx=-.4)),
          (25.8, "grin", dict(gx=-.15)), (26.9, "smug", dict(gx=.6)), (28.2, "shock", dict(gx=.4)), (30.3, "shock", dict(gx=0)), (30.95, "worried", dict(gx=-.4)), (31.9, "dread", dict(gx=0)), (32.7, "dread", dict(gx=-.8)), (33.5, "dread", dict(gx=.8)), (34.3, "dread", dict(gx=0))]}
# body: time, seconds to get there, what changes. Arms = (forward, outward, elbow forward, elbow inward); wL/wR = waving; head = (down, tilt, turn)
REST = (.12, .14, .25, .1); UP = (.10, 2.45, 0, -.30); CHEER = (0, 2.5, 0, 0); OPEN = (.5, .9, .8, 0); CLASP = (1.1, -.05, 1.75, .35); POINT = (1.45, .10, .1, .1); EAR = (1.25, .75, 2.1, .35); LIPS = (1.05, -.05, 1.55, .45); FIST = (.5, .25, 1.7, .1)
BODY = {
 "nour": [(0, .1, dict(x=NX, yaw=.55, L=REST, R=REST)), (2.9, .1, dict(yaw=-.24)), (3.05, .2, dict(L=UP, wL=1, head=(-.03, .10, 0))), (4.3, .3, dict(L=REST, wL=0, head=(0, 0, 0))), (4.6, .2, dict(yaw=.75, head=(0, .14, 0))), (6.15, .1, dict(yaw=.12, head=(0, 0, 0))), (6.4, .22, dict(R=LIPS, lean=.05, head=(.02, .08, 0))), (7.35, .2, dict(R=REST, L=UP, wL=1, head=(-.04, -.05, 0))), (8.5, .25, dict(L=REST, R=LIPS, wL=0, head=(.02, .10, 0))),
          (10.95, .1, dict(yaw=.6, L=CLASP, R=CLASP)), (12.2, .15, dict(yaw=.35, L=CHEER, R=CHEER, lean=0, head=(-.05, 0, 0))), (13.35, .1, dict(yaw=-.36, L=REST, R=REST, head=(0, 0, 0))), (13.65, .18, dict(R=POINT, lean=.10, head=(.02, .06, 0))), (14.6, .25, dict(R=OPEN, L=OPEN, lean=.05, head=(-.04, -.06, 0))), (15.45, .12, dict(yaw=.08, R=REST, L=EAR, lean=.14, head=(.03, .20, -.12))), (17.0, .3, dict(head=(.0, .10, 0), lean=.18)),
          (18.3, .18, dict(L=CHEER, R=CHEER, lean=0, head=(-.06, 0, 0))), (19.3, .1, dict(yaw=.6, L=REST, R=REST, head=(0, 0, 0))), (21.4, .1, dict(L=CLASP, R=CLASP)), (22.95, .2, dict(L=CHEER, R=CHEER)), (23.65, .1, dict(yaw=.12, L=REST, R=REST)), (23.9, .22, dict(R=LIPS, head=(.02, .08, 0))), (24.75, .2, dict(R=REST, L=UP, wL=1, head=(-.04, -.06, 0))), (25.75, .2, dict(yaw=.6, L=REST, wL=0, head=(0, 0, 0))),
          (28.0, .15, dict(yaw=.35, L=OPEN, R=OPEN)), (28.7, .1, dict(yaw=-.30, L=REST, R=POINT, lean=.10, head=(0, .10, 0))), (29.7, .3, dict(head=(0, .20, 0), lean=.16)), (34.15, .1, dict(yaw=-.32, lean=0, R=REST, L=UP, wL=1, head=(-.03, .10, 0)))],
 "milo": [(0, .1, dict(x=MX, yaw=-.12, L=CLASP, R=CLASP, head=(.05, 0, 0), shiver=1)), (.95, .1, dict(yaw=-.2, L=REST, R=REST, shiver=.4)), (1.5, .3, dict(head=(.0, 0, -.45))), (2.05, .3, dict(head=(0, 0, .45))), (2.6, .25, dict(head=(.16, .08, 0), shiver=0)), (3.4, .12, dict(lean=-.12, L=OPEN, R=OPEN, head=(-.05, 0, 0))), (4.0, .1, dict(yaw=-.2)), (4.75, .25, dict(yaw=-.6, lean=0, L=REST, R=REST, head=(0, 0, .7))), (5.15, .2, dict(head=(.02, .10, 0), R=(1.1, -.1, 1.9, .7))),
          (6.2, .1, dict(R=REST, head=(0, 0, 0), yaw=-.6)), (10.95, .1, dict(yaw=-.18, L=FIST, R=FIST)), (11.25, .2, dict(head=(-.05, -.12, 0), lean=.08)), (12.2, .1, dict(yaw=-.4, head=(0, 0, 0), lean=0)), (12.6, .15, dict(L=CHEER, R=CHEER)), (13.4, .2, dict(yaw=-.08, L=REST, R=REST)), (16.95, .15, dict(R=EAR, lean=.16, head=(.03, -.20, .12))), (18.3, .18, dict(L=CHEER, R=CHEER, lean=0, head=(-.06, 0, 0))),
          (19.25, .1, dict(x=.62, yaw=-.55, L=REST, R=UP, wR=1, lean=.22, head=(.22, 0, 0))), (20.8, .2, dict(R=REST, wR=0)), (21.5, .12, dict(lean=-.12, L=OPEN, R=OPEN, head=(0, 0, 0))), (22.4, .1, dict(x=MX, yaw=-.4)), (22.95, .2, dict(L=CHEER, R=CHEER, lean=0)), (23.6, .2, dict(yaw=-.2, L=REST, R=REST)), (25.9, .2, dict(R=UP, wR=1, head=(0, -.10, 0))), (26.92, .1, dict(R=(.15, 1.7, 0, 0), wR=1, yaw=.95, head=(0, 0, 0))), (26.95, 1.3, dict(x=1.75)), (28.2, .08, dict(lean=-.10, R=REST, wR=0)),
          (30.2, .05, dict(yaw=2.7, lean=0)), (30.45, .35, dict(yaw=-.16)), (30.9, .25, dict(L=CLASP, R=CLASP, head=(.05, .08, 0), shiver=1)), (31.9, .1, dict(head=(.05, 0, 0)))]}
JUMPS = [("milo", 3.5, .32), ("milo", 12.6, .4), ("nour", 18.4, .4), ("milo", 18.45, .42), ("nour", 23.0, .4), ("milo", 23.05, .4)]
