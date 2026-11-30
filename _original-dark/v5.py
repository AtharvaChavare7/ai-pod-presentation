from lib import *

DUR = 18
ROWS = [("doc", "The brief", "Who we are · .md file", BLUE, 3.2),
        ("book", "The playbook", "How we work · Skill", AMBER, 5.0),
        ("plug", "The badge", "Reach our tools · MCP", MINT, 6.8)]
FX, FY = 640, 600

def draw(cv, t):
    bg(cv); vignette(cv, 0xFF1B2233, 0.35)

    # glows that build up behind the figure as each piece lands
    for kind, _, _, c, t0 in ROWS:
        g = eo(prog(t, t0 + 0.8, t0 + 1.6))
        if g > 0: glow(cv, FX, FY - 40, 420, c, 0.22 * g)

    fk = eo(prog(t, 0.2, 1.2))
    flip = eio(prog(t, 9.4, 10.2))
    with materialize(cv, fk, FX, FY):
        figure(cv, FX, FY, 1.35, fk, "Intern" if flip < 0.5 else "Teammate",
               TXT2 if flip < 0.5 else TXT, flip)

    ha = fade(t, 0.6, 1.4, 8.6, 9.2)
    if ha > 0:
        text(cv, "Day one: talented, but knows nothing about us.", W / 2, 150, "dispsb", 52, TXT2, ha, "c")

    for j, (kind, title, sub, c, t0) in enumerate(ROWS):
        k = spring_b(prog(t, t0, t0 + 0.9))  # dropped in with momentum: a little bounce
        if prog(t, t0, t0 + 0.9) <= 0: continue
        y = 360 + j * 200
        yy = y - (1 - k) * 260
        a = clamp(prog(t, t0, t0 + 0.3))
        topic_icon(cv, kind, 1130, yy, 72, a, glow_a=0.6 * eo(prog(t, t0 + 0.6, t0 + 1.2)))
        text(cv, title, 1230, yy - 6, "disp", 56, TXT, a)
        text(cv, sub, 1230, yy + 44, "med", 32, c, a)
        # link to the figure
        lk = eo(prog(t, t0 + 0.7, t0 + 1.3))
        if lk > 0:
            p = skia.Path(); p.moveTo(1060, y); p.cubicTo(940, y, 900, FY - 60, FX + 170, FY - 40)
            pm = skia.PathMeasure(p, False); d = skia.Path()
            pm.getSegment(0, pm.getLength() * lk, d, True)
            cv.drawPath(d, paint(c, 0.5, 3))

    k1 = eo(prog(t, 10.8, 11.8))
    if k1 > 0:
        text(cv, "Brief it. Teach it. Connect it.", W / 2, 150 + (1 - k1) * 20, "disp", 76, TXT, k1, "c")

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        for ts in sys.argv[1:]:
            still(draw, float(ts), f"out/v5_{ts}.png")
    else:
        Renderer("out/v5.mp4", DUR).run(draw, {"out/v5_still.png": 16.0})
