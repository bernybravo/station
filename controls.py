"""Reading input events and shutdown signals."""
import pygame


def handle_stop(signum, frame):
    # turns systemd's stop (SIGTERM) and an SSH hangup (SIGHUP) into a normal exit,
    # so the finally block in main() gets to clear the screen
    raise SystemExit


def get_events():
    running = True
    tap = None
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                tap = event.pos
    return running, tap
