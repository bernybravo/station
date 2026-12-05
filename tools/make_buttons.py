"""Draws the sleep buttons, one per art style.

Run from the project folder:  python tools/make_buttons.py
Output: assets_small/ui/sleep_classic.png and sleep_neon.png (112x72, transparent corners)
"""
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

OUT = Path(__file__).resolve().parent.parent / "assets_small" / "ui"
W, H, SCALE = 56, 36, 2

Z_BIG = ["11111", "00010", "00100", "01000", "11111"]
Z_SMALL = ["1111", "0010", "0100", "1111"]


def stamp(d, x, y, rows, color):
    for j, row in enumerate(rows):
        for i, bit in enumerate(row):
            if bit == "1":
                d.point((x + i, y + j), fill=color)


def moon_mask(x, y, r):
    """A crescent: one circle with a second circle cut out of it."""
    mask = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(mask)
    d.ellipse((x, y, x + 2 * r, y + 2 * r), fill=255)
    d.ellipse((x + r - 1, y - 3, x + 3 * r - 1, y + 2 * r - 3), fill=0)
    return mask


def classic():
    """A little shopfront: striped awning, dark sign, warm light."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    ink, sign = (30, 22, 38, 255), (46, 32, 62, 255)
    red, cream, gold = (206, 66, 62, 255), (248, 234, 206, 255), (255, 214, 112, 255)
    d.rounded_rectangle((0, 0, W - 1, H - 1), radius=4, fill=ink)
    d.rectangle((2, 9, W - 3, H - 3), fill=sign)
    d.rectangle((2, H - 6, W - 3, H - 3), fill=gold)            # lit window sill
    for x in range(5, W - 3, 7):
        d.line((x, H - 6, x, H - 3), fill=(214, 160, 80, 255))
    for i, x in enumerate(range(2, W - 2, 4)):                   # awning with scalloped edge
        color = red if i % 2 == 0 else cream
        right = min(x + 3, W - 3)
        d.rectangle((x, 2, right, 8), fill=color)
        d.rectangle((x + 1, 9, right - 1, 9), fill=color)
    img.paste(gold, (0, 0), moon_mask(9, 14, 7))
    d = ImageDraw.Draw(img)
    stamp(d, 29, 19, Z_BIG, cream)
    stamp(d, 38, 13, Z_SMALL, cream)
    d.point((24, 14), fill=gold)
    d.point((47, 23), fill=gold)
    return img.resize((W * SCALE, H * SCALE), Image.NEAREST)


def neon():
    """A dark panel with glowing tubes, like the DETROIT sign."""
    panel = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(panel).rounded_rectangle((1, 1, W - 2, H - 2), radius=6, fill=(20, 10, 40, 235))
    cyan, pink, white = (80, 232, 255, 255), (255, 84, 196, 255), (226, 252, 255, 255)

    tubes = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(tubes)
    d.rounded_rectangle((3, 3, W - 4, H - 4), radius=5, outline=cyan)
    tubes.paste(pink, (0, 0), moon_mask(10, 11, 7))
    d = ImageDraw.Draw(tubes)
    stamp(d, 30, 18, Z_BIG, white)
    stamp(d, 40, 10, Z_SMALL, cyan)
    d.point((25, 10), fill=pink)
    d.point((46, 25), fill=pink)

    big = (W * SCALE, H * SCALE)
    panel, tubes = panel.resize(big, Image.NEAREST), tubes.resize(big, Image.NEAREST)
    glow = tubes.filter(ImageFilter.GaussianBlur(4))
    glow.putalpha(ImageChops.multiply(glow.getchannel("A").point(lambda a: min(255, a * 2)),
                                      panel.getchannel("A")))
    panel.alpha_composite(glow)
    panel.alpha_composite(tubes)
    return panel


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, make in (("classic", classic), ("neon", neon)):
        make().save(OUT / f"sleep_{name}.png")
        print(f"assets_small/ui/sleep_{name}.png")
