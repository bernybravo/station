import python_weather 
import pygame


class WeatherCard:

    def __init__(self, city, use_fahrenheit=True):
        self.city = city 
        self.use_fahrenheit = use_fahrenheit
        self.current_temp = None
        self.hourly_forecast = []
        self.kind = None

    async def getData(self):
        hourly_forecast = []
        if self.use_fahrenheit:
             unit = python_weather.IMPERIAL
        else:
            unit = python_weather.METRIC

        async with python_weather.Client(unit=unit) as client:
            weather = await client.get(self.city)
            self.current_temp = weather.temperature

            for daily in weather:
                for hourly in daily:
                    hourly_forecast.append((hourly.time, hourly.temperature))
            self.hourly_forecast = hourly_forecast
            self.kind = weather.kind

    def card(self, font, small_font,font_subtitle, width=400) :
        PAD = 16
        rows = self.hourly_forecast[3:8]
        unit = "°F" if self.use_fahrenheit else "°C"
        title = font.render(f"{self.city} {self.current_temp}{unit}", True, (20,20,20))
        subtitle = font_subtitle.render(f"{self.kind}", True, (20,20,20))

        # 1. Work out how tall the card must be 
        line_h = small_font.get_height() + 6
        height = PAD + title.get_height()  + 10 + subtitle.get_height() + 5 + line_h * len(rows) + PAD

        # Make a blank, transparent surface and draw the background 
        surf = pygame.Surface((width, height), pygame.SRCALPHA)
        pygame.draw.rect(surf,(230,235,245, 180), surf.get_rect(), border_radius=16)

        # draw text onto it, ositions are relative to the CARD's top-left

        surf.blit(title, (PAD, PAD))
        surf.blit(subtitle, (PAD,PAD+title.get_height()+ 5))

        y = PAD 
        y = y + title.get_height() + 5
        y = y + subtitle.get_height() + 10
        for t, temp in rows:
            line = small_font.render(f"{t.strftime('%I:%M %p')} {temp}{unit}", True, (60,60,60))
            surf.blit(line, (PAD, y ))
            y += line_h
        return surf
