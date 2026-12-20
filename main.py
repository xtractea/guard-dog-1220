"""World's worst guard dog: a snack heist, drawn with the stdlib only.

Renders entry.png (960x720) with a hand-written PNG encoder - no Pillow.
The dog is not stopping the raccoon. The dog is helping.
"""
import os
import struct
import zlib
from pathlib import Path

W, H = 960, 720
PIXELS = bytearray(W * H * 3)

# 3x5 bitmap glyphs, one string per row.
FONT = {
    "A": ("010", "101", "111", "101", "101"),
    "B": ("110", "101", "110", "101", "110"),
    "C": ("011", "100", "100", "100", "011"),
    "D": ("110", "101", "101", "101", "110"),
    "E": ("111", "100", "110", "100", "111"),
    "F": ("111", "100", "110", "100", "100"),
    "G": ("011", "100", "101", "101", "011"),
    "H": ("101", "101", "111", "101", "101"),
    "I": ("111", "010", "010", "010", "111"),
    "K": ("101", "110", "100", "110", "101"),
    "L": ("100", "100", "100", "100", "111"),
    "N": ("1001", "1101", "1011", "1001", "1001"),
    "O": ("010", "101", "101", "101", "010"),
    "P": ("110", "101", "110", "100", "100"),
    "R": ("110", "101", "110", "101", "101"),
    "S": ("011", "100", "010", "001", "110"),
    "T": ("111", "010", "010", "010", "010"),
    "U": ("101", "101", "101", "101", "111"),
    "W": ("10001", "10001", "10101", "10101", "01010"),
    "Y": ("101", "101", "010", "010", "010"),
    "'": ("010", "010", "000", "000", "000"),
    "?": ("110", "001", "010", "000", "010"),
    "!": ("010", "010", "010", "000", "010"),
    " ": ("000", "000", "000", "000", "000"),
}


def put(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        PIXELS[i:i + 3] = bytes(color)


def rect(x0, y0, x1, y1, color):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            put(x, y, color)


def ellipse(cx, cy, rx, ry, color):
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                put(x, y, color)


def circle(cx, cy, r, color):
    ellipse(cx, cy, r, r, color)


def thick_line(x0, y0, x1, y1, width, color):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        x = round(x0 + (x1 - x0) * s / steps)
        y = round(y0 + (y1 - y0) * s / steps)
        circle(x, y, width, color)


def triangle(ax, ay, bx, by, cx, cy, color):
    min_x, max_x = min(ax, bx, cx), max(ax, bx, cx)
    min_y, max_y = min(ay, by, cy), max(ay, by, cy)
    area = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
    if area == 0:
        return
    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            w1 = ((by - cy) * (x - cx) + (cx - bx) * (y - cy)) / area
            w2 = ((cy - ay) * (x - cx) + (ax - cx) * (y - cy)) / area
            if w1 >= 0 and w2 >= 0 and w1 + w2 <= 1:
                put(x, y, color)


def text(x, y, message, scale, color):
    cursor = x
    for ch in message.upper():
        glyph = FONT.get(ch, FONT[" "])
        for row, bits in enumerate(glyph):
            for col, bit in enumerate(bits):
                if bit == "1":
                    rect(cursor + col * scale, y + row * scale,
                         cursor + (col + 1) * scale, y + (row + 1) * scale,
                         color)
        cursor += (len(glyph[0]) + 1) * scale
    return cursor - x


def centered_text(cx, y, message, scale, color):
    width = sum((len(FONT.get(ch, FONT[" "])[0]) + 1) * scale
                for ch in message.upper()) - scale
    text(cx - width // 2, y, message, scale, color)


def cookie(cx, cy, r):
    circle(cx, cy, r, (196, 128, 62))
    circle(cx, cy, r - 3, (222, 160, 92))
    for dx, dy in ((-6, -4), (5, -7), (0, 5), (8, 4), (-9, 6)):
        circle(cx + dx * r // 18, cy + dy * r // 18, max(2, r // 7),
               (90, 50, 25))


def kitchen():
    rect(0, 0, W, H, (255, 238, 198))          # warm wall
    rect(0, 585, W, H, (176, 118, 76))          # floor
    for x in range(0, W, 120):                  # floor planks
        rect(x, 585, x + 4, H, (150, 96, 58))
    rect(0, 0, W, 72, (24, 92, 96))             # title banner
    centered_text(W // 2, 20, "WORLD'S WORST GUARD DOG", 6, (255, 255, 255))
    # Window with a sunny sky, left.
    rect(36, 100, 216, 280, (120, 70, 40))
    rect(48, 112, 204, 268, (150, 214, 245))
    circle(168, 146, 24, (255, 214, 64))
    rect(120, 112, 130, 268, (120, 70, 40))
    rect(48, 184, 204, 194, (120, 70, 40))
    # Wall cabinets, right.
    rect(640, 96, 928, 216, (146, 92, 54))
    for x in (736, 832):
        rect(x, 96, x + 6, 216, (110, 66, 38))
    for x in (716, 812, 908):
        circle(x, 160, 7, (70, 42, 24))
    # Backsplash tiles behind the counter.
    rect(300, 300, 928, 384, (188, 224, 214))
    for x in range(300, 928, 52):
        rect(x, 300, x + 3, 384, (150, 196, 186))
    rect(300, 340, 928, 343, (150, 196, 186))
    # Counter: slab, body, cabinet doors.
    rect(292, 378, 936, 408, (96, 58, 34))
    rect(312, 408, 916, 600, (232, 204, 160))
    for x in (462, 612, 762):
        rect(x, 408, x + 6, 600, (196, 164, 116))
    for x in (440, 590, 740, 884):
        rect(x, 428, x + 34, 438, (120, 84, 50))


def snack_jar():
    # Glass cookie jar on the counter, lid already off.
    rect(804, 252, 920, 380, (190, 228, 240))
    rect(804, 252, 920, 266, (140, 190, 210))
    for cx, cy in ((834, 340), (878, 344), (856, 306), (834, 292),
                   (888, 298)):
        cookie(cx, cy, 20)
    rect(816, 316, 908, 348, (255, 250, 230))
    centered_text(862, 322, "COOKIES", 3, (120, 66, 30))
    ellipse(778, 372, 34, 10, (90, 150, 180))   # lid, discarded
    # A torn-open chip bag leaning on the cabinets, already raided.
    triangle(676, 478, 756, 478, 772, 596, (214, 48, 49))
    triangle(676, 478, 660, 596, 772, 596, (190, 38, 42))
    rect(672, 468, 760, 486, (250, 190, 60))
    centered_text(716, 520, "SNACKS", 3, (255, 255, 255))
    for cx, cy in ((640, 606), (792, 610), (716, 622)):
        ellipse(cx, cy, 18, 8, (250, 214, 110))


def raccoon():
    grey, dark, cream = (128, 132, 140), (52, 54, 62), (238, 236, 228)
    # Striped tail curling up behind, clear of the cookie jar.
    thick_line(676, 336, 738, 318, 19, grey)
    thick_line(710, 326, 734, 320, 20, dark)
    thick_line(738, 318, 764, 282, 17, grey)
    thick_line(752, 300, 764, 282, 18, dark)
    ellipse(628, 302, 66, 82, grey)             # body
    ellipse(628, 322, 40, 56, cream)            # belly
    triangle(586, 168, 606, 128, 622, 172, grey)   # ears
    triangle(640, 172, 658, 128, 678, 168, grey)
    triangle(596, 162, 606, 142, 614, 166, dark)
    triangle(650, 166, 658, 142, 668, 162, dark)
    circle(632, 206, 56, grey)                  # head
    ellipse(632, 202, 50, 21, dark)             # bandit mask
    circle(612, 200, 10, (255, 255, 255))
    circle(652, 200, 10, (255, 255, 255))
    circle(616, 202, 5, (20, 20, 20))           # eyes on the jar
    circle(656, 202, 5, (20, 20, 20))
    ellipse(632, 234, 26, 17, cream)            # muzzle
    ellipse(632, 226, 9, 6, (25, 25, 25))
    thick_line(618, 242, 632, 248, 3, dark)     # guilty grin
    thick_line(632, 248, 648, 240, 3, dark)
    thick_line(680, 286, 798, 282, 13, grey)    # arm into the jar
    circle(802, 282, 15, dark)
    thick_line(580, 300, 540, 348, 13, grey)    # other arm waving
    circle(536, 352, 14, dark)
    ellipse(562, 388, 24, 11, dark)             # foot on the dog's paw
    ellipse(676, 390, 26, 11, dark)             # foot on the counter
    cookie(802, 258, 17)                       # loot, mid-grab


def dog():
    gold, dark, cream = (232, 168, 84), (156, 96, 44), (255, 240, 214)
    thick_line(196, 470, 116, 392, 17, gold)    # wagging tail
    thick_line(116, 392, 96, 356, 13, gold)
    for dx, dy in ((86, 340), (128, 330), (66, 380)):
        thick_line(dx, dy, dx - 16, dy - 18, 4, (120, 120, 120))
    ellipse(308, 508, 138, 96, gold)            # body
    ellipse(332, 532, 92, 64, cream)            # belly
    rect(232, 566, 272, 648, gold)              # back legs
    rect(372, 566, 412, 648, gold)
    ellipse(252, 652, 34, 13, cream)            # paws
    ellipse(392, 652, 34, 13, cream)
    thick_line(392, 492, 540, 418, 21, gold)    # the helpful front leg
    ellipse(562, 410, 36, 15, cream)            # paw boosting the raccoon
    for dx in (-30, 30):
        circle(562 + dx, 402, 8, cream)
    circle(404, 362, 80, gold)                  # head
    ellipse(338, 356, 34, 72, dark)             # floppy ear
    ellipse(462, 392, 52, 34, cream)            # snout
    ellipse(504, 380, 15, 11, (30, 26, 24))     # nose
    circle(424, 338, 9, (30, 26, 24))           # happy eye
    thick_line(404, 316, 440, 310, 5, dark)     # raised brow
    thick_line(452, 408, 492, 402, 5, dark)     # grin
    ellipse(478, 432, 15, 26, (244, 120, 140))  # tongue out
    thick_line(356, 424, 440, 448, 13, (214, 48, 49))  # collar
    circle(404, 452, 11, (250, 200, 60))        # tag


def heart(cx, cy, size, color=(244, 96, 128)):
    circle(cx - size // 2, cy, size // 2, color)
    circle(cx + size // 2, cy, size // 2, color)
    triangle(cx - size, cy + 2, cx + size, cy + 2, cx, cy + size + 6,
             color)


def bubbles():
    # The dog is delighted. Hearts make that legally clear.
    heart(486, 300, 16)
    heart(526, 262, 12)
    heart(452, 252, 11)
    ellipse(222, 168, 168, 52, (255, 255, 255))
    triangle(330, 196, 392, 268, 286, 208, (255, 255, 255))
    centered_text(222, 152, "NEED A BOOST?", 5, (40, 40, 40))
    ellipse(786, 150, 150, 50, (255, 255, 255))
    triangle(706, 182, 660, 150, 740, 196, (255, 255, 255))
    centered_text(786, 134, "YES PLEASE!", 5, (40, 40, 40))


def foreground():
    # Sparkles around the jar: the treasure at the end of the heist.
    for cx, cy in ((748, 238), (902, 244), (892, 392)):
        thick_line(cx - 12, cy, cx + 12, cy, 3, (250, 190, 60))
        thick_line(cx, cy - 12, cx, cy + 12, 3, (250, 190, 60))
    for cx, cy, r in ((150, 664, 20), (700, 656, 22), (838, 676, 18),
                      (520, 684, 16)):
        cookie(cx, cy, r)                       # crumbs of the crime
    rect(330, 618, 640, 672, (250, 244, 220))   # duty sign, ignored
    rect(330, 618, 640, 626, (120, 84, 50))
    centered_text(485, 634, "GUARD DOG ON DUTY", 4, (90, 58, 30))


def render():
    kitchen()
    snack_jar()
    raccoon()
    dog()
    bubbles()
    foreground()


def encode_png():
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw.extend(PIXELS[y * W * 3:(y + 1) * W * 3])

    def chunk(kind, data):
        body = kind + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def output_path():
    if Path("/output").is_dir():
        return Path("/output/entry.png")
    folder = os.environ.get("MAKEFUN_OUTPUT_DIR")
    return Path(folder, "entry.png") if folder else Path("entry.png")


if __name__ == "__main__":
    render()
    target = output_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(encode_png())
    print(f"wrote {target} ({W}x{H})")
