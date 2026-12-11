#!/usr/bin/env python3
"""The Fridge at 3 A.M. — one deterministic PNG, stdlib only.

Story in one frame: a cake with a huge bite missing stands in the fridge
bulb's spotlight, hands up, crumbs on its face, while the milk, the pickle
jar and the eggs all point at it. It was definitely not touched. Sure.
"""
import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def blend(x, y, color, a=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 1.0:
            px[i], px[i + 1], px[i + 2] = color
        else:
            px[i] = int(px[i] * (1 - a) + color[0] * a)
            px[i + 1] = int(px[i + 1] * (1 - a) + color[1] * a)
            px[i + 2] = int(px[i + 2] * (1 - a) + color[2] * a)


def rect(x0, y0, x1, y1, color, a=1.0):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            blend(x, y, color, a)


def ellipse(cx, cy, rx, ry, color, a=1.0):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        t = (y - cy) / ry
        if abs(t) > 1:
            continue
        half = rx * math.sqrt(1 - t * t)
        for x in range(int(cx - half), int(cx + half) + 1):
            blend(x, y, color, a)


def circle(cx, cy, r, color, a=1.0):
    ellipse(cx, cy, r, r, color, a)


def ring(cx, cy, r, width, color, a=1.0):
    for y in range(int(cy - r - width), int(cy + r + width) + 1):
        for x in range(int(cx - r - width), int(cx + r + width) + 1):
            d = math.hypot(x - cx, y - cy)
            if r - width / 2 <= d <= r + width / 2:
                blend(x, y, color, a)


def poly(points, color, a=1.0):
    ys = [p[1] for p in points]
    for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
        nodes = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(int(nodes[i]), int(nodes[i + 1]) + 1):
                blend(x, y, color, a)


def line(x1, y1, x2, y2, width, color, a=1.0):
    steps = int(max(abs(x2 - x1), abs(y2 - y1))) + 1
    for s in range(steps + 1):
        t = s / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, width / 2, color, a)


def rounded(x0, y0, x1, y1, r, color, a=1.0):
    rect(x0 + r, y0, x1 - r, y1, color, a)
    rect(x0, y0 + r, x1, y1 - r, color, a)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)):
        circle(cx, cy, r, color, a)


def gradient(top, bottom):
    for y in range(H):
        t = y / (H - 1)
        c = tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3))
        rect(0, y, W, y + 1, c)


INK = (38, 34, 54)
CREAM = (255, 244, 214)


def eyes(cx, cy, gap, r=11, look=0, worried=False):
    for s in (-1, 1):
        circle(cx + s * gap, cy, r + 7, (255, 255, 255))
        circle(cx + s * gap + look, cy + 2, r, INK)
        circle(cx + s * gap + look - 4, cy - 4, 4, (255, 255, 255))
        if worried:
            line(cx + s * gap - 18, cy - 34 + (10 if s < 0 else 0),
                 cx + s * gap + 18, cy - 34 + (0 if s < 0 else 10), 8, INK)


def arm(x1, y1, x2, y2, color=INK):
    line(x1, y1, x2, y2, 17, color)
    circle(x2, y2, 15, color)
    # three little fingers
    for dx, dy in ((-16, -12), (0, -20), (16, -12)):
        line(x2, y2, x2 + dx, y2 + dy, 8, color)


def point_arm(x1, y1, x2, y2):
    line(x1, y1, x2, y2, 16, INK)
    circle(x2, y2, 13, INK)
    line(x2, y2, x2 + (34 if x2 > x1 else -34), y2 - 4, 10, INK)


def draw():
    # dark kitchen, vignette-ish gradient
    gradient((16, 20, 44), (5, 7, 22))
    # floor sheen from the open fridge
    poly([(150, 1024), (300, 905), (724, 905), (900, 1024)],
         (255, 214, 130), 0.16)
    ellipse(512, 972, 360, 46, (255, 220, 150), 0.12)

    # fridge body: outer shell, glowing interior
    rounded(118, 58, 906, 930, 46, (196, 208, 224))
    rounded(132, 72, 892, 916, 38, (90, 104, 132))
    rounded(152, 92, 872, 896, 30, (232, 244, 248))
    # interior shading: warm pool under the bulb, kept inside the box
    for r in range(330, 60, -24):
        ellipse(512, 240, r, r * 0.42, (255, 226, 150), 0.05)
    rect(152, 92, 196, 896, (120, 160, 190), 0.18)
    rect(828, 92, 872, 896, (120, 160, 190), 0.18)

    # bulb + spotlight cone onto the cake
    poly([(512, 150), (318, 716), (706, 716)], (255, 230, 160), 0.30)
    circle(512, 148, 34, (255, 240, 190))
    circle(512, 148, 22, (255, 252, 230))
    rect(492, 104, 532, 122, (120, 130, 150))

    # little wall clock inside, hands at 3:00
    circle(782, 178, 46, (255, 255, 255))
    ring(782, 178, 46, 7, INK)
    line(782, 178, 782, 146, 8, INK)
    line(782, 178, 812, 178, 8, (214, 69, 65))
    circle(782, 178, 6, INK)

    # shelves
    for sy in (470, 712):
        rect(168, sy, 856, sy + 16, (170, 198, 214))
        rect(168, sy + 16, 856, sy + 22, (120, 150, 176), 0.55)

    # ---- top shelf: witnesses who were "asleep" the whole time ----
    poly([(214, 470), (214, 352), (404, 470)], (250, 196, 64))
    poly([(214, 470), (214, 352), (262, 470)], (240, 176, 48))
    for hx, hy, hr in ((288, 424, 19), (340, 448, 13), (258, 452, 10),
                       (316, 398, 9)):
        circle(hx, hy, hr, (224, 158, 40))
    eyes(292, 408, 26, 9, look=5)
    line(268, 444, 316, 444, 7, INK)
    # yogurt cup in a nightcap, one eye open
    poly([(452, 470), (470, 386), (574, 386), (592, 470)], (250, 250, 252))
    rect(452, 430, 592, 470, (120, 180, 230))
    poly([(466, 388), (522, 322), (578, 388)], (96, 120, 210))
    circle(522, 320, 17, (255, 255, 255))
    eyes(522, 414, 24, 8, look=6)
    line(492, 402, 512, 402, 7, INK)  # heavy eyelid
    rounded(686, 372, 800, 470, 16, (196, 44, 66))
    rect(678, 348, 808, 376, (240, 200, 90))
    ellipse(743, 422, 38, 30, (255, 240, 220))
    eyes(743, 416, 17, 7, look=-5)
    ellipse(743, 444, 10, 7, INK)

    # ---- middle shelf: the interrogation ----
    # milk carton, left, pointing right, furious
    poly([(212, 712), (212, 540), (262, 492), (330, 540), (330, 712)],
         (250, 250, 252))
    poly([(212, 540), (262, 492), (330, 540)], (66, 132, 214))
    rect(212, 600, 330, 712, (66, 132, 214))
    circle(271, 648, 34, (255, 255, 255))
    eyes(271, 566, 26, 9, look=6)
    line(238, 532, 264, 544, 9, INK)   # angry brows
    line(304, 532, 278, 544, 9, INK)
    line(252, 592, 290, 592, 8, INK)   # flat accusing mouth
    line(232, 712, 226, 742, 15, INK)  # feet
    line(312, 712, 318, 742, 15, INK)

    # pickle jar, right, pointing left
    rounded(690, 512, 824, 712, 26, (196, 232, 220))
    rounded(700, 540, 814, 702, 20, (140, 196, 150), 0.75)
    for px_, py_ in ((728, 622), (788, 622)):
        ellipse(px_, py_, 25, 66, (74, 148, 74))
        ellipse(px_ - 8, py_ - 18, 7, 32, (150, 214, 140), 0.8)
        for bx_, by_ in ((px_ + 8, py_ - 30), (px_ - 4, py_ + 6),
                         (px_ + 10, py_ + 34)):
            circle(bx_, by_, 5, (52, 116, 56))
    rect(682, 484, 832, 518, (214, 69, 65))
    rect(682, 484, 832, 496, (240, 120, 110))
    eyes(757, 566, 26, 9, look=-6)
    line(724, 534, 750, 546, 9, INK)
    line(790, 534, 764, 546, 9, INK)
    ellipse(757, 600, 16, 10, INK)
    line(716, 712, 710, 742, 15, INK)
    line(798, 712, 804, 742, 15, INK)

    # THE CAKE, centre stage, huge bite missing, hands up
    ellipse(512, 724, 196, 30, (210, 224, 236))       # plate
    ellipse(512, 716, 196, 30, (248, 252, 255))
    rounded(372, 556, 652, 712, 26, (146, 84, 52))    # sponge
    rect(372, 616, 652, 640, CREAM)                   # cream layer
    rounded(372, 520, 652, 592, 30, (244, 114, 152))  # pink frosting
    for dx in range(392, 650, 42):                    # drips
        ellipse(dx, 592, 15, 22, (244, 114, 152))
    for cx_ in (420, 500):                            # cherries
        circle(cx_, 516, 24, (206, 32, 58))
        circle(cx_ - 8, 507, 7, (255, 170, 180))
        line(cx_, 494, cx_ + 14, 470, 6, (90, 60, 40))
    # A huge bite is missing from the top-right corner. Sponge-coloured
    # scoops sit a little lower than the fridge-coloured scoops over
    # them, leaving a pale crescent of exposed cake along every tooth
    # mark. Nobody touched it. The crumbs are a coincidence.
    for bx, by, br in ((566, 528, 34), (606, 522, 38), (642, 540, 36),
                       (648, 584, 30)):
        circle(bx, by, br, (255, 220, 172))
    for bx, by, br in ((566, 510, 32), (606, 502, 36), (646, 520, 34),
                       (664, 566, 30)):
        circle(bx, by, br, (243, 241, 216))
    for bx, by, br in ((578, 544, 6), (616, 540, 6), (640, 574, 5)):
        circle(bx, by, br, (200, 140, 84))
    # repaint the shelf and the pickle lid over the bite scoops, so
    # the scoops read as missing cake, not as a pale blob in front
    rect(520, 470, 856, 486, (170, 198, 214))
    rect(520, 486, 856, 492, (120, 150, 176))
    rect(682, 484, 832, 518, (214, 69, 65))
    rect(682, 484, 832, 496, (240, 120, 110))
    # guilty face: eyes darting away from the bite, wobbly mouth
    eyes(486, 648, 34, 12, look=-8, worried=True)
    for i in range(5):
        line(452 + i * 18, 692 + (8 if i % 2 else -4),
             470 + i * 18, 692 + (-4 if i % 2 else 8), 7, INK)
    # crumbs on its face + a crumb trail on the shelf
    for cx_, cy_, cr in ((560, 676, 8), (584, 660, 6), (540, 694, 6),
                         (660, 706, 9), (706, 718, 7), (752, 710, 6),
                         (420, 700, 6)):
        circle(cx_, cy_, cr, (146, 84, 52))
    # hands up, surrendering — kept inside the cake's own silhouette
    # so they never tangle with the accusers' pointing arms
    arm(388, 626, 348, 540)
    # sweat drops
    for sx, sy in ((392, 596), (362, 630)):
        poly([(sx, sy - 22), (sx - 12, sy + 8), (sx + 12, sy + 8)],
             (110, 190, 240))
        circle(sx, sy + 8, 12, (110, 190, 240))
    # the accusers' pointing arms, drawn last so the fingers land
    # right on the cake and read at thumbnail size
    point_arm(326, 612, 392, 594)
    point_arm(694, 618, 646, 596)

    # ---- bottom shelf: eggs in a carton, gasping witnesses ----
    rounded(330, 820, 694, 892, 16, (214, 196, 170))
    rect(330, 820, 694, 846, (196, 176, 146))
    for i, ex in enumerate((392, 472, 552, 632)):
        ellipse(ex, 806, 34, 44, (255, 250, 240))
        eyes(ex, 798, 13, 6)
        ellipse(ex, 826, 9, 12, INK)  # gasp
    # a lone broccoli hiding behind the eggs
    line(246, 892, 246, 830, 22, (140, 196, 120))
    for bx, by, br in ((246, 800, 44), (208, 824, 32), (284, 824, 32)):
        circle(bx, by, br, (62, 146, 74))
    eyes(246, 806, 15, 6)
    # ketchup bottle, right, wearing sunglasses, too cool
    rounded(756, 776, 830, 892, 18, (206, 44, 44))
    poly([(770, 776), (816, 776), (804, 736), (782, 736)], (206, 44, 44))
    rect(780, 716, 806, 740, (250, 240, 220))
    rounded(760, 806, 826, 836, 10, INK)
    line(742, 812, 762, 818, 7, INK)
    line(844, 812, 824, 818, 7, INK)
    ellipse(793, 862, 14, 7, (255, 220, 200))

    # cold mist curling out at the bottom
    for mx, my, mr in ((300, 906, 90), (512, 922, 120), (724, 906, 90)):
        ellipse(mx, my, mr, 26, (220, 240, 255), 0.20)

    # door edge on the right, swung open toward viewer
    poly([(906, 90), (980, 150), (980, 880), (906, 930)], (150, 166, 190))
    poly([(920, 140), (962, 180), (962, 830), (920, 872)], (196, 216, 232))
    rect(936, 300, 956, 560, (110, 128, 154))


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += px[y * W * 3:(y + 1) * W * 3]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    draw()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    size = write_png(os.path.join(out_dir, "entry.png"))
    print(f"entry.png {W}x{H} {size} bytes")


if __name__ == "__main__":
    main()
