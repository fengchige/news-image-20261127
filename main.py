"""Sum up 27 November 2026's world news in one image.

Round 1: drawing engine, PNG writer, 5x7 font, header, lead story
with a drawn scene, two second stories, a six-story grid, the
day-in-numbers strip and the footer. Canvas is 1024x1024, the file
is at most 1 MiB. Python 3.13, standard library only, no network,
fully deterministic: same input, same bytes, every run.
"""
import os
import struct
import zlib

W = 1024
H = 1024

NAVY = (13, 38, 66)
INK = (24, 24, 24)
RED = (178, 34, 34)
GOLD = (198, 158, 40)
PAPER = (247, 246, 240)
LIGHT = (233, 237, 241)
GREY = (105, 105, 105)
WHITE = (255, 255, 255)
BLUE = (52, 110, 168)
SEA = (28, 84, 128)

PIX = bytearray(b"\xff" * (W * H * 3))

FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "%": ("11001", "10010", "00100", "01000", "10011", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
}


def fill(x, y, w, h, color):
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    r, g, b = color
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x1 - x0):
            PIX[base + xx * 3:base + xx * 3 + 3] = bytes((r, g, b))


def circle(cx, cy, r, color):
    for dy in range(-r, r + 1):
        dx = int((r * r - dy * dy) ** 0.5)
        fill(cx - dx, cy + dy, 2 * dx + 1, 1, color)


def line(x0, y0, x1, y1, color, thick=1):
    dx = x1 - x0
    dy = y1 - y0
    steps = max(abs(dx), abs(dy), 1)
    for i in range(steps + 1):
        x = x0 + dx * i // steps
        y = y0 + dy * i // steps
        fill(x, y, thick, thick, color)


def text_width(text, scale):
    return len(text) * 6 * scale


def draw_text(x, y, text, scale, color):
    cx = x
    for ch in text.upper():
        glyph = FONT.get(ch, FONT[" "])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "1":
                    fill(cx + col * scale, y + row * scale, scale, scale, color)
        cx += 6 * scale
    return cx


def draw_centered(text, y, scale, color):
    draw_text((W - text_width(text, scale)) // 2, y, text, scale, color)


def wrap(text, scale, max_w):
    per_line = max(1, max_w // (6 * scale))
    lines = []
    for word in text.split(" "):
        while len(word) > per_line:
            lines.append(word[:per_line])
            word = word[per_line:]
        if lines and len(lines[-1]) + 1 + len(word) <= per_line:
            lines[-1] = lines[-1] + " " + word
        else:
            lines.append(word)
    return lines


def para(x, y, text, scale, color, max_w):
    for ln in wrap(text, scale, max_w):
        draw_text(x, y, ln, scale, color)
        y += 9 * scale
    return y


def chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))


def write_png(path):
    raw = b"".join(b"\x00" + bytes(PIX[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(raw, 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


LEAD = ("1", "STRAIT OF HORMUZ - IRAN WAR",
        "TWO TANKERS HIT MINES AND CATCH FIRE",
        "Blasts near Oman's Khasab port and in the strait as the "
        "US-Israel war on Iran widens.",
        "WHY IT MATTERS: BRENT CRUDE NEARS $97 A BARREL.",
        "IRGC - AL JAZEERA - AP")

DUO = [
    ("2", "SHANGHAI - MARKETS",
     "CHINESE SHARES SOAR",
     "CSI 300 jumps 4.2%, its best day in about two years, on a "
     "State Council pledge of more backing.",
     "STATE COUNCIL VIA XINHUA - CNBC"),
    ("3", "WELLINGTON - ELECTION",
     "LUXON ONE SEAT SHORT",
     "Final count: the coalition holds 65 of 130 seats; 7 "
     "Opportunity MPs now decide the next government.",
     "ELECTORAL COMMISSION - RNZ - BBC"),
]

GRID = [
    ("4", "UKRAINE - WAR", "ZELENSKY WARNS OF A NEW MASS STRIKE",
     "Russia readies another mass attack; 155 drones fired overnight, 110 downed.",
     "UKRAINIAN AIR FORCE - BBC"),
    ("5", "GAZA CITY - WAR", "STRIKE ON MSF CLINIC KILLS TWO",
     "WHO chief calls it outrageous; Israel says the two were fighters.",
     "MSF - WHO - BBC"),
    ("6", "BERLIN - BUDGET", "GERMANY PASSES A 556BN EURO BUDGET",
     "Bundestag backs 2027 spending 317-280; borrowing second only to 2021.",
     "BUNDESTAG - EURONEWS - DW"),
    ("7", "US EAST - WEATHER", "THANKSGIVING STORM CUTS POWER",
     "High winds and floods hit the East; nearly 400 flights cancelled.",
     "FLIGHTAWARE - NDTV"),
    ("8", "MEXICO CITY - DIPLOMACY", "MEXICO PROTESTS A US DEA TIP LINE",
     "Sheinbaum files a formal complaint over a tip line on traffickers.",
     "MEXICAN PRESIDENCY - AL JAZEERA"),
    ("9", "ROME - KUWAIT", "ITALY BLAMES IRAN FOR KUWAIT ATTACK",
     "Rome says its inquiry points to an Iranian-made drone; Tehran denies it.",
     "ITALIAN FM - AL JAZEERA"),
]

NUMBERS = [
    ("2", "TANKERS HIT BY MINES"),
    ("+4.2%", "CSI 300 IN ONE DAY"),
    ("65/130", "NZ COALITION SEATS"),
    ("724,000", "WITHOUT POWER IN THE US"),
]


def draw_header():
    fill(0, 0, W, 128, NAVY)
    draw_centered("THE DAY'S NEWS, WORLDWIDE", 14, 2, GOLD)
    draw_centered("FRIDAY 27 NOVEMBER 2026", 40, 5, WHITE)
    draw_centered("IRAN WAR WIDENS - CHINESE SHARES SOAR - NZ COALITION A SEAT SHORT",
                  96, 2, GOLD)


def draw_ship_scene(x, y, w, h):
    # A drawn scene, not a photo: a tanker on the strait under a burst.
    fill(x, y, w, h, SEA)
    fill(x, y + h - 26, w, 26, NAVY)
    for wx in range(x + 10, x + w - 10, 46):
        line(wx, y + h - 18, wx + 24, y + h - 18, WHITE, 2)
        line(wx + 8, y + h - 8, wx + 32, y + h - 8, WHITE, 2)
    # hull
    fill(x + 30, y + h - 62, w - 60, 36, INK)
    fill(x + 30, y + h - 62, w - 60, 6, RED)
    # bridge and funnel, with smoke
    fill(x + w - 90, y + h - 96, 44, 34, WHITE)
    fill(x + 60, y + h - 92, 18, 30, GOLD)
    circle(x + 69, y + h - 100, 7, GREY)
    circle(x + 78, y + h - 112, 9, GREY)
    # burst above the ship
    cx, cy = x + w // 2, y + 42
    for dx, dy in ((0, -34), (24, -24), (34, 0), (24, 24), (0, 34),
                   (-24, 24), (-34, 0), (-24, -24), (12, -32), (-12, 32)):
        line(cx, cy, cx + dx, cy + dy, GOLD, 4)
    circle(cx, cy, 12, RED)
    circle(cx, cy, 6, GOLD)


def draw_lead():
    num, region, headline, body, why, source = LEAD
    fill(20, 136, 984, 232, LIGHT)
    circle(52, 164, 18, RED)
    draw_text(45, 155, num, 2, WHITE)
    draw_text(80, 156, region, 2, RED)
    yy = para(36, 192, headline, 4, INK, 600)
    yy = para(36, yy + 8, body, 2, INK, 600)
    yy = para(36, yy + 8, why, 2, RED, 600)
    draw_text(36, 344, source, 2, GREY)
    draw_ship_scene(668, 152, 320, 200)


def draw_duo():
    for i, (num, region, headline, body, source) in enumerate(DUO):
        x = 20 + i * 496
        y = 376
        fill(x, y, 484, 164, LIGHT)
        circle(x + 28, y + 26, 15, RED)
        draw_text(x + 22, y + 18, num, 2, WHITE)
        draw_text(x + 50, y + 19, region, 2, RED)
        yy = para(x + 14, y + 46, headline, 3, INK, 456)
        yy = para(x + 14, yy + 4, body, 2, INK, 456)
        draw_text(x + 14, y + 142, source, 1, GREY)


def draw_grid():
    for i, (num, region, headline, body, source) in enumerate(GRID):
        x = 20 + (i % 2) * 496
        y = 548 + (i // 2) * 108
        fill(x, y, 484, 100, LIGHT)
        circle(x + 24, y + 22, 13, RED)
        draw_text(x + 19, y + 15, num, 2, WHITE)
        draw_text(x + 44, y + 15, region, 2, RED)
        yy = para(x + 12, y + 38, headline, 2, INK, 460)
        yy = para(x + 12, yy + 2, body, 2, INK, 460)


def draw_numbers():
    draw_text(20, 880, "THE DAY IN NUMBERS", 3, NAVY)
    for i, (big, label) in enumerate(NUMBERS):
        x = 20 + i * 248
        fill(x, 908, 236, 56, LIGHT)
        draw_text(x + 12, 918, big, 3, RED)
        draw_text(x + 12, 944, label, 1, INK)


def draw_footer():
    draw_text(20, 980,
              "DRAWN SCENES, NOT PHOTOGRAPHS. ALL EVENTS FRIDAY 27 NOVEMBER 2026.",
              2, INK)
    draw_text(20, 1000,
              "SOURCES: AP - REUTERS - AL JAZEERA - BBC - DW - RNZ - XINHUA - CNBC",
              1, GREY)


def main():
    fill(0, 0, W, H, PAPER)
    draw_header()
    draw_lead()
    draw_duo()
    draw_grid()
    draw_numbers()
    draw_footer()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(path)
    print("WROTE " + path + " " + str(size) + " BYTES")


if __name__ == "__main__":
    main()
