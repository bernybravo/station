import pygame 
import os
import signal
import asyncio
import datetime 
from backgroundLoader import BackgroundLoader
import time 
import sys
from weatherCard import Weather, makeCard
from backgroundSelector import BackgroundSelector, ASSETS
from touchInput import TouchInput

LIGHT, DARK = (200, 200, 200), (0, 0, 0)
CHECK_EVERY = 60
FETCH_EVERY = 3600
RETRY_EVERY = 300

def getScreen():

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

def clearScreen(screen, fb):
    screen.fill("black")
    fb.seek(0)
    fb.write(screen.get_buffer().raw)

def handleStop(signum, frame):
    # turns systemd's stop (SIGTERM) and an SSH hangup (SIGHUP) into a normal exit,
    # so the finally block in main() gets to clear the screen
    raise SystemExit

def getEvents():
    running = True
    tap = None
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:
                tap = event.pos
    return running, tap


def writeToScreen(text, screen, clock, time_surf,bgLoader, window=None, fb=None,card=None, button=None, button_rect=None):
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

def makeTimeSurface(font, time_surf, last_time_str, color):

    now =  datetime.datetime.now()
    now_str =  now.strftime("%I:%M:%S %p")
    if now_str != last_time_str:
        time_surf = font.render(now_str, True, color)
        last_time_str = now_str
    return time_surf, last_time_str

def pickTextColor(bgLoader, screen, rect):
    # frames are smaller than the screen, so shrink the rect to match
    sx = bgLoader.frameList[0].get_width() / screen.get_width()
    sy = bgLoader.frameList[0].get_height() / screen.get_height()
    area = pygame.Rect(rect.x * sx, rect.y * sy, rect.w * sx, rect.h * sy)

    brightness = []
    for frame in bgLoader.frameList[::12]:
        r, g, b = pygame.transform.average_color(frame, area)[:3]
        brightness.append(0.299 * r + 0.587 * g + 0.114 * b)

    return DARK if sum(brightness) / len(brightness) > 128 else LIGHT

def buildUI(bg, weather, screen):
    condition, phase = currentScene(bg, weather)
    gif_path, font_path = bg.path(condition,phase)
    bgLoader = BackgroundLoader(gif_path, screen)
    
    font = pygame.font.Font(font_path, 56)
    font_subtitle = pygame.font.Font(font_path, 34)
    font_card = pygame.font.Font(font_path, 40)
    font_small = pygame.font.Font(font_path, 30)
    fonts = {"title": font_card, "subtitle": font_subtitle, "row":font_small}
    card = makeCard(weather, fonts)

    clock_box = pygame.Rect((0,0), font.size("00:00:00 AM"))
    clock_box.midbottom = (screen.get_rect().centerx, screen.get_rect().bottom - 30)
    clock_color = pickTextColor(bgLoader, screen, clock_box)

    greeting = "It's not hard, it's new"
    greeting_box = pygame.Rect((0,0), font.size(greeting))
    greeting_box.topleft = (screen.get_rect().left + 100, screen.get_rect().top + 50)
    greeting_color = pickTextColor(bgLoader, screen, greeting_box)
    
    text = font.render(greeting, True, greeting_color)

    button = pygame.image.load(ASSETS / "ui" / f"sleep_{gif_path.stem}.png").convert_alpha()
    return bgLoader, text, clock_color, card, font, fonts, button 

def currentScene(bg, weather):
    if weather.kind == None:
        condition = "offline"

    else: 
        condition = bg.getWeather(weather.kind.value)

    return condition, bg.getPhase()

def makeButton(font, label, size=(140, 60)):
    pass 

def main():
    W,H,BPP,on_pi = getScreen()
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
        signal.signal(signal.SIGTERM, handleStop)
        signal.signal(signal.SIGHUP, handleStop)
        pygame.display.set_mode((1,1))
        screen = pygame.Surface((W,H),depth=BPP)
        fb = open("/dev/fb0", "wb")

    else: 
        window = pygame.display.set_mode((W,H))
        screen = pygame.Surface ((W,H),depth=BPP)

    bg = BackgroundSelector("Detroit", "USA", "America/Detroit", 42.3314, -83.0458)
    bgLoader, text, clock_color, card, font, fonts, button = buildUI(bg, weather, screen)
    last_scene = currentScene(bg, weather)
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
                card = makeCard(weather,fonts)
                if ok:
                    next_fetch = time.time() + FETCH_EVERY
                    last_check = 0 
                else: 
                    next_fetch = time.time() + RETRY_EVERY

            running, pos = getEvents()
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
                    window.blit(screen, (0,0))
                    pygame.display.flip()
                clock.tick(5)
                continue

            if time.time() - last_check > CHECK_EVERY:
                last_check = time.time()
                scene = currentScene(bg, weather)

                if scene != last_scene:
                    last_scene = scene
                    bgLoader = None
                    bgLoader, text, clock_color, card, font, fonts, button = buildUI(bg, weather, screen)
                    last_time_str = ""

            time_surf, last_time_str = makeTimeSurface(font, time_surf=time_surf, last_time_str=last_time_str, color=clock_color)
            writeToScreen(text, screen, clock, time_surf=time_surf,window=window, bgLoader=bgLoader,fb=fb, card=card,button=button,button_rect=button_rect)
    
    except KeyboardInterrupt:
        print("Stopped")

    finally:
        if fb is not None:
            clearScreen(screen, fb)
            fb.close()

    
    pygame.quit()

if __name__ == '__main__':
    main()