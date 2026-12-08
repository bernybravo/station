"""Building what is drawn: clock text, text colors, the card, fonts, and picking the scene."""
import datetime

import pygame

from .background_loader import BackgroundLoader
from .background_selector import ASSETS
from .card import make_card

LIGHT, DARK = (200, 200, 200), (0, 0, 0)


def make_time_surface(font, time_surf, last_time_str, color):
    """Render the current time, but only when the text has changed (about once a second).

    Args:
        font: The pygame font to draw with.
        time_surf: The surface rendered last time (returned unchanged if the text is the same).
        last_time_str: The text of ``time_surf``, to compare against.
        color: Text colour.

    Returns:
        ``(time_surf, last_time_str)``, to pass back in on the next call.
    """
    now = datetime.datetime.now()
    now_str = now.strftime("%I:%M:%S %p")
    if now_str != last_time_str:
        time_surf = font.render(now_str, True, color)
        last_time_str = now_str
    return time_surf, last_time_str


def pick_text_color(bg_loader, screen, rect):
    """Return ``DARK`` or ``LIGHT``, whichever is readable on the background behind ``rect``.

    The brightness is averaged over several animation frames, so it holds for the whole loop.

    Args:
        bg_loader: The ``BackgroundLoader`` whose frames are sampled.
        screen: The off-screen surface (frames are smaller, so ``rect`` is scaled down).
        rect: Where the text will be drawn, in screen pixels.
    """
    sx = bg_loader.frame_list[0].get_width() / screen.get_width()
    sy = bg_loader.frame_list[0].get_height() / screen.get_height()
    area = pygame.Rect(rect.x * sx, rect.y * sy, rect.w * sx, rect.h * sy)

    brightness = []
    for frame in bg_loader.frame_list[::12]:
        r, g, b = pygame.transform.average_color(frame, area)[:3]
        brightness.append(0.299 * r + 0.587 * g + 0.114 * b)

    return DARK if sum(brightness) / len(brightness) > 128 else LIGHT


def build_ui(bg, weather, screen):
    """Build everything that depends on the current scene (call again when the scene changes).

    Args:
        bg: The ``BackgroundSelector``.
        weather: The ``Weather`` data.
        screen: The off-screen surface the frames are converted for.

    Returns:
        ``(bg_loader, text, clock_color, card, font, fonts, button)``: the background, the
        greeting, the clock colour, the weather card, the big font, the dict of card fonts,
        and the sleep button image.
    """
    condition, phase = current_scene(bg, weather)
    gif_path, font_path = bg.path(condition, phase)
    bg_loader = BackgroundLoader(gif_path, screen)

    font = pygame.font.Font(font_path, 56)
    font_subtitle = pygame.font.Font(font_path, 34)
    font_card = pygame.font.Font(font_path, 40)
    font_small = pygame.font.Font(font_path, 30)
    fonts = {"title": font_card, "subtitle": font_subtitle, "row": font_small}
    card = make_card(weather, fonts, condition)

    clock_box = pygame.Rect((0, 0), font.size("00:00:00 AM"))
    clock_box.midbottom = (screen.get_rect().centerx, screen.get_rect().bottom - 30)
    clock_color = pick_text_color(bg_loader, screen, clock_box)

    greeting = "slow is smooth, smooth is fast"
    # Shrink the greeting's own font until it ends before the sleep button (the clock keeps 56 px).
    max_width = screen.get_width() - 100 - 150
    size = 56
    greeting_font = font
    while greeting_font.size(greeting)[0] > max_width:
        size -= 2
        greeting_font = pygame.font.Font(font_path, size)
    greeting_box = pygame.Rect((0, 0), greeting_font.size(greeting))
    greeting_box.topleft = (screen.get_rect().left + 100, screen.get_rect().top + 50)
    greeting_color = pick_text_color(bg_loader, screen, greeting_box)

    text = greeting_font.render(greeting, True, greeting_color)

    button = pygame.image.load(ASSETS / "ui" / f"sleep_{gif_path.stem}.png").convert_alpha()
    return bg_loader, text, clock_color, card, font, fonts, button


def current_scene(bg, weather):
    """Return ``(condition, phase)``, for example ``("rain", "night")``.

    The condition is ``"offline"`` while there is no weather data yet.
    """
    if weather.kind is None:
        condition = "offline"

    else:
        condition = bg.get_weather(weather.kind.value)

    return condition, bg.get_phase()
