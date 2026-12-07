"""Fetching the weather."""
import asyncio
import datetime

import aiohttp
import python_weather


class Weather:
    """The latest weather for one city. Holds data only; drawing lives in ``card.py``."""

    def __init__(self, city, use_fahrenheit=True):
        """Create an empty record (no data until ``refresh`` succeeds).

        Args:
            city: City name understood by wttr.in, for example ``"Detroit"``.
            use_fahrenheit: True for °F, False for °C.
        """
        self.city = city
        self.use_fahrenheit = use_fahrenheit
        self.current_temp = None
        self.hourly_forecast = []   # list of (datetime, temperature), 3 hours apart
        self.kind = None            # the library's weather condition, or None when unknown
        self.daily = {}             # date -> (high, low)

    async def get_data(self):
        """Download the forecast and store it on this object. Raises on network errors."""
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
        """Try to update the data without ever raising.

        Args:
            timeout: Seconds to wait before giving up.

        Returns:
            True if the data was updated. False if it failed; the old data is then kept
            and the error is printed (it shows up in ``journalctl`` on the Pi).
        """
        try:
            await asyncio.wait_for(self.get_data(), timeout)
            return True

        except (TimeoutError, aiohttp.ClientError, python_weather.errors.Error, ValueError, KeyError) as e:
            print(f"Weather fetch failed: {e!r}")
            return False
