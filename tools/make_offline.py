"""Draws the "No connection" backgrounds: one looping GIF per sun phase.

Run from the project folder:  python tools/make_offline.py
Output: assets_small/backgrounds/offline/<phase>/classic.gif (512x300, 84 frames, 160 ms)
"""
import math
import random
import shutil
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
W, H, SCALE = 256, 150, 2
FRAMES, DURATION = 84, 160
SHOUT = 12          # frames per shout cycle (84 / 12 = 7 shouts per loop)

PHASES = {
    "day": dict(sky=[(64, 150, 232), (96, 176, 240), (140, 204, 244), (184, 226, 248)],
                far=(150, 176, 208), near=(156, 90, 78), window=(190, 214, 236), lit=0.0,
                walk=(184, 178, 188), road=(72, 72, 88), cloud=(244, 248, 255), tint=(1.0, 1.0, 1.0)),
    "night": dict(sky=[(8, 10, 38), (14, 18, 56), (24, 30, 76), (40, 44, 100)],
                  far=(30, 34, 78), near=(54, 46, 96), window=(255, 214, 112), lit=0.45,
                  walk=(76, 78, 132), road=(28, 30, 66), cloud=(52, 56, 108), tint=(0.72, 0.72, 0.95)),
    "sunrise": dict(sky=[(86, 80, 160), (150, 100, 168), (232, 140, 140), (255, 196, 132)],
                    far=(160, 110, 140), near=(176, 90, 72), window=(255, 224, 150), lit=0.15,
                    walk=(214, 170, 160), road=(96, 74, 82), cloud=(255, 190, 160), tint=(1.0, 0.92, 0.86)),
    "sunset": dict(sky=[(58, 26, 90), (132, 38, 116), (222, 76, 104), (255, 150, 84)],
                   far=(96, 44, 108), near=(84, 40, 96), window=(255, 188, 92), lit=0.35,
                   walk=(170, 124, 152), road=(60, 40, 74), cloud=(255, 140, 128), tint=(0.98, 0.84, 0.86)),
}

LETTERS = {
    "N": "10001 11001 11001 10101 10011 10011 10001",
    "O": "01110 10001 10001 10001 10001 10001 01110",
    "C": "01110 10001 10000 10000 10000 10001 01110",
    "E": "11111 10000 10000 11110 10000 10000 11111",
    "T": "11111 00100 00100 00100 00100 00100 00100",
    "I": "11111 00100 00100 00100 00100 00100 11111",
    "!": "00100 00100 00100 00100 00100 00000 00100",
}


def rgb565(c):
    r, g, b = (max(0, min(255, int(v))) for v in c)
    return ((r >> 3) << 3 | r >> 5, (g >> 2) << 2 | g >> 6, (b >> 3) << 3 | b >> 5)


def pixel_text(d, x, y, text, color):
    for ch in text:
        if ch != " ":
            for row, bits in enumerate(LETTERS[ch].split()):
                for col, bit in enumerate(bits):
                    if bit == "1":
                        d.point((x + col, y + row), fill=color)
        x += 6


def scenery(p, phase):
    """Everything that does not move."""
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    rnd = random.Random(7)
    for i, color in enumerate(p["sky"]):
        bottom = i * 26 + 26 if i < len(p["sky"]) - 1 else 116     # last band reaches the sidewalk
        d.rectangle((0, i * 26, W, bottom), fill=rgb565(color))
        if i:
            for x in range(0, W, 2):    # dithered edge between the bands
                d.point((x, i * 26 - 1), fill=rgb565(color))
    if phase == "night":
        for _ in range(60):
            d.point((rnd.randrange(W), rnd.randrange(60)), fill=rgb565((220, 226, 255)))
        d.ellipse((204, 12, 218, 26), fill=rgb565((250, 236, 180)))
        d.ellipse((199, 9, 213, 23), fill=rgb565(p["sky"][0]))
    else:
        sx, sy = {"day": (216, 20), "sunrise": (222, 74), "sunset": (34, 76)}[phase]
        d.ellipse((sx - 10, sy - 10, sx + 10, sy + 10), fill=rgb565((255, 236, 150)))

    # far skyline, with the Renaissance Center cylinders
    for x, w, top in [(0, 20, 62), (22, 16, 74), (116, 22, 70), (140, 14, 58), (232, 24, 66)]:
        d.rectangle((x, top, x + w, 104), fill=rgb565(p["far"]))
    for x, top, w in [(170, 52, 12), (184, 36, 18), (204, 52, 12), (219, 62, 10)]:
        d.rectangle((x, top, x + w, 104), fill=rgb565(p["far"]))
        d.rectangle((x + 2, top - 3, x + w - 2, top), fill=rgb565(p["far"]))
        for yy in range(top + 4, 100, 5):
            for xx in range(x + 2, x + w - 1, 3):
                if rnd.random() < p["lit"]:
                    d.point((xx, yy), fill=rgb565(p["window"]))

    # brick buildings
    for x, w, top in [(4, 54, 76), (60, 40, 64), (150, 18, 88), (186, 66, 80)]:
        d.rectangle((x, top, x + w, 116), fill=rgb565(p["near"]))
        d.rectangle((x - 1, top - 2, x + w + 1, top), fill=rgb565([v * 1.3 for v in p["near"]]))
        for yy in range(top + 5, 104, 10):
            for xx in range(x + 4, x + w - 4, 9):
                lit = rnd.random() < p["lit"]
                color = p["window"] if lit or phase == "day" else [v * 0.55 for v in p["near"]]
                d.rectangle((xx, yy, xx + 3, yy + 5), fill=rgb565(color))

    # People Mover track
    d.rectangle((0, 96, W, 99), fill=rgb565([v * 0.8 + 40 for v in p["far"]]))
    for x in range(14, W, 46):
        d.rectangle((x, 100, x + 3, 116), fill=rgb565([v * 0.8 + 20 for v in p["far"]]))

    # sidewalk and road
    d.rectangle((0, 116, W, 129), fill=rgb565(p["walk"]))
    for x in range(0, W, 18):
        d.line((x, 117, x - 5, 129), fill=rgb565([v * 0.85 for v in p["walk"]]))
    d.rectangle((0, 130, W, 131), fill=rgb565([v * 1.15 for v in p["walk"]]))
    d.rectangle((0, 132, W, H), fill=rgb565(p["road"]))
    for x in range(6, W, 28):
        d.rectangle((x, 142, x + 10, 142), fill=rgb565((220, 196, 120)))

    # street lamp
    d.rectangle((222, 94, 223, 122), fill=rgb565((36, 34, 48)))
    glow = (255, 232, 164) if phase != "day" else (214, 220, 228)
    d.ellipse((219, 89, 226, 95), fill=rgb565(glow))
    return img


def character(d, p, cx, feet, shouting, bob):
    """Front view: afro, yellow jacket, hands cupped around the mouth while shouting."""
    def c(color):
        return rgb565([v * t for v, t in zip(color, p["tint"])])
    outline, hair, hair_hi = c((26, 16, 20)), c((52, 30, 26)), c((96, 58, 42))
    skin, shade = c((232, 178, 138)), c((196, 138, 106))
    jacket, jacket_dk = c((244, 170, 42)), c((196, 124, 30))
    pants, shoe, strap = c((42, 54, 90)), c((240, 240, 244)), c((46, 108, 92))

    d.ellipse((cx - 14, feet - 2, cx + 14, feet + 2), fill=c((70, 64, 84)))     # shadow
    for side in (-1, 1):                                                        # legs and shoes
        x = cx + side * 5
        d.rectangle((x - 3, feet - 15, x + 3, feet - 3), fill=pants, outline=outline)
        d.rectangle((x - 4 + side, feet - 3, x + 4 + side, feet), fill=shoe, outline=outline)

    top = feet - 34 + bob
    d.rectangle((cx - 10, top, cx + 10, feet - 14), fill=jacket, outline=outline)
    d.line((cx, top + 3, cx, feet - 15), fill=jacket_dk)
    for side in (-1, 1):                                                        # backpack straps
        d.rectangle((cx + side * 6 - 1, top + 1, cx + side * 6 + 1, top + 11), fill=strap)

    hy = top - 9 - (1 if shouting else 0)                                       # head centre
    d.ellipse((cx - 17, hy - 20, cx + 17, hy + 8), fill=hair, outline=outline)  # afro
    rnd = random.Random(3)
    for _ in range(55):
        a, r = rnd.random() * math.tau, rnd.random() ** 0.5
        x, y = cx + math.cos(a) * r * 17, hy - 6 + math.sin(a) * r * 15
        d.point((x, y), fill=hair_hi if rnd.random() < 0.5 else hair)
    d.ellipse((cx - 10, hy - 9, cx + 10, hy + 10), fill=skin, outline=outline)  # face
    d.chord((cx - 11, hy - 14, cx + 11, hy - 1), 180, 360, fill=hair)           # hairline

    for side in (-1, 1):                                                        # eyes and brows
        ex = cx + side * 4
        if shouting:
            d.line((ex - 2, hy - 2 - side, ex + 2, hy - 2 + side), fill=outline)
            d.line((ex - side * 2, hy + 1, ex + side * 1, hy + 1), fill=outline)
        else:
            d.line((ex - 2, hy - 3, ex + 1, hy - 3), fill=outline)
            d.rectangle((ex - 1, hy - 1, ex, hy + 1), fill=outline)
    if shouting:
        d.ellipse((cx - 4, hy + 3, cx + 4, hy + 10), fill=c((96, 26, 36)), outline=outline)
        d.rectangle((cx - 2, hy + 8, cx + 2, hy + 9), fill=c((220, 92, 96)))
        d.line((cx - 2, hy + 4, cx + 2, hy + 4), fill=c((250, 246, 240)))
    else:
        d.line((cx - 2, hy + 6, cx + 2, hy + 6), fill=shade)

    for side in (-1, 1):                                                        # arms
        if shouting:
            elbow, hand = (cx + side * 17, top + 9), (cx + side * 10, hy + 7)
        else:
            elbow, hand = (cx + side * 13, top + 10), (cx + side * 13, top + 19)
        shoulder = (cx + side * 9, top + 3)
        d.line((shoulder, elbow, hand), fill=outline, width=7, joint="curve")
        d.line((shoulder, elbow, hand), fill=jacket, width=5, joint="curve")
        d.ellipse((hand[0] - 3, hand[1] - 4, hand[0] + 3, hand[1] + 3), fill=skin, outline=outline)


def bubble(d, x, y, frame, shouting):
    """Speech bubble; jitters while shouting."""
    if shouting:
        x += (0, 1, -1, 1)[frame % 4]
        y += (0, -1, 1, 0)[frame % 4]
    ink, paper, red = rgb565((28, 20, 34)), rgb565((252, 250, 244)), rgb565((196, 32, 48))
    d.rounded_rectangle((x, y, x + 83, y + 25), radius=5, fill=paper, outline=ink)
    d.polygon([(x + 10, y + 25), (x + 2, y + 35), (x + 22, y + 25)], fill=paper)
    d.line((x + 10, y + 25, x + 2, y + 35, x + 22, y + 25), fill=ink)
    pixel_text(d, x + 33, y + 5, "NO", red)
    pixel_text(d, x + 6, y + 14, "CONNECTION!", red)


def wifi_off(d, cx, y, on):
    """Blinking crossed-out Wi-Fi symbol."""
    color = rgb565((252, 250, 244) if on else (150, 156, 176))
    for r in (4, 8, 12):
        d.arc((cx - r, y - r, cx + r, y + r), 225, 315, fill=color, width=2)
    d.ellipse((cx - 1, y - 1, cx + 1, y + 1), fill=color)
    d.line((cx - 8, y - 11, cx + 8, y + 2), fill=rgb565((226, 48, 60)), width=2)


def car(d, x, p):
    body = rgb565([v * t for v, t in zip((214, 84, 60), p["tint"])])
    d.rectangle((x, 138, x + 24, 144), fill=body)
    d.polygon([(x + 5, 138), (x + 9, 133), (x + 17, 133), (x + 21, 138)], fill=body)
    d.rectangle((x + 9, 135, x + 16, 137), fill=rgb565((150, 190, 220)))
    for wx in (x + 4, x + 17):
        d.ellipse((wx, 142, wx + 5, 147), fill=rgb565((20, 18, 28)))


def cloud(d, x, y, color):
    for dx in (x, x - W):       # drawn twice so it wraps around
        d.rectangle((dx, y + 3, dx + 28, y + 7), fill=color)
        d.rectangle((dx + 6, y, dx + 20, y + 3), fill=color)


def make(phase, p):
    base = scenery(p, phase)
    frames = []
    for f in range(FRAMES):
        img = base.copy()
        d = ImageDraw.Draw(img)
        shouting = f % SHOUT < 8
        cloud(d, (40 + f * W // FRAMES) % W, 6, rgb565(p["cloud"]))
        character(d, p, 128, 126, shouting, 0 if shouting else 1)
        bubble(d, 146, 42, f, shouting)
        wifi_off(d, 238, 58, f % 6 < 3)
        car(d, -26 + f * (W + 26) // FRAMES, p)
        frames.append(img.resize((W * SCALE, H * SCALE), Image.NEAREST))
    out = ROOT / "assets_small" / "backgrounds" / "offline" / phase / "classic.gif"
    out.parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(out, save_all=True, append_images=frames[1:], duration=DURATION, loop=0)
    return out


if __name__ == "__main__":
    for phase, palette in PHASES.items():
        print(make(phase, palette).relative_to(ROOT))
    font_dir = ROOT / "assets_small" / "fonts" / "offline"
    font_dir.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(ROOT / "assets_small" / "fonts" / "clear" / "classic.ttf", font_dir / "classic.ttf")
    print((font_dir / "classic.ttf").relative_to(ROOT))
