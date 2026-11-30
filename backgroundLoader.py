from PIL import Image, ImageSequence 
import pygame
class BackgroundLoader():

    def __init__ (self, gifPath, target):
        self.frameList = []
        self.duration = None

        with Image.open(gifPath) as img:
            self.duration = img.info["duration"]
            for frame in ImageSequence.Iterator(img):
                rgb = frame.convert("RGB")
                surf = pygame.image.frombytes(rgb.tobytes(), rgb.size, "RGB")
                surf = surf.convert(target)
                self.frameList.append(surf)

    def frame(self):
        frames_elapsed = pygame.time.get_ticks() // self.duration
        return self.frameList[frames_elapsed % len(self.frameList)]
    