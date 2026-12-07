"""Choosing where to draw (Pi framebuffer or desktop window) and putting a frame on screen."""
import os
import sys

import pygame


def get_screen():
    """Decide where the program is running and prepare SDL for it.

    On the Pi (a framebuffer exists and there is no desktop) pygame uses the ``dummy`` video
    driver and the size and colour depth are read from ``/sys``. Anywhere else a 1024x600,
    16-bit window is used.

    Returns:
        ``(width, height, bits_per_pixel, on_pi)``.
    """
    has_fb = os.path.exists("/sys/class/graphics/fb0/virtual_size")
    has_desktop = os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")

    if has_fb and not has_desktop:
        os.environ['SDL_VIDEODRIVER'] = "dummy"
        with open("/sys/class/graphics/fb0/virtual_size") as f:
            width, height = [int(x) for x in f.read().split(",")]
        with open("/sys/class/graphics/fb0/bits_per_pixel") as f:
            bpp = int(f.read())
        on_pi = True

    else:
        os.environ['SDL_RENDER_DRIVER'] = "software"
        if sys.platform.startswith("linux"):
            # Avoids a GLX error on Linux desktops; it breaks the window on macOS.
            os.environ['SDL_FRAMEBUFFER_ACCELERATION'] = "0"

        width, height = 1024, 600
        bpp = 16
        on_pi = False
    return width, height, bpp, on_pi


def clear_screen(screen, fb):
    """Paint the screen black and write that frame to the framebuffer ``fb``."""
    screen.fill("black")
    fb.seek(0)
    fb.write(screen.get_buffer().raw)


def write_to_screen(text, screen, clock, time_surf, bg_loader, window=None, fb=None,
                    card=None, button=None, button_rect=None):
    """Draw one complete frame and send it to the display.

    Args:
        text: The greeting, already rendered.
        screen: The off-screen surface everything is drawn on.
        clock: A ``pygame.time.Clock``; this call waits so the loop runs at 15 FPS.
        time_surf: The rendered clock text.
        bg_loader: The ``BackgroundLoader`` that supplies the animated background.
        window: The desktop window to show the frame in (None on the Pi).
        fb: The open framebuffer file to write the frame to (None on a desktop).
        card: The weather card surface, or None.
        button: The sleep button image, or None.
        button_rect: Where to draw the button.
    """
    frame = bg_loader.frame()
    width, height = screen.get_size()
    frame = pygame.transform.scale(frame, (width, height))
    screen_rect = screen.get_rect()

    time_box = time_surf.get_rect(midbottom=(screen_rect.centerx, screen_rect.bottom - 30))
    text_box = text.get_rect(topleft=(screen_rect.left + 100, screen_rect.top + 50))

    screen.blit(frame, (0, 0))
    screen.blit(text, text_box)
    screen.blit(time_surf, time_box)

    if card is not None:
        screen.blit(card, (100, 50 + text.get_height() + 20))

    if button is not None:
        screen.blit(button, button_rect)

    if fb is not None:
        fb.seek(0)
        fb.write(screen.get_buffer().raw)

    if window is not None:
        window.blit(screen, (0, 0))
        pygame.display.flip()

    clock.tick(15)
