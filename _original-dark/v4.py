from lib import *

DUR = 28
AI = (430, 540)
HUB = (960, 540)
TOOLS = ["Figma", "Jira", "Slack", "Google Drive"]
TY = [300, 460, 620, 780]
TX = 1500
MESSY_C = [0xFFFF6B6B, 0xFFB57BFF, 0xFFFFB547, 0xFF5AA9FF]

def trimmed(path, k):
    pm = skia.PathMeasure(path, False)
    d = skia.Path(); pm.getSegment(0, pm.getLength() * clamp(k), d, True)
    return d, pm

def node_ai(cv, a):
    x, y = AI
    glow(cv, x, y, 260, BLUE, 0.25 * a)
    material(cv, x - 120, y - 120, 240, 240, 56, a, SURF)
    text(cv, "AI", x, y + 30, "disp", 84, TXT, a, "c")
    text(cv, "Claude, Cursor…", x, y + 170, "med", 28, TXT2, a, "c")

def node_tool(cv, i, a, lit=0.0):
    y = TY[i]
    material(cv, TX, y - 52, 300, 104, 26, a, SURF, mix(LINE, MINT, lit))
    text(cv, TOOLS[i], TX + 150, y + 12, "sb", 34, TXT, a, "c")

def messy_path(i, t):
    x0, y0 = AI[0] + 120, AI[1] - 60 + i * 40
    y1 = TY[i]
    wob = math.sin(t * 2.2 + i) * 18
    p = skia.Path(); p.moveTo(x0, y0)
    p.cubicTo(700, y0 + (180 if i % 2 else -200) + wob, 900, y1 + (-260 if i < 2 else 240) - wob,
              1100, (y0 + y1) / 2 + (90 if i % 2 else -90))
    p.cubicTo(1250, y1 + (120 if i % 2 else -140) + wob, 1350, y1 - 40, TX - 40, y1)
    return p

def connector(cv, kind, x, y, c, a):
    if kind == 0: rrect(cv, x - 14, y - 14, 28, 28, 3, c, a)
    elif kind == 1:
        p = skia.Path(); p.moveTo(x - 14, y - 16); p.lineTo(x + 16, y); p.lineTo(x - 14, y + 16); p.close()
        cv.drawPath(p, paint(c, a))
    elif kind == 2: circle(cv, x, y, 15, c, a)
    else:
        p = skia.Path(); p.moveTo(x - 16, y)
        for j in range(4): p.lineTo(x - 8 + j * 8, y + (-12 if j % 2 == 0 else 12))
        cv.drawPath(p, paint(c, a, 5))

def draw(cv, t):
    bg(cv); vignette(cv, 0xFF12302A, 0.4)

    a = fade(t, 0.2, 0.9, 2.3, 2.9)
    if a > 0:
        k = eo(prog(t, 0.2, 1.1))
        text(cv, "One plug for every tool", W / 2, 570 + (1 - k) * 30, "disp", 110, TXT, a, "c")
    if t < 2.7:
        return

    fin = 1 - eio(prog(t, 22.0, 23.0))
    push = eio(prog(t, 22.0, 23.0))
    cv.save(); s_ = 1 - 0.05 * push
    cv.translate(W / 2, H / 2); cv.scale(s_, s_); cv.translate(-W / 2, -H / 2)

    # messy phase
    mk_in = prog(t, 3.6, 6.4); mk_out = eio(prog(t, 10.6, 11.8))
    if t < 12:
        for i in range(4):
            k = eo(prog(t, 3.6 + i * 0.4, 5.4 + i * 0.4))
            if k <= 0: continue
            path = messy_path(i, t)
            d, pm = trimmed(path, k * (1 - mk_out))
            cv.drawPath(d, paint(MESSY_C[i], 0.85 * (1 - mk_out), 5))
            if k > 0.98 and mk_out < 0.5:
                connector(cv, i, TX - 40, TY[i], MESSY_C[i], 1 - mk_out * 2)

    # clean phase
    hub_k = eo(prog(t, 12.4, 13.4))
    if hub_k > 0:
        k = eo(prog(t, 12.8, 14.0))
        p = skia.Path(); p.moveTo(AI[0] + 120, AI[1]); p.lineTo(HUB[0] - 110, HUB[1])
        d, _ = trimmed(p, k); cv.drawPath(d, paint(MINT, 0.9, 6))
        for i in range(4):
            ki = eo(prog(t, 13.4 + i * 0.25, 14.6 + i * 0.25))
            if ki <= 0: continue
            q = skia.Path(); q.moveTo(HUB[0] + 110, HUB[1])
            q.cubicTo(1200, HUB[1], 1200, TY[i], TX - 60, TY[i])
            d, pm = trimmed(q, ki); cv.drawPath(d, paint(MINT, 0.9, 4))
            if ki > 0.97:
                # identical plug at every tool
                cv.save(); cv.translate(TX - 34, TY[i]); cv.rotate(90)
                icon_plug(cv, -26, -26, 52, MINT, eo(prog(t, 14.6 + i * 0.25, 15.2 + i * 0.25)))
                cv.restore()
            # two-way pulses
            if t > 15.5:
                L = pm.getLength()
                for j in range(2):
                    ph = ((t - 15.5) * 0.45 + j * 0.5 + i * 0.13) % 1.0
                    outbound = t < 18.5 or (i + j) % 2 == 0
                    dd = ph * L if outbound else (1 - ph) * L
                    pos, _ = pm.getPosTan(dd)
                    c = MINT if outbound else TXT
                    glow(cv, pos.x(), pos.y(), 26, c, 0.9)
                    circle(cv, pos.x(), pos.y(), 7, c, 1)
        with materialize(cv, hub_k, *HUB):
            glow(cv, HUB[0], HUB[1], 240, MINT, 0.4 * hub_k)
            material(cv, HUB[0] - 110, HUB[1] - 60, 220, 120, 60, hub_k, 0xFF173A31, alpha(MINT, 0.9))
            text(cv, "MCP", HUB[0], HUB[1] + 16, "disp", 52, MINT, hub_k, "c")

    if eo(prog(t, 3.0, 3.8)) > 0:
        node_ai(cv, eo(prog(t, 3.0, 3.8)))
    for i in range(4):
        k = eo(prog(t, 3.2 + i * 0.1, 4.0 + i * 0.1))
        lit = eo(prog(t, 14.6 + i * 0.25, 15.2 + i * 0.25))
        if k > 0: node_tool(cv, i, k, lit)
    cv.restore()
    if push > 0:
        cv.drawRect(skia.Rect.MakeXYWH(0, 0, W, H), paint(BG, 0.85 * push))

    caption(cv, "Before: a custom connection for every tool", t, 4.2, 10.8)
    caption(cv, "MCP: one standard plug, any tool", t, 13.6, 18.2)
    caption(cv, "Two-way: it reads, and can write back", t, 18.6, 21.8)

    k1 = eo(prog(t, 23.0, 24.0)); k2 = eo(prog(t, 23.9, 24.9))
    if k1 > 0:
        text(cv, "One plug.", W / 2, 520 + (1 - k1) * 30, "disp", 140, TXT, k1, "c")
    if k2 > 0:
        text(cv, "Every tool.", W / 2, 690 + (1 - k2) * 30, "disp", 140, MINT, k2, "c")

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        for ts in sys.argv[1:]:
            still(draw, float(ts), f"out/v4_{ts}.png")
    else:
        Renderer("out/v4.mp4", DUR).run(draw, {"out/v4_still.png": 17.0})
