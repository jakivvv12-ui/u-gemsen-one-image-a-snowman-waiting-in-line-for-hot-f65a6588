import os, sys, zlib, struct, math

W = 1024
SS = 2
S = W * SS
fb = [bytearray(S * 3) for _ in range(S)]

def put(x, y, c):
    if 0 <= x < S and 0 <= y < S:
        r = fb[y]; i = x * 3
        r[i] = c[0]; r[i+1] = c[1]; r[i+2] = c[2]

def blend(x, y, c, a):
    if 0 <= x < S and 0 <= y < S:
        r = fb[y]; i = x * 3
        r[i]   = int(r[i]   * (1-a) + c[0]*a)
        r[i+1] = int(r[i+1] * (1-a) + c[1]*a)
        r[i+2] = int(r[i+2] * (1-a) + c[2]*a)

def rect(x0, y0, x1, y1, c):
    x0, y0, x1, y1 = int(x0*SS), int(y0*SS), int(x1*SS), int(y1*SS)
    for y in range(max(0,y0), min(S,y1)):
        r = fb[y]
        for x in range(max(0,x0), min(S,x1)):
            i = x*3; r[i]=c[0]; r[i+1]=c[1]; r[i+2]=c[2]

def circle(cx, cy, rad, c, soft=1.2):
    cx, cy, rad = cx*SS, cy*SS, rad*SS
    x0, x1 = int(cx-rad-2), int(cx+rad+2)
    y0, y1 = int(cy-rad-2), int(cy+rad+2)
    for y in range(max(0,y0), min(S,y1)):
        for x in range(max(0,x0), min(S,x1)):
            d = math.hypot(x-cx, y-cy) - rad
            if d <= 0: put(x, y, c)
            elif d < soft*SS: blend(x, y, c, 1 - d/(soft*SS))

def ellipse(cx, cy, rx, ry, c, soft=1.2):
    cx, cy, rx, ry = cx*SS, cy*SS, rx*SS, ry*SS
    x0, x1 = int(cx-rx-2), int(cx+rx+2)
    y0, y1 = int(cy-ry-2), int(cy+ry+2)
    for y in range(max(0,y0), min(S,y1)):
        for x in range(max(0,x0), min(S,x1)):
            d = math.hypot((x-cx)/rx, (y-cy)/ry) - 1.0
            dd = d * min(rx, ry)
            if dd <= 0: put(x, y, c)
            elif dd < soft*SS: blend(x, y, c, 1 - dd/(soft*SS))

def capsule(x0, y0, x1, y1, w, c):
    x0, y0, x1, y1, w = x0*SS, y0*SS, x1*SS, y1*SS, w*SS
    minx, maxx = int(min(x0,x1)-w-2), int(max(x0,x1)+w+2)
    miny, maxy = int(min(y0,y1)-w-2), int(max(y0,y1)+w+2)
    dx, dy = x1-x0, y1-y0
    L2 = dx*dx + dy*dy or 1
    for y in range(max(0,miny), min(S,maxy)):
        for x in range(max(0,minx), min(S,maxx)):
            t = max(0.0, min(1.0, ((x-x0)*dx + (y-y0)*dy)/L2))
            d = math.hypot(x-(x0+t*dx), y-(y0+t*dy)) - w
            if d <= 0: put(x, y, c)
            elif d < 1.2*SS: blend(x, y, c, 1 - d/(1.2*SS))

def poly(pts, c):
    pts = [(x*SS, y*SS) for x, y in pts]
    ys = [p[1] for p in pts]
    for y in range(max(0,int(min(ys))), min(S,int(max(ys))+1)):
        xs = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]; x1, y1 = pts[(i+1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y-y0)*(x1-x0)/(y1-y0))
        xs.sort()
        for i in range(0, len(xs)-1, 2):
            for x in range(max(0,int(xs[i])), min(S,int(xs[i+1])+1)):
                put(x, y, c)

def rrect(x0, y0, x1, y1, r, c):
    rect(x0+r, y0, x1-r, y1, c); rect(x0, y0+r, x1, y1-r, c)
    for cx, cy in ((x0+r,y0+r),(x1-r,y0+r),(x0+r,y1-r),(x1-r,y1-r)):
        circle(cx, cy, r, c)

def steam(cx, cy, h, c, w=7):
    steps = 26
    prev = None
    for i in range(steps+1):
        t = i/steps
        x = cx + math.sin(t*5.2)*14*(0.4+t)
        y = cy - t*h
        if prev: capsule(prev[0], prev[1], x, y, w*(1-t*0.5), c)
        prev = (x, y)

def drop(cx, cy, r, c):
    circle(cx, cy+r*0.5, r*0.62, c)
    poly([(cx-r*0.55, cy+r*0.55), (cx+r*0.55, cy+r*0.55), (cx, cy-r*1.15)], c)

# ---------- palette ----------
WALL_T=(250,224,178); WALL_B=(240,186,116); FLOOR=(150,96,52); FLOOR_D=(122,76,40)
TEAL=(20,92,86); TEAL_D=(13,66,62); WOOD=(110,66,34); BRASS=(214,164,64)
SNOW=(252,253,255); SNOW_SH=(205,224,242); COAL=(38,38,44); CARROT=(242,116,32)
RED=(205,44,52); RED_D=(164,30,40); TWIG=(96,62,34); CREAM=(255,246,228)
COFFEE=(92,52,26); CUP=(255,252,246); PUDDLE=(168,206,238)
PENG=(44,50,66); PENG_B=(248,248,250); BEAK=(244,162,44)
WIN=(176,216,244); WIN_D=(120,170,214)

# ---------- background: warm cafe ----------
for y in range(0, 800):
    t = y/800
    c = tuple(int(WALL_T[i]*(1-t)+WALL_B[i]*t) for i in range(3))
    rect(0, y, W, y+1, c)
rect(0, 800, W, W, FLOOR)
for i in range(6):
    rect(0, 800+i*38, W, 803+i*38, FLOOR_D)
for x in range(0, W, 170):
    rect(x, 800, x+3, W, FLOOR_D)
# warm glow
for r in range(420, 0, -30):
    ellipse(760, 300, r, r*0.72, (255,232,180), soft=40)
# window with falling snow (left)
rrect(48, 92, 300, 430, 18, WOOD)
rrect(64, 108, 284, 414, 12, WIN)
rect(168, 108, 180, 414, WOOD); rect(64, 254, 284, 266, WOOD)
for (sx, sy, sr) in [(100,150,7),(140,210,5),(230,140,6),(255,300,5),(110,330,6),(215,370,5),(90,260,4),(250,200,4),(150,380,4),(200,320,6)]:
    circle(sx, sy, sr, (255,255,255))
ellipse(174, 420, 120, 16, (255,255,255))
# hanging lamps
for lx in (420, 640, 860):
    capsule(lx, 0, lx, 84, 3, COAL)
    poly([(lx-42,120),(lx+42,120),(lx+16,84),(lx-16,84)], TEAL_D)
    circle(lx, 126, 12, (255,214,110))

# ---------- counter (right) ----------
rect(700, 470, W, 810, TEAL)
rect(700, 470, W, 500, WOOD)
rect(716, 520, 1008, 540, TEAL_D)
for i in range(4):
    rect(724+i*72, 560, 756+i*72, 760, TEAL_D)
# espresso machine
rrect(806, 356, 962, 470, 10, (70,76,88))
rrect(820, 372, 948, 410, 6, (120,128,142))
rect(866, 410, 902, 438,  COAL)
rect(862, 452, 906, 470, (120,128,142))
circle(832, 392, 7, RED); circle(852, 392, 7, (90,190,110))
# big steaming cup on counter
poly([(718,424),(788,424),(780,470),(726,470)], CUP)
capsule(788, 438, 806, 450, 5, CUP)
ellipse(753, 424, 35, 7, COFFEE)
steam(740, 414, 78, (255,255,255), 7); steam(766, 414, 58, (255,255,255), 6)
# menu board (shapes only, no text)
rrect(712, 150, 1006, 300, 12, (52,44,38))
for i, wd in enumerate((180, 130, 205)):
    rrect(736, 182+i*36, 736+wd, 196+i*36, 6, (240,226,196))
circle(966, 190, 16, BRASS); circle(966, 230, 16, (240,226,196)); circle(966, 270, 16, RED)

# ---------- queue floor path: footprints shuffling to the counter ----------
for i in range(5):
    ellipse(210+i*105, 868, 34, 9, (176,124,70))
for i, (fx, fy) in enumerate([(250,902),(330,914),(412,904),(492,916),(574,906),(648,916)]):
    ellipse(fx, fy, 17, 7, (120,76,40))
    ellipse(fx+22, fy+10, 17, 7, (120,76,40))
# melt-drip trail behind the snowman
for (dx, dy, dr) in [(330,884,9),(296,896,7),(262,888,6),(560,880,7),(596,892,6)]:
    ellipse(dx, dy, dr*1.7, dr*0.55, PUDDLE)
# wall clock: the wait feels long
circle(520, 196, 46, WOOD)
circle(520, 196, 38, CREAM)
capsule(520, 196, 520, 170, 4, COAL)
capsule(520, 196, 542, 206, 4, COAL)
circle(520, 196, 5, RED)

# ---------- penguin ahead (being served) ----------
ellipse(660, 838, 62, 13, (90,60,34))
ellipse(660, 742, 56, 86, PENG)
ellipse(660, 764, 36, 58, PENG_B)
circle(660, 656, 42, PENG)
ellipse(660, 668, 26, 20, PENG_B)
poly([(652,664),(668,664),(660,678)], BEAK)
circle(646, 650, 5, COAL); circle(674, 650, 5, COAL)
capsule(612, 720, 584, 772, 11, PENG)
capsule(708, 716, 742, 684, 11, PENG)
# penguin's steaming cup
poly([(736,660),(772,660),(766,692),(742,692)], CUP)
ellipse(754, 660, 18, 4, COFFEE)
steam(754, 650, 44, (255,255,255), 5)
ellipse(632, 830, 22, 8, BEAK); ellipse(688, 830, 22, 8, BEAK)

# ---------- snowman (hero, center) ----------
ellipse(430, 872, 150, 26, PUDDLE)
ellipse(430, 866, 110, 18, (190,222,248))
# body
circle(430, 740, 118, SNOW)
circle(430, 574, 88, SNOW)
circle(430, 446, 64, SNOW)
# shading: thin crescents hugging the right edge
ellipse(516, 752, 20, 78, (222,236,249))
ellipse(504, 588, 15, 52, (222,236,249))
ellipse(490, 452, 9, 38, (222,236,249))
# buttons
circle(430, 548, 8, COAL); circle(430, 592, 8, COAL); circle(430, 636, 8, COAL)
# scarf
rrect(376, 492, 484, 524, 14, RED)
rrect(452, 516, 486, 600, 10, RED_D)
rect(452, 560, 486, 570, RED); rect(452, 584, 486, 594, RED)
# top hat (tilted)
poly([(372,404),(488,404),(480,382),(380,382)], COAL)
poly([(392,382),(468,382),(462,312),(398,312)], COAL)
poly([(396,344),(464,344),(462,364),(398,364)], RED)
# face: patient, eyes glancing toward counter
circle(408, 436, 7, COAL); circle(452, 436, 7, COAL)
circle(411, 433, 2, (255,255,255)); circle(455, 433, 2, (255,255,255))
capsule(398, 420, 418, 416, 3, COAL); capsule(442, 416, 462, 420, 3, COAL)
poly([(430,448),(502,458),(430,462)], CARROT)
# small patient smile (arc of dots)
for i in range(9):
    a = math.radians(25 + i*16)
    circle(430+math.cos(a)*22, 462+math.sin(a)*14, 3, COAL)
circle(392, 462, 10, (248,178,178)); circle(470, 462, 10, (248,178,178))
# melt drips
drop(498, 470, 12, PUDDLE)
drop(368, 520, 10, PUDDLE)
drop(540, 690, 11, PUDDLE)
# left twig arm holding an empty cup up hopefully
capsule(348, 580, 286, 520, 7, TWIG)
capsule(286, 520, 262, 492, 4, TWIG); capsule(286, 520, 308, 494, 4, TWIG)
poly([(240,452),(288,452),(282,488),(246,488)], CUP)
capsule(288, 462, 300, 470, 4, CUP)
ellipse(264, 452, 24, 5, (226,232,238))
# right twig arm holding a coin
capsule(512, 584, 572, 540, 7, TWIG)
capsule(572, 540, 596, 520, 4, TWIG)
circle(600, 512, 15, BRASS); circle(600, 512, 10, (232,190,96))

# ---------- mini snowman kid behind ----------
ellipse(196, 856, 62, 12, PUDDLE)
circle(196, 796, 52, SNOW)
circle(196, 724, 40, SNOW)
circle(196, 668, 30, SNOW)
rrect(172, 692, 220, 708, 7, TEAL)
circle(186, 664, 4, COAL); circle(206, 664, 4, COAL)
poly([(196,670),(226,676),(196,678)], CARROT)
capsule(160, 730, 128, 706, 4, TWIG); capsule(232, 730, 262, 712, 4, TWIG)
drop(228, 688, 7, PUDDLE)

# ---------- downscale + PNG ----------
raw = bytearray()
for y in range(W):
    raw.append(0)
    r0 = fb[y*SS]; r1 = fb[y*SS+1]
    for x in range(W):
        i = x*SS*3
        for k in range(3):
            raw.append((r0[i+k]+r0[i+3+k]+r1[i+k]+r1[i+3+k])//4)

def chunk(t, d):
    return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t+d) & 0xffffffff)

png = b'\x89PNG\r\n\x1a\n'
png += chunk(b'IHDR', struct.pack('>IIBBBBB', W, W, 8, 2, 0, 0, 0))
png += chunk(b'IDAT', zlib.compress(bytes(raw), 9))
png += chunk(b'IEND', b'')

out = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
os.makedirs(out, exist_ok=True)
with open(os.path.join(out, 'entry.png'), 'wb') as f:
    f.write(png)
print('entry.png', len(png), 'bytes')
