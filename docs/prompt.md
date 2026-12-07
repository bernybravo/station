# Asset prompt

The backgrounds and fonts in this project were generated with Claude from the prompt below. It is written as a template: replace the parts in `[BRACKETS]` with your own city and character. The Detroit version is filled in as the example.

## How the assets were made

1. **First draft:** one scene per weather condition, in a smooth lofi anime style. This became the scene list below once each condition was split into the four sun phases the program uses (`day`, `night`, `sunrise`, `sunset`).
2. **Pilot:** Group 1 (Clear) in retro pixel art at 256×150, scaled 4×. That look became the **classic** set: the character walking through the streets, one scene per phase.
3. **Neon:** a neon cyberpunk pixel-art reference image was used to restyle Group 1, then all 7 groups and their fonts. That became the **neon** set (the prompt below).

The program picks between the two styles at random for each scene (`assets_small/backgrounds/<condition>/<phase>/<style>.gif`).

## The prompt (neon set)

> **Goal.** Create looping retro pixel-art GIFs and matching TTF fonts for a Raspberry Pi Zero weather station. The display is 1024×600 and the framebuffer is 16 bpp (RGB565).
>
> **Look.** Neon cyberpunk pixel art, in the style of the attached reference: a dense layered skyline in a narrow violet/indigo/magenta/cyan/amber palette, glowing windows and signs against dark silhouettes, heavy bloom, dithered sky gradients, atmospheric haze, light beams, and small details such as drones, rooftop steam and antenna lights. The mood is cozy lofi. Setting: **[CITY]**, with **[LANDMARKS]**.
> *(Example: downtown Detroit, with the Renaissance Center cylinders, a People Mover train on an elevated track, Woodward signage (DETROIT, MOTOWN, JAZZ, LIVE) and brick facades.)*
>
> **Character.** One recurring character, **[CHARACTER]**, shown small as a rim-lit silhouette sipping coffee on a fire-escape balcony. They wear weather-appropriate outfits:
> - cloudy: hands in pockets
> - fog: scarf and coffee
> - rain: umbrella
> - snow: beanie, scarf, mittens, long coat, visible breath
> - storm: leaning into the wind
> - wintry mix: beanie, arms out for balance on the ice
>
> **Render spec.**
> - 512×300 native, nearest-neighbor 2× to 1024×600.
> - 168 frames at 80 ms, loop forever.
> - Palette snapped to RGB565 so the framebuffer shows exact colors.
> - Seamless loop: the step from the last frame back to the first must look like any other step between frames. All motion is periodic or fully off-screen at the loop point. Do not repeat the first frame at the end.
> - Static camera. Motion comes from window and sign flicker, drifting clouds, the train, drones, steam, beams, and weather particles.
>
> **Scenes.** 7 weather groups × 4 phases = 28 GIFs: day, night, sunrise, sunset.
> 1. **Clear/Sunny:** clean sky, stars and a crescent moon at night.
> 2. **Cloudy/Overcast:** dense drifting clouds, dimmer signs.
> 3. **Fog/Mist:** layered drifting fog, extra glow and bright light beams.
> 4. **Rain:** slanted rain, splashes on the balcony rails, neon reflections on wet rooftops.
> 5. **Snow:** falling snow, snow caps on buildings, the track and the fire-escape platforms.
> 6. **Storms/Thunder:** heavy slanted rain, lightning flashes and bolts, blowing debris, very dark sky.
> 7. **Wintry Mix/Sleet/Ice:** sleet and snow flecks, ice glaze, hanging icicles, sparkling frost.
>
> Sunrise should read golden and sunset magenta/purple, even under overcast.
>
> **Fonts.** One TTF per group, in these styles, with a neon-tube inline cutout in each letter and icon:
>
> | # | Weather group | Font style |
> |---|---|---|
> | 1 | Clear/Sunny | Clean rounded retro sans, with sunburst, sunglasses and crescent-moon icons |
> | 2 | Cloudy/Overcast | Heavy blocky puffy-cloud face |
> | 3 | Fog/Mist | Textured stencil with soft bleeding edges |
> | 4 | Rain | Condensed high-contrast face with streak textures and droplet terminals |
> | 5 | Snow | Cozy slab serif with snow-capped tops |
> | 6 | Storms/Thunder | Sharp, jagged lightning-bolt face |
> | 7 | Wintry Mix/Sleet/Ice | Rigid geometric icicle/fractured-ice face |
>
> Each font includes A–Z, a–z, 0–9 and punctuation, plus 9–14 themed dingbats at U+E000 and up, also mapped to the keys `` ~ ` ^ * # $ & | [ ] { } < > ``. The icons cover weather, character poses and **[LANDMARKS]** (for example: People Mover, Renaissance Center, deco tower, street lamp, coffee cup). Include a glowing preview image for each font.
>
> **Deliverables.** One zip per group containing its 4 GIFs, its TTF and its preview PNG.

## Classic set

The classic set used the same groups, phases and font styles, with these differences:

- **Look:** retro lofi pixel art in natural colors (no neon palette), rendered at 256×150 and scaled 4× (nearest-neighbor) to 1024×600.
- **Character:** walking through the streets instead of sitting on a balcony.
- **Fonts:** solid letters (the neon versions are hollow outlines).

## Notes for reuse

- **Reference image:** the neon look depends on a style reference attached to the prompt. Provide your own; none is included here.
- **Weather groups** match the conditions in `station/background_selector.py`. The weather codes for each group are listed there.
- **Size:** the full set is large (about 600 MB). The program uses a shrunk copy (512×300, every second frame); see the README.
- **Check the output:** the generated files were checked for size, frame count and the RGB565 palette, but it's worth checking yours too, especially that the loops are seamless.
