import math, os, struct, zlib

W = H = 1024
buf = bytearray(W * H * 3)

def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i:i+3] = bytes(c)

def rect(x0, y0, x1, y1, c):
    x0, x1 = max(0, int(x0)), min(W, int(x1))
    row = bytes(c) * max(0, x1 - x0)
    for y in range(max(0, int(y0)), min(H, int(y1))):
        i = (y * W + x0) * 3
        buf[i:i+len(row)] = row

def ellipse(cx, cy, rx, ry, c):
    for y in range(int(cy-ry), int(cy+ry)+1):
        t = (y-cy)/ry
        if abs(t) > 1: continue
        dx = rx * math.sqrt(1-t*t)
        rect(cx-dx, y, cx+dx, y+1, c)

def circle(cx, cy, r, c): ellipse(cx, cy, r, r, c)

def rrect(x0, y0, x1, y1, r, c):
    rect(x0+r, y0, x1-r, y1, c); rect(x0, y0+r, x1, y1-r, c)
    for cx, cy in [(x0+r,y0+r),(x1-r,y0+r),(x0+r,y1-r),(x1-r,y1-r)]:
        circle(cx, cy, r, c)

def poly(pts, c):
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys))+1):
        xs = []
        for (x1,y1),(x2,y2) in zip(pts, pts[1:]+pts[:1]):
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y-y1)*(x2-x1)/(y2-y1))
        xs.sort()
        for i in range(0, len(xs)-1, 2):
            rect(xs[i], y, xs[i+1], y+1, c)

def line(x1, y1, x2, y2, w, c):
    n = max(2, int(math.hypot(x2-x1, y2-y1)))
    for i in range(n+1):
        circle(x1+(x2-x1)*i/n, y1+(y2-y1)*i/n, w/2, c)

def curve(pts, w, c):
    for a, b in zip(pts, pts[1:]): line(a[0],a[1],b[0],b[1],w,c)

def save(path):
    raw = b"".join(b"\x00" + bytes(buf[y*W*3:(y+1)*W*3]) for y in range(H))
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t+d) & 0xffffffff)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f: f.write(png)
    print(path, len(png), "bytes", W, "x", H)

# --- scene: proud cat beside overturned flowerpot, wordless ---
rect(0, 0, W, 690, (232, 240, 226))          # pale wall
rect(0, 690, W, H, (188, 148, 108))          # floor
for x in range(0, W, 128): line(x, 690, x-60, H, 4, (164, 124, 86))
ellipse(512, 880, 460, 120, (196, 92, 84))   # rug
ellipse(512, 880, 400, 96, (214, 116, 104))
ellipse(512, 880, 330, 72, (196, 92, 84))
# window light
rrect(720, 80, 950, 360, 16, (255, 252, 240))
rrect(740, 100, 930, 340, 8, (176, 216, 232))
line(835, 100, 835, 340, 10, (255, 252, 240))
line(740, 220, 930, 220, 10, (255, 252, 240))
circle(875, 150, 30, (255, 208, 90))
# soil spill (the crime scene)
ellipse(700, 845, 235, 62, (96, 66, 44))
ellipse(660, 830, 180, 48, (116, 82, 54))
for cx, cy, r in [(560,860,16),(640,880,20),(760,870,15),(840,845,18),(700,815,13),(600,820,12)]:
    circle(cx, cy, r, (84, 56, 36))
# soil paw prints leading away to the cat
for cx, cy in [(560,905),(500,930),(445,905)]:
    ellipse(cx, cy, 20, 15, (96, 66, 44))
    for dx in (-20,-7,7,20): circle(cx+dx, cy-20, 7, (96, 66, 44))
# overturned terracotta pot on its side, rim toward viewer-right
poly([(640,720),(900,760),(885,880),(625,855)], (196, 102, 64))
poly([(640,720),(900,760),(895,800),(632,765)], (214, 122, 78))
ellipse(892, 820, 42, 66, (170, 84, 52))     # rim
ellipse(892, 820, 28, 50, (96, 66, 44))      # dark soil mouth
ellipse(632, 788, 26, 68, (214, 122, 78))    # base
line(700, 735, 690, 862, 7, (170, 84, 52))
line(790, 748, 782, 872, 7, (170, 84, 52))
# plant sprawled out of the pot
curve([(880,800),(950,760),(985,700)], 13, (74, 140, 78))
curve([(880,830),(955,835),(990,800)], 13, (74, 140, 78))
curve([(870,780),(920,700),(905,640)], 13, (84, 152, 86))
for cx, cy, rx, ry in [(985,690,42,22),(992,795,44,22),(905,628,24,46),
                       (945,720,40,20),(960,860,42,20),(862,665,22,40)]:
    ellipse(cx, cy, rx, ry, (92, 168, 92))
    ellipse(cx, cy, rx*0.55, ry*0.55, (116, 190, 112))
# broken shard
poly([(520,860),(585,845),(575,895),(525,895)], (196, 102, 64))
# --- cat: sitting tall, chest out, chin up, utterly unbothered ---
curve([(250,855),(140,850),(105,770),(140,700)], 46, (232, 140, 60))  # tail up
curve([(250,855),(140,850),(105,770),(140,700)], 30, (244, 164, 82))
for cx, cy in [(118,795),(112,745),(128,705)]:
    circle(cx, cy, 17, (214, 112, 44))       # tail stripes
ellipse(330, 700, 150, 195, (240, 154, 70))  # body
ellipse(330, 735, 96, 150, (252, 224, 188))  # cream chest
ellipse(215, 868, 80, 40, (240, 154, 70))    # haunches
ellipse(445, 868, 80, 40, (240, 154, 70))
rect(282, 745, 322, 885, (244, 164, 82))     # front legs, perfectly parallel
rect(338, 745, 378, 885, (244, 164, 82))
ellipse(302, 892, 42, 22, (252, 224, 188))   # paws side by side
ellipse(358, 892, 42, 22, (252, 224, 188))
for x in (286, 302, 318, 342, 358, 374):
    line(x, 880, x, 902, 5, (206, 116, 52))
# body stripes
for y in (620, 675, 730):
    curve([(205,y),(245,y+14)], 13, (214, 112, 44))
    curve([(455,y),(415,y+14)], 13, (214, 112, 44))
# ears
poly([(228,420),(248,300),(322,385)], (240, 154, 70))
poly([(432,420),(412,300),(338,385)], (240, 154, 70))
poly([(248,395),(260,330),(300,382)], (248, 178, 168))
poly([(412,395),(400,330),(360,382)], (248, 178, 168))
# head held high
ellipse(330, 470, 142, 122, (246, 168, 84))
ellipse(330, 525, 82, 56, (252, 224, 188))
for dx in (-46, 0, 46):                      # forehead stripes
    line(330+dx, 362, 330+dx, 402, 11, (214, 112, 44))
# half-closed smug eyes looking down the nose
for cx in (272, 388):
    ellipse(cx, 462, 30, 20, (255, 255, 255))
    ellipse(cx, 466, 15, 15, (70, 120, 70))
    circle(cx, 466, 7, (40, 34, 30))
    curve([(cx-34,448),(cx,436),(cx+34,448)], 10, (206, 116, 52))  # heavy lids
    rect(cx-34, 428, cx+34, 448, (246, 168, 84))
    curve([(cx-34,448),(cx,438),(cx+34,448)], 8, (170, 92, 40))
# nose + tiny self-satisfied mouth
poly([(314,512),(346,512),(330,530)], (232, 110, 120))
curve([(330,530),(330,542),(312,550)], 6, (170, 92, 40))
curve([(330,542),(348,550)], 6, (170, 92, 40))
ellipse(238, 518, 30, 17, (248, 178, 150))   # blush
ellipse(422, 518, 30, 17, (248, 178, 150))
# whiskers, serene
for dy in (-14, 0, 14):
    line(255, 520+dy, 160, 505+dy*2, 5, (255, 255, 255))
    line(405, 520+dy, 500, 505+dy*2, 5, (255, 255, 255))
# one soil smudge on the cheek: the only confession
circle(430, 545, 13, (116, 82, 54))
circle(448, 558, 9, (96, 66, 44))

# a single leaf resting on her head, unacknowledged
ellipse(330, 338, 34, 16, (92, 168, 92))
line(300, 344, 362, 332, 5, (74, 140, 78))
os.makedirs("/output", exist_ok=True)
save("/output/entry.png")
