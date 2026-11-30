from lib import *
def surf(w,h):
    return skia.Surface(w,h)
def save(s,p): s.makeImageSnapshot().save(p, skia.kPNG)
# icon tiles
for kind in ("doc","book","plug"):
    s=surf(240,240)
    with s as cv:
        cv.clear(0)
        topic_icon(cv, kind, 120, 116, 120, 1.0)
    save(s,f"out/icon_{kind}.png")
# intern figure (transparent)
s=surf(600,640)
with s as cv:
    cv.clear(0)
    glow(cv,300,330,300,0xFF2A3550,0.6)
    figure(cv,300,380,1.6,1.0,"Intern",TXT2,0)
save(s,"out/figure.png")
# cover art: figure + three floating tiles
s=surf(1000,1000)
with s as cv:
    cv.clear(0)
    glow(cv,500,520,480,0xFF22304A,0.7)
    glow(cv,250,300,220,BLUE,0.35); glow(cv,780,280,220,AMBER,0.3); glow(cv,800,720,220,MINT,0.3)
    figure(cv,500,560,1.9,1.0,"AI",TXT2,0)
    topic_icon(cv,"doc",210,300,90,1.0)
    topic_icon(cv,"book",800,250,90,1.0)
    topic_icon(cv,"plug",820,700,90,1.0)
save(s,"out/cover.png")
