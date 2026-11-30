from lib import *

DUR = 29
LINES = [  # (text, t_start, t_end)
    ("# Pricing card", 3.6, 4.8),
    ("", 4.8, 4.8),
    ("## Brand rules", 6.2, 7.2),
    ("- Primary colour: #5AA9FF", 8.4, 9.9),
    ("- Corner radius: 28px", 10.3, 11.5),
    ("- **Never** use pure black", 12.8, 14.4),
]
LX, RX, PY, PW, PH = 150, 990, 210, 780, 600

def mono_line(cv, s, x, y, a):
    """draw markdown source with syntax markers in blue"""
    f = "mono"; sz = 34; cw = tw("M", f, sz)
    i = 0
    while i < len(s):
        if s.startswith("**", i):
            text(cv, "**", x + i * cw, y, "monob", sz, BLUE, a); i += 2; continue
        if i == 0 and s[0] in "#-":
            j = 0
            while j < len(s) and s[j] in "#-": j += 1
            text(cv, s[:j], x, y, "monob", sz, BLUE, a); i = j; continue
        text(cv, s[i], x + i * cw, y, f, sz, TXT, a); i += 1

def draw(cv, t):
    bg(cv); vignette(cv, 0xFF1B2233, 0.45)

    a = fade(t, 0.2, 0.9, 2.4, 3.0)
    if a > 0:
        k = eo(prog(t, 0.2, 1.1))
        text(cv, "Markdown in 30 seconds", W / 2, 570 + (1 - k) * 30, "disp", 104, TXT, a, "c")

    if t < 2.8:
        return
    dim = 1 - eio(prog(t, 19.5, 20.5))
    for i, (px, lab) in enumerate([(LX, "What you type"), (RX, "What everyone sees")]):
        k = eo(prog(t, 2.8 + i * 0.2, 3.6 + i * 0.2)) * dim
        rrect(cv, px, PY + (1 - k) * 30, PW, PH, 32, BG2 if i == 0 else SURF, k)
        rrect(cv, px, PY + (1 - k) * 30, PW, PH, 32, LINE, k, 2)
        text(cv, lab.upper(), px + 44, PY - 28, "sb", 22, TXT2, k, track=3)
        if i == 0:
            for j, c in enumerate([0xFFFF5F57, 0xFFFEBC2E, 0xFF28C840]):
                circle(cv, px + 44 + j * 30, PY + 40, 8, c, k * 0.8)
            text(cv, "brief.md", px + PW / 2, PY + 50, "med", 24, TXT3, k, "c")

    # editor lines
    for j, (s, t0, t1) in enumerate(LINES):
        if t < t0 or not s: continue
        n = int(len(s) * prog(t, t0, t1))
        y = PY + 140 + j * 62
        mono_line(cv, s[:n], LX + 50, y, dim)
        if t < t1 + 0.6 and int(t * 2.4) % 2 == 0:
            cx = LX + 50 + n * tw("M", "mono", 34) + 2
            line(cv, cx, y - 30, cx, y + 6, BLUE, dim, 3)

    # rendered side
    def appear(t0):
        return eo(prog(t, t0, t0 + 0.6)), (1 - eo(prog(t, t0, t0 + 0.6))) * 18
    x = RX + 56
    k, d = appear(4.9)
    if k > 0: text(cv, "Pricing card", x, PY + 140 + d, "disp", 66, TXT, k * dim)
    k, d = appear(7.3)
    if k > 0: text(cv, "Brand rules", x, PY + 240 + d, "dispsb", 42, TXT, k * dim)
    rows = [(10.0, ["Primary colour: #5AA9FF"]), (11.6, ["Corner radius: 28px"]), (14.5, None)]
    for j, (t0, s) in enumerate(rows):
        k, d = appear(t0)
        if k <= 0: continue
        y = PY + 330 + j * 64 + d
        circle(cv, x + 10, y - 11, 6, TXT2, k * dim)
        if s:
            w = text(cv, s[0].split("#")[0], x + 36, y, "reg", 34, TXT, k * dim)
            if "#" in s[0]:
                rrect(cv, x + 36 + w + 4, y - 26, 30, 30, 8, BLUE, k * dim)
                text(cv, "#5AA9FF", x + 36 + w + 46, y, "reg", 34, TXT, k * dim)
        else:
            w = text(cv, "Never", x + 36, y, "bold", 34, TXT, k * dim)
            text(cv, " use pure black", x + 36 + w, y, "reg", 34, TXT, k * dim)

    caption(cv, "#   makes a heading", t, 4.6, 7.9)
    caption(cv, "-   makes a list item", t, 8.6, 12.4)
    caption(cv, "**   makes it bold", t, 13.0, 16.6)
    caption(cv, "Five symbols. That’s all you need today.", t, 16.9, 19.6)

    # finale
    k1 = eo(prog(t, 20.6, 21.6)); k2 = eo(prog(t, 21.5, 22.5)); k3 = eo(prog(t, 23.0, 24.0))
    if k1 > 0:
        text(cv, "Plain text.", W / 2, 470 + (1 - k1) * 30, "disp", 120, TXT, k1, "c")
    if k2 > 0:
        text(cv, "Real structure.", W / 2, 610 + (1 - k2) * 30, "disp", 120, BLUE, k2, "c")
    if k3 > 0:
        text(cv, "Readable by people. Readable by AI.", W / 2, 740 + (1 - k3) * 20, "med", 40, TXT2, k3, "c")

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        for ts in sys.argv[1:]:
            still(draw, float(ts), f"out/v2_{ts}.png")
    else:
        Renderer("out/v2.mp4", DUR).run(draw, {"out/v2_still.png": 17.5})
