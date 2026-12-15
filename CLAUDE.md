# Lunar Lantern

Public, MIT. WLED crystals coloured by Home Assistant sensors (air quality, loudness, anything numeric).

**Stack:** Home Assistant blueprint YAML + ESPHome YAML + WLED presets JSON. These are the formats the three runtimes load directly; there is no program to write.

**Rules:** nothing specific to any one home is ever committed. `python3 tests/test_repo.py` scrubs for private IPs, MACs, domains, entity ids and room names, and checks the band and AQI logic. It must pass, and gitleaks runs before every push. Changes go through pull requests.
