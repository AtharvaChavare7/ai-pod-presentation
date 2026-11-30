from lib import *

DUR = 32
ASK = "Build this frame with our DESIGN.md, then run the accessibility skill."
STEPS = [("plug", MINT, "Reading the frame via Figma MCP", "12 layers · 6 tokens · 2 components", 8.6),
         ("doc", BLUE, "Applying DESIGN.md", "Brand colour, type scale, 8px spacing", 12.2),
         ("book", AMBER, "Running the accessibility skill", "2 issues found, both fixed", 15.8)]
WX, WY, WW, WH = 110, 100, 1700, 840
LP = (150, 190, 760, 710)   # left pane
RX = 950                     # chat column

def wrap(s, fname, size, maxw):
    out, cur = [], ""
    for w in s.split():
        t = (cur + " " + w).strip()
        if tw(t, fname, size) > maxw and cur:
            out.append(cur); cur = w
        else:
            cur = t
    out.append(cur); return out

def frame(cv, t, a):
    x, y, w, h = LP
    rrect(cv, x, y, w, h, 20, 0xFFF3F3F5, a)
    # canvas dots
    for gx in range(x + 30, x + w, 40):
        for gy in range(y + 30, y + h, 40):
            circle(cv, gx, gy, 1.6, 0xFFD6D6DB, a)
    text(cv, "Checkout / Payment card", x + 40, y + 56, "med", 24, TXT2, a)
    cx, cy, cw, ch = x + 150, y + 100, 460, 570
    fixed = eo(prog(t, 18.0, 18.8))
    shadow(cv, cx, cy, cw, ch, 20, a * 0.6, 30, 10)
    rrect(cv, cx, cy, cw, ch, lerp(8, 24, eo(prog(t, 13.6, 14.4))), 0xFFFFFFFF, a)
    text(cv, "Payment", cx + 36, cy + 70, "disp", 44, 0xFF1D1D1F, a)
    for j, lab in enumerate(["Card number", "Expiry"]):
        fy = cy + 120 + j * 120
        text(cv, lab, cx + 36, fy + 10, "med", 24, 0xFF6E6E76, a)
        rrect(cv, cx + 36, fy + 26, cw - 72, 60, 12, 0xFFFFFFFF, a)
        rrect(cv, cx + 36, fy + 26, cw - 72, 60, 12, 0xFFD2D2D7, a, 1.5)
    # pay button: low contrast -> fixed
    by = cy + 400; bh = lerp(48, 64, fixed)
    rrect(cv, cx + 36, by, cw - 72, bh, bh / 2, mix(0xFF9DC4F0, 0xFF0A6CDB, fixed), a)
    text(cv, "Pay $48.00", cx + cw / 2, by + bh / 2 + 9, "sb", 26, mix(0xFFE8F1FB, 0xFFFFFFFF, fixed), a, "c")
    # MCP layer scan
    sk = fade(t, 9.0, 9.5, 11.8, 12.4)
    if sk > 0:
        boxes = [(cx, cy, cw, ch), (cx + 36, cy + 30, 220, 56), (cx + 36, cy + 146, cw - 72, 60),
                 (cx + 36, cy + 266, cw - 72, 60), (cx + 36, by, cw - 72, bh)]
        for j, (bx, byy, bw, bhh) in enumerate(boxes):
            v = sk * eo(prog(t, 9.0 + j * 0.25, 9.5 + j * 0.25))
            rrect(cv, bx - 4, byy - 4, bw + 8, bhh + 8, 10, MINT, v, 2)
    # a11y issues
    ik = fade(t, 16.4, 16.9)
    if ik > 0:
        bad = 1 - fixed
        c = mix(RED, MINT, fixed)
        rrect(cv, cx + 28, by - 8, cw - 56, bh + 16, (bh + 16) / 2, c, ik, 3)
        lab = "Contrast 1.9:1" if fixed < 0.5 else "Contrast 5.1:1 ✓"
        w = tw(lab, "sb", 22) + 30
        rrect(cv, cx + cw - w + 10, by - 52, w, 40, 20, c, ik)
        text(cv, lab, cx + cw - w / 2 + 10, by - 24, "sb", 22, 0xFFFFFFFF, ik, "c")
        lab2 = "Target 48px" if fixed < 0.5 else "Target 64px ✓"
        w2 = tw(lab2, "sb", 22) + 30
        rrect(cv, cx + 36, by + bh + 20, w2, 40, 20, c, ik)
        text(cv, lab2, cx + 36 + w2 / 2, by + bh + 48, "sb", 22, 0xFFFFFFFF, ik, "c")

def draw(cv, t):
    bg(cv); vignette(cv, BLUE, 0.8)
    fin = 1 - eio(prog(t, 25.0, 26.0))
    wk = eo(prog(t, 0.3, 1.3))
    if fin > 0:
        cv.save(); s_ = 1 - 0.05 * (1 - fin)
        cv.translate(W / 2, H / 2); cv.scale(s_, s_); cv.translate(-W / 2, -H / 2)
        with materialize(cv, wk, W / 2, H / 2):
            material(cv, WX, WY, WW, WH, 28, wk * fin, SURF)
            for j, c in enumerate([0xFFFF5F57, 0xFFFEBC2E, 0xFF28C840]):
                circle(cv, WX + 36 + j * 28, WY + 34, 8, c, wk * fin * 0.8)
            text(cv, "Sample workflow", WX + WW - 40, WY + 44, "med", 24, TXT3, wk * fin, "r")
            frame(cv, t, wk * fin)
            # chat
            ak = eo(prog(t, 1.6, 2.4)) * fin
            if ak > 0:
                n = int(len(ASK) * prog(t, 2.4, 6.4))
                lines = wrap(ASK, "med", 32, 680)
                shown, left = [], n
                for ln in lines:
                    shown.append(ln[:max(0, left)]); left -= len(ln) + 1
                bh = 44 + len(lines) * 44
                rrect(cv, RX + 40, 200, 760, bh, 28, SURF2, ak)
                for j, ln in enumerate(shown):
                    text(cv, ln, RX + 76, 254 + j * 44, "med", 32, TXT, ak)
            for j, (kind, c, title, sub, t0) in enumerate(STEPS):
                k = eo(prog(t, t0, t0 + 0.6)) * fin
                if k <= 0: continue
                y = 400 + j * 130 + (1 - k) * 16
                done = prog(t, t0 + 2.6, t0 + 3.0)
                topic_icon(cv, kind, RX + 82, y + 30, 44, k, glow_a=0.5 * k * (1 - done * 0.6))
                text(cv, title, RX + 150, y + 22, "sb", 32, TXT, k)
                sk = eo(prog(t, t0 + 1.2, t0 + 1.8)) * fin
                text(cv, sub, RX + 150, y + 64, "reg", 28, c, sk)
                if done < 1:
                    # spinner
                    for d in range(8):
                        ang = t * 6 + d * math.pi / 4
                        circle(cv, RX + 760 + math.cos(ang) * 14, y + 30 + math.sin(ang) * 14, 3,
                               TXT2, k * (1 - done) * (d + 1) / 8)
                if done > 0:
                    circle(cv, RX + 760, y + 30, 18, MINT_T, done * fin)
                    p = skia.Path(); p.moveTo(RX + 751, y + 30); p.lineTo(RX + 758, y + 37); p.lineTo(RX + 770, y + 23)
                    cv.drawPath(p, paint(MINT, done * fin, 4))
            dk = eo(prog(t, 20.0, 20.8)) * fin
            if dk > 0:
                rrect(cv, RX + 40, 800, 760, 84, 20, MINT_T, dk)
                text(cv, "Done: Payment card built, 2 fixes applied", RX + 72, 853, "sb", 30, MINT, dk)
        cv.restore()

    k1 = eo(prog(t, 26.0, 27.0)); k2 = eo(prog(t, 26.9, 27.9))
    if k1 > 0:
        text(cv, "Brief. Playbook. Badge.", W / 2, 520 + (1 - k1) * 30, "disp", 120, TXT, k1, "c")
    if k2 > 0:
        text(cv, "Working together.", W / 2, 680 + (1 - k2) * 30, "disp", 120, BLUE, k2, "c")

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        for ts in sys.argv[1:]:
            still(draw, float(ts), f"out/v6_{ts}.png")
    else:
        Renderer("out/v6.mp4", DUR).run(draw, {"out/v6_still.png": 22.0})
