"""The lookout on the volcano: part of tools/crossing.py until 2026-12-23, when Tina asked for steps to the quarry instead. Needs the imports there."""
def lookout():
    k = Kit(88); k.light = True
    W, D = 2.3, .32                                                                             # half the deck, its height
    for x in (-1.75, 0, 1.75):
        for y in (-1.75, 0, 1.75): k.block((.62, .62, 2.6), T(x, y, D - 1.55))
    for x in (-1.8, 0, 1.8): k.box((.20, 2 * W - .1, .20), T(x, 0, D - .18), ch=.03)
    n = 15; w = 2 * W / n
    for i in range(n): k.box((2 * W + k.rnd.uniform(-.06, .10), w - .025, .085), T(k.rnd.uniform(-.02, .02), -W + w * (i + .5), D - .0425), 'boards', .016, .004)
    for x, y in ((-.5, -W - .42), (.42, -W - .50)): chunk(k, x, y, -.25, .95, .60, .40, 'block', .1 * x, .03)       # one step up
    P = [(-W + .1, -W + .1), (-W + .1, 0), (-W + .1, W - .1), (0, W - .1), (W - .1, W - .1), (W - .1, 0), (W - .1, -W + .1)]
    for x, y in P:
        k.box((.20, .20, 1.45), T(x, y, D + .30), ch=.045); k.lathe([(.12, 0), (.12, .07), (.06, .14), (.0005, .15)], T(x, y, D + 1.00, rz=pi / 8), 'softcopper', 8, False)
    for z, sag in ((.86, .12), (.50, .09)):
        for p, q in zip(P, P[1:]): rope(k, (*p, D + z), (*q, D + z), sag)
    for s, n_ in ((-1, 'a'), (1, 'b')): small_lantern(k, s * (W - .1), -W + .1, D + 1.18, .56, n_)
    # the telescope looks over the crater, far too big for its stand
    c = Vector((.35, .55, D + 1.32)); up = radians(-16); A = T(*c, rx=up)
    for a in (90, 210, 330): k.beam((c.x + .62 * cos(radians(a)), c.y + .62 * sin(radians(a)), D - .01), (c.x + .06 * cos(radians(a)), c.y + .06 * sin(radians(a)), c.z - .20), .10, .10, out=(cos(radians(a)), sin(radians(a)), 0))
    k.lathe([(.14, -.30), (.17, -.26), (.17, -.12), (.10, -.06)], T(*c), 'brass', 10)
    X = A @ T(rx=-pi / 2)                                                                     # its own z looks to +y
    k.lathe([(.0005, -1.02), (.10, -1.02), (.11, -.98), (.075, -.94), (.075, -.62)], X, 'brass', 10, False)
    k.lathe([(.12, -.70), (.135, -.66), (.135, -.10), (.12, -.06)], X, 'softcopper', 12)
    k.lathe([(.16, -.14), (.185, -.10), (.185, .74), (.21, .78), (.21, .98), (.17, .98), (.17, .90), (.0005, .90)], X, 'softcopper', 12, False)
    for z in (-.05, .42, .70): k.lathe([(.18, z - .03), (.205, z), (.18, z + .03)], X, 'brass', 12, False)
    k.gear(.20, 10, .05, T(c.x + .19, c.y, c.z - .02, rz=pi / 2), 'brass'); k.cyl(.03, .20, T(c.x + .10, c.y, c.z - .02, ry=pi / 2), 'iron', 6)
    k.barrel(-1.65, 1.60, D, .27, .60)
    k.hook('light', (0, -W, 2.2)); k.hook('serve', (0, -W - 1.4, 0))
    return k


