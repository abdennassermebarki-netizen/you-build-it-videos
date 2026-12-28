"""Lesson 1: Hello! / Bye!   Everything that belongs to this episode only. Times in seconds."""
N, TITLE, NEXT = 1, "Hello! & Bye!", "Lesson 2"
DUR, FPS = 35.5, 24
# id, who, start, text for the voice, speed, caption ("*" = key word, "|" = new line)
LINES = [
 ("nar1", "narr", .15, "Milo speaks zero English.", 1.0, "MILO SPEAKS|*ZERO* ENGLISH"),
 ("n1", "nour", 2.60, "Hello!", .92, "*HELLO!*"),
 ("m1", "milo", 5.45, "Um.", .8, "UM…"),
 ("n2", "nour", 6.90, "Hello!", .90, "*HELLO!*"),
 ("n3", "nour", 8.25, "Hello.", .60, "*HEL · LO*"),
 ("n4", "nour", 10.05, "Hello!", .90, "*HELLO!*"),
 ("m2", "milo", 11.65, "Hello?", .58, "*HEL… LO?*"),
 ("n5", "nour", 13.30, "Yes!", .95, "YES!"),
 ("n6", "nour", 14.55, "Your turn!", .92, ""),
 ("n7", "nour", 18.45, "Great!", .95, "GREAT!"),
 ("m3", "milo", 19.85, "Hello!", .95, "*HELLO!*"),
 ("m4", "milo", 22.25, "Wow!", .90, "WOW!"),
 ("n8", "nour", 24.05, "Bye!", .85, "*BYE!*"),
 ("n9", "nour", 25.10, "Bye-bye!", .85, "*BYE-BYE!*"),
 ("m5", "milo", 26.50, "Bye!", .90, "*BYE!*"),
 ("n10", "nour", 28.45, "Wait!", .95, "WAIT!"),
 ("n11", "nour", 29.45, "And, you are?", .85, "AND YOU ARE…?"),
 ("m6", "milo", 31.55, "Hello?", .80, "*HELLO?*"),
 ("nar2", "narr", 32.75, "Oh no! Lesson two, tomorrow!", 1.0, ""),
]
CUTS = [(0, "miloCU"), (2.2, "wide"), (5.0, "miloCU2"), (6.6, "nourCU"), (11.3, "miloCU3"), (13.0, "duo"), (14.3, "face"), (19.5, "miloCU2"), (20.55, "flower"), (21.9, "duo2"),
        (23.8, "nourCU2"), (26.15, "miloCU3"), (27.4, "leave"), (28.35, "nourCU3"), (30.8, "stuck")]
TURN = (15.6, 18.2)            # silence for the viewer
PETAL = 20.85                  # today's petal opens
CARD = 32.6                    # "Lesson 2 tomorrow"
WAVES = [2.5, 6.8, 24.0, 26.4]
# expressions: time, name, changes
ACT = {
 "nour": [(0, "happy", dict(gx=.7)), (2.45, "grin", dict(gx=.7)), (3.6, "curious", dict(gx=.7)), (5.0, "happy", dict(gx=.7)), (6.75, "grin", dict(gx=.35)), (8.15, "happy", dict(gx=.3, brow=.03)), (9.95, "grin", dict(gx=.3)), (11.3, "awe", dict(gx=.7, mo=.03)),
          (13.2, "laugh", {}), (14.3, "grin", {}), (15.6, "happy", dict(brow=.03)), (18.35, "laugh", {}), (19.4, "happy", dict(gx=.7)), (20.6, "awe", dict(gx=.4)), (22.9, "laugh", {}), (23.8, "happy", dict(gx=.5)), (25.9, "grin", dict(gx=.6)),
          (27.9, "curious", dict(gx=.8)), (28.4, "shock", dict(gx=.6, mo=.05)), (29.3, "curious", dict(gx=.5)), (30.6, "curious", dict(gx=.8))],
 "milo": [(0, "dread", dict(gx=-.5)), (2.3, "worried", dict(gx=-.5)), (2.95, "shock", dict(gx=-.5)), (3.6, "curious", dict(gx=.8, sweat=1)), (4.5, "worried", dict(gx=-.4)), (5.9, "worried", dict(gx=0, gz=-.6)), (6.6, "curious", dict(gx=-.6)), (11.4, "focus", dict(gx=-.4, ang=-.5, tilt=-.1, open=.9, brow=.01)),
          (12.9, "curious", dict(gx=-.5)), (13.4, "grin", dict(gx=-.3)), (14.3, "happy", {}), (18.4, "laugh", {}), (19.6, "grin", dict(gx=-.4)), (20.6, "shock", dict(gx=-.4)), (21.9, "awe", dict(gx=-.4, gz=-.2)), (22.9, "laugh", {}), (23.7, "happy", dict(gx=-.4)), (26.2, "grin", dict(gx=-.3)),
          (27.3, "smug", {}), (28.6, "shock", dict(gx=.3)), (30.8, "shock", dict(gx=.0)), (31.15, "dread", dict(gx=-.4)), (31.5, "worried", dict(gx=-.4)), (32.5, "dread", dict(gx=-.4))]}
# body: time, seconds to get there, what changes. Arms = (forward, outward, elbow forward, elbow inward); wL/wR = waving; head = (down, tilt, turn)
REST = (.12, .14, .25, .1); UP = (.10, 2.45, 0, -.30); CHEER = (0, 2.5, 0, 0); OPEN = (.5, .9, .8, 0); CLASP = (1.1, -.05, 1.75, .35); POINT = (1.45, .10, .1, .1)
BODY = {
 "nour": [(0, .1, dict(x=-.88, yaw=.62, L=REST, R=REST)), (2.4, .22, dict(L=UP, wL=1)), (3.9, .3, dict(L=REST, wL=0)), (6.4, .1, dict(yaw=.36)), (6.75, .22, dict(L=UP, wL=1)), (7.7, .3, dict(L=REST, wL=0)), (8.2, .3, dict(R=(1.0, .1, 1.3, .1), head=(.03, .10, 0))), (9.9, .25, dict(L=UP, wL=1, R=REST, head=(0, 0, 0))),
          (11.2, .2, dict(L=CLASP, R=CLASP, wL=0, yaw=.6)), (13.2, .2, dict(L=CHEER, R=CHEER)), (14.1, .2, dict(yaw=.10, L=REST, R=REST)), (14.5, .25, dict(L=POINT, lean=.06)), (15.6, .3, dict(L=(1.5, .5, 1.7, .2), head=(.0, .16, -.10), lean=.10)), (18.3, .25, dict(L=CHEER, R=CHEER, lean=0, head=(-.05, 0, 0))),
          (19.4, .2, dict(yaw=.5, L=REST, R=REST)), (21.8, .1, dict(L=CLASP, R=CLASP)), (22.8, .25, dict(L=CHEER, R=CHEER)), (23.6, .2, dict(yaw=.36, L=REST, R=REST, head=(0, 0, 0))), (23.95, .22, dict(L=UP, wL=1)), (27.0, .3, dict(L=REST, wL=0, yaw=.7)), (28.35, .15, dict(yaw=.42, R=(1.2, .5, .3, 0), L=OPEN, lean=.10)), (29.3, .3, dict(R=POINT, L=REST, lean=.04, head=(0, .16, 0)))],
 "milo": [(0, .1, dict(x=.85, yaw=-.36, L=CLASP, R=CLASP, head=(.08, 0, 0), shiver=1)), (2.2, .1, dict(L=REST, R=REST, shiver=0, yaw=-.6, head=(0, 0, 0))), (2.95, .15, dict(lean=-.10, L=OPEN, R=OPEN)), (3.55, .3, dict(head=(0, 0, .95), yaw=.25, L=REST, R=REST, lean=0)), (4.35, .3, dict(head=(0, 0, 0), yaw=-.45)), (4.7, .25, dict(R=(1.1, -.1, 1.9, .7))),
          (5.9, .3, dict(head=(.14, .10, 0))), (6.5, .1, dict(R=REST, head=(0, 0, 0), yaw=-.36)), (11.5, .3, dict(head=(.06, -.12, 0), L=CLASP, R=CLASP)), (12.95, .2, dict(yaw=-.55, head=(0, 0, 0), L=REST, R=REST)), (13.3, .2, dict(L=CHEER, R=CHEER)), (14.1, .2, dict(yaw=-.10, L=REST, R=REST)), (15.6, .3, dict(head=(0, -.14, .10), R=(1.5, .5, 1.7, .2), lean=.10)), (18.3, .25, dict(L=CHEER, R=CHEER, lean=0, head=(-.05, 0, 0))),
          (19.4, .2, dict(yaw=-.32, L=REST, R=UP, wR=1, head=(0, 0, 0))), (21.7, .1, dict(L=OPEN, R=OPEN, wR=0, yaw=-.45)), (22.8, .25, dict(L=CHEER, R=CHEER)), (23.6, .2, dict(yaw=-.30, L=REST, R=REST)), (26.2, .2, dict(R=UP, wR=1)), (27.3, .2, dict(R=REST, wR=0, yaw=1.15)), (27.4, 1.15, dict(x=1.30)), (28.55, .1, dict(lean=-.08)),
          (30.8, .1, dict(lean=0)), (30.85, .5, dict(yaw=-.34)), (31.2, .25, dict(L=CLASP, R=CLASP, head=(.06, 0, 0), shiver=1))]}
JUMPS = [("nour", 22.95, .42), ("milo", 23.0, .42), ("milo", 13.35, .4), ("nour", 18.5, .42), ("milo", 18.55, .42)]
SAY = "*HELLO!*"               # what the viewer says
CTA = "FOLLOW!|30 DAYS, *30 LESSONS*"
