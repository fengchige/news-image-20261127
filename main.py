"""Sum up 27 November 2026's world news in one image.

Pure standard library: no network, no third-party packages, no system
fonts, no clock, no randomness. The program draws a newspaper-style
infographic with a small built-in 5x7 bitmap font and writes exactly
one file, output.png, into the directory named by MAKEFUN_OUTPUT_DIR
(or ./output when that variable is unset).

Round 1: drawing engine, PNG writer, header, the three lead stories
and the day-in-numbers strip.
Round 2: taller canvas and a two-row grid with stories 4-13.
Round 3: final section with stories 14-37, a date check and a
note on how sure each claim is; canvas grows to fit it all.
"""
import os
import struct
import zlib

W = 1600
H = 1480

NAVY = (15, 42, 74)
RED = (178, 34, 34)
GOLD = (212, 175, 55)
DARK = (20, 20, 20)
GREY = (90, 90, 90)
LIGHT = (238, 240, 243)
WHITE = (255, 255, 255)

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
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11110", "00001", "00001", "01110", "00001", "00001", "11110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
}


def fill(x, y, w, h, color):
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    row = bytes(color) * (x1 - x0)
    for yy in range(y0, y1):
        i = (yy * W + x0) * 3
        PIX[i:i + (x1 - x0) * 3] = row


def circle(cx, cy, r, color):
    for dy in range(-r, r + 1):
        dx = int((r * r - dy * dy) ** 0.5)
        fill(cx - dx, cy + dy, 2 * dx + 1, 1, color)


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
    for line in wrap(text, scale, max_w):
        draw_text(x, y, line, scale, color)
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
    png += chunk(b"IDAT", zlib.compress(raw, 6))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


TOP = [
    ("1", "GULF OF OMAN - IRAN WAR",
     "US SAYS IT DISABLED A BLOCKADE RUNNER",
     "A strike hit the stern of the Pacific Archer, out of Bandar Abbas; its crew is unharmed.",
     "WHY IT MATTERS: 6th ship disabled since July.",
     "US Central Command - AP - DW"),
    ("2", "SHANGHAI - MARKETS",
     "BEIJING'S PLEDGE SENDS CHINESE SHARES SOARING",
     "A State Council pledge lifts the CSI 300 4.2%, its best day since October 2024.",
     "WHY IT MATTERS: Beijing backs its market.",
     "State Council via Xinhua - CNBC"),
    ("3", "WELLINGTON - ELECTION",
     "FINAL COUNT LEAVES LUXON ONE SEAT SHORT",
     "National, ACT and NZ First hold 65 of 130 seats; the Opportunity Party's 7 MPs decide.",
     "WHY IT MATTERS: Another vote is possible.",
     "Electoral Commission - RNZ - BBC"),
]

NUMBERS = [
    ("65 OF 130", "COALITION SEATS; 66 NEEDED"),
    ("+4.2%", "CSI 300 IN ONE DAY"),
    ("155", "DRONES FIRED; 110 DOWNED"),
    ("556BN EUR", "GERMANY'S 2027 BUDGET"),
    ("16", "HUNGER HOTSPOTS, UP FROM 13"),
]

GRID = [
    ("4", "UKRAINE - WAR", "RUSSIAN DRONES HIT RAIL AND POWER",
     "110 of 155 downed; 9 regions hit; 4 killed, 3 in Nizhyn.",
     "Ukrainian Air Force - Ukrinform"),
    ("5", "SEVERODVINSK - DEFENCE", "PUTIN COMMISSIONS A ZIRCON-ARMED SUB",
     "Nuclear boat Perm is the first with Zircons fitted as standard.",
     "Kremlin - Al Jazeera"),
    ("6", "BERLIN - BUDGET", "GERMANY'S PARLIAMENT BACKS A 556BN EUR BUDGET",
     "Passed 317-280; new borrowing of 210.4bn EUR is second only to 2021's.",
     "Bundestag - Euronews - DW"),
    ("7", "MOMBASA - JUSTICE", "STARVATION-CULT PASTOR CONVICTED IN KENYA",
     "Paul Mackenzie is guilty of manslaughter in 123 deaths.",
     "Mombasa court - BBC - Al Jazeera"),
    ("8", "OTTAWA - RIGHTS", "CANADA'S TOP COURT UPHOLDS MOST OF BILL 21",
     "Quebec's religious-symbol ban for some public staff stands.",
     "Supreme Court of Canada - CBC"),
    ("9", "ROME - HUNGER", "HUNGER SET TO DEEPEN IN 16 HOTSPOTS, UN SAYS",
     "Gravest in Sudan, South Sudan, Somalia, N. Nigeria, Yemen.",
     "FAO - WFP - CBC"),
    ("10", "GAZA CITY - WAR", "STRIKE ON GAZA MSF CLINIC KILLS 2 STAFF",
     "MSF calls it a direct hit; Israel says the two were Hamas fighters.",
     "MSF - Israeli military - BBC"),
    ("11", "NEW DELHI - POLITICS", "INDIA'S CABINET BACKS A 50% BIGGER PARLIAMENT",
     "Lok Sabha seats would rise by half, with a 33% quota for women.",
     "The Hindu - Reuters"),
    ("12", "TOKYO - SPORT", "MALININ SKATES TO A WORLD-RECORD 114.81",
     "His short programme beats Nathan Chen's 113.97 from 2022.",
     "ISU - Japan Times"),
    ("13", "MEXICO CITY - DIPLOMACY", "MEXICO PROTESTS A US TIP LINE ON CARTELS",
     "Sheinbaum: ties mean coordination, not subordination.",
     "Mexican presidency - Al Jazeera"),
]

MORE = [
    "14 LONDON - CYBER INCIDENT SHUTS BENEFIT SITES",
    "15 PARIS - Q3 OUTPUT REVISED DOWN TO -0.2%",
    "16 MADRID - LAST RALLIES BEFORE SUNDAY'S VOTE",
    "17 EL HIERRO - AT LEAST 8 DEAD ON A MIGRANT BOAT",
    "18 BELGRADE - STUDENT LIST RUNS CHEMIST SALIC",
    "19 NORWAY - NORSE ATLANTIC FILES FOR BANKRUPTCY",
    "20 ST PETERSBURG - 45 UKRAINIAN DRONES DOWNED",
    "21 BEIRUT - PM: PLAN TO KEEP UNIFIL AT WORK",
    "22 TAIZ - SAUDI STRIKE KILLS 11, HOUTHIS SAY",
    "23 JERUSALEM - EISENKOT SAYS LIKUD STALLS TALKS",
    "24 BAGHDAD - TRUMP BACKS OIL-SMUGGLING CURBS",
    "25 LUBERO - UGANDA TO PULL ITS TROOPS OUT",
    "26 NAIROBI - OBADO GETS 25 YEARS FOR MURDER",
    "27 ISLAMABAD - MECCA PACT REBUKES THE HOUTHIS",
    "28 TAIPEI - POLL EVE; 30 CHINESE AIRCRAFT NEAR",
    "29 BEIJING - INDUSTRIAL PROFITS UP 20.1%",
    "30 HANOI - INDONESIA GETS A CPTPP ENTRY PATH",
    "31 CANBERRA - SANCTIONS OVER IRAN-BACKED ARSON",
    "32 BRISBANE - OVERTON'S 5-12 ROUTS AUSTRALIA",
    "33 NEW YORK - DOW'S BEST WEEK SINCE 2022",
    "34 WASHINGTON - AIR FORCE CLOUD BREACH REPORTED",
    "35 CALIFORNIA - OPENAI COUNTERSUES APPLE",
    "36 SAN JUAN - THOUSANDS PROTEST POWER BILLS",
    "37 COSTA RICA - UN URGES IT TO ADMIT ALBANESE",
]


def draw_header():
    fill(0, 0, W, 118, NAVY)
    draw_text(20, 14, "THE DAY'S NEWS, WORLDWIDE", 2, GOLD)
    right = "37 STORIES - 11 REGIONS - 19 FIELDS"
    draw_text(W - 20 - text_width(right, 2), 14, right, 2, GOLD)
    draw_centered("FRIDAY 27 NOVEMBER 2026", 42, 6, WHITE)
    draw_centered("US SAYS IT DISABLED A BLOCKADE RUNNER - CHINESE SHARES SOAR - NZ COALITION FALLS A SEAT SHORT", 124, 2, RED)
    fill(0, 152, W, 26, NAVY)
    draw_centered("01:00 NZ FINAL COUNT - 07:00 SHANGHAI CLOSE - 11:35 MALININ RECORD - 17:22 US SHIP STRIKE - 18:00 WALL ST CLOSE", 158, 2, WHITE)


def draw_top_stories():
    for i, (num, region, headline, body, why, source) in enumerate(TOP):
        x = 20 + i * 520
        y = 196
        fill(x, y, 500, 268, LIGHT)
        circle(x + 20, y + 22, 16, RED)
        draw_text(x + 13, y + 13, num, 2, WHITE)
        draw_text(x + 44, y + 14, region, 2, RED)
        yy = para(x + 16, y + 48, headline, 3, DARK, 468)
        yy = para(x + 16, yy + 6, body, 2, DARK, 468)
        yy = para(x + 16, yy + 6, why, 2, RED, 468)
        draw_text(x + 16, y + 236, source, 2, GREY)


def draw_numbers():
    draw_text(20, 486, "THE DAY IN NUMBERS", 3, NAVY)
    for i, (big, label) in enumerate(NUMBERS):
        x = 20 + i * 316
        fill(x, 516, 300, 104, LIGHT)
        draw_text(x + 16, 532, big, 4, RED)
        para(x + 16, 576, label, 2, DARK, 268)


def draw_grid():
    for i, (num, region, headline, body, source) in enumerate(GRID):
        x = 20 + (i % 5) * 316
        y = 640 + (i // 5) * 220
        fill(x, y, 300, 200, LIGHT)
        circle(x + 18, y + 20, 14, RED)
        draw_text(x + 12, y + 12, num, 2, WHITE)
        draw_text(x + 40, y + 13, region, 2, RED)
        yy = para(x + 12, y + 42, headline, 2, DARK, 276)
        yy = para(x + 12, yy + 4, body, 2, DARK, 276)
        draw_text(x + 12, y + 176, source, 1, GREY)


def draw_more():
    draw_text(20, 1096, "ALSO ON FRIDAY 27 NOVEMBER: 24 MORE STORIES, BY REGION", 3, NAVY)
    for i, item in enumerate(MORE):
        x = 20 if i < 12 else 820
        y = 1132 + (i % 12) * 18
        draw_text(x, y, item, 2, DARK)


def draw_footer():
    y = 1360
    draw_text(20, y, "DATE CHECK", 2, RED)
    y = para(20, y + 22, "LEFT OUT, FROM AN EARLIER DAY: KUWAIT DRONE DEATHS THU 26; EU BUDGET SUMMIT FAILURE THU 20; US STORM OUTAGES THU 26; NIGER SANAM ATTACK THU 26; IBIZA TANKER THU 26; VENEZUELA REPEAL PLEDGE THU 26; BANK OF KOREA HIKE THU 26; MACY'S PARADE DELAY WED 25; US TARIFF PLAN WED 25; CAIRO TANKER FIRE WED 25.", 2, DARK, 1560)
    y = para(20, y + 4, "LEFT OUT, NOT YET HAPPENED: TAIWAN LOCAL ELECTIONS SAT 28; VICTORIA STATE ELECTION SAT 28; SPAIN'S GENERAL ELECTION SUN 29.", 2, DARK, 1560)
    y = para(20, y + 4, "HOW SURE: OFFICIAL AN AUTHORITY'S OWN WORD OR COUNT - REPORTED CARRIED BY NAMED OUTLETS - ON RECORD A NAMED PERSON SAID IT - CLAIM ONE SIDE'S WORD, UNVERIFIED - ALL 37 STORIES: FRI 27 NOV 2026, UTC. DRAWN SCENES, NOT PHOTOS.", 2, GREY, 1560)


def main():
    draw_header()
    draw_top_stories()
    draw_numbers()
    draw_grid()
    draw_more()
    draw_footer()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "output.png")
    write_png(path)
    print("WROTE " + path)


if __name__ == "__main__":
    main()
