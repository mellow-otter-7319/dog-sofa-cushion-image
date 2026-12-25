#!/usr/bin/env python3
"""One image: a golden retriever, exploded sofa cushion, total innocence.
Pure-stdlib deterministic renderer. 2x supersample -> 1024x1024 PNG
at /output/entry.png (./output/entry.png fallback). No text in picture."""
import math, os, struct, zlib
S=2; W=H=1024*S; buf=bytearray(W*H*3)
def C(h): return bytes.fromhex(h)
INK=C("33241a")
def span(y,x0,x1,c):
    if y<0 or y>=H: return
    x0=max(0,x0); x1=min(W-1,x1)
    if x1<x0: return
    i=(y*W+x0)*3; buf[i:i+(x1-x0+1)*3]=c*(x1-x0+1)
def poly(pts,c):
    p=[(x*S,y*S) for x,y in pts]; ys=[q[1] for q in p]
    y0,y1=max(0,int(min(ys))),min(H-1,int(max(ys))+1); n=len(p)
    for y in range(y0,y1+1):
        yc=y+.5; xs=[]
        for i in range(n):
            x1,yy1=p[i]; x2,yy2=p[(i+1)%n]
            if (yy1<=yc<yy2) or (yy2<=yc<yy1): xs.append(x1+(yc-yy1)*(x2-x1)/(yy2-yy1))
        xs.sort()
        for i in range(0,len(xs)-1,2): span(y,int(math.ceil(xs[i])),int(math.floor(xs[i+1])),c)
def ell(cx,cy,rx,ry,c,rot=0):
    if rot:
        a=math.radians(rot); ca,sa=math.cos(a),math.sin(a)
        poly([(cx+rx*math.cos(t)*ca-ry*math.sin(t)*sa,
               cy+rx*math.cos(t)*sa+ry*math.sin(t)*ca) for t in
              [i*math.pi/24 for i in range(48)]],c); return
    for yy in range(int(cy-ry),int(cy+ry)+1):
        d=(yy+.5-cy)/ry
        if abs(d)>=1: continue
        dx=rx*math.sqrt(1-d*d)
        span(yy*S,int((cx-dx)*S),int((cx+dx)*S),c)
        span(yy*S+1,int((cx-dx)*S),int((cx+dx)*S),c)
def circ(cx,cy,r,c): ell(cx,cy,r,r,c)
def rect(x0,y0,x1,y1,c): poly([(x0,y0),(x1,y0),(x1,y1),(x0,y1)],c)
def rrect(x0,y0,x1,y1,r,c):
    rect(x0+r,y0,x1-r,y1,c); rect(x0,y0+r,x1,y1-r,c)
    for cx,cy in [(x0+r,y0+r),(x1-r,y0+r),(x0+r,y1-r),(x1-r,y1-r)]: circ(cx,cy,r,c)
def line(p,q,w,c):
    d=max(1,int(math.hypot(q[0]-p[0],q[1]-p[1])/3))
    for i in range(d+1):
        t=i/d; circ(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t,w/2,c)
def lines(pts,w,c):
    for a,b in zip(pts,pts[1:]): line(a,b,w,c)
def arc(cx,cy,r,a0,a1,w,c,ry=None):
    ry=r if ry is None else ry; n=max(8,int(abs(a1-a0)/4))
    pts=[(cx+r*math.cos(math.radians(a0+(a1-a0)*i/n)),
          cy+ry*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
    lines(pts,w,c)
def fluff(cx,cy,r,c=C("fff6e8")):
    for dx,dy,rr in [(0,0,1),(-.7,.25,.65),(.7,.25,.65),(-.35,-.45,.6),(.4,-.4,.62),(0,.45,.7)]:
        circ(cx+dx*r,cy+dy*r,rr*r,c)
def save():
    out=bytearray(1024*1024*3); k=0
    for y in range(1024):
        r0=(2*y)*W*3; r1=r0+W*3
        for x in range(1024):
            i=r0+x*6; j=r1+x*6
            out[k]=(buf[i]+buf[i+3]+buf[j]+buf[j+3])//4
            out[k+1]=(buf[i+1]+buf[i+4]+buf[j+1]+buf[j+4])//4
            out[k+2]=(buf[i+2]+buf[i+5]+buf[j+2]+buf[j+5])//4; k+=3
    raw=b"".join(b"\x00"+bytes(out[y*3072:(y+1)*3072]) for y in range(1024))
    def chunk(t,d):
        return struct.pack(">I",len(d))+t+d+struct.pack(">I",zlib.crc32(t+d)&0xffffffff)
    png=(b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",1024,1024,8,2,0,0,0))
         +chunk(b"IDAT",zlib.compress(raw,9))+chunk(b"IEND",b""))
    for d in ("/output","output"):
        try:
            os.makedirs(d,exist_ok=True)
            with open(os.path.join(d,"entry.png"),"wb") as f: f.write(png)
            print(os.path.join(d,"entry.png"),len(png)); return
        except OSError: pass
    raise SystemExit("no writable output directory")

# ---- scene ----
rect(0,0,1024,760,C("f6d7a7")); rect(0,760,1024,1024,C("a86438"))
for x in range(0,1024,128): line((x,1024),(x+220,760),5,C("8f512c"))
ell(512,885,470,125,C("2e7d76")); ell(512,885,400,95,C("35958b"))
# crooked picture frame, knocked askew
poly([(70,120),(250,80),(285,245),(105,285)],C("7a4a2b"))
poly([(92,132),(238,100),(265,232),(118,262)],C("bfe3ea"))
circ(205,150,26,C("f4c542")); poly([(105,255),(170,175),(225,235),(255,205),(262,238)],C("5d9c59"))
# sofa
rrect(105,315,919,715,70,C("5d4a9e"))
rrect(135,345,889,600,55,C("7158b8"))
for cx in (150,874): ell(cx,560,78,165,C("4e3d8c"))
rrect(185,555,505,725,45,C("8268c9")); rrect(520,555,845,725,45,C("8268c9"))
line((512,565),(512,715),8,C("5d4a9e"))
# exploded right cushion: jagged hole + stuffing burst
poly([(585,585),(650,555),(690,610),(760,570),(800,640),(845,620),(830,705),(740,685),
      (700,730),(640,690),(575,715),(600,640)],C("3d2c6e"))
for cx,cy,r in [(660,610,52),(735,600,62),(790,660,50),(690,675,55),(610,665,40)]:
    fluff(cx,cy,r)
# torn fabric flaps peeling off both cushions
poly([(205,600),(300,565),(285,660),(215,690)],C("4e3d8c"))
poly([(800,585),(875,620),(845,700),(785,665)],C("4e3d8c"))
fluff(265,625,42); fluff(825,640,40)
# dog tail wagging innocently
lines([(655,800),(790,845),(855,790)],58,C("d98a2b")); circ(858,786,34,C("f2c078"))
# haunches + body, sitting proudly upright
ell(330,815,120,105,C("d98a2b")); ell(694,815,120,105,C("d98a2b"))
ell(512,675,205,235,C("e8a33d")); ell(512,700,138,190,C("f7cf8e"))
# front legs straight down, paws neatly together
for cx in (445,579):
    rrect(cx-42,720,cx+42,905,40,C("e8a33d")); ell(cx,905,58,34,C("f2c078"))
    for dx in (-20,0,20): line((cx+dx,918),(cx+dx,932),5,INK)
for cx in (300,724): ell(cx,905,72,36,C("f2c078"))
# head held high
ell(350,395,72,150,C("c4741f"),rot=18); ell(674,395,72,150,C("c4741f"),rot=-18)
circ(512,375,172,C("eda83f"))
ell(512,455,105,78,C("fbe3b0"))
# raised innocent eyebrows, eyes glancing sideways away from the cushion
arc(445,300,42,195,330,11,INK,ry=26); arc(579,300,42,210,345,11,INK,ry=26)
for cx in (445,579):
    ell(cx,360,40,46,C("ffffff")); circ(cx-16,348,21,INK); circ(cx-23,340,7,C("ffffff"))
# nose + tiny 'who, me?' mouth
ell(512,432,42,30,INK); circ(497,422,10,C("6b5546"))
line((512,460),(512,482),7,INK); arc(488,478,26,15,150,7,INK,ry=18); arc(536,478,26,30,165,7,INK,ry=18)
ell(385,445,34,20,C("f2a0a5")); ell(639,445,34,20,C("f2a0a5"))
# damning evidence: fluff on head, in mouth corner, on chest
fluff(585,215,34); fluff(612,492,26); fluff(430,640,30,C("fffaf0"))
# halo of innocence
arc(512,168,105,0,360,13,C("f4c542"),ry=30)
# fluff absolutely everywhere
for cx,cy,r in [(150,800,46),(245,880,58),(120,945,52),(830,880,60),(925,800,44),
                (770,950,54),(390,960,48),(640,965,44),(205,640,36),(880,430,34),
                (150,470,30),(905,640,38),(300,760,34),(720,770,30)]:
    fluff(cx,cy,r)
for cx,cy in [(255,300),(790,250),(905,180),(120,650),(860,760)]:
    fluff(cx,cy,20,C("fffaf0"))
save()
