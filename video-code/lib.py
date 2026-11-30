"""Shared drawing kit for the AI Pod explainer videos (light, clean, minimal look)."""
import math, os, subprocess, sys
import numpy as np
import skia

W, H, FPS = 1920, 1080, 30

# Palette (light mode: white canvas, hairline cards, soft tinted depth)
BG = 0xFFFFFFFF      # canvas
BG2 = 0xFFF7F7F8     # inset panel
SURF = 0xFFFFFFFF    # card
SURF2 = 0xFFF1F1F3   # chip / bubble
LINE = 0xFFE7E7EA    # hairline
TXT = 0xFF111113
TXT2 = 0xFF6E6E73
TXT3 = 0xFFA1A1A6
BLUE = 0xFF1F6FEB    # Brief (.md)
AMBER = 0xFFEE6A1B   # Playbook (Skill)
MINT = 0xFF0E9F77    # Badge (MCP)
RED = 0xFFE5484D
PINK = 0xFFF4A3C8    # mesh only
SUN = 0xFFFFC53D     # mesh only
BLUE_T = 0xFFEAF2FF  # soft tints for filled surfaces
AMBER_T = 0xFFFFF1E8
MINT_T = 0xFFE6F6F0
INK = 0xFF111113     # solid dark chip (badge)

FFMPEG = "ffmpeg"
try:
    import shutil
    if not shutil.which("ffmpeg"):
        import imageio_ffmpeg
        FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
except Exception:
    pass

HERE = os.path.dirname(os.path.abspath(__file__))
F = os.path.join(HERE, "fonts") + os.sep
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)
os.chdir(HERE)  # so "out/..." paths work from anywhere
_tf = {}
def tf(name):
    if name not in _tf:
        path = {
            "disp": F + "InterDisplay-Bold.otf",
            "dispsb": F + "InterDisplay-SemiBold.otf",
            "reg": F + "Inter-Regular.otf",
            "med": F + "Inter-Medium.otf",
            "sb": F + "Inter-SemiBold.otf",
            "bold": F + "Inter-Bold.otf",
            "mono": F + "DejaVuSansMono.ttf",
            "monob": F + "DejaVuSansMono-Bold.ttf",
        }[name]
        _tf[name] = skia.Typeface.MakeFromFile(path)
    return _tf[name]

def font(name, size):
    f = skia.Font(tf(name), size)
    f.setSubpixel(True)
    f.setEdging(skia.Font.Edging.kAntiAlias)
    return f

# ---------- easing / timing
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))

def prog(t, a, b):
    if b <= a:
        return 1.0 if t >= a else 0.0
    return clamp((t - a) / (b - a))

_K = 7.0
_S1 = 1 - (1 + _K) * math.exp(-_K)
def eo(x):  # critically damped spring (damping 1.0), normalised to land at x=1
    x = clamp(x); return (1 - (1 + _K * x) * math.exp(-_K * x)) / _S1

def spring_b(x, zeta=0.8):  # under-damped spring (damping 0.8) for momentum moments
    x = clamp(x); w = 9.0; wd = w * math.sqrt(1 - zeta ** 2)
    v = 1 - math.exp(-zeta * w * x) * (math.cos(wd * x) + zeta * w / wd * math.sin(wd * x))
    return v if x < 1 else 1.0

def eio(x):  # ease in-out cubic
    x = clamp(x)
    return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2

def eback(x):  # ease out back (gentle overshoot)
    x = clamp(x); c1 = 1.4; c3 = c1 + 1
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2

def lerp(a, b, k):
    return a + (b - a) * k

def fade(t, a, b, c=None, d=None):
    """fade in over a..b, optionally out over c..d"""
    v = eo(prog(t, a, b))
    if c is not None:
        v *= 1 - eio(prog(t, c, d))
    return v

def mix(c1, c2, k):
    a1, r1, g1, b1 = (c1 >> 24) & 255, (c1 >> 16) & 255, (c1 >> 8) & 255, c1 & 255
    a2, r2, g2, b2 = (c2 >> 24) & 255, (c2 >> 16) & 255, (c2 >> 8) & 255, c2 & 255
    return (int(lerp(a1, a2, k)) << 24) | (int(lerp(r1, r2, k)) << 16) | (int(lerp(g1, g2, k)) << 8) | int(lerp(b1, b2, k))

def alpha(c, a):
    a = clamp(a)
    return (int(((c >> 24) & 255) * a) << 24) | (c & 0xFFFFFF)

# ---------- primitives
def paint(c, a=1.0, stroke=None, aa=True):
    p = skia.Paint(AntiAlias=aa, Color=alpha(c, a))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(stroke)
        p.setStrokeCap(skia.Paint.kRound_Cap)
        p.setStrokeJoin(skia.Paint.kRound_Join)
    return p

def rrect(cv, x, y, w, h, r, c, a=1.0, stroke=None):
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y, w, h), r, r), paint(c, a, stroke))

def shadow(cv, x, y, w, h, r, a=1.0, blur=40, dy=20):
    # two layers, cool-tinted and low opacity: a tight contact shadow + a wide ambient one
    for op, bl, oy in ((0.05, blur * 0.25, dy * 0.15), (0.07, blur, dy)):
        p = skia.Paint(AntiAlias=True, Color=alpha(0xFF1A2440, op * a))
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, max(bl, 1) / 2))
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x, y + oy, w, h), r, r), p)

def glow(cv, cx, cy, rad, c, a=1.0):
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeRadial(
        (cx, cy), rad, [alpha(c, 0.22 * a), alpha(c, 0)], None))
    cv.drawCircle(cx, cy, rad, p)

def circle(cv, cx, cy, r, c, a=1.0, stroke=None):
    cv.drawCircle(cx, cy, r, paint(c, a, stroke))

def line(cv, x1, y1, x2, y2, c, a=1.0, w=3):
    cv.drawLine(x1, y1, x2, y2, paint(c, a, w))

def text(cv, s, x, y, fname, size, c, a=1.0, align="l", track=0.0):
    """y = baseline. align l|c|r"""
    if a <= 0 or not s:
        return 0
    f = font(fname, size)
    if not track and fname in ("disp", "dispsb") and size >= 56:
        track = -0.02 * size
    if track:
        # manual tracking
        widths = [f.measureText(ch) + track for ch in s]
        tw = sum(widths) - track
        if align == "c": x -= tw / 2
        elif align == "r": x -= tw
        p = paint(c, a)
        for ch, wd in zip(s, widths):
            cv.drawString(ch, x, y, f, p); x += wd
        return tw
    tw = f.measureText(s)
    if align == "c": x -= tw / 2
    elif align == "r": x -= tw
    cv.drawString(s, x, y, f, paint(c, a))
    return tw

def tw(s, fname, size):
    return font(fname, size).measureText(s)

def text_rise(cv, s, x, y, fname, size, c, t, t0, dur=0.7, rise=28, align="l", t_out=None):
    k = eo(prog(t, t0, t0 + dur))
    a = k
    if t_out is not None:
        a *= 1 - eio(prog(t, t_out, t_out + 0.5))
    text(cv, s, x, y + (1 - k) * rise, fname, size, c, a, align)

def bg(cv, c=BG):
    cv.clear(c)

def vignette(cv, c=BLUE, a=0.6, cx=W / 2, cy=H * 0.45, rad=1100):
    """Soft pastel mesh tucked into the corners, the light-mode take on the reference's gradients."""
    mesh(cv, a, c)

_GRAIN = None
def _grain():
    global _GRAIN
    if _GRAIN is None:
        rng = np.random.default_rng(7)
        n = rng.integers(0, 255, (H, W), dtype=np.uint8)
        arr = np.zeros((H, W, 4), np.uint8)
        arr[..., 0] = n; arr[..., 1] = n; arr[..., 2] = n; arr[..., 3] = 255
        _GRAIN = skia.Image.fromarray(arr, colorType=skia.kRGBA_8888_ColorType)
    return _GRAIN

def mesh(cv, a=1.0, c=BLUE, full=False):
    """Layered radial blobs (accent + pink + sun) with film grain. full=True = hero wash."""
    if a <= 0: return
    if full:
        blobs = [(W * 0.18, H * 1.05, 900, c, 0.9), (W * 0.62, H * 0.15, 760, PINK, 0.8),
                 (W * 0.95, H * -0.05, 620, SUN, 0.7), (W * 0.9, H * 0.9, 700, c, 0.5)]
    else:
        blobs = [(W * 1.02, H * -0.08, 620, c, 0.55), (W * 0.84, H * -0.12, 520, PINK, 0.45),
                 (W * -0.04, H * 1.1, 640, c, 0.35)]
    for x, y, r, col, k in blobs:
        p = skia.Paint(AntiAlias=True)
        p.setShader(skia.GradientShader.MakeRadial((x, y), r, [alpha(col, 0.42 * k * a), alpha(col, 0)], None))
        cv.drawCircle(x, y, r, p)
    p = skia.Paint(Alphaf=0.035 * a)
    p.setBlendMode(skia.BlendMode.kMultiply)
    cv.drawImage(_grain(), 0, 0, skia.SamplingOptions(), p)

# ---------- topic icons (drawn in a 100x100 box, origin top-left)
def icon_doc(cv, x, y, s, c, a=1.0):
    cv.save(); cv.translate(x, y); cv.scale(s / 100, s / 100)
    p = skia.Path()
    p.moveTo(22, 8); p.lineTo(62, 8); p.lineTo(82, 28); p.lineTo(82, 86)
    p.quadTo(82, 92, 76, 92); p.lineTo(24, 92); p.quadTo(18, 92, 18, 86)
    p.lineTo(18, 14); p.quadTo(18, 8, 22, 8); p.close()
    cv.drawPath(p, paint(c, a * 0.10))
    cv.drawPath(p, paint(c, a, 5))
    fold = skia.Path(); fold.moveTo(62, 8); fold.lineTo(62, 28); fold.lineTo(82, 28)
    cv.drawPath(fold, paint(c, a, 5))
    for i, ln in enumerate([34, 44, 30]):
        line(cv, 30, 48 + i * 13, 30 + ln, 48 + i * 13, c, a, 5)
    # hash mark
    cv.restore()

def icon_book(cv, x, y, s, c, a=1.0):
    cv.save(); cv.translate(x, y); cv.scale(s / 100, s / 100)
    p = skia.Path()
    p.moveTo(50, 22); p.quadTo(34, 12, 12, 14); p.lineTo(12, 80); p.quadTo(34, 78, 50, 88)
    p.quadTo(66, 78, 88, 80); p.lineTo(88, 14); p.quadTo(66, 12, 50, 22); p.close()
    cv.drawPath(p, paint(c, a * 0.10))
    cv.drawPath(p, paint(c, a, 5))
    line(cv, 50, 22, 50, 88, c, a, 5)
    for i in range(3):
        line(cv, 22, 34 + i * 12, 40, 36 + i * 12, c, a * 0.8, 4)
        line(cv, 60, 36 + i * 12, 78, 34 + i * 12, c, a * 0.8, 4)
    cv.restore()

def icon_plug(cv, x, y, s, c, a=1.0):
    cv.save(); cv.translate(x, y); cv.scale(s / 100, s / 100)
    # prongs
    line(cv, 38, 8, 38, 26, c, a, 6); line(cv, 62, 8, 62, 26, c, a, 6)
    body = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(24, 26, 52, 34), 10, 10)
    cv.drawRRect(body, paint(c, a * 0.10)); cv.drawRRect(body, paint(c, a, 5))
    p = skia.Path(); p.moveTo(50, 60); p.lineTo(50, 72); p.quadTo(50, 90, 70, 90); p.lineTo(88, 90)
    cv.drawPath(p, paint(c, a, 5))
    cv.restore()

ICONS = {"doc": (icon_doc, BLUE), "book": (icon_book, AMBER), "plug": (icon_plug, MINT)}

def topic_icon(cv, kind, cx, cy, size, a=1.0, tile=True, glow_a=0.0):
    fn, c = ICONS[kind]
    if glow_a > 0:
        glow(cv, cx, cy, size * 1.4, c, glow_a)
    if tile:
        ts = size * 1.5
        shadow(cv, cx - ts / 2, cy - ts / 2, ts, ts, ts * 0.26, a, 36, 14)
        rrect(cv, cx - ts / 2, cy - ts / 2, ts, ts, ts * 0.26, SURF, a)
        rrect(cv, cx - ts / 2, cy - ts / 2, ts, ts, ts * 0.26, mix(LINE, c, 0.25), a, 1.5)
    fn(cv, cx - size / 2, cy - size / 2, size, c, a)

# ---------- caption pill at bottom
def caption(cv, s, t, t0, t1, y=960):
    a = fade(t, t0, t0 + 0.5, t1 - 0.4, t1)
    if a <= 0: return
    f = font("med", 34); w = f.measureText(s) + 64
    shadow(cv, W / 2 - w / 2, y - 50, w, 72, 36, a, 30, 10)
    rrect(cv, W / 2 - w / 2, y - 50, w, 72, 36, SURF, a * 0.96)
    rrect(cv, W / 2 - w / 2, y - 50, w, 72, 36, LINE, a, 1.5)
    text(cv, s, W / 2, y - 3, "med", 34, TXT, a, "c")

# ---------- intern figure (abstract)
def figure(cv, cx, cy, s, a=1.0, badge="Intern", badge_c=TXT2, flip=0.0):
    """cx,cy = centre of torso. s = scale (1 ~ 300px tall)"""
    cv.save(); cv.translate(cx, cy); cv.scale(s, s)
    # body
    body = skia.Path()
    body.moveTo(-110, 150); body.quadTo(-110, 10, 0, 10); body.quadTo(110, 10, 110, 150); body.close()
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeLinear([(0, 10), (0, 150)], [alpha(0xFFD5D8E0, a), alpha(0xFFEDEEF2, a)]))
    cv.drawPath(body, p)
    # head
    p2 = skia.Paint(AntiAlias=True)
    p2.setShader(skia.GradientShader.MakeLinear([(0, -110), (0, -10)], [alpha(0xFFE2E4EA, a), alpha(0xFFC9CDD6, a)]))
    cv.drawCircle(0, -55, 52, p2)
    # lanyard
    line(cv, -34, 18, 0, 70, TXT3, a, 3); line(cv, 34, 18, 0, 70, TXT3, a, 3)
    # badge (flip = 0..1 scaleY flip)
    k = abs(math.cos(flip * math.pi))
    label = badge if flip < 0.5 else badge  # caller swaps label
    cv.save(); cv.translate(0, 98); cv.scale(1, max(k, 0.02))
    hi = badge_c != TXT2
    if not hi:
        rrect(cv, -80, -24, 160, 50, 25, SURF, a); rrect(cv, -80, -24, 160, 50, 25, LINE, a, 1.5)
    else:
        rrect(cv, -80, -24, 160, 50, 25, INK, a)
    text(cv, label, 0, 9, "sb", 22, BG if hi else TXT, a, "c")
    cv.restore()
    cv.restore()

# ---------- rendering
class Renderer:
    def __init__(self, out, dur):
        self.out, self.dur = out, dur
        self.tmp = out[:-4] + ".part.mp4"
        self.surface = skia.Surface(W, H)

    def run(self, draw, stills=()):
        n = int(round(self.dur * FPS))
        cmd = [FFMPEG, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba",
               "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
               "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
               "-movflags", "+faststart", self.tmp]
        pr = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        stills = dict(stills)
        for i in range(n):
            t = i / FPS
            with self.surface as cv:
                draw(cv, t)
            img = self.surface.makeImageSnapshot()
            arr = img.toarray(colorType=skia.kRGBA_8888_ColorType)
            pr.stdin.write(arr.tobytes())
            for name, ts in list(stills.items()):
                if abs(t - ts) < 0.5 / FPS:
                    img.save(name, skia.kPNG); stills.pop(name)
        pr.stdin.close(); rc = pr.wait()
        if rc == 0:
            os.replace(self.tmp, self.out)
        else:
            sys.exit("ffmpeg failed")

def still(draw, t, path):
    s = skia.Surface(W, H)
    with s as cv:
        draw(cv, t)
    s.makeImageSnapshot().save(path, skia.kPNG)


def material(cv, x, y, w, h, r, a=1.0, tint=SURF, edge=None):
    """Light material card: soft tinted shadow, white fill, 1.5px hairline."""
    shadow(cv, x, y, w, h, r, a, 56, 22)
    rrect(cv, x, y, w, h, r, tint, a)
    rrect(cv, x, y, w, h, r, edge if edge else LINE, a, 1.5)

class materialize:
    """Context manager: scale (0.96->1) + blur (12->0) about a centre while arriving."""
    def __init__(self, cv, k, cx, cy):
        self.cv, self.k, self.cx, self.cy = cv, clamp(k), cx, cy
    def __enter__(self):
        cv, k = self.cv, self.k
        cv.save()
        if k < 1:
            p = skia.Paint()
            b = 12 * (1 - k)
            if b > 0.3:
                p.setImageFilter(skia.ImageFilters.Blur(b, b))
            cv.saveLayer(None, p)
            s = 0.96 + 0.04 * k
            cv.translate(self.cx, self.cy); cv.scale(s, s); cv.translate(-self.cx, -self.cy)
        else:
            cv.save()
        return cv
    def __exit__(self, *a):
        self.cv.restore(); self.cv.restore()
