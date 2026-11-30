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
    glow(cv,300,330,300,BLUE,0.5)
    figure(cv,300,380,1.6,1.0,"Intern",TXT2,0)
save(s,"out/figure.png")
# cover art: figure + three floating tiles
s=surf(1000,1000)
with s as cv:
    cv.clear(0)
    glow(cv,250,300,240,BLUE,0.8); glow(cv,780,280,240,AMBER,0.7); glow(cv,800,720,240,MINT,0.7)
    figure(cv,500,560,1.9,1.0,"AI",TXT,0)
    topic_icon(cv,"doc",210,300,90,1.0)
    topic_icon(cv,"book",800,250,90,1.0)
    topic_icon(cv,"plug",820,700,90,1.0)
save(s,"out/cover.png")
