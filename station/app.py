"""The main loop: weather refresh, scene changes, sleep mode and drawing."""
import asyncio
import signal
import time

import pygame

from .background_selector import BackgroundSelector
from .card import make_card
from .controls import get_events, handle_stop
from .display import clear_screen, get_screen, write_to_screen
from .touch_input import TouchInput
from .ui import build_ui, current_scene, make_time_surface
from .weather import Weather

CHECK_EVERY = 60    # seconds between checks of the weather condition and the time of day
FETCH_EVERY = 3600  # seconds between weather downloads
RETRY_EVERY = 60    # seconds before trying again after a failed download


def main():
    """Run the display until the window is closed or the service is stopped.

    Draws into the framebuffer on the Pi and into a window on a desktop. Every loop pass it
    refreshes the weather when due, reads a tap (mouse or touchscreen), handles the sleep
    button, rebuilds the scene if the weather or the time of day changed, and draws a frame.
    """
    width, height, bpp, on_pi = get_screen()
    pygame.init()

    weather = Weather("Detroit")
    ok = asyncio.run(weather.refresh())

    last_time_str = ""
    time_surf = None
    clock = pygame.time.Clock()
    running = True
    fb = None
    window = None

    if on_pi:
        signal.signal(signal.SIGTERM, handle_stop)
        signal.signal(signal.SIGHUP, handle_stop)
        pygame.display.set_mode((1, 1))
        screen = pygame.Surface((width, height), depth=bpp)
        fb = open("/dev/fb0", "wb")

    else:
        window = pygame.display.set_mode((width, height))
        screen = pygame.Surface((width, height), depth=bpp)

    bg = BackgroundSelector("Detroit", "USA", "America/Detroit", 42.3314, -83.0458)
    bg_loader, text, clock_color, card, font, fonts, button = build_ui(bg, weather, screen)
    last_scene = current_scene(bg, weather)
    last_check = time.time()
    if ok:
        next_fetch = time.time() + FETCH_EVERY
    else:
        next_fetch = time.time() + RETRY_EVERY
    try:
        button_rect = button.get_rect(topright=(screen.get_width() - 20, 20))
        asleep = False
        if on_pi:
            touch = TouchInput()
        else:
            touch = None

        while running:

            if time.time() >= next_fetch:
                ok = asyncio.run(weather.refresh())
                condition, _ = current_scene(bg, weather)
                card = make_card(weather, fonts, condition)
                if ok:
                    next_fetch = time.time() + FETCH_EVERY
                    last_check = 0
                else:
                    next_fetch = time.time() + RETRY_EVERY

            running, pos = get_events()
            if touch:
                tapped = touch.read()
                if tapped:
                    pos = tapped

            if pos:
                if asleep:
                    asleep = False
                    last_check = 0
                    last_time_str = ""

                elif button_rect.collidepoint(pos):
                    asleep = True

            if asleep:
                screen.fill("black")
                if fb:
                    fb.seek(0)
                    fb.write(screen.get_buffer().raw)

                if window:
                    window.blit(screen, (0, 0))
                    pygame.display.flip()
                clock.tick(5)
                continue

            if time.time() - last_check > CHECK_EVERY:
                last_check = time.time()
                scene = current_scene(bg, weather)

                if scene != last_scene:
                    last_scene = scene
                    bg_loader = None  # free the old background before loading the next one
                    bg_loader, text, clock_color, card, font, fonts, button = build_ui(bg, weather, screen)
                    last_time_str = ""

            time_surf, last_time_str = make_time_surface(font, time_surf=time_surf,
                                                         last_time_str=last_time_str, color=clock_color)
            write_to_screen(text, screen, clock, time_surf=time_surf, window=window,
                            bg_loader=bg_loader, fb=fb, card=card, button=button,
                            button_rect=button_rect)

    except KeyboardInterrupt:
        print("Stopped")

    finally:
        if fb is not None:
            clear_screen(screen, fb)
            fb.close()

    pygame.quit()
