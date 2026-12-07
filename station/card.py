"""Drawing the translucent weather card."""
import datetime

import pygame

PAD = 16


def make_card(weather, fonts, condition, width=400):
    """Draw the card and return it as a transparent surface.

    Shows the city and temperature, the condition name, today's high and low, and the next
    four forecast entries (with the weekday once they pass midnight). If there is no data
    (``weather.kind`` is None) it returns a small "No connection" card instead.

    Args:
        weather: A ``Weather`` object.
        fonts: Dict of pygame fonts with the keys ``"title"``, ``"subtitle"`` and ``"row"``.
        condition: Scene name such as ``"rain"``; shown capitalised as the subtitle.
        width: Card width in pixels (the "No connection" card sizes itself to its text).
    """
    if weather.kind is None:
        title = fonts["title"].render("No connection", True, (20, 20, 20))
        subtitle = fonts["row"].render("Retrying soon...", True, (60, 60, 60))
        width = max(title.get_width(), subtitle.get_width()) + PAD * 2
        height = PAD + title.get_height() + 5 + subtitle.get_height() + PAD

        surface = pygame.Surface((width, height), pygame.SRCALPHA)
        pygame.draw.rect(surface, (230, 235, 245, 180), surface.get_rect(), border_radius=16)

        surface.blit(title, (PAD, PAD))
        surface.blit(subtitle, (PAD, PAD + title.get_height() + 5))
        return surface

    now = datetime.datetime.now()
    rows = [(when, temp) for when, temp in weather.hourly_forecast if when > now]
    rows = rows[:4]
    unit = "°F" if weather.use_fahrenheit else "°C"
    title = fonts["title"].render(f"{weather.city} {weather.current_temp}{unit}", True, (20, 20, 20))
    subtitle = fonts["subtitle"].render(condition.capitalize(), True, (20, 20, 20))
    today = weather.daily.get(now.date())

    # The surface cannot grow after it is created, so work out the full height first.
    line_h = fonts["row"].get_height() + 6
    height = PAD + title.get_height() + 10 + subtitle.get_height() + 5 + line_h * len(rows) + PAD
    if today:
        height += line_h

    surf = pygame.Surface((width, height), pygame.SRCALPHA)
    pygame.draw.rect(surf, (230, 235, 245, 180), surf.get_rect(), border_radius=16)

    # Positions below are relative to the card's top-left corner.
    surf.blit(title, (PAD, PAD))
    surf.blit(subtitle, (PAD, PAD + title.get_height() + 5))

    y = PAD + title.get_height() + 5
    y = y + subtitle.get_height() + 10

    if today:
        high, low = today
        todays_temp = fonts["row"].render(f"High {high}{unit}, Low {low}{unit}", True, (20, 20, 20))
        surf.blit(todays_temp, (PAD, y))
        y += line_h

    for when, temp in rows:
        if when.date() != now.date():
            fmt = '%a %I:%M %p'
        else:
            fmt = '%I:%M %p'

        line = fonts["row"].render(f"{when.strftime(fmt)} {temp}{unit}", True, (60, 60, 60))
        surf.blit(line, (PAD, y))
        y += line_h

    return surf
