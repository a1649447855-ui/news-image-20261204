"""Sum up 4 December 2026's world news in one image.

Draws a 1024x1024 newspaper front page with six stories from
Friday 4 December 2026 and writes it to entry.png in the output
directory given by MAKEFUN_OUTPUT_DIR (default /output).

Pure standard library (zlib + struct), deterministic, no network:
the same run always produces the same bytes.
"""

import os
import struct
import zlib

W, H = 1024, 1024

# --- 5x7 bitmap font ('#' = ink) -------------------------------------------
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
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
}

PAPER = (247, 243, 232)
INK = (26, 32, 48)
NAVY = (18, 38, 74)
RED = (178, 44, 36)
TEAL = (14, 110, 110)
GOLD = (176, 132, 24)
GREY = (90, 92, 100)
CARD = (255, 255, 255)

STORIES = [
    ("1", RED, "KYIV MOURNS",
     "Kyiv holds a day of mourning after three days of Russian strikes "
     "killed 13 or more. Zelenskyy presses allies for air defences."),
    ("2", TEAL, "MINES IN HORMUZ",
     "Iran claims more tankers hit sea mines in the Strait of Hormuz. "
     "Maritime monitors have not verified the claim."),
    ("3", NAVY, "KIM RETURNS HOME",
     "Kim Jong Un returns by armoured train at dawn after a state visit "
     "to China and talks with Xi Jinping."),
    ("4", GOLD, "US JOBS DUE",
     "Markets await the US November jobs report, the last labour reading "
     "before the Fed decision on 9 December."),
    ("5", RED, "ITALY ON STRIKE",
     "A general strike halts rail, transport and schools across Italy."),
    ("6", TEAL, "NEPAL DEAD TOLL",
     "Nepal declares 3,915 missing people dead, raising the August "
     "glacier flood toll to 5,366."),
]


def text_width(text, scale):
    return sum(6 * scale for _ in text) - scale


def wrap(text, scale, max_w):
    words, lines, cur = text.split(), [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * w * h)

    def rect(self, x, y, w, h, color):
        for yy in range(max(0, y), min(self.h, y + h)):
            base = (yy * self.w + max(0, x)) * 3
            for xx in range(max(0, x), min(self.w, x + w)):
                i = (yy * self.w + xx) * 3
                self.px[i:i + 3] = bytes(color)

    def text(self, x, y, text, scale, color):
        cx = x
        for ch in text.upper():
            glyph = FONT.get(ch, FONT[" "])
            for r, row in enumerate(glyph):
                for c, bit in enumerate(row):
                    if bit == "1":
                        self.rect(cx + c * scale, y + r * scale,
                                  scale, scale, color)
            cx += 6 * scale
        return cx

    def text_block(self, x, y, text, scale, color, max_w, leading):
        cy = y
        for line in wrap(text, scale, max_w):
            self.text(x, cy, line, scale, color)
            cy += 7 * scale + leading
        return cy


def chunk(tag, data):
    out = struct.pack(">I", len(data)) + tag + data
    return out + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)


def encode_png(canvas):
    raw = bytearray()
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.px[y * canvas.w * 3:(y + 1) * canvas.w * 3]
    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


def draw():
    cv = Canvas(W, H, PAPER)
    # Header band.
    cv.rect(0, 0, W, 148, NAVY)
    cv.text(32, 28, "4 DECEMBER 2026", 6, (255, 255, 255))
    cv.text(32, 96, "WORLD NEWS IN ONE PICTURE", 3, (214, 196, 120))
    cv.rect(0, 148, W, 4, RED)
    # Story grid: 2 columns x 3 rows.
    margin, gap = 24, 16
    col_w = (W - 2 * margin - gap) // 2
    row_h = 236
    top = 172
    for i, (num, accent, head, body) in enumerate(STORIES):
        col, row = i % 2, i // 2
        x = margin + col * (col_w + gap)
        y = top + row * (row_h + gap)
        cv.rect(x, y, col_w, row_h, CARD)
        cv.rect(x, y, col_w, 8, accent)
        cv.rect(x + 16, y + 24, 44, 44, accent)
        cv.text(x + 28, y + 34, num, 4, (255, 255, 255))
        cv.text(x + 76, y + 30, head, 3, INK)
        cv.text_block(x + 16, y + 92, body, 2, GREY, col_w - 32, 6)
    # Footer band.
    cv.rect(0, H - 56, W, 56, NAVY)
    cv.text(32, H - 44, "FRONT PAGE - FRIDAY 4 DECEMBER 2026", 2,
            (255, 255, 255))
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    png = encode_png(draw())
    with open(path, "wb") as f:
        f.write(png)
    print(f"Wrote {path} ({len(png)} bytes, 1024x1024)")


if __name__ == "__main__":
    main()
