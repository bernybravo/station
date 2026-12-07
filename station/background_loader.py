"""Decoding an animated GIF into pygame surfaces."""
from PIL import Image, ImageSequence
import pygame


class BackgroundLoader:
    """Holds every frame of one background GIF, already converted for fast drawing."""

    def __init__(self, gif_path, target):
        """Decode the GIF.

        Args:
            gif_path: Path of the ``.gif`` file.
            target: The surface the frames will be drawn on. Frames are converted to its pixel
                format, which is much faster to blit (and on the Pi the display itself has a
                different format, so this must be the off-screen surface).
        """
        self.frame_list = []
        self.duration = None

        with Image.open(gif_path) as img:
            self.duration = img.info["duration"]
            for frame in ImageSequence.Iterator(img):
                rgb = frame.convert("RGB")
                surf = pygame.image.frombytes(rgb.tobytes(), rgb.size, "RGB")
                surf = surf.convert(target)
                self.frame_list.append(surf)

    def frame(self):
        """Return the frame to show right now, chosen from the clock so the loop never drifts."""
        frames_elapsed = pygame.time.get_ticks() // self.duration
        return self.frame_list[frames_elapsed % len(self.frame_list)]
