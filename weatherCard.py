import python_weather 
import pygame
import asyncio
import datetime
import aiohttp

class Weather:

    def __init__(self, city, use_fahrenheit=True):
        self.city = city 
        self.use_fahrenheit = use_fahrenheit
        self.current_temp = None
        self.hourly_forecast = []
        self.kind = None
        self.daily = {}

    async def get_data(self):
        hourly_forecast = []
        days = {}

        if self.use_fahrenheit:
             unit = python_weather.IMPERIAL
        else:
            unit = python_weather.METRIC

        async with python_weather.Client(unit=unit) as client:
            weather = await client.get(self.city)
            self.current_temp = weather.temperature

            for daily in weather:
                days[daily.date] = (daily.highest_temperature, daily.lowest_temperature)
                for hourly in daily:
                    when = datetime.datetime.combine(daily.date, hourly.time)
                    hourly_forecast.append((when, hourly.temperature))
            self.hourly_forecast = hourly_forecast
            self.kind = weather.kind
            self.daily = days

    async def refresh(self, timeout=20):
        try:
            await asyncio.wait_for(self.get_data(), timeout)
            return True

        except (TimeoutError, aiohttp.ClientError, python_weather.errors.Error, ValueError, KeyError) as e:
            print(f"Weather fetch failed: {e!r}")
            return False 
     
def make_card(weather, fonts, condition, width=400):
    PAD = 16

    if weather.kind is None:
        title = fonts["title"].render("No connection", True, (20,20,20))
        subtitle = fonts["row"].render("Retrying soon...", True, (60,60,60))
        width = max(title.get_width(), subtitle.get_width()) + PAD * 2
        height = PAD + title.get_height() + 5 + subtitle.get_height() + PAD

        surface = pygame.Surface((width, height), pygame.SRCALPHA)
        pygame.draw.rect(surface, (230,235,245,180), surface.get_rect(), border_radius=16)

        surface.blit(title,(PAD, PAD ))
        surface.blit(subtitle, (PAD, PAD + title.get_height() + 5))
        return surface 

    now = datetime.datetime.now()
    rows = [(when, time) for when, time in weather.hourly_forecast if when > now]
    rows = rows[:4]
    unit = "°F" if weather.use_fahrenheit else "°C"
    title = fonts["title"].render(f"{weather.city} {weather.current_temp}{unit}", True, (20,20,20))
    subtitle = fonts["subtitle"].render(condition.capitalize(), True, (20,20,20))
    today = weather.daily.get(now.date())

    # 1. Work out how tall the card must be 
    line_h = fonts["row"].get_height() + 6
    height = PAD + title.get_height()  + 10 + subtitle.get_height() + 5 + line_h * len(rows) + PAD
    if today:
        height += line_h
    # Make a blank, transparent surface and draw the background 
    surf = pygame.Surface((width, height), pygame.SRCALPHA)
    pygame.draw.rect(surf,(230,235,245, 180), surf.get_rect(), border_radius=16)

    # draw text onto it, positions are relative to the CARD's top-left

    surf.blit(title, (PAD, PAD))
    surf.blit(subtitle, (PAD,PAD+title.get_height()+ 5))

    y = PAD 
    y = y + title.get_height() + 5
    y = y + subtitle.get_height() + 10


    if today:
        high, low = today
        todays_temp= fonts["row"].render(f"High {high}{unit}, Low {low}{unit}", True, (20,20,20))
        surf.blit(todays_temp, (PAD, y))
        y += line_h

    for when, temp in rows:
        if when.date() != now.date():    
            fmt = '%a %I:%M %p'  
        else:
            fmt = '%I:%M %p'

        line = fonts["row"].render(f"{when.strftime(fmt)} {temp}{unit}", True, (60,60,60))           
        surf.blit(line, (PAD, y ))
        y += line_h

    return surf
