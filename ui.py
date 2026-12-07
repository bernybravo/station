"""Building what is drawn: clock text, text colors, the card, fonts, and picking the scene."""
import datetime

import pygame

from backgroundLoader import BackgroundLoader
from backgroundSelector import ASSETS
from weatherCard import make_card

LIGHT, DARK = (200, 200, 200), (0, 0, 0)


def make_time_surface(font, time_surf, last_time_str, color):

    now =  datetime.datetime.now()
    now_str =  now.strftime("%I:%M:%S %p")
    if now_str != last_time_str:
        time_surf = font.render(now_str, True, color)
        last_time_str = now_str
    return time_surf, last_time_str


def pick_text_color(bgLoader, screen, rect):
    # frames are smaller than the screen, so shrink the rect to match
    sx = bgLoader.frameList[0].get_width() / screen.get_width()
    sy = bgLoader.frameList[0].get_height() / screen.get_height()
    area = pygame.Rect(rect.x * sx, rect.y * sy, rect.w * sx, rect.h * sy)

    brightness = []
    for frame in bgLoader.frameList[::12]:
        r, g, b = pygame.transform.average_color(frame, area)[:3]
        brightness.append(0.299 * r + 0.587 * g + 0.114 * b)

    return DARK if sum(brightness) / len(brightness) > 128 else LIGHT


def build_ui(bg, weather, screen):
    condition, phase = current_scene(bg, weather)
    gif_path, font_path = bg.path(condition,phase)
    bgLoader = BackgroundLoader(gif_path, screen)
    
    font = pygame.font.Font(font_path, 56)
    font_subtitle = pygame.font.Font(font_path, 34)
    font_card = pygame.font.Font(font_path, 40)
    font_small = pygame.font.Font(font_path, 30)
    fonts = {"title": font_card, "subtitle": font_subtitle, "row":font_small}
    card = make_card(weather, fonts, condition)

    clock_box = pygame.Rect((0,0), font.size("00:00:00 AM"))
    clock_box.midbottom = (screen.get_rect().centerx, screen.get_rect().bottom - 30)
    clock_color = pick_text_color(bgLoader, screen, clock_box)

    greeting = "It's not hard, it's new"
    greeting_box = pygame.Rect((0,0), font.size(greeting))
    greeting_box.topleft = (screen.get_rect().left + 100, screen.get_rect().top + 50)
    greeting_color = pick_text_color(bgLoader, screen, greeting_box)
    
    text = font.render(greeting, True, greeting_color)

    button = pygame.image.load(ASSETS / "ui" / f"sleep_{gif_path.stem}.png").convert_alpha()
    return bgLoader, text, clock_color, card, font, fonts, button


def current_scene(bg, weather):
    if weather.kind == None:
        condition = "offline"

    else: 
        condition = bg.get_weather(weather.kind.value)

    return condition, bg.get_phase()
