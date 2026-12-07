# Station

A small always-on display for a Raspberry Pi Zero 2 W: a clock, the current weather, and an animated pixel-art background that follows the real weather and the position of the sun.

![Station showing a snowy day: weather card, clock and the sleep button](docs/screenshot.png)

*Rendered with the project's own drawing code (1024x600, sample weather data). On the Pi the same image is drawn straight into the framebuffer.*

## What it does

- **Live weather card**: city, current temperature, condition, today's high and low, and the next four forecast entries (3 hours apart, with the weekday once they pass midnight), on a translucent rounded card. The rows are chosen by time, so past hours never show.
- **Background that matches reality**: 7 weather conditions (clear, cloudy, fog, rain, snow, storm, wintry mix) × 4 times of day (day, night, sunrise, sunset). The time of day comes from the real sun position for the configured city, not from fixed hours.
- **A font per weather condition**, in two art styles (`classic` and `neon`), picked together with the background.
- **Readable text on any background**: the greeting and clock switch between light and dark text depending on how bright the background is behind them (averaged over several animation frames).
- **Scene changes on its own**: every minute it checks whether the weather condition or the time of day changed, and rebuilds the background, fonts and card if so.
- **Runs headless on the Pi**: no desktop and no X server. It renders with pygame into an off-screen surface and writes the raw pixels to `/dev/fb0`. On a PC the same code opens a normal window for development.
- **Fresh weather**: refetched every hour; if a fetch fails, the last data stays on screen and it retries after 5 minutes.
- **Works offline**: if the network is down at startup (for example after a power cut, while the router is still booting), it shows a "No connection" scene with a matching card and switches to the real weather by itself once it can connect.
- **Touch and sleep**: an on-screen sleep button, drawn in the same style as the current background (a shopfront for `classic`, a neon sign for `neon`), turns the screen black; a tap anywhere wakes it. Touch is read straight from the Linux input device with `evdev`, so it also works without a desktop.

## Hardware

- Raspberry Pi Zero 2 W (512 MB RAM)
- An HDMI display (developed for 1024x600)
- Optional: a USB touchscreen for the sleep button (developed with a 1024x600 QDTECH MPI7002)
- Network access for the weather (the display still starts without it)

## How it works

| File | Role |
|---|---|
| `main.py` | The main loop at 15 FPS: weather refresh timer, scene changes, sleep mode, clean shutdown. |
| `display.py` | Detects where it runs (Pi framebuffer or desktop window) and puts each frame on screen. |
| `controls.py` | Reads mouse clicks and window events, and turns `SIGTERM`/`SIGHUP` into a normal exit. |
| `ui.py` | Builds what is drawn: clock text, text colors chosen from the background, fonts, the card, the sleep button and the scene to show. |
| `weatherCard.py` | `Weather` fetches the weather with [`python-weather`](https://pypi.org/project/python-weather/) and refreshes it safely (timeouts, network errors); `make_card` draws the translucent card, or the "No connection" card when there is no data. |
| `backgroundSelector.py` | `BackgroundSelector`: computes sunrise and sunset with [`astral`](https://pypi.org/project/astral/), maps weather codes to the 7 conditions, and picks a GIF and its matching font. |
| `backgroundLoader.py` | `BackgroundLoader`: decodes a GIF with Pillow into pygame surfaces and returns the right frame for the current time. |
| `touchInput.py` | `TouchInput`: finds the touchscreen and returns one `(x, y)` per tap, without blocking the main loop. |
| `tools/` | Scripts that draw the "No connection" scenes and the sleep buttons (`make_offline.py`, `make_buttons.py`). |

**Framebuffer output.** If `/dev/fb0` exists and no desktop session is running, pygame uses the `dummy` video driver. Everything is drawn onto a `Surface` with the same size and bit depth as the framebuffer (read from `/sys/class/graphics/fb0/`), and each frame's raw bytes are written to `/dev/fb0`. On a desktop, the same surface is blitted to a window instead.

**Clean shutdown.** `SIGTERM` (from systemd) and `SIGHUP` (from a closed SSH session) are turned into a normal exit, so the screen is cleared instead of freezing on the last frame.

## Challenges and what I learned

- **Memory on a 512 MB board.** The original backgrounds are 1024x600 GIFs with 168 frames. Decoded, one takes about 400 MB of RAM. I shrank them to 512x300 and kept every second frame (same loop length), which brings one background down to about 26 MB. The program scales it up when drawing, keeps only one background in memory, and frees the old one before loading the next.
- **Pixel formats.** Decoded frames must be converted to the format of the surface they are drawn on, not the display's. On the Pi the "display" is a 1x1 dummy window with a different format.
- **CPU.** At 30 FPS the loop used about 90% of one core on the Pi Zero; at 15 FPS about 50%. The clock text is only re-rendered when it changes.
- **Time zones and forecasts.** `astral` returns timezone-aware times, so they must be compared with `datetime.now(tz)`. The forecast data starts at midnight, so near midnight the "first" day can be yesterday.
- **pygame vs pygame-ce.** The desktop uses `pygame-ce`, the Pi regular `pygame`. They are mostly drop-in compatible, but some newer shortcuts (like `surface.height`) only exist in `pygame-ce`, so the code sticks to the common API.
- **Running as a service.** systemd silently ignores typos in unit files, and the service only stops cleanly if the program handles the right signals.
- **Touch without a desktop.** With no X server there are no mouse events, so taps are read from `/dev/input` with `evdev`. The screen only sends a coordinate when it changes, so the last X and Y are remembered and a tap is completed when the report ends. Reads are non-blocking so the display never waits for a touch.
- **Starting without a network.** A failed fetch must not crash the program, so the weather is fetched through a wrapper that returns success or failure, and the "scene" can be `offline` until the first fetch works.

## Running it

Python 3.12 or 3.13. (Python 3.14 broke pygame's font module when I tried it.)

### Desktop preview (Linux)

```bash
python -m venv venv            # or a conda environment
source venv/bin/activate
pip install -r requirements.txt
python main.py
```

A 1024x600 window opens. Close it to quit.

### Raspberry Pi

Install the requirements, but use regular `pygame` instead of `pygame-ce` (`pygame==2.6.1`; never install both). The user that runs it needs to be in the `video` group to write to `/dev/fb0`, and in the `input` group to read the touchscreen (`evdev` may need `sudo apt install build-essential python3-dev` to install).

Example systemd unit (`/etc/systemd/system/station.service`; adjust the user and paths):

```ini
[Unit]
Description=Station display
After=network-online.target
Wants=network-online.target

[Service]
User=pi
WorkingDirectory=/home/pi/station
ExecStart=/home/pi/station/venv/bin/python main.py
Environment=PYTHONUNBUFFERED=1
SupplementaryGroups=video input
Restart=on-failure
RestartSec=10
ExecStopPost=/bin/sh -c 'cat /dev/zero > /dev/fb0 || true'

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl enable --now station
journalctl -u station -f       # follow the log
```

### Configuration

The city, coordinates and time zone are currently set in `main()` in `main.py` (Detroit, Fahrenheit).

## Assets

The backgrounds and fonts are AI-generated, in a lofi pixel-art style set in downtown Detroit: 14 sets (7 conditions × 2 styles), each with 4 animated GIFs and a font.

The full set is about 600 MB (215 MB shrunk), so **this repository only includes a sample**: the `clear/day` backgrounds, the `clear` fonts, and the "No connection" scenes. The program falls back to `clear/day` whenever a scene is missing, so it runs as is.

Layout the program expects:

```
assets_small/backgrounds/<condition>/<phase>/<style>.gif
assets_small/fonts/<condition>/<style>.ttf
assets_small/ui/sleep_<style>.png
```

- `condition`: `clear`, `cloudy`, `fog`, `rain`, `snow`, `storm`, `wintry`, plus `offline` (no weather data)
- `phase`: `day`, `night`, `sunrise`, `sunset`
- `style`: `classic`, `neon` (picked at random for each scene)

The shrunk files were made from the 1024x600 originals: resized to 512x300 (Lanczos), every second frame kept, frame time doubled from 80 to 160 ms.

The prompt used to generate them is in [docs/prompt.md](docs/prompt.md); swap in your own city and character.

The `offline` scenes and the sleep buttons are drawn by code instead (`python tools/make_offline.py`, `python tools/make_buttons.py`), as pixel art in the same palette.

## Status and roadmap

This is a working personal project, not a finished product. It has run on the Pi as a systemd service since November 2026.

Known issues:
- The weather comes from the free `wttr.in` service (through `python-weather`), which is sometimes unavailable for hours. The display keeps showing the last data it has; if it starts while the service is down, it shows the "No connection" scene and keeps retrying.
- The weather fetch blocks the main loop, so while that service is slow the clock and the sleep button can freeze for up to 20 seconds.

Planned:
- Switch the weather source to [Open-Meteo](https://open-meteo.com/) (free, no key, much faster in my tests) and fetch it in the background
- Automated tests and a GitHub Actions check on every push
- Finish the snake_case cleanup (file and variable names) and add docstrings
- A lighter animated preview of the scenes for this README
- A script under `tools/` that rebuilds `assets_small/` from the originals
- A phrase of the day instead of the fixed greeting

## License

[MIT](LICENSE)
