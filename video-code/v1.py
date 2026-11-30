from lib import *

DUR = 32
PROMPT = "Design a pricing card for our Pro plan."

def draw(cv, t):
    bg(cv)
    vignette(cv, BLUE, 0.9)

    # --- title
    a = fade(t, 0.2, 1.0, 3.2, 3.8)
    if a > 0:
        k = eo(prog(t, 0.2, 1.2))
        text(cv, "Same AI.", W / 2, 500 + (1 - k) * 30, "disp", 120, TXT, a, "c")
        k2 = eo(prog(t, 0.9, 1.9))
        text(cv, "Same prompt.", W / 2, 650 + (1 - k2) * 30, "disp", 120, TXT2, a * k2, "c")

    # --- prompt bar
    if t > 3.8:
        ka = eo(prog(t, 3.8, 4.6))
        km = eio(prog(t, 9.0, 10.4))
        bw = lerp(1160, 1000, km); bh = lerp(110, 84, km)
        by = lerp(H / 2 - 55, 92, km)
        bx = W / 2 - bw / 2
        shadow(cv, bx, by, bw, bh, bh / 2, ka)
        rrect(cv, bx, by, bw, bh, bh / 2, SURF, ka)
        rrect(cv, bx, by, bw, bh, bh / 2, LINE, ka, 2)
        fs = lerp(40, 32, km)
        n = int(len(PROMPT) * prog(t, 4.6, 7.6))
        s = PROMPT[:n]
        x0 = bx + 56
        text(cv, s, x0, by + bh / 2 + fs * 0.36, "med", fs, TXT, ka)
        if t < 9 and int(t * 2.2) % 2 == 0:
            cx = x0 + tw(s, "med", fs) + 6
            line(cv, cx, by + bh / 2 - fs * 0.55, cx, by + bh / 2 + fs * 0.45, BLUE, ka, 3)
        # send dot
        circle(cv, bx + bw - bh / 2, by + bh / 2, bh * 0.32, BLUE, ka * (0.35 + 0.65 * prog(t, 7.6, 8.0)))
        p = skia.Path(); cxs = bx + bw - bh / 2; cys = by + bh / 2; r = bh * 0.14
        p.moveTo(cxs, cys + r); p.lineTo(cxs, cys - r); p.moveTo(cxs - r * 0.8, cys - r * 0.2)
        p.lineTo(cxs, cys - r); p.lineTo(cxs + r * 0.8, cys - r * 0.2)
        cv.drawPath(p, paint(BG, ka, 4))

    if t < 10:
        return

    end_dim = 1.0
    # --- panels
    for i, (px, lab) in enumerate([(160, "A"), (1000, "B")]):
        k = eo(prog(t, 10 + i * 0.25, 11 + i * 0.25))
        py = 240 + (1 - k) * 40
        rrect(cv, px, py, 760, 640, 36, BG2, k)
        rrect(cv, px, py, 760, 640, 36, LINE, k, 2)
        rrect(cv, px + 32, py + 30, 64, 52, 26, SURF2, k)
        text(cv, lab, px + 64, py + 66, "sb", 30, TXT, k, "c")

    # --- A: generic card
    gx, gy, gw, gh = 340, 330, 400, 480
    ka = fade(t, 10.6, 11.4) * end_dim
    if ka > 0:
        rrect(cv, gx, gy, gw, gh, 6, 0xFFFFFFFF, ka)
        rrect(cv, gx, gy, gw, gh, 6, 0xFFD9D9DE, ka, 1.5)
        els = [
            (11.6, lambda a: text(cv, "Pro Plan", gx + 34, gy + 70, "reg", 38, 0xFF222222, a)),
            (12.1, lambda a: text(cv, "$29/month", gx + 34, gy + 130, "reg", 30, 0xFF555555, a)),
            (12.5, lambda a: [text(cv, "•  Feature " + str(j + 1), gx + 40, gy + 200 + j * 46, "reg", 26, 0xFF333333, a) for j in range(4)]),
            (13.2, lambda a: (rrect(cv, gx + 34, gy + 390, 220, 60, 4, 0xFF2563EB, a),
                              text(cv, "Get Started", gx + 144, gy + 429, "reg", 24, 0xFFFFFFFF, a, "c"))),
        ]
        for t0, fn in els:
            v = fade(t, t0, t0 + 0.5) * ka
            if v > 0: fn(v)

    # --- B: on-brand card
    bx, by_, bw, bh = 1060, 314, 400, 512
    kb = fade(t, 13.8, 14.6) * end_dim
    if kb > 0:
        glow(cv, bx + bw / 2, by_ + 40, 380, BLUE, 0.35 * kb)
        material(cv, bx, by_, bw, bh, 28, kb, SURF, alpha(BLUE, 0.35))
        els = [
            (14.8, lambda a: text(cv, "PRO", bx + 40, by_ + 66, "sb", 22, BLUE, a, track=4)),
            (15.2, lambda a: text(cv, "For growing teams", bx + 40, by_ + 116, "dispsb", 36, TXT, a)),
            (15.6, lambda a: (text(cv, "$29", bx + 40, by_ + 210, "disp", 76, TXT, a),
                              text(cv, "/ month", bx + 40 + tw("$29", "disp", 76) + 14, by_ + 210, "med", 26, TXT2, a))),
            (16.0, lambda a: [check_row(cv, bx + 40, by_ + 268 + j * 50, s, a) for j, s in enumerate(
                ["Unlimited projects", "Shared design library", "Priority support"])]),
            (16.6, lambda a: (rrect(cv, bx + 40, by_ + 420, bw - 80, 64, 32, BLUE, a),
                              text(cv, "Start free trial", bx + bw / 2, by_ + 461, "sb", 26, 0xFFFFFFFF, a, "c"))),
        ]
        for t0, fn in els:
            v = fade(t, t0, t0 + 0.5) * kb
            if v > 0: fn(v)
        # token chips
        chips = ["color.brand.primary", "type.display", "radius.xl \u00b7 28", "tone: warm, direct"]
        for j, cs in enumerate(chips):
            v = fade(t, 18.2 + j * 0.45, 18.8 + j * 0.45)
            if v > 0:
                cy = 420 + j * 96
                x = 1488 + (1 - eo(prog(t, 18.2 + j * 0.45, 18.9 + j * 0.45))) * 20
                w = tw(cs, "mono", 19) + 32
                line(cv, bx + bw + 2, cy, x, cy, BLUE, v * 0.5, 1.5)
                rrect(cv, x, cy - 20, w, 42, 21, BLUE_T, v * 0.95)
                rrect(cv, x, cy - 20, w, 42, 21, BLUE, v * 0.35, 1.5)
                text(cv, cs, x + 16, cy + 7, "mono", 19, BLUE, v)

    od = eio(prog(t, 24.5, 25.5))
    if od > 0:
        cv.drawRect(skia.Rect.MakeXYWH(0, 220, W, 680), paint(BG, 0.62 * od))

    # --- question
    q = eo(prog(t, 25.2, 26.2))
    if q > 0:
        text(cv, "What changed?", W / 2, 1000 + (1 - q) * 24, "disp", 72, TXT, q, "c")

def check_row(cv, x, y, s, a):
    circle(cv, x + 14, y - 9, 14, MINT, a * 0.18)
    p = skia.Path(); p.moveTo(x + 7, y - 9); p.lineTo(x + 12, y - 4); p.lineTo(x + 21, y - 15)
    cv.drawPath(p, paint(MINT, a, 3))
    text(cv, s, x + 42, y, "reg", 24, TXT, a)

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        for ts in sys.argv[1:]:
            still(draw, float(ts), f"out/v1_{ts}.png")
    else:
        Renderer("out/v1.mp4", DUR).run(draw, {"out/v1_still.png": 31.0})
