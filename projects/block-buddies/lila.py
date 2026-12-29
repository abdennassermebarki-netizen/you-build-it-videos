"""Lila: the girl who arrives at the end of Lesson 2. make(film) builds her with the same toy parts as Nour and Milo."""
def make(F):
    box, ball, lathe, mat, pi = F.box, F.ball, F.lathe, F.mat, F.pi
    skin = mat("skinL", "86543a", .5, sss=.10); hair = mat("hairL", "241a2c", .6, .016, 34, coat=.1); hood = mat("hoodL", "9a7be6", .85, .005, 110); legs = mat("legsL", "f4e6d2", .85, .004, 130); shoe = mat("shoeL", "38c0a4", .35, coat=.5); yel = mat("yelL", "ffd04a", .5, coat=.3)
    b = F.Buddy(F.FC.LILA, skin, hood, hood, legs, shoe); h = b.head
    box((.60, .44, .12), .055, hood, b.torso, (0, .03, .50), puff=.08); box((.34, .05, .15), .04, mat("pockL", "8465d4", .85, .005, 110), b.torso, (0, -.205, .13), (-.04, 0, 0))      # hood round the neck, pocket
    for k in (-1, 1): F.tube([(k * .07, -.215, .45), (k * .075, -.225, .38), (k * .07, -.215, .32)], .010, legs, b.torso)
    ball((.040, .014, .040), yel, b.torso, (.13, -.205, .33))                                                 # badge
    box((.82, .50, .36), .18, hair, h, (0, .12, .46), puff=.08); box((.82, .28, .52), .13, hair, h, (0, .24, .28), puff=.07)
    for x, z in ((-.29, .555), (-.17, .59), (-.05, .60), (.07, .60), (.19, .585), (.30, .55)): ball((.085, .075, .075), hair, h, (x, -.265, z))       # curls over the forehead
    box((.845, .12, .075), .035, yel, h, (0, -.12, .665), (.25, 0, 0), puff=.05)                              # hairband
    for k in (-1, 1):
        box((.10, .20, .26), .045, hair, h, (k * .385, -.08, .43), puff=.08); ball((.205, .19, .205), hair, h, (k * .38, .12, .73)); ball((.028, .028, .028), yel, h, (k * .425, -.03, .165))
        for a in range(7): ball((.085, .085, .085), hair, h, (k * .38 + .15 * F.cos(a * .9), .05, .73 + .15 * F.sin(a * .9)))
        lathe([(.10, -.025), (.12, 0), (.10, .025)], yel, h, (k * .335, .11, .60), (0, k * .75, 0))
    return b
