from lib import *

DUR = 29
BOOKS = ["Design critique", "UX copy", "Accessibility", "Handoff spec", "Research synthesis", "Component naming"]
PICK = 2
BW, BH, GAP = 150, 430, 26
SX = (W - (6 * BW + 5 * GAP)) / 2
SY = 380
REQ = "Review this checkout screen for accessibility."

def spine(cv, i, x, y, a, hi=0.0, label_a=1.0):
    shadow(cv, x, y, BW, BH, 18, a * 0.6, 30, 12)
    rrect(cv, x, y, BW, BH, 18, mix(SURF, AMBER_T, hi), a)
    rrect(cv, x, y, BW, BH, 18, mix(LINE, AMBER, hi), a, 2 + 2 * hi)
    icon_book(cv, x + BW / 2 - 28, y + 26, 56, mix(TXT3, AMBER, max(hi, 0.35)), a)
    line(cv, x + 26, y + 106, x + BW - 26, y + 106, LINE, a, 2)
    cv.save(); cv.translate(x + BW / 2 + 11, y + BH - 34); cv.rotate(-90)
    text(cv, BOOKS[i], 0, 0, "sb", 30, mix(TXT2, TXT, hi), a * label_a)
    cv.restore()

def draw(cv, t):
    bg(cv); vignette(cv, AMBER, 0.8)

    a = fade(t, 0.2, 0.9, 2.3, 2.9)
    if a > 0:
        k = eo(prog(t, 0.2, 1.1))
        text(cv, "How AI picks a skill", W / 2, 570 + (1 - k) * 30, "disp", 110, TXT, a, "c")
    if t < 2.7:
        return

    fin = 1 - eio(prog(t, 20.5, 21.5))
    # request bubble
    k = eo(prog(t, 2.8, 3.6)) * fin
    if k > 0:
        n = int(len(REQ) * prog(t, 3.6, 6.0))
        bw_ = tw(REQ, "med", 38) + 96
        bx = W / 2 - bw_ / 2; by = 150 + (1 - k) * 20
        shadow(cv, bx, by, bw_, 92, 46, k, 30, 10)
        rrect(cv, bx, by, bw_, 92, 46, SURF, k)
        rrect(cv, bx, by, bw_, 92, 46, LINE, k, 1.5)
        text(cv, REQ[:n], bx + 48, by + 59, "med", 38, TXT, k)

    open_k = eio(prog(t, 11.2, 13.2))
    others = (1 - 0.8 * eio(prog(t, 10.2, 11.2))) * fin
    shelf_a = eo(prog(t, 3.0, 4.0))
    line(cv, SX - 60, SY + BH + 8, SX + 6 * BW + 5 * GAP + 60, SY + BH + 8, LINE, shelf_a * others, 4)

    scan = prog(t, 6.6, 9.8) * 6.3 - 0.3
    push = eio(prog(t, 10.6, 12.2))  # dim + push back the shelf while the skill opens
    cv.save(); s_ = 1 - 0.06 * push
    cv.translate(W / 2, SY + BH / 2); cv.scale(s_, s_); cv.translate(-W / 2, -(SY + BH / 2))
    for i in range(6):
        x = SX + i * (BW + GAP)
        ki = eo(prog(t, 3.2 + i * 0.12, 4.0 + i * 0.12))
        if ki <= 0: continue
        y = SY + (1 - ki) * 40
        hi = 0.0
        if 6.4 < t < 10.2:
            hi = clamp(1 - abs(scan - i - 0.5) * 1.4) * 0.6
        if i == PICK:
            if t >= 9.8:
                hi = eo(prog(t, 9.8, 10.4))
            if open_k > 0:
                continue
            spine(cv, i, x, y, ki * fin, hi)
        else:
            spine(cv, i, x, y, ki * others, hi)
    cv.restore()
    # scan beam
    if 6.4 < t < 10.0:
        bx = SX + scan * (BW + GAP) - GAP / 2
        p = skia.Paint(AntiAlias=True)
        p.setShader(skia.GradientShader.MakeLinear([(bx - 60, 0), (bx + 60, 0)],
                    [alpha(AMBER, 0), alpha(AMBER, 0.16), alpha(AMBER, 0)]))
        cv.drawRect(skia.Rect.MakeXYWH(bx - 60, SY - 30, 120, BH + 60), p)

    # morph picked book into open card
    if open_k > 0:
        sx = SX + PICK * (BW + GAP)
        cx0, cy0, cw0, ch0 = sx, SY, BW, BH
        cx1, cy1, cw1, ch1 = 460, 300, 1000, 560
        x = lerp(cx0, cx1, open_k); y = lerp(cy0, cy1, open_k)
        w = lerp(cw0, cw1, open_k); h = lerp(ch0, ch1, open_k)
        glow(cv, x + w / 2, y + h / 2, 700, AMBER, 0.35 * open_k * fin)
        material(cv, x, y, w, h, 28, fin, mix(AMBER_T, SURF, open_k), alpha(AMBER, 0.45))
        if open_k < 0.4:
            spine(cv, PICK, x, y, fin * (1 - open_k / 0.4), 1.0)
        ka = eo(prog(t, 13.0, 13.8)) * fin
        if ka > 0:
            icon_book(cv, x + 60, y + 52, 72, AMBER, ka)
            text(cv, "SKILL.md", x + 152, y + 82, "sb", 24, AMBER, ka, track=3)
            text(cv, "Accessibility check", x + 152, y + 136, "disp", 52, TXT, ka)
            steps = ["Check text contrast is at least 4.5:1",
                     "Touch targets at least 44 × 44 px",
                     "Every icon button has a label",
                     "Report each issue with a fix"]
            for j, s in enumerate(steps):
                kj = eo(prog(t, 13.8 + j * 0.45, 14.4 + j * 0.45)) * fin
                yy = y + 250 + j * 74 + (1 - kj) * 14
                circle(cv, x + 96, yy - 12, 22, AMBER_T, kj)
                text(cv, str(j + 1), x + 96, yy - 1, "sb", 26, AMBER, kj, "c")
                text(cv, s, x + 140, yy, "reg", 34, TXT, kj)

    caption(cv, "It reads every label first", t, 6.4, 10.4)
    caption(cv, "Then opens only the one it needs", t, 11.0, 16.4)
    caption(cv, "The rest stay closed. No clutter.", t, 16.8, 20.4)

    k1 = eo(prog(t, 21.6, 22.6)); k2 = eo(prog(t, 22.5, 23.5))
    if k1 > 0:
        text(cv, "50 skills.", W / 2, 520 + (1 - k1) * 30, "disp", 140, TXT, k1, "c")
    if k2 > 0:
        text(cv, "Zero confusion.", W / 2, 690 + (1 - k2) * 30, "disp", 140, AMBER, k2, "c")

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        for ts in sys.argv[1:]:
            still(draw, float(ts), f"out/v3_{ts}.png")
    else:
        Renderer("out/v3.mp4", DUR).run(draw, {"out/v3_still.png": 16.0})
