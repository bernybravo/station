"""Renders a demo video of the display: a day passing, the weather changing, no connection, sleep.

It runs the project's real drawing code on the PC with a fake clock and fake weather, so the
result is a preview of what the screen shows (it is not footage of the Pi).

Run from the project folder:   python tools/make_demo.py          (needs ffmpeg)
Options:                       --quick     1 second per scene, to test the script
                               --captions  small label in the corner (scene and time of day)
                               --gif       also write a smaller GIF
                               --screenshot FILE [--scene N]   save one still frame (PNG) of scene N
                                           (0-11, default 2) instead of a video
Output: demo/station-demo.mp4   (the demo/ folder is not committed)
"""
import datetime as real_datetime
import math
import os
import subprocess
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)
os.environ["SDL_VIDEODRIVER"] = "dummy"

import pygame

pygame.init()
pygame.display.set_mode((1, 1))

from python_weather import Kind

from station import card as card_module
from station import ui
from station.background_selector import BackgroundSelector
from station.display import write_to_screen
from station.weather import Weather

W, H, FPS = 1024, 600, 15
QUICK = "--quick" in sys.argv


def option(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


SHOT = option("--screenshot")
SHOT_SCENE = int(option("--scene") or 2)
CAPTIONS = "--captions" in sys.argv
OUT = ROOT / "demo"

# --- a fake clock and fake animation time -------------------------------------------------
NOW = [real_datetime.datetime.now()]
TICKS = [0]


class FakeDateTime(real_datetime.datetime):
    @classmethod
    def now(cls, tz=None):
        return NOW[0]


fake_module = types.SimpleNamespace(datetime=FakeDateTime)
ui.datetime = fake_module
card_module.datetime = fake_module
pygame.time.get_ticks = lambda: TICKS[0]


class NoClock:
    def tick(self, fps):
        pass


# --- the story: (weather code or None, sun phase, style, from, to, seconds, high, low) -------
D = real_datetime.date.today()


def at(h, m=0):
    return real_datetime.datetime.combine(D, real_datetime.time(h, m))


SCENES = [
    (113, "night",   "classic", at(5, 30),  at(7, 10),  2.5, 41, 28),
    (113, "sunrise", "classic", at(7, 10),  at(8, 0),   3.0, 41, 28),
    (113, "day",     "classic", at(8, 0),   at(16, 20), 5.0, 41, 28),
    (113, "sunset",  "classic", at(16, 20), at(17, 20), 3.0, 41, 28),
    (113, "night",   "neon",    at(17, 20), at(22, 0),  3.5, 41, 28),
    (116, "day",     "classic", at(11, 0),  at(11, 40), 3.0, 52, 44),
    (296, "night",   "neon",    at(21, 0),  at(21, 40), 3.0, 55, 49),
    (338, "day",     "classic", at(10, 0),  at(10, 40), 3.0, 29, 21),
    (389, "night",   "neon",    at(22, 0),  at(22, 40), 3.0, 71, 62),
    (248, "sunrise", "classic", at(7, 30),  at(8, 10),  3.0, 46, 40),
    (311, "sunset",  "neon",    at(16, 40), at(17, 20), 3.0, 31, 26),
    (None, "night",  "classic", at(23, 10), at(23, 40), 4.0, 0, 0),
]

selector = BackgroundSelector("Detroit", "USA", "America/Detroit", 42.3314, -83.0458)
PHASE, STYLE = ["day"], ["classic"]
selector.get_phase = lambda now=None: PHASE[0]
_real_path = selector.path


def _path(condition, phase):
    gif, font = _real_path(condition, phase)
    gif2, font2 = gif.parent / f"{STYLE[0]}.gif", font.parent / f"{STYLE[0]}.ttf"
    return (gif2, font2) if gif2.exists() and font2.exists() else (gif, font)


selector.path = _path
screen = pygame.Surface((W, H), depth=16)
caption_font = pygame.font.Font(ROOT / "assets_small" / "fonts" / "clear" / "classic.ttf", 24)


def fake_weather(code, high, low):
    w = Weather("Detroit")
    if code is None:
        return w

    def temp(hour):   # warmest around 15:00, coldest around 05:00
        return round(low + (high - low) * (0.5 + 0.5 * math.sin((hour - 9) / 24 * math.tau)))

    w.kind = Kind(code)
    w.current_temp = temp(NOW[0].hour)
    w.hourly_forecast = [(real_datetime.datetime.combine(D + real_datetime.timedelta(days=d),
                                                         real_datetime.time(h)), temp(h))
                         for d in range(3) for h in range(0, 24, 3)]
    w.daily = {D + real_datetime.timedelta(days=d): (high, low) for d in range(3)}
    return w


def build_scene(scene):
    code, phase, style, start, end, seconds, high, low = scene
    PHASE[0], STYLE[0], NOW[0] = phase, style, start
    weather = fake_weather(code, high, low)
    parts = ui.build_ui(selector, weather, screen)
    return weather, parts


def rgb24():
    return screen.convert(24)


def add_caption(frame, scene):
    code, phase = scene[0], scene[1]
    label = ("No connection" if code is None else selector.get_weather(code).capitalize()) + " - " + phase
    text = caption_font.render(label, True, (255, 255, 255))
    pill = pygame.Surface((text.get_width() + 24, text.get_height() + 10), pygame.SRCALPHA)
    pygame.draw.rect(pill, (0, 0, 0, 150), pill.get_rect(), border_radius=10)
    pill.blit(text, (12, 5))
    frame.blit(pill, (20, H - pill.get_height() - 20))


# --- encoding ------------------------------------------------------------------------------
OUT.mkdir(exist_ok=True)
video = OUT / ("station-demo-quick.mp4" if QUICK else "station-demo.mp4")
ffmpeg = None if SHOT else subprocess.Popen(
    ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
     "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
     "-preset", "medium", "-movflags", "+faststart", str(video)], stdin=subprocess.PIPE)
frames_written = [0]


def emit(frame):
    ffmpeg.stdin.write(pygame.image.tobytes(frame, "RGB"))
    frames_written[0] += 1
    TICKS[0] = int(frames_written[0] * 1000 / FPS)


def fade(a, b, frames):
    for i in range(1, frames + 1):
        mixed = a.copy()
        b.set_alpha(int(255 * i / frames))
        mixed.blit(b, (0, 0))
        emit(mixed)


def tap_ring(frame, center, i, count=9):
    ring = frame.copy()
    pygame.draw.circle(ring, (255, 255, 255), center, 8 + i * 5, 3)
    return ring


last = None
for n, scene in enumerate(SCENES):
    if SHOT and n != SHOT_SCENE:
        continue
    code, phase, style, start, end, seconds, high, low = scene
    seconds = 1.0 if QUICK else seconds
    weather, (bg_loader, text, clock_color, card, font, fonts, button) = build_scene(scene)
    button_rect = button.get_rect(topright=(W - 20, 20))
    count = int(seconds * FPS)
    for i in range(count):
        NOW[0] = start + (end - start) * i / max(count - 1, 1)
        if code is not None and i % 6 == 0:
            card = card_module.make_card(weather, fonts, ui.current_scene(selector, weather)[0])
        time_surf, _ = ui.make_time_surface(font, None, "", clock_color)
        write_to_screen(text, screen, NoClock(), time_surf, bg_loader, card=card,
                        button=button, button_rect=button_rect)
        frame = rgb24()
        if CAPTIONS:
            add_caption(frame, scene)
        if SHOT:
            if i == count // 2:
                pygame.image.save(frame, SHOT)
                print(f"saved {SHOT} (scene {n}: {phase}, {style})")
                sys.exit(0)
            TICKS[0] += 1000 // FPS
            continue
        if i == 0 and last is not None:
            fade(last, frame, 8)
        else:
            emit(frame)
    last = frame
    bg_loader = None
    print(f"scene {n + 1}/{len(SCENES)} done ({frames_written[0]} frames)", flush=True)

if SHOT:
    sys.exit(f"no scene {SHOT_SCENE}")

# --- a tap on the moon button: sleep, then a tap to wake ------------------------------------
for i in range(9):
    emit(tap_ring(last, button_rect.center, i))
black = pygame.Surface((W, H)).convert(24)
black.fill((0, 0, 0))
fade(last, black, 5)
for _ in range(int((1 if QUICK else 3) * FPS)):
    emit(black)
for i in range(9):
    emit(tap_ring(black, (W // 2, H // 2), i))
fade(black, last, 8)
for _ in range(FPS):
    emit(last)

ffmpeg.stdin.close()
ffmpeg.wait()
print(f"{video}  ({frames_written[0]} frames, {frames_written[0] / FPS:.0f} s)")

if "--gif" in sys.argv and not QUICK:
    gif = OUT / "station-demo.gif"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(video), "-vf",
                    "fps=10,scale=640:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=128[p];"
                    "[b][p]paletteuse=dither=bayer", str(gif)], check=True)
    print(f"{gif}  ({gif.stat().st_size / 1e6:.1f} MB)")
