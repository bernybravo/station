"""Choosing the right background GIF and font for the weather and the time of day."""
import datetime
from pathlib import Path
import random

from astral import LocationInfo
from astral.sun import sun

# The folder with the backgrounds, fonts and UI images (next to the ``station`` package).
ASSETS = Path(__file__).resolve().parent.parent / "assets_small"
# TODO: create an "error" GIF for unexpected failures.


class BackgroundSelector:
    """Knows where the sun is for one place, and maps weather codes to scene folders."""

    def __init__(self, name, region, timezone, lat, lon):
        """Set up the place used to compute sunrise and sunset.

        Args:
            name: City name, for example ``"Detroit"``.
            region: Country or region, for example ``"USA"``.
            timezone: IANA time zone name, for example ``"America/Detroit"``.
            lat: Latitude in degrees.
            lon: Longitude in degrees.
        """
        self.name = name
        self.region = region
        self.timezone = timezone
        self.loc = LocationInfo(self.name, self.region, self.timezone, lat, lon)
        self.todays_date = None
        self.sun_times = None
        # wttr.in weather codes grouped into the 7 scene names used for the assets.
        self.kinds = {"clear": {113},
                      "cloudy": {116, 119, 122},
                      "fog": {125, 143, 146, 149, 152, 155, 248, 260},
                      "rain": {176, 263, 266, 293, 296, 299, 302, 305, 308, 353, 356, 359},
                      "snow": {179, 227, 230, 323, 326, 329, 332, 335, 338, 368, 371},
                      "storm": {200, 386, 389, 392, 395},
                      "wintry": {182, 185, 281, 284, 311, 314, 317, 320, 350, 362, 365, 374, 377}}

    def get_sun_times(self):
        """Return today's dawn, sunrise, sunset and dusk (cached, recomputed once per day)."""
        date = datetime.datetime.now(self.loc.tzinfo).date()

        if date != self.todays_date:
            times = sun(self.loc.observer, date, tzinfo=self.loc.tzinfo)
            self.todays_date = date
            self.sun_times = times

        return self.sun_times

    def get_phase(self, now=None):
        """Return ``"night"``, ``"sunrise"``, ``"day"`` or ``"sunset"``.

        Args:
            now: A timezone-aware ``datetime`` to test. Defaults to the current time.
        """
        sun_times = self.get_sun_times()
        if now is None:
            now = datetime.datetime.now(self.loc.tzinfo)

        if now < sun_times["dawn"]:
            return "night"
        elif now < sun_times["sunrise"]:
            return "sunrise"
        elif now < sun_times["sunset"]:
            return "day"
        elif now < sun_times["dusk"]:
            return "sunset"
        else:
            return "night"

    def get_weather(self, value):
        """Turn a weather code into a scene name; unknown codes count as ``"cloudy"``.

        Example: ``get_weather(296)`` returns ``"rain"``.
        """
        for key, val in self.kinds.items():
            if value in val:
                return key

        return "cloudy"

    def path(self, condition, phase):
        """Pick a random GIF for the scene, with the font of the same art style.

        Falls back to ``clear/day/classic`` (and prints a warning) if the folder is empty.

        Returns:
            A ``(gif_path, font_path)`` pair.
        """
        bg_path = ASSETS / "backgrounds" / condition / phase
        ttf_path = ASSETS / "fonts" / condition

        bg_files = list(bg_path.glob("*.gif"))

        try:
            bg_file = random.choice(bg_files)
            ttf_file = ttf_path / f"{bg_file.stem}.ttf"

        except IndexError:
            bg_file = ASSETS / "backgrounds" / "clear" / "day" / "classic.gif"
            ttf_file = ASSETS / "fonts" / "clear" / "classic.ttf"
            print(f"No GIFs in {bg_path}. Confirm existence of {bg_file} and {ttf_file}")

        return bg_file, ttf_file
