"""Code-drawn scene: an octopus chef with eight busy arms running a ramen counter.

Drawn at 2x with Pillow primitives and downscaled to 1024x1024 for smooth
edges. No text anywhere. Writes entry.png to $MAKEFUN_OUTPUT_DIR (/output).
"""
import math
import os
from PIL import Image, ImageDraw

S = 2  # supersample factor
W = H = 1024 * S
img = Image.new("RGB", (W, H), (58, 32, 28))
d = ImageDraw.Draw(img, "RGBA")


def sc(v):
    return v * S


def ellipse(box, **kw):
    d.ellipse([sc(box[0]), sc(box[1]), sc(box[2]), sc(box[3])], **kw)


def rect(box, **kw):
    d.rectangle([sc(box[0]), sc(box[1]), sc(box[2]), sc(box[3])], **kw)


def rrect(box, r, **kw):
    d.rounded_rectangle([sc(box[0]), sc(box[1]), sc(box[2]), sc(box[3])], radius=sc(r), **kw)


def line(pts, fill, width):
    d.line([(sc(x), sc(y)) for x, y in pts], fill=fill, width=int(round(sc(width))), joint="curve")
    for x, y in pts:  # round joints
        ellipse([x - width / 2, y - width / 2, x + width / 2, y + width / 2], fill=fill)


def bez(p0, p1, p2, n=24):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
             (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])
            for t in [i / n for i in range(n + 1)]]


# --- warm wall with vertical gradient -------------------------------------
for y in range(H):
    t = y / H
    d.line([(0, y), (W, y)], fill=(int(96 - 34 * t), int(52 - 18 * t), int(40 - 12 * t)))
# wall planks
for x in range(0, 1024, 128):
    line([(x, 0), (x, 700)], (70, 38, 32), 3)

# --- noren curtain strips across the top ----------------------------------
for i in range(6):
    x = 40 + i * 160
    rrect([x, 0, x + 132, 150], 10, fill=(146, 44, 40))
    ellipse([x + 41, 42, x + 91, 92], fill=(240, 222, 190))
    ellipse([x + 54, 55, x + 78, 79], fill=(146, 44, 40))
rect([0, 146, 1024, 160], fill=(60, 34, 26))

# --- hanging lanterns ------------------------------------------------------
def lantern(cx, cy, r, color):
    line([(cx, 160), (cx, cy - r)], (40, 26, 22), 4)
    ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)
    for k in (-0.55, 0, 0.55):
        d.arc([sc(cx - r), sc(cy - r * 0.32 + k * r), sc(cx + r), sc(cy + r * 0.32 + k * r)],
              0, 180, fill=(120, 40, 30), width=sc(3))
    ellipse([cx - r * 0.45, cy - r * 0.55, cx + r * 0.1, cy + r * 0.1], fill=(255, 240, 200, 90))
    rect([cx - 12, cy - r - 8, cx + 12, cy - r + 4], fill=(50, 32, 26))
    rect([cx - 12, cy + r - 4, cx + 12, cy + r + 8], fill=(50, 32, 26))
    line([(cx, cy + r + 8), (cx, cy + r + 34)], (200, 60, 50), 5)


lantern(120, 262, 52, (232, 120, 60))
lantern(904, 262, 52, (232, 120, 60))
lantern(512, 218, 40, (240, 170, 80))

# --- back shelves with jars and stacked bowls ------------------------------
for sy in (330, 428):
    rect([36, sy, 300, sy + 12], fill=(92, 56, 36))
    rect([724, sy, 988, sy + 12], fill=(92, 56, 36))
for i, (x, c) in enumerate([(58, (210, 160, 90)), (116, (170, 90, 60)), (174, (120, 150, 110)), (232, (200, 190, 160))]):
    rrect([x, 268, x + 44, 330], 8, fill=c)
    rect([x + 6, 256, x + 38, 270], fill=(80, 50, 34))
for i, (x, c) in enumerate([(746, (200, 190, 160)), (804, (120, 150, 110)), (862, (210, 160, 90)), (920, (170, 90, 60))]):
    rrect([x, 268, x + 44, 330], 8, fill=c)
    rect([x + 6, 256, x + 38, 270], fill=(80, 50, 34))
for base_x in (70, 760):
    for j in range(3):
        d.pieslice([sc(base_x), sc(372 - j * 16), sc(base_x + 110), sc(442 - j * 16)], 0, 180,
                   fill=(238, 230, 214) if j % 2 == 0 else (70, 100, 140))
        ellipse([base_x, 402 - j * 16, base_x + 110, 428 - j * 16], outline=(90, 70, 55), width=sc(3))

OCTO = (224, 110, 96)
OCTO_DARK = (196, 84, 76)
OCTO_LIGHT = (244, 150, 132)

# --- eight arms (drawn first, body over their roots) -----------------------
# Each arm: root near body, a sweeping curve, and a task at the tip.
arms = [
    # left side, top to bottom
    ([(430, 470), (300, 400), (196, 452)], "ladle"),
    ([(420, 540), (280, 520), (188, 592)], "kettle"),
    ([(428, 600), (300, 588), (230, 618)], "sprinkle"),
    ([(452, 660), (338, 702), (318, 680)], "tray"),
    # right side, top to bottom
    ([(594, 470), (724, 400), (828, 452)], "chopsticks"),
    ([(604, 540), (744, 520), (836, 592)], "bowl"),
    ([(596, 600), (724, 588), (794, 618)], "stir"),
    ([(572, 660), (686, 702), (706, 680)], "bell"),
]
arm_tips = []
for (p0, p1, p2), task in arms:
    pts = bez(p0, p1, p2)
    line(pts, OCTO_DARK, 46)
    line(pts, OCTO, 38)
    # suckers along the underside
    for x, y in pts[6::5]:
        ellipse([x - 8, y + 4, x + 8, y + 18], fill=OCTO_LIGHT)
    arm_tips.append((pts[-1], task))

# --- octopus body -----------------------------------------------------------
ellipse([392, 300, 632, 700], fill=OCTO)                       # head dome
ellipse([392, 300, 632, 700], outline=OCTO_DARK, width=sc(5))
ellipse([430, 330, 540, 470], fill=(255, 190, 170, 70))        # sheen
for (x, y, r) in [(452, 372, 13), (566, 352, 10), (596, 420, 12), (428, 448, 9)]:
    ellipse([x - r, y - r, x + r, y + r], fill=OCTO_LIGHT)     # spots
# chef coat
d.pieslice([sc(400), sc(520), sc(624), sc(760)], 0, 180, fill=(246, 242, 232))
line([(512, 600), (512, 700)], (190, 180, 165), 5)
for y in (622, 652, 682):
    ellipse([492, y - 6, 504, y + 6], fill=(120, 110, 100))
    ellipse([520, y - 6, 532, y + 6], fill=(120, 110, 100))
# neckerchief
d.polygon([(sc(462), sc(566)), (sc(562), sc(566)), (sc(512), sc(632))], fill=(178, 48, 44))
ellipse([496, 556, 528, 588], fill=(150, 38, 36))
# headband (hachimaki) with a plain red disc, no lettering
d.pieslice([sc(388), sc(286), sc(636), sc(470)], 180, 360, fill=(246, 242, 232))
rect([388, 372, 636, 404], fill=(246, 242, 232))
line([(388, 404), (636, 404)], (200, 190, 175), 4)
ellipse([482, 330, 542, 390], fill=(196, 52, 46))
line([(632, 380), (692, 340)], (246, 242, 232), 20)            # knot tails
line([(632, 396), (698, 392)], (246, 242, 232), 18)
# face: happy closed-eye arcs, open smile, cheeks
d.arc([sc(436), sc(440), sc(486), sc(492)], 200, 340, fill=(70, 34, 30), width=sc(8))
d.arc([sc(538), sc(440), sc(588), sc(492)], 200, 340, fill=(70, 34, 30), width=sc(8))
d.pieslice([sc(482), sc(486), sc(542), sc(548)], 0, 180, fill=(120, 44, 40))
ellipse([498, 518, 526, 540], fill=(232, 120, 116))            # tongue
ellipse([414, 492, 456, 522], fill=(240, 140, 124, 160))
ellipse([568, 492, 610, 522], fill=(240, 140, 124, 160))

# --- counter ----------------------------------------------------------------
rect([0, 700, 1024, 1024], fill=(110, 68, 42))
rect([0, 700, 1024, 738], fill=(150, 96, 58))
line([(0, 738), (1024, 738)], (80, 48, 30), 5)
for x in range(64, 1024, 128):
    line([(x, 738), (x, 1024)], (92, 56, 36), 4)
rect([0, 952, 1024, 1024], fill=(84, 52, 34))

# --- big stock pot (left) and second pot (right) ----------------------------
def pot(cx, cy, w, h):
    rrect([cx - w / 2, cy, cx + w / 2, cy + h], 14, fill=(150, 152, 160))
    rrect([cx - w / 2, cy, cx + w / 2, cy + h], 14, outline=(96, 98, 108), width=sc(4))
    ellipse([cx - w / 2, cy - 22, cx + w / 2, cy + 22], fill=(238, 196, 130))   # broth
    ellipse([cx - w / 2, cy - 22, cx + w / 2, cy + 22], outline=(110, 112, 120), width=sc(5))
    for dx in (-w / 4, 0, w / 4):
        ellipse([cx + dx - 16, cy - 12, cx + dx + 16, cy + 8], fill=(250, 220, 160))
    line([(cx - w / 2, cy + 34), (cx - w / 2 - 26, cy + 20)], (96, 98, 108), 10)
    line([(cx + w / 2, cy + 34), (cx + w / 2 + 26, cy + 20)], (96, 98, 108), 10)


pot(196, 648, 220, 92)
pot(828, 648, 220, 92)

# --- steaming bowls on the counter ------------------------------------------
def bowl(cx, cy, w, broth=(238, 196, 130), rim=(58, 84, 128)):
    d.pieslice([sc(cx - w / 2), sc(cy - w * 0.42), sc(cx + w / 2), sc(cy + w * 0.42)], 0, 180, fill=(244, 238, 226))
    ellipse([cx - w / 2, cy - w * 0.16, cx + w / 2, cy + w * 0.16], fill=broth)
    ellipse([cx - w / 2, cy - w * 0.16, cx + w / 2, cy + w * 0.16], outline=rim, width=sc(6))
    # noodle swirls, egg half, green onion flecks, nori
    for dx in (-w * 0.22, 0, w * 0.22):
        d.arc([sc(cx + dx - 20), sc(cy - 12), sc(cx + dx + 20), sc(cy + 12)], 0, 300,
              fill=(250, 228, 170), width=sc(5))
    ellipse([cx + w * 0.14, cy - 16, cx + w * 0.34, cy + 10], fill=(252, 248, 238))
    ellipse([cx + w * 0.20, cy - 9, cx + w * 0.28, cy + 3], fill=(244, 164, 60))
    rect([cx - w * 0.38, cy - 34, cx - w * 0.20, cy + 2], fill=(38, 62, 52))
    for dx, dy in [(-30, 6), (-8, -8), (14, 8), (34, -4)]:
        ellipse([cx + dx - 5, cy + dy - 4, cx + dx + 5, cy + dy + 4], fill=(96, 170, 90))
    rrect([cx - w * 0.18, cy + w * 0.34, cx + w * 0.18, cy + w * 0.42], 6, fill=rim)


bowl(392, 742, 190)
bowl(632, 742, 190)
bowl(512, 792, 150, rim=(178, 64, 54))

# --- steam curls --------------------------------------------------------------
def steam(cx, cy, scale=1.0, alpha=170):
    for k, dx in enumerate((-34, 0, 34)):
        pts = [(cx + dx + 13 * math.sin((i / 26) * math.pi * 1.6 + k), cy - i * 2.6 * scale)
               for i in range(27)]
        line(pts, (255, 246, 232, alpha), 7 * scale)


steam(196, 610, 0.9, 105)
steam(828, 610, 0.9, 105)
steam(392, 700, 0.8, 140)
steam(632, 700, 0.8, 140)
steam(512, 756, 0.65, 130)

# --- what each arm tip is doing ----------------------------------------------
for (x, y), task in arm_tips:
    if task == "ladle":
        line([(x, y), (x - 6, y + 96)], (120, 84, 52), 9)
        ellipse([x - 34, y + 88, x + 22, y + 122], fill=(170, 172, 180))
        ellipse([x - 28, y + 94, x + 16, y + 116], fill=(238, 196, 130))
    elif task == "kettle":
        rrect([x - 52, y - 8, x + 30, y + 58], 16, fill=(70, 96, 120))
        line([(x - 52, y + 16), (x - 88, y - 16)], (70, 96, 120), 14)   # spout
        d.arc([sc(x - 44), sc(y - 44), sc(x + 22), sc(y + 16)], 180, 360, fill=(50, 70, 92), width=sc(8))
        line([(x - 88, y - 12), (x - 96, y + 52)], (180, 220, 240, 190), 6)  # poured stream
    elif task == "sprinkle":
        for dx, dy in [(-16, 26), (2, 40), (18, 24), (-4, 58), (12, 66)]:
            ellipse([x + dx - 6, y + dy - 5, x + dx + 6, y + dy + 5], fill=(96, 170, 90))
    elif task == "tray":
        ellipse([x - 86, y + 16, x + 86, y + 44], fill=(96, 62, 40))
        bowl(x, y + 6, 130)
    elif task == "chopsticks":
        line([(x, y), (x + 66, y + 108)], (150, 104, 62), 7)
        line([(x + 16, y - 6), (x + 84, y + 96)], (150, 104, 62), 7)
        for k in range(5):  # lifted noodles
            pts = [(x + 62 + k * 6 + 7 * math.sin(i / 4), y + 104 + i * 7) for i in range(11)]
            line(pts, (250, 228, 170), 5)
    elif task == "bowl":
        bowl(x + 10, y + 26, 150)
    elif task == "stir":
        line([(x, y), (x + 22, y + 92)], (120, 84, 52), 9)
        ellipse([x + 2, y + 86, x + 44, y + 112], fill=(150, 104, 62))
    elif task == "bell":
        d.pieslice([sc(x - 40), sc(y + 6), sc(x + 40), sc(y + 72)], 180, 360, fill=(232, 188, 92))
        ellipse([x - 8, y - 6, x + 8, y + 10], fill=(200, 156, 70))
        rect([x - 48, y + 38, x + 48, y + 48], fill=(190, 148, 66))

# --- stools in front -----------------------------------------------------------
for cx in (180, 512, 844):
    ellipse([cx - 86, 884, cx + 86, 928], fill=(178, 64, 54))
    ellipse([cx - 86, 884, cx + 86, 928], outline=(130, 44, 38), width=sc(4))
    line([(cx - 52, 920), (cx - 66, 1010)], (70, 44, 30), 12)
    line([(cx + 52, 920), (cx + 66, 1010)], (70, 44, 30), 12)
    line([(cx - 62, 978), (cx + 62, 978)], (70, 44, 30), 8)

# warm vignette glow
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
gd = ImageDraw.Draw(glow)
gd.ellipse([sc(112), sc(60), sc(912), sc(860)], fill=(255, 190, 110, 34))
img = Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB")
img = img.resize((1024, 1024), Image.LANCZOS)

out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
os.makedirs(out_dir, exist_ok=True)
out_path = os.path.join(out_dir, "entry.png")
img.save(out_path, "PNG", optimize=True)
check = Image.open(out_path)
print(f"{check.size[0]}x{check.size[1]} {os.path.getsize(out_path)} bytes -> {out_path}")
assert check.size == (1024, 1024) and os.path.getsize(out_path) <= 1048576
