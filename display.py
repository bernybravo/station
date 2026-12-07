"""Choosing where to draw (Pi framebuffer or desktop window) and putting a frame on screen."""
import os
import sys

import pygame


def get_screen():

    has_fb = os.path.exists("/sys/class/graphics/fb0/virtual_size")
    has_desktop = os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")

    if has_fb and not has_desktop:
        os.environ['SDL_VIDEODRIVER'] = "dummy"
        with open("/sys/class/graphics/fb0/virtual_size") as f:
            W, H = [int(x) for x in f.read().split(",")]
        with open("/sys/class/graphics/fb0/bits_per_pixel") as f:
            BPP = int(f.read())
        on_pi = True

    else: 
        os.environ['SDL_RENDER_DRIVER'] = "software"
        if sys.platform.startswith("linux"):
            os.environ['SDL_FRAMEBUFFER_ACCELERATION'] = "0"
            
        W,H = 1024, 600
        BPP = 16
        on_pi = False
    return W,H,BPP, on_pi


def clear_screen(screen, fb):
    screen.fill("black")
    fb.seek(0)
    fb.write(screen.get_buffer().raw)


def write_to_screen(text, screen, clock, time_surf,bgLoader, window=None, fb=None,card=None, button=None, button_rect=None):
    frame = bgLoader.frame()
    W,H = screen.get_size()
    frame = pygame.transform.scale(frame, (W, H))
    screen_rect = screen.get_rect()

    time_box = time_surf.get_rect(midbottom=(screen_rect.centerx, screen_rect.bottom - 30))
    text_box = text.get_rect(topleft=(screen_rect.left + 100, screen_rect.top + 50))

    screen.blit(frame, (0,0))
    screen.blit(text, text_box)
    screen.blit(time_surf, time_box)

    if card is not None:
        screen.blit(card, (100, 50+text.get_height()+ 20))

    if button is not None:
        screen.blit(button, button_rect)

    if fb is not None:
        fb.seek(0)
        fb.write(screen.get_buffer().raw)

    if window is not None: 
        window.blit(screen, (0,0))
        pygame.display.flip()


    clock.tick(15)
