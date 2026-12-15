# Lunar Lantern

Crystals that glow the colour of your home's air, sound and power. Each one is a small 8×8 WLED light matrix with a crystal standing on it. Home Assistant picks its colour from a sensor.

```
air quality   good ─ moderate ─ sensitive ─ unhealthy ─ very unhealthy ─ hazardous
              green   yellow     orange      red         purple           red, blinking
loudness      hush ─ quiet ─ talking ─ lively ─ loud ─ very loud
              blue    teal    green     yellow   orange  red   (never brighter than amber at night)
```

<!-- photos: docs/photos/ (to come: the air crystal in daylight, and at night) -->

## What's here

| Path | What it is |
|---|---|
| `blueprints/automation/lunar-lantern/crystal_bands.yaml` | The one automation every crystal uses: a numeric sensor → one WLED preset per band, with a dead band against flicker and a dim, calm night mode. |
| `homeassistant/aqi_from_pm25.yaml` | A US AQI sensor from PM2.5 (EPA 2024 breakpoints), as a package. |
| `esphome/air-crystal-sensor.yaml` | The air sensor: a Plantower PMS5003/7003 on a Wemos D1 mini. |
| `esphome/sound-level.yaml` | A package that adds a "Room loudness" sensor to any ESPHome board with a microphone. |
| `wled/presets.json` | The colour presets: one solid colour on the centre 2×2 LEDs (columns and rows 3–4 of 0–7), under the crystal. |
| `docs/BUILD.md` | Parts, wiring and assembly. |

## Quick start: the air crystal

1. **Build it** (`docs/BUILD.md`): an ESP32 with WLED and an 8×8 WS2812B matrix, a crystal on the centre, and the PMS sensor on a D1 mini.
2. **WLED:** Config → Security & Updates → Restore presets → `wled/presets.json`. Add the WLED integration in Home Assistant; it creates `select.<name>_preset`.
3. **ESPHome:** flash `esphome/air-crystal-sensor.yaml` (your own `secrets.yaml`) and adopt the node.
4. **AQI:** copy `homeassistant/aqi_from_pm25.yaml` into `packages/` and point it at your PM2.5 sensor.
5. **Import the blueprint:** Settings → Automations → Blueprints → Import, using this file's URL:
   `https://github.com/jphein/lunar-lantern/blob/main/blueprints/automation/lunar-lantern/crystal_bands.yaml`
6. **Create the automation** from it:
   - Sensor: `sensor.air_quality_index`
   - Band edges: `50.5,100.5,150.5,200.5,300.5`
   - Presets: `Solidgreen,Solidyellow,Solidorange,Solidred,Solidpurple,Solidmaroon`

## The sound crystal

Add `esphome/sound-level.yaml` as a package to a board that already listens (a voice satellite works: the meter only rides along on the microphone the wake word keeps open).
- Watch "Room loudness" for a few days and set the five band edges from your room's quiet, talk and loud readings. These are dBFS, so every microphone differs.
- Presets: `Solidblue,Solidteal,Solidgreen,Solidyellow,Solidorange,Solidred`.
- Add `Solidblue`, `Solidteal` and `Solidamber` in WLED: Solid effect, one colour, saved as presets with those names.

## More crystals

The blueprint takes any numeric sensor, so a crystal can show:
- the home battery's charge;
- the house's power draw;
- CO₂ (an SCD40 on the same D1 mini);
- tonight's low temperature.
Pick edges and presets the same way.

## License

MIT. See `LICENSE`.
