# Building a crystal

## Parts (per crystal)

Prices are rough, from typical listings; check before you buy.

| Part | Notes | About |
|---|---|---|
| ESP32-C3 (or any ESP32) board | runs WLED | $6 |
| 8×8 WS2812B matrix | only the centre 2×2 lights; the rest is a diffuser bed | $10 |
| A crystal | clear quartz, selenite or a resin point, roughly 4–8 cm, with a flat base | $15 |
| 5 V 2 A USB supply + cable | the LEDs are near-idle (4 lit), so the supply is for headroom | $8 |

The **air crystal** also needs:
- a Plantower PMS5003 or PMS7003 (about $20);
- a Wemos D1 mini (about $4);
- a solid 5 V supply. A weak one browns the sensor out, and it looks dead.

## WLED
1. Flash WLED from install.wled.me.
2. LED Preferences: GPIO for the data line, 64 LEDs, a 2D matrix 8×8.
3. Restore `wled/presets.json` (Config → Security & Updates).
4. Turn "Turn LEDs on after power up" off, so a power cut in the night doesn't bring the crystal back at full brightness. Switch it on again in the morning, by hand or with a small automation. While it is on, the blueprint sets its brightness: full by day, dim at night. Turn the blueprint's "Set brightness" off if you set the brightness yourself; then it only changes the colour.

## Wiring
- Matrix: DIN → the WLED data GPIO, 5 V → 5 V, GND → GND (common ground with the board).
- PMS sensor → D1 mini: VCC → 5V, GND → G, TX → D1 (GPIO5), RX → D2 (GPIO4).

## Assembly
Stand the crystal on the matrix's centre, between pixel rows and columns 3 and 4. A dab of museum putty holds it without hiding the light. A frosted or cloudy crystal spreads the colour through its whole length; a perfectly clear one shows a bright point at the base.
